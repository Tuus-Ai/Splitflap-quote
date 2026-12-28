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
    "bubble_lines": {"brief": 1, "detail": 2},   # 气泡固定行数
    "bubble_width": 208,         # 气泡固定宽度（逻辑像素）
    "bubble_bg": [255, 255, 255],   # 白底（对齐原版）
    "bubble_fg": [30, 32, 38],      # 深色文字
    "bubble_stroke": [208, 208, 214],  # 很淡的灰描边
    # ---- 节奏（秒）----
    "min_hold": 2.5,             # 任何状态至少保持这么久，防闪烁
    "busy_window": 10.0,         # 这个窗口内连续 busy_count 个忙碌事件 → 保持 working
                                  # （要小于主程序 15s 的刷新间隔，否则每个周期都算「连续」）
    "busy_count": 2,
    "transient": 8.0,            # approval / error / success 显示多久后回落
    "idle_to_drowsy": 60.0,      # 空闲多久开始打盹
    "drowsy": 20.0,              # 打盹多久后睡着
    "dizzy": 6.0,                # 鼠标转圈眩晕时长（原版 autoReturn.dizzy 6000ms）
    "idle_gap": 10.0,             # 两个空闲动画之间基础待机帧停多久
    "yawn_sec": 3.0,              # 空闲到点先打哈欠（原版 timings.yawnDuration）
    "collapse_sec": 1.5,          # 打盹到点倒下（原版没给时长，SVG 自带倒下动画，取 1.5s）
    "wake_sec": 1.5,              # 被叫醒播一下（原版 timings.wakeDuration）
    "edge_snap": 24,             # 拖到离屏幕左右边缘这么近（逻辑像素）就吸附成 mini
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
    # ---- 角色（换原创角色只改这里；参数取自原版 themes/clawd/theme.json）----
    "theme": {
        "dir": str(Path(__file__).with_name("assets") / "clawd"),
        # 状态 → SVG（原版 states）
        "frames": {"idle": "clawd-idle-follow.svg", "thinking": "clawd-working-thinking.svg",
                   "working": "clawd-working-typing.svg", "editing": "clawd-designing.svg",
                   "approval": "clawd-notification.svg", "error": "clawd-error.svg",
                   "success": "clawd-happy.svg", "sleeping": "clawd-sleeping.svg",
                   "drowsy": "clawd-idle-doze.svg", "dizzy": "clawd-dizzy.svg",
                   "drag": "clawd-react-drag.svg",
                   # 睡眠过渡（原版 yawning / collapsing / waking）
                   "yawn": "clawd-idle-yawn.svg", "collapse": "clawd-collapse-sleep.svg",
                   "wake": "clawd-wake.svg"},
        # 原版 idleAnimations：空闲时随机挑一个，各有停留时长（秒）
        "idle_animations": [{"file": "clawd-idle-look.svg", "sec": 6.5},
                            {"file": "clawd-idle-bubble.svg", "sec": 13.5, "mirror_on_right": True},
                            {"file": "clawd-idle-reading.svg", "sec": 14.0}],
        # 原版 reactions：单击分左右、连点烦了、双击
        "reactions": {"click_left": {"files": ["clawd-react-left.svg"], "sec": 2.5},
                      "click_right": {"files": ["clawd-react-right.svg"], "sec": 2.5},
                      "annoyed": {"files": ["clawd-react-annoyed.svg"], "sec": 3.5},
                      "double": {"files": ["clawd-react-double.svg", "clawd-react-double-jump.svg"],
                                 "sec": 3.5}},
        # 原版 miniMode：同一尺寸裁切（不缩放），offsetRatio = 角色被推出屏幕的比例
        "mini": {"offset_ratio": 0.486,
                 "frames": {"idle": "clawd-mini-idle.svg", "thinking": "clawd-mini-typing.svg",
                            "working": "clawd-mini-typing.svg", "editing": "clawd-mini-typing.svg",
                            "approval": "clawd-mini-alert.svg", "error": "clawd-mini-alert.svg",
                            "success": "clawd-mini-happy.svg", "sleeping": "clawd-mini-sleep.svg",
                            "drowsy": "clawd-mini-sleep.svg", "dizzy": "clawd-mini-idle.svg",
                            "drag": "clawd-mini-idle.svg",
                            "yawn": "clawd-mini-enter-sleep.svg",
                            "collapse": "clawd-mini-enter-sleep.svg",
                            "wake": "clawd-mini-idle.svg"}},
        # 原版 workingTiers：按 busy_window 内的忙碌事件数（对应原版的并发 session 数）升级
        "working_tiers": [{"min": 3, "file": "clawd-working-building.svg"},
                          {"min": 2, "file": "clawd-headphones-groove.svg"},
                          {"min": 1, "file": "clawd-working-typing.svg"}],
        # 原版 idleEasterEggs：概率 + 时长 + 冷却。原版还要求戴上牛仔帽 / 香烟配件，
        # 本项目没有配件系统，所以去掉这个门槛（否则永远不会触发）。
        "easter_eggs": [{"file": "clawd-outlaw-bender.svg", "sec": 15.0,
                         "chance": 0.5, "cooldown_sec": 1800.0}],
        # 原版 eyeTracking：偏移量单位是 SVG 用户坐标（viewBox 45x45），不是屏幕像素
        "eye": {"ratio_x": 0.489, "ratio_y": 0.756, "max_offset": 3.0,
                "body_scale": 0.33, "shadow_shift": 0.3,
                "states": ["idle", "drowsy", "mini"]},
        # 原版 hitBoxes（用户坐标 x, y, w, h）+ 按文件的例外
        "hit_boxes": {"default": [-1, 5, 17, 12], "sleeping": [-2, 9, 19, 7], "wide": [-3, 3, 21, 14]},
        "hit_box_files": {"clawd-working-typing.svg": [-2, -7, 20, 24],
                          "clawd-working-building.svg": [-1, -2, 17, 19],
                          "clawd-outlaw-bender.svg": [-1, 1, 27, 20]},
        "wide_hitbox_files": ["clawd-error.svg", "clawd-notification.svg"],
        "sleeping_hitbox_files": ["clawd-sleeping.svg", "clawd-collapse-sleep.svg"],
    },
    "sink_port": 0,                # >0 才起本地事件接收端点（只听 127.0.0.1）
}


def _merge(base: dict, over: dict) -> dict:
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            base[k] = v
    return base


def load(overrides: dict | None = None) -> dict:
    """DEFAULTS 的深拷贝，叠上 overrides（通常是 settings.json["pet"]）。"""
    return _merge(copy.deepcopy(DEFAULTS), overrides or {})
