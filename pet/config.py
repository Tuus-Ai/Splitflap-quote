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
    "react": 1.2,                # 双击反馈时长
    "dizzy": 5.5,                # 鼠标转圈眩晕时长
    "hop": 0.25,                 # 单击轻跳时长
    "edge_snap": 24,             # 拖到离屏幕左右边缘这么近（逻辑像素）就吸附成 mini
    "idle_switch": [10.0, 6.5, 13.5, 14.0],   # 空闲随机轮换：每帧停留秒（对齐原版 look/bubble/reading）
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
    # ---- 角色（换原创角色只改这里）----
    "theme": {
        "dir": str(Path(__file__).with_name("assets") / "clawd"),   # 角色 PNG 目录
        "frames": {"idle": ["idle.svg", "idle_look.svg", "idle_bubble.svg", "idle_reading.svg"],
                   "thinking": "thinking.svg", "working": "working.svg",
                   "editing": "editing.svg", "approval": "approval.svg", "error": "error.svg",
                   "success": "success.svg", "sleeping": "sleeping.svg", "react": "react.svg",
                   "dizzy": "dizzy.svg", "drag": "drag.svg", "mini": "mini.svg"},
        # 眼睛中心（角色 96 坐标系）。只列能追踪的状态 —— 素材的眼睛是纯色竖条，
        # 运行时用 body_color 盖掉原位置再按偏移重画；没列的状态（睡觉/报错/爱心眼/晕）不追踪。
        "eyes": {"idle": [[36, 51], [54, 51]], "thinking": [[33, 48], [51, 48]],
                 "working": [[36, 51], [54, 51]], "editing": [[36, 51], [54, 51]],
                 "success": [[36, 51], [54, 51]], "drag": [[36, 51], [54, 51]]},
                                 # approval 用歪头的 mini-alert，眼睛是斜的，不追踪
        "eye_size": [3, 6],             # 眼睛条宽高（96 坐标系）
        "eye_color": [0, 0, 0],
        "body_color": [222, 136, 109],  # 盖眼睛用的身体色（#DE886D）
        "eye_shift": 3.0,               # 眼睛最大偏移（96 坐标系）
        "body_lean": 2.5,              # 身体朝鼠标方向轻晃的最大偏移（96 坐标系，只动帧内位置）
        "pupil_r": 3,                   # 只有程序化角色（没配 frames）用
        "size": 128,                    # 角色框逻辑边长
        "mini_size": 72,                # mini / 吸附态画布边长
        "anchor": "bottom-right",       # 初始位置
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
