"""桌宠窗口（桌宠进程内）：pywebview / WebView2 渲染原版 SVG。

动画（呼吸 / 眨眼 / 摆臂 / 状态小剧场）都在 SVG 自带的 <style> 里；这里只做三件事：
按状态换 SVG、用 JS 平移 #eyes-js / #body-js / #shadow-js 做眼睛跟随、量命中矩形。
不依赖 tkinter；由 pet_process.py 的 func 线程驱动 loop_tick()。状态机 / 事件 / config 复用。
"""

from __future__ import annotations

import ctypes
import json
import math
import queue
import time
from ctypes import wintypes
from pathlib import Path

from .state import SpinWatch

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
gdi32.CreateRectRgn.restype = ctypes.c_void_p
gdi32.CreateRectRgn.argtypes = [ctypes.c_int] * 4
gdi32.CombineRgn.argtypes = [ctypes.c_void_p] * 3 + [ctypes.c_int]
gdi32.DeleteObject.argtypes = [ctypes.c_void_p]
user32.SetWindowRgn.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_bool]
user32.SetWindowPos.argtypes = [ctypes.c_void_p, ctypes.c_void_p] + [ctypes.c_int] * 4 + [ctypes.c_uint]

GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_NOCOPYBITS = 0x0100

CW = 264                      # 画布宽（CSS px）
CHAR_H = 170                  # 角色区高（SVG viewBox 45x45 按高缩放，角色约占 1/3）
BUBBLE_H = 46                 # 气泡区高（2 行 + 内边距 + 尾巴）
GAP = 6
EYE_LERP = 0.5


def dpi_scale() -> float:
    try:
        return user32.GetDpiForSystem() / 96.0
    except Exception:
        hdc = user32.GetDC(0)
        v = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)      # LOGPIXELSX
        user32.ReleaseDC(0, hdc)
        return v / 96.0


class _Api:
    def __init__(self, win):
        self.win = win

    def on_ready(self):
        self.win._api_q.put(("_on_ready", ()))

    def report_geometry(self, char, hit, info=None, bubble=None):
        self.win._api_q.put(("_on_geometry", (char, hit, info, bubble)))

    def on_press(self, x, y):
        self.win._api_q.put(("_on_press", (x, y)))

    def on_drag(self, x, y, sx, sy):
        self.win._api_q.put(("_on_drag", (x, y, sx, sy)))

    def on_release(self, x, y, moved):
        self.win._api_q.put(("_on_release", (x, y, moved)))

    def on_double(self, x, y):
        self.win._api_q.put(("_on_double", (x, y)))

    def on_pin(self):
        self.win._api_q.put(("_on_pin", ()))

    def on_menu(self, x, y):
        self.win._api_q.put(("_on_menu", (x, y)))


class PetWindow:
    def __init__(self, cfg: dict, pet, on_geometry=None, on_menu=None, on_hello=None, on_debug=None):
        self.cfg, self.pet = cfg, pet
        self.on_geometry, self.on_menu, self.on_hello = on_geometry, on_menu, on_hello
        self.on_debug = on_debug
        self.k = dpi_scale()               # 只给 SpinWatch 的像素阈值用
        self.mini = 0
        self._mini_pending = None          # 刚进 mini：等 JS 量到新帧的命中矩形再贴边
        self._web = None
        self._hwnd = None
        self._pos = [0, 0]
        self._ready = False
        self._char_css = [0.0, 0.0, 0.0, 0.0]    # SVG 元素矩形（CSS px）
        self._hit_css = [0.0, 0.0, 0.0, 0.0]     # 命中矩形（CSS px，来自原版 hitBoxes）
        self._bubble_css = [0.0, 0.0, 0.0, 0.0]  # 气泡矩形（可见时）
        self._region_key = None
        self._inner = [0.0, 0.0]           # JS innerWidth/Height（CSS px）
        self._scale = 1.0                  # 实测 CSS→设备像素比例 = 窗口宽 / innerWidth
        self._pupil_f = [0.0, 0.0]
        self._pupil = [0.0, 0.0]
        self._spin = SpinWatch(cfg, self.k)
        self._press_win = [0, 0]
        self._dbl_until = 0.0
        self._clicks: list[float] = []
        self._art_now = ""
        self._last_sig = None
        self._api_q: queue.Queue = queue.Queue()
        self._api = _Api(self)
        self._web_title = f"splitflap-pet-{id(self):x}"
        import os as _os
        self._nc = (15, 37)              # 无边框窗的非客户区补偿：请求 (w+15, h+37) 得到客户区 (w, h)
        if _os.environ.get("PET_NC"):    # 调试用：覆盖补偿量
            self._nc = tuple(int(v) for v in _os.environ["PET_NC"].split(","))

    # ------------------------------------------------ 资源 / HTML
    def _res(self, *parts) -> Path:
        # 打包后 __file__ 就在 sys._MEIPASS/pet 下，所以源码和 exe 用同一条路径
        return Path(__file__).resolve().parent.joinpath(*parts)

    def _web_dir(self) -> Path:
        return self._res("web")

    def _asset_dir(self) -> Path:
        return self._res("assets", "clawd")

    def _svg_names(self) -> set:
        th = self.cfg["theme"]
        names = set()
        for v in (th.get("frames") or {}).values():
            if v:
                names.add(v)
        for a in th.get("idle_animations") or []:
            names.add(a["file"])
        for r in (th.get("reactions") or {}).values():
            names.update(r.get("files") or [])
        for v in ((th.get("mini") or {}).get("frames") or {}).values():
            if v:
                names.add(v)
        return {n for n in names if n.endswith(".svg")}

    def _build_html(self) -> str:
        css = (self._web_dir() / "pet.css").read_text(encoding="utf-8")
        js = (self._web_dir() / "pet.js").read_text(encoding="utf-8")
        th = self.cfg["theme"]
        conf = json.dumps({"eye": th["eye"], "hit_boxes": th["hit_boxes"],
                           "hit_box_files": th["hit_box_files"],
                           "wide_hitbox_files": th["wide_hitbox_files"],
                           "sleeping_hitbox_files": th["sleeping_hitbox_files"]}, ensure_ascii=False)
        tpl = []
        for name in sorted(self._svg_names()):
            svg = (self._asset_dir() / name).read_text(encoding="utf-8")
            tpl.append(f'<template id="sv-{name[:-4]}">{svg}</template>')
        return f"""<!doctype html><html><head><meta charset="utf-8">
<style>body{{--char-h:{CHAR_H}px}}{css}</style></head><body>
<div id="wrap"><div id="stage"></div>
<div id="bubble"><div class="body" id="bubble-body"></div><div class="pin" id="bubble-pin">📌</div></div></div>
{''.join(tpl)}
<script>window.PET = {conf};</script>
<script>{js}</script></body></html>"""

    def create(self) -> None:
        """在主线程调用：创建 webview 窗口。"""
        import webview
        self._web = webview.create_window(
            self._web_title, html=self._build_html(),
            width=CW + self._nc[0], height=CHAR_H + GAP + BUBBLE_H + self._nc[1], x=200, y=200,
            frameless=True, transparent=True, on_top=True, js_api=self._api)

    # ------------------------------------------------ 位置
    def _sync_hwnd(self):
        """按标题精确找窗口（每次都找：pywebview 可能重建句柄，缓存的 hwnd 会失效）。"""
        h = user32.FindWindowW(None, self._web_title)
        if h and h != self._hwnd:
            self._hwnd = h
            try:
                ex = user32.GetWindowLongW(h, GWL_EXSTYLE)
                user32.SetWindowLongW(h, GWL_EXSTYLE, ex | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)
            except Exception:
                pass
        return self._hwnd

    def _sync_pos(self):
        l, t, _w, _h = self._rect()
        if self._hwnd is not None:
            self._pos = [l, t]

    def _rect(self):
        self._sync_hwnd()
        if self._hwnd is None:
            return 0, 0, 0, 0
        rc = wintypes.RECT()
        user32.GetWindowRect(self._hwnd, ctypes.byref(rc))
        return rc.left, rc.top, rc.right - rc.left, rc.bottom - rc.top

    def _place(self, x=None, y=None, w=None, h=None):
        """直接设窗口矩形（设备像素）。NOCOPYBITS：拖动时别把旧像素拷到新位置（残影）。"""
        l, t, ww, hh = self._rect()
        if self._hwnd is None:
            return
        x = l if x is None else int(x)
        y = t if y is None else int(y)
        w = ww if w is None else int(w)
        h = hh if h is None else int(h)
        user32.SetWindowPos(self._hwnd, None, x, y, w, h,
                            SWP_NOZORDER | SWP_NOACTIVATE | SWP_NOCOPYBITS)
        self._pos = [x, y]

    def _screen(self):
        return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)

    # ------------------------------------------------ 交互（js_api → 队列 → 主循环）
    def _on_ready(self):
        self._ready = True
        self._sync_hwnd()
        self._sync_pos()
        if self.on_hello:
            self.on_hello()

    def _on_geometry(self, char, hit, info=None, bubble=None):
        self._char_css = list(char)
        self._hit_css = list(hit) if hit and len(hit) == 4 else list(char)
        self._bubble_css = list(bubble) if bubble and len(bubble) == 4 else [0.0, 0.0, 0.0, 0.0]
        if info and len(info) >= 5:
            self._inner = [float(info[3]), float(info[4])]
        if self._sync_hwnd() is not None and self._inner[0] > 0:
            l, t, ww, hh = self._rect()
            self._scale = ww / self._inner[0]                # 实测 CSS→设备比例（= dpr）
            self._pos = [l, t]
        if self._mini_pending and self._hit_css[2] > 0:      # 新帧量到了，按 offsetRatio 贴边
            side, self._mini_pending = self._mini_pending, None
            self._place_mini(side)
        self._apply_region()
        self._report_geom()

    def _dev(self, c):
        s = self._scale
        return [self._pos[0] + c[0] * s, self._pos[1] + c[1] * s, c[2] * s, c[3] * s]

    def geom_win(self):
        """窗口原点（GetWindowRect，设备像素）+ CSS 矩形 × 实测比例。"""
        return self._dev(self._char_css)

    def hit_rect(self):
        """命中矩形（原版 hitBoxes 映射到屏幕），设备像素。"""
        return self._dev(self._hit_css)

    def _report_geom(self):
        if self.on_geometry is None or not self._ready:
            return
        eye = self.cfg["theme"]["eye"]
        c = self.geom_win()
        eyes = [c[0] + c[2] * eye["ratio_x"], c[1] + c[3] * eye["ratio_y"]]
        self.on_geometry(self.hit_rect(), eyes, bool(self.mini))
        if self.on_debug is not None:
            self.on_debug({"css": self._char_css, "inner": self._inner, "scale": self._scale,
                           "pos": self._pos, "title": self._web_title, "art": self._art_now,
                           "rect": list(self._rect()) if self._hwnd else None,
                           "hit": self.hit_rect(), "st": self._snap()})

    def _on_press(self, x, y):
        self._sync_pos()
        self._press_win = list(self._pos)
        now = time.time()
        self._clicks = [t for t in self._clicks if now - t < 1.5] + [now]
        self.pet.poke()
        self.pet.dragging = True
        self._apply_region()

    def _end_stuck_drag(self):
        """在窗外松开时页面收不到 mouseup：左键已经不在按着，就别让窗口跟一辈子。"""
        if self.pet.dragging and not (user32.GetAsyncKeyState(1) & 0x8000):
            self.pet.dragging = False
            self._apply_region()
            self._report_geom()

    def _on_drag(self, x, y, sx, sy):
        if not self.pet.dragging:
            return
        self._end_stuck_drag()
        if not self.pet.dragging:
            return
        self._place(self._press_win[0] + (x - sx) * self._scale,
                    self._press_win[1] + (y - sy) * self._scale)
        self._report_geom()

    def _on_release(self, x, y, moved):
        self.pet.dragging = False
        self._apply_region()
        if moved:
            self._snap_edge()
        elif self.mini:
            self._exit_mini()
        elif len(self._clicks) >= 3:              # 1.5 秒内连点三次：烦了
            self._clicks.clear()
            self.pet.react("annoyed")
        elif time.time() > self._dbl_until:       # 双击的第二下不重复处理
            self._click_react(x)
            self.pet.toggle_bubble()
        self._report_geom()

    def _click_react(self, x):
        """单击：点左半 / 右半分别播 click_left / click_right。"""
        c = self._char_css
        mid = self._pos[0] + (c[0] + c[2] / 2) * self._scale
        self.pet.react("click_left" if x * self._scale < mid else "click_right")

    def _on_double(self, x, y):
        self.pet.react("double")
        self._dbl_until = time.time() + 0.4

    def _on_pin(self):
        self.pet.toggle_pin()

    def _on_menu(self, x, y):
        if self.on_menu:
            self.on_menu(int(x * self._scale), int(y * self._scale))   # JS 给的是 CSS px

    # ------------------------------------------------ 状态循环（func 线程）
    def drain_api(self):
        while True:
            try:
                name, args = self._api_q.get_nowait()
            except queue.Empty:
                return
            getattr(self, name)(*args)

    def _apply_region(self):
        """窗口只在有内容的地方接收鼠标：透明留白不能挡住后面的程序（矩形命中，同原版）。"""
        if self._hwnd is None or not self._ready:
            return
        l, t, ww, hh = self._rect()
        pad = int(12 * self._scale)
        boxes = [self.hit_rect()]
        if self.pet.bubble_visible and not self.mini:
            boxes.append(self._dev(self._bubble_css))
        if self.pet.dragging:                      # 拖拽时给整窗，不然鼠标一快就丢事件
            boxes.append([l, t, ww, hh])
        rects = []
        for x, y, w, h in boxes:
            if w <= 0 or h <= 0:
                continue
            rects.append((max(0, int(x - l) - pad), max(0, int(y - t) - pad),
                          min(ww, int(x - l + w) + pad), min(hh, int(y - t + h) + pad)))
        if not rects:
            return
        key = tuple(rects)
        if key == self._region_key:                # 没变就别重设（每次重设都会把光标打回默认）
            return
        self._region_key = key
        rgn = gdi32.CreateRectRgn(*rects[0])
        for r in rects[1:]:
            tmp = gdi32.CreateRectRgn(*r)
            gdi32.CombineRgn(rgn, rgn, tmp, 2)      # RGN_OR
            gdi32.DeleteObject(tmp)
        if not user32.SetWindowRgn(self._hwnd, rgn, True):   # 成功后 rgn 归系统所有
            gdi32.DeleteObject(rgn)

    def ask_geom(self):
        """让 JS 重新量一次矩形（换帧 / 布局变化后 Python 侧的缓存会过期）。"""
        if self._web is not None and self._ready:
            try:
                self._web.evaluate_js("reportGeometry()")
            except Exception:
                pass

    def loop_tick(self, t: float) -> None:
        self._end_stuck_drag()
        self._track_eyes(t)
        self._push(t)

    def _track_eyes(self, t: float) -> None:
        """眼睛跟随：偏移量是 SVG 用户坐标（原版 maxOffset 3），不是屏幕像素。"""
        p, eye = self.pet, self.cfg["theme"]["eye"]
        key = "mini" if self.mini else ("drowsy" if p.drowsy else p.state)
        if (not self._ready or self._char_css[2] <= 0 or p.dragging
                or t < p.react_until or t < p.dizzy_until or key not in eye["states"]):
            self._pupil = [0.0, 0.0]
            self._pupil_f = [0.0, 0.0]
            return
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        s, c = self._scale, self._char_css
        ex = self._pos[0] + (c[0] + c[2] * eye["ratio_x"]) * s
        ey = self._pos[1] + (c[1] + c[3] * eye["ratio_y"]) * s
        dx, dy = (pt.x - ex) / s, (pt.y - ey) / s
        d = math.hypot(dx, dy)
        if d < 1e-6:
            tx = ty = 0.0
        else:
            k = min(1.0, d / (c[2] * 0.6)) * eye["max_offset"] / d   # 离得够远才给满偏移
            tx, ty = dx * k, dy * k
        for i, v in enumerate((tx, ty)):
            self._pupil_f[i] += (v - self._pupil_f[i]) * EYE_LERP
        self._pupil = [round(self._pupil_f[0], 2), round(self._pupil_f[1], 2)]

    def _snap(self):
        p, t = self.pet, time.time()
        return [p.state, p.idle_idx, bool(p.mini), bool(p.dragging), p.bubble or "",
                bool(p.bubble_visible), bool(p.pinned), t < p.react_until, t < p.dizzy_until, p.drowsy]

    def _art(self, t: float) -> tuple[str, bool]:
        """当前该显示哪个 SVG、要不要镜像（原版 idle-bubble 靠右时翻转）。"""
        th, p = self.cfg["theme"], self.pet
        fr = th["mini"]["frames"] if self.mini else th["frames"]
        if t < p.dizzy_until:
            return fr.get("dizzy") or fr["idle"], False
        if p.dragging:
            return fr.get("drag") or fr["idle"], False
        if p.stage:                                   # 睡眠过渡：哈欠 / 倒下 / 醒来（压过点击反应）
            return fr.get(p.stage) or fr["idle"], False
        if t < p.react_until and not self.mini:       # 原版 reactions
            r = th["reactions"].get(p.react_kind) or {}
            files = r.get("files") or []
            if files:                                  # 双击有两张：按进度换
                span = max(0.1, p.react_until - p.react_at)
                i = min(len(files) - 1, int((t - p.react_at) / span * len(files)))
                return files[i], False
        if p.drowsy:
            return fr.get("drowsy") or fr["sleeping"], False
        if p.egg and p.state == "idle" and not self.mini:      # 彩蛋（idleEasterEggs）
            return p.egg, False
        if p.state == "working" and not self.mini:             # 原版 workingTiers
            for tier in th.get("working_tiers") or []:
                if p.busy_level >= tier["min"]:
                    return tier["file"], False
        if p.state == "idle" and p.idle_idx and not self.mini:
            a = (th.get("idle_animations") or [])[p.idle_idx - 1]
            mirror = bool(a.get("mirror_on_right")) and self._pos[0] > self._screen()[0] / 2
            return a["file"], mirror
        return fr.get(p.state) or fr["idle"], False

    def _push(self, t: float) -> None:
        if self._web is None or not self._ready:
            return
        p = self.pet
        art, mirror = self._art(t)
        self._art_now = art
        sig = (art, mirror, p.bubble, p.bubble_visible, p.pinned, tuple(self._pupil),
               p.dragging, bool(self.mini))
        if sig == self._last_sig:
            return
        self._last_sig = sig
        state = {"art": art, "mirror": mirror, "mini": bool(self.mini), "dragging": p.dragging,
                 "pupil": self._pupil,
                 "bubble": p.bubble or ("？" if t < p.react_until else ""),
                 "bubble_visible": p.bubble_visible, "pinned": p.pinned}
        try:
            self._web.evaluate_js(f"window.petUpdate({json.dumps(state, ensure_ascii=False)})")
        except Exception:
            pass

    # ------------------------------------------------ 控制（来自主程序）
    def ctrl(self, c: str, v=None) -> None:
        if c == "show":
            self.show()
        elif c == "hide":
            self.hide()
        elif c == "mini":
            if v:
                self.snap_to_nearest_edge()
            else:
                self._exit_mini()
        elif c == "quit":
            self.close()

    def snap_to_nearest_edge(self):
        sw = self._screen()[0]
        self._enter_mini(1 if self._pos[0] < sw / 2 else 2)

    def _snap_edge(self):
        sw = self._screen()[0]
        ww = self._rect()[2]
        near = self.cfg["edge_snap"] * self._scale
        if self._pos[0] <= near:
            self._enter_mini(1)
        elif self._pos[0] + ww >= sw - near:
            self._enter_mini(2)
        elif self.cfg.get("mini_mode"):
            self.snap_to_nearest_edge()
        elif self.mini:
            self._exit_mini()

    def _enter_mini(self, side):
        """贴边 mini（原版 miniMode）：同一尺寸裁切，不缩放；等新帧的命中矩形回来再定位。"""
        self.mini, self.pet.mini = side, True
        self._mini_pending = side
        self._last_sig = None
        self._report_geom()

    def _place_mini(self, side):
        """把角色的 offset_ratio 部分推出屏幕（窗口不缩：Win32 会把窗口夹在 200x100）。"""
        l, t, ww, hh = self._rect()
        hx, hy, hw, hh2 = self.hit_rect()
        if hw <= 0:
            return
        hide = hw * self.cfg["theme"]["mini"]["offset_ratio"]
        sw = self._screen()[0]
        x = -hide - (hx - l) if side == 1 else sw + hide - hw - (hx - l)
        self._place(x, t)

    def _exit_mini(self):
        self.mini, self.pet.mini = 0, False
        self._mini_pending = None
        sw = self._screen()[0]
        ww = self._rect()[2]
        self._place(max(0, min(self._pos[0], sw - ww)), self._pos[1])
        self._last_sig = None
        self._report_geom()

    def show(self):
        try:
            if self._web is not None:
                self._web.show()
        except Exception:
            pass

    def hide(self):
        try:
            if self._web is not None:
                self._web.hide()
        except Exception:
            pass

    def close(self):
        try:
            if self._web is not None:
                self._web.destroy()
        except Exception:
            pass
