"""桌宠右键菜单单测（不启动主程序，只借它的菜单函数 + 一个 Tk root）。
跑：python tests/test_pet_menu.py
"""

import sys
import time
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import tkinter as tk

import splitflap_quote as M
from pet import config as pet_config

METHODS = ("_build_pet_menu", "_pet_menu_at", "_pet_cmd", "_close_pet_menu", "_pet_input",
           "_pet_menu_topmost", "_poll_pet_menu",
           "_meeting_left", "_pet_meeting", "_pet_meeting_end",
           "_poll_meeting", "_on_pet_menu", "_on_pet_cfg_set")


def mk_stub():
    """一个只带桌宠菜单所需字段的假 app；settings 读写换成内存里的字典。"""
    s = types.SimpleNamespace()
    s.root = tk.Tk()
    s.root.withdraw()
    s._v_pet = tk.BooleanVar(s.root, False)          # 模块关着：菜单操作不会真去拉桌宠进程
    s._v_pet_vis = tk.BooleanVar(s.root, True)
    s._v_bubble = tk.StringVar(s.root, "brief")
    s._v_bubble_auto = tk.BooleanVar(s.root, True)
    s._v_dnd = tk.BooleanVar(s.root, False)
    s._v_meeting = tk.BooleanVar(s.root, False)
    s._v_mini = tk.BooleanVar(s.root, False)
    s._v_safe = tk.BooleanVar(s.root, False)
    s._pet_cfg = pet_config.load({"enabled": False})
    s._pet = types.SimpleNamespace(hide=lambda: None, show=lambda: None, set_input=lambda on: None,
                                   set_cfg=lambda cfg: None, set_topmost=lambda on: None)
    s._pet_start = lambda: None
    s._pet_stop = lambda: None
    s._pet_menu = None
    s._pet_menu_closed_at = 0.0
    s._menu_guard_until = 0.0
    s._meeting_until = 0.0
    s._quit = lambda: None
    s._saved = {}
    for name in METHODS:
        setattr(s, name, types.MethodType(getattr(M.QuoteWidget, name), s))
    M.load_settings = lambda: dict(s._saved)
    M.save_settings = lambda st: s._saved.update(st)
    tk.Menu.post = lambda self, x, y: None          # 只验结构，不真弹
    tk.Menu.grab_set_global = lambda self: None
    s._pet_menu_topmost = lambda: None
    return s


def dump(menu):
    """[(label, [子菜单项...])]，分隔线跳过。"""
    out = []
    try:
        last = menu.index("end")
    except tk.TclError:
        return out
    if last is None:
        return out
    for i in range(int(last) + 1):
        kind = menu.type(i)
        if kind == "cascade":
            sub = menu.nametowidget(menu.entrycget(i, "menu"))
            out.append((menu.entrycget(i, "label"), dump(sub)))
        elif kind != "separator":
            out.append(menu.entrycget(i, "label"))
    return out


def test_pet_menu_disabled():
    """pet 右键不再弹菜单：桌宠进程没有菜单回调，菜单只在主卡片「桌宠」级联里。"""
    from pet import client as pc
    import inspect
    sig = inspect.signature(pc.PetClient.__init__)
    assert "on_menu" not in sig.parameters     # 桌宠进程不再有菜单回调
    s = mk_stub()
    assert s._pet_menu_at is not None          # 方法保留但主程序不再调用
    s.root.destroy()


def test_pet_enable_forces_visible():
    """重新勾上「桌宠模块」时，强制显示桌宠、退出会议（避免旧设置把桌宠藏起来）。"""
    s = mk_stub()
    s._pet_cfg["enabled"] = False
    s._pet_cfg["visible"] = False
    s._v_pet_vis.set(False)
    s._v_meeting.set(True)
    s._pet_start = lambda: None          # 不真拉进程
    s._v_pet.set(True)
    s._on_pet_menu()
    assert s._pet_cfg["enabled"] is True
    assert s._pet_cfg["visible"] is True
    assert s._pet_cfg["meeting"] is False
    s.root.destroy()


def test_pet_menu_meeting_cascade():
    """桌宠菜单带会议模式级联：30 分钟 / 1 小时 / 2 小时；生效中显示剩余。"""
    s = mk_stub()
    items = dump(s._build_pet_menu())
    meet = [x for x in items if isinstance(x, tuple) and "会议" in x[0]]
    assert meet, f"要有会议模式级联: {items}"
    sub = meet[0][1]
    assert "隐藏 30 分钟" in sub and "隐藏 1 小时" in sub and "隐藏 2 小时" in sub, sub
    labels = [x[0] if isinstance(x, tuple) else x for x in items]
    assert "退出" not in labels and "重置位置" not in labels, f"pet 本体菜单已撤销: {labels}"
    s._pet_meeting(60)
    items2 = dump(s._build_pet_menu())
    meet2 = [x for x in items2 if isinstance(x, tuple) and "会议" in x[0]][0]
    assert "剩" in meet2[0], f"生效中显示剩余: {meet2[0]}"
    assert any("结束" in x for x in meet2[1]), f"带结束项: {meet2[1]}"
    s._pet_meeting_end()
    s.root.destroy()


def test_meeting_durations_persist_and_restore():
    """会议时长的逻辑还留着（菜单项先收起了），选中后照样落盘、到点自动恢复。"""
    s = mk_stub()
    for mins, sec in ((30, 1800), (60, 3600), (120, 7200)):
        s._pet_meeting(mins)
        assert s._v_meeting.get() and abs(s._meeting_until - time.time() - sec) < 5, mins
        assert s._saved["pet"]["meeting"] and abs(s._saved["pet"]["meeting_until"] - s._meeting_until) < 1
        assert s._meeting_left(), "要能算出剩余时间"
        s._pet_meeting_end()
        assert not s._v_meeting.get() and s._meeting_until == 0.0
        assert s._saved["pet"]["meeting"] is False
    s._pet_meeting(1)                                  # 到点自动恢复
    s._meeting_until = time.time() - 1
    s._poll_meeting()
    assert not s._v_meeting.get() and s._meeting_until == 0.0, "到点自动恢复"
    s._close_pet_menu()
    s.root.destroy()


def test_close_paths():
    s = mk_stub()
    s._pet_menu_at(120, 140)                            # m.post 不阻塞：菜单引用保持
    assert s._pet_menu is not None, "打开后菜单引用在"
    s._close_pet_menu()
    assert s._pet_menu is None and s._pet_menu_closed_at > time.time(), "关掉后短时间内不再弹"
    s._pet_menu_at(120, 140)                            # 刚关掉时再右键：只关不重开
    assert s._pet_menu is None and s._pet_menu_closed_at > time.time(), "再次右键不该重开菜单"
    s._pet_menu_closed_at = 0.0
    s._pet_menu_at(120, 140)                            # 冷却过了可以再开
    assert s._pet_menu is not None, "冷却过了可以再开"
    s._close_pet_menu()
    s.root.destroy()


def test_cfg_set_from_pet():
    s = mk_stub()
    s._v_mini.set(True)
    s._on_pet_cfg_set("mini_mode", False)               # 桌宠进程里点 mini 解锁 → 主程序同步
    assert not s._v_mini.get() and s._saved["pet"]["mini_mode"] is False
    s._close_pet_menu()
    s.root.destroy()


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
