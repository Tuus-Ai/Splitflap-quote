"""PetClient：主程序侧的桌宠客户端（替代旧的 PetWindow）。

主程序不 import pywebview / 不开线程（除了这里的收包线程）。spawn 桌宠进程，通过 IPC 通信。
命中用桌宠进程回传的角色包围盒（缓存矩形）。
"""

from __future__ import annotations

import subprocess
import sys
import threading
import time

from . import ipc


class PetClient:
    def __init__(self, cfg: dict, on_menu=None, on_cfg_set=None):
        self.cfg = cfg
        self.on_menu = on_menu
        self.on_cfg_set = on_cfg_set      # 桌宠进程改了设置（比如点 mini 解锁极简）时回调主程序
        self.mini = 0
        self._char = [0.0, 0.0, 0.0, 0.0]
        self._server = ipc.Server()
        self._server.start()
        self._proc = None
        self._running = True
        self._start_worker()
        threading.Thread(target=self._recv_loop, daemon=True).start()

    def _start_worker(self):
        if getattr(sys, "frozen", False):
            cmd = [sys.executable, "--pet-worker", "--pet-port", str(self._server._port)]
        else:
            cmd = [sys.executable, sys.argv[0], "--pet-worker", "--pet-port", str(self._server._port)]
        try:
            self._proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            self._proc = None

    def _recv_loop(self):
        while self._running:
            msg = self._server.recv()
            if msg is None:
                time.sleep(0.03)
                continue
            k = msg.get("t")
            if k == "geom":
                self._char = list(msg.get("char") or [0, 0, 0, 0])
                self.mini = 1 if msg.get("mini") else 0
            elif k == "menu" and self.on_menu is not None:
                self.on_menu(int(msg.get("x", 0)), int(msg.get("y", 0)))
            elif k == "cfg_set" and self.on_cfg_set is not None:
                self.on_cfg_set(msg.get("key"), msg.get("value"))

    # ------------------------------------------------ 主程序调用
    def emit(self, type, message="", symbol="", level="info", **data):
        self._server.send({"t": "ev", "type": type, "message": message,
                           "symbol": symbol, "level": level, "data": data})

    def set_cfg(self, cfg: dict):
        self._server.send({"t": "cfg", "cfg": cfg})

    def hit(self, x: int, y: int) -> bool:
        l, t, w, h = self._char
        return w > 0 and l <= x <= l + w and t <= y <= t + h

    def set_input(self, on: bool):
        """菜单开着时关掉桌宠的鼠标响应（点桌面关菜单不该触发它的交互）。"""
        self._server.send({"t": "ctrl", "c": "input", "v": bool(on)})

    def show(self):
        self._server.send({"t": "ctrl", "c": "show"})

    def hide(self):
        self._server.send({"t": "ctrl", "c": "hide"})

    def snap_to_nearest_edge(self):
        self._server.send({"t": "ctrl", "c": "mini", "v": True})

    def _exit_mini(self):
        self._server.send({"t": "ctrl", "c": "mini", "v": False})

    def close(self):
        self._running = False
        self._server.send({"t": "ctrl", "c": "quit"})
        time.sleep(0.2)
        if self._proc is not None:
            try:
                self._proc.terminate()
            except OSError:
                pass
            self._proc = None
        self._server.stop()
