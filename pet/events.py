"""内部事件：可序列化的 dict，queue 缓冲，桌宠主循环里 drain（线程安全）。

事件结构：{"type", "message", "symbol", "ts"}，另有可选的 "level"（info/warn/error/success）
和 "data"（气泡模板要用的字段）。
"""

from __future__ import annotations

import queue
import time

ICONS = {"warn": "⚠️", "error": "🚨", "success": "✅"}


class EventBus:
    def __init__(self, maxsize: int = 64):
        self._q: queue.Queue = queue.Queue(maxsize)
        self.active = False      # 没有订阅者（桌宠关闭）时不入队，零开销

    def emit(self, type: str, message: str = "", symbol: str = "", level: str = "info", **data):
        if not self.active:
            return
        ev = {"type": type, "message": message, "symbol": symbol, "ts": time.time()}
        if level != "info":
            ev["level"] = level
        if data:
            ev["data"] = data
        if self._q.full():
            self._q.get_nowait()          # 满了丢最旧的：桌宠卡住时不堆积
        self._q.put_nowait(ev)

    def drain(self) -> list[dict]:
        out = []
        while True:
            try:
                out.append(self._q.get_nowait())
            except queue.Empty:
                return out


def threshold_level(pct, th: dict) -> str | None:
    """涨跌幅 → 级别：跌超 error/warn 是 error/warn，涨超 success 是 success。"""
    if pct <= -th["error"]:
        return "error"
    if pct <= -th["warn"]:
        return "warn"
    if pct >= th["success"]:
        return "success"
    return None


class ThresholdWatch:
    """涨跌幅阈值去抖：同一标的同一级别只发一次，回落后再穿越才再发。"""

    def __init__(self, thresholds: dict):
        self.th = thresholds
        self._last: dict[str, str | None] = {}

    def check(self, symbol: str, pct) -> str | None:
        """返回要发的级别；不该发返回 None。"""
        if not isinstance(pct, (int, float)):
            return None
        lvl = threshold_level(pct, self.th)
        if lvl == self._last.get(symbol):
            return None
        self._last[symbol] = lvl
        return lvl


class SignalWatch:
    """趋势信号去抖：只在出现新的末位 BUY/SELL 时返回，否则 None。

    按 K 线日期认定"新的"——窗口滚动时下标会变，按下标记会重复发。
    """

    def __init__(self):
        self._last: dict[tuple, str] = {}

    def check(self, symbol: str, period: str, bars: list, bull: list, bear: list) -> str | None:
        if not bars:
            return None
        out = None
        for side, idxs in (("BUY", bull), ("SELL", bear)):
            if not idxs or idxs[-1] >= len(bars):
                continue
            key = (symbol, period, side)
            tag = bars[idxs[-1]][0]
            if self._last.get(key) != tag:
                self._last[key] = tag
                out = side
        return out
