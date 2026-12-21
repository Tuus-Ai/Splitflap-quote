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
import re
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
MONOB = "C:/Windows/Fonts/consolab.ttf"


def F(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size)


def M(size, bold=False):
    return ImageFont.truetype(MONOB if bold else MONO, size)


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


# 成图封面风格：普通代码灰，关键字/字符串绿色重点
_KW_RE = re.compile(
    r'("[^"\n]*"|\'[^\'\n]*\'|#[^\n]*|'
    r'\b(?:def|class|if|elif|else|return|for|while|in|is|not|and|or|import|from|as|with|'
    r'try|except|finally|lambda|None|True|False|pass|break|continue|raise|global|nonlocal|'
    r'async|await|yield|del|assert)\b|\b\d+(?:\.\d+)?\b)')
_KW = {"def", "class", "if", "elif", "else", "return", "for", "while", "in", "is", "not",
       "and", "or", "import", "from", "as", "with", "try", "except", "finally", "lambda",
       "None", "True", "False", "pass", "break", "continue", "raise", "global", "nonlocal",
       "async", "await", "yield", "del", "assert"}

# 深/浅：默认灰 / 注释暗灰 / 绿色重点
_CODE_DARK = (150, 160, 180, 110), (88, 98, 114, 90), (70, 210, 140, 190)
_CODE_LIGHT = (108, 116, 130, 135), (150, 156, 168, 105), (26, 138, 80, 200)
KEY = (1, 2, 3)                     # 渲染层圆角外的色键，贴图时当透明处理


def code_wall(img, light=False, fade=None):
    """整张铺满代码：普通行灰、关键字/字符串绿色重点；fade 区域压低透明度保证文字可读。"""
    W, H = img.size
    c_def, c_com, c_hi = _CODE_LIGHT if light else _CODE_DARK
    lines = [ln.rstrip() for ln in SRC.read_text(encoding="utf-8").splitlines()
             if ln.strip() and ln.strip().isascii() and 8 < len(ln.strip()) <= 96]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = M(12, bold=True)
    col_w = 430
    c = 0
    x = 18
    while x < W:
        y, i = 12, c * 37
        while y < H - 8:
            pos = x
            for part in _KW_RE.split(lines[i % len(lines)]):
                if not part:
                    continue
                if part.startswith("#"):
                    col = c_com
                elif part.startswith('"') or part.startswith("'") or part in _KW \
                        or part[0].isdigit():
                    col = c_hi
                else:
                    col = c_def
                d.text((pos, y), part, font=f, fill=col)
                pos += d.textlength(part, font=f)
            y += 21
            i += 1
        c += 1
        x += col_w
    layer = layer.filter(ImageFilter.GaussianBlur(0.5))
    if fade:
        y0, y1 = fade
        m = Image.new("L", (W, H), 255)
        ImageDraw.Draw(m).rectangle((0, y0, W, y1), fill=28)
        m = m.filter(ImageFilter.GaussianBlur(20))
        layer.putalpha(ImageChops.multiply(layer.getchannel("A"), m))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def keyed_mask(im):
    """把色键 KEY 当透明的 mask（渲染图的圆角三角不再露出黑色）。"""
    rgb = im.convert("RGB")
    diff = ImageChops.difference(rgb, Image.new("RGB", im.size, KEY)).convert("L")
    return diff.point(lambda v: 0 if v < 6 else 255)


def paste_keyed(img, im, xy):
    img.paste(im, xy, keyed_mask(im))


def glow(img, cx, cy, r=230, alpha=115, color=PURPLE_DARK):
    W, H = img.size
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for k in range(3):
        rr = r - k * 22
        gd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=color + (alpha // (k + 2),))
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
def _hero_half(tag, light, W, H):
    """单主题半边：铺满代码 + 登机牌 + 标题。"""
    bg = (243, 244, 247) if light else BG
    img, _ = canvas(W, H, bg)
    ty = 92 + tag.height + 46            # 标题中心
    sy = 92 + tag.height + 104           # 副标题中心
    img = code_wall(img, light, fade=(ty - 34, sy + 28))
    if light:
        img = glow(img, W - 320, 260, r=260, alpha=60, color=(170, 150, 230))
    else:
        img = glow(img, 320, 260)
    d = ImageDraw.Draw(img)
    paste_keyed(img, tag, ((W - tag.width) // 2, 92))
    d.text((W // 2, ty), "Splitflap-quote",
           font=F(60, True), fill=(28, 30, 36) if light else TEXT, anchor="mm")
    d.text((W // 2, sy), "把行情钉在桌面角落 · 价格像机场登机牌一样翻",
           font=F(26), fill=(96, 104, 118) if light else MUTED, anchor="mm")
    return img


def hero(s):
    """登机牌特写：左半深色、右半浅色，中间一道斜线，背景铺满代码。"""
    W, H = 1280, 520
    st = s.state()                      # 同一次快照，两半价格数字一致
    s.theme(False)
    dark = _hero_half(s.m.render_shrunk(scale=1.5 * 1.9, state=st), False, W, H)
    s.theme(True)
    light = _hero_half(s.m.render_shrunk(scale=1.5 * 1.9, state=st), True, W, H)
    s.theme(False)
    # 斜线：上边 W*0.57 → 下边 W*0.43，左边深色、右边浅色
    xt, xb = int(W * 0.57), int(W * 0.43)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(0, 0), (xt, 0), (xb, H), (0, H)], fill=255)
    img = Image.composite(dark, light, mask).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).line([(xt, 0), (xb, H)], fill=(140, 144, 156, 220), width=2)
    img = Image.alpha_composite(img, ov).convert("RGB")
    img.save(OUT / "hero.png")
    print("saved hero.png", img.size)


def card(s, light, name):
    c = s.card()
    img, d = canvas(c.width + 60, c.height + 60, (226, 228, 232) if light else (30, 34, 42))
    paste_keyed(img, c, (30, 30))
    img.save(OUT / name)
    print("saved", name, img.size)


def capsule(s):
    tag = s.capsule()
    img, d = canvas(tag.width + 60, tag.height + 110, (30, 34, 42))
    paste_keyed(img, tag, (30, 30))
    d.text((img.width // 2, tag.height + 68), "拖到屏幕上边 → 收成迷你登机牌（与展开版同宽）",
           font=F(22), fill=MUTED, anchor="mm")
    img.save(OUT / "capsule.png")
    print("saved capsule.png", img.size)


def search(s):
    """搜索换股：卡片 + 模糊下拉。"""
    c = s.card()
    W, H = c.width + 60, c.height + 60
    img, d = canvas(W, H, (30, 34, 42))
    paste_keyed(img, c, (30, 30))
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
    paste_keyed(img, a, (30, 30))
    paste_keyed(img, b, (30 + a.width + gap, 30))
    img.save(OUT / "periods.png")
    print("saved periods.png", img.size)


def crosshair(s):
    c = s.card(crosshair=(236, 300))
    img, d = canvas(c.width + 60, c.height + 60, (30, 34, 42))
    paste_keyed(img, c, (30, 30))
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
