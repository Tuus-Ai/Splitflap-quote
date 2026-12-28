"""IPC：主程序 ↔ 桌宠独立进程。127.0.0.1 TCP，一行一个 JSON（newline 分隔）。

主程序 = 服务端（监听动态端口，写 port 文件）；桌宠进程 = 客户端（读 port 文件连接）。
只 bind 127.0.0.1；消息限大小；解析失败丢弃。
"""

from __future__ import annotations

import json
import socket
import threading
from pathlib import Path

MAX_MSG = 64 * 1024


def _cfg_dir() -> Path:
    import os
    base = os.environ.get("LOCALAPPDATA") or (Path.home() / ".local" / "state")
    return Path(base) / "Splitflap-quote"


def port_file() -> Path:
    return _cfg_dir() / "pet.port"


def pack(obj: dict) -> bytes:
    return json.dumps(obj, ensure_ascii=False).encode("utf-8") + b"\n"


class _Conn:
    """一行一 JSON 的连接封装。"""

    def __init__(self, sock: socket.socket):
        self.sock = sock
        self._buf = b""
        self.closed = False                          # 对端已关闭（EOF）

    def send(self, obj: dict) -> bool:
        try:
            self.sock.sendall(pack(obj))
            return True
        except OSError:
            return False

    def _read_line(self) -> bytes | None:
        while b"\n" not in self._buf:
            if len(self._buf) > MAX_MSG:
                self._buf = b""                      # 超限丢弃
                return None
            try:
                data = self.sock.recv(4096)
            except (OSError, BlockingIOError):
                return None
            if not data:
                self.closed = True
                return None                           # 对端关闭
            self._buf += data
        line, self._buf = self._buf.split(b"\n", 1)
        return line

    def recv(self) -> dict | None:
        line = self._read_line()
        if not line:
            return None
        try:
            obj = json.loads(line.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None                              # 解析失败丢弃
        return obj if isinstance(obj, dict) else None

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


class Server:
    """主程序侧：监听 + 接受桌宠进程连接。"""

    def __init__(self):
        self.conn: _Conn | None = None
        self._sock = None
        self._port = 0
        self._stop = threading.Event()

    def start(self) -> int:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(1)
        self._port = self._sock.getsockname()[1]
        port_file().write_text(str(self._port), encoding="utf-8")
        threading.Thread(target=self._accept, daemon=True).start()
        return self._port

    def _accept(self):
        while not self._stop.is_set():
            try:
                self._sock.settimeout(0.5)
                sock, _ = self._sock.accept()
            except (OSError, socket.timeout):
                continue
            if self.conn is not None:
                self.conn.close()
            sock.setblocking(False)
            self.conn = _Conn(sock)

    def send(self, obj: dict) -> bool:
        return self.conn is not None and self.conn.send(obj)

    def recv(self) -> dict | None:
        return self.conn.recv() if self.conn else None

    def stop(self):
        self._stop.set()
        if self.conn:
            self.conn.close()
            self.conn = None
        try:
            self._sock.close()
        except OSError:
            pass
        try:
            port_file().unlink(missing_ok=True)
        except OSError:
            pass


class Client:
    """桌宠进程侧：连接主程序。"""

    def __init__(self, port: int):
        self.conn: _Conn | None = None
        for _ in range(50):                          # 主程序可能还没起监听
            try:
                sock = socket.create_connection(("127.0.0.1", port), timeout=2.0)
                self.conn = _Conn(sock)
                sock.setblocking(False)
                return
            except OSError:
                import time
                time.sleep(0.2)
        raise OSError(f"连不上主程序端口 {port}")

    def send(self, obj: dict) -> bool:
        return self.conn is not None and self.conn.send(obj)

    def recv(self) -> dict | None:
        return self.conn.recv() if self.conn else None

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None
