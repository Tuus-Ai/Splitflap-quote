"""把原版导出的动画覆盖配置套到桌宠 theme 上。

原版文件（应用里「导出动画覆盖」生成，桌面上 clawd-animation-overrides-*.json）：
    {"clawdAnimationOverrides": 1, "version": 1, "exportedAt": ..., "clawdVersion": ...,
     "themes": {"<themeId>": {"states": {...}, "reactions": {...}, "idleAnimations": {...},
                              "timings": {"autoReturn": {...}}, "wideHitboxFiles": [...]}}}
我们只认自己用得上的部分（原版还有 transition / 预览海报，桌宠没有对应概念）。

跑：python -m pet.overrides      # 打印找到的文件和套用了什么
"""

from __future__ import annotations

import glob
import json
import os
from pathlib import Path

# 原版状态名 → 我们的帧键
STATE_MAP = {
    "idle": "idle", "thinking": "thinking", "working": "working", "error": "error",
    "sleeping": "sleeping", "dizzy": "dizzy", "yawning": "yawn", "dozing": "drowsy",
    "collapsing": "collapse", "waking": "wake", "attention": "success",
    "notification": "approval", "juggling": "working", "sweeping": "working",
}
REACTION_MAP = {"clickLeft": "click_left", "clickRight": "click_right",
                "annoyed": "annoyed", "double": "double", "drag": "drag"}


def find_file(explicit: str = "") -> Path | None:
    """优先用配置里给的路径；否则取桌面上最新的一份导出。"""
    if explicit:
        p = Path(explicit)
        return p if p.is_file() else None
    desk = Path(os.environ.get("USERPROFILE") or Path.home()) / "Desktop"
    cands = sorted(glob.glob(str(desk / "clawd-animation-overrides-*.json")),
                   key=os.path.getmtime)
    return Path(cands[-1]) if cands else None


def _first_file(entry: dict) -> str | None:
    if isinstance(entry.get("file"), str) and entry["file"]:
        return entry["file"]
    files = entry.get("files")
    if isinstance(files, list) and files and isinstance(files[0], str):
        return files[0]
    return None


def apply(cfg: dict, path: str = "") -> list[str]:
    """把覆盖套到 cfg 上，返回改了什么（空列表 = 没东西可套）。"""
    f = find_file(path)
    if not f:
        return []
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return []
    themes = data.get("themes") if isinstance(data, dict) else None
    if not isinstance(themes, dict) or not themes:
        return []
    ov = themes.get("clawd")
    if not isinstance(ov, dict):
        ov = next(iter(themes.values()))
    if not isinstance(ov, dict):
        return []
    th = cfg.setdefault("theme", {})
    notes: list[str] = []

    for key, entry in (ov.get("states") or {}).items():
        mine = STATE_MAP.get(key)
        if not mine or not isinstance(entry, dict):
            continue
        file = _first_file(entry)
        if not file:
            continue
        if mine in (th.get("frames") or {}):
            th["frames"][mine] = file
            notes.append(f"状态 {key} → {file}")
        mini = ((th.get("mini") or {}).get("frames") or {})
        if mine in mini:
            mini[mine] = file
            notes.append(f"mini {key} → {file}")

    for key, entry in (ov.get("reactions") or {}).items():
        mine = REACTION_MAP.get(key)
        r = (th.get("reactions") or {}).get(mine) if mine else None
        if not isinstance(r, dict) or not isinstance(entry, dict):
            continue
        files = entry.get("files") if isinstance(entry.get("files"), list) else None
        if files:
            r["files"] = [x for x in files if isinstance(x, str)]
        elif isinstance(entry.get("file"), str):
            r["files"] = [entry["file"]]
        if isinstance(entry.get("duration"), (int, float)):
            r["sec"] = float(entry["duration"]) / 1000.0
        notes.append(f"反应 {key} → {r.get('files')} {r.get('sec')}s")

    for orig, entry in (ov.get("idleAnimations") or {}).items():
        if not isinstance(entry, dict):
            continue
        base = os.path.basename(str(orig))
        for a in th.get("idle_animations") or []:
            if os.path.basename(a.get("file", "")) != base:
                continue
            if isinstance(entry.get("file"), str) and entry["file"]:
                a["file"] = entry["file"]
            if isinstance(entry.get("duration"), (int, float)):
                a["sec"] = float(entry["duration"]) / 1000.0
            notes.append(f"空闲动画 {base} → {a['file']} {a['sec']}s")

    ar = (ov.get("timings") or {}).get("autoReturn") or {}
    if isinstance(ar.get("dizzy"), (int, float)):
        cfg["dizzy"] = float(ar["dizzy"]) / 1000.0
        notes.append(f"眩晕时长 → {cfg['dizzy']}s")
    # 其它状态的 autoReturn（attention/error/notification…）要改状态机才能生效，先只记不改
    other = {k: v for k, v in ar.items() if k != "dizzy" and isinstance(v, (int, float))}
    if other:
        notes.append(f"未套用（要动状态机）：autoReturn {other}")

    wide = ov.get("wideHitboxFiles")
    if isinstance(wide, list):
        th["wide_hitbox_files"] = [x for x in wide if isinstance(x, str)]
        notes.append(f"wideHitboxFiles → {len(th['wide_hitbox_files'])} 个")
    return notes


def main() -> int:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from .config import load

    cfg = load()
    path = cfg.get("anim_overrides_file", "")
    print("覆盖文件:", find_file(path) or "（没找到）")
    notes = apply(cfg, path)
    print("套用:", notes or "（文件里没有可套的覆盖）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
