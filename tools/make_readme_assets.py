# -*- coding: utf-8 -*-
"""生成 README 用的图片素材（全部是真实渲染，不是重画）。

  assets/hero.png        登机牌特写（招牌元素）
  assets/card-dark.png   完整卡片 · 暗色
  assets/card-light.png  完整卡片 · 亮色
  assets/capsule.png     胶囊态（贴上边）
  assets/search.png      搜索换股
  assets/periods.png     周期 + MA
  assets/crosshair.png   十字线
  assets/tray.png        系统托盘

用法：python tools/make_readme_assets.py
"""
from __future__ import annotations

import importlib.util
import sys
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "splitflap_quote.py"
OUT = ROOT / "assets"

sys.dont_write_bytecode = True

BG = (8, 9, 12)
TEXT = (245, 246, 248)
MUTED = (139, 151, 166)
DIM = (92, 102, 118)
PURPLE = (167, 139, 250)
PURPLE_DARK = (109, 78, 214)

BOLD = "C:/Windows/Fonts/msyhbd.ttc"
REG = "C:/Windows/Fonts/msyh.ttc"
MONO = "C:/Windows/Fonts/consola.ttf"


def F(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size)


def M(size):
    return ImageFont.truetype(MONO, size)


def load_widget():
    spec = importlib.util.spec_from_file_location("splitflap_quote", str(SRC))
    m = importlib.util.module_from_spec(spec)
    sys.modules["splitflap_quote"] = m
    spec.loader.exec_module(m)
    return m


def canvas(w, h, color=BG):
    img = Image.new("RGB", (w, h), color)
    d = ImageDraw.Draw(img)
    return img, d


def code_wall(img, alpha=62):
    """左侧低透明度代码墙（内容模板封面的风格）。"""
    W, H = img.size
    lines = [ln.rstrip() for ln in SRC.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.strip().startswith("#")
             and ln.strip().isascii() and 8 < len(ln.strip()) <= 72]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y, i = 16, 0
    while y < H - 8:
        d.text((22, y), lines[i % len(lines)], font=M(12), fill=(205, 214, 232, alpha))
        y += 21
        i += 1
    layer = layer.filter(ImageFilter.GaussianBlur(0.6))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for x in range(W):
        a = 255 if x < W * 0.33 else (0 if x > W * 0.6 else int((W * 0.6 - x) / (W * 0.27) * 255))
        md.line((x, 0, x, H), fill=a)
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def glow(img, cx, cy, r=230, alpha=115):
    W, H = img.size
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for k in range(3):
        rr = r - k * 22
        gd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=PURPLE_DARK + (alpha // (k + 2),))
    return Image.alpha_composite(img.convert("RGBA"),
                                 g.filter(ImageFilter.GaussianBlur(105))).convert("RGB")


class Shot:
    def __init__(self, w):
        self.m = w
        self.root = tk.Tk()
        self.root.withdraw()
        self.q = w.QuoteWidget(self.root, symbol="sh000001")
        self.root.update_idletasks()

    def state(self, sym="sh000001", period="min", kcount=80, crosshair=None):
        w, q = self.m, self.q
        q.symbol = sym
        q.info = w.fetch_quote(sym)
        q.period = period
        q.series, q.prec = [], None
        q.kline, q.kline_full = [], []
        if period == "min":
            q.series, q.prec, q.vwap = w.fetch_minute(sym)
        elif period == "d5":
            q.series, q.prec = w.fetch_5day(sym)
        else:
            q.kline_full = w.fetch_kline(sym, period, count=300)
            q.kline = q.kline_full[-kcount:]
        q.watch = [("sh000001", "上证指数"), ("sz399001", "深证成指"),
                   ("sz399006", "创业板指")]
        q.watch_off = 0
        self.root.update_idletasks()
        st = q._build_state()
        if crosshair:
            st["crosshair"] = crosshair
        return st

    def theme(self, light):
        self.m.apply_theme(light)

    def card(self, **kw):
        return self.m.render(self.state(**kw), scale=1.5)

    def capsule(self, **kw):
        return self.m.render_shrunk(scale=1.5, state=self.state(**kw))

    def close(self):
        self.root.destroy()


# ================================================================ 各图
def hero(s):
    """登机牌特写：只有招牌元素，没有上下无关内容。"""
    tag = s.capsule()
    W, H = 1280, 520
    img, d = canvas(W, H)
    img = code_wall(img)
    img = glow(img, 300, 270)
    d = ImageDraw.Draw(img)
    # 登机牌居中偏上，放大
    k = 1.9
    big = tag.resize((int(tag.width * k), int(tag.height * k)), Image.LANCZOS)
    img.paste(big, ((W - big.width) // 2, 92), big)
    d.text((W // 2, 92 + big.height + 46), "Splitflap-quote",
           font=F(60, True), fill=TEXT, anchor="mm")
    d.text((W // 2, 92 + big.height + 104), "把行情钉在桌面角落 · 价格像机场登机牌一样翻",
           font=F(26), fill=MUTED, anchor="mm")
    img.save(OUT / "hero.png")
    print("saved hero.png", img.size)


def card(s, light, name):
    c = s.card()
    img, d = canvas(c.width + 60, c.height + 60, (226, 228, 232) if light else (30, 34, 42))
    img.paste(c, (30, 30), c)
    img.save(OUT / name)
    print("saved", name, img.size)


def capsule(s):
    tag = s.capsule()
    img, d = canvas(tag.width + 60, tag.height + 110, (30, 34, 42))
    img.paste(tag, (30, 30), tag)
    d.text((img.width // 2, tag.height + 68), "拖到屏幕上边 → 收成迷你登机牌（与展开版同宽）",
           font=F(22), fill=MUTED, anchor="mm")
    img.save(OUT / "capsule.png")
    print("saved capsule.png", img.size)


def search(s):
    """搜索换股：卡片 + 模糊下拉。"""
    c = s.card()
    W, H = c.width + 60, c.height + 60
    img, d = canvas(W, H, (30, 34, 42))
    img.paste(c, (30, 30), c)
    k = c.width / 372.0
    bx0, by0 = 30 + int(16 * k), 30 + int(46 * k)
    bx1 = 30 + int(356 * k)
    rows = [("上证指数", "sh000001"), ("深证成指", "sz399001"),
            ("创业板指", "sz399006"), ("沪深300", "sh000300")]
    rh = int(34 * k)
    bh = rh * len(rows) + int(12 * k)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle((bx0, by0, bx1, by0 + bh), radius=int(8 * k),
                         fill=(39, 39, 43, 255), outline=(70, 70, 78, 255), width=2)
    fr = ImageFont.truetype(REG, int(15 * k))
    fm = ImageFont.truetype(MONO, int(14 * k))
    for i, (nm, code) in enumerate(rows):
        ry = by0 + int(6 * k) + i * rh
        if i == 0:
            od.rounded_rectangle((bx0, ry, bx1, ry + rh), radius=int(4 * k), fill=(61, 61, 68, 255))
        od.text((bx0 + 14 * k, ry + rh / 2), nm, font=fr, fill=(232, 237, 243, 255), anchor="lm")
        od.text((bx1 - 14 * k, ry + rh / 2), code, font=fm, fill=(139, 149, 163, 255), anchor="rm")
    img.paste(ov, (0, 0), ov)
    img.save(OUT / "search.png")
    print("saved search.png", img.size)


def periods(s):
    """周期 + MA：分时卡和日K卡并排。"""
    a = s.card(period="min")
    b = s.card(period="day")
    gap = 26
    W = a.width * 2 + gap + 60
    H = a.height + 60
    img, d = canvas(W, H, (30, 34, 42))
    img.paste(a, (30, 30), a)
    img.paste(b, (30 + a.width + gap, 30), b)
    img.save(OUT / "periods.png")
    print("saved periods.png", img.size)


def crosshair(s):
    c = s.card(crosshair=(236, 300))
    img, d = canvas(c.width + 60, c.height + 60, (30, 34, 42))
    img.paste(c, (30, 30), c)
    img.save(OUT / "crosshair.png")
    print("saved crosshair.png", img.size)


def tray(s):
    """托盘示意：只留图标 + 悬浮提示。"""
    W, H = 820, 250
    img, d = canvas(W, H, (30, 34, 42))
    d.rounded_rectangle((30, 40, W - 30, 200), radius=20, fill=(39, 39, 43))
    d.text((66, 92), "系统托盘", font=F(30, True), fill=(176, 176, 183), anchor="lm")
    d.text((66, 142), "只留一个图标", font=F(24), fill=(120, 120, 128), anchor="lm")
    # 右侧：悬浮提示 + 头像
    st = s.state()
    tip = f"{st['name']} {st['price_txt']} {st['pct_txt']}"
    ft = F(23, True)
    tw = d.textlength(tip, font=ft) + 40
    av_x = W - 96
    tx = av_x - 24 - tw
    d.rounded_rectangle((tx, 88, tx + tw, 152), radius=14, fill=(24, 24, 27),
                        outline=(70, 70, 78), width=1)
    d.text((tx + tw / 2, 120), tip, font=ft, fill=(232, 237, 243), anchor="mm")
    av = s.m._get_avatar().resize((60, 60), Image.LANCZOS)
    am = Image.new("L", (60, 60), 0)
    ImageDraw.Draw(am).ellipse((0, 0, 59, 59), fill=255)
    img.paste(av, (av_x, 90), am)
    d.text((W // 2, 226), "单击 / 双击图标恢复 · 右键菜单退出", font=F(21), fill=DIM, anchor="mm")
    img.save(OUT / "tray.png")
    print("saved tray.png", img.size)


def main():
    OUT.mkdir(exist_ok=True)
    w = load_widget()
    s = Shot(w)
    try:
        s.theme(False)
        hero(s)
        card(s, False, "card-dark.png")
        capsule(s)
        search(s)
        periods(s)
        crosshair(s)
        tray(s)
        s.theme(True)
        card(s, True, "card-light.png")
    finally:
        s.theme(False)
        s.close()


if __name__ == "__main__":
    main()
