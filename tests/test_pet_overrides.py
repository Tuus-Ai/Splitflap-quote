"""原版动画覆盖配置的加载 / 套用自测。跑：python tests/test_pet_overrides.py"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from pet import overrides
from pet.config import load


def _write(payload):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
    json.dump(payload, f, ensure_ascii=False)
    f.close()
    return f.name


def test_empty_export_changes_nothing():
    """用户桌面上那份就是空的（themes: {}）→ 什么都不改。"""
    cfg = load()
    before = json.dumps(cfg["theme"], ensure_ascii=False, sort_keys=True)
    notes = overrides.apply(cfg, _write({"clawdAnimationOverrides": 1, "version": 1, "themes": {}}))
    assert notes == [], notes
    assert json.dumps(cfg["theme"], ensure_ascii=False, sort_keys=True) == before


def test_missing_file():
    assert overrides.apply(load(), "D:/不存在的文件.json") == []


def test_apply_states_reactions_idle_timings():
    cfg = load()
    path = _write({"themes": {"clawd": {
        "states": {"working": {"file": "clawd-working-building.svg"},
                   "attention": {"files": ["clawd-heart-eyes.svg"]},
                   "roam": {"file": "clawd-mini-crabwalk.svg"}},      # 我们没有 roam → 跳过
        "reactions": {"double": {"files": ["clawd-react-double-jump.svg"], "duration": 5000}},
        "idleAnimations": {"clawd-idle-look.svg": {"file": "clawd-idle-living.svg", "duration": 9000}},
        "timings": {"autoReturn": {"dizzy": 8000, "attention": 4000}},
        "wideHitboxFiles": ["clawd-error.svg"],
    }}})
    notes = overrides.apply(cfg, path)
    th = cfg["theme"]
    assert th["frames"]["working"] == "clawd-working-building.svg"
    assert th["frames"]["success"] == "clawd-heart-eyes.svg"          # attention → success
    assert th["reactions"]["double"]["files"] == ["clawd-react-double-jump.svg"]
    assert th["reactions"]["double"]["sec"] == 5.0
    look = [a for a in th["idle_animations"] if a["file"] == "clawd-idle-living.svg"][0]
    assert look["sec"] == 9.0
    assert cfg["dizzy"] == 8.0
    assert th["wide_hitbox_files"] == ["clawd-error.svg"]
    assert any("未套用" in n for n in notes), notes                    # attention 的 autoReturn 只记不改
    assert len(notes) >= 5, notes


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
