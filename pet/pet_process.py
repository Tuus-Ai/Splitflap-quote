"""桌宠独立进程入口：pywebview 主线程 + 状态机 + 渲染 + IPC。

跑：python splitflap_quote.py --pet-worker --pet-port N   （由主程序 spawn）
主线程跑 webview.start()；func 线程跑状态循环 + IPC。
"""

from __future__ import annotations

import ctypes
import os
import os
import time
from ctypes import wintypes

from . import config as pet_config
from .events import EventBus
from .ipc import Client
from .state import PetState
from .window import PetWindow

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
kernel32.OpenProcess.restype = ctypes.c_void_p                 # 不设 restype 会按 32 位 int 截断句柄
kernel32.OpenProcess.argtypes = [ctypes.c_uint32, ctypes.c_bool, ctypes.c_uint32]
kernel32.GetExitCodeProcess.restype = ctypes.c_bool
kernel32.GetExitCodeProcess.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]
kernel32.CloseHandle.argtypes = [ctypes.c_void_p]


def _parent_alive(pid: int) -> bool:
    """父进程还在不在（0 = 没传 / 查不到就当真）。STILL_ACTIVE=259。"""
    if not pid:
        return True
    try:
        h = kernel32.OpenProcess(0x1000, False, pid)   # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        kernel32.CloseHandle(h)
        return code.value == 259
    except Exception:
        return True


def _read_settings() -> dict:
    import json
    import os
    from pathlib import Path
    base = os.environ.get("LOCALAPPDATA") or (Path.home() / ".local" / "state")
    f = Path(base) / "Splitflap-quote" / "settings.json"
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _tlog(msg):
    if os.environ.get("PET_TRACE"):
        try:
            with open(os.path.join(os.environ.get("TEMP", "."), "pet_trace.log"), "a", encoding="utf-8") as f:
                f.write(f"{time.time():.3f} {msg}\n")
        except Exception:
            pass


def _apply_cfg(pet, win, cfg: dict) -> None:
    _tlog(f"apply_cfg enter mini_mode={cfg.get('mini_mode')} visible={cfg.get('visible')}")
    pet.cfg.update(cfg)
    win.cfg = pet.cfg
    if cfg.get("meeting"):
        win.hide()
    elif cfg.get("visible"):
        _tlog("apply_cfg -> win.show()")
        win.show()
        _tlog("apply_cfg <- win.show() 返回")
    else:
        win.hide()
    if cfg.get("mini_mode") and not win.mini:
        _tlog("apply_cfg -> snap_to_nearest_edge()")
        win.snap_to_nearest_edge()
        _tlog("apply_cfg <- snap 返回")
    elif not cfg.get("mini_mode") and win.mini:
        win._exit_mini()
    _tlog("apply_cfg done")


def _loop(win, ipc, bus, pet, parent_pid=0):
    gone_at = None                                     # 主程序没了（连接 EOF）→ 几秒后自己退出，别留孤儿
    last_parent_check = 0.0
    # create_window 的尺寸在 frameless+transparent 下不可靠，start 后强制尺寸/位置
    from .window import CW, CHAR_H, GAP, BUBBLE_H
    win.hide()                                        # 页面没就绪前别露白底
    shown = False
    show_deadline = time.time() + 2.5                 # 兜底：页面迟迟不报 ready 也得显示出来
    if pet.cfg.get("mini_mode"):
        win.snap_to_nearest_edge()
    while True:
        t = time.time()
        for _ in range(20):
            msg = ipc.recv()
            if msg is None:
                break
            k = msg.get("t")
            if k == "ev":
                bus.emit(msg.get("type", ""), msg.get("message", ""), msg.get("symbol", ""),
                         msg.get("level", "info"), **(msg.get("data") or {}))
            elif k == "cfg":
                _apply_cfg(pet, win, msg.get("cfg") or {})
            elif k == "ctrl":
                win.ctrl(msg.get("c"), msg.get("v"))
                if msg.get("c") == "quit":
                    return
        if not shown and (win._ready and win._char_css[2] > 0 or time.time() >= show_deadline):
            shown = True        # 几何也到了（Region 已缩到本体）再显示，别露整窗黑框；到点兜底照显
            if pet.cfg.get("visible") and not pet.cfg.get("meeting"):
                win.show()
        msg = wintypes.MSG()                             # 命中窗的消息泵（func 线程窗口）
        while user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 1):   # PM_REMOVE
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        for ev in bus.drain():
            pet.feed(ev, t)
        win.drain_api()
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        if win._spin.update(t, pt.x, pt.y):
            pet.spin()
        pet.tick(t)
        win.loop_tick(t)
        if int(t * 0.5) != int((t - 0.03) * 0.5):     # 每 2s 量一次几何（窗口可能被系统挪动；evaluate_js 别太频繁）
            win._sync_pos()
            win.ask_geom()
            win._report_geom()
        if ipc.conn is not None and ipc.conn.closed:
            if gone_at is None:
                gone_at = t
            elif t - gone_at > 3.0:
                win.close()
                return
        else:
            gone_at = None
        if t - last_parent_check >= 1.0:               # 兜底：父进程没了也退（不依赖 socket EOF）
            last_parent_check = t
            if not _parent_alive(parent_pid):
                win.close()
                return
        time.sleep(0.03)


def _loop_safe(win, ipc, bus, pet, parent_pid=0):
    """循环要是崩了，窗口不能留着变孤儿：关掉窗口让进程退出。"""
    try:
        _loop(win, ipc, bus, pet, parent_pid)
    except Exception:
        import traceback
        traceback.print_exc()
        win.close()


def run_worker(port: int, parent_pid: int = 0) -> int:
    import webview
    settings = _read_settings()
    cfg = pet_config.load(settings.get("pet"))
    try:                                        # 原版导出的动画覆盖（桌面上的 clawd-animation-overrides-*.json）
        from .overrides import apply as apply_overrides
        override_notes = apply_overrides(cfg, cfg.get("anim_overrides_file", ""))
    except Exception:
        override_notes = []
    bus = EventBus()
    bus.active = True
    pet = PetState(cfg)
    ipc = Client(port)
    win = PetWindow(cfg, pet,
                    on_geometry=lambda c, e, m, w: ipc.send({"t": "geom", "char": c, "eyes": e, "mini": m, "win": w}),
                    on_menu=lambda x, y: ipc.send({"t": "menu", "x": x, "y": y}),
                    on_hello=lambda: ipc.send({"t": "hello", "overrides": override_notes}),
                    on_debug=lambda d: ipc.send({"t": "dbg", **d}),
                    on_cfg_set=lambda k, v: ipc.send({"t": "cfg_set", "key": k, "value": v}))
    win.create()
    sink = None
    if cfg.get("sink_port"):
        try:
            from .sink import start as sink_start
            sink = sink_start(bus, cfg["sink_port"])
        except Exception:
            sink = None
    _tlog("run_worker -> webview.start")
    webview.start(_loop_safe, (win, ipc, bus, pet, parent_pid))
    _tlog("run_worker <- webview.start 返回")
    if sink is not None:
        sink.shutdown()
    ipc.close()
    return 0
