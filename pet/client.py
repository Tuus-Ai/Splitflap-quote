"""PetClient：主程序侧的桌宠客户端（纯事件源 + 设置下发）。

桌宠本体（状态机/窗口/交互/坐标）全部在独立 Electron 子应用（pet-electron/）里；
主程序只发行情事件和菜单设置（IPC 一行一 JSON），不再维护桌宠状态/窗口/命中/拖拽。
另有一个 2ms 钉光标线程：拖拽期间把光标钉在所在屏 bounds 内侧
（Win11 会把「按住鼠标+光标到屏幕边」误判成缩放手势；Electron 侧通知拖拽起止）。
"""

from __future__ import annotations

import ctypes
import os
import subprocess
import sys
import threading
import time
from ctypes import wintypes
from pathlib import Path

from . import ipc


class PetClient:
    def __init__(self, cfg: dict, on_cfg_set=None, _spy=None):
        self.cfg = cfg
        self.on_cfg_set = on_cfg_set      # Electron 回写设置（mini 解锁 / 位置记忆）→ 主程序落盘
        self._spy = _spy                  # 测试用：看到所有回包
        self.mini = 0
        self._char = [0.0, 0.0, 0.0, 0.0]     # 本体命中框（设备像素；来自 geom）
        self._win = [0.0, 0.0, 0.0, 0.0]      # 窗口/SVG 元素框
        self._server = ipc.Server()
        self._server.start()
        self._proc = None
        self._running = True
        self._drag_on = False                 # Electron 通知的拖拽状态（钉光标用）
        self.error = ""              # 启动失败原因（主程序据此提示用户）
        self.last_status = {}        # 最近一次 status 回包（诊断用）
        self._spawn_electron()
        threading.Thread(target=self._recv_loop, daemon=True).start()
        threading.Thread(target=self._pin_loop, daemon=True).start()

    # ------------------------------------------------ Electron 进程
    def _electron_paths(self):
        if getattr(sys, "frozen", False):
            base = Path(sys.executable).resolve().parent
            exe = base / "pet-electron" / "SplitflapPet.exe"
            if not exe.exists():
                self.error = (f"没找到桌宠子应用：{exe}\n"
                              "请把 Release 里的 pet-electron.zip 解压到 exe 同级目录"
                              "（解压后是一个名为 pet-electron 的文件夹）。")
                return (None, None)
            return (str(exe), None)
        root = Path(__file__).resolve().parents[1]
        exe = root / "pet-electron" / "node_modules" / "electron" / "dist" / "electron.exe"
        return (str(exe), str(root / "pet-electron")) if exe.exists() else (None, None)

    def _ladder(self) -> int:
        """兼容档位（渲染进程反复崩溃时由 Electron 写入 pet.ladder，0=正常）。"""
        try:
            p = Path(os.environ.get("LOCALAPPDATA") or ".") / "Splitflap-quote" / "pet.ladder"
            return max(0, min(4, int(p.read_text(encoding="utf-8").strip() or 0)))
        except (OSError, ValueError):
            return 0

    def _spawn_electron(self):
        threading.Thread(target=self._kill_stale_electrons, daemon=True).start()
        exe, appdir = self._electron_paths()
        if not exe:
            self._proc = None
            return
        cmd = [exe]
        if appdir:
            cmd.append(appdir)
        cmd += ["--ipc-port", str(self._server._port), "--parent-pid", str(os.getpid())]
        tdir = (self.cfg or {}).get("theme_dir") or ""
        if tdir:
            cmd += ["--theme-dir", str(tdir)]
        if os.environ.get("PET_TRACE"):
            cmd.append("--trace")
        if (self.cfg or {}).get("safe_window"):
            cmd.append("--safe-window")
        ladder = self._ladder()
        if ladder >= 1:
            cmd.append("--no-sandbox")
        if ladder == 3:
            cmd.append("--disable-gpu-sandbox")
        elif ladder >= 4:
            cmd += ["--disable-gpu", "--disable-gpu-compositing", "--disable-software-rasterizer"]
        if ladder:
            cmd += ["--ladder", str(ladder)]
        si = None
        flags = 0
        if os.name == "nt":
            flags = subprocess.CREATE_NO_WINDOW
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow = 0
        try:
            stdout = stderr = subprocess.DEVNULL
            if os.environ.get("PET_TRACE"):
                log = open(os.path.join(os.environ.get("TEMP", "."), "pet_electron.log"), "ab")
                stdout = stderr = log
            self._proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                                          stdout=stdout, stderr=stderr,
                                          creationflags=flags, startupinfo=si)
        except OSError:
            self._proc = None

    def _kill_stale_electrons(self):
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
                 "Get-CimInstance Win32_Process -Filter \"Name='electron.exe'\" | Where-Object { "
                 "$_.CommandLine -like '*pet-electron*' -and $_.ParentProcessId -ne " + str(me) + " } | "
                 "ForEach-Object { "
                 "$p = Get-CimInstance Win32_Process -Filter (\"ProcessId=\" + $_.ParentProcessId) "
                 "if (-not $p -or $p.Name -ne 'electron.exe') { "
                 "Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue } }"],
                capture_output=True, timeout=10, creationflags=flags, startupinfo=si)
        except Exception:
            pass

    # ------------------------------------------------ 收包
    def _recv_loop(self):
        restarts = 0
        next_restart = 0.0
        while self._running:
            msg = self._server.recv()
            if msg is not None:
                if self._spy is not None:
                    self._spy(msg)
                k = msg.get("t")
                if k == "hello":
                    self._server.send({"t": "cfg", "cfg": dict(self.cfg)})
                elif k == "geom":
                    s = self._scale()
                    pos = msg.get("pos") or [0, 0]
                    hit = msg.get("hit") or [0, 0, 0, 0]
                    wbox = msg.get("win") or hit
                    self._char = [(pos[0] + hit[0]) * s, (pos[1] + hit[1]) * s, hit[2] * s, hit[3] * s]
                    self._win = [(pos[0] + wbox[0]) * s, (pos[1] + wbox[1]) * s, wbox[2] * s, wbox[3] * s]
                    self.mini = 1 if msg.get("mini") else 0
                elif k == "cfg_set" and self.on_cfg_set is not None:
                    self.on_cfg_set(msg.get("key"), msg.get("value"))
                elif k == "notice" and self.on_cfg_set is not None:
                    self.on_cfg_set("notice", msg.get("text") or "")
                elif k == "drag":
                    self._drag_on = bool(msg.get("on"))
                elif k == "status":
                    self.last_status = msg
                continue
            if (self._running and self._proc is not None and self._proc.poll() is not None
                    and restarts < 6 and time.time() >= next_restart):
                # 渲染进程反复崩溃时 Electron 会升级兼容档位（pet.ladder）后退出 → 这里按新档位重启
                restarts += 1
                next_restart = time.time() + 2.0
                self._spawn_electron()
            time.sleep(0.05)

    def _scale(self):
        try:
            return ctypes.windll.user32.GetDpiForSystem() / 96.0
        except Exception:
            return 1.0

    # ------------------------------------------------ 钉光标（4 DIP 微内边距）+ 物理按键看门狗（2ms）
    # 钉光标只在「光标贴到物理屏幕边」时拉回 4 DIP：挡住 Win11 缩放手势（按住鼠标+光标到屏幕边），
    # 不限制四角可达范围（窗口可到 [0..wa.w-win.w]，本体锚点光标离边远大于 4 DIP）。
    def _pin_loop(self):
        try:
            u = ctypes.windll.user32
        except Exception:
            return
        pt = wintypes.POINT()
        warned = False
        armed = False
        drag_since = 0.0
        while self._running:
            if self._drag_on:
                if drag_since == 0.0:
                    drag_since = time.time()
                    # 只有真实按键按住才武装看门狗（合成 mouse_event 不更新异步按键状态）
                    armed = bool(u.GetAsyncKeyState(1) & 0x8000)
                try:
                    u.GetCursorPos(ctypes.byref(pt))
                    hmon = u.MonitorFromPoint(pt, 2)

                    class MI(ctypes.Structure):
                        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                                    ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]
                    info = MI()
                    info.cbSize = ctypes.sizeof(info)
                    if hmon and u.GetMonitorInfoW(hmon, ctypes.byref(info)):
                        b = info.rcMonitor
                        m = 6          # 4 DIP × 1.5：只在贴边时微拉回
                        nx = max(b.left + m, min(pt.x, b.right - m))
                        ny = max(b.top + m, min(pt.y, b.bottom - m))
                        if (nx, ny) != (pt.x, pt.y):
                            u.SetCursorPos(nx, ny)
                    # 看门狗：真实拖拽持续 >1s 且左键物理已松开（pointerup 丢失）→ 让 Electron 结束拖拽
                    if armed and time.time() - drag_since > 1.0 and not (u.GetAsyncKeyState(1) & 0x8000):
                        if not warned:
                            warned = True
                            self._server.send({"t": "ctrl", "c": "drag-end"})
                    else:
                        warned = False
                except Exception:
                    pass
            else:
                drag_since = 0.0
                warned = False
                armed = False
                time.sleep(0.01)      # 不拖拽时不用 2ms 轮询（省 CPU）
                continue
            time.sleep(0.002)

    # ------------------------------------------------ 主程序调用
    def emit(self, type, message="", symbol="", level="info", **data):
        self._server.send({"t": "ev", "type": type, "message": message,
                           "symbol": symbol, "level": level, "data": data,
                           "ts": time.time()})

    def set_cfg(self, cfg: dict):
        self.cfg.update(cfg)
        self._server.send({"t": "cfg", "cfg": dict(cfg)})

    def fetch_status(self, timeout: float = 0.8) -> dict:
        """问 Electron 要一次当前状态（窗口是否可见 / 位置 / 状态），诊断用。"""
        self.last_status = {}
        self.test_cmd("status")
        t0 = time.time()
        while time.time() - t0 < timeout:
            if self.last_status:
                return self.last_status
            time.sleep(0.05)
        return {}

    def test_cmd(self, c: str, x=None, y=None):
        m = {"t": "test", "c": c}
        if x is not None:
            m["x"] = x
            m["y"] = y
        self._server.send(m)

    def in_window(self, x: int, y: int) -> bool:
        l, t, w, h = self._win
        return w > 0 and l <= x <= l + w and t <= y <= t + h

    def set_input(self, on: bool):
        self._server.send({"t": "ctrl", "c": "input", "v": bool(on)})

    def set_topmost(self, on: bool):
        self._server.send({"t": "ctrl", "c": "topmost", "v": bool(on)})

    def close(self):
        self._running = False
        self._server.send({"t": "ctrl", "c": "quit"})
        proc, self._proc = self._proc, None
        if proc is not None:
            try:
                proc.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                try:
                    proc.terminate()
                    proc.wait(timeout=1.0)
                except (subprocess.TimeoutExpired, OSError):
                    try:
                        proc.kill()
                    except OSError:
                        pass
        try:
            self._server.stop()
        except Exception:
            pass
