"""造型选择单测（不建窗口）：鼠标移动时不切自动表情、mini 默认伸手 idle、事件优先。
跑：python tests/test_pet_art.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from pet.config import load
from pet.state import PetState
from pet.window import PetWindow

T0 = 1_000_000.0


def mk(**over):
    cfg = load(over)
    pet = PetState(cfg, now=T0)
    win = PetWindow(cfg, pet)
    win._ready = True
    win._char_css = [0.0, 0.0, 264.0, 170.0]
    win._hit_css = [100.0, 100.0, 96.0, 68.0]
    win._pos = [300, 300]
    win._scale = 1.5
    return cfg, pet, win


def test_moving_keeps_follow():
    _, pet, win = mk()
    pet.idle_idx = 2                              # 正在播随机 idle（look/bubble/reading）
    win._last_move_t = T0 - 0.2                   # 鼠标刚动过
    assert win._art(T0)[0] == "clawd-idle-follow.svg", "鼠标在动：打断回 follow"
    win._last_move_t = T0 - 5.0                   # 停手 5 秒 → 恢复自动表情
    assert win._art(T0)[0] != "clawd-idle-follow.svg", "停手后恢复随机 idle"


def test_mouse_moved_interrupts():
    _, pet, _ = mk()
    pet.idle_idx, pet.egg, pet.idle_next = 2, "x.svg", T0
    pet._idle_since = T0 - 55.0
    pet.mouse_moved(T0)
    assert pet.idle_idx == 0 and pet.egg == "", "移动打断随机 idle 和彩蛋"
    assert pet.idle_next > T0, "下次随机 idle 往后推"
    assert pet._idle_since == T0, "移动期间不打盹（重新计时）"


def test_mini_default_idle():
    _, pet, win = mk()
    win.mini, pet.mini = 1, True
    win._last_move_t = T0 - 5.0
    assert win._art(T0)[0] == "clawd-mini-idle.svg", "吸附态默认伸手 idle"
    pet.state, pet.busy_level = "working", 2       # 真发了任务事件
    assert win._art(T0)[0] == "clawd-mini-typing.svg", "任务事件才切 mini 表情"
    pet.busy_level = 0                             # 事件过期
    assert win._art(T0)[0] == "clawd-mini-idle.svg", "事件过期回 idle"
    pet.state, pet.busy_level = "error", 0         # 非忙碌态的提醒
    assert win._art(T0)[0] == "clawd-mini-alert.svg", "error → mini-alert"
    pet.state = "sleeping"
    assert win._art(T0)[0] == "clawd-mini-sleep.svg", "睡着 → mini-sleep"


def test_mini_peek_and_enter():
    _, pet, win = mk()
    win.mini, pet.mini = 1, True
    win._last_move_t = T0 - 5.0
    win._peek = True
    assert win._art(T0)[0] == "clawd-mini-peek.svg", "探头：招手 + 眨眼"
    win._peek = False
    win._pre_mini_pos = [300, 300]
    win._mini_anim = {"x0": 0, "y0": 0, "x1": 1, "y1": 1, "t0": T0, "dur": 0.3}
    assert win._art(T0)[0] == "clawd-mini-enter.svg", "滑向边缘 / 滑回原位时播 enter"


def test_events_beat_follow():
    _, pet, win = mk()
    win._last_move_t = T0 - 0.1                   # 鼠标在动
    pet.react("double", T0)
    assert win._art(T0 + 0.1)[0].startswith("clawd-react-double"), "点击 / 双击优先于跟随"
    pet.spin(T0)
    assert win._art(T0 + 0.1)[0] == "clawd-dizzy.svg", "转圈眩晕优先于跟随"
    pet.dizzy_until = 0.0                        # 眩晕和拖拽同时在时眩晕优先，这里单独量拖拽
    pet.dragging = True
    assert win._art(T0 + 0.1)[0] == "clawd-react-drag.svg", "拖拽优先于跟随"


def test_menu_request_survives_input_gate():
    """菜单开着时桌宠不响应点击，但右键仍要上报（主程序据此关菜单）。"""
    _, _, win = mk()
    got = []
    win.on_menu = lambda x, y: got.append((x, y))
    win._input_on = False
    win._on_press(1, 2)
    win._on_release(1, 2, False)
    win._on_menu(30, 40)
    assert got == [(45, 60)], got          # JS 给的是 CSS px，窗口里乘回设备像素
    assert not win.pet.dragging, "菜单开着时按下不该进入拖拽"


def test_hit_boxes_body_only():
    """命中只算本体：working 不带电脑、只有 wide/sleeping 放宽。"""
    from pet import config
    th = config.load()["theme"]
    assert th["hit_box_files"] == {}, "working 的电脑/代码窗命中框要去掉"
    assert th["hit_boxes"]["default"] == [-1, 5, 17, 12], "default = 身体"
    assert th["wide_hitbox_files"] == ["clawd-error.svg", "clawd-notification.svg"], "只有这两个放宽"
    assert th["sleeping_hitbox_files"] == ["clawd-sleeping.svg", "clawd-collapse-sleep.svg"]


def test_interactive_only_body_and_bubble():
    """WM_NCHITTEST：只有本体 / 可见气泡可交互，空白/外溢穿透；拖拽中全窗响应。"""
    _, pet, win = mk()
    # hit_rect = _dev(_hit_css) = 300 + 100*1.5, 300 + 100*1.5 = (450, 450, 144, 102)
    bx, by = 450 + 72, 450 + 51                       # 本体中心
    assert win._interactive_at(bx, by), "本体可交互"
    assert not win._interactive_at(305, 305), "空白角穿透"
    assert not win._interactive_at(522, 300 + 30), "头顶外溢穿透"
    pet.bubble_visible = True
    win._bubble_css = [100.0, 190.0, 220.0, 40.0]     # 气泡在下方
    assert win._interactive_at(300 + 200 * 1.5, 300 + 210 * 1.5), "气泡可交互（图钉）"
    win._drag_expanded = True
    assert win._interactive_at(305, 305), "拖拽真动了（区域放全窗）全窗响应"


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
