"""PetClient：主程序侧的桌宠客户端（替代旧的 PetWindow）。

主程序不 import pywebview / 不开线程（除了这里的收包线程）。spawn 桌宠进程，通过 IPC 通信。
命中用桌宠进程回传的角色包围盒（缓存矩形）。
"""

from __future__ import annotations

import os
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
        self._char = [0.0, 0.0, 0.0, 0.0]     # 本体命中框
        self._win = [0.0, 0.0, 0.0, 0.0]      # 窗口/元素框（点透明空白不误缩主卡片用）
        self._server = ipc.Server()
        self._server.start()
        self._proc = None
        self._running = True
        self._start_worker()
        threading.Thread(target=self._recv_loop, daemon=True).start()

    def _kill_stale_workers(self):
        """清理同 exe 的旧 worker（--pet-worker 是本项目独有，父进程不是我的都算旧的）。
        PowerShell/WMI 慢，CREATE_NO_WINDOW 防黑框；后台线程跑，别阻塞主线程。"""
        try:
            si = None
            flags = 0
            if os.name == "nt":
                flags = subprocess.CREATE_NO_WINDOW
                si = subprocess.STARTUPINFO()
                si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                si.wShowWindow = 0
            me = os.getpid()
            subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "Get-CimInstance Win32_Process | Where-Object { "
                 "$_.CommandLine -like '*--pet-worker*' -and $_.ParentProcessId -ne " + str(me) + " } | "
                 "ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
                capture_output=True, timeout=10, creationflags=flags, startupinfo=si)
        except Exception:
            pass

    def _start_worker(self):
        # 先 spawn（快、不阻塞），旧 worker 清理放后台线程（父进程不是我的才清，不误杀新 worker）
        threading.Thread(target=self._kill_stale_workers, daemon=True).start()
        if getattr(sys, "frozen", False):
            cmd = [sys.executable, "--pet-worker", "--pet-port", str(self._server._port),
                   "--pet-parent-pid", str(os.getpid())]
        else:
            cmd = [sys.executable, sys.argv[0], "--pet-worker", "--pet-port", str(self._server._port),
                   "--pet-parent-pid", str(os.getpid())]
        si = None
        flags = 0
        if os.name == "nt":
            flags = subprocess.CREATE_NO_WINDOW           # 不闪控制台黑框
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow = 0                            # SW_HIDE
        try:
            self._proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                          creationflags=flags, startupinfo=si)
        except OSError:
            self._proc = None

    def _recv_loop(self):
        restarts = 0
        next_restart = 0.0
        while self._running:
            msg = self._server.recv()
            if msg is not None:
                k = msg.get("t")
                if k == "geom":
                    self._char = list(msg.get("char") or [0, 0, 0, 0])
                    self._win = list(msg.get("win") or msg.get("char") or [0, 0, 0, 0])
                    self.mini = 1 if msg.get("mini") else 0
                elif k == "menu" and self.on_menu is not None:
                    self.on_menu(int(msg.get("x", 0)), int(msg.get("y", 0)))
                elif k == "cfg_set" and self.on_cfg_set is not None:
                    self.on_cfg_set(msg.get("key"), msg.get("value"))
                continue
            # worker 意外死了 → 重启（连续崩 3 次就不再折腾，桌宠没了主程序照跑）
            # 正在关（_running=False）就别再拉新 worker，否则会留孤儿
            if (self._running and self._proc is not None and self._proc.poll() is not None
                    and restarts < 3 and time.time() >= next_restart):
                restarts += 1
                next_restart = time.time() + 2.0
                self._start_worker()
            time.sleep(0.05)

    # ------------------------------------------------ 主程序调用
    def emit(self, type, message="", symbol="", level="info", **data):
        self._server.send({"t": "ev", "type": type, "message": message,
                           "symbol": symbol, "level": level, "data": data})

    def set_cfg(self, cfg: dict):
        self._server.send({"t": "cfg", "cfg": cfg})

    def hit(self, x: int, y: int) -> bool:
        """点的是不是角色本体（身体/手脚/眼睛）。"""
        l, t, w, h = self._char
        return w > 0 and l <= x <= l + w and t <= y <= t + h

    def in_window(self, x: int, y: int) -> bool:
        """点的是不是桌宠窗口区域（含透明/空白，用于不误缩主卡片）。"""
        l, t, w, h = self._win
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

    def set_topmost(self, on: bool):
        """菜单开着时把桌宠窗口降下来（不被 topmost 挡住菜单），关菜单再恢复。"""
        self._server.send({"t": "ctrl", "c": "topmost", "v": bool(on)})

    def _exit_mini(self):
        self._server.send({"t": "ctrl", "c": "mini", "v": False})

    def close(self):
        """退出：先让 worker 自己退，带超时；不退再 terminate / kill，别留孤儿。"""
        self._running = False
        self._server.send({"t": "ctrl", "c": "quit"})
        if self._proc is not None:
            try:
                self._proc.wait(timeout=2.0)             # 等它正常退出
            except subprocess.TimeoutExpired:
                try:
                    self._proc.terminate()
                    self._proc.wait(timeout=1.0)
                except (subprocess.TimeoutExpired, OSError):
                    try:
                        self._proc.kill()
                    except OSError:
                        pass
            self._proc = None
        self._server.stop()
