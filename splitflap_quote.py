#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Splitflap-quote —— 把行情钉在 Windows 桌面角落的小窗。

价格用机场登机牌翻牌（split-flap）样式显示。输入代码或名称换股，
支持分时 / 5日 / 日K / 周K / 月K 五种周期，鼠标划上去看十字线与气泡。

贴边：拖到屏幕上边收成迷你登机牌，拖到下边进系统托盘。
点击屏幕其他位置也会最小化到托盘（看一眼就走，不占桌面）。

纯行情展示工具：不荐股、不预测、不构成投资建议。
数据来自腾讯和新浪的免费公开接口。

用法：
  Splitflap-quote.exe                  直接双击
  Splitflap-quote.exe --symbol sh600519 启动即看某只
  Splitflap-quote.py                   用 Python 直接跑
"""

from __future__ import annotations

import argparse
import base64 as _b64
import io as _io

# 头像（96x96 PNG base64，胶囊 logo 用）
AVATAR_B64 = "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"
import ctypes
from ctypes import wintypes
import datetime as dt
import json
import math
import os
import random
import re
import sys
import threading
import time

# PyInstaller --windowed 下 stdout/stderr 是 None，print(file=...) 会崩 → 兜底
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")
import urllib.parse
import urllib.request
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from pet import config as pet_config   # 桌宠配置（纯数据，不拉起窗口）

# ---- Win32：无边框（去标题栏）但保留任务栏最小化 ----
GWL_STYLE = -16
GWL_EXSTYLE = -20
WS_CAPTION = 0x00C00000
WS_THICKFRAME = 0x00040000
WS_MAXIMIZEBOX = 0x00010000
WS_MINIMIZEBOX = 0x00020000
WS_SYSMENU = 0x00080000
WS_EX_APPWINDOW = 0x00040000
WS_EX_TOOLWINDOW = 0x00000080
WS_DLGFRAME = 0x00400000
WS_BORDER = 0x00800000
SWP_FRAMECHANGED = 0x0020
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_NOCOPYBITS = 0x0100

# ---- 系统托盘（pystray）----
import pystray




def make_borderless(hwnd, w: int, h: int):
    """去掉标题栏/粗边框，但保留最小化框 + 任务栏入口（能最小化到任务栏）。

    Tk 的 geometry 设的是「客户区」大小，普通窗口会额外套一圈边框，导致窗口
    比卡片大一圈。所以这里除了去样式，还用 SetWindowPos 把窗口强制成卡片的
    精确物理尺寸。
    """
    try:
        u = ctypes.windll.user32
        style = u.GetWindowLongW(hwnd, GWL_STYLE)
        style = (style & ~(WS_CAPTION | WS_THICKFRAME | WS_DLGFRAME | WS_BORDER | WS_MAXIMIZEBOX)) \
                | WS_MINIMIZEBOX | WS_SYSMENU
        u.SetWindowLongW(hwnd, GWL_STYLE, style)
        ex = u.GetWindowLongW(hwnd, GWL_EXSTYLE)
        ex = (ex & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
        u.SetWindowLongW(hwnd, GWL_EXSTYLE, ex)
        u.SetWindowPos(hwnd, 0, 0, 0, w, h,
                       SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOZORDER)
        return True
    except Exception as exc:
        print(f"[widget] 无边框设置失败: {exc}", file=sys.stderr)
        return False


def make_layered(hwnd):
    """把窗口设为分层窗口，支持 per-pixel alpha。"""
    try:
        u = ctypes.windll.user32
        u.SetWindowLongW(hwnd, GWL_EXSTYLE, u.GetWindowLongW(hwnd, GWL_EXSTYLE) | WS_EX_LAYERED)
        u.SetLayeredWindowAttributes(hwnd, 0, 255, LWA_COLORKEY | ULW_ALPHA)
        return True
    except Exception as exc:
        print(f"[widget] 分层窗口设置失败: {exc}", file=sys.stderr)
        return False


UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
      "Referer": "https://gu.qq.com/"}

# ---- 配色 ----
BG = "#11141a"
KEY = (1, 2, 3)              # 色键：卡片圆角外用这个色，窗口把它抠成透明
CARD_BG = (24, 24, 27)        # 卡片底（苹果小组件深色）
CARD_RAISE = (39, 39, 43)     # 抬起层（搜索框 / 周期条 / 数据格）
CARD_RAISE2 = (48, 48, 53)    # 更高一层（选中分段）
CARD_STROKE = (255, 255, 255, 24)
CARD_SEP = (255, 255, 255, 28)
FLAPBG = (32, 32, 36)
C_UP = (255, 99, 92)          # 涨（苹果系统红）
C_DOWN = (52, 199, 123)       # 跌（苹果系统绿）
C_TEXT2 = (176, 176, 183)
C_TEXT3 = (120, 120, 128)         # 翻页格底
PANEL = "#1a1f27"
FIELD = "#222831"
LINE = "#2c3440"
TEXT = "#e8edf3"
TEXT3 = "#6b7280"
MUTED = "#8b95a3"
DIM = "#5b6570"
UP = "#f0475f"        # A 股习惯：红涨
DOWN = "#17b978"      # 绿跌
GOLD = "#ffd166"
ACCENT = "#3fd0c9"

# ---- 主题（亮/暗可切换）----
ENTRY_BG = "#27272B"          # 输入框底色（跟 CARD_RAISE 一致）
LIGHT = False
XMAS = False                  # 圣诞限定皮肤（右键「皮肤」切换）


def xmas_accent():
    """圣诞限定的点缀色：深色暖金 / 浅色松绿。"""
    return (64, 112, 86) if LIGHT else (240, 205, 130)


def apply_theme(light: bool):
    """切换亮/暗主题：更新所有卡片层（元组）与控件层（字符串）配色。"""
    global CARD_BG, CARD_RAISE, CARD_RAISE2, FLAPBG, C_TEXT2, C_TEXT3, CARD_STROKE, CARD_SEP
    global TEXT, TEXT3, MUTED, DIM, BG, FIELD, PANEL, LINE, ENTRY_BG, LIGHT
    LIGHT = light
    if light:
        CARD_BG = (245, 245, 247); CARD_RAISE = (232, 232, 236); CARD_RAISE2 = (224, 224, 230)
        FLAPBG = (214, 214, 222); C_TEXT2 = (110, 110, 118); C_TEXT3 = (140, 140, 148)
        CARD_STROKE = (0, 0, 0, 28); CARD_SEP = (0, 0, 0, 22)
        TEXT = "#1e1e23"; TEXT3 = "#8a8a92"; MUTED = "#6b6b72"; DIM = "#9a9aa2"
        BG = "#eef0f2"; FIELD = "#e8e8ec"; PANEL = "#e8e8ec"; LINE = "#d5d5dc"
        ENTRY_BG = "#e8e8ec"
    else:
        CARD_BG = (24, 24, 27); CARD_RAISE = (39, 39, 43); CARD_RAISE2 = (48, 48, 53)
        FLAPBG = (32, 32, 36); C_TEXT2 = (176, 176, 183); C_TEXT3 = (120, 120, 128)
        CARD_STROKE = (255, 255, 255, 24); CARD_SEP = (255, 255, 255, 28)
        TEXT = "#e8edf3"; TEXT3 = "#6b7280"; MUTED = "#8b95a3"; DIM = "#5b6570"
        BG = "#11141a"; FIELD = "#222831"; PANEL = "#1a1f27"; LINE = "#2c3440"
        ENTRY_BG = "#27272B"
    if XMAS:                          # 圣诞限定：只覆盖配色 token，不改涨跌色
        if light:
            CARD_BG = (252, 249, 241); CARD_RAISE = (246, 240, 228); CARD_RAISE2 = (238, 230, 214)
            FLAPBG = (235, 227, 212)                 # 暖米白翻牌格
            CARD_STROKE = (88, 122, 100, 88)         # 松绿细边
            CARD_SEP = (88, 122, 100, 48)
        else:
            CARD_BG = (20, 27, 25); CARD_RAISE = (30, 39, 36); CARD_RAISE2 = (38, 49, 45)
            FLAPBG = (27, 36, 33)                    # 深松绿灰翻牌格
            CARD_STROKE = (255, 214, 150, 70)        # 暖金细边
            CARD_SEP = (255, 214, 150, 34)


CW, CH = 372, 500          # 卡片逻辑尺寸（渲染层 quote_card 定义）
W, H = CW, CH
REFRESH_MS = 15_000
PERIODS = [("分时", "min"), ("5日", "d5"), ("日K", "day"), ("周K", "week"), ("月K", "month")]

# 布局常量（逻辑坐标，与渲染层 render() 严格对齐）
PAD = 16
CHART_BOX = (PAD + 4, 229, W - PAD - 4, 371)     # 走势图区域
WATCH_Y0 = 411                                     # 自选第一行文字中心 y
WATCH_H = 21                                       # 自选行高
WATCH_ROWS = 3                                     # 自选一次显示几行
WATCH_MAX = 20                                     # 自选最多存多少只

# 配置固定写到用户目录（跟 exe 放哪无关：更新/挪动 exe 或关机清理 Downloads 都不丢自选）
APP_NAME = "Splitflap-quote"


def _cfg_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or (Path.home() / ".local" / "state")
    return Path(base) / APP_NAME


def _cfg_file() -> Path:
    return _cfg_dir() / "watchlist.json"


def _legacy_cfg_files() -> list[Path]:
    r"""旧版本的 watchlist.json 位置：exe 同级目录 / %LOCALAPPDATA%\StockQuoteWidget。"""
    out = []
    if getattr(sys, "frozen", False):
        out.append(Path(sys.executable).parent / "watchlist.json")
    base = os.environ.get("LOCALAPPDATA") or (Path.home() / ".local" / "state")
    out.append(Path(base) / "StockQuoteWidget" / "watchlist.json")
    return out


def _settings_file() -> Path:
    return _cfg_dir() / "settings.json"


def load_settings() -> dict:
    try:
        data = json.loads(_settings_file().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_settings(data: dict) -> None:
    try:
        _cfg_dir().mkdir(parents=True, exist_ok=True)
        target = _settings_file()
        tmp = target.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, target)
    except Exception:
        pass


def _holidays_cache_file() -> Path:
    return _cfg_dir() / "holidays-cache.json"


_auto_holiday_cache = {"mtime": None, "data": None}


def _read_auto_holidays() -> dict:
    """读取自动抓取的 holidays-cache.json（按 mtime 重载）。"""
    path = _holidays_cache_file()
    try:
        mt = path.stat().st_mtime_ns
    except Exception:
        return {"A": {}, "HK": {}, "updated": 0.0}
    c = _auto_holiday_cache
    if c["mtime"] == mt and c["data"] is not None:
        return c["data"]
    out = {"A": {}, "HK": {}, "updated": 0.0}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            try:
                out["updated"] = float(raw.get("updated") or 0.0)
            except Exception:
                pass
            for mk in ("A", "HK"):
                ym = raw.get(mk)
                if not isinstance(ym, dict):
                    continue
                for y, vals in ym.items():
                    if not isinstance(vals, list):
                        continue
                    ds = set()
                    for v in vals:
                        try:
                            ds.add(dt.date.fromisoformat(str(v).strip()))
                        except Exception:
                            pass
                    out[mk][str(y)] = ds
    except Exception:
        pass
    c["mtime"] = mt
    c["data"] = out
    return out


def _write_auto_holidays(cache: dict) -> None:
    try:
        _cfg_dir().mkdir(parents=True, exist_ok=True)
        raw = {"updated": cache.get("updated", time.time())}
        for mk in ("A", "HK"):
            raw[mk] = {str(y): sorted(d.isoformat() for d in ds)
                       for y, ds in cache.get(mk, {}).items()}
        target = _holidays_cache_file()
        tmp = target.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, target)
    except Exception:
        pass


def _fetch_cn_holidays(year: int) -> set[dt.date]:
    """A 股休市日：来自 timor.tech 的年度中国法定节假日（只取 holiday=true 的工作日）。"""
    raw = http(f"https://timor.tech/api/holiday/year/{year}", "utf-8", timeout=10)
    data = json.loads(raw)
    out = set()
    for v in (data.get("holiday") or {}).values():
        if isinstance(v, dict) and v.get("holiday") is True:
            try:
                d = dt.date.fromisoformat(str(v.get("date")))
                if d.weekday() < 5:
                    out.add(d)
            except Exception:
                pass
    if not out:
        raise ValueError("empty CN holiday data")
    return out


def _fetch_hk_holidays() -> dict[str, set[dt.date]]:
    """港股休市日：香港政府 1823 官方公众假期 JSON（按年分组，取工作日）。"""
    raw = http("https://www.1823.gov.hk/common/ical/en.json", "utf-8-sig", timeout=15)
    j = json.loads(raw)
    out: dict[str, set[dt.date]] = {}
    vcs = j.get("vcalendar") or []
    for vc in vcs:
        for e in (vc.get("vevent") or []):
            ds = e.get("dtstart")
            if isinstance(ds, list) and ds:
                s = str(ds[0])
                if len(s) >= 8 and s[:8].isdigit():
                    try:
                        d = dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
                        if d.weekday() < 5:
                            out.setdefault(str(d.year), set()).add(d)
                    except Exception:
                        pass
    if not out:
        raise ValueError("empty HK holiday data")
    return out


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> dt.date:
    first = dt.date(year, month, 1)
    return first + dt.timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> dt.date:
    last = dt.date(year, 12, 31) if month == 12 else dt.date(year, month + 1, 1) - dt.timedelta(days=1)
    return last - dt.timedelta(days=(last.weekday() - weekday) % 7)


def _observed_weekday(d: dt.date) -> dt.date:
    if d.weekday() == 5:
        return d - dt.timedelta(days=1)
    if d.weekday() == 6:
        return d + dt.timedelta(days=1)
    return d


def _easter_sunday(year: int) -> dt.date:
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return dt.date(year, month, day)


def _nyse_holidays(year: int) -> set[dt.date]:
    """美股 NYSE 固定休市日（按规则计算，不需要联网；不含半日市/临时休市）。"""
    ds = set()
    ny = dt.date(year, 1, 1)
    if ny.weekday() == 6:                    # 周日 → 周一补休；周六不提前到周五
        ds.add(ny + dt.timedelta(days=1))
    elif ny.weekday() < 5:
        ds.add(ny)
    ds.add(_nth_weekday(year, 1, 0, 3))      # MLK Day
    ds.add(_nth_weekday(year, 2, 0, 3))      # Presidents' Day
    ds.add(_easter_sunday(year) - dt.timedelta(days=2))   # Good Friday
    ds.add(_last_weekday(year, 5, 0))        # Memorial Day
    if year >= 2022:
        ds.add(_observed_weekday(dt.date(year, 6, 19)))   # Juneteenth
    ds.add(_observed_weekday(dt.date(year, 7, 4)))        # Independence Day
    ds.add(_nth_weekday(year, 9, 0, 1))      # Labor Day
    ds.add(_nth_weekday(year, 11, 3, 4))     # Thanksgiving
    ds.add(_observed_weekday(dt.date(year, 12, 25)))      # Christmas
    return {d for d in ds if d.weekday() < 5}


def refresh_holidays_cache(force: bool = False) -> bool:
    """后台按年抓取 A 股 / 港股休市日，写入 holidays-cache.json；24h 内且年份齐全则跳过。"""
    today = dt.date.today()
    years = [str(today.year), str(today.year + 1)]
    src = _read_auto_holidays()
    cache = {"A": {k: set(v) for k, v in src.get("A", {}).items()},
             "HK": {k: set(v) for k, v in src.get("HK", {}).items()},
             "updated": float(src.get("updated") or 0)}
    age = time.time() - cache["updated"]
    fresh = age < 24 * 3600
    have_all = all(y in cache.get("A", {}) and y in cache.get("HK", {}) for y in years)
    if not force and fresh and have_all:
        return False
    changed = False
    for y in years:
        if force or not fresh or y not in cache.get("A", {}):
            try:
                cache.setdefault("A", {})[y] = _fetch_cn_holidays(int(y))
                changed = True
            except Exception:
                pass
    need_hk = any(force or not fresh or y not in cache.get("HK", {}) for y in years)
    if need_hk:
        try:
            hk = _fetch_hk_holidays()
            for y, ds in hk.items():
                if force or not fresh or y not in cache.get("HK", {}):
                    cache.setdefault("HK", {})[y] = ds
                    changed = True
        except Exception:
            pass
    if changed:
        cache["updated"] = time.time()
        _write_auto_holidays(cache)
    return changed


def load_holidays(now: dt.datetime | None = None) -> dict[str, set[dt.date]]:
    """合并休市日：自动缓存（A/HK）+ 按规则计算的 NYSE（US）。"""
    data = {"A": set(), "HK": set(), "US": set()}
    auto = _read_auto_holidays()
    for mk in ("A", "HK"):
        for ds in auto.get(mk, {}).values():
            data[mk] |= ds
    y = (now or dt.datetime.now()).year
    for yy in (y - 1, y, y + 1):
        data["US"] |= _nyse_holidays(yy)
    return data


DEFAULT_WATCH = [
    ("sh000001", "上证指数"), ("sz399001", "深证成指"), ("sz399006", "创业板指"),
    ("sh000300", "沪深300"), ("sh510300", "沪深300ETF"), ("usIXIC", "纳斯达克"),
    ("usINX", "标普500"), ("hkHSI", "恒生指数"),
]


# ================================================================ 数据层
def http(url: str, encoding: str = "utf-8", timeout: int = 12) -> str:
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout).read().decode(encoding, "ignore")


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _norm_symbol(symbol: str) -> str:
    """归一化：美股代码统一大写（usixic → usIXIC，us.ixic → us.IXIC）。"""
    if symbol.lower().startswith("us"):
        return symbol[:2] + symbol[2:].upper()
    return symbol


def symbol_decimals(symbol: str) -> int:
    """品种默认价格小数位：指数 2 位、场内 ETF/LOF 3 位、A 股 2 位、港股 3 位、美股 2 位。"""
    s = _norm_symbol(symbol or "").lower()
    if s.startswith(("sh000", "sz399")) or s in ("usixic", "usinx", "usdji", "usspx", "usvix"):
        return 2
    if s.startswith(("sh5", "sz1")):       # 沪深场内基金 / ETF / LOF
        return 3
    if s.startswith("hk"):
        return 3
    return 2


def _raw_decimals(*vals) -> int:
    """从接口返回的价格字符串里取小数位数（兼容末尾补 0 的固定位数）。"""
    best = 0
    for v in vals:
        s = str(v).strip()
        if "." in s:
            best = max(best, len(s.split(".", 1)[1]))
    return best


def info_decimals(info: dict | None, symbol: str) -> int:
    """一条行情的小数位：优先用接口原始字符串里的位数，没有则按品种默认。"""
    d = (info or {}).get("decimals")
    if isinstance(d, int) and d >= 0:
        return d
    return symbol_decimals(symbol)


def _quote_sym(symbol: str) -> str:
    """行情端点代码：美股去掉交易所后缀（usAAPL.OQ → usAAPL）。"""
    s = symbol
    if s.lower().startswith("us"):
        for suf in (".OQ", ".AM", ".PS", ".N", ".O", ".K", ".T"):
            if s.upper().endswith(suf):
                s = s[:-len(suf)]
                break
    return s


def _chart_sym(symbol: str) -> str:
    """图表端点代码。

    腾讯 K 线端点要**带交易所后缀**的写法：
      - 美股个股 usAAPL.OQ / usAAPL.N  → 原样（腾讯的 us.AAPL 不认）
      - 美股指数 us.IXIC / us.INX / us.DJI → 带点（腾讯只认这个）
      - A 股 / 港股 → 原样
    """
    s = symbol
    low = s.lower()
    if low.startswith("us"):
        body = s[2:]
        if body.upper() in ("IXIC", "INX", "DJI", "SPX", "VIX"):
            return "us." + body.upper()          # 指数：us.IXIC
        if "." not in body:
            # 个股缺后缀 → 猜纳斯达克（.OQ）；腾讯 quote 端点会返回真实后缀，
            # 但 K 线端点必须自己带，这里用最常见的 .OQ
            return "us" + body.upper() + ".OQ"
        return "us" + body.upper()               # usAAPL.OQ → usAAPL.OQ
    return s


def fetch_quote(symbol: str) -> dict | None:
    """实时行情。symbol 形如 sh600519 / sz000001 / hk00700 / usIXIC。"""
    symbol = _quote_sym(_norm_symbol(symbol))
    try:
        raw = http(f"https://qt.gtimg.cn/q={symbol}", "gbk")
    except Exception:
        return None
    for line in raw.strip().split("\n"):
        if '="' not in line:
            continue
        p = line.split('"')[1].split("~")
        if len(p) < 40 or not p[3]:
            continue
        return {
            "symbol": symbol, "name": p[1], "code": p[2],
            "price": _f(p[3]), "prev": _f(p[4]), "open": _f(p[5]),
            "pct": _f(p[32]), "high": _f(p[33]), "low": _f(p[34]),
            "amount": _f(p[37]), "turnover": _f(p[38]),
            "time": p[30], "trade": _f(p[6]),
            "volume_ratio": (_f(p[49]) if len(p) > 49 and symbol.lower().startswith(("sh", "sz", "bj")) else None),
            "decimals": max(_raw_decimals(p[3], p[4], p[5], p[33], p[34]),
                            symbol_decimals(symbol)),
        }
    return None


def fetch_quotes(symbols: list[str]) -> dict:
    """批量实时行情（一次请求）：返回 {原 symbol: info}，自选列表用。"""
    qmap = {}
    for sym in symbols:
        q = _quote_sym(_norm_symbol(sym))
        qmap.setdefault(q, []).append(sym)
    if not qmap:
        return {}
    try:
        raw = http("https://qt.gtimg.cn/q=" + ",".join(qmap), "gbk")
    except Exception:
        return {}
    out = {}
    for line in raw.strip().split("\n"):
        if '="' not in line:
            continue
        key = line.split("=", 1)[0].strip()
        if key.startswith("v_"):
            key = key[2:]
        p = line.split('"')[1].split("~")
        if len(p) < 40 or not p[3]:
            continue
        info = {
            "symbol": key, "name": p[1], "code": p[2],
            "price": _f(p[3]), "prev": _f(p[4]), "open": _f(p[5]),
            "pct": _f(p[32]), "high": _f(p[33]), "low": _f(p[34]),
            "amount": _f(p[37]), "turnover": _f(p[38]),
            "time": p[30], "trade": _f(p[6]),
            "volume_ratio": (_f(p[49]) if len(p) > 49 and key.lower().startswith(("sh", "sz", "bj")) else None),
            "decimals": max(_raw_decimals(p[3], p[4], p[5], p[33], p[34]),
                            symbol_decimals(key)),
        }
        for orig in qmap.get(key, ()):
            out[orig] = info
    return out


def fmt_price(v, decimals: int = 2) -> str:
    """统一价格格式：按品种小数位输出，保留末尾 0（ETF 3 位 / 指数 2 位）。"""
    if not isinstance(v, (int, float)):
        return "--"
    return f"{v:.{decimals}f}"


def chg_text(px, prev, decimals: int = 2) -> str:
    """涨跌额（指数即点数），小数位跟价格对齐；数据不全返回空串。"""
    if not isinstance(px, (int, float)) or not isinstance(prev, (int, float)):
        return ""
    return f"{px - prev:+.{decimals}f}"


def _sina_us_symbol(symbol: str) -> str | None:
    """腾讯代码 → 新浪美股代码。usAAPL.OQ → AAPL；usIXIC → .IXIC。"""
    s = symbol.upper()
    if not s.startswith("US"):
        return None
    body = s[2:]
    if "." in body:
        ticker, _, suf = body.partition(".")
        # .OQ/.O/.N → 纳斯达克/纽交所；.AM 是 ETF，标普系指数在新浪用 .INX/.DJI/.IXIC
        if suf in ("OQ", "O", "N", "N", "A"):
            return ticker
        return ticker
    return "." + body


def _sina_us_kline(symbol: str, mtype: int = 1) -> list[dict]:
    """新浪美股分钟序列。mtype=1 → 1 分钟（最近 3 天），5 → 5 分钟（最近 14 天）。"""
    tick = _sina_us_symbol(symbol)
    if not tick:
        return []
    try:
        raw = http(f"https://stock.finance.sina.com.cn/usstock/api/jsonp.php/IO.XSRV2.CallbackList['t']/US_MinKService.getMinK?symbol={tick}&type={mtype}")
    except Exception:
        return []
    import re as _re
    m = _re.search(r"\(\[(.*)\]\)", raw, _re.S)
    if not m:
        return []
    try:
        arr = json.loads("[" + m.group(1) + "]")
    except Exception:
        return []
    return arr or []


def _sina_us_to_bj(raw: str) -> str:
    """美东时间串 → 北京时间串（冬令时 +13h，夏令时 +12h，这里按月份粗判）。"""
    import datetime as _dt
    try:
        et = _dt.datetime.strptime(raw, "%Y-%m-%d %H:%M:%S")
    except Exception:
        return raw
    # 美国夏令时：3 月第二个周日 ~ 11 月第一个周日
    year = et.year
    mar = _dt.datetime(year, 3, 8)
    nov = _dt.datetime(year, 11, 1)
    dst = mar <= et < nov
    return (et + _dt.timedelta(hours=12 if dst else 13)).strftime("%m-%d-%H%M")


def fetch_us_minute(symbol: str) -> tuple[list[tuple[str, float]], float | None, list]:
    """美股分时（新浪源）。腾讯的分钟端点对美股只返回空，这里改用新浪。

    新浪返回的是美东时间、跨多日的序列，这里只取**最新交易日**，
    时间戳转成北京时间显示（跟 A 股一致）。
    """
    # 用 5 分钟源：新浪的 1 分钟源对 .INX/.DJI 返回 2020 年的僵尸数据，
    # 只有 .IXIC 是活的；5 分钟源对所有指数和个股都新鲜。
    arr = _sina_us_kline(symbol, 5)
    if not arr:
        return [], None, []
    last_day = arr[-1]["d"][:10]
    day = [x for x in arr if x["d"][:10] == last_day]
    series, vols = [], []
    for x in day:
        if len(x["d"]) != 19:
            continue
        try:
            series.append((_sina_us_to_bj(x["d"]), float(x["c"])))
            vols.append(float(x.get("v") or 0))
        except (ValueError, KeyError):
            continue
    # 昨收 = 前一交易日收盘
    prev_day = None
    for x in reversed(arr):
        if x["d"][:10] < last_day:
            prev_day = x["d"][:10]
            break
    prec = None
    if prev_day:
        for x in reversed(arr):
            if x["d"][:10] == prev_day:
                prec = float(x["c"])
                break
    if prec is None and len(series) > 1:
        prec = series[0][1]
    return series, prec, _vwap_series(series, _cum(vols))


def fetch_us_5day(symbol: str) -> tuple[list[tuple[str, float]], float | None]:
    """美股近 5 日分时（新浪 5 分钟源，取最近 5 个交易日拼起来）。

    腾讯的 day/query 对美股返回 param error，新浪是唯一有多日分时的免费源。
    """
    arr = _sina_us_kline(symbol, 5)
    if not arr:
        return [], None
    # 按**美东日期**分组（转换到北京时间会跨日，分组会错）
    days = sorted({x["d"][:10] for x in arr})
    last5 = days[-5:]
    series: list[tuple[str, float]] = []
    for d in last5:
        for x in arr:
            if x["d"][:10] != d:
                continue
            # 新浪偶尔把 "MM-DD-HHMM 价格" 混进 d 字段 → 只接受纯时间戳
            if len(x["d"]) != 19 or not x["d"][11:].replace(":", "").isdigit():
                continue
            try:
                series.append((_sina_us_to_bj(x["d"]), float(x["c"])))
            except (ValueError, KeyError):
                continue
    # 昨收 = 第 5 日之前那个交易日的收盘
    prev_day = days[-6] if len(days) >= 6 else None
    prec = None
    if prev_day:
        for x in reversed(arr):
            if x["d"][:10] == prev_day:
                prec = float(x["c"])
                break
    return series, prec


def _cum(vols: list[float]) -> list[float]:
    """逐根量 → 累计量（_vwap_series 要累计量）。"""
    out, t = [], 0.0
    for v in vols:
        t += v
        out.append(t)
    return out


def _vwap_series(series: list[tuple[str, float]], vols: list[float]) -> list[float | None]:
    """Δ量加权均价（VWAP）。vols 是**累计量**（腾讯分时的第 3 个字段）。

    用 Δ量加权而不是「累计额/累计量」——后者对个股成立（要除 100 手），
    但对指数/美股的成交额含义不同会算错；Δ量加权对个股、ETF、指数、港股都成立。
    """
    out: list[float | None] = []
    num = den = 0.0
    prev = 0.0
    last: float | None = None
    for (_, px), vol in zip(series, vols):
        dv = max(0.0, vol - prev)
        prev = vol
        num += px * dv
        den += dv
        if den > 0:
            last = num / den
        out.append(last)
    return out


def fetch_minute(symbol: str) -> tuple[list[tuple[str, float]], float | None, list]:
    """当日分时。返回 ([(时间, 价格)], 昨收, [VWAP])。"""
    if symbol.lower().startswith("us"):
        return fetch_us_minute(symbol)
    csym = _chart_sym(symbol)
    try:
        row = json.loads(http(f"https://web.ifzq.gtimg.cn/appstock/app/minute/query?code={csym}"))["data"][csym]
        pts = row.get("data", {}).get("data") or []
        series, vols = [], []
        for it in pts:
            a = it.split()
            if len(a) >= 2:
                t = a[0]
                # A 股 ETF 有盘后固定价格交易（15:05~15:30），价格不动但占位，
                # 会把横轴拉到 15:30 —— 过滤掉，A股分时统一到 15:00。
                if t > "1500":
                    continue
                series.append((t, float(a[1])))
                vols.append(float(a[2]) if len(a) >= 3 else 0.0)
        prec = _f((row.get("qt") or {}).get("prec"))
        return series, prec, _vwap_series(series, vols)
    except Exception:
        return [], None, []


def fetch_5day(symbol: str) -> tuple[list[tuple[str, float]], float | None]:
    """近 5 日分时（拼接）。返回 ([(日期时间, 价格)], 昨收)。"""
    if symbol.lower().startswith("us"):
        return fetch_us_5day(symbol)
    csym = _chart_sym(symbol)
    try:
        row = json.loads(http(f"https://web.ifzq.gtimg.cn/appstock/app/day/query?code={csym}"))["data"][csym]
        days = row.get("data") or []
        # 腾讯这个接口按「最新在前」返回（20261217, 20261216, …），
        # 图是左→右画的，所以要倒过来，否则左边成了最新日。
        prec = _f(days[0].get("prec")) if days else None
        series: list[tuple[str, float]] = []
        for d in reversed(days):
            for it in (d.get("data") or []):
                a = it.split()
                if len(a) >= 2:
                    series.append((f"{d.get('date', '')[4:6]}-{d.get('date', '')[6:]}-{a[0]}", float(a[1])))
        return series, prec
    except Exception:
        return [], None


def fetch_kline(symbol: str, period: str = "day", count: int = 260) -> list[tuple[str, float, float, float, float]]:
    """K 线。返回 [(日期, 开, 收, 高, 低)]，按日期升序。"""
    csym = _chart_sym(symbol)
    try:
        row = json.loads(http(
            f"https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={csym},{period},,,{count},qfq"
        ))["data"][csym]
        pts = row.get("qfq" + period) or row.get(period) or []
        out = []
        for p in pts:
            try:
                out.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4])))
            except (ValueError, IndexError):
                continue
        return out
    except Exception:
        return []


def search(query: str, limit: int = 8) -> list[tuple[str, str]]:
    """名称 / 代码联想，返回 [(symbol, name)]。"""
    q = query.strip()
    if not q:
        return []
    if q.isdigit() and len(q) >= 4:
        guesses = []
        if q.startswith(("5", "6", "9")):
            guesses.append("sh" + q)
        if q.startswith(("0", "1", "2", "3")):
            guesses.append("sz" + q)
        if len(q) == 5:
            guesses.append("hk" + q)
        out = []
        for g in guesses:
            info = fetch_quote(g)
            if info and info.get("name"):
                out.append((g, info["name"]))
        if out:
            return out
    try:
        raw = http(f"https://smartbox.gtimg.cn/s3/?q={urllib.parse.quote(q)}&t=all")
    except Exception:
        return []
    m = re.search(r'v_hint="([^"]*)"', raw)
    if not m:
        return []
    try:
        hint = json.loads(f'"{m.group(1)}"')
    except Exception:
        hint = m.group(1)
    out = []
    for item in hint.split("^"):
        parts = item.split("~")
        if len(parts) >= 3 and parts[0] and parts[1] and parts[2]:
            sym = _norm_symbol(parts[0] + parts[1])
            out.append((sym, parts[2]))
            if len(out) >= limit:
                break
    return out


def compute_chart(period, series, prec, kline, decimals: int = 2):
    """按渲染层同一套公式算出折线点（逻辑坐标），返回 (pts, labels)。"""
    x, y, x2, y2 = CHART_BOX
    w, h = x2 - x, y2 - y
    if period in ("min", "d5"):
        vals = [v for _, v in series]
        if len(vals) < 2:
            return [], []
        b = prec if prec else vals[0]
        hi, lo = max(vals + [b]), min(vals + [b])
        if hi == lo:
            hi, lo = hi + 0.01, lo - 0.01
        padv = (hi - lo) * 0.14
        hi, lo = hi + padv, lo - padv
        rng = hi - lo
        n = len(vals)
        pts = [(x + i * w / (n - 1), y + h - (v - lo) / rng * h) for i, v in enumerate(vals)]
        labels = [f"{fmt_crosshair(series[i][0])}  {fmt_price(series[i][1], decimals)}"
                  for i in range(n)]
        return pts, labels
    bars = kline
    if len(bars) < 2:
        return [], []
    hi = max(b[3] for b in bars)
    lo = min(b[4] for b in bars)
    if hi == lo:
        hi, lo = hi + 0.01, lo - 0.01
    padv = (hi - lo) * 0.1
    hi, lo = hi + padv, lo - padv
    rng = hi - lo
    n = len(bars)
    bw = w / n
    pts = [(x + i * bw + bw / 2, y + h - (b[2] - lo) / rng * h) for i, b in enumerate(bars)]
    labels = [f"{bars[i][0]}  {fmt_price(bars[i][2], decimals)}" for i in range(n)]
    return pts, labels


def fmt_min_time(raw: str) -> str:
    """分时标签 '0930' → '09:30'；5日标签 '12-16-0930' → '12-16'。"""
    if len(raw) >= 8 and raw.count("-") >= 2:
        return raw[:-5]                      # '12-16-0930' → '12-16'
    if len(raw) == 4 and raw.isdigit():
        return raw[:2] + ":" + raw[2:]       # '0930' → '09:30'
    return raw


def fmt_k_date(raw: str) -> str:
    """K线日期 '2026-12-16' → '2026-12'（保留年份）。"""
    if len(raw) >= 7:
        return raw[:7]
    return raw


def _disp_w(s: str) -> int:
    """估算显示宽度（CJK 算 2，ASCII 算 1）。"""
    return sum(2 if ord(c) > 0x2E80 else 1 for c in s)


def _fmt_sugg(nm, sym, total=30):
    """下拉行：名称左对齐、代码右对齐。"""
    nw = _disp_w(nm)
    sw = _disp_w(sym)
    return nm + " " * max(1, total - nw - sw) + sym


def fmt_crosshair(raw: str) -> str:
    """十字线气泡时间：'0930'→'09:30'；'12-16-0930'→'12-16 09:30'。"""
    parts = raw.split("-")
    if len(parts) >= 3 and parts[-1].isdigit():
        date = "-".join(parts[:-1])
        t = parts[-1]
        return date + " " + t[:2] + ":" + t[2:]
    if len(raw) == 4 and raw.isdigit():
        return raw[:2] + ":" + raw[2:]
    return raw


def compute_ma(bars, n):
    """MA 均线：[(日期, 均值或 None)]，前 n-1 根为 None。"""
    out = []
    closes = [b[2] for b in bars]
    for i in range(len(bars)):
        if i < n - 1:
            out.append((bars[i][0], None))
        else:
            out.append((bars[i][0], sum(closes[i - n + 1:i + 1]) / n))
    return out


# ---- 趋势信号（Trend SS / TSS 精简版）----
TREND_LEN = 8                    # 兜底（正常按周期查 TREND_PARAMS）
TREND_MULT = 1.5
# 按周期自动切默认档：(平滑长度, 幅度倍数)；周期越长，平滑越长、触发越钝
TREND_PARAMS = {
    "day": (12, 2.0),
    "week": (16, 2.5),
    "month": (12, 1.8),         # 月K：12 根窗口，3–5 年月K前 11 根后即可出信号
}
TREND_OFFSET = 0.925
TREND_SIGMA = 6.0
ALMA_MED = (32, 0.8, 5.0)
ALMA_LONG = (128, 0.8, 5.0)
RIBBON_LENS = (8, 10, 12, 14, 17, 20, 23, 26, 30, 34, 38, 43, 48, 56)   # 趋势丝带：多条 ALMA 叠成渐变带
RIBBON_OFFSET = 0.85
RIBBON_SIGMA = 6.0


def alma(values, length, offset=0.8, sigma=5.0):
    """ALMA（Arnaud Legoux Moving Average）。返回与 values 等长的 list，前 length-1 为 None。"""
    n = len(values)
    if length < 1 or n < length:
        return [None] * n
    m = round(offset * (length - 1))
    sc = length / sigma
    w = [math.exp(-0.5 * ((i - m) / sc) ** 2) for i in range(length)]
    tot = sum(w) or 1.0
    w = [x / tot for x in w]
    out = [None] * n
    for i in range(length - 1, n):
        seg = values[i - length + 1:i + 1]
        out[i] = sum(a * b for a, b in zip(seg, w))
    return out


def compute_trend(bars, confirm_close=True, period=None):
    """Trend SS 精简实现：自适应滤波趋势线 + 翻转 BUY/SELL 信号。

    返回 dict（filter/trend/alma_med/alma_long 与 bars 等长；bull/bear 是下标列表）；
    数据不足返回 None。
    """
    n = len(bars)
    if n < 2:
        return None
    t_len, t_mult = TREND_PARAMS.get(period, (TREND_LEN, TREND_MULT))
    src = [b[2] for b in bars]                       # source = close
    movement = [0.0] + [abs(src[i] - src[i - 1]) for i in range(1, n)]
    smooth = alma(movement, t_len, TREND_OFFSET, TREND_SIGMA)

    # filter：一阶非线性自适应滤波
    filt = []
    arange = [None] * n                              # 自适应幅度（给标签偏移用）
    prev = src[0]                                    # 初始 prev = 第一个 close
    for i in range(n):
        sm = smooth[i]
        if sm is None:
            f = prev
        else:
            ar = sm * t_mult
            arange[i] = ar
            if src[i] > prev + ar:
                f = src[i] - ar
            elif src[i] < prev - ar:
                f = src[i] + ar
            else:
                f = prev
        filt.append(f)
        prev = f

    # trend：filter 上行 1 / 下行 -1 / 不变沿用上一个（初始 0）
    trend = [0] * n
    for i in range(1, n):
        if filt[i] > filt[i - 1]:
            trend[i] = 1
        elif filt[i] < filt[i - 1]:
            trend[i] = -1
        else:
            trend[i] = trend[i - 1]

    # 信号：trend 翻转
    bull, bear = [], []
    for i in range(1, n):
        if trend[i] == 1 and trend[i - 1] != 1:
            bull.append(i)
        elif trend[i] == -1 and trend[i - 1] != -1:
            bear.append(i)
    if confirm_close:
        # 最后一根可能是未收盘 K 线 → 不确认信号（避免盘中闪烁）
        if bull and bull[-1] == n - 1:
            bull.pop()
        if bear and bear[-1] == n - 1:
            bear.pop()

    ribbon = []
    for L in RIBBON_LENS:
        if L > n:
            break
        vals = alma(src, L, RIBBON_OFFSET, RIBBON_SIGMA)
        if any(v is not None for v in vals):
            ribbon.append(vals)

    return {
        "filter": filt, "trend": trend, "bull": bull, "bear": bear,
        "arange": arange,
        "ribbon": ribbon,
        "alma_med": alma(src, *ALMA_MED),
        "alma_long": alma(src, *ALMA_LONG),
    }


def compute_axis_ticks(period, series, kline):
    """x 轴刻度：(x位置, 文字) 列表，逻辑坐标。"""
    x, y, x2, y2 = CHART_BOX
    w = x2 - x
    if period in ("min", "d5"):
        n = len(series)
        if n < 2:
            return []
        out = []
        for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
            i = min(n - 1, int(frac * (n - 1)))
            out.append((x + frac * w, fmt_min_time(series[i][0])))
        return out
    n = len(kline)
    if n < 2:
        return []
    out = []
    for frac in (0.0, 1 / 3, 2 / 3, 1.0):
        i = min(n - 1, int(frac * (n - 1)))
        out.append((x + frac * w, fmt_k_date(kline[i][0])))
    return out


def _read_watch(path: Path) -> list[tuple[str, str]] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        items = [(w["s"], w["n"]) for w in data if isinstance(w, dict) and w.get("s")]
        return items or None
    except Exception:
        return None


def load_watch() -> list[tuple[str, str]]:
    cur = _cfg_file()
    if cur.exists():
        items = _read_watch(cur)
        if items:
            return items
    for old in _legacy_cfg_files():          # 从旧位置迁移（只迁一次）
        if old == cur or not old.exists():
            continue
        items = _read_watch(old)
        if items:
            save_watch(items)
            return items
    return list(DEFAULT_WATCH)


def save_watch(items: list[tuple[str, str]]) -> bool:
    """原子写入（先写 .tmp 再替换），关机/崩溃时不会留下半截文件。"""
    try:
        _cfg_dir().mkdir(parents=True, exist_ok=True)
        target = _cfg_file()
        tmp = target.with_suffix(".json.tmp")
        tmp.write_text(
            json.dumps([{"s": s, "n": n} for s, n in items], ensure_ascii=False, indent=1),
            encoding="utf-8")
        os.replace(tmp, target)
        return True
    except Exception as exc:
        print(f"[widget] 保存自选失败: {exc}", file=sys.stderr)
        return False


def currency_label(symbol: str, code: str) -> str:
    """价格单位：指数用 POINT，个股/ETF 按市场标 CNY / HKD / USD。"""
    s = symbol.lower()
    if s.startswith("us"):
        # 美股指数 → POINT。腾讯给的 code 形如 ".INX" / ".IXIC" / ".DJI"（带前导点）
        c = code.upper().strip(".").split(".")[0]
        if c in ("IXIC", "INX", "DJI", "SPX", "NDX", "VIX"):
            return "POINT"
        return "USD"
    if s.startswith("hk"):
        return "HKD"
    if s.startswith("sh") or s.startswith("sz"):
        # A 股指数：沪市 000001/000300/000905/000016 …，深市 399001/399006/399300 …
        # 注意 sz000001 是平安银行（个股），不是指数——指数只有 sh000001。
        c = code.split(".")[0]
        if s.startswith("sh") and c.startswith("000"):
            return "POINT"
        if s.startswith("sz") and c.startswith("399"):
            return "POINT"
        return "CNY"
    return "CNY"


# 状态显示文案：内部用中文语义，显示用英文（登机牌风格）
STATE_LABEL = {
    "盘中": "LIVE", "夜盘": "LIVE",
    "午休": "BREAK",
    "已收盘": "CLOSED", "休市": "CLOSED",
    "盘前": "PRE", "盘后": "AH",
}


def _nth_sunday(year: int, month: int, n: int) -> dt.date:
    first = dt.date(year, month, 1)
    return first + dt.timedelta(days=(6 - first.weekday()) % 7 + 7 * (n - 1))


def _us_et_tz_on_date(d: dt.date) -> dt.timezone:
    """美东时区（含夏令时）：3 月第二个周日 ~ 11 月第一个周日。"""
    start = _nth_sunday(d.year, 3, 2)
    end = _nth_sunday(d.year, 11, 1)
    return dt.timezone(dt.timedelta(hours=-4 if start <= d < end else -5))


def _us_eastern(now: dt.datetime) -> dt.datetime:
    """把本地时间换成美东时间（带 DST），用于美股状态/倒计时。"""
    utc = now.astimezone(dt.timezone.utc)
    d = utc.date()
    start = _nth_sunday(d.year, 3, 2)
    end = _nth_sunday(d.year, 11, 1)
    start_utc = dt.datetime.combine(start, dt.time(7, 0), tzinfo=dt.timezone.utc)
    end_utc = dt.datetime.combine(end, dt.time(6, 0), tzinfo=dt.timezone.utc)
    tz = dt.timezone(dt.timedelta(hours=-4 if start_utc <= utc < end_utc else -5))
    return utc.astimezone(tz)


def _closed_day(d: dt.date, holidays: set[dt.date]) -> bool:
    return d.weekday() >= 5 or d in holidays


def _next_weekday(now: dt.datetime, hour: int, minute: int,
                  holidays: set[dt.date] | None = None) -> dt.datetime:
    """下一个交易日 hour:minute（A股 / 港股；跳过周末和休市日）。"""
    holidays = holidays or set()
    cand = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if cand > now and now.weekday() < 5 and now.date() not in holidays:
        return cand
    d = now.date() + dt.timedelta(days=1)
    while _closed_day(d, holidays):
        d += dt.timedelta(days=1)
    return dt.datetime(d.year, d.month, d.day, hour, minute)


def _next_us_weekday(et_now: dt.datetime, hour: int, minute: int,
                     holidays: set[dt.date] | None = None) -> dt.datetime:
    """美东下一个交易日 hour:minute（跨夏令时按目标日期取偏移；跳过周末和休市日）。"""
    holidays = holidays or set()
    d = et_now.date()
    tz = _us_et_tz_on_date(d)
    cand = dt.datetime(d.year, d.month, d.day, hour, minute, tzinfo=tz)
    if cand > et_now and et_now.weekday() < 5 and d not in holidays:
        return cand
    d += dt.timedelta(days=1)
    while _closed_day(d, holidays):
        d += dt.timedelta(days=1)
    tz = _us_et_tz_on_date(d)
    return dt.datetime(d.year, d.month, d.day, hour, minute, tzinfo=tz)


def _countdown_text(target: dt.datetime, now: dt.datetime) -> str:
    """倒计时：分钟向上取整，显示 03h35m（不显示秒，跨天按总小时数）。"""
    secs = max(0.0, (target - now).total_seconds())
    mins = int(math.ceil(secs / 60.0))
    h, m = divmod(mins, 60)
    return f"{h:02d}h{m:02d}m"


_STATE_COLOR = {"LIVE": UP, "PRE": MUTED, "AH": MUTED, "BREAK": MUTED, "CLOSED": DIM}


def _mk_info(market: str, state: str, session: str, c_label: str,
             target: dt.datetime, now: dt.datetime) -> dict:
    return {"market": market, "state": state, "session": session,
            "color": _STATE_COLOR.get(state, DIM),
            "countdown_label": c_label,
            "countdown": _countdown_text(target, now)}


def market_info(symbol: str, now: dt.datetime,
                holidays: dict[str, set[dt.date]] | None = None) -> dict:
    """当前标的所属市场 + 时段说明 + 距开盘/收盘倒计时（周末 + 可配置休市表）。"""
    if holidays is None:
        holidays = load_holidays(now)
    s = (symbol or "").lower()
    if s.startswith("us"):
        hol = holidays.get("US", set())
        et = _us_eastern(now)
        wd = et.weekday()
        if wd >= 5 or et.date() in hol:
            return _mk_info("美股", "CLOSED", "休市", "距开盘",
                            _next_us_weekday(et, 9, 30, hol), et)
        t = et.hour * 60 + et.minute + et.second / 60
        if t < 4 * 60:
            return _mk_info("美股", "CLOSED", "已收盘", "距开盘",
                            _next_us_weekday(et, 9, 30, hol), et)
        if t < 9 * 60 + 30:
            return _mk_info("美股", "PRE", "盘前", "距开盘",
                            et.replace(hour=9, minute=30, second=0, microsecond=0), et)
        if t < 16 * 60:
            return _mk_info("美股", "LIVE", "盘中", "距收盘",
                            et.replace(hour=16, minute=0, second=0, microsecond=0), et)
        if t < 20 * 60:
            return _mk_info("美股", "AH", "盘后", "距收盘",
                            et.replace(hour=20, minute=0, second=0, microsecond=0), et)
        return _mk_info("美股", "CLOSED", "已收盘", "距开盘",
                        _next_us_weekday(et, 9, 30, hol), et)

    if s.startswith("hk"):
        hol = holidays.get("HK", set())
        wd = now.weekday()
        if wd >= 5 or now.date() in hol:
            return _mk_info("港股", "CLOSED", "休市", "距开盘",
                            _next_weekday(now, 9, 30, hol), now)
        t = now.hour * 60 + now.minute + now.second / 60
        if t < 9 * 60:
            return _mk_info("港股", "CLOSED", "未开盘", "距开盘",
                            _next_weekday(now, 9, 30, hol), now)
        if t < 9 * 60 + 30:
            return _mk_info("港股", "PRE", "盘前", "距开盘",
                            now.replace(hour=9, minute=30, second=0, microsecond=0), now)
        if t < 12 * 60 + 10:
            return _mk_info("港股", "LIVE", "早盘", "距收盘",
                            now.replace(hour=16, minute=10, second=0, microsecond=0), now)
        if t < 13 * 60:
            return _mk_info("港股", "BREAK", "午休", "距开盘",
                            now.replace(hour=13, minute=0, second=0, microsecond=0), now)
        if t < 16 * 60 + 10:
            return _mk_info("港股", "LIVE", "午盘", "距收盘",
                            now.replace(hour=16, minute=10, second=0, microsecond=0), now)
        if t < 17 * 60:
            return _mk_info("港股", "AH", "盘后", "距收盘",
                            now.replace(hour=17, minute=0, second=0, microsecond=0), now)
        return _mk_info("港股", "CLOSED", "已收盘", "距开盘",
                        _next_weekday(now, 9, 30, hol), now)

    # A 股（sh / sz / bj；默认）
    hol = holidays.get("A", set())
    wd = now.weekday()
    if wd >= 5 or now.date() in hol:
        return _mk_info("A股", "CLOSED", "休市", "距开盘",
                        _next_weekday(now, 9, 30, hol), now)
    t = now.hour * 60 + now.minute + now.second / 60
    if t < 9 * 60 + 15:
        return _mk_info("A股", "CLOSED", "未开盘", "距开盘",
                        _next_weekday(now, 9, 30, hol), now)
    if t < 9 * 60 + 30:
        return _mk_info("A股", "PRE", "盘前", "距开盘",
                        now.replace(hour=9, minute=30, second=0, microsecond=0), now)
    if t < 11 * 60 + 30:
        return _mk_info("A股", "LIVE", "早盘", "距收盘",
                        now.replace(hour=15, minute=0, second=0, microsecond=0), now)
    if t < 13 * 60:
        return _mk_info("A股", "BREAK", "午休", "距开盘",
                        now.replace(hour=13, minute=0, second=0, microsecond=0), now)
    if t < 15 * 60:
        return _mk_info("A股", "LIVE", "午盘", "距收盘",
                        now.replace(hour=15, minute=0, second=0, microsecond=0), now)
    return _mk_info("A股", "CLOSED", "已收盘", "距开盘",
                    _next_weekday(now, 9, 30, hol), now)


def market_state(symbol: str, now: dt.datetime) -> tuple[str, str]:
    """兼容旧调用：(状态文字, 颜色)；完整信息用 market_info()。"""
    mk = market_info(symbol, now)
    return mk["state"], mk["color"]


# ================================================================ 界面
class QuoteWidget:
    def __init__(self, root: tk.Tk, symbol: str | None = None, debug: bool = False):
        global XMAS
        self.debug = debug
        self.root = root
        _st = load_settings()
        XMAS = _st.get("skin") == "xmas"
        self.snow = bool(_st.get("snow", False))
        apply_theme(False)                # 应用（可能开启的）圣诞皮肤配色
        self.watch = load_watch()
        self.symbol = symbol or (self.watch[0][0] if self.watch else "sh000001")
        self.period = "min"
        self.info: dict = {}
        self.series: list = []          # 分时/5日：[(标签, 价格)]
        self.vwap: list = []            # 分时均价（VWAP），跟 series 等长
        self.kline: list = []           # K线：[(日期, 开, 收, 高, 低)]
        self.prec: float | None = None
        self.err = ""
        self.minimal = False            # 精简模式：只留价格和走势
        self.edit_mode = False          # 双击进入换股
        self.crosshair = None           # (x, y) 逻辑坐标
        self._chart_pts = []            # 走势图折线点（逻辑坐标）
        self._chart_labels = []         # 每个点对应的气泡文字
        self._font8 = None
        self._cr_font = tkfont.Font(family="Consolas", size=8)   # 十字线气泡字体（缓存）
        self._drag_off = (0, 0)
        self._pos = [0, 0]                  # 自己跟踪的窗口位置（winfo 可能滞后）
        self._cache = {}                # symbol -> (info, series, kline, prec, ts) 行情缓存
        self._watch_q = {}              # 自选行情缓存：symbol -> info（价格/涨跌幅）
        self.kcount = 80                # K线显示根数（滚轮缩放）
        self.kline_full = []            # K线全量（300 根），显示时按 kcount 切片
        self.watch_off = 0              # 自选滚动偏移（显示 3 个，滚轮翻页）
        self.notice = ""               # 临时提示（如「已在自选」/「自选已满」）
        # 趋势叠加（Trend SS）：默认全关；只看日K/周K/月K
        self.show_trend = True         # filter 线 + BUY/SELL 标签（默认开启）
        self.show_ribbon = False       # 趋势丝带（开启时隐藏 MA，改用 ALMA 均线）
        self.show_alma = True          # ALMA 均线（只在趋势丝带开启时生效，替代 MA5/20/60）
        self._trend_cache = None       # (kline 列表引用, 结果) 缓存
        self.shrunk = 0                 # 缩小态：0=正常，1=左 2=右 3=上 4=下
        # 布局命中区域（逻辑坐标，与渲染层 render() 严格对齐）
        #   搜索框 y 14~44；周期分段控件 y 193~221，5 段；自选 y ~445+
        self._search_box = (16, 14, W - 16, 44)
        self._period_box = (16, 193, W - 16, 221)

        # 不用 overrideredirect（那会让窗口没有任务栏入口、无法最小化），
        # 改成：正常窗口 + Win32 去标题栏 + 色键抠圆角。
        root.title("行情小窗")
        root.attributes("-topmost", True)
        self._key = "#%02x%02x%02x" % KEY
        root.configure(bg=self._key)
        try:
            root.attributes("-transparentcolor", self._key)
        except Exception as exc:
            print(f"[widget] 色键失败: {exc}", file=sys.stderr)
        try:
            root.attributes("-alpha", 0.0)      # 映射瞬间完全透明，杜绝白框闪一下
        except Exception:
            pass
        # 启动闪白框：先隐藏，等去标题栏 + 定位完成再显示
        root.withdraw()
        root.after(10, self._apply_borderless)
        root.bind("<Map>", lambda _e: self._apply_borderless())   # 立刻去边框，别等 60ms 露白框
        self.k = max(1.0, root.winfo_fpixels("1i") / 96.0)
        root.geometry(f"{int(W * self.k)}x{int(H * self.k)}+0+0")

        from PIL import ImageTk
        self._ImageTk = ImageTk
        self.canvas = tk.Canvas(root, width=int(CW * self.k), height=int(CH * self.k),
                                bg=self._key, highlightthickness=0, highlightbackground=self._key)
        self.canvas.pack(fill="both", expand=True)
        self._photo = None
        self._img_id = self.canvas.create_image(0, 0, anchor="nw")

        self.entry = tk.Entry(root, bg=ENTRY_BG, fg=TEXT, insertbackground=TEXT,
                              relief="flat", font=("Microsoft YaHei UI", 9))
        self.entry.bind("<Return>", self._on_enter)
        self.entry.bind("<Escape>", lambda _e: self._close_entry())
        self.entry.bind("<KeyRelease>", self._on_type)
        self.entry.bind("<Down>", self._sugg_down)
        self.entry.bind("<Up>", self._sugg_up)
        # 模糊搜索下拉
        self.sugg = tk.Listbox(root, bg=ENTRY_BG, fg=TEXT, selectbackground="#3d3d44",
                               selectforeground=TEXT, relief="flat", borderwidth=0,
                               highlightthickness=0, font=("Microsoft YaHei UI", 9),
                               activestyle="none")
        self.sugg.bind("<ButtonRelease-1>", self._sugg_click)
        self.sugg.bind("<Return>", lambda _e: self._sugg_pick())
        self.sugg.bind("<Escape>", lambda _e: self._close_entry())
        self._sugg_items = []
        self._sugg_sel = -1

        self.canvas.bind("<ButtonPress-1>", self._press)
        self.canvas.bind("<B1-Motion>", self._motion)
        self.canvas.bind("<ButtonRelease-1>", self._release)
        self.canvas.bind("<Double-Button-1>", lambda _e: self._enter_edit())
        self.canvas.bind("<Button-3>", self._menu)
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Leave>", lambda _e: self._clear_crosshair())
        self.canvas.bind("<MouseWheel>", self._on_wheel)
        # 上下键翻自选（输入框有焦点时由 _sugg_up/_sugg_down 接管）
        root.bind("<Up>", lambda _e: self._watch_key(-1))
        root.bind("<Down>", lambda _e: self._watch_key(1))

        self._v_trend = tk.BooleanVar(value=True)
        self._v_ribbon = tk.BooleanVar(value=False)
        self._v_alma = tk.BooleanVar(value=True)
        self._v_skin = tk.IntVar(value=1 if XMAS else 0)
        self._v_snow = tk.BooleanVar(value=self.snow)
        self._tray = None          # pystray 图标实例
        self._snow_parts = []
        self._snow_after = None
        self._menu_guard_until = 0.0  # 菜单打开/刚关闭时，不触发「点窗口外」
        self._prev_lbutton = False  # 上一轮左键状态（做按下沿检测）
        self._was_viewable = False  # 上一轮窗口是否可见（防止托盘恢复时误判）
        self._clock_sig = None      # 市场状态 / 时段 / 倒计时签名（变化才重绘）
        self._last_market_state = None
        # 桌宠：可选模块，默认关闭 —— 关着时 _emit 全是空操作，行为与未启用时完全一致
        self._pet = None
        self._bus = None
        self._sink = None
        self._pet_cfg = pet_config.load(_st.get("pet"))
        self._v_pet = tk.BooleanVar(value=self._pet_cfg["enabled"])
        self._v_pet_vis = tk.BooleanVar(value=self._pet_cfg["visible"])
        self._v_bubble = tk.StringVar(value=self._pet_cfg["bubble"])
        self._v_bubble_auto = tk.BooleanVar(value=self._pet_cfg["bubble_auto_alert"])
        self._v_dnd = tk.BooleanVar(value=self._pet_cfg["dnd"])
        self._v_meeting = tk.BooleanVar(value=self._pet_cfg["meeting"])
        self._v_mini = tk.BooleanVar(value=self._pet_cfg["mini_mode"])
        self._v_safe = tk.BooleanVar(value=bool(self._pet_cfg.get("safe_window")))
        self._pet_menu = None                  # 桌宠右键菜单（开着时）
        self._pet_menu_closed_at = 0.0
        self._pet_menu_rb_up = False         # 刚关掉的一小段时间里不再弹（那次右键只负责关）
        self._meeting_until = float(self._pet_cfg.get("meeting_until") or 0.0)
        if self._v_meeting.get() and self._meeting_until and time.time() >= self._meeting_until:
            self._v_meeting.set(False)          # 上次定的会已经开完
            self._meeting_until = 0.0
        self.root.after(5000, self._poll_meeting)
        if self._pet_cfg["enabled"]:
            self._pet_start()
        self._place()
        self.draw()                     # 先把第一帧画出来，显示时不会是空白
        # 先把 Tk 顶层外壳建出来：仍处于 withdrawn + alpha=0，此时去边框/定位，
        # 后续 deiconify 映射的第一帧就已是无边框 + 全透明，不会再闪白框。
        self.root.update_idletasks()
        self._apply_borderless()
        root.after(120, self._show)
        self.refresh()
        self._refresh_watch_quotes()
        root.after(REFRESH_MS, self._tick)
        root.after(15000, self._clock_tick)
        threading.Thread(target=self._refresh_holidays_bg, daemon=True).start()
        root.after(400, self._poll_show)
        root.after(600, self._poll_outside_click)
        if XMAS and self.snow:
            root.after(800, self._snow_start)


    def _show(self):
        """延迟显示：此时去标题栏、定位、第一帧都已就绪。"""
        try:
            self.root.deiconify()
            self._apply_borderless()
            self.root.update_idletasks()
            self.root.attributes("-alpha", 1.0)   # 边框已去掉、首帧已画好，再一次性显示
        except Exception:
            pass

    def _apply_borderless(self):
        hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
        pw, ph = int(W * self.k), int(H * self.k)
        make_borderless(hwnd, pw, ph)
        # 首次映射时 root.geometry(+0+0) 会把窗口放到 (0,0)；这里按 _pos 重新对齐
        try:
            ctypes.windll.user32.SetWindowPos(
                hwnd, 0, self._pos[0], self._pos[1], pw, ph,
                SWP_NOZORDER | SWP_NOACTIVATE)
        except Exception:
            pass

    # ------------------------------------------------ 位置
    def _place(self):
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        pw, ph = int(W * self.k), int(H * self.k)
        self._pos = [(sw - pw) // 2, (sh - ph) // 2]      # 屏幕中央
        # 建窗口外壳前先把位置写进 Tk geometry，避免首帧先出现在左上角 (0,0)
        self.root.geometry(f"{pw}x{ph}+{self._pos[0]}+{self._pos[1]}")

    def _press(self, e):
        self._drag_off = (e.x_root - self._pos[0], e.y_root - self._pos[1])
        self._pressed_xy = (e.x, e.y)
        self._moved = False

    def _motion(self, e):
        nx = e.x_root - self._drag_off[0]
        ny = e.y_root - self._drag_off[1]
        if abs(nx - self._pos[0]) > 3 or abs(ny - self._pos[1]) > 3:
            self._moved = True
        if self._moved:
            if self.shrunk:
                self._move_shrunk(nx, ny)
            else:
                self._move_to(nx, ny)

    def _move_shrunk(self, nx, ny):
        """胶囊态拖动：沿顶边横向滑动。"""
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        pw, ph = int(SHRINK_W * self.k), int(SHRINK_H * self.k)
        x = max(0, min(nx, sw - pw))
        y = 2
        self._pos = [x, y]
        self._shrink_center = (x + pw / 2, y + ph / 2)
        try:
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
            ctypes.windll.user32.SetWindowPos(hwnd, 0, x, y, pw, ph, SWP_NOZORDER | SWP_NOACTIVATE)
        except Exception:
            self.root.geometry(f"{pw}x{ph}+{x}+{y}")

    def _move_to(self, x, y):
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        pw, ph = int(W * self.k), int(H * self.k)
        x = max(0, min(x, sw - pw))
        y = max(0, min(y, sh - ph))
        self._pos = [x, y]
        # 用 SetWindowPos + NOCOPYBITS 拖动：不拷贝旧内容，减少黑色拖影
        try:
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
            ctypes.windll.user32.SetWindowPos(
                hwnd, 0, x, y, 0, 0,
                SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_NOCOPYBITS)
        except Exception:
            self.root.geometry(f"+{x}+{y}")

    def _snap_to_edge(self):
        """贴边吸附：只有上下边会吸附。

        上边 → 缩成横牌胶囊；下边 → 最小化到系统托盘。
        左右边不吸附（窗口就停在松手的位置）。
        """
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        pw, ph = int(W * self.k), int(H * self.k)
        x, y = self._pos
        snap = 50
        edge = 0
        if y < snap:
            y, edge = 0, 3
        elif y > sh - ph - snap:
            y, edge = sh - ph, 4
        self._pos = [max(0, x), max(0, y)]
        # 记录卡片中心（吸附前），胶囊按它定位、展开也回到这里
        self._shrink_center = (self._pos[0] + pw / 2, self._pos[1] + ph / 2)
        if edge == 4:
            # 向下吸附 → 最小化到系统托盘
            self._minimize_to_tray()
        elif edge == 3:
            # 向上吸附 → 缩成横牌胶囊
            self._shrink()
        else:
            try:
                hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
                ctypes.windll.user32.SetWindowPos(
                    hwnd, 0, self._pos[0], self._pos[1], 0, 0,
                    SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE)
            except Exception:
                self.root.geometry(f"+{self._pos[0]}+{self._pos[1]}")

    def _shrink(self):
        """缩成顶边横牌胶囊，位置按卡片中心（吸附前的卡片中心）。"""
        self._snow_clear()
        self.shrunk = 3
        self.edit_mode = False
        self.entry.place_forget()
        self._hide_sugg()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        cx, cy = getattr(self, "_shrink_center", (sw / 2, sh / 2))
        pw, ph = int(SHRINK_W * self.k), int(SHRINK_H * self.k)
        x = int(cx - pw / 2)
        y = 2
        x = max(0, min(x, sw - pw))
        y = max(0, min(y, sh - ph))
        self._pos = [x, y]
        try:
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
            ctypes.windll.user32.SetWindowPos(
                hwnd, 0, x, y, pw, ph, SWP_NOZORDER | SWP_NOACTIVATE)
        except Exception:
            self.root.geometry(f"{pw}x{ph}+{x}+{y}")
        self.draw()

    def _expand(self):
        """从胶囊恢复成完整卡片，位置回到吸附边的卡片中心。"""
        if not self.shrunk:
            return
        self.shrunk = 0
        self._snow_start()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        pw, ph = int(W * self.k), int(H * self.k)
        cx, cy = getattr(self, "_shrink_center", (sw / 2, sh / 2))
        # 只有上边吸附：展开后贴回顶边
        x, y = int(cx - pw / 2), 0
        x = max(0, min(x, sw - pw))
        y = max(0, min(y, sh - ph))
        self._pos = [x, y]
        try:
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
            ctypes.windll.user32.SetWindowPos(
                hwnd, 0, x, y, pw, ph, SWP_NOZORDER | SWP_NOACTIVATE)
        except Exception:
            self.root.geometry(f"{pw}x{ph}+{x}+{y}")
        self.draw()

    # ------------------------------------------------ 菜单
    def _minimize_to_tray(self):
        """最小化到系统托盘（只显示图标，悬浮显示名称+涨跌幅）。"""
        self._snow_clear()
        self.root.withdraw()
        if self._tray is None:
            self._tray = pystray.Icon("行情小窗", _tray_icon(), self._tray_tip_text(),
                                      menu=self._tray_menu())
            self._tray.run_detached()
        else:
            self._tray.title = self._tray_tip_text()
            self._tray.menu = self._tray_menu()      # 桌宠开关变了，菜单项跟着变

    def _restore_from_tray(self):
        """从托盘恢复窗口。"""
        self.root.deiconify()
        self._snow_start()
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.focus_force()
        if self._tray is not None:
            try:
                self._tray.stop()
            except Exception:
                pass
            self._tray = None

    def _tray_tip_text(self):
        info = self.info
        name = info.get("name", "行情小窗")
        px = info.get("price")
        pct = info.get("pct")
        if isinstance(px, (int, float)) and isinstance(pct, (int, float)):
            dec = info_decimals(info, self.symbol)
            chg = chg_text(px, info.get("prev"), dec)
            return " ".join(x for x in (name, fmt_price(px, dec), chg, f"{pct:+.2f}%") if x)
        return name

    def _quit(self):
        save_watch(self.watch)
        if self._tray is not None:
            try:
                self._tray.stop()
            except Exception:
                pass
            self._tray = None
        if self._pet is not None:
            self._pet_stop()
        self.root.destroy()

    # ------------------------------------------------ 桌宠（可选模块）
    def _pet_start(self):
        """启动桌宠：spawn Electron 渲染子进程 + 本进程内跑状态机脑线程。"""
        from pet.events import SignalWatch, ThresholdWatch
        from pet.client import PetClient
        self._thr = ThresholdWatch(self._pet_cfg["thresholds"])
        self._sig = SignalWatch()
        self._pet = PetClient(self._pet_cfg,
                              on_cfg_set=lambda k, v: self.root.after(0, lambda: self._on_pet_cfg_set(k, v)))
        if self._pet.error:
            self._pet_error(self._pet.error)

    def _pet_ok(self) -> bool:
        """桌宠子应用是否真的在跑（enabled 且进程活着）。"""
        if self._pet is None:
            return False
        proc = getattr(self._pet, "_proc", None)
        return proc is not None and proc.poll() is None

    def _pet_diagnose(self):
        """桌宠诊断：起没起、窗口可不可见、被什么藏起来了。"""
        import tkinter.messagebox as mb
        if self._pet is None:
            mb.showwarning("桌宠没启动", "桌宠模块没开（或刚打开还没启动）。\n\n桌宠默认关闭：右键 → 桌宠 → 勾选「桌宠模块」。")
            return
        if not self._pet_ok():
            err = self._pet.error or "桌宠子应用启动后立刻退出了。\n可以试：把 pet-electron 文件夹整个删掉重新解压一遍。"
            mb.showwarning("桌宠没启动", err)
            return
        # 进程在：看它被什么藏起来了
        st = self._pet.fetch_status()
        why = []
        if not self._pet_cfg.get("visible", True):
            why.append("「显示桌宠」没勾（右键 → 桌宠 → 显示桌宠）")
        if self._pet_cfg.get("meeting"):
            why.append("会议模式生效中（右键 → 桌宠 → 会议模式 → 结束）")
        if st and not st.get("winVisible"):
            why.append("Electron 报告窗口未显示（meeting / visible=false）")
        if st.get("mini") or self._pet_cfg.get("mini_mode"):
            why.append("极简模式：桌宠贴在屏幕边缘，只露出一点")
        if st and not st.get("renderedArt"):
            why.append("渲染层没拿到素材（pet-electron/resources/assets 不完整）→ 重新解压 pet-electron.zip")
        pos = st.get("pos") or []
        if pos:
            try:
                sw = ctypes.windll.user32.GetSystemMetrics(0)
                sh = ctypes.windll.user32.GetSystemMetrics(1)
                sc = self._pet._scale()
                if not (0 <= pos[0] * sc <= sw and 0 <= pos[1] * sc <= sh):
                    why.append(f"窗口位置在屏幕外 {pos}（点下面「归位」）")
            except Exception:
                pass
        if not why:
            why.append("窗口应该在显示；如果还是看不到，点下面「归位」把它挪回屏幕中间")
        detail = ""
        if st:
            detail = f"\n\n窗口可见={st.get('winVisible')} 位置={st.get('pos')} mini={st.get('mini')} 状态={st.get('state')}"
        log_tail = ""
        try:
            lp = _cfg_dir() / "pet.log"
            if lp.exists():
                lines = lp.read_text(encoding="utf-8", errors="replace").splitlines()[-8:]
                log_tail = "\n\n最近日志（pet.log）:\n" + "\n".join(l[-110:] for l in lines)
        except Exception:
            pass
        if mb.askyesno("桌宠诊断", "\n".join("· " + w for w in why) + detail + log_tail + "\n\n要把桌宠恢复显示并归位到屏幕中间吗？"):
            self._pet_recover()

    def _pet_recover(self):
        """恢复显示 + 退出极简/会议 + 归位到主屏中间。"""
        self._v_pet_vis.set(True)
        self._v_mini.set(False)
        self._v_meeting.set(False)
        self._meeting_until = 0.0
        self._on_pet_menu()
        # 清掉兼容档位（让下次从正常档位重试）和可能存坏的位置记忆
        try:
            (_cfg_dir() / "pet.ladder").unlink(missing_ok=True)
        except OSError:
            pass
        try:
            self._pet_cfg["pet_pos"] = None
            st = load_settings()
            pp = st.get("pet") if isinstance(st.get("pet"), dict) else {}
            pp["pet_pos"] = None
            st["pet"] = pp
            save_settings(st)
        except Exception:
            pass
        if self._pet is not None:
            try:
                sw = ctypes.windll.user32.GetSystemMetrics(0)
                sh = ctypes.windll.user32.GetSystemMetrics(1)
                sc = self._pet._scale() or 1.0
                self._pet.test_cmd("move", int(sw / sc / 2 - 170), int(sh / sc / 2 - 120))
            except Exception:
                pass

    def _pet_error(self, msg: str):
        """桌宠起不来：弹提示（否则用户只看到「什么都没发生」）。"""
        import tkinter.messagebox as mb
        self.root.after(300, lambda: mb.showwarning("桌宠没能启动", msg))

    def _pet_stop(self):
        self._pet.close()
        self._pet = None

    def _emit(self, type, message="", symbol="", level="info", **data):
        if self._pet is not None:
            self._pet.emit(type, message, symbol, level, **data)   # 走 IPC 发给桌宠进程

    def _pet_on_quote(self, sym, period, info):
        """行情到位：发「刷新完成」，涨跌越阈值 / 趋势信号翻转时各发一次。"""
        if self._pet is None:
            return
        from pet.events import ICONS
        name = info.get("name") or sym
        px, pct, dec = info.get("price"), info.get("pct"), info_decimals(info, sym)
        if not (isinstance(px, (int, float)) and isinstance(pct, (int, float))):
            return
        price, chg, pct_txt = fmt_price(px, dec), chg_text(px, info.get("prev"), dec), f"{pct:+.2f}%"
        self._emit("quote.refresh.ok", f"{name} {pct_txt}", sym, name=name, price=price, chg=chg, pct=pct_txt)
        lvl = self._thr.check(sym, pct)
        if lvl:
            self._emit("quote.threshold", f"{ICONS[lvl]} {name} {pct_txt}", sym, level=lvl,
                       icon=ICONS[lvl], name=name, price=price, pct=pct_txt)
        if period not in ("min", "d5") and self.kline:
            tr = self._trend_data() or {}
            side = self._sig.check(sym, period, self.kline, tr.get("bull", []), tr.get("bear", []))
            if side:
                self._emit("signal.flip", f"{side} 信号出现", sym, side=side, name=name, period=period)

    def _on_pet_menu(self):
        """右键「桌宠」级联：模块开关 / 显示隐藏 / 气泡模式，写回 settings.json。"""
        cfg = self._pet_cfg
        was_enabled = bool(cfg.get("enabled"))
        cfg["enabled"] = bool(self._v_pet.get())
        if cfg["enabled"] and not was_enabled:
            # 从关到开：强制显示 + 退出会议，免得旧设置把桌宠藏起来
            self._v_pet_vis.set(True)
            self._v_meeting.set(False)
            self._meeting_until = 0.0
        cfg["visible"] = bool(self._v_pet_vis.get())
        cfg["bubble"] = self._v_bubble.get()
        cfg["bubble_auto_alert"] = bool(self._v_bubble_auto.get())
        cfg["dnd"] = bool(self._v_dnd.get())
        cfg["meeting"] = bool(self._v_meeting.get())
        cfg["mini_mode"] = bool(self._v_mini.get())
        prev_safe = bool(cfg.get("safe_window"))
        cfg["safe_window"] = bool(self._v_safe.get())
        st = load_settings()
        p = st.get("pet") if isinstance(st.get("pet"), dict) else {}
        cfg["meeting_until"] = self._meeting_until
        p.update(enabled=cfg["enabled"], visible=cfg["visible"], bubble=cfg["bubble"],
                 bubble_auto_alert=cfg["bubble_auto_alert"], dnd=cfg["dnd"],
                 meeting=cfg["meeting"], meeting_until=self._meeting_until,
                 mini_mode=cfg["mini_mode"], safe_window=cfg["safe_window"])
        st["pet"] = p
        save_settings(st)                       # 先存：桌宠进程启动时读 settings.json
        if cfg["enabled"] and self._pet is None:
            self._pet_start()
        elif not cfg["enabled"] and self._pet is not None:
            self._pet_stop()
        elif self._pet is not None:
            if cfg["safe_window"] != prev_safe:  # 安全模式是启动参数 → 重启桌宠生效
                self._pet_stop()
                self._pet_start()
            else:
                self._pet.set_cfg(cfg)          # 运行时变更：显示/隐藏/气泡/极简等

    def _build_pet_menu(self):
        """桌宠菜单（旧构造器，保留兼容）：显示/隐藏 + 极简模式 + 会议模式。"""
        cmd = self._pet_cmd
        m = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT, activebackground=LINE,
                    activeforeground=TEXT, selectcolor=TEXT)
        m.add_checkbutton(label="显示/隐藏", variable=self._v_pet_vis, command=cmd(self._on_pet_menu))
        m.add_checkbutton(label="极简模式", variable=self._v_mini, command=cmd(self._on_pet_menu))
        # 会议模式：隐藏 + 静默，到点自动恢复；生效中显示剩余
        left = self._meeting_left()
        mt = tk.Menu(m, tearoff=0, bg=PANEL, fg=TEXT, activebackground=LINE,
                     activeforeground=TEXT, selectcolor=TEXT)
        mt.add_command(label="隐藏 30 分钟", command=cmd(lambda: self._pet_meeting(30)))
        mt.add_command(label="隐藏 1 小时", command=cmd(lambda: self._pet_meeting(60)))
        mt.add_command(label="隐藏 2 小时", command=cmd(lambda: self._pet_meeting(120)))
        if left:
            mt.add_command(label=f"结束（剩 {left}）", command=cmd(self._pet_meeting_end))
        m.add_cascade(label=("会议模式 · 剩" + left) if left else "会议模式", menu=mt)
        m.bind("<Escape>", lambda e: self._close_pet_menu())
        return m


    def _pet_menu_at(self, x, y):
        """桌宠右键菜单：m.post（不阻塞）+ grab_set_global，菜单窗口提为 topmost（桌宠是
        topmost 会挡菜单，但别 hide 桌宠 —— 不然角色消失）。关闭由 _poll_pet_menu 管。"""
        if self._pet_menu is not None or time.time() < self._pet_menu_closed_at:
            self._close_pet_menu()              # 还开着 / 刚关：这次右键只负责关
            return
        m = self._build_pet_menu()
        self._pet_menu = m
        self._menu_guard_until = time.time() + 15.0   # 菜单开着时点桌面不算「点窗口外」；15s 兜底强制收
        self._pet_input(False)                        # 菜单开着时桌宠不响应点击
        m.post(int(x), int(y))
        self._pet_menu_topmost()                      # 把菜单窗口提为 topmost（桌宠是 topmost）
        try:
            m.grab_set_global()                       # 让菜单项收得到点击，点外面/Esc 自动收
        except Exception:
            pass
        self.root.after(50, self._poll_pet_menu)

    def _pet_menu_topmost(self):
        """找到桌宠菜单的 TkMenu 窗口，提为 topmost（桌宠窗口是 topmost，会盖住普通菜单）。"""
        try:
            u = ctypes.windll.user32
            pid = ctypes.windll.kernel32.GetCurrentProcessId()
            HWND_TOPMOST = -1
            SWP_NOMOVE = 0x2; SWP_NOSIZE = 0x1; SWP_NOACTIVATE = 0x10
            @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
            def cb(hwnd, _):
                pp = ctypes.c_uint32()
                u.GetWindowThreadProcessId(hwnd, ctypes.byref(pp))
                cls = ctypes.create_unicode_buffer(64)
                u.GetClassNameW(hwnd, cls, 64)
                if pp.value == pid and cls.value == "TkMenu":
                    u.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0,
                                   SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
                return True
            u.EnumWindows(cb, 0)
        except Exception:
            pass

    def _pet_cmd(self, fn):
        """菜单项命令：执行后关菜单。菜单用 grab_set_global 抓全局输入，命令跑完必须释放，
        否则抓取挂在已收起的菜单上，所有鼠标/键盘都进死菜单 → 整体卡死。"""
        def run():
            try:
                fn()
            finally:
                self._close_pet_menu()
        return run

    def _close_pet_menu(self):
        m, self._pet_menu = self._pet_menu, None
        if m is not None:
            try:
                m.grab_release()                       # 先放全局抓取，别让输入进死菜单
            except Exception:
                pass
            try:
                m.unpost()
            except Exception:
                pass
            try:
                m.destroy()
            except Exception:
                pass
        self._pet_menu_closed_at = time.time() + 0.3
        self._menu_guard_until = time.time() + 0.4
        self._pet_input(True)
        if self._pet is not None:
            self._pet.set_topmost(True)

    def _poll_pet_menu(self):
        """菜单开着时：Esc / 再右键 / 点外面 / 选完项，grab 一释放就收掉。"""
        if self._pet_menu is None:
            return
        if self.root.grab_current() is None:          # 菜单被关（任何方式）grab 就释放
            self._close_pet_menu()
            return
        if time.time() > self._menu_guard_until:      # 兜底：开太久强制收（别让抓取挂着卡死）
            self._close_pet_menu()
            return
        self.root.after(50, self._poll_pet_menu)

    def _pet_input(self, on: bool):
        """菜单开着时别让桌宠响应点击 —— 点桌面 / 点桌宠关菜单不该触发它的交互。"""
        if self._pet is not None:
            self._pet.set_input(on)

    def _meeting_left(self) -> str:
        if not self._v_meeting.get() or not self._meeting_until:
            return ""
        sec = self._meeting_until - time.time()
        if sec <= 0:
            return ""
        return f"{int(sec // 60) + 1} 分钟" if sec >= 60 else "不到 1 分钟"

    def _pet_meeting(self, mins: int):
        """会议模式：隐藏 + 静默，到点自动恢复。"""
        self._v_meeting.set(True)
        self._meeting_until = time.time() + mins * 60
        self._on_pet_menu()

    def _pet_meeting_end(self):
        self._v_meeting.set(False)
        self._meeting_until = 0.0
        self._on_pet_menu()

    def _poll_meeting(self):
        try:
            if self._v_meeting.get() and self._meeting_until and time.time() >= self._meeting_until:
                self._pet_meeting_end()         # 到点自动恢复
        except Exception:
            pass
        self.root.after(5000, self._poll_meeting)

    def _on_pet_cfg_set(self, key, value):
        """桌宠进程自己改了设置（比如点 mini 解锁极简 / 拖拽后位置记忆）：同步并落盘。"""
        if key == "notice":
            import tkinter.messagebox as mb
            text = str(value or "")
            if text and text != getattr(self, "_pet_last_notice", None):
                self._pet_last_notice = text
                mb.showwarning("桌宠", text)
            return
        if key == "mini_mode":
            self._v_mini.set(bool(value))
            self._on_pet_menu()
        elif key == "pet_pos" and isinstance(value, (list, tuple)) and len(value) == 2:
            try:
                self._pet_cfg["pet_pos"] = [int(value[0]), int(value[1])]
            except (TypeError, ValueError):
                return
            st = load_settings()
            p = st.get("pet") if isinstance(st.get("pet"), dict) else {}
            p["pet_pos"] = self._pet_cfg["pet_pos"]
            st["pet"] = p
            save_settings(st)

    def _pet_toggle_visible(self):
        self._v_pet_vis.set(not self._v_pet_vis.get())
        self._on_pet_menu()

    def _tray_menu(self):
        items = [pystray.MenuItem("恢复显示",
                                  lambda: self.root.after(0, self._restore_from_tray),
                                  default=True)]
        if self._pet is not None:
            items.append(pystray.MenuItem("桌宠：显示/隐藏",
                                          lambda: self.root.after(0, self._pet_toggle_visible)))
        items.append(pystray.MenuItem("退出", lambda: self.root.after(0, self._quit)))
        return pystray.Menu(*items)

    def _menu(self, e):
        m = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT, activebackground=LINE,
                    activeforeground=TEXT)
        m.add_command(label="切换亮色/暗色", command=self._toggle_theme)
        m.add_command(label="把当前股票加入自选", command=self._add_watch)
        m.add_command(label="把当前股票移出自选", command=self._remove_current)
        m.add_command(label=f"编辑 watchlist.json（共 {len(self.watch)} 只）",
                      command=self._edit_watchfile)
        m.add_command(label="重新加载自选", command=self._reload_watch)
        m.add_separator()
        tr = tk.Menu(m, tearoff=0, bg=PANEL, fg=TEXT,
                     activebackground=LINE, activeforeground=TEXT,
                     selectcolor=TEXT)
        tr.add_checkbutton(label="显示趋势信号", variable=self._v_trend,
                           command=self._on_trend_menu)
        tr.add_checkbutton(label="趋势丝带", variable=self._v_ribbon,
                           command=self._on_trend_menu)
        tr.add_checkbutton(label="ALMA 均线（丝带开启时替代 MA）", variable=self._v_alma,
                           command=self._on_trend_menu)
        m.add_cascade(label="趋势叠加", menu=tr)
        sk = tk.Menu(m, tearoff=0, bg=PANEL, fg=TEXT,
                     activebackground=LINE, activeforeground=TEXT,
                     selectcolor=TEXT)
        sk.add_radiobutton(label="默认", variable=self._v_skin, value=0,
                           command=self._on_skin_menu)
        sk.add_radiobutton(label="圣诞限定", variable=self._v_skin, value=1,
                           command=self._on_skin_menu)
        sk.add_separator()
        sk.add_checkbutton(label="雪花飘落（很淡）", variable=self._v_snow,
                           command=self._on_skin_menu)
        m.add_cascade(label="皮肤", menu=sk)
        pm = tk.Menu(m, tearoff=0, bg=PANEL, fg=TEXT, activebackground=LINE,
                     activeforeground=TEXT, selectcolor=TEXT)
        pm.add_checkbutton(label="桌宠模块", variable=self._v_pet, command=self._on_pet_menu)
        if self._pet_cfg["enabled"] and not self._pet_ok():
            # 勾了但没起来（多半是缺 pet-electron 目录）→ 菜单里直接给提示
            pm.add_command(label="⚠ 桌宠没启动，点这里看原因", command=self._pet_diagnose)
        elif self._pet_cfg["enabled"] and (not self._pet_cfg.get("visible", True)
                                         or self._pet_cfg.get("meeting")):
            pm.add_command(label="⚠ 桌宠被藏起来了，点这里诊断", command=self._pet_diagnose)
        pm.add_checkbutton(label="显示桌宠", variable=self._v_pet_vis, command=self._on_pet_menu)
        # 桌宠级联菜单：极简模式 → 休眠（免打扰） → 会议模式
        pm.add_checkbutton(label="极简模式", variable=self._v_mini, command=self._on_pet_menu)
        pm.add_checkbutton(label="休眠（免打扰）", variable=self._v_dnd, command=self._on_pet_menu)
        pm.add_checkbutton(label="安全模式（不透明窗口）", variable=self._v_safe, command=self._on_pet_menu)
        meet = tk.Menu(pm, tearoff=0, bg=PANEL, fg=TEXT, activebackground=LINE,
                       activeforeground=TEXT, selectcolor=TEXT)
        meet.add_command(label="隐藏 30 分钟", command=lambda: self._pet_meeting(30))
        meet.add_command(label="隐藏 1 小时", command=lambda: self._pet_meeting(60))
        meet.add_command(label="隐藏 2 小时", command=lambda: self._pet_meeting(120))
        left = self._meeting_left()
        if left:
            meet.add_command(label=f"结束（剩 {left}）", command=self._pet_meeting_end)
        pm.add_cascade(label=("会议模式 · 剩" + left) if left else "会议模式", menu=meet)
        pm.add_separator()
        bub = tk.Menu(pm, tearoff=0, bg=PANEL, fg=TEXT, activebackground=LINE,
                      activeforeground=TEXT, selectcolor=TEXT)
        for lab, val in (("简略", "brief"), ("详细", "detail"), ("隐藏", "off")):
            bub.add_radiobutton(label=lab, variable=self._v_bubble, value=val,
                                command=self._on_pet_menu)
        pm.add_cascade(label="气泡", menu=bub)
        pm.add_checkbutton(label="重要提醒自动弹", variable=self._v_bubble_auto,
                           command=self._on_pet_menu)
        m.add_cascade(label="桌宠", menu=pm)
        m.add_command(label="最小化到托盘", command=self._minimize_to_tray)
        m.add_separator()
        m.add_command(label="退出", command=self._quit)
        # 菜单打开期间 / 选完菜单项的瞬间，都不算「点了窗口外」
        self._menu_guard_until = time.time() + 15.0
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()
            self._menu_guard_until = time.time() + 0.4

    def _toggle_theme(self):
        """切换亮色/暗色主题，更新所有控件配色后重绘。"""
        apply_theme(not LIGHT)
        self.entry.configure(bg=ENTRY_BG, fg=TEXT, insertbackground=TEXT)
        self.sugg.configure(bg=ENTRY_BG, fg=TEXT, selectforeground=TEXT)
        self.root.configure(bg=self._key)
        self.draw()
        self._snow_start()

    def _on_skin_menu(self):
        """皮肤 / 雪花开关：只换配色 token 和装饰，不改涨跌色 / 布局。"""
        global XMAS
        XMAS = bool(self._v_skin.get())
        if not XMAS:                      # 切回默认皮肤时，雪花一起关掉
            self._v_snow.set(False)
        self.snow = bool(self._v_snow.get()) and XMAS
        save_settings({"skin": "xmas" if XMAS else "default", "snow": self.snow})
        apply_theme(LIGHT)
        self.draw()
        self._snow_start()

    # ------------------------------------------------ 雪花飘落（圣诞皮肤，默认关）
    def _snow_clear(self):
        try:
            self.canvas.delete("snow")
        except Exception:
            pass
        self._snow_parts = []
        if self._snow_after is not None:
            try:
                self.root.after_cancel(self._snow_after)
            except Exception:
                pass
            self._snow_after = None

    def _snow_start(self):
        self._snow_clear()
        if not (XMAS and self.snow and self.shrunk == 0):
            return
        rng = random.Random(20261225)
        for i in range(16):
            tier = 1 if i < 4 else 0                  # 4 颗稍亮的小星点 + 12 颗极淡小点
            # 只落在左右边缘带，不进价格 / 图表中心
            if i % 2 == 0:
                x = rng.uniform(20, 30)
            else:
                x = rng.uniform(W - 30, W - 20)
            y = rng.uniform(26, H - 26)
            r = rng.uniform(1.2, 1.7) if tier else rng.uniform(0.6, 0.95)
            sp = rng.uniform(0.15, 0.4)               # 极慢
            self._snow_parts.append([x, y, r, sp, rng.uniform(0, 6.28), tier])
        self._snow_draw()
        self._snow_after = self.root.after(140, self._snow_tick)

    def _snow_draw(self):
        self.canvas.delete("snow")
        if not (XMAS and self.snow and self.shrunk == 0):
            return
        for x, y, r, sp, ph, tier in self._snow_parts:
            if LIGHT:
                col = "#aab5c2" if tier else "#d0d7de"
            else:
                col = "#8a97a8" if tier else "#4f5a66"
            px, py, pr = x * self.k, y * self.k, max(1.0, r * self.k)
            self.canvas.create_oval(px - pr, py - pr, px + pr, py + pr,
                                    fill=col, outline="", tags="snow")

    def _snow_tick(self):
        self._snow_after = None
        if not (XMAS and self.snow and self.shrunk == 0):
            self._snow_clear()
            return
        t = time.time()
        for p in self._snow_parts:
            p[1] += p[3]
            p[0] += math.sin(t * 0.5 + p[4]) * 0.08
            if p[1] > H - 24:
                p[1] = 26
        self._snow_draw()
        self._snow_after = self.root.after(140, self._snow_tick)

    def _trend_data(self):
        """趋势信号（TSS）— 只在 kline 数据变了才重算（缓存按列表对象判断）。"""
        c = self._trend_cache
        if c is not None and c[0] is self.kline and c[1] == self.period:
            return c[2]
        try:
            val = compute_trend(self.kline, period=self.period) if self.kline else None
        except Exception:
            val = None
        self._trend_cache = (self.kline, self.period, val)
        return val

    def _on_trend_menu(self):
        """菜单里三个开关变了 → 同步属性并立即重绘。"""
        self.show_trend = bool(self._v_trend.get())
        self.show_ribbon = bool(self._v_ribbon.get())
        self.show_alma = bool(self._v_alma.get())
        self.draw()

    def _watch_key(self, delta: int):
        """上下键翻自选。编辑中不动（输入框的 ▲▼ 是选候选）。"""
        if self.edit_mode or self.shrunk:
            return
        self._scroll_watch(delta)

    def _scroll_watch(self, delta: int):
        """自选列表滚动 delta 行（显示 WATCH_ROWS 行，存 WATCH_MAX 只）。"""
        n = len(self.watch)
        max_off = max(0, n - WATCH_ROWS)
        new_off = max(0, min(max_off, self.watch_off + delta))
        if new_off != self.watch_off:
            self.watch_off = new_off
            self.notice = ""
            self.draw()

    def _reveal_watch(self, idx: int):
        """把第 idx 项滚进可见区。"""
        if idx < 0:
            return
        if idx < self.watch_off:
            self.watch_off = idx
        elif idx >= self.watch_off + WATCH_ROWS:
            self.watch_off = max(0, idx - WATCH_ROWS + 1)

    def _set_notice(self, text: str, ms: int = 1800):
        """顶部临时提示（1.8 秒后自动清掉）。"""
        self.notice = text
        self.draw()

        def clear():
            if self.notice == text:
                self.notice = ""
                self.draw()

        self.root.after(ms, clear)

    def _edit_watchfile(self):
        """用系统默认程序打开 watchlist.json（重度用户入口）。"""
        try:
            save_watch(self.watch)
            os.startfile(str(_cfg_file()))
        except Exception as exc:
            print(f"[widget] 打开 watchlist.json 失败: {exc}", file=sys.stderr)

    def _reload_watch(self):
        """从磁盘重新读取自选（外部改完文件后不用重启）。"""
        self.watch = load_watch()
        self.watch_off = 0
        self.draw()

    def _add_watch(self):
        """把当前正在显示的标的加入自选。

        - 已在列表里（可能在滚动区看不到）→ 滚到它并提示
        - 已满 WATCH_MAX 只 → 提示，不加
        - 否则追加到末尾并滚过去（不挤掉前面的）
        """
        sym = self.symbol
        nm = (self.info or {}).get("name") or sym
        idx = next((i for i, (s, _) in enumerate(self.watch) if s == sym), -1)
        if idx >= 0:
            self._reveal_watch(idx)
            self._set_notice("已在自选")
            return
        if len(self.watch) >= WATCH_MAX:
            self._set_notice(f"自选已满（{WATCH_MAX} 只）")
            return
        self.watch.append((sym, nm))
        if not save_watch(self.watch):
            self.watch.pop()
            self._set_notice("自选保存失败（权限/磁盘）")
            return
        self._reveal_watch(len(self.watch) - 1)
        self.notice = ""
        self._emit("user.edit", "", sym)
        self.draw()

    def _remove_current(self):
        old = self.watch
        self.watch = [(s, n) for s, n in old if s != self.symbol]
        if not save_watch(self.watch):
            self.watch = old
            self._set_notice("自选保存失败（权限/磁盘）")
            return
        max_off = max(0, len(self.watch) - WATCH_ROWS)
        self.watch_off = max(0, min(self.watch_off, max_off))
        self.draw()

    # ------------------------------------------------ 模糊搜索
    def _on_type(self, _e=None):
        """每敲一个字符就做一次模糊搜索，更新下拉建议。"""
        q = self.entry.get().strip()
        if not q:
            self._hide_sugg()
            return
        hits = search(q, 8)
        self._sugg_items = hits
        self._sugg_sel = -1
        if hits:
            self._show_sugg(hits)
        else:
            self._hide_sugg()

    def _show_sugg(self, hits):
        self.sugg.delete(0, "end")
        x0, y0, x1, y1 = self._search_box
        self.sugg.place(x=int(x0 * self.k), y=int((y1 + 4) * self.k),
                        width=int((x1 - x0) * self.k))
        self.sugg.configure(height=len(hits))
        self.sugg.update_idletasks()
        box_w = self.sugg.winfo_width()       # 实际宽度（含边框，物理像素）
        f = tkfont.Font(family="Microsoft YaHei UI", size=9)
        space_w = f.measure(" ") or 6
        for sym, nm in hits:
            pad = box_w - f.measure("  " + nm) - f.measure(sym) - 6
            n = max(1, int(pad / space_w))
            self.sugg.insert("end", "  " + nm + " " * n + sym)
        self.sugg.lift()

    def _hide_sugg(self):
        self.sugg.place_forget()

    def _sugg_down(self, _e=None):
        if not self._sugg_items:
            return
        self._sugg_sel = min(self._sugg_sel + 1, len(self._sugg_items) - 1)
        self.sugg.selection_clear(0, "end")
        self.sugg.selection_set(self._sugg_sel)
        self.sugg.activate(self._sugg_sel)
        return "break"

    def _sugg_up(self, _e=None):
        if not self._sugg_items:
            return
        self._sugg_sel = max(self._sugg_sel - 1, 0)
        self.sugg.selection_clear(0, "end")
        self.sugg.selection_set(self._sugg_sel)
        self.sugg.activate(self._sugg_sel)
        return "break"

    def _sugg_click(self, _e=None):
        self._sugg_sel = self.sugg.curselection()[0] if self.sugg.curselection() else -1
        self._sugg_pick()

    def _sugg_pick(self):
        if 0 <= self._sugg_sel < len(self._sugg_items):
            sym, _nm = self._sugg_items[self._sugg_sel]
            self.symbol = sym
            self.entry.delete(0, "end")
            self.edit_mode = False
            self._hide_sugg()
            self.root.focus_set()
            self.refresh()

    # ------------------------------------------------ 换股
    def _enter_edit(self):
        self.edit_mode = True
        self._emit("user.edit", "", self.symbol)
        self.entry.focus_set()
        self.draw()

    def _close_entry(self):
        self.edit_mode = False
        self.entry.delete(0, "end")
        self._hide_sugg()
        self.root.focus_set()
        self.draw()

    def _on_enter(self, _e=None):
        # 先看下拉里有没有选中的，有就用它；否则取第一条结果
        if self._sugg_items:
            if self._sugg_sel < 0:
                self._sugg_sel = 0
            self._sugg_pick()
            return
        q = self.entry.get().strip()
        if not q:
            self._close_entry()
            return
        hits = search(q, 1)
        if hits:
            self.symbol = hits[0][0]
            self.entry.delete(0, "end")
            self.edit_mode = False
            self._hide_sugg()
            self.root.focus_set()
            self.refresh()
        else:
            self.err = f"没找到「{q}」"
            self.draw()

    def _release(self, e):
        if self.shrunk:
            if not self._moved:
                self._expand()                 # 胶囊 → 展开成完整卡片
            return
        if self._moved:
            self._snap_to_edge()
            return
        lx, ly = e.x / self.k, e.y / self.k
        # 周期分段控件点击
        x0, y0, x1, y1 = self._period_box
        if x0 <= lx <= x1 and y0 <= ly <= y1:
            n = len(PERIODS)
            seg_w = (x1 - x0 - 6) / n
            idx = int((lx - (x0 + 3)) / seg_w)
            idx = max(0, min(n - 1, idx))
            self.edit_mode = False
            self.entry.delete(0, "end")
            self._hide_sugg()
            self.root.focus_set()
            self._set_period(PERIODS[idx][1])
            return
        # 搜索框点击 → 进入换股
        sx0, sy0, sx1, sy1 = self._search_box
        if sx0 <= lx <= sx1 and sy0 <= ly <= sy1:
            self.edit_mode = True
            self.entry.focus_set()
            self.draw()
            return
        # 自选区点击 → 换股（整行高度都可点，用四舍五入到最近行）
        if ly >= WATCH_Y0 - 10:
            n = len(self.watch)
            if n:
                row = int((ly - WATCH_Y0 + WATCH_H / 2) // WATCH_H)
                idx = self.watch_off + row
                if 0 <= row < WATCH_ROWS and idx < n:
                    self.edit_mode = False
                    self._hide_sugg()
                    self.root.focus_set()
                    self.switch_to(self.watch[idx][0])
                    return
        # 其它地方 → 收起输入框（不再切换精简模式，避免「点一下卡片就消失」）
        self.edit_mode = False
        self.entry.delete(0, "end")
        self._hide_sugg()
        self.root.focus_set()
        self.draw()

    # ------------------------------------------------ 十字线
    def _on_motion(self, e):
        if self.shrunk or self.edit_mode:
            self._clear_crosshair()
            return
        # canvas 事件坐标是物理像素，÷k 换到逻辑坐标，才能和图表区域比对
        self.crosshair = (e.x / self.k, e.y / self.k)
        self._draw_crosshair_overlay()

    def _draw_crosshair_overlay(self):
        """十字线用 tkinter 画（便宜），不重渲染整张 PIL 卡。"""
        c = self.canvas
        # 清掉上次画的十字线（用一个专用 tag）
        c.delete("crosshair")
        if not self.crosshair or not self._chart_pts:
            return
        mx, my = self.crosshair
        x, y, x2, y2 = CHART_BOX
        if not (x <= mx <= x2 and y <= my <= y2):
            return
        pts = self._chart_pts
        idx = min(range(len(pts)), key=lambda i: abs(pts[i][0] - mx))
        px, py = pts[idx]
        px_p, py_p = px * self.k, py * self.k
        x_p, y_p = x * self.k, y * self.k
        x2_p, y2_p = x2 * self.k, y2 * self.k
        cr_line = ("#b08a4a" if LIGHT else "#e2c58a") if XMAS else ("#9a9aa2" if LIGHT else "#8b95a3")
        c.create_line(x_p, py_p, x2_p, py_p, fill=cr_line, dash=(3, 3), tags="crosshair")
        c.create_line(px_p, y_p, px_p, y2_p, fill=cr_line, dash=(3, 3), tags="crosshair")
        # 气泡
        txt = self._chart_labels[idx] if idx < len(self._chart_labels) else ""
        f = self._cr_font
        tw = f.measure(txt)
        bw = tw + 16
        bx = min(max(px - bw / 2, x), x2 - bw) * self.k
        by = (y + 4) * self.k
        # 去描边后只靠底色区分 —— 浅色下白底和卡片底(245)几乎一样，用浅灰拉开一点
        cr_bub = "#e8e8ec" if LIGHT else "#3a3a40"
        cr_txt = "#1e1e23" if LIGHT else "#e8edf3"
        c.create_rectangle(bx, by, bx + bw * self.k, by + 19 * self.k,
                           fill=cr_bub, outline=cr_bub, tags="crosshair")
        c.create_text(bx + bw * self.k / 2, by + 9.5 * self.k, text=txt,
                      fill=cr_txt, font=f, tags="crosshair")

    def _clear_crosshair(self):
        if self.crosshair:
            self.crosshair = None
            self.canvas.delete("crosshair")

    # ------------------------------------------------ 刷新
    def refresh(self):
        """后台线程抓行情，抓完回主线程刷新界面（不阻塞，切换不卡）。"""
        sym, period, kcount = self.symbol, self.period, self.kcount
        self._emit("quote.refresh.start", "", sym)
        threading.Thread(target=self._fetch, args=(sym, period, kcount), daemon=True).start()

    def _fetch(self, sym, period, kcount):
        try:
            info = fetch_quote(sym)
            if not info:
                self.root.after(0, self._on_fetch_err)
                return
            series, kline, kline_full, prec, vwap = [], [], [], None, []
            if period == "min":
                series, prec, vwap = fetch_minute(sym)
                if prec is None:
                    prec = info.get("prev")
            elif period == "d5":
                series, prec = fetch_5day(sym)
                if prec is None:
                    prec = info.get("prev")
            else:
                kline_full = fetch_kline(sym, period, count=300)
                kline = kline_full[-kcount:]
            self._cache[(sym, period)] = (info, list(series), list(kline), prec,
                                          list(vwap), time.time())
            self.root.after(0, lambda: self._on_fetch_ok(
                sym, period, info, series, kline, prec, kline_full, vwap))
        except Exception:
            self.root.after(0, self._on_fetch_err)

    def _refresh_watch_quotes(self):
        """后台批量拉自选实时行情（价格 / 涨跌幅），回主线程更新并重绘。"""
        syms = [s for s, _ in self.watch]
        if not syms:
            return

        def work():
            out = fetch_quotes(syms)
            if out:
                self.root.after(0, lambda: self._on_watch_quotes(out))

        threading.Thread(target=work, daemon=True).start()

    def _on_watch_quotes(self, out):
        self._watch_q.update(out)
        # 顺便把自选里过期的名称刷新一下
        changed = False
        for i, (s, n) in enumerate(self.watch):
            nm = (out.get(s) or {}).get("name")
            if nm and nm != n:
                self.watch[i] = (s, nm)
                changed = True
        if changed:
            save_watch(self.watch)
        self.draw()

    def _on_fetch_ok(self, sym, period, info, series, kline, prec, kline_full, vwap=None):
        if sym != self.symbol or period != self.period:
            return                      # 用户已经切走，丢弃
        self.info = info
        self.series, self.kline, self.prec = series, kline, prec
        self.vwap = list(vwap or [])
        if kline_full:
            self.kline_full = kline_full
        self.err = ""
        self._watch_q[sym] = info
        self._pet_on_quote(sym, period, info)
        self._chart_pts, self._chart_labels = compute_chart(
            period, series, prec, kline, info_decimals(info, sym))
        for i, (s, n) in enumerate(self.watch):
            if s == self.symbol and info.get("name"):
                self.watch[i] = (s, info["name"])
        self._update_title()
        self.draw()

    def _update_title(self):
        """窗口标题显示当前标的 + 涨跌。"""
        info = self.info
        name = info.get("name", "")
        px = info.get("price")
        pct = info.get("pct")
        if name and isinstance(px, (int, float)) and isinstance(pct, (int, float)):
            dec = info_decimals(info, self.symbol)
            chg = chg_text(px, info.get("prev"), dec)
            txt = " ".join(x for x in (name, fmt_price(px, dec), chg, f"{pct:+.2f}%") if x)
            self.root.title(txt)
            if self._tray is not None:
                self._tray.title = txt

    def _on_fetch_err(self):
        self.err = "行情获取失败"
        self._emit("quote.error", "行情获取失败", self.symbol)
        self.draw()

    def switch_to(self, sym):
        """切到某标的：先吃缓存秒切；没缓存就先显示名称（图表清空），后台再拉。"""
        if sym == self.symbol:
            return
        self.symbol = sym
        key = (sym, self.period)
        ent = self._cache.get(key)
        if ent and time.time() - ent[5] < 120:
            info, series, kline, prec, vwap, _ts = ent
            self.info = info
            self.series, self.kline, self.prec = series, kline, prec
            self.vwap = list(vwap or [])
            self._chart_pts, self._chart_labels = compute_chart(
                self.period, self.series, self.prec, self.kline,
                info_decimals(info, sym))
            self.err = ""
            self.draw()
            self.root.after(600, self.refresh)    # 后台静默再刷最新
            return
        # 首次切换：立刻显示名称 + 清空旧图表，再后台抓（避免显示上一只的旧数据）
        for s, n in self.watch:
            if s == sym:
                self.info = {"name": n, "code": sym}
                break
        else:
            self.info = {"name": sym, "code": sym}
        self.series, self.kline, self.prec = [], [], None
        self.vwap = []
        self._chart_pts, self._chart_labels = [], []
        self.err = ""
        self.draw()
        self.refresh()

    def _tick(self):
        st, _ = market_state(self.symbol, dt.datetime.now())
        closed = st in ("CLOSED",)
        if closed and self.period in ("min", "d5"):
            # 收盘/休市后分时数据已冻结，不再重拉（避免「还在动」）
            pass
        else:
            self.refresh()
        self._refresh_watch_quotes()
        self.root.after((300000 if closed else REFRESH_MS), self._tick)

    def _clock_tick(self):
        """轻量时钟：市场状态 / 时段 / 倒计时变化时重绘；跨时段自动刷新行情。"""
        try:
            mk = market_info(self.symbol, dt.datetime.now())
            sig = (mk["state"], mk["session"], mk["countdown"])
            prev = self._last_market_state
            self._last_market_state = mk["state"]
            if prev != mk["state"]:
                self._emit("market.state", mk["state"], self.symbol, state=mk["state"])
            changed = sig != self._clock_sig
            self._clock_sig = sig
            if prev is not None and prev != mk["state"]:
                self.refresh()
                self._refresh_watch_quotes()
                changed = True
            if changed:
                self.draw()
        except Exception:
            pass
        self.root.after(15000, self._clock_tick)

    def _refresh_holidays_bg(self):
        """后台按年抓取休市表；拿到新数据后回到主线程重绘。"""
        try:
            if refresh_holidays_cache():
                self.root.after(0, self.draw)
        except Exception:
            pass

    def _poll_outside_click(self):
        """展开态下点击窗口外 → 最小化到托盘。胶囊态不处理。

        关键是用 GetAsyncKeyState 的**低位（latched）**：自上次读取以来按下过
        就置位。只看高位（此刻是否按下）的话，轮询会漏掉短于轮询间隔的点击
        （常见 60~120ms）—— 表现就是「要点好几次才成功」。
        """
        try:
            v = ctypes.windll.user32.GetAsyncKeyState(0x01)
            down_now = bool(v & 0x8000)          # 此刻按着
            pressed_since = bool(v & 0x0001)     # 上次读之后按下过（读后自动清零）
            edge = down_now and not self._prev_lbutton
            self._prev_lbutton = down_now
            fired = pressed_since or edge

            if fired and self._pet_menu is not None:
                self._close_pet_menu()                    # 点菜单外：直接关菜单（grab 不会自动收），不缩卡片
                self._prev_lbutton = False
                self.root.after(60, self._poll_outside_click)
                return
            was_viewable = self._was_viewable
            now_viewable = bool(self.root.winfo_viewable())
            self._was_viewable = now_viewable

            # 窗口刚恢复显示的那一轮不判定 —— 否则「点托盘图标恢复」会被
            # 当成外部点击，立刻又缩回去。
            # 胶囊态不处理（单击胶囊是展开，不是最小化）
            if (fired and not self.shrunk and was_viewable and now_viewable
                    and self.root.grab_current() is None
                    and time.time() >= self._menu_guard_until):
                pt = wintypes.POINT()
                ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
                hwnd = (ctypes.windll.user32.GetParent(self.root.winfo_id())
                        or self.root.winfo_id())
                rc = wintypes.RECT()
                ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rc))
                if self._pet is not None and self._pet.in_window(pt.x, pt.y):
                    pass                      # 点的是桌宠窗口（含透明空白），不算「窗口外」
                elif not (rc.left <= pt.x < rc.right and rc.top <= pt.y < rc.bottom):
                    self._minimize_to_tray()
        except Exception:
            pass
        self.root.after(60, self._poll_outside_click)

    def _poll_show(self):
        """轮询单实例信号：另一个进程写了 instance.show → 展开并前置；
        写了 instance.pet-wake → 唤醒被隐藏的桌宠。"""
        try:
            flag = _cfg_dir() / "instance.show"
            if flag.exists():
                flag.unlink()
                if self.shrunk:
                    self._expand()
                self.root.deiconify()
                self.root.lift()
                self.root.attributes("-topmost", True)
                self.root.focus_force()
            wake = _cfg_dir() / "instance.pet-wake"
            if wake.exists():
                wake.unlink()
                if self._pet is not None and not self._v_pet_vis.get():
                    self._v_pet_vis.set(True)
                    self._on_pet_menu()               # 唤醒桌宠（显示 + 落盘）
        except Exception:
            pass
        self.root.after(400, self._poll_show)

    def _set_period(self, p):
        self.period = p
        self.refresh()

    def _on_wheel(self, e):
        """滚轮：自选区翻页；图表区 K 线缩放。"""
        if self.shrunk:
            return
        lx, ly = e.x / self.k, e.y / self.k
        # 自选区滚轮 → 翻自选（3 行可见，可存 20 只）
        if ly >= WATCH_Y0 - 12:
            self._scroll_watch(1 if e.delta < 0 else -1)
            return
        # 图表区滚轮 → K 线缩放
        if self.period in ("min", "d5"):
            return
        x0, y0, x1, y1 = CHART_BOX
        if not (x0 <= lx <= x1 and y0 <= ly <= y1):
            return
        delta = -1 if e.delta > 0 else 1      # 上滚 = 放大 = 根数变少
        self.kcount = max(20, min(300, self.kcount + delta * 10))
        if hasattr(self, "kline_full") and self.kline_full:
            self.kline = self.kline_full[-self.kcount:]
        self._chart_pts, self._chart_labels = compute_chart(
            self.period, self.series, self.prec, self.kline,
            info_decimals(self.info, self.symbol))
        self.draw()

    # ------------------------------------------------ 绘制
    def _build_state(self) -> dict:
        """把当前数据整理成渲染层要的 state。"""
        info = self.info
        name = info.get("name") or "—"
        code = info.get("code") or ""
        px = info.get("price")
        pct = info.get("pct")
        col = C_TEXT3 if pct in (None, 0) else (C_UP if pct > 0 else C_DOWN)
        dec = info_decimals(info, self.symbol)

        px_txt = fmt_price(px, dec)
        pct_txt = f"{pct:+.2f}%" if isinstance(pct, (int, float)) else "--"
        chg_txt = chg_text(px, info.get("prev"), dec)
        stats = [("昨收", fmt_price(info.get("prev"), dec)),
                 ("今开", fmt_price(info.get("open"), dec)),
                 ("最高", fmt_price(info.get("high"), dec)),
                 ("最低", fmt_price(info.get("low"), dec))]
        now = dt.datetime.now()
        holidays = load_holidays(now)
        mk = market_info(self.symbol, now, holidays)
        st = mk["state"]
        stc_rgb = {"LIVE": C_UP, "PRE": MUTED, "AH": MUTED, "BREAK": MUTED}.get(st, DIM)
        if XMAS and st == "BREAK":
            stc_rgb = (236, 198, 118) if not LIGHT else (170, 128, 56)   # 圣诞：BREAK 暖金小灯点
        watch_states = {sym: market_info(sym, now, holidays)["state"] for sym, _ in self.watch}

        minute, prec = ([], None)
        kline = []
        if self.period == "min":
            minute, prec = self.series, self.prec
            tail = fmt_crosshair(minute[-1][0]) if minute else "--"
            kind = "min"
        elif self.period == "d5":
            minute, prec = self.series, self.prec
            tail = fmt_crosshair(minute[-1][0]) if minute else "--"
            kind = "min"
        else:
            kline = self.kline
            tail = kline[-1][0] if kline else "--"
            kind = "k"
        axis_ticks = compute_axis_ticks(self.period, minute, kline)
        trend = None
        if kind == "k" and (self.show_trend or self.show_ribbon):
            trend = self._trend_data()
        ma5 = compute_ma(kline, 5) if kind == "k" else []
        ma20 = compute_ma(kline, 20) if kind == "k" else []
        ma60 = compute_ma(kline, 60) if kind == "k" else []

        amt = info.get("amount")
        to = info.get("turnover")
        foot = "数据 腾讯公开接口"
        if amt:
            foot += f" · 成交额 {amt / 10000:.2f}亿" if amt > 10000 else f" · 成交额 {amt:.0f}万"
        if to:
            foot += f" · 换手 {to:.2f}%"
        vr = info.get("volume_ratio")
        if isinstance(vr, (int, float)):
            foot += f" · 量比 {vr:.2f}"
        foot += " · 不构成投资建议"

        return {
            "name": name, "code": code.lstrip(".").upper(),
            "price_txt": px_txt, "pct_txt": pct_txt, "chg_txt": chg_txt, "price_color": col,
            "decimals": dec,
            "currency": currency_label(self.symbol, code),
            "stats": stats, "state": st, "state_color": stc_rgb,
            "market": mk["market"], "session": mk["session"],
            "countdown_label": mk["countdown_label"], "countdown": mk["countdown"],
            "watch_states": watch_states,
            "periods": PERIODS, "period": self.period,
            "chart_kind": kind, "minute": minute, "kline": kline, "prec": prec,
            "chart_tail": tail, "watch": self.watch, "symbol": self.symbol,
            "watch_off": self.watch_off, "notice": self.notice,
            "watch_q": self._watch_q,
            "vwap": self.vwap if self.period == "min" else [],
            "trend": trend, "show_trend": self.show_trend,
            "show_ribbon": self.show_ribbon,
            "show_alma": self.show_alma,
            "crosshair": None, "footer": foot, "axis_ticks": axis_ticks,
            "ma5": ma5, "ma20": ma20, "ma60": ma60,
        }

    def draw(self):
        """整张卡片用 PIL 画好，再贴到 Canvas。"""
        if self.shrunk:
            state = self._build_state()
            self._img = render_shrunk(scale=self.k, state=state)
            self._photo = self._ImageTk.PhotoImage(self._img)
            self.canvas.itemconfig(self._img_id, image=self._photo)
            return
        state = self._build_state()
        self._img = render(state, scale=self.k)
        self._photo = self._ImageTk.PhotoImage(self._img)
        self.canvas.itemconfig(self._img_id, image=self._photo)
        # 交互层：只在编辑态放真实输入框；非编辑态不放置，让 PIL 的居中占位符显示
        if self.edit_mode and not self.minimal:
            sx0, sy0, sx1, sy1 = self._search_box
            self.entry.place(x=int((sx0 + 30) * self.k), y=int((sy0 + 1) * self.k),
                             width=int((sx1 - sx0 - 40) * self.k), height=int(28 * self.k))
            self.entry.configure(font=("Microsoft YaHei UI", 9))
            self.entry.lift()
        else:
            self.entry.place_forget()
            self._hide_sugg()
        self._draw_crosshair_overlay()
        if self.debug and not getattr(self, "_diag_done", False):
            self._diag_done = True
            print(f"[diag] canvas={self.canvas.winfo_width()}x{self.canvas.winfo_height()} "
                  f"photo={self._photo.width()}x{self._photo.height()} "
                  f"img={self._img.size} mode={self._img.mode} k={self.k:.3f} "
                  f"bbox={self.canvas.bbox(self._img_id)} root={self.root.winfo_width()}x{self.root.winfo_height()}",
                  flush=True)


# ============================================== 视觉层

SS = 2                       # 超采样倍数（抗锯齿）

F_SEG = "C:/Windows/Fonts/SegUIVar.ttf"
F_SB = "C:/Windows/Fonts/seguisb.ttf"
F_SR = "C:/Windows/Fonts/segoeui.ttf"
F_MONO = "C:/Windows/Fonts/consolab.ttf"
F_CJK = "C:/Windows/Fonts/msyh.ttc"
F_CJKB = "C:/Windows/Fonts/msyhbd.ttc"


def font(path: str, size: int):
    try:
        return ImageFont.truetype(path, size * SS)
    except Exception:
        try:
            return ImageFont.truetype(F_CJK, size * SS)
        except Exception:
            return ImageFont.load_default()


def font_cjk(size: int, bold: bool = False):
    return font(F_CJKB if bold else F_CJK, size)


def text_size(d, s, f):
    box = d.textbbox((0, 0), s, font=f)
    return box[2] - box[0], box[3] - box[1]


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def ellipsize(d, text: str, f, max_w: float) -> str:
    """按像素宽度截断文字，超出加 …（max_w 是逻辑像素）。"""
    if not text:
        return ""
    if text_size(d, text, f)[0] / SS <= max_w:
        return text
    for i in range(len(text) - 1, 0, -1):
        t = text[:i] + "…"
        if text_size(d, t, f)[0] / SS <= max_w:
            return t
    return "…"


def hex_rgb(c) -> tuple[int, int, int]:
    """'#rrggbb' 或 (r,g,b) → (r,g,b)。"""
    if isinstance(c, (tuple, list)):
        return tuple(c[:3])
    c = str(c).lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def mix(fg, bg, a):
    """把 fg 以 alpha a 混到 bg 上（ImageDraw 画 RGBA 是替换不是混合，半透明底色要手动混）。"""
    fg, bg = hex_rgb(fg), hex_rgb(bg)
    return tuple(int(fg[i] * a + bg[i] * (1 - a)) for i in range(3)) + (255,)


def put(d, xy, s, f, fill, anchor="lm"):
    d.text((xy[0] * SS, xy[1] * SS), s, font=f, fill=fill, anchor=anchor)


def _xmas_snowflake(d, cx, cy, r, color, alpha=210):
    """极简六角雪花线稿（单色）。"""
    w = max(1, int(0.8 * SS))
    col = tuple(color) + (alpha,)
    for k in range(3):
        ang = k * math.pi / 3
        dx, dy = math.cos(ang) * r, math.sin(ang) * r
        d.line(((cx - dx) * SS, (cy - dy) * SS, (cx + dx) * SS, (cy + dy) * SS),
               fill=col, width=w)
    for k in range(6):
        ang = k * math.pi / 3
        bx, by = cx + math.cos(ang) * r * 0.62, cy + math.sin(ang) * r * 0.62
        for sgn in (-1, 1):
            a2 = ang + sgn * math.pi / 3
            d.line((bx * SS, by * SS,
                    (bx + math.cos(a2) * r * 0.32) * SS, (by + math.sin(a2) * r * 0.32) * SS),
                   fill=col, width=max(1, int(0.65 * SS)))


def _xmas_hat_layer(size, scale, zoom=1.0):
    """左上角「裸眼 3D」：一顶歪戴的圣诞帽（红帽身 + 白绒边 + 白绒球），
    旋转一点角度、缩小并往左上挪，像戴在图框左上角、不压搜索框。"""
    Wp, Hp = size
    base = scale * zoom
    sc = base * 0.80                                   # 比之前小一档
    ts = max(8, int(38 * sc))
    tmp = Image.new("RGBA", (ts, ts), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)

    def P(pts, fill, outline=None):
        d.polygon([(x * sc, y * sc) for x, y in pts], fill=fill, outline=outline)

    def E(box, fill, outline=None, width=1):
        d.ellipse(tuple(v * sc for v in box), fill=fill, outline=outline,
                  width=max(1, int(width * sc)))

    def L(pts, fill, width=1):
        d.line([(x * sc, y * sc) for x, y in pts], fill=fill,
               width=max(1, int(width * sc)), joint="curve")

    RED = (204, 48, 44, 255)
    RED_D = (156, 34, 32, 255)
    RED_L = (232, 78, 66, 255)
    WHITE = (252, 249, 242, 255)
    W_SH = (222, 214, 202, 255)
    SH = (0, 0, 0, 65)

    # 阴影
    P([(3.4, 13.6), (12.0, 3.8), (18.6, 2.6), (24.4, 10.2), (25.0, 18.8),
       (20.2, 24.0), (9.0, 24.6), (1.8, 20.4)], SH, outline=SH)
    E((18.6, 17.6, 27.0, 25.2), SH)
    # 红帽身（向右歪、帽尖垂下来）
    P([(3.0, 13.4), (7.8, 5.4), (13.4, 2.0), (18.2, 2.8), (22.2, 7.2),
       (25.8, 11.6), (27.2, 16.4), (24.6, 20.6), (20.4, 21.2), (18.8, 16.6),
       (15.2, 13.6), (10.6, 13.4)], RED, outline=RED_D)
    L([(12.6, 4.4), (15.6, 8.6), (17.0, 12.6)], RED_L, 1.0)
    L([(19.8, 6.6), (22.6, 12.2), (22.0, 17.8)], RED_D, 0.8)
    # 白绒边
    E((1.2, 12.0, 10.8, 19.6), WHITE, outline=W_SH, width=0.5)
    E((7.4, 12.4, 17.4, 19.8), WHITE, outline=W_SH, width=0.5)
    E((13.6, 12.6, 21.2, 19.0), WHITE, outline=W_SH, width=0.5)
    L([(3.2, 15.6), (6.2, 16.8), (9.8, 16.4), (13.2, 17.2), (16.2, 16.2)],
      W_SH, 0.6)
    # 白绒球
    E((19.4, 17.2, 27.0, 24.8), WHITE, outline=W_SH, width=0.6)
    E((21.2, 19.0, 24.6, 22.4), (255, 255, 255, 230))

    # 逆时针转一点，像帽子搭在图框角上
    pivot = (18 * sc, 18 * sc)
    tmp = tmp.rotate(16, resample=Image.BICUBIC, center=pivot)
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    ox, oy = int(-1.2 * base), int(-1.2 * base)
    lay.paste(tmp, (ox, oy), tmp)
    return lay


def _xmas_reindeer(d, cx, cy, r, color, alpha=235):
    """状态点位置的小鹿头 + 鹿角（极简单色剪影 + 线稿，放在 LIVE 徽章右侧）。"""
    col = tuple(color) + (alpha,)
    w = max(1, int(0.95 * SS))
    # 头 + 耳朵
    d.ellipse(((cx - r * 0.82) * SS, (cy - r * 0.55) * SS,
               (cx + r * 0.82) * SS, (cy + r * 1.05) * SS), fill=col)
    d.polygon([((cx - r * 0.70) * SS, (cy - r * 0.35) * SS),
               ((cx - r * 1.30) * SS, (cy - r * 1.05) * SS),
               ((cx - r * 0.30) * SS, (cy - r * 0.72) * SS)], fill=col)
    d.polygon([((cx + r * 0.70) * SS, (cy - r * 0.35) * SS),
               ((cx + r * 1.30) * SS, (cy - r * 1.05) * SS),
               ((cx + r * 0.30) * SS, (cy - r * 0.72) * SS)], fill=col)
    # 鹿角
    for sgn in (-1, 1):
        bx = cx + sgn * r * 0.45
        by = cy - r * 0.72
        tipx = cx + sgn * r * 1.15
        tipy = cy - r * 2.25
        d.line((bx * SS, by * SS, tipx * SS, tipy * SS), fill=col, width=w)
        d.line((bx * SS, by * SS,
                (bx + sgn * r * 0.85) * SS, (by - r * 0.35) * SS), fill=col, width=w)
        d.line(((bx + tipx) / 2 * SS, (by + tipy) / 2 * SS,
                (tipx - sgn * r * 0.55) * SS, ((by + tipy) / 2 - r * 0.35) * SS),
               fill=col, width=w)
    d.ellipse(((cx - r * 0.32) * SS, (cy - r * 0.05) * SS,
               (cx - r * 0.12) * SS, (cy + r * 0.15) * SS), fill=(255, 252, 244, 235))


def _xmas_tree(d, cx, cy, r, color, alpha=235):
    """极简圣诞树线稿（单色，不依赖字体字形，避免豆腐块）。r≈半宽。"""
    w = max(1, int(0.85 * SS))
    col = tuple(color) + (alpha,)
    pts = [(cx, cy - 1.75 * r), (cx + 0.62 * r, cy - 0.85 * r), (cx + 0.30 * r, cy - 0.85 * r),
           (cx + 0.90 * r, cy + 0.05 * r), (cx + 0.45 * r, cy + 0.05 * r),
           (cx + 1.15 * r, cy + 0.95 * r), (cx - 1.15 * r, cy + 0.95 * r),
           (cx - 0.45 * r, cy + 0.05 * r), (cx - 0.90 * r, cy + 0.05 * r),
           (cx - 0.30 * r, cy - 0.85 * r), (cx - 0.62 * r, cy - 0.85 * r)]
    d.line([(px * SS, py * SS) for px, py in pts + [pts[0]]], fill=col, width=w, joint="curve")
    d.line((cx * SS, (cy + 0.95 * r) * SS, cx * SS, (cy + 1.45 * r) * SS), fill=col, width=w)
    d.ellipse(((cx - 0.55) * SS, (cy - 2.15) * SS, (cx + 0.55) * SS, (cy - 1.05) * SS),
              fill=col)


def _magnifier(d, cx, cy, r, color):
    """画一个放大镜（不用字体字形，避免豆腐块）。"""
    box = ((cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS)
    d.ellipse(box, outline=color, width=max(1, int(1.2 * SS)))
    # 手柄缩短：只到 r*1.2
    d.line((((cx + r * 0.6) * SS), ((cy + r * 0.6) * SS),
            ((cx + r * 1.2) * SS), ((cy + r * 1.2) * SS)),
           fill=color, width=max(1, int(1.2 * SS)))


# ---------------------------------------------------------------- 翻页字符
def flap_char(img, d, x, y, ch, f, color, cw, chh, gap=2):
    """一个翻页字符格：字符被一道横缝切成上下两半，下半略暗（像翻板压下去）。

    字符**等比缩放**放进格子（不裁切）—— 否则窄格子会把字形切掉，
    看起来比展开版细、变形。
    """
    rrect(d, (x * SS, y * SS, (x + cw) * SS, (y + chh) * SS),
          r=max(3, int(chh * 0.10)), fill=FLAPBG + (255,))
    if XMAS:                              # 圣诞皮肤：底部渐变 + 上/下沿暖金线（数字颜色不动）
        if not LIGHT:                     # 深色：底部一点点松绿渐变（冬夜质感）
            c_end = (32, 60, 48)
            for i in range(12):
                t = i / 11.0
                c = tuple(int(FLAPBG[k] * (1 - t) + c_end[k] * t) for k in range(3))
                yy = y + chh * 0.58 + (chh * 0.42 - 3) * t
                d.line(((x + 4) * SS, yy * SS, (x + cw - 4) * SS, yy * SS),
                       fill=c + (255,), width=max(1, int(1.3 * SS)))
        else:                             # 浅色：暖米白 → 略深的奶油（烫金感）
            c_end = (242, 228, 202)
            for i in range(10):
                t = i / 9.0
                c = tuple(int(FLAPBG[k] * (1 - t) + c_end[k] * t) for k in range(3))
                yy = y + chh * 0.60 + (chh * 0.40 - 3) * t
                d.line(((x + 4) * SS, yy * SS, (x + cw - 4) * SS, yy * SS),
                       fill=c + (255,), width=max(1, int(1.3 * SS)))
        ec = (255, 214, 150, 130) if not LIGHT else (190, 150, 84, 160)
        ew = max(1, int(0.9 * SS))
        d.line(((x + 1) * SS, (y + 1.0) * SS, (x + cw - 1) * SS, (y + 1.0) * SS),
               fill=ec, width=ew)
        d.line(((x + 1) * SS, (y + chh - 1.0) * SS, (x + cw - 1) * SS, (y + chh - 1.0) * SS),
               fill=ec, width=ew)
    tgt = (cw * SS, chh * SS)
    # 先在足够大的画布上画字，再等比缩到格子里
    big = Image.new("L", (int(tgt[0] * 2) + 8, int(tgt[1] * 2) + 8), 0)
    ImageDraw.Draw(big).text((4, 4), ch, font=f, fill=255)
    bbox = big.getbbox()
    if not bbox:
        return
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    # 等比缩放：**只在确实放不下时才缩**（k 上限 1.0）。
    # 这样跟展开版完全一致：同样的字号 → 同样的字形，不缩不裁。
    k = min(1.0, tgt[0] / tw, tgt[1] / th)
    nw, nh = max(1, int(tw * k)), max(1, int(th * k))
    glyph = big.crop(bbox).resize((nw, nh), Image.LANCZOS)
    # 居中放进格子
    ox = int((tgt[0] - nw) / 2)
    oy = int((tgt[1] - nh) / 2)
    mask = Image.new("L", tgt, 0)
    mask.paste(glyph, (ox, oy))
    # 横缝：在整幅蒙版上抹掉中间一条，上下各自保留
    # 缝要窄：只切 1 个设备像素。太宽会把字切成两半（用户说的黑纹/条纹）
    seam = max(1, min(2, int(gap * SS * 0.3)))
    mid = tgt[1] // 2
    px_m = mask.load()
    for yy in range(mid - seam // 2, mid + seam // 2 + 1):
        if 0 <= yy < tgt[1]:
            for xx in range(tgt[0]):
                px_m[xx, yy] = 0
    # 上下两半同色同位 —— 只靠中间的横缝表达「翻板」。
    # 错位/压暗都会在字内部产生黑纹（深色笔画 + 背景 + 重叠的暗边）。
    upc = Image.new("RGBA", tgt, color + (255,))
    upc.putalpha(mask)
    img.paste(upc, (int(x * SS), int(y * SS)), upc)


def flap_number(img, d, x, y, text, f, color, cell_w, cell_h, gap=3,
                dec_color=None):
    """一串翻页数字，返回总宽度（逻辑像素）。

    dec_color 不为 None 时，小数位用这个颜色（比整数位弱一档），
    让人一眼看出价格精度到哪一位。
    """
    cx = x
    seen_dot = False
    for ch in text:
        if ch == ".":
            seen_dot = True
            # 小数点：在格子底部画一个小方点（不用独立格子）
            dot = max(2, int(cell_h * 0.10))
            dx = cx + (cell_w * 0.5 - dot) / 2
            dy = y + cell_h - dot * 2.2
            img.paste(Image.new("RGBA", (dot * SS, dot * SS),
                                (color if not dec_color else dec_color) + (255,)),
                      (int(dx * SS), int(dy * SS)))
            cx += cell_w * 0.5
            continue
        c = (dec_color if (seen_dot and dec_color) else color)
        flap_char(img, d, cx, y, ch, f, c, cell_w, cell_h, gap)
        cx += cell_w + 2
    return cx - x


# ---------------------------------------------------------------- 主渲染
def render(state: dict, scale: float = 1.0) -> Image.Image:
    """state 见 Splitflap-quote.py 的 _build_state()。

    scale = 屏幕缩放系数（如 150% 屏传 1.5）。内部按 SS=2*scale 超采样绘制，
    最终缩到 (W*scale, H*scale) 物理像素 —— 因为 Tk canvas 的坐标单位是物理像素，
    图必须跟窗口物理尺寸一致，否则只占窗口的一部分。
    """
    global SS
    _old_ss = SS
    SS = max(2, int(2 * scale + 0.5))
    try:
        return _render(state, scale)
    finally:
        SS = _old_ss


def _render(state: dict, scale: float) -> Image.Image:
    img = Image.new("RGBA", (W * SS, H * SS), CARD_BG + (255,))
    d = ImageDraw.Draw(img)

    pad = 16
    right = W - pad

    # ---------------- 顶栏搜索 ----------------
    sy, sh = 14, 30
    rrect(d, (pad * SS, sy * SS, right * SS, (sy + sh) * SS), r=10, fill=CARD_RAISE + (255,))
    _magnifier(d, pad + 17, sy + sh / 2, 6, C_TEXT3)
    put(d, (pad + 33, sy + sh / 2 - 1), "输入代码或名称", font_cjk(9), C_TEXT3)
    put(d, (right - 11, sy + sh / 2), "—", font(F_SR, 12), C_TEXT3, "rm")

    # ---------------- 名称 + 代码 + 状态胶囊 ----------------
    f_name = font_cjk(13, bold=True)
    f_code = font(F_MONO, 9)
    ny = sy + sh + 17
    put(d, (pad + 2, ny), state["name"], f_name, TEXT)
    nw = text_size(d, state["name"], f_name)[0] / SS
    put(d, (pad + 11 + nw, ny), state["code"], f_code, C_TEXT3)

    st, stc = state["state"], state["state_color"]
    f_st = font(F_MONO, 10)
    sw = text_size(d, st, f_st)[0] / SS
    dot_r, gap, pad_in = 3, 5, 11
    cap_w = sw + gap + dot_r * 2 + pad_in * 2
    cap_x = right - cap_w
    rrect(d, (cap_x * SS, (ny - 11) * SS, right * SS, (ny + 11) * SS), r=11,
          fill=mix(stc, CARD_BG, 0.16))
    # 垂直居中：用字体实测包围盒算，而不是靠锚点猜（等宽大写字母的 lm 锚点偏上）
    tb = d.textbbox((0, 0), st, font=f_st)
    text_h = (tb[3] - tb[1]) / SS
    text_mid = ny - text_h / 2 - tb[1] / SS
    put(d, (cap_x + pad_in, text_mid), st, f_st, stc, "la")
    dot_x = cap_x + pad_in + sw + gap + dot_r
    if XMAS and st == "LIVE":
        _xmas_reindeer(d, dot_x, ny, dot_r, xmas_accent())   # 圣诞皮肤：LIVE 的点换成小鹿头 + 鹿角
    else:
        d.ellipse(((dot_x - dot_r) * SS, (ny - dot_r) * SS, (dot_x + dot_r) * SS, (ny + dot_r) * SS),
                  fill=stc)                                   # 点在右，整体横向居中

    # 所属市场 + 交易时段 + 倒计时（放在状态胶囊左侧，同一行）
    mk_line = " · ".join(x for x in (state.get("market"), state.get("session"),
                                      state.get("countdown")) if x)
    if mk_line:
        put(d, (cap_x - 9, ny), mk_line, font_cjk(7.5), C_TEXT3, "rm")

    # 圣诞限定：票根式装饰（左上短 L 角标 + 右上小圣诞树 + 角落雪点）；不遮价格 / 涨跌 / 标签
    if XMAS:
        _acc = xmas_accent()
        _pine = (78, 140, 108) if not LIGHT else (82, 124, 98)
        # 左上角短 L 形角标（不再贯穿顶边 / 左边；胶囊顶部裁切也不会带上）
        _lcol = mix(_acc, CARD_BG, 0.58)
        _lw = max(1, int(1.0 * SS))
        d.line(((pad - 4) * SS, 8 * SS, (pad + 20) * SS, 8 * SS), fill=_lcol, width=_lw)
        d.line(((pad - 4) * SS, 8 * SS, (pad - 4) * SS, 8 * SS + 24 * SS), fill=_lcol, width=_lw)
        # 右上角小圣诞树 + 标题旁小雪花
        _tr = 3.6
        _xmas_tree(d, W - 10, ny + 0.35 * _tr, _tr, _acc, 235)   # 树的重心与状态文字中线对齐
        _xmas_snowflake(d, pad + 11 + nw + text_size(d, state["code"], f_code)[0] / SS + 10,
                        ny, 3.1, _acc, 215)
        # 四角静态雪线稿 + 边缘极淡小点
        for _sx, _sy, _sr in ((W - 12, 30, 2.6), (W - 10, H - 30, 2.4)):
            _xmas_snowflake(d, _sx, _sy, _sr, _acc, 190)
        for _sx, _sy, _sr in ((28, 20, 0.9), (W - 28, 20, 0.9),
                              (8, 170, 0.95), (W - 8, 170, 0.85),
                              (8, 360, 0.85), (W - 8, 360, 0.95),
                              (26, H - 19, 0.85), (W - 26, H - 19, 0.85)):
            d.ellipse(((_sx - _sr) * SS, (_sy - _sr) * SS, (_sx + _sr) * SS, (_sy + _sr) * SS),
                      fill=mix(_acc, CARD_BG, 0.55))

    # ---------------- 大价格（翻页）+ 涨跌幅 ----------------
    py = ny + 17
    cell_h, cell_w = 44, 27
    big = font(F_MONO, FLAP_FONT)
    pc = hex_rgb(state["price_color"])
    dec_c = tuple(int(v * 0.72) for v in pc)
    price_w = flap_number(img, d, pad + 1, py, state["price_txt"], big, state["price_color"],
                           cell_w, cell_h, gap=3, dec_color=dec_c)
    f_pct = font(F_MONO, 16)
    put(d, (right, py + cell_h / 2), state["pct_txt"], f_pct, state["price_color"], "rm")
    if state.get("chg_txt"):
        put(d, (right, py + cell_h / 2 + 20), state["chg_txt"], font(F_MONO, 9),
            state["price_color"], "rm")
    put(d, (pad + 1 + price_w + 8, py + cell_h - 4),
        state.get("currency", "CNY"), font(F_MONO, 8), C_TEXT3)

    # ---------------- 四格数据 ----------------
    gy = py + cell_h + 13
    gh = 46
    gap = 8
    gw = (W - pad * 2 - gap * 3) / 4
    f_lab = font_cjk(8)
    f_val = font(F_MONO, 11)
    for i, (lab, val) in enumerate(state["stats"]):
        gx = pad + i * (gw + gap)
        rrect(d, (gx * SS, gy * SS, (gx + gw) * SS, (gy + gh) * SS), r=9,
              fill=CARD_RAISE + (255,))
        put(d, (gx + 9, gy + 13), lab, f_lab, C_TEXT3)
        put(d, (gx + 9, gy + 32), val, f_val, TEXT)

    # ---------------- 周期切换（iOS 分段控件）----------------
    cy = gy + gh + 12
    ch = 28
    rrect(d, (pad * SS, cy * SS, right * SS, (cy + ch) * SS), r=9, fill=CARD_RAISE + (255,))
    segs = state["periods"]
    seg_w = (W - pad * 2 - 6) / len(segs)
    f_seg = font_cjk(9, bold=True)
    for i, (label, key) in enumerate(segs):
        sx = pad + 3 + i * seg_w
        sel_txt = TEXT
        if key == state["period"]:
            if XMAS:                       # 圣诞票根：松绿底 + 暖金字
                sel_fill = ((44, 86, 66) if not LIGHT else (84, 124, 100)) + (255,)
                sel_txt = (250, 222, 158) if not LIGHT else (252, 244, 226)
            else:
                sel_fill = CARD_RAISE2 + (255,)
            rrect(d, (sx * SS, (cy + 3) * SS, (sx + seg_w - 3) * SS, (cy + ch - 3) * SS),
                  r=7, fill=sel_fill)
        put(d, (sx + (seg_w - 3) / 2, cy + ch / 2), label, f_seg,
            sel_txt if key == state["period"] else C_TEXT2, "mm")

    # ---------------- 走势图 ----------------
    cx0, cy0 = pad + 4, cy + ch + 8
    cw = W - pad * 2 - 8
    chh = 142
    _draw_chart(img, d, state, cx0, cy0, cw, chh)

    # ---------------- 自选 ----------------
    ly = cy0 + chh + 18          # 分割线离 max/min 远一点（原来 +12 太挤）
    if XMAS:                      # 票根撕线：淡虚线 + 几颗小圆孔
        _dcol = mix(xmas_accent(), CARD_BG, 0.42)
        _dashed_line(d, pad, ly, right, ly, _dcol, width=max(1, int(0.9 * SS)), dash=5, gap=4)
        _hcol = mix(xmas_accent(), CARD_BG, 0.58)
        for _hx in (pad + 16, pad + 62, right - 62, right - 16):
            d.ellipse(((_hx - 1.2) * SS, (ly - 1.2) * SS, (_hx + 1.2) * SS, (ly + 1.2) * SS),
                      fill=_hcol)
    else:
        d.line((pad * SS, ly * SS, right * SS, ly * SS), fill=CARD_SEP, width=1)
    watch = state["watch"]
    n_watch = len(watch)
    off = max(0, min(state.get("watch_off", 0), max(0, n_watch - WATCH_ROWS)))
    vis = watch[off:off + WATCH_ROWS]

    put(d, (pad, ly + 13), "自选", font_cjk(8), C_TEXT3)
    notice = state.get("notice") or ""
    if notice:
        put(d, (right, ly + 13), notice, font_cjk(8), TEXT, "rm")
    elif n_watch > WATCH_ROWS:
        # 多于 3 只：显示「第几到第几 / 共几只」，提示可滚动
        put(d, (right, ly + 13), f"{off + 1}-{off + len(vis)}/{n_watch}", font(F_MONO, 8),
            C_TEXT3, "rm")
    else:
        put(d, (right, ly + 13), "单击换股 · 右键增删", font_cjk(8), C_TEXT3, "rm")

    f_wn = font_cjk(9, bold=True)
    f_ws = font(F_MONO, 7)
    wq = state.get("watch_q") or {}
    wstates = state.get("watch_states") or {}
    wy = ly + 26
    for sym, nm in vis:
        sel = sym == state["symbol"]
        mst = wstates.get(sym)
        dim = bool(mst and mst != "LIVE")           # 非 LIVE（休市 / 午休 / 盘前 / 盘后）淡化，突出 LIVE
        if sel:
            if XMAS:
                row_fill = mix((64, 124, 96) if not LIGHT else (96, 136, 112), CARD_BG, 0.30) \
                    if not LIGHT else mix((96, 136, 112), CARD_BG, 0.26)
                stub = (86, 156, 120) if not LIGHT else (188, 146, 70)   # 票根：松绿 / 暖金竖线
            else:
                row_fill = CARD_RAISE + (255,)
                stub = None
            rrect(d, ((pad - 4) * SS, (wy - 7) * SS, (right + 4) * SS, (wy + 11) * SS),
                  r=7, fill=row_fill)
            if stub:
                d.rectangle(((pad - 4) * SS, (wy - 7) * SS, (pad - 2) * SS, (wy + 11) * SS),
                            fill=stub + (255,))
        nm_txt = nm[:9]
        nm_col = TEXT if sel else C_TEXT2
        if dim:
            nm_col = mix(nm_col, CARD_BG, 0.45)
            sym_col = mix(C_TEXT3, CARD_BG, 0.45)
        else:
            sym_col = C_TEXT3
        put(d, (pad, wy + 2), nm_txt, f_wn, nm_col)
        nm_w = text_size(d, nm_txt, f_wn)[0] / SS
        put(d, (pad + nm_w + 6, wy + 2), sym, f_ws, sym_col)   # 代码紧跟名称
        q = wq.get(sym) or {}
        px, pct, prev = q.get("price"), q.get("pct"), q.get("prev")
        dec = info_decimals(q, sym)
        if isinstance(pct, (int, float)):
            pc = C_TEXT3 if pct == 0 else (C_UP if pct > 0 else C_DOWN)
            pct_txt = f"{pct:+.2f}%"
        else:
            pc = C_TEXT3
            pct_txt = "--"
        chg_txt = chg_text(px, prev, dec) or "--"
        if XMAS and LIGHT and pc in (C_UP, C_DOWN):
            pc = tuple(int(v * 0.93) for v in pc)       # 米白底上红绿数字加深 7%
        pc_row = mix(pc, CARD_BG, 0.45) if dim else pc
        px_col = pc_row if isinstance(pct, (int, float)) else (
            mix(C_TEXT3, CARD_BG, 0.45) if dim else C_TEXT3)
        put(d, (right, wy + 2), pct_txt, f_ws, pc_row, "rm")
        put(d, (right - 42, wy + 2), chg_txt, f_ws, pc_row, "rm")
        put(d, (right - 84, wy + 2), fmt_price(px, dec), f_ws, px_col, "rm")
        wy += WATCH_H

    # ---------------- 页脚 ----------------
    put(d, (pad, H - 15), state["footer"], font_cjk(7.5), C_TEXT3)
    put(d, (right, H - 15), "Tuus", font_cjk(8, bold=True), C_TEXT3, "rm")

    # ---- 先缩到最终物理尺寸，再做圆角 ----
    # 用 BOX 而不是 LANCZOS：SS 恒为物理尺寸的 2 倍，LANCZOS 缩小 2× 会在
    # 高对比边缘（亮数字/暗底板）产生振铃 —— 就是数字上那层「底纹」。
    # BOX 是精确的 2×2 平均，无振铃。
    fw, fh = max(1, int(W * scale)), max(1, int(H * scale))
    img = img.resize((fw, fh), Image.BOX)
    # 扁平化到卡片底色：flap_char 用 paste(upc, box, upc) 贴字，会在抗锯齿边缘
    # 留下 alpha<255 的像素 —— 贴在 canvas 上会跟色键色混出暗边，
    # 迷你版还会把它们当「抠不干净」直接刷成底色（等于抹掉抗锯齿）。
    img = Image.alpha_composite(Image.new("RGBA", img.size, CARD_BG + (255,)), img)
    # 二值化圆角 mask：先把抗锯齿 mask 画在高分辨率上再阈值化，得到干净硬边
    mss = 4
    mask = Image.new("L", (fw * mss, fh * mss), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, fw * mss - 1, fh * mss - 1), radius=22 * mss, fill=255)
    mask = mask.resize((fw, fh), Image.LANCZOS).point(lambda x: 255 if x >= 128 else 0)
    key_layer = Image.new("RGBA", img.size, KEY + (255,))
    img = Image.composite(img, key_layer, mask)
    # 描边（画在最终尺寸，配合硬边 mask 不再走样）
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle(
        (0, 0, fw - 1, fh - 1), radius=22, outline=CARD_STROKE, width=1)
    img = Image.alpha_composite(img, out)
    if XMAS:                              # 票根缺口（仅展开态）+ 左上角裸眼 3D 圣诞帽
        _nd = ImageDraw.Draw(img)
        _rn = max(2, int(5 * scale))
        _cny = int(H / 2 * scale)
        _kc = KEY + (255,)
        _nd.ellipse((-_rn, _cny - _rn, _rn, _cny + _rn), fill=_kc)
        _nd.ellipse((fw - _rn, _cny - _rn, fw + _rn, _cny + _rn), fill=_kc)
        img = Image.alpha_composite(img, _xmas_hat_layer((fw, fh), fw / W))
    return img


# ---- 缩小态：边缘小胶囊（贴边吸附后缩成这个，点一下恢复）----
FLAP_FONT = 26                      # 翻牌数字字号（展开版和 mini 共用，保证视觉一致）
SHRINK_CROP = (46, 132)            # 迷你胶囊裁切范围（逻辑 y）：名称行 + 翻牌行
                                   # 底部取 132：让「翻牌格底 → 卡片底」= 「卡片顶 → 名称文字」
                                   # 都是 ~10 逻辑像素，整体视觉垂直居中（原来 126 只有 4px，显得贴边）
SHRINK_W, SHRINK_H = W, 86        # 迷你登机牌 = 展开版同宽（372），高 = 裁切高度
SHRINK_VW, SHRINK_VH = 88, 258    # 迷你登机牌（竖版，贴左右边）
C_TEAL = (63, 208, 201)
C_UP_L = (52, 199, 123)      # 蜡烛绿涨
C_DOWN_L = (255, 99, 92)     # 蜡烛红跌
_avatar_img = None


def _get_avatar():
    """解码 base64 头像（懒加载）。"""
    global _avatar_img
    if _avatar_img is None:
        try:
            _avatar_img = Image.open(_io.BytesIO(_b64.b64decode(AVATAR_B64))).convert("RGBA")
        except Exception:
            _avatar_img = Image.new("RGBA", (96, 96), (39, 39, 43, 255))
    return _avatar_img


def _tray_icon():
    """托盘图标：圣诞皮肤在右上角叠一个极小雪花，不改头像主体形状。"""
    av = _get_avatar()
    if not XMAS:
        return av
    im = av.copy().convert("RGBA")
    d = ImageDraw.Draw(im)
    col = xmas_accent() + (240,)
    cx = im.width - 15
    d.polygon([(cx, 2), (cx - 6, 12), (cx + 6, 12)], fill=col)
    d.polygon([(cx, 7), (cx - 7, 18), (cx + 7, 18)], fill=col)
    d.rectangle((cx - 1, 18, cx + 1, 21), fill=col)
    return im


def draw_avatar(d, cx, cy, s):
    """把头像以圆形贴到 (cx,cy)，直径 s。"""
    av = _get_avatar()
    dsize = max(2, int(s * SS))
    av2 = av.resize((dsize, dsize), Image.LANCZOS)
    mask = Image.new("L", (dsize, dsize), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, dsize - 1, dsize - 1), fill=255)
    d._image.paste(av2, (int((cx - s / 2) * SS), int((cy - s / 2) * SS)), mask)


def draw_logo(d, cx, cy, s):
    """logo：圆角方形 + K 线蜡烛 + 白色趋势线。s=边长（逻辑像素）。"""
    half = s / 2
    rrect(d, ((cx - half) * SS, (cy - half) * SS, (cx + half) * SS, (cy + half) * SS),
          r=int(s * 0.28 * SS), fill=CARD_BG + (255,))
    # 三根蜡烛（绿、红、绿）
    cw = s * 0.11
    body = s * 0.28
    for i, (dx, up) in enumerate([(-0.22, True), (0.0, False), (0.22, True)]):
        x = cx + dx * s
        col = C_UP_L if up else C_DOWN_L
        top, bot = cy - body / 2, cy + body / 2
        if up:
            o, c_ = cy + body * 0.3, cy - body * 0.3
        else:
            o, c_ = cy - body * 0.3, cy + body * 0.3
        # 影线
        d.line((x * SS, (cy - body) * SS, x * SS, (cy + body) * SS), fill=col + (255,),
               width=max(1, int(s * 0.05 * SS)))
        # 实体
        d.rectangle(((x - cw / 2) * SS, min(o, c_) * SS, (x + cw / 2) * SS, max(o, c_) * SS),
                    fill=col + (255,))
    # 白色趋势线（左下 → 右上）
    d.line(((cx - half * 0.7) * SS, (cy + half * 0.5) * SS,
            (cx + half * 0.7) * SS, (cy - half * 0.5) * SS),
           fill=(240, 240, 240, 255), width=max(1, int(s * 0.05 * SS)))


def _fmt_price(pxt: str) -> tuple[str, bool]:
    """价格 → 翻牌字符串。最多 5 位整数 + 2 位小数（去掉小数末尾的 0）。"""
    num = str(pxt).replace("-", "")
    neg = str(pxt).startswith("-")
    ip, _, dp = num.partition(".")
    ip = ip[-5:]                       # 最多 5 位整数
    dp = dp[:2].rstrip("0")            # 最多 2 位小数，去掉末尾 0
    disp = ip + ("." + dp if dp else "")
    if neg:
        disp = "-" + disp
    return disp, neg


def render_shrunk(scale: float, state: dict | None = None) -> Image.Image:
    """迷你登机牌 = **展开版渲染结果的顶部裁切**。

    不另画一套 —— 直接裁展开卡片，所以名称/代码/翻牌/涨跌幅/货币标签的
    **字体、字重、格宽、间距、位置全部与展开版天然一致**，
    吸附转胶囊时视觉无跳变。
    """
    st = state or {}
    # 裁切范围（逻辑坐标）：从名称行上方到翻牌行下方
    top, bot = SHRINK_CROP
    # render() 输出的是物理像素尺寸（372*scale × 500*scale）→ 按物理坐标裁
    full = render(st, scale)
    img = full.crop((0, int(top * scale), W * scale, int(bot * scale)))
    out = _shrink_finish_px(img, scale)
    if XMAS:                              # 胶囊左上角同样的圣诞帽（缩小一点，不压名称）
        out = Image.alpha_composite(out, _xmas_hat_layer(out.size, scale, zoom=0.78))
    return out


def _shrink_finish_px(img: Image.Image, scale: float) -> Image.Image:
    """圆角遮罩抠图（入参已是物理像素尺寸）。"""
    fw, fh = img.size
    # 同尺寸**不做重采样** —— PIL 的 BOX 到同尺寸仍会重采样一次，
    # 会让文字发虚（迷你版必须跟展开版逐像素一致）。

    # 圆角遮罩：4× 超采样 + BOX 缩，再二值化
    # 关键：结果只有「卡片色」和「纯 KEY 色」两种，中间态会被 Tk 抠不干净。
    mss = 4
    r = int(12 * scale)
    m = Image.new("L", (fw * mss, fh * mss), 0)
    ImageDraw.Draw(m).rounded_rectangle(
        (0, 0, fw * mss - 1, fh * mss - 1), radius=r * mss, fill=255)
    mask = m.resize((fw, fh), Image.BOX).point(lambda v: 255 if v >= 128 else 0)

    key_layer = Image.new("RGBA", img.size, KEY + (255,))
    img = Image.composite(img, key_layer, mask)
    px2 = img.load()
    for yy in range(fh):
        for xx in range(fw):
            if mask.getpixel((xx, yy)) == 0:
                px2[xx, yy] = KEY + (255,)
    return img


# ---------------------------------------------------------------- 图表
def _area_gradient(img, pts, by, col, x, y, w, h):
    """分时面积渐变：逐像素算「到曲线的距离」→ alpha 渐隐，整块 alpha_composite 上去。"""
    SSx = SS
    pw, ph = int(w * SSx), int(h * SSx)
    if pw <= 0 or ph <= 0:
        return
    arr = np.zeros((ph, pw, 4), dtype=np.uint8)
    # 每列的曲线 y（设备像素）
    cx = np.array([p[0] for p in pts])
    cy = np.array([p[1] for p in pts])
    # 全部换算到「图层内」设备坐标（减去图层原点）
    by_dev = (by - y) * SSx
    col_idx = np.arange(pw)
    dev = (np.array([p[0] for p in pts]) - x) * SSx
    cy = (np.array([p[1] for p in pts]) - y) * SSx
    order = np.argsort(dev)
    dev_s = dev[order]
    cy_s = cy[order]
    curve_y = np.interp(col_idx, dev_s, cy_s, left=cy_s[0], right=cy_s[-1])
    yy = np.arange(ph)[:, None]
    # 只在曲线与基准线之间填；从曲线处最浓，向基准线渐隐
    lo = np.minimum(curve_y[None, :], by_dev)
    hi = np.maximum(curve_y[None, :], by_dev)
    inside = (yy >= lo) & (yy <= hi)
    depth = np.maximum(1.0, np.abs(by_dev - curve_y[None, :]))
    dist = np.abs(yy - curve_y[None, :])
    alpha = np.clip(1 - dist / depth, 0, 1) ** 1.3 * 0.42
    alpha = np.where(inside, alpha, 0)
    arr[:, :, 0] = col[0]
    arr[:, :, 1] = col[1]
    arr[:, :, 2] = col[2]
    arr[:, :, 3] = (alpha * 255).astype(np.uint8)
    layer = Image.fromarray(arr, "RGBA")
    img.alpha_composite(layer, (int(x * SSx), int(y * SSx)))


def _dashed_line(d, x0, y0, x1, y1, color, width=1, dash=6, gap=4):
    """画虚线（PIL 不支持 dash，手动分段）。坐标是逻辑像素，内部乘 SS。"""
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 1:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash, dist)
        d.line(((x0 + ux * pos) * SS, (y0 + uy * pos) * SS,
                (x0 + ux * end) * SS, (y0 + uy * end) * SS), fill=color, width=width)
        pos = end + gap


def _no_data(d, x, y, w, h):
    put(d, (x + w / 2, y + h / 2), "暂无数据", font_cjk(9), C_TEXT3, "mm")


def _draw_chart(img, d, state, x, y, w, h):
    dec = state.get("decimals")
    if not isinstance(dec, int):
        dec = symbol_decimals(state.get("symbol", ""))
    if state["chart_kind"] == "min":
        series = state["minute"]
        base = state["prec"]
        if len(series) < 2:
            _no_data(d, x, y, w, h)
            return
        vals = [v for _, v in series]
        b = base if base else vals[0]
        hi, lo = max(vals + [b]), min(vals + [b])
        if hi == lo:
            hi, lo = hi + 0.01, lo - 0.01
        padv = (hi - lo) * 0.14
        hi, lo = hi + padv, lo - padv
        rng = hi - lo
        n = len(vals)
        pts = [(x + i * w / (n - 1), y + h - (v - lo) / rng * h) for i, v in enumerate(vals)]
        col = C_UP if vals[-1] >= b else C_DOWN
        by = y + h - (b - lo) / rng * h
        # 面积：numpy 生成「从曲线向下渐隐」的真渐变，再 alpha_composite
        area_col = col
        if XMAS and col == C_DOWN:        # 圣诞：下跌面积偏松绿（主色语义不变）
            area_col = (66, 134, 102)
        _area_gradient(img, pts, by, area_col, x, y, w, h)
        d.line([(p[0] * SS, p[1] * SS) for p in pts], fill=col + (255,), width=2 * SS)
        # VWAP 均价线：灰色细线（只在分时，且长度对得上时画）
        vw = state.get("vwap") or []
        vw_ok = len(vw) == n and any(v is not None for v in vw)
        if vw_ok:
            # 均线退到辅助位置：浅色 #4A6FA5 / 深色 #6B9BD2，比主行情线细，透明度略降
            if XMAS:                      # 圣诞：均价线淡暖金
                vw_col = (154, 122, 62, 200) if LIGHT else (214, 184, 124, 200)
            else:
                vw_col = (74, 111, 165, 200) if LIGHT else (107, 155, 210, 200)
            vpts = [(x + i * w / (n - 1), y + h - (v - lo) / rng * h)
                    for i, v in enumerate(vw) if v is not None]
            if len(vpts) >= 2:
                d.line([(p[0] * SS, p[1] * SS) for p in vpts],
                       fill=vw_col, width=max(1, int(1.3 * SS)))
            last_vw = next((v for v in reversed(vw) if v is not None), None)
            if last_vw is not None:
                # 图表右上角极小均价，颜色跟均线一致（跟 MA 图例一个套路）
                put(d, (x + w, y + 4), f"均 {fmt_price(last_vw, dec)}", font_cjk(7),
                    vw_col[:3], "ra")
        if XMAS:
            zero_col = (176, 138, 72, 72) if LIGHT else (255, 214, 150, 80)
        else:
            zero_col = (0, 0, 0, 55) if LIGHT else (255, 255, 255, 70)
        _dashed_line(d, x, by, x + w, by, zero_col, width=max(1, int(1.2 * SS)), dash=5, gap=4)
        f_s = font(F_MONO, 7)
        put(d, (x, y + h + 13), f"max {fmt_price(hi - padv, dec)}", f_s, C_UP)
        put(d, (x + w / 2, y + h + 13), f"min {fmt_price(lo + padv, dec)}", f_s, C_DOWN, "mm")
        put(d, (x + w, y + h + 13), state["chart_tail"], f_s, C_TEXT3, "rm")
        # x 轴时间刻度
        for tx, txt in state.get("axis_ticks", []):
            put(d, (tx, y + h - 3), txt, f_s, C_TEXT3, "mm")

        _crosshair(img, d, state, x, y, w, h, pts,
                   lambda i: f"{fmt_crosshair(series[i][0])}  {fmt_price(series[i][1], dec)}")
    else:
        bars = state["kline"]
        if len(bars) < 2:
            _no_data(d, x, y, w, h)
            return
        # 趋势叠加（Trend SS）：只在 K 线周期；开关全关时 trend=None，画法跟原来一样
        trend = state.get("trend")
        show_trend = bool(state.get("show_trend"))
        show_ribbon = bool(state.get("show_ribbon"))
        show_alma = bool(state.get("show_alma"))
        ribbon_on = show_ribbon and bool(trend)
        # 量程：丝带开 → ALMA 替代 MA；丝带关 → MA5/20/60
        if ribbon_on:
            _ma_all = []
            for arr in trend.get("ribbon", []):
                _ma_all += [v for v in arr if v is not None]
            if show_alma:
                _ma_all += [v for v in trend.get("alma_med", []) if v is not None]
                if state.get("period") in ("week", "month"):
                    _lng = [v for v in trend.get("alma_long", []) if v is not None]
                    if len(_lng) >= 2:
                        _ma_all += _lng
        else:
            _ma_all = [v for nm in ("ma5", "ma20", "ma60")
                       for _d, v in state.get(nm, []) if v is not None]
        if trend and show_trend:
            _ma_all += [v for v in trend.get("filter", []) if v is not None]
        hi = max([b[3] for b in bars] + _ma_all) if _ma_all else max(b[3] for b in bars)
        lo = min([b[4] for b in bars] + _ma_all) if _ma_all else min(b[4] for b in bars)
        if hi == lo:
            hi, lo = hi + 0.01, lo - 0.01
        padv = (hi - lo) * 0.1
        hi, lo = hi + padv, lo - padv
        rng = hi - lo
        n = len(bars)
        bw = w / n
        cw = max(1.2, bw * 0.62)

        # ③ 趋势丝带（可选）：ALMA 包络带，像分时面积一样「上沿线 + 向下渐变填充」
        if show_ribbon and trend:
            rib = trend.get("ribbon") or []
            top_y, bot_y, cen_y = {}, {}, {}
            for i in range(n):
                vs = [arr[i] for arr in rib if i < len(arr) and arr[i] is not None]
                if vs:
                    tv, bv = max(vs), min(vs)
                    top_y[i] = y + h - (tv - lo) / rng * h
                    bot_y[i] = y + h - (bv - lo) / rng * h
                    cen_y[i] = y + h - ((tv + bv) / 2 - lo) / rng * h
            idxs = sorted(top_y)
            if len(idxs) >= 2:
                pw_, ph_ = int(w * SS), int(h * SS)
                if pw_ > 0 and ph_ > 0:
                    xsi = np.array(idxs, dtype=float)
                    ty = np.array([top_y[i] for i in idxs]) - y
                    by_ = np.array([bot_y[i] for i in idxs]) - y
                    cy_ = np.array([cen_y[i] for i in idxs]) - y
                    idx_f = (np.arange(pw_, dtype=float) + 0.5) / SS / bw - 0.5
                    in_cols = (idx_f >= xsi[0]) & (idx_f <= xsi[-1])
                    ti = np.interp(idx_f, xsi, ty) * SS
                    bi = np.interp(idx_f, xsi, by_) * SS
                    ci = np.interp(idx_f, xsi, cy_)
                    rising = np.diff(ci, prepend=ci[0]) < 0      # y 变小 = 上涨
                    c_up = np.array((132, 124, 255) if not LIGHT else (104, 96, 228))
                    c_dn = np.array((64, 205, 130) if not LIGHT else (32, 150, 86))
                    cols = np.where(rising[:, None], c_up[None, :], c_dn[None, :])
                    yy = np.arange(ph_)[:, None]
                    span = np.maximum(1.0, bi - ti)
                    frac = np.clip((yy - ti[None, :]) / span[None, :], 0, 1)
                    inside = (yy >= ti[None, :]) & (yy <= bi[None, :]) & in_cols[None, :]
                    a_max = 0.90 if LIGHT else 0.78
                    alpha = np.where(inside, (1 - frac) ** 1.1 * a_max * 255, 0)
                    arr_np = np.zeros((ph_, pw_, 4), dtype=np.uint8)
                    arr_np[:, :, :3] = cols[None, :, :]
                    arr_np[:, :, 3] = alpha.astype(np.uint8)
                    img.alpha_composite(Image.fromarray(arr_np, "RGBA"),
                                        (int(x * SS), int(y * SS)))
                # 上沿线（实线，按斜率变色）；下沿淡一点
                r_hot = ((150, 140, 255, 230) if not LIGHT else (92, 82, 210, 230))
                r_dn = ((84, 220, 148, 230) if not LIGHT else (24, 130, 74, 230))
                u_soft = ((120, 112, 220, 90) if not LIGHT else (108, 98, 194, 90))
                d_soft = ((60, 180, 115, 95) if not LIGHT else (54, 148, 96, 95))
                w_hot, w_soft = max(1, int(1.2 * SS)), max(1, int(0.9 * SS))
                for pts, hot in ((top_y, True), (bot_y, False)):
                    prev = None
                    for i in idxs:
                        pt = (x + i * bw + bw / 2, pts[i])
                        if prev is not None:
                            up = pt[1] < prev[1]
                            if hot:
                                c = r_hot if up else r_dn
                            else:
                                c = u_soft if up else d_soft
                            d.line((prev[0] * SS, prev[1] * SS, pt[0] * SS, pt[1] * SS),
                                   fill=c, width=w_hot if hot else w_soft)
                        prev = pt
        for i, (_dt, o, cl, bh, bl) in enumerate(bars):
            cx = x + i * bw + bw / 2
            yh = y + h - (bh - lo) / rng * h
            yl = y + h - (bl - lo) / rng * h
            yo = y + h - (o - lo) / rng * h
            yc = y + h - (cl - lo) / rng * h
            col = C_UP if cl >= o else C_DOWN
            top, bot = min(yo, yc), max(yo, yc)
            d.line((cx * SS, yh * SS, cx * SS, yl * SS), fill=col + (255,), width=1)
            d.rectangle(((cx - cw / 2) * SS, top * SS, (cx + cw / 2) * SS,
                         max(bot, top + 1) * SS), fill=col + (255,))

        # ① filter 趋势线：低饱和青/灰虚线（跟 MA5/20/60 的实线区分开）
        if show_trend and trend:
            flt = trend.get("filter") or []
            if len(flt) == n:
                f_col = ((74, 116, 118) if LIGHT else (112, 168, 170)) + (215,)
                prev_pt = None
                for i in range(n):
                    v = flt[i]
                    if v is None:
                        prev_pt = None
                        continue
                    pt = (x + i * bw + bw / 2, y + h - (v - lo) / rng * h)
                    if prev_pt is not None:
                        _dashed_line(d, prev_pt[0], prev_pt[1], pt[0], pt[1], f_col,
                                     width=max(1, int(1.0 * SS)), dash=4, gap=3)
                    prev_pt = pt

        # ② 均线区：丝带开 → ALMA 替代 MA（ALMA32；周K/月K 数据够时叠 ALMA128）；
        #           丝带关 → MA5 / MA20 / MA60；图例同步切换。
        _ly = y + 3
        _f_ma = font(F_MONO, 7)

        def _draw_legend(entries):
            _lx = x + 2
            for lab, mcol in entries:
                _w = text_size(d, lab, _f_ma)[0] / SS
                d.line((_lx * SS, (_ly + 4) * SS, (_lx + 10) * SS, (_ly + 4) * SS),
                       fill=mcol + (255,), width=max(1, int(1.2 * SS)))
                put(d, (_lx + 13, _ly + 4), lab, _f_ma, mcol)
                _lx += 13 + _w + 12
            return (x, y, _lx + 2, y + 17) if entries else None   # 图例安全区（留 2px 边距）

        def _draw_line(vals, mcol, alpha=235):
            pts = []
            for i, v in enumerate(vals):
                if v is not None and i < n:
                    pts.append((x + i * bw + bw / 2, y + h - (v - lo) / rng * h))
            if len(pts) < 2:
                return False
            d.line([(px * SS, py * SS) for px, py in pts],
                   fill=mcol + (alpha,), width=max(1, int(1.2 * SS)))
            return True

        legend_rect = None
        if ribbon_on:
            if show_alma:
                med_col = (150, 116, 58) if LIGHT else (226, 200, 140)
                long_col = (92, 112, 130) if LIGHT else (178, 192, 212)
                entries = []
                if _draw_line(trend.get("alma_med") or [], med_col):
                    entries.append(("ALMA32", med_col))
                # ALMA Long 只在周K/月K 且数据够时显示，避免半截线
                if state.get("period") in ("week", "month"):
                    if _draw_line(trend.get("alma_long") or [], long_col):
                        entries.append(("ALMA128", long_col))
                if entries:
                    legend_rect = _draw_legend(entries)
        else:
            _ma_cols = {
                "ma5": (76, 141, 255),       # 蓝
                "ma20": (255, 159, 69),      # 橘黄
                "ma60": (168, 110, 255),     # 紫
            }
            for nm, mcol in _ma_cols.items():
                _draw_line([v for _d, v in state.get(nm, [])], mcol, 255)
            legend_rect = _draw_legend([(nm.upper(), mcol) for nm, mcol in _ma_cols.items()])
        # ③ BUY / SELL 标签：小圆角矩形 + 等宽字体；BUY 在 K 线下方，SELL 在上方
        if show_trend and trend:
            _f_sig = font(F_MONO, 7)
            if LIGHT:
                c_buy = (8, 90, 50)         # 浅色：淡色底 + 深色字
                c_sell = (138, 26, 22)
            else:
                c_buy = (60, 180, 116)      # 深色：深底 + 亮字（比之前再深一档）
                c_sell = (220, 84, 76)
            _lab_h = 13
            _used = [legend_rect] if legend_rect else []   # 图例区先占位，标签不许压图例文字
            _sig_cx = []                # 已画标签的水平中心，靠太近的跳过
            _arange = trend.get("arange") or [None] * n

            def _sig_label(idx, txt, col, above, _retry=True):
                if not (0 <= idx < n):
                    return
                px = x + idx * bw + bw / 2
                tw_ = text_size(d, txt, _f_sig)[0] / SS
                lw = tw_ + 10
                # 用自适应幅度换算像素间距，保证标签与 K 线留 6~8px 安全距离
                ar = _arange[idx] if idx < len(_arange) else None
                gap = min(8.0, max(6.0, (ar / rng * h * 0.5) if ar else 0))
                if above:
                    y_anchor = y + h - (bars[idx][3] - lo) / rng * h   # 最高
                    ly = y_anchor - gap - _lab_h
                    # 贴到图顶放不下：改放到前一根 K 线正上方
                    if ly < y + 1 and _retry and idx > 0:
                        return _sig_label(idx - 1, txt, col, above, _retry=False)
                else:
                    y_anchor = y + h - (bars[idx][4] - lo) / rng * h   # 最低
                    ly = y_anchor + gap
                lx = min(max(px - lw / 2, x), x + w - lw)
                ly = min(max(ly, y + 1), y + h - _lab_h - 1)
                # 避开左上角图例区：不放图例同一行（否则像图例多了一项），直接下移到图例下方
                if legend_rect:
                    gx0, gy0, gx1, gy1 = legend_rect
                    if not (lx + lw < gx0 - 4 or lx > gx1 + 8
                            or ly + _lab_h < gy0 or ly > gy1 + 3):
                        ly = min(max(gy1 + 4, y + 1), y + h - _lab_h - 1)
                for ax0, ay0, ax1, ay1 in _used:
                    if not (lx + lw < ax0 or lx > ax1 or ly + _lab_h < ay0 or ly > ay1):
                        return
                if any(abs(px - c) < lw / 2 + 6 for c in _sig_cx):
                    return
                _used.append((lx, ly, lx + lw, ly + _lab_h))
                _sig_cx.append(px)
                # 两边统一：同色系「浅底 + 深字」（浅色主题底更浅） /「深底 + 亮字」（深色主题底更深）
                rrect(d, (lx * SS, ly * SS, (lx + lw) * SS, (ly + _lab_h) * SS),
                      r=6 if XMAS else 4,
                      fill=mix(col, CARD_BG, 0.28 if LIGHT else 0.20))
                put(d, (lx + lw / 2, ly + _lab_h / 2 - 0.5), txt, _f_sig, col, "mm")

            for i in trend.get("bull", []):
                _sig_label(i, "BUY", c_buy, above=False)
            for i in trend.get("bear", []):
                _sig_label(i, "SELL", c_sell, above=True)
        f_s = font(F_MONO, 7)
        put(d, (x, y + h + 13), f"max {fmt_price(hi - padv, dec)}", f_s, C_UP)
        put(d, (x + w / 2, y + h + 13), f"min {fmt_price(lo + padv, dec)}", f_s, C_DOWN, "mm")
        put(d, (x + w, y + h + 13), state["chart_tail"], f_s, C_TEXT3, "rm")
        # x 轴日期刻度（带年份）
        for tx, txt in state.get("axis_ticks", []):
            put(d, (tx, y + h - 3), txt, f_s, C_TEXT3, "mm")
        pts = [(x + i * bw + bw / 2, y + h - (b[2] - lo) / rng * h) for i, b in enumerate(bars)]
        _crosshair(img, d, state, x, y, w, h, pts,
                   lambda i: f"{bars[i][0]}  {fmt_price(bars[i][2], dec)}")


def _crosshair(img, d, state, x, y, w, h, pts, fmt):
    ch = state.get("crosshair")
    if not ch:
        return
    mx, my = ch
    if not (x <= mx <= x + w and y <= my <= y + h):
        return
    idx = min(range(len(pts)), key=lambda i: abs(pts[i][0] - mx))
    px, py = pts[idx]
    d.line((x * SS, py * SS, (x + w) * SS, py * SS), fill=(255, 255, 255, 62), width=1)
    d.line((px * SS, y * SS, px * SS, (y + h) * SS), fill=(255, 255, 255, 62), width=1)
    txt = fmt(idx)
    f = font(F_MONO, 8)
    tw = text_size(d, txt, f)[0] / SS
    bw = tw + 16
    bx = min(max(px - bw / 2, x), x + w - bw)
    by = y + 4
    # 跟 tk 实时气泡同一套配色（去描边后只靠底色区分）
    bub_fill = (232, 232, 236, 255) if LIGHT else (58, 58, 64, 255)
    bub_txt = "#1e1e23" if LIGHT else "#e8edf3"
    rrect(d, (bx * SS, by * SS, (bx + bw) * SS, (by + 19) * SS), r=5, fill=bub_fill)
    put(d, (bx + bw / 2, by + 9.5), txt, f, bub_txt, "mm")


# ================================================================ 入口
def main() -> int:
    ap = argparse.ArgumentParser(description="桌面行情小窗")
    ap.add_argument("--symbol", help="启动时显示的标的，如 sh600519 / sz000001 / hk00700 / usIXIC")
    ap.add_argument("--watchlist", help="逗号分隔的自选列表")
    ap.add_argument("--dump-render", metavar="PNG", help="只渲染卡片并保存到该文件后退出（自检用）")
    ap.add_argument("--debug", action="store_true", help="打印渲染诊断信息（同时打开桌宠 --trace 日志）")
    args = ap.parse_args()
    if args.debug:
        os.environ["PET_TRACE"] = "1"

    # Windows DPI 感知：必须在建 Tk 窗口之前调用
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

    if args.dump_render:
        import tempfile
        from PIL import Image as _I
        root0 = tk.Tk()
        root0.withdraw()
        w0 = QuoteWidget(root0, symbol=args.symbol)
        img = render(w0._build_state())
        img.save(args.dump_render)
        print("dumped", args.dump_render, img.size)
        root0.destroy()
        return 0

    if args.watchlist:
        items = []
        for s in args.watchlist.split(","):
            s = s.strip()
            if not s:
                continue
            info = fetch_quote(s)
            items.append((s, (info or {}).get("name") or s))
        save_watch(items)

    # ---- 单实例：已有一个在跑 → 发信号让它显示/唤醒桌宠，本进程退出。
    # 残留 mutex / 僵尸实例：WaitForSingleObject 返回 WAIT_ABANDONED / WAIT_OBJECT_0 说明
    # 旧实例已经死了（正好退出），我们直接接管，不卡死。 ----
    kernel32 = ctypes.windll.kernel32
    kernel32.CreateMutexW.restype = ctypes.c_void_p
    kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
    kernel32.WaitForSingleObject.restype = ctypes.c_uint32
    kernel32.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    _mutex = kernel32.CreateMutexW(None, True, "TuusQuoteWidget_SingleInstance")
    if kernel32.GetLastError() == 183:            # ERROR_ALREADY_EXISTS：已经有一个
        rc = kernel32.WaitForSingleObject(_mutex, 0)
        if rc == 0x00000102:                      # WAIT_TIMEOUT：还活着 → 转发请求，自己退出
            try:
                _cfg_dir().mkdir(parents=True, exist_ok=True)
                (_cfg_dir() / "instance.show").write_text("show", encoding="utf-8")
                (_cfg_dir() / "instance.pet-wake").write_text("1", encoding="utf-8")
            except Exception:
                pass
            return 0
        # WAIT_ABANDONED(0x80) / WAIT_OBJECT_0(0)：旧实例死了 / 正好退出 → 我们接管，继续启动

    root = tk.Tk()
    root.withdraw()                     # 建完立刻隐藏：避免初始化耗时期间露出 Tk 默认白窗
    root.title("行情小窗")
    QuoteWidget(root, symbol=args.symbol, debug=args.debug)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
