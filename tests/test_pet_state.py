"""桌宠状态机 / 事件去抖自检。跑：python tests/test_pet_state.py"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from pet.config import load
from pet.events import EventBus, SignalWatch, ThresholdWatch, threshold_level
from pet.state import PetState

T0 = 1_000_000.0


def mk(**over):
    return PetState(load(over), now=T0)


def ev(type, **kw):
    e = {"type": type, "message": "", "symbol": "sh600519", "ts": T0}
    e.update(kw)
    return e


def test_config_override():
    cfg = load({"bubble": "detail", "thresholds": {"warn": 1.5},
                "map": {"quote.error": {"state": "approval"}}})
    assert cfg["bubble"] == "detail"
    assert cfg["thresholds"] == {"warn": 1.5, "error": 5.0, "success": 3.0}, "阈值应深合并"
    assert cfg["map"]["quote.error"]["state"] == "approval"
    assert cfg["map"]["quote.refresh.ok"]["state"] == "idle", "其它映射不受影响"
    assert load()["enabled"] is False, "模块默认关闭"
    assert load()["thresholds"]["warn"] == 2.0, "load() 不能污染 DEFAULTS"


def test_event_serializable():
    bus = EventBus()
    bus.active = True
    bus.emit("quote.threshold", "⚠️ 茅台 -5.2%", "sh600519", level="warn", name="茅台", pct=-5.2)
    (e,) = bus.drain()
    assert set(e) == {"type", "message", "symbol", "ts", "level", "data"}
    assert e["type"] == "quote.threshold" and e["symbol"] == "sh600519"
    assert e["data"]["pct"] == -5.2
    json.dumps(e, ensure_ascii=False)
    assert bus.drain() == []
    quiet = EventBus()                       # 没订阅者 → 不入队
    quiet.emit("quote.error")
    assert quiet.drain() == []
    for i in range(100):                      # 满了丢最旧的
        bus.emit("quote.error", str(i))
    got = bus.drain()
    assert len(got) == 64 and got[0]["message"] == "36" and got[-1]["message"] == "99"


def test_threshold_level():
    # 预期：-2.5% → -5.5% 这种级别升级按「新的一次穿越」再发一次（见 test_threshold_dedupe），
    # 不是「同向超阈值全程只发一次」；同一级别内不重发，回落后再穿越才再发。
    th = {"warn": 2.0, "error": 5.0, "success": 3.0}
    assert threshold_level(-5.5, th) == "error"
    assert threshold_level(-2.5, th) == "warn"
    assert threshold_level(3.5, th) == "success"
    assert threshold_level(2.5, th) is None, "涨幅不到 success 不该提醒"
    assert threshold_level(0.0, th) is None


def test_threshold_dedupe():
    w = ThresholdWatch({"warn": 2.0, "error": 5.0, "success": 3.0})
    assert w.check("sh600519", -2.5) == "warn", "首次穿越 → 发"
    assert w.check("sh600519", -3.0) is None, "连续同向超阈值 → 不重复发"
    assert w.check("sh600519", -4.9) is None
    assert w.check("sh600519", -5.5) == "error", "升到更高严重度 → 发"
    assert w.check("sh600519", -6.0) is None
    assert w.check("sh600519", -1.0) is None, "回落到阈值内 → 不发"
    assert w.check("sh600519", -2.5) == "warn", "回落再穿越 → 再发"
    assert w.check("sh600519", 3.5) == "success"
    assert w.check("sh600519", 4.0) is None
    assert w.check("sh600519", 0.5) is None
    assert w.check("hk00700", -2.5) == "warn", "标的之间互不影响"
    assert w.check("sh600519", None) is None


def test_signal_dedupe():
    w = SignalWatch()
    bars = [("2026-12-22", 0, 10, 0, 0), ("2026-12-23", 0, 11, 0, 0), ("2026-12-24", 0, 12, 0, 0)]
    assert w.check("sh600519", "day", bars, [1], []) == "BUY", "新信号 → 发"
    assert w.check("sh600519", "day", bars, [1], []) is None, "同一根 K 线的信号不重发"
    bars.append(("2026-12-25", 0, 13, 0, 0))          # 窗口滚动，下标会变
    assert w.check("sh600519", "day", bars, [1], []) is None, "同一信号（按日期认）仍不重发"
    bars.append(("2026-12-26", 0, 14, 0, 0))
    assert w.check("sh600519", "day", bars, [1, 3], []) == "BUY", "新的一根上出现新信号 → 发"
    assert w.check("sh600519", "day", bars, [1, 3], [2]) == "SELL"
    assert w.check("sh600519", "day", bars, [1, 3], [2]) is None
    assert w.check("sh600519", "week", bars, [1], []) == "BUY", "周期不同算另一个"
    assert w.check("sh600519", "day", [], [], []) is None


def test_refresh_cycle():
    p = mk()
    p.feed(ev("quote.refresh.start"), T0)
    assert p.state == "thinking"
    p.feed(ev("quote.refresh.ok", data={"name": "茅台", "pct": "+0.30%"}), T0 + 0.5)
    assert p.state == "thinking", "min_hold 内不降级"
    p.tick(T0 + 2.4)
    assert p.state == "thinking"
    p.tick(T0 + 2.6)
    assert p.state == "idle"
    assert p.bubble == "茅台 +0.30%"


def test_busy_window():
    p = mk()
    p.feed(ev("quote.refresh.start"), T0)
    assert p.state == "thinking"
    p.tick(T0 + 3)
    assert p.state == "idle", "单次刷新过后回到 idle（行情平稳）"
    p.feed(ev("quote.refresh.start"), T0 + 5)
    assert p.state == "working", "busy_window（默认 10s）内第二次 → 保持忙碌态"
    p.feed(ev("quote.refresh.ok"), T0 + 6)
    p.tick(T0 + 7)
    assert p.state == "working", "min_hold 内不降级"
    p.tick(T0 + 8)
    assert p.state == "idle"
    p.feed(ev("quote.refresh.start"), T0 + 20)
    assert p.state == "thinking", "超出忙碌窗口（15s 一次的正常刷新）→ 重新按单次算"


def test_transient_and_priority():
    p = mk()
    p.feed(ev("quote.threshold", level="warn", message="⚠️ 茅台 -2.5%"), T0)
    assert p.state == "approval"
    p.feed(ev("quote.refresh.ok", data={"name": "茅台", "pct": "-2.5%"}), T0 + 1)
    assert p.state == "approval", "提醒不被普通刷新顶掉"
    assert p.bubble == "⚠️ 茅台 -2.5%", "气泡也不被覆盖（缺字段时回落到事件自带文案）"
    p.feed(ev("quote.threshold", level="error", message="🚨 -5.5%"), T0 + 2)
    assert p.state == "error", "高严重度可抢占"
    p.feed(ev("quote.threshold", level="warn", message="⚠️ 又来了"), T0 + 3)
    assert p.state == "error" and p.bubble == "🚨 -5.5%", "低严重度不顶掉"
    p.tick(T0 + 9.9)
    assert p.state == "error"
    p.tick(T0 + 10.1)
    assert p.state == "idle" and p.bubble == "", "提醒到点回落，气泡跟着收"
    p.feed(ev("nope"), T0 + 11)
    assert p.state == "idle", "没映射的事件忽略"


def test_alert_wakes_sleeper_then_back():
    p = mk()
    p.feed(ev("market.state", data={"state": "CLOSED"}), T0)
    p.feed(ev("quote.threshold", level="warn", message="⚠️"), T0 + 1)
    assert p.state == "approval", "提醒能把睡着的桌宠叫醒"
    p.tick(T0 + 9.1)
    assert p.state == "sleeping" and p.bubble == "", "提醒结束后回去睡，不留气泡"


def test_sleep_sequence():
    p = mk()
    p.tick(T0 + 59)
    assert p.state == "idle" and not p.drowsy and not p.stage
    p.tick(T0 + 61)
    assert p.stage == "yawn" and not p.drowsy, "空闲 60s → 先打哈欠（原版 yawnDuration 3s）"
    p.tick(T0 + 64.1)
    assert p.drowsy and not p.stage, "哈欠打完 → 打盹"
    p.tick(T0 + 79)
    assert p.state == "idle" and p.drowsy, "打盹中"
    p.tick(T0 + 84)
    assert p.stage == "collapse", "哈欠 3s + 打盹 20s → 倒下"
    p.tick(T0 + 86)
    assert p.state == "sleeping" and p.bubble == ""
    p.feed(ev("quote.refresh.start"), T0 + 100)
    assert p.state == "thinking", "事件唤醒"
    q = mk()
    q.tick(T0 + 100)
    assert q.state == "sleeping", "一次 tick 落后了也能连着走完整个序列"
    q.poke(T0 + 101)
    assert q.state == "idle" and not q.drowsy and q.stage == "wake", "点一下唤醒，播 wake"
    q.tick(T0 + 103)
    assert not q.stage, "wake 播完回普通待机"
    q.tick(T0 + 165)
    assert q.drowsy, "唤醒后重新计时（60s 打哈欠 + 3s）"


def test_market_and_react():
    p = mk()
    p.feed(ev("market.state", data={"state": "CLOSED"}), T0)
    assert p.state == "sleeping" and p.bubble == "已收盘，睡觉", "收盘直接睡，不经过打盹"
    p.react("double", T0 + 5)
    assert p.state == "idle" and p.react_until == T0 + 5 + 3.5, "双击唤醒 + 反馈（3.5s），不改状态语义"
    assert p.bubble == "", "醒来后「已收盘，睡觉」不留；反应本身不写气泡文案"
    p.feed(ev("market.state", data={"state": "LIVE"}), T0 + 6)
    assert p.state == "editing"
    p.feed(ev("market.state", data={"state": "BREAK"}), T0 + 7)
    p.tick(T0 + 9)
    assert p.state == "idle"
    p.feed(ev("market.state", data={"state": "WHATEVER"}), T0 + 10)
    assert p.state == "idle", "未知市场状态忽略"


def test_alert_ends_fresh():
    p = mk()
    p.feed(ev("quote.threshold", level="warn"), T0)
    p.tick(T0 + 8.1)
    assert p.state == "idle" and not p.drowsy, "提醒结束后重新计空闲时间，不直接打盹"
    p.tick(T0 + 8.1 + 61)
    assert p.stage == "yawn", "提醒结束后重新计空闲时间，到点先打哈欠"
    p.tick(T0 + 8.1 + 64.5)
    assert p.drowsy
    q = mk()
    q.tick(T0 + 61)
    assert q.stage == "yawn"
    q.feed(ev("quote.threshold", level="error"), T0 + 61)
    q.tick(T0 + 61.1)
    assert q.state == "error" and not q.drowsy, "提醒期间不算打盹"


def test_working_tiers_and_egg():
    p = mk()
    p.feed(ev("quote.refresh.start"), T0)
    assert p.busy_level == 1 and p.state == "thinking"
    p.feed(ev("quote.refresh.start"), T0 + 1)
    assert p.busy_level == 2 and p.state == "working", "连续两次 → 保持忙碌"
    p.feed(ev("quote.refresh.start"), T0 + 2)
    assert p.busy_level == 3
    p.tick(T0 + 20)
    assert p.busy_level == 0, "busy_window 过了就回落"
    e = mk(theme={"easter_eggs": [{"file": "egg.svg", "sec": 15.0, "chance": 1.0,
                                   "cooldown_sec": 60.0}]})
    e._egg_ready = [T0]
    e.idle_next = T0
    e.tick(T0)
    assert e.egg == "egg.svg" and e.idle_next == T0 + 15.0, "彩蛋顶掉这一轮 idle 动画"
    e.tick(T0 + 15.1)
    assert not e.egg, "播完收掉"
    assert e._egg_ready[0] == T0 + 60.0, "冷却从播的时候算"
    e.tick(T0 + 16)
    assert e.idle_idx, "冷却内只播普通 idle 动画"


def test_bubble_modes():
    e = ev("quote.refresh.ok", message="fallback",
           data={"name": "茅台", "price": "1500.00", "chg": "+10.00", "pct": "+0.67%"})
    brief = mk()
    brief.feed(e, T0)
    assert brief.bubble == "茅台 +0.67%"
    detail = mk(bubble="detail")
    detail.feed(e, T0)
    assert detail.bubble.startswith("茅台 1500.00 +10.00 +0.67% · ")
    assert mk(bubble="off")._text({"bubble": {"brief": "x"}}, e, T0) == ""


def test_spin_watch():
    import math
    from pet.state import SpinWatch
    assert load()["spin_angle"] == 1800.0 and load()["spin_window"] == 3.0, "3 秒内转够 5 圈"
    assert load()["spin_cooldown"] == 7.0 and load()["spin_pause"] == 0.3

    def circle(t0, turns, dur, r=60.0, step=0.03):
        n = int(dur / step) + 1
        return [(t0 + dur * i / (n - 1), r * math.cos(2 * math.pi * turns * i / (n - 1)),
                 r * math.sin(2 * math.pi * turns * i / (n - 1))) for i in range(n)]

    def run(w, pts):
        return any(w.update(*q) for q in pts)

    w = SpinWatch(load())
    assert not run(w, circle(T0, 1, 1.0)), "1 圈不触发"
    assert not run(w, circle(T0 + 5, 4, 2.0)), "4 圈不触发"
    assert run(w, circle(T0 + 20, 5.5, 2.2)), "3 秒内转够 5 圈 → 触发"
    assert not run(w, circle(T0 + 22.5, 5.5, 2.2)), "冷却期内不重复触发"
    assert run(w, circle(T0 + 40, 5.5, 2.2)), "冷却结束后再转 → 又触发"
    assert not run(w, circle(T0 + 60, 5.5, 6.0)), "慢转（6 秒 5 圈半）攒不够，不触发"
    paused = SpinWatch(load())
    assert not run(paused, circle(T0, 4.9, 2.0) + circle(T0 + 2.6, 1.0, 0.6)), "停顿后重转不触发"
    wiggle = SpinWatch(load())
    assert not any(wiggle.update(T0 + 0.08 * i, 100 if i % 2 else -100, i * 5) for i in range(40)), "来回甩不算"
    tiny = SpinWatch(load())
    assert not run(tiny, circle(T0, 5.5, 2.2, r=5.0)), "原地小幅晃不触发"
    stale = SpinWatch(load())
    for i in range(12):                                    # 先在远处静止 1 秒，再转
        stale.update(T0 + 0.08 * i, 900.0, 900.0)
    assert run(stale, circle(T0 + 1.0, 5.5, 2.2)), "静止点不该带偏"


def test_spin_dizzy():
    # 帧优先级（react > dizzy > 状态）现在在 web 层 pet/window.py:_push 里，实时交互测试覆盖
    p = mk()
    p.feed(ev("market.state", data={"state": "CLOSED"}), T0)
    p.spin(T0 + 1)
    assert load()["dizzy"] == 6.0, "眩晕持续 6 秒（原版 autoReturn.dizzy）"
    assert p.state == "sleeping" and p.dizzy_until == T0 + 1 + 6.0, "眩晕不改逻辑状态"


def test_bubble_default_hidden():
    assert load()["bubble_show_sec"] == 4.0, "自动收起时长在 3~5s"
    p = mk(idle_to_drowsy=10_000.0, drowsy=10_000.0)      # 这个测试要跨 100 秒，别让它睡着
    p.feed(ev("quote.refresh.ok", data={"name": "茅台", "pct": "+0.30%"}), T0)
    assert p.bubble == "茅台 +0.30%" and not p.bubble_visible, "普通状态变化只更新文案，不弹"
    p.tick(T0 + 100)
    assert not p.bubble_visible
    p.show_bubble(T0 + 101)
    assert p.bubble_visible
    p.tick(T0 + 104.9)
    assert p.bubble_visible, "4 秒内不收起"
    p.tick(T0 + 105.1)
    assert not p.bubble_visible, "到点自动收起"
    p.toggle_bubble(T0 + 200)
    assert p.bubble_visible, "单击显示"
    e = mk()
    e.toggle_bubble(T0)
    assert not e.bubble_visible, "没有文案时不显示空框"
    p.toggle_bubble(T0 + 201)
    assert not p.bubble_visible, "再单击收起"


def test_bubble_pin():
    p = mk()
    p.toggle_pin(T0)
    assert p.pinned and p.bubble_visible
    p.tick(T0 + 100)
    assert p.bubble_visible, "钉住不自动收起"
    p.feed(ev("quote.refresh.ok", data={"name": "茅台", "pct": "+1.00%"}), T0 + 101)
    assert p.bubble_visible and p.bubble == "茅台 +1.00%", "钉住时状态变化保持显示并更新内容"
    p.toggle_bubble(T0 + 102)
    assert p.bubble_visible, "钉住时单击不收起"
    p.toggle_pin(T0 + 103)
    assert not p.pinned
    p.tick(T0 + 107.1)
    assert not p.bubble_visible, "取消固定后恢复自动收起"


def test_bubble_alert_autopop():
    p = mk()
    p.feed(ev("quote.threshold", level="warn", message="⚠️"), T0)
    assert p.bubble_visible and p.bubble_until == T0 + 6.0, "重要提醒自动弹一次并停留"
    p.tick(T0 + 5.9)
    assert p.bubble_visible
    p.tick(T0 + 6.1)
    assert not p.bubble_visible
    q = mk(bubble_auto_alert=False)
    q.feed(ev("quote.threshold", level="warn", message="⚠️"), T0)
    assert not q.bubble_visible, "设置项可关"
    r = mk()
    r.feed(ev("signal.flip", data={"side": "BUY", "name": "茅台", "period": "day"}), T0)
    assert r.bubble_visible, "信号也算重要提醒"
    o = mk(bubble="off")
    o.show_bubble(T0)
    o.feed(ev("quote.threshold", level="error", message="x"), T0)
    assert not o.bubble_visible, "气泡关掉时都不显示"
    d = mk()
    d.react("double", T0)
    assert d.react_until == T0 + 3.5 and not d.bubble_visible, "双击只换画面（3.5s），不弹气泡"


TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_")]


def main() -> int:
    bad = 0
    for fn in TESTS:
        try:
            fn()
            print(f"ok    {fn.__name__}")
        except AssertionError as exc:
            bad += 1
            print(f"FAIL  {fn.__name__}: {exc or 'assert'}")
    print(f"\n{len(TESTS) - bad}/{len(TESTS)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
