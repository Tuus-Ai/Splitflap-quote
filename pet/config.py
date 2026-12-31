"""桌宠配置。DEFAULTS 里的每一项都能被 settings.json["pet"] 的同名键覆盖（深合并）。"""

from __future__ import annotations

import copy
from pathlib import Path

DEFAULTS = {
    "enabled": False,            # 模块总开关：关掉时主程序行为与原来完全一致
    "visible": True,             # 桌宠窗口显示 / 隐藏
    "bubble": "brief",           # brief | detail | off
    "dnd": False,               # 免打扰：重要提醒不自动弹气泡
    "meeting": False,           # 会议模式：隐藏桌宠 + 抑制提醒
    "mini_mode": False,         # 极简模式：贴边显示 mini 角色
    "bubble_show_sec": 4.0,      # 单击显示后多久自动收起（3~5s）
    "bubble_alert_sec": 6.0,     # 重要提醒自动弹出的停留时长
    "bubble_auto_alert": True,   # 重要提醒（approval / error / 阈值 / 信号）自动弹一次
    # 气泡的配色 / 尺寸 / 行数在 Electron 侧的主题配置里（pet-electron/theme/theme.json）
    # ---- 节奏（秒）----
    "min_hold": 2.5,             # 任何状态至少保持这么久，防闪烁
    "busy_window": 10.0,         # 这个窗口内连续 busy_count 个忙碌事件 → 保持 working
                                  # （要小于主程序 15s 的刷新间隔，否则每个周期都算「连续」）
    "busy_count": 2,
    "transient": 8.0,            # approval / error / success 显示多久后回落
    "idle_to_drowsy": 60.0,      # 空闲多久开始打盹
    "drowsy": 20.0,              # 打盹多久后睡着
    "dizzy": 5.5,                # 鼠标转圈眩晕时长（秒）
    "idle_gap": 10.0,             # 两个空闲动画之间基础待机帧停多久
    "move_hold_sec": 1.2,         # 鼠标停手这么久之内算「还在动」：不切自动表情、保持眼睛跟随
    "yawn_sec": 3.0,              # 空闲到点先打哈欠（秒）
    "collapse_sec": 1.5,          # 打盹到点倒下（SVG 自带倒下动画）
    "wake_sec": 1.5,              # 被叫醒播一下（秒）
    "spin_window": 3.0,          # 这段时间内要转够 spin_angle（速度要求：慢转攒不够）
    "spin_angle": 1800.0,        # 累计转角：5 圈
    "spin_pause": 0.3,           # 停顿超过这么久就清零重算（连续性要求）
    "spin_cooldown": 7.0,        # 触发后冷却，防重复
    "spin_min_span": 60,         # 轨迹外接框对角线至少这么多像素（过滤原地小幅晃）
    "tick_ms": 80,               # 主循环间隔
    # ---- 阈值（涨跌幅 %）----
    # 跌超 warn/error → approval/error；涨超 success → success
    "thresholds": {"warn": 2.0, "error": 5.0, "success": 3.0},
    # ---- 事件 → 状态 / 气泡 ----
    # state 可以是状态名，也可以是 {level 或 data.state: 状态名}；bubble 可以是文案，
    # 也可以是 {brief: ..., detail: ...}。占位符取自事件的 data 字段。
    "map": {
        "quote.refresh.start": {"state": "thinking"},
        "quote.refresh.ok": {"state": "idle",
                             "bubble": {"brief": "{name} {pct}",
                                        "detail": "{name} {price} {chg} {pct} · {time}"}},
        "quote.error": {"state": "error",
                        "bubble": {"brief": "行情获取失败",
                                   "detail": "{symbol} 行情获取失败 · {time}"}},
        "quote.threshold": {"state": {"warn": "approval", "error": "error", "success": "success"},
                            "bubble": {"brief": "{icon} {name} {pct}",
                                       "detail": "{icon} {name} {price} {pct} · {time}"}},
        "signal.flip": {"state": "approval",
                        "bubble": {"brief": "{side} 信号出现",
                                   "detail": "{name} {side} 信号 · {period} · {time}"}},
        "market.state": {"state": {"LIVE": "editing", "BREAK": "idle", "PRE": "idle",
                                   "AH": "idle", "CLOSED": "sleeping"},
                         "bubble": {"LIVE": "开盘，盯盘中", "BREAK": "午间休市",
                                    "CLOSED": "已收盘，睡觉"}},
        "user.edit": {"state": "editing"},
    },
    # 主题（状态→素材映射、mini 槽、眼睛、命中框、气泡配色、accessories）在
    # pet-electron/theme/theme.json（Electron 侧读取）；Python 只保留菜单/气泡默认值。
    "safe_window": False,          # 安全模式：桌宠用不透明窗口（有些显卡/显卡驱动不支持透明窗口时用）
    "theme_id": "clawd",           # 主题 id（内置主题名；外部主题用 theme_dir）
    "theme_dir": "",               # 外部主题目录（含 theme.json 与 assets/）；空 = 用内置主题
    "hook_port": 0,                # >0 时 Electron 起本地 HTTP 事件入口（127.0.0.1，POST /state）
}


def _merge(base: dict, over: dict) -> dict:
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            base[k] = v
    return base


def _clean_pos(v):
    """位置记忆兼容：只接受两个数字（老版本 / 损坏的 state → None）。"""
    if isinstance(v, (list, tuple)) and len(v) == 2:
        try:
            x, y = float(v[0]), float(v[1])
            if x == x and y == y:          # 非 NaN
                return [int(round(x)), int(round(y))]
        except (TypeError, ValueError):
            pass
    if isinstance(v, dict) and "x" in v and "y" in v:
        return _clean_pos([v.get("x"), v.get("y")])
    return None


def load(overrides: dict | None = None) -> dict:
    """DEFAULTS 的深拷贝，叠上 overrides（通常是 settings.json["pet"]）。"""
    d = _merge(copy.deepcopy(DEFAULTS), overrides or {})
    d["pet_pos"] = _clean_pos(d.get("pet_pos"))
    return d
