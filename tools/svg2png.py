"""SVG → PNG（开发工具，不进运行时依赖；运行时只读 pet-electron/assets/clawd/*.png）。

resvg-py 是自带的 Rust 轮子，不需要 cairo / Inkscape，装到临时目录用完即可：

    python -m pip install --target build/svgtool resvg-py
    python -I tools/svg2png.py <svg 目录> <输出目录> <边长px> <裁剪 "x y w h" | none> 名字=文件.svg ...
    （个别帧加 @fit：按它自己的 viewBox 渲染，再把身体对齐到标准位置）

裁剪写的是 SVG 用户坐标（角色身体在 x 0..15、y 0..16），所有状态共用同一个裁剪框，
这样换状态时角色不会跳。-I：SVG 是外部下载的数据，不让它们进 import 路径。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build" / "svgtool"))
import resvg_py  # noqa: E402


BODY = (222, 136, 109)      # 素材身体色 #DE886D
BODY_BOX = (67.5, 126.0, 202.5, 216.0)   # 标准裁剪下身体在 288 画布里的位置（x 0..15, y 6..16）


def _fit_body(png: bytes, size: int) -> bytes:
    """个别 SVG 自带 viewBox / view-box 变换，不能套统一裁剪：按原样渲染，再等比缩放平移，
    让身体色包围盒落在标准位置，换状态时角色大小和位置不跳。"""
    import io

    import numpy as np
    from PIL import Image

    im = Image.open(io.BytesIO(png)).convert("RGBA")
    a = np.asarray(im).astype(int)
    m = (np.abs(a[..., :3] - np.array(BODY)).max(axis=2) <= 6) & (a[..., 3] > 200)
    ys, xs = np.where(m)
    k = size / 288
    bx0, by0, bx1, by1 = (v * k for v in BODY_BOX)
    sc = min((bx1 - bx0) / (xs.max() - xs.min()), (by1 - by0) / (ys.max() - ys.min()))
    im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(im, (int(bx0 - xs.min() * sc), int(by0 - ys.min() * sc)))
    buf = io.BytesIO()
    canvas.save(buf, "PNG")
    return buf.getvalue()


def main() -> int:
    src, out, size, crop_default, *pairs = sys.argv[1:]
    size, out = int(size), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for pair in pairs:
        name, _, fn = pair.partition("=")
        fit = fn.endswith("@fit")           # 按自己的 viewBox 渲染，再把身体对齐到标准位置
        if fit:
            fn = fn[:-4]
        svg = (Path(src) / fn).read_text(encoding="utf-8")
        if not fit and crop_default != "none":
            x, y, w, h = crop_default.split()
            svg, n = re.subn(r'viewBox="[^"]*"', f'viewBox="{x} {y} {w} {h}"', svg, count=1)
            if not n:
                print(f"跳过 {fn}：没有 viewBox")
                continue
        n = size * 2 if fit else size          # @fit 先放大渲染再缩回去，边缘更干净
        png = resvg_py.svg_to_bytes(svg_string=svg, width=n, height=n)
        if fit:
            png = _fit_body(png, size)
        (out / f"{name}.png").write_bytes(png)
        print(f"{name}.png  <-  {fn}{'  (fit)' if fit else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
