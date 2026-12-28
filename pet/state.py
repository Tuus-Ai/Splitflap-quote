"""桌宠状态机：纯逻辑，不依赖 tkinter / PIL；时间可注入 → 可单测。

state = 当前显示的状态；base = 提醒 / 忙碌结束后回落到的状态。
"""

from __future__ import annotations

import math
import random
import time
from collections import deque

PRIORITY = {"sleeping": 0, "idle": 1, "thinking": 2, "editing": 3, "working": 4,
            "success": 5, "approval": 6, "error": 7}
TRANSIENT = ("approval", "error", "success")
ALERT_STATES = ("approval", "error")
ALERT_TYPES = ("quote.threshold", "signal.flip")
BUSY = ("thinking", "working", "editing")


class PetState:
    def __init__(self, cfg: dict, now: float | None = None):
        self.cfg = cfg
        t = time.time() if now is None else now
        self.state = "idle"
        self.base = "idle"
        self.bubble = ""
        self.drowsy = False          # 打盹：睡眠序列的过渡段（仍是 idle，渲染层拿它做点头）
        self.stage = ""              # 睡眠过渡帧："" | yawn | collapse | wake（只换画面）
        self._stage_until = 0.0
        self._doze_since = 0.0       # 打盹从什么时候开始（哈欠打完）
        self.busy_level = 0          # busy_window 内的忙碌事件数（workingTiers 用）
        self.egg = ""                # 当前彩蛋帧（idleEasterEggs）
        self.egg_until = 0.0
        self._egg_ready = [t + float(e.get("cooldown_sec") or 1800.0)
                           for e in (cfg["theme"].get("easter_eggs") or [])]
        self.react_until = 0.0       # 点击 / 双击反馈的截止时间（不改状态）
        self.react_kind = ""         # 当前反馈是哪一种（click_left / click_right / annoyed / double）
        self.react_at = 0.0
        self.dizzy_until = 0.0       # 鼠标转圈眩晕的截止时间（不改状态）
        self.bubble_shown_at = 0.0   # 气泡这次出现的时刻（渲染层做弹入动画用）
        self.bubble_hide_at = -1.0   # 气泡这次收起的时刻（渲染层做收起动画用）
        self.mini = False            # 极简 / 吸附模式（mini 角色，不画气泡）
        self.dragging = False        # 被按住拖拽中（挤眼 + 压扁）
        self.idle_idx = 0            # 空闲动画：0 = 基础待机帧，1.. = idle_animations 里的第几张
        self._last_idle = -1
        self.idle_next = t + 10.0    # 下次换待机帧的时刻
        self.bubble_visible = False  # 气泡默认不显示：单击才显示，重要提醒自动弹一次
        self.bubble_until = 0.0      # 未钉住时的自动收起时间
        self.pinned = False          # 图钉：钉住后不自动收起
        self._since = t
        self._hold_until = t
        self._transient_until = 0.0
        self._idle_since = t
        self._busy_at: list[float] = []

    # ------------------------------------------------ 输入
    def feed(self, ev: dict, now: float | None = None) -> None:
        t = time.time() if now is None else now
        rule = self.cfg["map"].get(ev.get("type"))
        if not rule:
            return
        st = self._resolve(rule.get("state"), ev)
        if st is None:
            return
        if st in TRANSIENT:
            if self.state in TRANSIENT and PRIORITY[st] < PRIORITY[self.state]:
                return                  # 不让低严重度的提醒顶掉正在显示的
            self._enter(st, t, self.cfg["transient"])
            self._transient_until = t + self.cfg["transient"]
            self.bubble = self._text(rule, ev, t)
            self._auto_pop(t, ev, st)
            return
        self.egg = ""                       # 状态一变，彩蛋就让位
        if st in BUSY:
            win = self.cfg["busy_window"]
            self._busy_at = [x for x in self._busy_at if t - x < win] + [t]
            self.busy_level = len(self._busy_at)
            if st == "thinking" and len(self._busy_at) >= self.cfg["busy_count"]:
                st = "working"          # 短时间连续事件 → 保持忙碌态
            self.base = "idle" if st == "thinking" else st
            self._show(st, t)
        else:
            self.base = st
            if st == "idle":
                self._idle_since = t
            self.drowsy = False
            self._show(st, t)
        if "bubble" in rule and self.state not in TRANSIENT:
            self.bubble = self._text(rule, ev, t)
        self._auto_pop(t, ev, st)

    def poke(self, now: float | None = None) -> None:
        """鼠标点它 / 划过：唤醒，并重新计空闲时间。"""
        t = time.time() if now is None else now
        was_asleep = self.state == "sleeping"
        if was_asleep or self.drowsy or self.stage in ("yawn", "collapse"):
            if was_asleep:
                self.bubble = ""                # 「已收盘，睡觉」醒来就不该还挂着
            self.base = "idle"
            self._enter("idle", t)
            if was_asleep:                      # 睡着被叫醒：播一下 wake（原版 waking）
                self.stage = "wake"
                self._stage_until = t + float(self.cfg["wake_sec"])
        if self.base == "idle":
            self._idle_since = t
            self.drowsy = False

    def mouse_moved(self, t: float) -> None:
        """鼠标在动：打断自动表情（随机 idle / 彩蛋），打盹计时重来，眼睛保持跟随。"""
        if self.idle_idx or self.egg:
            self.idle_idx = 0
            self.egg = ""
            self.idle_next = t + float(self.cfg.get("idle_gap") or 10.0)
        if self.state == "idle" and self.base == "idle" and not self.drowsy and not self.stage:
            self._idle_since = t              # 移动期间不打盹

    def react(self, kind: str = "double", now: float | None = None) -> None:
        """点击 / 双击 / 连点反馈（原版 reactions）：只换画面和气泡，不改状态。"""
        t = time.time() if now is None else now
        self.poke(t)
        r = (self.cfg["theme"].get("reactions") or {}).get(kind) or {}
        self.react_kind = kind
        self.egg = ""
        self.react_at = t
        self.react_until = t + float(r.get("sec") or 1.2)
        # 气泡不归反应管：单击由窗口 toggle，双击只换画面（原版 reactions 也没有气泡）

    # ------------------------------------------------ 气泡
    def show_bubble(self, now: float | None = None, sec: float | None = None) -> None:
        """显示气泡；未钉住时 sec 秒（默认 bubble_show_sec）后自动收起。"""
        if self.cfg["bubble"] == "off" or not self.bubble:
            return                          # 没文案就不显示（避免一个空框）
        t = time.time() if now is None else now
        if not self.bubble_visible:
            self.bubble_shown_at = t
        self.bubble_hide_at = -1.0
        self.bubble_visible = True
        self.bubble_until = t + (self.cfg["bubble_show_sec"] if sec is None else sec)

    def hide_bubble(self, now: float | None = None) -> None:
        if self.bubble_visible:
            self.bubble_hide_at = time.time() if now is None else now
        self.bubble_visible = False

    def toggle_bubble(self, now: float | None = None) -> None:
        """单击：显示 / 收起。钉住时只有图钉能收。"""
        if self.pinned:
            return
        if self.bubble_visible:
            self.hide_bubble()
        else:
            self.show_bubble(now)

    def toggle_pin(self, now: float | None = None) -> None:
        self.pinned = not self.pinned
        if self.pinned:
            self.bubble_visible = True
        else:
            self.show_bubble(now)          # 取消固定：恢复自动收起

    def _auto_pop(self, t: float, ev: dict, st: str) -> None:
        """重要提醒自动弹一次并停留；普通状态变化只更新文案，不弹。"""
        if self.cfg["bubble"] == "off":
            return
        if not self.cfg["bubble_auto_alert"] or self.cfg.get("dnd") or self.cfg.get("meeting"):
            return                          # 免打扰 / 会议模式：不自动弹
        if not (st in ALERT_STATES or ev.get("type") in ALERT_TYPES):
            return
        if self.pinned:
            self.bubble_visible = True
        elif not self.bubble_visible:
            self.show_bubble(t, self.cfg["bubble_alert_sec"])
        else:
            self.bubble_until = max(self.bubble_until, t + self.cfg["bubble_alert_sec"])

    def spin(self, now: float | None = None) -> None:
        """鼠标转圈：晕一小会儿，不改逻辑状态。"""
        t = time.time() if now is None else now
        self.dizzy_until = t + self.cfg["dizzy"]

    def tick(self, now: float | None = None) -> None:
        t = time.time() if now is None else now
        if self.state in TRANSIENT:
            if t >= self._transient_until:
                self._enter(self.base, t)
                self.bubble = ""                    # 提醒结束，气泡跟着收
                if self.base == "idle":
                    self._idle_since = t           # 重新计空闲时间
        elif self.state != self.base and t >= self._hold_until:
            self._enter(self.base, t)
        if self.bubble_visible and not self.pinned and t >= self.bubble_until:
            self.bubble_visible = False      # 自动收起
        if self.state == "idle" and self.base == "idle" and not self.drowsy and t >= self.idle_next:
            self._advance_idle(t)            # 空闲随机轮换（只改画面帧，不改状态机）
        if self.egg and t >= self.egg_until:
            self.egg = ""
        win = self.cfg["busy_window"]
        self._busy_at = [x for x in self._busy_at if t - x < win]
        self.busy_level = len(self._busy_at)
        if self.state == "idle" and self.base == "idle":
            for _ in range(4):                 # 一次 tick 可以连着走完 哈欠→打盹→倒下→睡着
                if self.stage:
                    if t < self._stage_until:
                        break
                    self._end_stage(t)
                    continue
                if not self.drowsy:
                    yawn_at = self._idle_since + self.cfg["idle_to_drowsy"]
                    if t < yawn_at:
                        break
                    self._begin_stage("yawn", yawn_at, self.cfg["yawn_sec"])
                    continue
                doze_at = self._doze_since + self.cfg["drowsy"]      # 打盹够久 → 倒下
                if t < doze_at:
                    break
                self._begin_stage("collapse", doze_at, self.cfg["collapse_sec"])
        else:
            self.drowsy = False                 # 打盹只是 idle 的过渡段

    def _begin_stage(self, name: str, start: float, sec: float) -> None:
        self.stage = name
        self._stage_until = start + float(sec)  # 按该开始的时刻算，落后了能一次追上
        self.idle_idx = 0                       # 过渡帧期间不播空闲动画

    def _end_stage(self, t: float) -> None:
        st, self.stage = self.stage, ""
        if st == "yawn":
            self.drowsy = True                  # 哈欠打完 → 打盹
            self._doze_since = self._stage_until
        elif st == "collapse":
            self.base = "sleeping"
            self._enter("sleeping", t)
            self.bubble = ""
            self.drowsy = False
        # wake：回到 idle，画面自然切回去

    def _advance_idle(self, t: float) -> None:
        """空闲动画（原版 idleAnimations）：基础待机帧 → 随机播一个 → 回基础帧。idx 0 = 基础帧。"""
        anims = self.cfg["theme"].get("idle_animations") or []
        if self.idle_idx or not anims:
            self.idle_idx = 0
            self.idle_next = t + float(self.cfg.get("idle_gap") or 10.0)
            return
        for i, egg in enumerate(self.cfg["theme"].get("easter_eggs") or []):
            if t >= self._egg_ready[i] and random.random() < float(egg.get("chance") or 0):
                self.egg = egg["file"]          # 彩蛋顶掉这一轮普通 idle 动画
                self.egg_until = t + float(egg.get("sec") or 15.0)
                self._egg_ready[i] = t + float(egg.get("cooldown_sec") or 1800.0)
                self.idle_next = self.egg_until
                return
        n = len(anims)
        pick = random.randrange(n)
        if n > 1 and pick == self._last_idle:
            pick = (pick + 1) % n               # 不连着重复同一张
        self._last_idle = pick
        self.idle_idx = pick + 1
        self.idle_next = t + float(anims[pick].get("sec") or 6.0)

    # ------------------------------------------------ 内部
    def _enter(self, st: str, t: float, hold: float | None = None) -> None:
        self.stage = ""                         # 状态一变，哈欠 / 倒下 / 醒来都作废
        self.state = st
        self._since = t
        self._hold_until = t + (self.cfg["min_hold"] if hold is None else hold)

    def _show(self, st: str, t: float) -> None:
        if self.state in TRANSIENT:
            return                      # 提醒显示期间不让普通状态顶掉
        if t < self._hold_until and PRIORITY[st] < PRIORITY[self.state]:
            return                      # min_hold 内不降级
        self._enter(st, t)

    def _resolve(self, spec, ev: dict) -> str | None:
        if isinstance(spec, str):
            return spec
        if isinstance(spec, dict):
            return spec.get(ev.get("level")) or spec.get((ev.get("data") or {}).get("state"))
        return None

    def _text(self, rule: dict, ev: dict, t: float) -> str:
        tpl = rule.get("bubble")
        if isinstance(tpl, dict):
            # 字典要么按气泡模式分（brief/detail），要么按市场状态分（LIVE/CLOSED…）
            tpl = tpl.get(self.cfg["bubble"]) or tpl.get((ev.get("data") or {}).get("state"))
        if not tpl:
            return ""
        data = dict(ev.get("data") or {})
        data.setdefault("symbol", ev.get("symbol", ""))
        data.setdefault("time", time.strftime("%H:%M:%S", time.localtime(ev.get("ts") or t)))
        try:
            return tpl.format(**data)
        except (KeyError, IndexError, ValueError):
            return ev.get("message", "")   # 模板要的字段没有 → 用事件自带文案


class SpinWatch:
    """鼠标转圈检测：spin_window 秒内相邻线段的转角累计到 spin_angle（约 5 圈）才触发。

    速度 / 连续性靠窗口和停顿：慢转在窗口里攒不够；停顿超过 spin_pause 就清零重算；
    只记移动中的点（原地小幅晃不记）；掉头超过 120° 的不算，来回甩会互相抵消；触发后冷却。
    """

    def __init__(self, cfg: dict, scale: float = 1.0):
        self.win = cfg["spin_window"]
        self.need = math.radians(cfg["spin_angle"])
        self.pause = cfg["spin_pause"]
        self.cooldown = cfg["spin_cooldown"]
        self.min_span = cfg["spin_min_span"] * scale
        self._trail: deque = deque()
        self._last: tuple | None = None      # 上一次取样的位置
        self._last_move_t = 0.0              # 上一次有移动的时刻
        self._quiet_until = 0.0

    def update(self, t: float, x: float, y: float) -> bool:
        tr = self._trail
        if self._last is None or (x - self._last[0]) ** 2 + (y - self._last[1]) ** 2 >= 9:
            if t - self._last_move_t > self.pause:
                tr.clear()                   # 停了一段：重新累计
            tr.append((t, x, y))
            self._last_move_t = t
        self._last = (x, y)
        while tr and t - tr[0][0] > self.win:
            tr.popleft()
        if t < self._quiet_until or len(tr) < 8:
            return False
        pts = list(tr)                         # deque 不支持切片
        total, prev = 0.0, None
        for (_, x0, y0), (_, x1, y1) in zip(pts, pts[1:]):
            if (x1 - x0) ** 2 + (y1 - y0) ** 2 < 4:
                continue
            a = math.atan2(y1 - y0, x1 - x0)
            if prev is not None:
                d = (a - prev + math.pi) % (2 * math.pi) - math.pi
                if abs(d) < 2.1:               # 掉头不算转圈
                    total += d
            prev = a
        xs = [q[1] for q in pts]
        ys = [q[2] for q in pts]
        if abs(total) < self.need or math.hypot(max(xs) - min(xs), max(ys) - min(ys)) < self.min_span:
            return False
        self._quiet_until = t + self.cooldown
        tr.clear()
        return True
