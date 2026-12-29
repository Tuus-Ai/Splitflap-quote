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
user32.SetWindowPos.argtypes = [ctypes.c_void_p, ctypes.c_void_p] + [ctypes.c_int] * 4 + [ctypes.c_uint]

GWL_EXSTYLE = -20
GWL_WNDPROC = -4
WM_NCHITTEST = 0x0084
HTTRANSPARENT = -1
HTCLIENT = 1
WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_uint,
                             ctypes.c_ssize_t, ctypes.c_ssize_t)
user32.CallWindowProcW.restype = ctypes.c_ssize_t
user32.CallWindowProcW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint,
                                   ctypes.c_ssize_t, ctypes.c_ssize_t]
user32.SetWindowLongPtrW.restype = ctypes.c_void_p
user32.SetWindowLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
LWA_COLORKEY = 0x00000001
LWA_ALPHA = 0x00000002
WS_POPUP = 0x80000000
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_LBUTTONDBLCLK = 0x0203
WM_RBUTTONDOWN = 0x0204
WM_MOUSEMOVE = 0x0200
WM_SETCURSOR = 0x0020
IDC_HAND = 32649
IDC_ARROW = 32512
user32.SetCapture.argtypes = [ctypes.c_void_p]
user32.ReleaseCapture.restype = ctypes.c_bool
user32.CreateWindowExW.restype = ctypes.c_void_p
user32.CreateWindowExW.argtypes = [ctypes.c_uint, ctypes.c_wchar_p, ctypes.c_wchar_p,
                                   ctypes.c_uint] + [ctypes.c_int] * 4 + [ctypes.c_void_p] * 3 + [ctypes.c_void_p]
user32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
user32.MoveWindow.argtypes = [ctypes.c_void_p] + [ctypes.c_int] * 4 + [ctypes.c_bool]
user32.LoadCursorW.restype = ctypes.c_void_p
user32.LoadCursorW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
user32.SetCursor.argtypes = [ctypes.c_void_p]
user32.SetLayeredWindowAttributes.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_byte, ctypes.c_uint]
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_NOCOPYBITS = 0x0100
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
SWP_FRAMECHANGED = 0x0020

CW = 336                      # 画布宽（CSS px）：要放得下原版那种宽气泡
CHAR_H = 178                  # 角色区高（SVG viewBox 45x45 按高缩放，角色约占 1/3）
BUBBLE_H = 50                 # 气泡区高（2 行 + 内边距 + 尾巴）
GAP = 6
TOP_PAD = 22                  # 头顶留白：问号 / 金星往上溢时不被窗口上沿裁掉
EYE_LERP = 0.5
# 各状态上方外溢高度（CSS px，×scale 后为设备像素）：问号/金星/电脑在头顶，
# 空闲态只有很小的余量 —— 否则区域里空着一块，透出窗口背景（黑/白框）
_OVERFLOW_TOP = {
    "clawd-dizzy.svg": 110,
    "clawd-working-typing.svg": 90,
    "clawd-working-building.svg": 80,
    "clawd-headphones-groove.svg": 60,
    "clawd-react-double.svg": 60,
    "clawd-react-double-jump.svg": 60,
    "clawd-react-annoyed.svg": 60,
    "clawd-react-left.svg": 40,
    "clawd-react-right.svg": 40,
    "clawd-notification.svg": 40,
    "clawd-error.svg": 40,
    "clawd-idle-bubble.svg": 30,
    "clawd-idle-reading.svg": 30,
    "clawd-idle-look.svg": 20,
}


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
    def __init__(self, cfg: dict, pet, on_geometry=None, on_menu=None, on_hello=None,
                 on_debug=None, on_cfg_set=None):
        self.cfg, self.pet = cfg, pet
        self.on_geometry, self.on_menu, self.on_hello = on_geometry, on_menu, on_hello
        self.on_debug, self.on_cfg_set = on_debug, on_cfg_set
        self.k = dpi_scale()               # 只给 SpinWatch 的像素阈值用
        self.mini = 0
        self._mini_pending = None          # 刚进 mini：等 JS 量到新帧的命中矩形再算落点
        self._pre_mini_pos = None          # 进 mini 前的窗口坐标（解锁时滑回这里）
        self._mini_anim = None             # 平移动画 {x0,y0,x1,y1,t0,dur}
        self._peek = False                 # mini 探头中（招手 + 眨眼）
        self._peek_block = False           # 这次悬停已经缩回去了，不再探头
        self._peek_until = 0.0
        self._cursor = (0, 0)
        self._last_cursor = None
        self._last_move_t = -99.0          # 上次鼠标移动的时刻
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
        self._input_on = True              # 菜单开着时主程序会关掉（点桌面关菜单不算交互）
        self._dbl_until = 0.0
        self._clicks: list[float] = []
        self._art_now = ""
        self._last_sig = None
        self._drag_expanded = False        # 拖拽不放全窗（靠鼠标捕获），保持本体区域不露桌面
        self._wndproc = None               # WM_NCHITTEST 子类化：空白区穿透（命中窗方案下显示窗全透，这个只兜底）
        self._transparency_done = False    # 透明只设一次
        self._hit_hwnd = None              # 独立命中窗：不可见、只覆盖本体+气泡、接收鼠标
        self._hit_wndproc = None
        self._old_hit_wndproc = None
        self._press_sx = 0
        self._press_sy = 0
        self._old_wndproc = None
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
<style>body{{--char-h:{CHAR_H}px;--top-pad:{TOP_PAD}px}}{css}</style></head><body>
<div id="wrap"><div id="stage"></div>
<div id="bubble"><div class="body" id="bubble-body"></div><div class="pin" id="bubble-pin">📌</div></div></div>
{''.join(tpl)}
<script>window.PET = {conf};</script>
<script>{js}</script></body></html>"""

    def create(self) -> None:
        """在主线程调用：创建 webview 窗口 + 独立命中窗。"""
        import webview
        self._web = webview.create_window(
            self._web_title, html=self._build_html(),
            width=CW + self._nc[0], height=TOP_PAD + CHAR_H + GAP + BUBBLE_H + self._nc[1],
            x=200, y=200,
            frameless=True, transparent=True, on_top=True, hidden=True, js_api=self._api)

    # ------------------------------------------------ 位置
    def _sync_hwnd(self):
        """按标题精确找窗口（每次都找：pywebview 可能重建句柄，缓存的 hwnd 会失效）。
        每次都补 WS_EX_TOOLWINDOW|WS_EX_NOACTIVATE：pywebview/WinForms 显示窗口时会重置样式，
        只设一次的话 ALT-TAB / 任务栏又会出现桌宠窗口项。"""
        h = user32.FindWindowW(None, self._web_title)
        if h:
            self._hwnd = h
            if self._wndproc is None:
                self._wndproc = WNDPROC(self._wnd_proc)
                self._old_wndproc = user32.SetWindowLongPtrW(
                    h, GWL_WNDPROC, ctypes.cast(self._wndproc, ctypes.c_void_p))
            if not self._transparency_done:
                self._transparency_done = True
                threading.Thread(target=self._apply_colorkey, args=(h,), daemon=True).start()
            try:
                ex = user32.GetWindowLongW(h, GWL_EXSTYLE)
                if not (ex & WS_EX_TOOLWINDOW) or not (ex & WS_EX_NOACTIVATE):
                    user32.SetWindowLongW(h, GWL_EXSTYLE,
                                          ex | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)
                    user32.SetWindowPos(h, None, 0, 0, 0, 0,
                                        SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER |
                                        SWP_NOACTIVATE | SWP_FRAMECHANGED)
            except Exception:
                pass
        return self._hwnd

    def _apply_colorkey(self, hwnd):
        """显示/命中分离（等价原版 Electron 的分层窗口）：
        显示窗 = pywebview 窗口：TransparencyKey 把 Form 底（240）真透明（换壁纸也不露矩形），
                  加 WS_EX_TRANSPARENT 全穿透（不接鼠标）。
        命中窗 = 独立 Win32 窗：LWA_ALPHA(1) 几乎不可见，只覆盖本体+气泡，接收鼠标，
                  事件直接喂给 _on_press/_on_drag/_on_release。
        这样色键只影响显示（本来就不接鼠标），命中完全由命中窗管，互不干扰。"""
        try:
            import clr
            clr.AddReference("System.Drawing")
            from System.Drawing import Color
            from System.Windows.Forms import MethodInvoker
            from webview.platforms.winforms import BrowserView
            form = BrowserView.instances.get(self._web.uid)
            if form is None:
                return
            c = Color.FromArgb(38, 38, 38)

            def _set():
                form.BackColor = c
                self._tlog("form BackColor=38 已设")

            if form.InvokeRequired:
                form.Invoke(MethodInvoker(_set))
            else:
                _set()
            # 分层 + alpha 255：让 SupportsTransparentBackColor 的逐像素透明生效（不抠命中）
            ex = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex | WS_EX_LAYERED)
            user32.SetLayeredWindowAttributes(hwnd, 0, 255, LWA_ALPHA)
            self._tlog("display LAYERED+alpha255 已设")
        except Exception as e:
            self._tlog(f"form transparency 失败: {e}")

    def _create_hit_window(self):
        """独立命中窗：不可见，只覆盖本体+气泡，鼠标事件直接喂给交互处理器。
        func 线程懒创建（主线程创建的窗口，跨线程 MoveWindow 会挂；func 线程常驻不销毁）。"""
        if self._hit_hwnd is not None:
            return
        try:
            self._hit_hwnd = user32.CreateWindowExW(
                WS_EX_LAYERED | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE,
                "STATIC", "", WS_POPUP, 0, 0, 10, 10, None, None, None, None)
            user32.SetLayeredWindowAttributes(self._hit_hwnd, 0, 1, LWA_ALPHA)   # alpha 1：看不见但能收鼠标
            user32.ShowWindow(self._hit_hwnd, 5)                                 # SW_SHOW：不显示就不收鼠标
            self._hit_wndproc = WNDPROC(self._hit_proc)
            self._old_hit_wndproc = user32.SetWindowLongPtrW(
                self._hit_hwnd, GWL_WNDPROC, ctypes.cast(self._hit_wndproc, ctypes.c_void_p))
            self._tlog(f"命中窗已创建 hwnd={hex(self._hit_hwnd or 0)} 老proc={hex(self._old_hit_wndproc or 0)}")
        except Exception as e:
            self._tlog(f"命中窗创建失败: {e}")

    def _hit_proc(self, hwnd, msg, wparam, lparam):
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        import os as _os
        if _os.environ.get("PET_TRACE"):
            try:
                with open(_os.path.join(_os.environ.get("TEMP", "."), "pet_trace.log"), "a", encoding="utf-8") as f:
                    f.write(f"{time.time():.3f} hit_proc msg=0x{msg:x} at {pt.x},{pt.y}\n")
            except Exception:
                pass
        try:
            if msg == WM_LBUTTONDOWN:
                self._press_sx, self._press_sy = pt.x, pt.y
                self._on_press(pt.x, pt.y)
                user32.SetCapture(hwnd)
                return 0
            if msg == WM_MOUSEMOVE:
                if self.pet.dragging:
                    self._on_drag(pt.x, pt.y, self._press_sx, self._press_sy)
                return 0
            if msg == WM_LBUTTONUP:
                moved = abs(pt.x - self._press_sx) + abs(pt.y - self._press_sy) > 3
                self._on_release(pt.x, pt.y, moved)
                user32.ReleaseCapture()
                return 0
            if msg == WM_RBUTTONDOWN:
                return 0                                  # pet 右键不弹菜单
            if msg == WM_SETCURSOR:
                user32.SetCursor(user32.LoadCursorW(None, IDC_HAND))
                return 1
        except Exception:
            pass
        if self._old_hit_wndproc is not None:
            return user32.CallWindowProcW(self._old_hit_wndproc, hwnd, msg, wparam, lparam)
        return 0

    def _sync_hit_window(self):
        """命中窗跟着本体+气泡走（拖拽/平移/mini 后都在 loop 里刷）。"""
        if self._hit_hwnd is None:
            self._create_hit_window()             # func 线程懒创建
            if self._hit_hwnd is None:
                return
        bx, by, bw, bh = self.hit_rect()
        if bw <= 0 or bh <= 0:
            return
        x0, y0 = int(bx) - 6, int(by) - 6
        x1, y1 = int(bx + bw) + 6, int(by + bh) + 6
        if self.pet.bubble_visible and not self.mini:
            l, t, w, h = self._dev(self._bubble_css)
            x0, y0 = min(x0, int(l)), min(y0, int(t))
            x1, y1 = max(x1, int(l + w)), max(y1, int(t + h))
        import os as _os
        if _os.environ.get("PET_TRACE"):
            with open(_os.path.join(_os.environ.get("TEMP", "."), "pet_trace.log"), "a", encoding="utf-8") as f:
                f.write(f"{time.time():.3f} sync_hit ({x0},{y0}) {x1-x0}x{y1-y0}\n")
        user32.MoveWindow(self._hit_hwnd, x0, y0, max(4, x1 - x0), max(4, y1 - y0), True)
        user32.SetWindowPos(self._hit_hwnd, -1, 0, 0, 0, 0,
                            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)   # 保持在最顶，盖在显示窗上

    def _interactive_at(self, x: int, y: int) -> bool:
        """鼠标在本体 / 可见气泡内才算可交互；空白/外溢/透明返回 False → 穿透。拖拽中全窗响应。"""
        if self._drag_expanded:
            return True
        l, t, w, h = self.hit_rect()
        if w > 0 and l <= x <= l + w and t <= y <= t + h:
            return True
        if self.pet.bubble_visible and not self.mini:
            l, t, w, h = self._dev(self._bubble_css)
            if w > 0 and l <= x <= l + w and t <= y <= t + h:
                return True
        return False

    def _wnd_proc(self, hwnd, msg, wparam, lparam):
        if msg == WM_NCHITTEST:
            x = lparam & 0xFFFF
            y = (lparam >> 16) & 0xFFFF
            if not self._interactive_at(x, y):
                return HTTRANSPARENT            # 穿透到后方窗口
        if self._old_wndproc is not None:
            return user32.CallWindowProcW(self._old_wndproc, hwnd, msg, wparam, lparam)
        return 0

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
            if not getattr(self, "_scale_logged", False):
                self._scale_logged = True
                self._tlog(f"geometry: inner={self._inner} scale={self._scale:.3f} win={ww}x{hh} "
                           f"hit_css={[round(v,1) for v in self._hit_css]} pos={self._pos}")
        if self._mini_pending and self._hit_css[2] > 0:      # 新帧量到了，开始平移贴边
            side, self._mini_pending = self._mini_pending, None
            tgt = self._mini_target(side)
            if tgt:
                self._slide_to(*tgt, self.cfg["theme"]["mini"].get("slide_sec", 0.35))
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
        self.on_geometry(self.hit_rect(), eyes, bool(self.mini), self.geom_win())
        if self.on_debug is not None:
            self.on_debug({"css": self._char_css, "inner": self._inner, "scale": self._scale,
                           "pos": self._pos, "title": self._web_title, "art": self._art_now,
                           "rect": list(self._rect()) if self._hwnd else None,
                           "hit": self.hit_rect(), "st": self._snap()})

    def _on_press(self, x, y):
        if not self._input_on:
            return
        self._sync_pos()
        self._press_win = list(self._pos)
        now = time.time()
        self._clicks = [t for t in self._clicks if now - t < 1.5] + [now]
        self.pet.poke()
        self.pet.dragging = True
        # 不放全窗：按下时 WebView2 已 SetCapture，拖拽事件靠捕获送达；放全窗会透出整窗桌面（白块）

    def _end_stuck_drag(self):
        """在窗外松开时页面收不到 mouseup：左键已经不在按着，就别让窗口跟一辈子。"""
        if self.pet.dragging and not (user32.GetAsyncKeyState(1) & 0x8000):
            self.pet.dragging = False
            self._drag_expanded = False
            self._apply_region()
            self._report_geom()

    def _on_drag(self, x, y, sx, sy):
        if not self._input_on or not self.pet.dragging or self.mini:      # 吸附态不跟着拖（点一下才解锁）
            return
        self._end_stuck_drag()
        if not self.pet.dragging:
            return
        self._place(self._press_win[0] + (x - sx) * self._scale,
                    self._press_win[1] + (y - sy) * self._scale)
        self._report_geom()

    def _on_release(self, x, y, moved):
        if not self._input_on:
            return
        self.pet.dragging = False
        self._drag_expanded = False
        self._apply_region()
        if self.mini:
            if not moved:                          # 点 mini → 解锁极简，滑回原位
                self._exit_mini(unlock=True)
        elif not moved:                            # 普通态拖到边缘不再自动吸附
            if len(self._clicks) >= 3:             # 1.5 秒内连点三次：烦了
                self._clicks.clear()
                self.pet.react("annoyed")
            elif time.time() > self._dbl_until:    # 双击的第二下不重复处理
                self._click_react(x)
                self.pet.toggle_bubble()
        self._report_geom()

    def _click_react(self, x):
        """单击：点左半 / 右半分别播 click_left / click_right。"""
        c = self._char_css
        mid = self._pos[0] + (c[0] + c[2] / 2) * self._scale
        self.pet.react("click_left" if x * self._scale < mid else "click_right")

    def _on_double(self, x, y):
        if not self._input_on:
            return
        self.pet.react("double")
        self._dbl_until = time.time() + 0.4

    def _on_pin(self):
        if self._input_on:
            self.pet.toggle_pin()

    def _on_menu(self, x, y):
        if self.on_menu:                     # 右键要一直上报：菜单开着时再右键 = 关菜单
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
        """窗口区域 = 角色本体 + 上方外溢余量（问号/金星/电脑）+ 气泡。
        不再用整个 SVG 元素框：红框空白角不属窗口，点击真正穿透到后方。
        外溢动画在余量内照常渲染；命中/光标仍只看本体（hit_rect）。"""
        if self._hwnd is None or not self._ready:
            return
        l, t, ww, hh = self._rect()
        bx, by, bw, bh = self.hit_rect()
        if bw <= 0 or bh <= 0:
            return
        s = self._scale
        top = int(_OVERFLOW_TOP.get(self._art_now, 8) * s)   # 空闲只留 8px，外溢动画才加高
        side = int(10 * s)
        bottom = int(6 * s)
        rects = [(max(0, int(bx - l) - side), max(0, int(by - t) - top),
                  min(ww, int(bx - l + bw) + side), min(hh, int(by - t + bh) + bottom))]
        if self.pet.bubble_visible and not self.mini:
            x, y, w, h = self._dev(self._bubble_css)
            rects.append((max(0, int(x - l)), max(0, int(y - t)),
                          min(ww, int(x - l + w)), min(hh, int(y - t + h))))
        if self._drag_expanded:                     # 拖拽真动了才放全窗
            rects.append((0, 0, ww, hh))
        key = tuple(tuple(v // 4 for v in r) for r in rects)   # 4px 量化：浮点漂移别频繁重设区域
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
        self._poll_cursor(t)
        self._tick_mini(t)
        self._tick_peek(t)
        self._track_eyes(t)
        self._push(t)

    def _poll_cursor(self, t: float) -> None:
        """记录鼠标位置；动了就通知状态机打断自动表情（随机 idle / 彩蛋 / 打盹）。"""
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        cur = (pt.x, pt.y)
        if self._last_cursor is not None and cur != self._last_cursor:
            self._last_move_t = t
            self.pet.mouse_moved(t)
        self._last_cursor = cur
        self._cursor = cur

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
                bool(p.bubble_visible), bool(p.pinned), t < p.react_until, t < p.dizzy_until,
                p.drowsy, bool(self._peek), bool(self._mini_anim), self._art_now,
                round(t - self._last_move_t, 1)]

    def _mini_art(self, t: float) -> str:
        """吸附态造型：默认「伸手 idle」；只有真发了任务事件才切对应表情。"""
        fr, p = self.cfg["theme"]["mini"]["frames"], self.pet
        if self._mini_anim and self.mini and self._pre_mini_pos is not None and not self._peek:
            return fr.get("enter") or fr["idle"]              # 滑向边缘 / 滑回原位时
        if self._peek:
            return fr.get("peek") or fr["idle"]               # 探头：招手 + 眨眼
        if t - self._last_move_t < float(self.cfg.get("move_hold_sec") or 1.2):
            return fr["idle"]                                 # 鼠标在动：保持跟随
        if p.state == "sleeping" or p.drowsy:
            return fr.get("sleeping") or fr["idle"]
        if p.state in ("approval", "error"):
            return fr.get("alert") or fr["idle"]
        if p.state == "success":
            return fr.get("happy") or fr["idle"]
        if p.busy_level > 0 and p.state in ("thinking", "working", "editing"):
            return fr.get("working") or fr["idle"]
        return fr["idle"]

    def _art(self, t: float) -> tuple[str, bool]:
        """当前该显示哪个 SVG、要不要镜像（原版 idle-bubble 靠右时翻转）。"""
        th, p = self.cfg["theme"], self.pet
        if self.mini:
            return self._mini_art(t), False
        fr = th["frames"]
        if t < p.dizzy_until:
            return fr.get("dizzy") or fr["idle"], False
        if p.dragging:
            return fr.get("drag") or fr["idle"], False
        if p.stage:                                   # 睡眠过渡：哈欠 / 倒下 / 醒来
            return fr.get(p.stage) or fr["idle"], False
        if t < p.react_until:                          # 原版 reactions
            r = th["reactions"].get(p.react_kind) or {}
            files = r.get("files") or []
            if files:                                  # 双击有两张：按进度换
                span = max(0.1, p.react_until - p.react_at)
                i = min(len(files) - 1, int((t - p.react_at) / span * len(files)))
                return files[i], False
        if p.state == "working":                       # 原版 workingTiers
            for tier in th.get("working_tiers") or []:
                if p.busy_level >= tier["min"]:
                    return tier["file"], False
        # 自动表情（随机 idle / 彩蛋 / 打盹）：鼠标在动时不切，正在播的也打断回 follow
        auto, mirror = None, False
        if p.drowsy:
            auto = fr.get("drowsy") or fr["sleeping"]
        elif p.egg:
            auto = p.egg
        elif p.state == "idle" and p.idle_idx:
            a = (th.get("idle_animations") or [])[p.idle_idx - 1]
            auto = a["file"]
            mirror = bool(a.get("mirror_on_right")) and self._pos[0] > self._screen()[0] / 2
        if auto:
            moving = t - self._last_move_t < float(self.cfg.get("move_hold_sec") or 1.2)
            return (fr["idle"], False) if moving else (auto, mirror)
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
                 "bubble_mode": self.cfg.get("bubble", "brief"),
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
        elif c == "input":
            self._input_on = bool(v)
        elif c == "topmost":
            self.set_topmost(bool(v))
        elif c == "quit":
            self.close()

    def snap_to_nearest_edge(self):
        """极简只由菜单开关控制：滑到离当前位置更近的那一边。"""
        self._enter_mini()

    def _tlog(self, msg):
        import os as _os
        if _os.environ.get("PET_TRACE"):
            try:
                with open(_os.path.join(_os.environ.get("TEMP", "."), "pet_trace.log"), "a", encoding="utf-8") as f:
                    f.write(f"{time.time():.3f} [win] {msg}\n")
            except Exception:
                pass

    def _enter_mini(self, side=None):
        """极简：从当前位置平滑滑到更近的一边（不缩放），贴边后换成 mini 造型。"""
        if self.mini:
            return
        sw = self._screen()[0]
        if side is None:
            side = 1 if self._pos[0] + self._rect()[2] / 2 < sw / 2 else 2
        self._pre_mini_pos = list(self._pos)           # 解锁时滑回这里
        self.mini, self.pet.mini = side, True
        self._peek = self._peek_block = False
        self._mini_pending = side                      # 等 mini 帧的命中矩形回来再算落点
        self._last_sig = None
        self._tlog(f"enter_mini side={side} pending")
        self._report_geom()

    def _mini_target(self, side: int, reveal: float | None = None):
        """mini 的窗口落点：把角色的 ratio 部分推出屏幕（同一尺寸裁切，窗口不缩）。"""
        l, t, ww, hh = self._rect()
        hx, hy, hw, hh2 = self.hit_rect()
        if hw <= 0:
            return None
        m = self.cfg["theme"]["mini"]
        hide = hw * (m["offset_ratio"] if reveal is None else reveal)
        sw = self._screen()[0]
        x = -hide - (hx - l) if side == 1 else sw + hide - hw - (hx - l)
        return int(x), t

    def _slide_to(self, x: int, y: int, sec: float) -> None:
        self._mini_anim = {"x0": self._pos[0], "y0": self._pos[1], "x1": int(x), "y1": int(y),
                           "t0": time.time(), "dur": max(0.05, float(sec))}
        self._tlog(f"slide_to {x},{y}")

    def _tick_mini(self, t: float) -> None:
        a = self._mini_anim
        if not a:
            return
        k = min(1.0, (t - a["t0"]) / a["dur"])
        e = 1.0 - (1.0 - k) ** 3                       # ease-out
        self._place(a["x0"] + (a["x1"] - a["x0"]) * e, a["y0"] + (a["y1"] - a["y0"]) * e)
        if k >= 1.0:
            self._mini_anim = None
            self._last_sig = None                      # 动画结束 → 换回稳态造型

    def _tick_peek(self, t: float) -> None:
        """mini 探头：鼠标靠近就探出来一大截（招手 + 眨眼）；没点就缩回吸附态。"""
        if not self.mini or self._mini_anim or not self._ready:
            return
        m = self.cfg["theme"]["mini"]
        hx, hy, hw, hh = self.hit_rect()
        cx, cy = self._cursor
        near = (hx - 140 <= cx <= hx + hw + 140 and hy - 140 <= cy <= hy + hh + 140)
        if not near:
            self._peek_block = False                  # 离开后下次还能再探头
        if self._peek:
            if near and t < self._peek_until:
                return                                # 还在探头
            self._peek = False
            self._peek_block = near                   # 悬着没点 → 这次悬停不再探头
            tgt = self._mini_target(self.mini)
            if tgt:
                self._slide_to(*tgt, m.get("peek_slide_sec", 0.25))
            self._last_sig = None
            return
        if not near or self._peek_block:
            return
        self._peek = True
        self._peek_until = t + float(m.get("peek_sec", 4.0))
        tgt = self._mini_target(self.mini, reveal=float(m.get("peek_reveal", 0.12)))
        if tgt:
            self._slide_to(*tgt, m.get("peek_slide_sec", 0.25))
        self._last_sig = None

    def _enter_mini(self, side=None):
        """极简：从当前位置平滑滑到更近的一边（不缩放），贴边后换成 mini 造型。"""
        if self.mini:
            return
        sw = self._screen()[0]
        if side is None:
            side = 1 if self._pos[0] + self._rect()[2] / 2 < sw / 2 else 2
        self._pre_mini_pos = list(self._pos)           # 解锁时滑回这里
        self.mini, self.pet.mini = side, True
        self._peek = self._peek_block = False
        self._mini_pending = side                      # 等 mini 帧的命中矩形回来再算落点
        self._last_sig = None
        self._report_geom()

    def _mini_target(self, side: int, reveal: float | None = None):
        """mini 的窗口落点：把角色的 ratio 部分推出屏幕（同一尺寸裁切，窗口不缩）。"""
        l, t, ww, hh = self._rect()
        hx, hy, hw, hh2 = self.hit_rect()
        if hw <= 0:
            return None
        m = self.cfg["theme"]["mini"]
        hide = hw * (m["offset_ratio"] if reveal is None else reveal)
        sw = self._screen()[0]
        x = -hide - (hx - l) if side == 1 else sw + hide - hw - (hx - l)
        return int(x), t

    def _slide_to(self, x: int, y: int, sec: float) -> None:
        self._mini_anim = {"x0": self._pos[0], "y0": self._pos[1], "x1": int(x), "y1": int(y),
                           "t0": time.time(), "dur": max(0.05, float(sec))}

    def _tick_mini(self, t: float) -> None:
        a = self._mini_anim
        if not a:
            return
        k = min(1.0, (t - a["t0"]) / a["dur"])
        e = 1.0 - (1.0 - k) ** 3                       # ease-out
        self._place(a["x0"] + (a["x1"] - a["x0"]) * e, a["y0"] + (a["y1"] - a["y0"]) * e)
        if k >= 1.0:
            self._mini_anim = None
            self._last_sig = None                      # 动画结束 → 换回稳态造型

    def _tick_peek(self, t: float) -> None:
        """mini 探头：鼠标靠近就探出来一大截（招手 + 眨眼）；没点就缩回吸附态。"""
        if not self.mini or self._mini_anim or not self._ready:
            return
        m = self.cfg["theme"]["mini"]
        hx, hy, hw, hh = self.hit_rect()
        cx, cy = self._cursor
        near = (hx - 140 <= cx <= hx + hw + 140 and hy - 140 <= cy <= hy + hh + 140)
        if not near:
            self._peek_block = False                  # 离开后下次还能再探头
        if self._peek and (not near or t >= self._peek_until):
            self._peek = not near and False or False
            self._peek = False
            self._peek_block = near                   # 悬着没点 → 这次悬停不再探头
            tgt = self._mini_target(self.mini)
            if tgt:
                self._slide_to(*tgt, m.get("peek_slide_sec", 0.25))
            self._last_sig = None
            return
        if self._peek or self._peek_block or not near:
            return
        self._peek = True
        self._peek_until = t + float(m.get("peek_sec", 4.0))
        tgt = self._mini_target(self.mini, reveal=float(m.get("peek_reveal", 0.12)))
        if tgt:
            self._slide_to(*tgt, m.get("peek_slide_sec", 0.25))
        self._last_sig = None

    def _exit_mini(self, unlock: bool = False):
        """退出极简：滑回开启极简前的位置，恢复完整角色；unlock 时让主程序取消勾选并落盘。"""
        if not self.mini:
            return
        self.mini, self.pet.mini = 0, False
        self._peek = self._peek_block = False
        self._mini_pending = None
        self.pet.hide_bubble()                      # 展开后不留气泡残留
        back, self._pre_mini_pos = self._pre_mini_pos, None
        if not back:
            sw, ww = self._screen()[0], self._rect()[2]
            back = [max(0, min(self._pos[0], sw - ww)), self._pos[1]]
        self._slide_to(back[0], back[1], 0.25)
        self._last_sig = None
        if unlock and self.on_cfg_set:
            self.on_cfg_set("mini_mode", False)
        self._report_geom()

    def set_topmost(self, on: bool):
        """菜单开着时把桌宠窗口降下来（去 WS_EX_TOPMOST），菜单关了再恢复，别用 hide（会闪）。"""
        if self._sync_hwnd() is None:
            return
        try:
            ex = user32.GetWindowLongW(self._hwnd, GWL_EXSTYLE)
            if on:
                ex |= 0x8                            # WS_EX_TOPMOST
            else:
                ex &= ~0x8
            user32.SetWindowLongW(self._hwnd, GWL_EXSTYLE, ex)
            user32.SetWindowPos(self._hwnd, (-1 if on else -2), 0, 0, 0, 0,
                                SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED)
        except Exception:
            pass

    def show(self):
        self._tlog("win.show() enter")
        try:
            if self._web is not None:
                self._web.show()
        except Exception:
            pass
        self._tlog("win.show() done")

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
