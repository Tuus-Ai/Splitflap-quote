"""可选的本地事件接收端点（默认关）：只听 127.0.0.1，POST 一条 JSON 事件进总线。

没有 UI；settings.json 里给 pet.sink_port 填端口（>0）才启动。
"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MAX_BODY = 64 * 1024


def start(bus, port: int) -> ThreadingHTTPServer:
    """起后台线程监听 127.0.0.1:port，返回 server（停止时调 shutdown()）。"""

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                n = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                n = 0
            if n <= 0 or n > MAX_BODY:
                self.send_error(413 if n > MAX_BODY else 400)
                return
            try:
                ev = json.loads(self.rfile.read(n).decode("utf-8"))
            except Exception:
                ev = None
            if not (isinstance(ev, dict) and isinstance(ev.get("type"), str)):
                self.send_error(400)                 # 解析失败 / 不是事件 → 丢弃
                return
            # 外部来的字段只取认识的几项，类型不对就用默认值（不能让脏数据进状态机）
            data, msg, sym, lvl = (ev.get(k) for k in ("data", "message", "symbol", "level"))
            bus.emit(ev["type"],
                     msg if isinstance(msg, str) else "",
                     sym if isinstance(sym, str) else "",
                     lvl if isinstance(lvl, str) else "info",
                     **(data if isinstance(data, dict) else {}))
            self.send_response(204)
            self.end_headers()

        def log_message(self, *args):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
