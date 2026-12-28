"""桌宠独立进程入口：pywebview 主线程 + 状态机 + 渲染 + IPC。

跑：python splitflap_quote.py --pet-worker --pet-port N   （由主程序 spawn）
主线程跑 webview.start()；func 线程跑状态循环 + IPC。
"""

from __future__ import annotations

import ctypes
import os
import time
from ctypes import wintypes

from . import config as pet_config
from .events import EventBus
from .ipc import Client
from .state import PetState
from .window import PetWindow

user32 = ctypes.windll.user32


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


def _apply_cfg(pet, win, cfg: dict) -> None:
    pet.cfg.update(cfg)
    win.cfg = pet.cfg
    if cfg.get("meeting"):
        win.hide()
    elif cfg.get("visible"):
        win.show()
    else:
        win.hide()
    if cfg.get("mini_mode") and not win.mini:
        win.snap_to_nearest_edge()
    elif not cfg.get("mini_mode") and win.mini:
        win._exit_mini()


def _loop(win, ipc, bus, pet):
    gone_at = None                                     # 主程序没了（连接 EOF）→ 几秒后自己退出，别留孤儿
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
        if not shown and (win._ready or time.time() >= show_deadline):
            shown = True                             # JS 报 ready（或兜底到点）再按配置显示
            if pet.cfg.get("visible") and not pet.cfg.get("meeting"):
                win.show()
        for ev in bus.drain():
            pet.feed(ev, t)
        win.drain_api()
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        if win._spin.update(t, pt.x, pt.y):
            pet.spin()
        pet.tick(t)
        win.loop_tick(t)
        if int(t * 2) != int((t - 0.03) * 2):        # 每 0.5s 重报一次几何（窗口可能被系统挪动）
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
        time.sleep(0.03)


def _loop_safe(win, ipc, bus, pet):
    """循环要是崩了，窗口不能留着变孤儿：关掉窗口让进程退出。"""
    try:
        _loop(win, ipc, bus, pet)
    except Exception:
        import traceback
        traceback.print_exc()
        win.close()


def run_worker(port: int) -> int:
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
                    on_geometry=lambda c, e, m: ipc.send({"t": "geom", "char": c, "eyes": e, "mini": m}),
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
    webview.start(_loop_safe, (win, ipc, bus, pet))
    if sink is not None:
        sink.shutdown()
    ipc.close()
    return 0
