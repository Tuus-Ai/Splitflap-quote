"""桌宠窗口（桌宠进程内）：pywebview / WebView2 渲染 SVG + CSS 动画。

不依赖 tkinter；由 pet_process.py 的 func 线程驱动 loop_tick()。状态机 / 事件 / config 复用。
"""

from __future__ import annotations

import ctypes
import json
import math
import queue
import random
import threading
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
GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000

CW = 264                      # 画布宽（CSS px）
CHAR_H = 170                  # 角色区高（body 128 + 头顶配件余量）
BUBBLE_H = 46                 # 气泡区高（2 行 + 内边距 + 尾巴）
GAP = 6
EYE_LERP = 0.5
LEAN_LERP = 0.2
MINI_PEEK = 0.52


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

    def report_geometry(self, char, eyes, info=None, ink=None, bubble=None):
        self.win._api_q.put(("_on_geometry", (char, eyes, info, ink, bubble)))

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
        self.k = dpi_scale()               # 仅用于 SpinWatch 的像素阈值；坐标换算一律用 _dpr
        self.mini = 0
        self._web = None
        self._hwnd = None
        self._pos = [0, 0]
        self._ready = False
        self._char_css = [0.0, 0.0, 0.0, 0.0]
        self._ink_css = [0.0, 0.0, 0.0, 0.0]     # 实际绘制内容的包围盒（命中用）
        self._bubble_css = [0.0, 0.0, 0.0, 0.0]  # 气泡矩形（可见时）
        self._region_key = None
        self._eyes_css = [0.0, 0.0]
        self._screen_css = [0.0, 0.0]        # JS 报的窗口屏幕原点
        self._dpr = 1.0                    # JS devicePixelRatio（仅供参考）
        self._inner = [0.0, 0.0]           # JS innerWidth/Height（CSS px）
        self._scale = 1.0                  # 实测 CSS→设备像素比例 = 客户区宽 / innerWidth
        self._geom_mode = "win"            # win=GetWindowRect + css*scale（实测）；js=screenX+rect*dpr（对照）
        self._pupil_f = [0.0, 0.0]
        self._pupil = [0.0, 0.0]
        self._lean_f = [0.0, 0.0]
        self._lean = [0.0, 0.0]
        self._blink_until = 0.0
        self._next_blink = time.time() + random.uniform(2.0, 4.0)
        self._spin = SpinWatch(cfg, self.k)
        self._press_pos = (0, 0)
        self._press_win = [0, 0]
        self._dbl_until = 0.0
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
        frames = self.cfg["theme"].get("frames") or {}
        names = set()
        for v in frames.values():
            if isinstance(v, list):
                names.update(v)
            elif v:
                names.add(v)
        for extra in ("mini", "drag", "react"):
            if frames.get(extra):
                names.add(frames[extra])
        return {n for n in names if n.endswith(".svg")}

    def _build_html(self) -> str:
        css = (self._web_dir() / "pet.css").read_text(encoding="utf-8")
        js = (self._web_dir() / "pet.js").read_text(encoding="utf-8")
        tpl = []
        for name in sorted(self._svg_names()):
            svg = (self._asset_dir() / name).read_text(encoding="utf-8")
            tpl.append(f'<template id="sv-{name[:-4]}">{svg}</template>')
        return f"""<!doctype html><html><head><meta charset="utf-8">
<style>body{{--char-h:{CHAR_H}px}}{css}</style></head><body>
<div id="wrap"><div id="stage"></div>
<div id="bubble"><div class="body" id="bubble-body"></div><div class="pin" id="bubble-pin">📌</div></div></div>
{''.join(tpl)}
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
        """MoveWindow 直接设窗口矩形（设备像素），回读校验。None = 保持当前值。"""
        l, t, ww, hh = self._rect()
        if self._hwnd is None:
            return False
        x = l if x is None else int(x)
        y = t if y is None else int(y)
        w = ww if w is None else int(w)
        h = hh if h is None else int(h)
        user32.MoveWindow(self._hwnd, x, y, w, h, True)
        self._sync_pos()
        l2, t2, w2, h2 = self._rect()
        return abs(l2 - x) <= 2 and abs(t2 - y) <= 2 and abs(w2 - w) <= 2 and abs(h2 - h) <= 2

    def settle(self, w, h, x=300, y=300):
        """窗口稳定后（pywebview 自己的初始化布局跑完）再强制尺寸/位置，失败重试。"""
        for _ in range(8):
            if self._place(x, y, w, h):
                return True
            time.sleep(0.25)
        return False

    def _setpos(self, x, y):
        self._place(x, y)

    def _move(self, dx, dy):
        self._place(dx, dy)

    def _resize(self, w, h):
        self._place(None, None, w, h)

    def _screen(self):
        return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)

    # ------------------------------------------------ 交互（js_api → 队列 → 主循环）
    def _on_ready(self):
        self._ready = True
        self._sync_hwnd()
        self._sync_pos()
        if self.on_hello:
            self.on_hello()

    def _on_geometry(self, char, eyes, info=None, ink=None, bubble=None):
        self._char_css = list(char)
        self._ink_css = list(ink) if ink and len(ink) == 4 else list(char)
        self._bubble_css = list(bubble) if bubble and len(bubble) == 4 else [0.0, 0.0, 0.0, 0.0]
        self._eyes_css = list(eyes)
        if info and len(info) >= 5:
            self._screen_css = [float(info[0]), float(info[1])]
            self._dpr = float(info[2]) or 1.0
            self._inner = [float(info[3]), float(info[4])]
        if self._sync_hwnd() is not None and self._inner[0] > 0:
            l, t, ww, hh = self._rect()
            self._scale = ww / self._inner[0]                # 实测 CSS→设备比例（此窗口为 1.0）
            self._pos = [l, t]
        self._apply_region()
        self._report_geom()

    def _dev(self, c):
        s = self._scale
        return [self._pos[0] + c[0] * s, self._pos[1] + c[1] * s, c[2] * s, c[3] * s]

    def geom_win(self):
        """窗口原点（GetWindowRect，设备像素）+ CSS 矩形 × 实测比例。"""
        return self._dev(self._char_css)

    def hit_rect(self):
        """命中矩形：实际绘制内容（透明留白不算），设备像素。"""
        return self._dev(self._ink_css)

    def geom_js(self):
        """对照：JS screenX + rect × dpr。"""
        d, c = self._dpr, self._char_css
        return [(self._screen_css[0] + c[0]) * d, (self._screen_css[1] + c[1]) * d, c[2] * d, c[3] * d]

    def geom_py(self):
        """对照：GetWindowRect + rect × k（k 来自 GetDpiForSystem，DPI-unaware 下是 1.0）。"""
        c = self._char_css
        return [self._pos[0] + c[0] * self.k, self._pos[1] + c[1] * self.k, c[2] * self.k, c[3] * self.k]

    def _report_geom(self):
        if self.on_geometry is None or not self._ready:
            return
        char = self.hit_rect() if self._geom_mode == "win" else self.geom_js()
        s = self._scale if self._geom_mode == "win" else self._dpr
        eyes = [self.geom_win()[0] + (self._eyes_css[0] - self._char_css[0]) * s,
                self.geom_win()[1] + (self._eyes_css[1] - self._char_css[1]) * s]
        self.on_geometry(char, eyes, bool(self.mini))
        if self.on_debug is not None:
            self.on_debug({"css": self._char_css, "scr": self._screen_css + [self._dpr],
                           "inner": self._inner, "scale": self._scale, "pos": self._pos,
                           "hwnd": self._hwnd, "title": self._web_title,
                           "rect": list(self._rect()) if self._hwnd else None,
                           "k": self.k, "mode": self._geom_mode,
                           "win": self.geom_win(), "js": self.geom_js(), "py": self.geom_py(),
                           "ink": self.hit_rect(),
                           "st": self._snap()})

    def _on_press(self, x, y):
        self._sync_pos()
        self._press_pos = (x, y)
        self._press_win = list(self._pos)
        self.pet.poke()
        self.pet.dragging = True
        self._apply_region()

    def _on_drag(self, x, y, sx, sy):
        if not self.pet.dragging:
            return
        if not (user32.GetAsyncKeyState(1) & 0x8000):   # 在窗外松开时页面收不到 mouseup，别让窗口跟一辈子
            self._on_release(x, y, True)
            return
        self._move(self._press_win[0] + (x - sx) * self._scale, self._press_win[1] + (y - sy) * self._scale)
        self._report_geom()

    def _on_release(self, x, y, moved):
        self.pet.dragging = False
        self._apply_region()
        if moved:
            self._snap_edge()
        elif time.time() > self._dbl_until:
            if self.mini:
                self._exit_mini()
            else:
                self.pet.hop()
                self.pet.toggle_bubble()
        self._report_geom()

    def _on_double(self, x, y):
        self.pet.react()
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
        """让 JS 重新量一次包围盒（布局变化后 Python 侧的缓存会过期）。"""
        if self._web is not None and self._ready:
            try:
                self._web.evaluate_js("reportGeometry()")
            except Exception:
                pass

    def loop_tick(self, t: float) -> None:
        self._track_eyes(t)
        self._push(t)

    def _track_eyes(self, t: float) -> None:
        if self.mini or self.pet.dragging or not self._ready or not self._eyes_css:
            self._pupil = [0.0, 0.0]
            self._lean = [0.0, 0.0]
            return
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        s = self._scale
        ex = self._pos[0] + self._eyes_css[0] * s
        ey = self._pos[1] + self._eyes_css[1] * s
        dx, dy = (pt.x - ex) / s, (pt.y - ey) / s
        if math.hypot(dx, dy) < 30:
            tx = ty = 0.0
        else:
            tx = max(-4.0, min(4.0, dx / 40.0))
            ty = max(-4.0, min(4.0, dy / 40.0))
        for i, v in enumerate((tx, ty)):
            self._pupil_f[i] += (v - self._pupil_f[i]) * EYE_LERP
            self._lean_f[i] += (v * 0.5 - self._lean_f[i]) * LEAN_LERP
        self._pupil = [round(self._pupil_f[0], 1), round(self._pupil_f[1], 1)]
        self._lean = [round(self._lean_f[0], 1), round(self._lean_f[1], 1)]

    def _snap(self):
        p, t = self.pet, time.time()
        return [p.state, p.idle_idx, bool(p.mini), bool(p.dragging), p.bubble or "",
                bool(p.bubble_visible), bool(p.pinned), t < p.react_until, t < p.dizzy_until, p.drowsy]

    def _push(self, t: float) -> None:
        if self._web is None or not self._ready:
            return
        blink = t < self._blink_until
        if not blink and t >= self._next_blink:
            self._blink_until = t + 0.14
            self._next_blink = t + random.uniform(4.0, 7.0)
            blink = True
        p = self.pet
        art = p.state
        if t < p.react_until:
            art = "react"
        elif t < p.dizzy_until:
            art = "dizzy"
        elif p.dragging:
            art = "drag"
        sig = (p.state, art, p.idle_idx, p.mini, p.drowsy, tuple(self._pupil), blink,
               tuple(self._lean), p.dragging, p.bubble, p.bubble_visible, p.pinned,
               t < p.react_until, t < p.dizzy_until, t < p.hop_until)
        if sig == self._last_sig:
            return
        self._last_sig = sig
        state = {"state": p.state, "art": art, "idle_idx": p.idle_idx, "mini": bool(p.mini),
                 "side": self.mini,
                 "drowsy": p.drowsy, "pupil": self._pupil, "blink": blink,
                 "lean": self._lean, "dragging": p.dragging,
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
        """贴边 mini：窗口不缩（Win32 最小 200x100 会夹住），整窗推到屏幕外，只留一截角色。"""
        self.mini, self.pet.mini = side, True
        sw = self._screen()[0]
        ww = self._rect()[2]
        hide = int(72 * (1 - MINI_PEEK) * self._scale)
        self._move(-hide if side == 1 else sw - ww + hide, self._pos[1])
        self._sync_pos()
        self._last_sig = None
        self._report_geom()

    def _exit_mini(self):
        self.mini, self.pet.mini = 0, False
        sw = self._screen()[0]
        ww = self._rect()[2]
        self._move(max(0, min(self._pos[0], sw - ww)), self._pos[1])
        self._sync_pos()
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
