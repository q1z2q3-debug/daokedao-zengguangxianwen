# -*- coding: utf-8 -*-
"""《润泽说 道可道之增广贤文》APK 图标：纸底＋朱双圈＋墨本字「增」＋朱印「潤澤」。

按系列口径绘 5 档 ic_launcher（48/72/96/144/192）与透明前景层 432。
色：纸 #F7F4EE，朱 (163,72,54)，墨 (34,30,26)。
用法：python3 scripts/mkicon.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "dist", "apk-zengguangxianwen", "app", "src", "main", "res")
PAPER = (247, 244, 238)
ZHU = (163, 72, 54)
INK = (34, 30, 26)
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
GLYPH = "增"
FG = 432


def rounded_paper(size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * 0.18), fill=PAPER + (255,))
    return im


def draw_rings(d, size):
    c = size / 2
    for rr, w in ((size * 0.40, size * 0.025), (size * 0.365, size * 0.012)):
        d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=ZHU + (255,), width=max(1, int(w)))


def draw_glyph(im, size, ratio=0.50, dy=0.0):
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(FONT_BOLD, int(size * ratio), index=2)
    bb = d.textbbox((0, 0), GLYPH, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((size - w) / 2 - bb[0], (size - h) / 2 - bb[1] + int(size * dy)), GLYPH, font=font, fill=INK + (255,))


def draw_seal(im, size):
    d = ImageDraw.Draw(im)
    s = int(size * 0.20)
    x0, y0 = int(size * 0.66), int(size * 0.655)
    d.rounded_rectangle([x0, y0, x0 + s, y0 + s], radius=int(s * 0.06), fill=ZHU + (255,))
    font = ImageFont.truetype(FONT_REG, int(s * 0.40), index=2)
    for i, ch in enumerate("潤澤"):
        bb = d.textbbox((0, 0), ch, font=font)
        d.text((x0 + (s - (bb[2] - bb[0])) / 2 - bb[0], y0 + int(s * (0.05 + i * 0.46)) - bb[1]),
               ch, font=font, fill=PAPER + (255,))


def make_icon(size):
    im = rounded_paper(size)
    draw_rings(ImageDraw.Draw(im), size)
    draw_glyph(im, size, 0.50, -0.02)
    draw_seal(im, size)
    return im


def make_foreground(size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw_glyph(im, size, 0.44)
    draw_seal(im, size)
    return im


if __name__ == "__main__":
    for d, px in (("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96),
                  ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)):
        p = os.path.join(OUT, d)
        os.makedirs(p, exist_ok=True)
        make_icon(px).save(os.path.join(p, "ic_launcher.png"))
        make_foreground(px).save(os.path.join(p, "ic_launcher_foreground.png"))
    p = os.path.join(OUT, "mipmap-anydpi-v26")
    os.makedirs(p, exist_ok=True)
    xml = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
  <background android:drawable="@color/ic_launcher_background"/>
  <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
"""
    open(os.path.join(p, "ic_launcher.xml"), "w", encoding="utf-8").write(xml)
    p = os.path.join(OUT, "values")
    os.makedirs(p, exist_ok=True)
    open(os.path.join(p, "colors.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n  <color name="ic_launcher_background">#F7F4EE</color>\n</resources>\n')
    # 目检用大图
    make_icon(432).save(os.path.join(ROOT, "dist", "apk-zengguangxianwen", "icon-preview.png"))
    print("icons ok")
