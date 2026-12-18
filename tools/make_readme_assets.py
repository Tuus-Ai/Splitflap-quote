# -*- coding: utf-8 -*-
"""生成 README 用的图片素材。

  assets/hero.png          封面横幅（代码墙 + 翻牌价格）
  assets/shot-*.png        各市场实拍（真实渲染，非重画）
  assets/heatmap.png       提交活跃度热力图（GitHub 风格，读真实 git log）

用法：python tools/make_readme_assets.py
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tkinter as tk
from datetime import date, timedelta
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "quote_widget.py"
OUT = ROOT / "assets"

sys.dont_write_bytecode = True

# ---- 封面模板配色（跟内容模板一致）----
BG = (8, 9, 12)
TEXT = (245, 246, 248)
MUTED = (139, 151, 166)
DIM = (92, 102, 118)
PURPLE = (167, 139, 250)
PURPLE_DARK = (109, 78, 214)

BOLD = "C:/Windows/Fonts/msyhbd.ttc"
REG = "C:/Windows/Fonts/msyh.ttc"
MONO = "C:/Windows/Fonts/consola.ttf"
MONOB = "C:/Windows/Fonts/consolab.ttf"


def F(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size)


def M(size, bold=False):
    return ImageFont.truetype(MONOB if bold else MONO, size)


def load_widget():
    spec = importlib.util.spec_from_file_location("quote_widget", str(SRC))
    m = importlib.util.module_from_spec(spec)
    sys.modules["quote_widget"] = m
    spec.loader.exec_module(m)
    return m


# ================================================================ 封面横幅
def make_hero(w):
    W, H = 1280, 560
    img = Image.new("RGB", (W, H), BG)

    # 代码墙：直接读源码真实片段
    # 只取纯 ASCII 行：Consolas 没有中文字形，中文会渲染成方框
    lines = [ln.rstrip() for ln in SRC.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.strip().startswith("#")
             and ln.strip().isascii() and 8 < len(ln.strip()) <= 72][:80]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y, i = 18, 0
    while y < H - 10:
        d.text((26, y), lines[i % len(lines)][:90], font=M(12), fill=(205, 214, 232, 62))
        y += 22
        i += 1
    layer = layer.filter(ImageFilter.GaussianBlur(0.6))
    # 右侧渐隐，给标题留干净背景
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for x in range(W):
        a = 255 if x < 420 else (0 if x > 760 else int((760 - x) / 340 * 255))
        md.line((x, 0, x, H), fill=a)
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
    img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")

    # 紫色光晕
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for k in range(3):
        r = 240 - k * 22
        gd.ellipse((250 - r, 290 - r, 250 + r, 290 + r),
                   fill=PURPLE_DARK + (120 // (k + 2),))
    img = Image.alpha_composite(img.convert("RGBA"),
                                glow.filter(ImageFilter.GaussianBlur(110))).convert("RGB")

    d = ImageDraw.Draw(img)
    # 顶部标签
    d.ellipse((780, 96, 790, 106), fill=PURPLE)
    d.text((804, 86), "WINDOWS DESKTOP WIDGET", font=M(15, True), fill=MUTED)

    # 标题
    # 标题按可用宽度自适应字号
    avail = W - 780 - 40
    size = 72
    while size > 30:
        f = F(size, True)
        if d.textlength("Splitflap-quote", font=f) <= avail:
            break
        size -= 2
    d.text((780, 130), "Splitflap-quote", font=F(size, True), fill=TEXT)
    d.text((782, 224), "把行情钉在桌面角落", font=F(27), fill=MUTED)
    d.text((782, 266), "价格像机场登机牌一样翻", font=F(27), fill=TEXT)

    # 翻牌价格（真渲染，贴到左侧）
    st = _state(w, "usIXIC")
    card = w.render(st, scale=1.0)
    # 只裁翻牌行区域
    crop = card.crop((10, 70, 372, 140))
    crop = crop.resize((int(crop.width * 1.75), int(crop.height * 1.75)), Image.LANCZOS)
    # 圆角遮罩：读起来像一张卡片，而不是硬边色块
    m = Image.new("L", crop.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, crop.width - 1, crop.height - 1),
                                        radius=14, fill=255)
    img.paste(crop, (40, 250), m)

    d.text((780, 330), "A股 / 港股 / 美股", font=F(24, True), fill=TEXT)
    d.text((780, 372), "分时 · 5日 · 日K · 周K · 月K", font=F(22), fill=MUTED)
    d.text((780, 408), "贴上边收成登机牌 · 点屏幕别处进托盘", font=F(22), fill=MUTED)

    OUT.mkdir(exist_ok=True)
    img.save(OUT / "hero.png")
    print("saved hero.png", img.size)


def _state(w, sym, period="min"):
    q = getattr(w, "_tmp_widget")
    q.symbol = sym
    q.info = w.fetch_quote(sym)
    q.period = period
    q.series, q.prec = w.fetch_minute(sym)
    q.kline, q.kline_full = [], []
    q.watch = [(sym, q.info.get("name", ""))]
    q.watch_off = 0
    q.root.update_idletasks()
    return q._build_state()


# ================================================================ 各市场实拍
def make_shots(w):
    items = [("usIXIC", "nasdaq", "纳斯达克指数 · 美股 · POINT"),
             ("sh600519", "sh", "贵州茅台 · 沪市 · CNY"),
             ("sz000001", "sz", "平安银行 · 深市 · CNY"),
             ("hk01810", "hk", "小米集团 · 港股 · HKD")]
    for sym, tag, label in items:
        st = _state(w, sym)
        card = w.render(st, scale=1.5)
        # 加一行说明在图片下方
        W, H = card.width, card.height + 56
        out = Image.new("RGB", (W, H), BG)
        out.paste(card, (0, 0), card)
        d = ImageDraw.Draw(out)
        d.text((20, card.height + 16), label, font=F(22), fill=MUTED)
        out.save(OUT / f"shot-{tag}.png")
        print("saved", f"shot-{tag}.png", out.size)


# ================================================================ 提交热力图
def _mono(size):
    """等宽字体，带回退（Linux runner 没有 Consolas）。"""
    for path in (MONO, "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def make_heatmap():
    """GitHub 风格提交热力图（读真实 git log）。

    只用 PIL + git，不依赖 tkinter / Windows 字体 —— 能在 Linux CI runner 上跑。
    标签用英文（GitHub README 的惯例）。
    """
    try:
        raw = subprocess.run(
            ["git", "-C", str(ROOT), "log", "--date=short", "--pretty=%ad"],
            capture_output=True, text=True, check=True).stdout
        days = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    except Exception:
        days = []
    counts: dict[date, int] = {}
    for ds in days:
        try:
            d0 = date.fromisoformat(ds)
            counts[d0] = counts.get(d0, 0) + 1
        except ValueError:
            pass

    today = date.today()
    start = today - timedelta(days=today.weekday() + 1 + 25 * 7)
    cell, gap = 16, 4
    weeks = 26
    left, top = 58, 40
    W = left + weeks * (cell + gap) + 20
    H = top + 7 * (cell + gap) + 46

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    fm = _mono(13)
    fb = _mono(15)
    d.text((left, 12), "Commit activity", font=fb, fill=TEXT)

    levels = [(26, 30, 38), (14, 68, 42), (26, 110, 62), (52, 160, 90), (86, 211, 128)]
    wd = ["Mon", "", "Wed", "", "Fri", "", "Sun"]
    for r in range(7):
        if wd[r]:
            d.text((14, top + r * (cell + gap) + 1), wd[r], font=fm, fill=DIM)

    cur = start
    for wk in range(weeks):
        for r in range(7):
            if cur > today:
                break
            n = counts.get(cur, 0)
            lvl = 0 if n == 0 else min(4, n)
            x = left + wk * (cell + gap)
            y = top + r * (cell + gap)
            d.rounded_rectangle((x, y, x + cell, y + cell), radius=3, fill=levels[lvl])
            cur += timedelta(days=1)

    lx, ly = W - 190, H - 26
    d.text((lx - 40, ly - 3), "Less", font=fm, fill=DIM)
    for i, c in enumerate(levels):
        d.rounded_rectangle((lx + i * 18, ly, lx + i * 18 + 14, ly + 14), radius=2, fill=c)
    d.text((lx + 5 * 18 + 4, ly - 3), "More", font=fm, fill=DIM)

    total = sum(counts.values())
    d.text((left, H - 26), f"{total} commits on {len(counts)} days",
           font=fm, fill=MUTED)

    img.save(OUT / "heatmap.png")
    print("saved heatmap.png", img.size, f"({total} commits)")


def main():
    OUT.mkdir(exist_ok=True)
    if "--heatmap-only" in sys.argv:
        # CI 用：只需要热力图（不依赖 tkinter / Windows 字体）
        make_heatmap()
        return
    w = load_widget()
    root = tk.Tk()
    root.withdraw()
    w._tmp_widget = w.QuoteWidget(root, symbol="usIXIC")
    root.update_idletasks()
    try:
        make_hero(w)
        make_shots(w)
    finally:
        root.destroy()
    make_heatmap()


if __name__ == "__main__":
    main()
