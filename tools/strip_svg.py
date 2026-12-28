"""把 clawd SVG 剥掉 <style>（AGPL 动画代码），只留角色几何（Anthropic 素材），供 webview 用。

我的动画在 pet/web/pet.css 里自己写。跑：python tools/strip_svg.py
"""
from __future__ import annotations

import re
from pathlib import Path

SRC = Path("_raw_clawd_svg")
OUT = Path("pet/assets/clawd")

MAP = {
    "idle": "clawd-idle-follow.svg",
    "idle_look": "clawd-idle-look.svg",
    "idle_bubble": "clawd-idle-bubble.svg",
    "idle_reading": "clawd-idle-reading.svg",
    "thinking": "clawd-working-ultrathink.svg",
    "working": "clawd-working-typing.svg",
    "editing": "clawd-designing.svg",
    "approval": "clawd-mini-alert.svg",
    "error": "clawd-error.svg",
    "success": "clawd-about-hero.svg",
    "sleeping": "clawd-sleeping.svg",
    "react": "clawd-idle-bubble.svg",
    "dizzy": "clawd-dizzy.svg",
    "mini": "clawd-mini-idle.svg",
    "drag": "clawd-react-drag.svg",
}


def strip(svg: str) -> str:
    svg = re.sub(r"<style[\s\S]*?</style>", "", svg, flags=re.I)   # 动画代码（AGPL）→ 自己写
    svg = re.sub(r"<defs>\s*</defs>", "", svg)
    svg = re.sub(r'\swidth="[^"]*"\sheight="[^"]*"', "", svg, count=1)  # 交给 CSS 排版
    return svg


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, src in MAP.items():
        svg = strip((SRC / src).read_text(encoding="utf-8"))
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        print(f"{name}.svg  <-  {src}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
