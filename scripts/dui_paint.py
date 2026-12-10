# -*- coding: utf-8 -*-
"""增广贤文「句图」：Pillow 分层作画。

一图三段：每段左右两格，左画上句、右画下句，中间一条朱线——「对」是这张图的骨。
纸张底、双细框、淡墨勾线、薄彩、朱印、题款，与宋诗全卷同一路数（浅色水墨）。
"""
import os, sys, random, math
from PIL import Image, ImageDraw, ImageFont

W, H = 1328, 1776
FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/truetype/arphic/uming.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
]
INK = (46, 44, 40)
INK2 = (92, 86, 76)
RED = (150, 52, 42)
PAPER = (247, 243, 232)
WASH = {
    "blue": (176, 196, 206), "green": (176, 196, 172), "gold": (214, 192, 146),
    "rose": (214, 172, 166), "grey": (198, 194, 184), "moon": (240, 234, 210),
    "indigo": (150, 166, 186), "clay": (206, 178, 148), "olive": (172, 176, 140),
}


def font(size):
    for p in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def paper():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img, "RGBA")
    random.seed(11)
    for _ in range(2600):
        x, y = random.randint(0, W), random.randint(0, H)
        ln = random.randint(4, 26)
        d.line([(x, y), (x + ln, y + random.randint(-1, 1))],
               fill=(210, 202, 184, random.randint(6, 16)))
    for _ in range(60):
        x, y = random.randint(0, W), random.randint(0, H)
        r = random.randint(20, 90)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(206, 196, 176, 5))
    return img, d


def frame(d):
    for off, wd in ((36, 2), (46, 1)):
        d.rectangle([off, off, W - off, H - off], outline=INK2 + (110,), width=wd)


def P(box, u, v):
    x0, y0, x1, y1 = box
    return (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)


def line(d, box, pts, col=INK, w=2, a=210):
    d.line([P(box, u, v) for u, v in pts], fill=col + (a,), width=w, joint="curve")


def poly(d, box, pts, fill=None, outline=None, w=2, a=200):
    q = [P(box, u, v) for u, v in pts]
    if fill:
        d.polygon(q, fill=fill + (a,))
    if outline:
        d.line(q + [q[0]], fill=outline + (a,), width=w, joint="curve")


def ellipse(d, box, cx, cy, rx, ry, fill=None, outline=None, w=2, a=200):
    x, y = P(box, cx, cy)
    x0, y0, x1, y1 = box
    rx = rx * (x1 - x0); ry = ry * (y1 - y0)
    bb = [x - rx, y - ry, x + rx, y + ry]
    if fill:
        d.ellipse(bb, fill=fill + (a,))
    if outline:
        d.ellipse(bb, outline=outline + (a,), width=w)


def jitter(pts, amp=0.006, seed=1):
    random.seed(seed)
    return [(u + random.uniform(-amp, amp), v + random.uniform(-amp, amp)) for u, v in pts]


# ---------------- 小景 ----------------

def cloud(d, box, seed=1):
    for i, (cx, cy, rx, ry) in enumerate([(0.34, 0.34, 0.20, 0.10), (0.50, 0.30, 0.24, 0.12),
                                         (0.66, 0.36, 0.18, 0.09)]):
        ellipse(d, box, cx, cy, rx, ry, fill=WASH["grey"], outline=INK2, w=2, a=120)


def rain(d, box, seed=7):
    cloud(d, box, seed)
    random.seed(seed)
    for _ in range(26):
        u = random.uniform(0.18, 0.82)
        v = random.uniform(0.46, 0.86)
        line(d, box, jitter([(u, v), (u - 0.03, v + 0.10)], 0.003, seed + _), col=INK2, w=1, a=150)


def goose(d, box, x, y, s=1.0):
    """一行大雁：人字两笔。"""
    line(d, box, [(x - 0.06 * s, y), (x, y + 0.035 * s)], col=INK, w=2)
    line(d, box, [(x, y + 0.035 * s), (x + 0.06 * s, y)], col=INK, w=2)


def swallow(d, box, x, y, s=1.0):
    line(d, box, [(x - 0.07 * s, y - 0.02 * s), (x, y + 0.02 * s), (x + 0.07 * s, y - 0.02 * s)], col=INK, w=2)
    line(d, box, [(x, y + 0.02 * s), (x - 0.02 * s, y + 0.06 * s)], col=INK, w=1)
    line(d, box, [(x, y + 0.02 * s), (x + 0.03 * s, y + 0.06 * s)], col=INK, w=1)


def birds_far(d, box, kind="goose", n=5, y=0.3):
    for i in range(n):
        x = 0.18 + i * 0.14
        (goose if kind == "goose" else swallow)(d, box, x, y + 0.05 * math.sin(i), 0.8)


def figure(d, box, u, v, s=1.0, hair=INK, robe=WASH["blue"], staff=False, hat=True):
    """小人：头、发、帽、袍、袖、杖；s=1 时身高约占面板高的三成。"""
    hh = 0.055 * s          # 头半径
    sh = hh * 3.2           # 肩到脚
    ellipse(d, box, u, v, hh * 0.95, hh * 1.12, fill=(246, 240, 224), outline=INK, w=2, a=235)
    # 发与帽
    x, y = P(box, u, v)
    rx = hh * 1.35 * (box[2] - box[0]); ry = hh * 1.55 * (box[3] - box[1])
    d.arc([x - rx, y - ry, x + rx, y + ry * 0.35], 185, 355, fill=hair + (235,), width=6)
    if hair[0] > 200:
        d.arc([x - rx, y - ry, x + rx, y + ry * 0.35], 185, 355, fill=(150, 146, 136, 190), width=2)
    if hat:
        poly(d, box, [(u - hh * 1.7, v - hh * 0.55), (u, v - hh * 2.1), (u + hh * 1.7, v - hh * 0.55)],
             fill=INK2, outline=INK, w=1, a=150)
    # 袍：肩宽脚窄
    poly(d, box, [(u - hh * 1.6, v + sh), (u - hh * 1.0, v + hh * 0.9),
                  (u + hh * 1.0, v + hh * 0.9), (u + hh * 1.6, v + sh)],
         fill=robe, outline=INK, w=2, a=185)
    # 袖
    line(d, box, [(u - hh * 1.5, v + hh * 1.6), (u - hh * 2.2, v + hh * 2.6)], col=INK, w=3, a=200)
    line(d, box, [(u + hh * 1.5, v + hh * 1.6), (u + hh * 2.2, v + hh * 2.4)], col=INK, w=3, a=200)
    if staff:
        line(d, box, [(u + hh * 2.6, v + sh), (u + hh * 2.2, v - hh * 2.4)], col=(120, 96, 66), w=3, a=225)


def sword(d, box):
    line(d, box, [(0.28, 0.74), (0.70, 0.30)], col=INK, w=4)
    line(d, box, [(0.24, 0.78), (0.32, 0.70)], col=INK, w=3)
    line(d, box, [(0.22, 0.66), (0.28, 0.80)], col=INK, w=2)


def bow(d, box):
    d.arc([P(box, 0.34, 0.30)[0], P(box, 0.34, 0.30)[1], P(box, 0.76, 0.86)[0], P(box, 0.76, 0.86)[1]],
          270, 90, fill=INK + (225,), width=5)
    line(d, box, [(0.55, 0.30), (0.55, 0.86)], col=INK2, w=1, a=180)
    line(d, box, [(0.34, 0.30), (0.34, 0.86)], col=INK, w=3)


def pagoda(d, box):
    """塔：四层檐，檐下有线脚，塔身一竖。"""
    for i in range(4):
        y = 0.24 + i * 0.145
        line(d, box, [(0.44, y + 0.02), (0.44, y + 0.12)], col=INK, w=2, a=200)
        line(d, box, [(0.56, y + 0.02), (0.56, y + 0.12)], col=INK, w=2, a=200)
        poly(d, box, [(0.32, y + 0.10), (0.40, y), (0.60, y), (0.68, y + 0.10)],
             fill=(224, 214, 190), outline=INK, w=2, a=190)
    line(d, box, [(0.40, 0.80), (0.40, 0.89)], col=INK, w=2, a=200)
    line(d, box, [(0.60, 0.80), (0.60, 0.89)], col=INK, w=2, a=200)
    line(d, box, [(0.33, 0.90), (0.67, 0.90)], col=INK, w=3, a=210)


def palace(d, box):
    poly(d, box, [(0.20, 0.56), (0.34, 0.40), (0.66, 0.40), (0.80, 0.56)],
         fill=WASH["gold"], outline=INK, w=2, a=120)
    for x in (0.26, 0.38, 0.50, 0.62, 0.74):
        line(d, box, [(x, 0.58), (x, 0.86)], col=INK, w=2, a=200)
    line(d, box, [(0.20, 0.86), (0.80, 0.86)], col=INK, w=3)


def teeth(d, box):
    """齿皓：笑开的口里一排牙，白得发亮。"""
    # 口形（上唇与下唇围出的弧）
    d.arc([P(box, 0.22, 0.40)[0], P(box, 0.22, 0.40)[1], P(box, 0.78, 0.82)[0], P(box, 0.78, 0.82)[1]],
          200, 340, fill=(178, 118, 108, 190), width=9)
    poly(d, box, [(0.26, 0.52), (0.74, 0.52), (0.68, 0.68), (0.32, 0.68)],
         fill=(250, 247, 238), outline=(168, 162, 150), w=1, a=230)
    # 六颗牙
    for k in range(6):
        x0 = 0.28 + k * 0.074
        d.rounded_rectangle([P(box, x0, 0.53)[0], P(box, x0, 0.53)[1],
                             P(box, x0 + 0.062, 0.665)[0], P(box, x0 + 0.062, 0.665)[1]],
                            radius=5, fill=(255, 253, 246, 240), outline=(176, 170, 158, 200), width=1)
    # 下唇：牙下面一道弧，嘴才闭上
    d.arc([P(box, 0.30, 0.40)[0], P(box, 0.30, 0.40)[1], P(box, 0.70, 0.86)[0], P(box, 0.70, 0.86)[1]],
          30, 150, fill=(186, 124, 112, 180), width=8)


def lips(d, box):
    """唇红：上下两片，中间一道缝。"""
    poly(d, box, [(0.24, 0.50), (0.36, 0.42), (0.50, 0.46), (0.64, 0.42), (0.76, 0.50),
                  (0.50, 0.55)], fill=(196, 96, 92), outline=(140, 66, 62), w=2, a=200)
    poly(d, box, [(0.24, 0.50), (0.50, 0.55), (0.76, 0.50), (0.64, 0.60),
                  (0.50, 0.63), (0.36, 0.60)], fill=(206, 116, 110), outline=(140, 66, 62), w=2, a=190)
    line(d, box, [(0.25, 0.51), (0.75, 0.51)], col=(120, 56, 52), w=2, a=210)


def profile(d, box, facing="right", hair=INK, brow=INK, seed=1):
    """侧脸：额、鼻、唇、颌一笔，发一撇。"""
    s = 1 if facing == "right" else -1
    u0 = 0.5
    pts = [(u0 - 0.10 * s, 0.72), (u0 - 0.09 * s, 0.50), (u0 - 0.06 * s, 0.38),
           (u0 + 0.01 * s, 0.34), (u0 + 0.07 * s, 0.40), (u0 + 0.10 * s, 0.46),
           (u0 + 0.07 * s, 0.50), (u0 + 0.10 * s, 0.55), (u0 + 0.06 * s, 0.60),
           (u0 + 0.02 * s, 0.66), (u0 - 0.02 * s, 0.72)]
    line(d, box, pts, col=INK, w=2, a=225)
    # 眉
    line(d, box, [(u0 + 0.02 * s, 0.44), (u0 + 0.07 * s, 0.42)], col=brow, w=2, a=230)
    # 发：覆盖上半
    poly(d, box, [(u0 - 0.12 * s, 0.38), (u0 - 0.02 * s, 0.28), (u0 + 0.06 * s, 0.36),
                  (u0 - 0.02 * s, 0.42), (u0 - 0.08 * s, 0.46)],
         fill=hair, outline=hair, w=2, a=120)


def alley(d, box):
    """窄巷：两堵墙向里收，巷底一条亮路。"""
    poly(d, box, [(0.08, 0.88), (0.34, 0.34), (0.44, 0.34), (0.38, 0.88)],
         fill=(196, 188, 168), outline=INK2, w=2, a=165)
    poly(d, box, [(0.92, 0.88), (0.66, 0.34), (0.56, 0.34), (0.62, 0.88)],
         fill=(208, 200, 182), outline=INK2, w=2, a=140)
    # 巷口一盏小灯，巷才有「陋」里的日子气
    ellipse(d, box, 0.50, 0.40, 0.012, 0.016, fill=(240, 206, 130), outline=None, a=200)
    poly(d, box, [(0.38, 0.88), (0.44, 0.34), (0.56, 0.34), (0.62, 0.88)],
         fill=(236, 230, 212), outline=None, w=1, a=120)


def road_end(d, box):
    """路尽头：一条路收到地平线的一点，人站在将尽处。"""
    line(d, box, [(0.20, 0.90), (0.48, 0.46)], col=INK2, w=2, a=170)
    line(d, box, [(0.80, 0.90), (0.52, 0.46)], col=INK2, w=2, a=170)
    line(d, box, [(0.26, 0.78), (0.74, 0.78)], col=(180, 172, 152), w=1, a=70)
    line(d, box, [(0.04, 0.46), (0.96, 0.46)], col=INK, w=2, a=190)
    figure(d, box, 0.46, 0.70, 0.85, robe=WASH["grey"], staff=True)


def waves(d, box):
    random.seed(3)
    for i in range(7):
        y = 0.34 + i * 0.075
        pts = [(0.12 + k * 0.11, y + 0.02 * math.sin(k + i)) for k in range(8)]
        line(d, box, pts, col=(96, 128, 116), w=2, a=150)
    poly(d, box, [(0.10, 0.90), (0.90, 0.90)], fill=WASH["green"], outline=None, w=1, a=60)


def petals(d, box):
    line(d, box, [(0.10, 0.34), (0.40, 0.42), (0.72, 0.30), (0.90, 0.36)], col=(112, 80, 62), w=3, a=205)
    for (u, v) in ((0.40, 0.42), (0.56, 0.36), (0.72, 0.30)):
        line(d, box, [(u, v), (u + 0.02, v - 0.10)], col=(112, 80, 62), w=2, a=200)
        for k in range(4):
            ang = k * 90 + 20
            ellipse(d, box, u + 0.012 * math.cos(math.radians(ang)), v - 0.10 + 0.012 * math.sin(math.radians(ang)),
                    0.010, 0.006, fill=(206, 116, 110), a=180)
    random.seed(9)
    for i in range(24):
        u, v = random.uniform(0.14, 0.88), random.uniform(0.44, 0.90)
        r = random.uniform(0.005, 0.011)
        d.ellipse([P(box, u, v)[0] - r * (box[2] - box[0]), P(box, u, v)[1] - r * (box[3] - box[1]) * 1.6,
                   P(box, u, v)[0] + r * (box[2] - box[0]), P(box, u, v)[1] + r * (box[3] - box[1]) * 1.6],
                  fill=(202, 112, 106, random.randint(110, 185)))


def crescent(d, box):
    """一弯新月：外弧一道、内弧一道，之间填月色。"""
    cx, cy, R, r = 0.50, 0.44, 0.26, 0.20
    pts_o = [(cx + R * math.cos(math.radians(t)), cy + R * math.sin(math.radians(t)))
             for t in range(120, 241, 6)]
    pts_i = [(cx + 0.03 + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t)))
             for t in range(240, 119, -6)]
    x0, y0, x1, y1 = box
    q = [P(box, u, v) for u, v in pts_o + pts_i]
    d.polygon(q, fill=(242, 236, 210, 225))
    d.line(q + [q[0]], fill=(170, 162, 132, 120), width=1)


def rainbow(d, box):
    cols = [(206, 140, 130), (214, 180, 130), (176, 196, 160), (150, 176, 196)]
    for i, c in enumerate(cols):
        r = 0.42 - i * 0.035
        d.arc([P(box, 0.5 - r, 0.62 - r)[0], P(box, 0.5 - r, 0.62 - r)[1],
               P(box, 0.5 + r, 0.62 + r)[0], P(box, 0.5 + r, 0.62 + r)[1]],
              200, 340, fill=c + (130,), width=9)


def boatman(d, box):
    # 水
    for i in range(4):
        line(d, box, [(0.10, 0.74 + i * 0.03), (0.90, 0.74 + i * 0.03)], col=(120, 150, 160), w=1, a=90)
    poly(d, box, [(0.28, 0.72), (0.74, 0.72), (0.68, 0.80), (0.34, 0.80)],
         fill=(104, 82, 60), outline=INK, w=2, a=200)
    line(d, box, [(0.34, 0.70), (0.36, 0.46)], col=INK, w=2)
    figure(d, box, 0.40, 0.56, 0.75, robe=WASH["grey"])
    line(d, box, [(0.47, 0.60), (0.20, 0.78)], col=INK2, w=2, a=220)


def traveler(d, box):
    line(d, box, [(0.10, 0.86), (0.90, 0.86)], col=INK2, w=2, a=170)
    line(d, box, [(0.20, 0.86), (0.20, 0.80)], col=(110, 96, 70), w=3, a=200)
    line(d, box, [(0.64, 0.86), (0.64, 0.80)], col=(110, 96, 70), w=3, a=200)
    figure(d, box, 0.44, 0.56, 1.15, robe=WASH["grey"], staff=True)


# ---------------- 二冬用的小景 ----------------

def sun(d, box, hour="rise"):
    """晨：日贴地平，长影；午：日当顶，短影。"""
    if hour == "rise":
        ellipse(d, box, 0.22, 0.74, 0.075, 0.075, fill=(226, 176, 132), outline=None, w=0)
        for k in range(9):
            ang = math.pi * (0.10 + k * 0.10)
            line(d, box, [(0.22 + 0.10 * math.cos(ang), 0.74 - 0.10 * math.sin(ang)),
                          (0.22 + 0.22 * math.cos(ang), 0.74 - 0.22 * math.sin(ang))],
                 col=(206, 168, 128), w=2, a=120)
        line(d, box, [(0.24, 0.84), (0.86, 0.84)], col=(150, 140, 120), w=2, a=90)
    else:
        ellipse(d, box, 0.50, 0.30, 0.065, 0.065, fill=(224, 194, 146), outline=None, w=0)
        for k in range(12):
            ang = math.pi * k / 6
            line(d, box, [(0.50 + 0.095 * math.cos(ang), 0.30 - 0.095 * math.sin(ang)),
                          (0.50 + 0.15 * math.cos(ang), 0.30 - 0.15 * math.sin(ang))],
                 col=(210, 180, 140), w=2, a=110)
        line(d, box, [(0.40, 0.55), (0.60, 0.55)], col=(160, 150, 128), w=2, a=80)
        line(d, box, [(0.50, 0.55), (0.50, 0.82)], col=(160, 150, 128), w=1, a=60)


def crane(d, box):
    line(d, box, [(0.38, 0.72), (0.36, 0.86)], col=INK, w=2)
    line(d, box, [(0.48, 0.72), (0.50, 0.86)], col=INK, w=2)
    line(d, box, [(0.36, 0.86), (0.32, 0.88)], col=INK, w=2)
    line(d, box, [(0.50, 0.86), (0.54, 0.88)], col=INK, w=2)
    ellipse(d, box, 0.44, 0.66, 0.10, 0.06, fill=(250, 248, 238), outline=INK, w=2, a=210)
    line(d, box, [(0.52, 0.63), (0.58, 0.50), (0.60, 0.36)], col=INK, w=3)
    ellipse(d, box, 0.61, 0.34, 0.035, 0.028, fill=(250, 248, 238), outline=INK, w=2, a=210)
    line(d, box, [(0.64, 0.34), (0.72, 0.32)], col=(206, 156, 110), w=3)
    d.ellipse([box[0] + (box[2] - box[0]) * 0.605, box[1] + (box[3] - box[1]) * 0.315,
               box[0] + (box[2] - box[0]) * 0.615, box[1] + (box[3] - box[1]) * 0.325], fill=RED + (220,))
    line(d, box, [(0.34, 0.68), (0.24, 0.74)], col=INK2, w=2, a=180)


def dragon(d, box):
    pts = []
    for i in range(41):
        t = i / 40
        pts.append((0.22 + 0.56 * t, 0.56 - 0.10 * math.sin(t * math.pi * 2.2)))
    for i in range(1, len(pts)):
        line(d, box, [pts[i - 1], pts[i]], col=(112, 146, 156), w=6, a=200)
        line(d, box, [pts[i - 1], pts[i]], col=INK, w=1, a=90)
    for k in range(7):
        t = 0.15 + k * 0.12
        x, y = 0.22 + 0.56 * t, 0.56 - 0.10 * math.sin(t * math.pi * 2.2)
        line(d, box, [(x, y - 0.02), (x - 0.02, y - 0.10)], col=(112, 146, 156), w=2, a=170)
    ellipse(d, box, 0.20, 0.56, 0.05, 0.045, fill=(112, 146, 156), outline=INK, w=2, a=210)
    line(d, box, [(0.17, 0.54), (0.10, 0.50)], col=INK, w=2)
    line(d, box, [(0.17, 0.58), (0.10, 0.63)], col=INK, w=2)
    line(d, box, [(0.22, 0.52), (0.24, 0.46)], col=(150, 52, 42), w=2)


def hoe_man(d, box):
    line(d, box, [(0.14, 0.86), (0.90, 0.86)], col=INK2, w=2, a=170)
    figure(d, box, 0.52, 0.54, 1.1, robe=WASH["green"], hat=True)
    line(d, box, [(0.44, 0.44), (0.78, 0.74)], col=(120, 96, 66), w=4)
    poly(d, box, [(0.76, 0.72), (0.86, 0.76), (0.82, 0.80), (0.74, 0.77)],
         fill=(126, 118, 104), outline=INK, w=2, a=200)


def angler(d, box):
    line(d, box, [(0.10, 0.84), (0.90, 0.84)], col=INK2, w=2, a=170)
    figure(d, box, 0.34, 0.58, 0.9, robe=WASH["grey"], hat=True)
    line(d, box, [(0.32, 0.52), (0.74, 0.30)], col=(120, 98, 70), w=3)
    line(d, box, [(0.74, 0.30), (0.72, 0.62)], col=INK2, w=1, a=190)
    ellipse(d, box, 0.72, 0.64, 0.02, 0.015, fill=None, outline=INK, w=1, a=160)


def drum(d, box):
    line(d, box, [(0.22, 0.80), (0.78, 0.80)], col=(126, 110, 88), w=3)
    poly(d, box, [(0.32, 0.40), (0.66, 0.40), (0.70, 0.62), (0.66, 0.76), (0.32, 0.76), (0.28, 0.62)],
         fill=(204, 178, 150), outline=INK, w=2, a=210)
    for k in range(4):
        line(d, box, [(0.20, 0.46 + k * 0.05), (0.14, 0.44 + k * 0.06)], col=INK2, w=1, a=110)
        line(d, box, [(0.80, 0.46 + k * 0.05), (0.87, 0.44 + k * 0.06)], col=INK2, w=1, a=110)
    line(d, box, [(0.66, 0.30), (0.74, 0.22)], col=(126, 96, 66), w=3)


def bell(d, box):
    line(d, box, [(0.50, 0.16), (0.50, 0.26)], col=(120, 110, 92), w=3)
    poly(d, box, [(0.36, 0.60), (0.40, 0.34), (0.46, 0.26), (0.54, 0.26), (0.60, 0.34), (0.64, 0.60)],
         fill=(198, 178, 136), outline=INK, w=2, a=210)
    poly(d, box, [(0.34, 0.60), (0.66, 0.60), (0.64, 0.66), (0.36, 0.66)],
         fill=(206, 188, 146), outline=INK, w=2, a=210)
    line(d, box, [(0.46, 0.34), (0.54, 0.34)], col=INK2, w=1, a=170)
    line(d, box, [(0.44, 0.46), (0.56, 0.46)], col=INK2, w=1, a=150)
    for k in range(3):
        line(d, box, [(0.50, 0.70), (0.50, 0.78)], col=INK2, w=2, a=150)


def blossom(d, box, petals_n=5, center=(206, 150, 132), leaf=True):
    cx, cy, r = 0.50, 0.52, 0.17
    for k in range(petals_n):
        ang = 2 * math.pi * k / petals_n - math.pi / 2
        ellipse(d, box, cx + r * 0.62 * math.cos(ang), cy + r * 0.62 * math.sin(ang),
                 r * 0.5, r * 0.5, fill=center, outline=INK, w=2, a=200)
    ellipse(d, box, cx, cy, r * 0.28, r * 0.28, fill=(224, 200, 140), outline=INK, w=1, a=210)
    if leaf:
        line(d, box, [(cx, cy + r), (cx, 0.86)], col=(126, 138, 108), w=3)
        ellipse(d, box, 0.36, 0.74, 0.09, 0.04, fill=(176, 196, 172), outline=None, w=0, a=180)


def chrys(d, box):
    """石菊：窄瓣两轮，外瓣张开，中心一团。"""
    cx, cy = 0.50, 0.50
    for ring, (rl, n, col) in enumerate([(0.20, 14, (206, 186, 142)), (0.13, 10, (214, 198, 150))]):
        for k in range(n):
            ang = 2 * math.pi * k / n + ring * 0.18
            px, py = cx + rl * math.cos(ang), cy + rl * math.sin(ang)
            wide = 0.022
            tx, ty = -math.sin(ang) * wide, math.cos(ang) * wide
            poly(d, box, [(cx + 0.03 * math.cos(ang) + tx * 0.4, cy + 0.03 * math.sin(ang) + ty * 0.4),
                          (px + tx, py + ty), (px - tx, py - ty)],
                 fill=col, outline=(150, 138, 108), w=1, a=220)
    ellipse(d, box, cx, cy, 0.035, 0.035, fill=(198, 176, 120), outline=INK, w=1, a=210)
    line(d, box, [(cx, cy + 0.16), (cx, 0.86)], col=(126, 138, 108), w=3)
    for side in (-1, 1):
        ellipse(d, box, cx + side * 0.13, 0.74, 0.075, 0.028, fill=(160, 176, 140), outline=None, w=0, a=190)


def butterfly(d, box, col=None):
    col = col or (198, 166, 148)
    for side in (-1, 1):
        poly(d, box, [(0.50, 0.50), (0.50 + side * 0.20, 0.36), (0.50 + side * 0.22, 0.52),
                      (0.50 + side * 0.14, 0.58)], fill=col, outline=INK, w=2, a=210)
        poly(d, box, [(0.50, 0.52), (0.50 + side * 0.14, 0.62), (0.50 + side * 0.10, 0.72),
                      (0.50 + side * 0.04, 0.62)], fill=col, outline=INK, w=2, a=200)
    line(d, box, [(0.50, 0.42), (0.50, 0.62)], col=INK, w=2)
    line(d, box, [(0.50, 0.42), (0.44, 0.32)], col=INK2, w=1)
    line(d, box, [(0.50, 0.42), (0.56, 0.32)], col=INK2, w=1)


def bee(d, box):
    ellipse(d, box, 0.50, 0.52, 0.075, 0.048, fill=(222, 198, 140), outline=INK, w=2, a=210)
    for k in range(3):
        line(d, box, [(0.455 + k * 0.045, 0.478), (0.455 + k * 0.045, 0.562)], col=INK, w=2)
    for side in (-1, 1):
        ellipse(d, box, 0.50 + side * 0.055, 0.46, 0.055, 0.028,
                 fill=(246, 244, 234), outline=INK2, w=1, a=190)
    line(d, box, [(0.425, 0.52), (0.37, 0.50)], col=INK, w=2)
    line(d, box, [(0.37, 0.50), (0.33, 0.52)], col=INK, w=1)
    for k in range(2):
        line(d, box, [(0.46 + k * 0.03, 0.56), (0.44 + k * 0.04, 0.63)], col=INK2, w=1, a=160)


def flowers(d, box):
    for k, (x, y, s, c) in enumerate([(0.30, 0.66, 0.9, (206, 150, 132)),
                                     (0.52, 0.58, 1.1, (206, 176, 130)),
                                     (0.72, 0.68, 0.85, (198, 150, 148))]):
        for j in range(5):
            ang = 2 * math.pi * j / 5 - math.pi / 2
            ellipse(d, box, x + 0.06 * s * math.cos(ang), y + 0.06 * s * math.sin(ang),
                    0.045 * s, 0.045 * s, fill=c, outline=INK, w=1, a=190)
        ellipse(d, box, x, y, 0.02, 0.02, fill=(226, 204, 146), outline=None, w=0, a=200)
        line(d, box, [(x, y + 0.05 * s), (x, 0.86)], col=(126, 138, 108), w=2, a=170)


def grass(d, box):
    line(d, box, [(0.10, 0.84), (0.90, 0.84)], col=INK2, w=1, a=140)
    random.seed(5)
    for k in range(46):
        x = 0.14 + 0.72 * random.random()
        h = 0.10 + 0.16 * random.random()
        line(d, box, [(x, 0.84), (x + (random.random() - 0.5) * 0.05, 0.84 - h)],
             col=(150, 168, 132), w=2, a=170)


def bamboo(d, box):
    line(d, box, [(0.10, 0.84), (0.90, 0.84)], col=INK2, w=1, a=140)
    for k, x in enumerate([0.34, 0.50, 0.66]):
        line(d, box, [(x, 0.84), (x, 0.20 + k * 0.04)], col=(126, 150, 116), w=5, a=210)
        for j in range(5):
            y = 0.30 + j * 0.11
            line(d, box, [(x - 0.028, y), (x + 0.028, y)], col=INK2, w=1, a=150)
        for side in (-1, 1):
            for j in range(4):
                yy = 0.26 + j * 0.14
                for (dx, dy, ln) in [(0.10, -0.045, 0.09), (0.13, 0.005, 0.07)]:
                    x1, y1 = x + side * dx, yy + dy
                    poly(d, box, [(x, yy), (x + side * (dx + ln), yy + dy - 0.012),
                                  (x + side * (dx + ln), yy + dy + 0.012), (x1, y1)],
                         fill=(168, 190, 152), outline=(130, 152, 116), w=1, a=210)


def pine(d, box):
    line(d, box, [(0.10, 0.84), (0.90, 0.84)], col=INK2, w=1, a=140)
    line(d, box, [(0.50, 0.84), (0.48, 0.44)], col=(120, 100, 74), w=5)
    for k, (y, w) in enumerate([(0.48, 0.22), (0.60, 0.30), (0.72, 0.38)]):
        pts = [(0.48 - w, y + 0.05), (0.48 - w * 0.5, y + 0.02), (0.48 - w * 0.72, y - 0.03),
               (0.48, y - 0.10), (0.48 + w * 0.72, y - 0.03), (0.48 + w * 0.5, y + 0.02),
               (0.48 + w, y + 0.05), (0.48 + w * 0.6, y + 0.08), (0.48 - w * 0.6, y + 0.08)]
        poly(d, box, pts, fill=(146, 166, 130), outline=(108, 122, 94), w=2, a=200)


# ---------------- 三江用的小景 ----------------

def tower(d, box, kind="楼"):
    line(d, box, [(0.10, 0.84), (0.90, 0.84)], col=INK2, w=1, a=140)
    if kind == "楼":
        w0 = 0.16
        for k in range(3):
            y = 0.64 - k * 0.15
            w = w0 - k * 0.025
            poly(d, box, [(0.50 - w, y), (0.50 + w, y), (0.50 + w * 0.86, y - 0.06), (0.50 - w * 0.86, y - 0.06)],
                 fill=(214, 200, 172), outline=INK, w=2, a=200)
            line(d, box, [(0.50 - w * 0.9, y - 0.06), (0.50 - w * 0.6, y - 0.12)], col=(126, 110, 88), w=2)
            line(d, box, [(0.50 + w * 0.9, y - 0.06), (0.50 + w * 0.6, y - 0.12)], col=(126, 110, 88), w=2)
        line(d, box, [(0.50, 0.24), (0.50, 0.18)], col=INK, w=2)
    else:
        poly(d, box, [(0.30, 0.72), (0.66, 0.72), (0.62, 0.40), (0.34, 0.40)],
             fill=(206, 196, 168), outline=INK, w=2, a=200)
        poly(d, box, [(0.28, 0.40), (0.68, 0.40), (0.52, 0.26)],
             fill=(160, 148, 122), outline=INK, w=2, a=200)
        line(d, box, [(0.34, 0.72), (0.34, 0.84)], col=(120, 104, 80), w=3)
        line(d, box, [(0.62, 0.72), (0.62, 0.84)], col=(120, 104, 80), w=3)


def jia(d, box):
    """玉斝：三足两耳，口方腰束。"""
    poly(d, box, [(0.40, 0.40), (0.60, 0.40), (0.56, 0.54), (0.58, 0.66), (0.42, 0.66), (0.44, 0.54)],
         fill=(198, 208, 196), outline=INK, w=2, a=215)
    poly(d, box, [(0.36, 0.36), (0.64, 0.36), (0.62, 0.41), (0.38, 0.41)],
         fill=(188, 200, 190), outline=INK, w=2, a=215)
    for side in (-1, 1):
        line(d, box, [(0.50 + side * 0.15, 0.42), (0.50 + side * 0.20, 0.36),
                      (0.50 + side * 0.14, 0.35), (0.50 + side * 0.12, 0.40)], col=INK, w=2)
    for (dx, dy) in [(-0.07, 0.0), (0.0, 0.0), (0.07, 0.0)]:
        line(d, box, [(0.50 + dx, 0.66), (0.50 + dx * 1.4, 0.78)], col=INK, w=3)
        line(d, box, [(0.50 + dx * 1.4, 0.78), (0.50 + dx * 1.7, 0.80)], col=INK, w=2)


def lamp(d, box, x=0.50, y=0.50, s=1.0, flame=True):
    poly(d, box, [(x - 0.10 * s, y + 0.10 * s), (x + 0.10 * s, y + 0.10 * s),
                  (x + 0.07 * s, y + 0.20 * s), (x - 0.07 * s, y + 0.20 * s)],
         fill=(206, 200, 186), outline=INK, w=2, a=210)
    line(d, box, [(x, y + 0.02 * s), (x, y + 0.10 * s)], col=INK, w=2)
    if flame:
        ellipse(d, box, x, y - 0.02 * s, 0.022 * s, 0.032 * s, fill=(226, 196, 138), outline=None, w=0, a=220)


def gate(d, box):
    poly(d, box, [(0.30, 0.80), (0.70, 0.80), (0.70, 0.42), (0.30, 0.42)],
         fill=(200, 190, 168), outline=INK, w=2, a=200)
    poly(d, box, [(0.42, 0.80), (0.58, 0.80), (0.58, 0.52), (0.50, 0.46), (0.42, 0.52)],
         fill=(226, 218, 196), outline=INK, w=2, a=200)
    for k in range(3):
        line(d, box, [(0.30, 0.44 + k * 0.02), (0.70, 0.44 + k * 0.02)], col=(150, 52, 42), w=1, a=120)


def bamboo_window(d, box):
    x0, y0, x1, y1 = box
    # 窗框
    frame_x0, frame_y0 = 0.16, 0.22
    frame_x1, frame_y1 = 0.86, 0.80
    d.rectangle([x0 + (x1 - x0) * frame_x0, y0 + (y1 - y0) * frame_y0,
                 x0 + (x1 - x0) * frame_x1, y0 + (y1 - y0) * frame_y1],
                outline=(140, 130, 110, 190), width=3)
    for k in range(1, 3):
        yy = frame_y0 + (frame_y1 - frame_y0) * k / 3
        d.line([(x0 + (x1 - x0) * frame_x0, y0 + (y1 - y0) * yy),
                (x0 + (x1 - x0) * frame_x1, y0 + (y1 - y0) * yy)], fill=(140, 130, 110, 170), width=2)
    for k in range(1, 4):
        xx = frame_x0 + (frame_x1 - frame_x0) * k / 4
        d.line([(x0 + (x1 - x0) * xx, y0 + (y1 - y0) * frame_y0),
                (x0 + (x1 - x0) * xx, y0 + (y1 - y0) * frame_y1)], fill=(140, 130, 110, 170), width=2)
    for k, x in enumerate([0.34, 0.50, 0.66]):
        line(d, box, [(x, 0.86), (x, 0.18)], col=(126, 150, 116), w=4, a=180)
        for side in (-1, 1):
            for j in range(4):
                yy = 0.26 + j * 0.14
                poly(d, box, [(x, yy), (x + side * 0.10, yy - 0.05), (x + side * 0.10, yy - 0.02)],
                     fill=(168, 190, 152), outline=(130, 152, 116), w=1, a=200)


def path_flowers(d, box):
    poly(d, box, [(0.06, 0.86), (0.94, 0.86), (0.82, 0.62), (0.18, 0.62)],
         fill=(228, 218, 198), outline=(180, 168, 146), w=1, a=200)
    random.seed(21)
    for k in range(16):
        x = 0.10 + 0.80 * random.random()
        y = 0.62 + 0.22 * random.random()
        for j in range(4):
            ang = 2 * math.pi * j / 4 + k
            ellipse(d, box, x + 0.022 * math.cos(ang), y + 0.018 * math.sin(ang), 0.016, 0.014,
                     fill=(214, 186, 120), outline=None, w=0, a=190)


def flag(d, box, kind="jing"):
    line(d, box, [(0.50, 0.86), (0.50, 0.18)], col=(120, 100, 74), w=3)
    if kind == "jing":
        poly(d, box, [(0.50, 0.22), (0.86, 0.28), (0.50, 0.40)], fill=(196, 172, 140), outline=INK, w=2, a=210)
        for k in range(3):
            line(d, box, [(0.56, 0.26 + k * 0.04), (0.76, 0.27 + k * 0.04)], col=(150, 52, 42), w=1, a=150)
    else:
        poly(d, box, [(0.52, 0.22), (0.86, 0.36), (0.86, 0.50), (0.52, 0.42)],
             fill=(176, 190, 186), outline=INK, w=2, a=210)
        for k in range(3):
            line(d, box, [(0.60, 0.26 + k * 0.05), (0.84, 0.34 + k * 0.05)], col=INK2, w=1, a=130)


def mountain_steep(d, box):
    poly(d, box, [(0.10, 0.86), (0.36, 0.30), (0.46, 0.44), (0.54, 0.18), (0.66, 0.46),
                  (0.78, 0.34), (0.92, 0.86)], fill=(178, 186, 168), outline=INK, w=2, a=200)
    line(d, box, [(0.54, 0.18), (0.54, 0.10)], col=INK2, w=1, a=140)
    for k in range(3):
        line(d, box, [(0.36 + k * 0.02, 0.62 + k * 0.06), (0.44 + k * 0.02, 0.58 + k * 0.06)],
             col=INK2, w=1, a=110)


def stream(d, box):
    for k, (y, a, w) in enumerate([(0.52, 200, 4), (0.62, 180, 3), (0.72, 160, 3), (0.80, 140, 2)]):
        pts = []
        for i in range(21):
            t = i / 20
            pts.append((0.06 + 0.88 * t, y + 0.03 * math.sin(t * 6.0 + k)))
        line(d, box, pts, col=(150, 174, 176), w=w, a=a)
    ellipse(d, box, 0.30, 0.50, 0.03, 0.02, fill=None, outline=INK2, w=1, a=140)
    ellipse(d, box, 0.62, 0.60, 0.02, 0.015, fill=None, outline=INK2, w=1, a=120)


def wine_house(d, box):
    poly(d, box, [(0.20, 0.80), (0.72, 0.80), (0.66, 0.46), (0.26, 0.46)],
         fill=(206, 196, 170), outline=INK, w=2, a=200)
    poly(d, box, [(0.16, 0.46), (0.76, 0.46), (0.50, 0.32)], fill=(150, 138, 114), outline=INK, w=2, a=200)
    line(d, box, [(0.30, 0.74), (0.30, 0.60)], col=INK, w=2)
    line(d, box, [(0.78, 0.42), (0.78, 0.28)], col=(120, 100, 74), w=2)
    poly(d, box, [(0.78, 0.28), (0.90, 0.30), (0.90, 0.42)], fill=(196, 172, 140), outline=INK, w=1, a=200)
    d.text((box[0] + (box[2] - box[0]) * 0.80, box[1] + (box[3] - box[1]) * 0.33), "酒", font=font(22), fill=INK2 + (200,))


def book_window(d, box):
    x0, y0, x1, y1 = box
    d.rectangle([x0 + (x1 - x0) * 0.24, y0 + (y1 - y0) * 0.24,
                 x0 + (x1 - x0) * 0.76, y0 + (y1 - y0) * 0.70], outline=(140, 130, 110, 190), width=3)
    for k in range(1, 2):
        d.line([(x0 + (x1 - x0) * 0.50, y0 + (y1 - y0) * 0.24),
                (x0 + (x1 - x0) * 0.50, y0 + (y1 - y0) * 0.70)], fill=(140, 130, 110, 170), width=2)
    d.line([(x0 + (x1 - x0) * 0.24, y0 + (y1 - y0) * 0.47),
            (x0 + (x1 - x0) * 0.76, y0 + (y1 - y0) * 0.47)], fill=(140, 130, 110, 170), width=2)
    poly(d, box, [(0.40, 0.78), (0.62, 0.78), (0.58, 0.84), (0.44, 0.84)],
         fill=(222, 212, 188), outline=INK, w=2, a=200)
    line(d, box, [(0.50, 0.78), (0.50, 0.70)], col=INK, w=1)
    ellipse(d, box, 0.50, 0.68, 0.03, 0.02, fill=(226, 196, 138), outline=None, w=0, a=220)


def coins(d, box, small=True):
    n, r = (6, 0.055) if small else (3, 0.10)
    random.seed(3)
    for k in range(n):
        x = 0.28 + (k % 3) * (0.22 if small else 0.26)
        y = 0.44 + (k // 3) * (0.22 if small else 0.24)
        ellipse(d, box, x, y, r, r * 0.62, fill=(206, 186, 140), outline=INK, w=2, a=210)
        d.rectangle([box[0] + (box[2] - box[0]) * (x - 0.012), box[1] + (box[3] - box[1]) * (y - 0.012),
                     box[0] + (box[2] - box[0]) * (x + 0.012), box[1] + (box[3] - box[1]) * (y + 0.012)],
                    fill=(247, 243, 232, 220), outline=INK)


def sheng(d, box):
    """笙：一排竹管，长短不一，下接笙斗。"""
    for k in range(6):
        x = 0.36 + k * 0.05
        h = 0.20 + (k % 3) * 0.06
        line(d, box, [(x, 0.68), (x, 0.68 - h)], col=(186, 168, 130), w=3, a=210)
        line(d, box, [(x - 0.014, 0.68 - h), (x + 0.014, 0.68 - h)], col=INK2, w=1, a=160)
    poly(d, box, [(0.34, 0.68), (0.64, 0.68), (0.60, 0.80), (0.38, 0.80)],
         fill=(206, 178, 136), outline=INK, w=2, a=210)
    line(d, box, [(0.40, 0.80), (0.38, 0.86)], col=INK2, w=2)


def sheep(d, box):
    line(d, box, [(0.10, 0.84), (0.90, 0.84)], col=INK2, w=1, a=140)
    for k, x in enumerate([0.32, 0.55]):
        body_y = 0.58 + 0.02 * k
        # 羊身：一圈羊毛鼓包
        for j in range(11):
            ang = 2 * math.pi * j / 11
            ellipse(d, box, x + 0.085 * math.cos(ang), body_y + 0.055 * math.sin(ang),
                    0.042, 0.040, fill=(242, 238, 228), outline=(196, 190, 176), w=1, a=230)
        ellipse(d, box, x, body_y, 0.075, 0.05, fill=(244, 240, 230), outline=INK, w=2, a=230)
        # 四腿
        for j in range(2):
            line(d, box, [(x - 0.05 + j * 0.10, body_y + 0.05), (x - 0.05 + j * 0.10, 0.82)], col=INK, w=2)
        # 头
        ellipse(d, box, x - 0.12, body_y - 0.03, 0.032, 0.026, fill=(214, 206, 188), outline=INK, w=2, a=230)
        line(d, box, [(x - 0.145, body_y - 0.05), (x - 0.16, body_y - 0.08)], col=INK, w=1)
    for k in range(10):
        line(d, box, [(0.14 + k * 0.08, 0.82), (0.12 + k * 0.08, 0.70)], col=(150, 168, 132), w=1, a=150)


def fish(d, box):
    for k, (y, a) in enumerate([(0.52, 200), (0.66, 170), (0.78, 150)]):
        pts = []
        for i in range(21):
            t = i / 20
            pts.append((0.06 + 0.88 * t, y + 0.02 * math.sin(t * 5.0 + k * 1.4)))
        line(d, box, pts, col=(150, 174, 176), w=2, a=a)
    ellipse(d, box, 0.46, 0.60, 0.11, 0.055, fill=(206, 196, 168), outline=INK, w=2, a=210)
    poly(d, box, [(0.57, 0.60), (0.70, 0.53), (0.70, 0.67)], fill=(206, 196, 168), outline=INK, w=2, a=200)
    d.ellipse([box[0] + (box[2] - box[0]) * 0.395, box[1] + (box[3] - box[1]) * 0.588,
               box[0] + (box[2] - box[0]) * 0.405, box[1] + (box[3] - box[1]) * 0.598], fill=INK + (220,))


# ---------------- 四支用的小景 ----------------

def tea_wine(d, box, wine=False):
    line(d, box, [(0.12, 0.82), (0.88, 0.82)], col=INK2, w=1, a=140)
    if wine:
        # 酒壶：鼓腹、短流、提梁
        ellipse(d, box, 0.47, 0.58, 0.13, 0.11, fill=(214, 198, 166), outline=INK, w=2, a=215)
        poly(d, box, [(0.40, 0.46), (0.54, 0.46), (0.52, 0.40), (0.42, 0.40)],
             fill=(206, 190, 158), outline=INK, w=2, a=210)
        line(d, box, [(0.47, 0.40), (0.47, 0.34)], col=INK, w=3)
        ellipse(d, box, 0.47, 0.33, 0.026, 0.014, fill=(206, 190, 158), outline=INK, w=2, a=210)
        line(d, box, [(0.60, 0.54), (0.72, 0.46), (0.74, 0.44)], col=INK, w=3)
        line(d, box, [(0.34, 0.54), (0.26, 0.60), (0.26, 0.70), (0.34, 0.68)], col=INK, w=3)
        for k in range(3):
            line(d, box, [(0.40, 0.55 + k * 0.04), (0.54, 0.55 + k * 0.04)], col=INK2, w=1, a=140)
    else:
        # 茶盏：敞口盏托，一盏清汤
        poly(d, box, [(0.36, 0.50), (0.58, 0.50), (0.55, 0.68), (0.39, 0.68)],
             fill=(238, 234, 220), outline=INK, w=2, a=215)
        ellipse(d, box, 0.47, 0.50, 0.11, 0.045, fill=(232, 228, 212), outline=INK, w=2, a=215)
        ellipse(d, box, 0.47, 0.50, 0.088, 0.032, fill=(196, 204, 176), outline=None, w=0, a=200)
        poly(d, box, [(0.34, 0.68), (0.60, 0.68), (0.56, 0.74), (0.38, 0.74)],
             fill=(222, 216, 200), outline=INK, w=2, a=210)
        for k in range(3):
            line(d, box, [(0.42 + k * 0.03, 0.44), (0.40 + k * 0.03, 0.30)], col=(206, 206, 198), w=1, a=80)


def lark(d, box, x=0.5, y=0.5, col=(214, 190, 132)):
    ellipse(d, box, x, y, 0.075, 0.05, fill=col, outline=INK, w=2, a=215)
    ellipse(d, box, x + 0.07, y - 0.035, 0.028, 0.022, fill=col, outline=INK, w=2, a=215)
    line(d, box, [(x + 0.095, y - 0.035), (x + 0.13, y - 0.03)], col=(190, 150, 100), w=2)
    poly(d, box, [(x - 0.06, y), (x - 0.16, y - 0.06), (x - 0.14, y + 0.01)], fill=(186, 170, 128), outline=INK, w=1, a=200)
    line(d, box, [(x, y + 0.05), (x, y + 0.10)], col=INK2, w=1, a=160)


def lotus(d, box):
    for k, (x, y, s) in enumerate([(0.36, 0.60, 1.0), (0.56, 0.52, 0.8), (0.70, 0.64, 0.7)]):
        for j in range(5):
            ang = math.pi * (j / 4) - math.pi
            tipx = x + 0.10 * s * math.cos(ang) * 1.1
            tipy = y - 0.10 * s - 0.04 * s * math.sin(abs(ang))
            poly(d, box, [(x - 0.045 * s, y), (tipx, tipy), (x + 0.045 * s, y)],
                 fill=(206, 150, 148), outline=INK, w=1, a=205)
        ellipse(d, box, x, y + 0.02, 0.03 * s, 0.014 * s, fill=(222, 200, 140), outline=None, w=0, a=200)
        line(d, box, [(x, y + 0.03), (x, 0.84)], col=(130, 150, 120), w=2)
    for k, y in enumerate([0.74, 0.80]):
        ellipse(d, box, 0.28 + k * 0.04, y, 0.10, 0.03, fill=(160, 182, 150), outline=None, w=0, a=180)


def trellis(d, box):
    for k, x in enumerate([0.30, 0.50, 0.70]):
        line(d, box, [(x, 0.84), (x, 0.30)], col=(126, 110, 84), w=3)
    for k, y in enumerate([0.38, 0.56, 0.74]):
        line(d, box, [(0.20, y), (0.80, y)], col=(126, 110, 84), w=2)
    random.seed(9)
    for k in range(26):
        x = 0.22 + 0.56 * random.random()
        y = 0.30 + 0.50 * random.random()
        for j in range(5):
            ang = 2 * math.pi * j / 5
            ellipse(d, box, x + 0.026 * math.cos(ang), y + 0.022 * math.sin(ang), 0.019, 0.017,
                     fill=(246, 242, 232), outline=(196, 190, 176), w=1, a=225)


def sword_play(d, box):
    figure(d, box, 0.34, 0.58, 1.0, robe=WASH["grey"], hat=True)
    line(d, box, [(0.48, 0.50), (0.78, 0.32)], col=(150, 158, 160), w=4)
    line(d, box, [(0.50, 0.60), (0.60, 0.50)], col=INK, w=2)
    line(d, box, [(0.48, 0.44), (0.30, 0.36)], col=INK2, w=2, a=150)


def go_board(d, box):
    poly(d, box, [(0.24, 0.60), (0.76, 0.60), (0.64, 0.78), (0.36, 0.78)],
         fill=(214, 198, 164), outline=INK, w=2, a=210)
    for k in range(6):
        u = k / 5
        line(d, box, [(0.26 + 0.48 * u, 0.61), (0.38 + 0.24 * u, 0.77)], col=INK2, w=1, a=150)
        line(d, box, [(0.26 + 0.24 * u, 0.78), (0.76 - 0.24 * u, 0.61)], col=INK2, w=1, a=130)
    for (x, y, c) in [(0.40, 0.66, INK), (0.50, 0.70, (222, 218, 206)), (0.58, 0.66, INK)]:
        ellipse(d, box, x, y, 0.016, 0.011, fill=c, outline=INK, w=1, a=220)


def ding(d, box):
    poly(d, box, [(0.34, 0.52), (0.66, 0.52), (0.62, 0.72), (0.38, 0.72)],
         fill=(176, 178, 168), outline=INK, w=2, a=215)
    line(d, box, [(0.32, 0.52), (0.68, 0.52)], col=INK, w=2)
    for side in (-1, 1):
        line(d, box, [(0.50 + side * 0.16, 0.50), (0.50 + side * 0.20, 0.42)], col=INK, w=2)
    for dx in (-0.09, 0.09):
        line(d, box, [(0.50 + dx, 0.72), (0.50 + dx * 1.2, 0.82)], col=INK, w=3)
    for k in range(3):
        line(d, box, [(0.38, 0.58 + k * 0.05), (0.62, 0.58 + k * 0.05)], col=INK2, w=1, a=140)


def stele(d, box):
    poly(d, box, [(0.40, 0.84), (0.40, 0.40), (0.44, 0.34), (0.56, 0.34), (0.60, 0.40), (0.60, 0.84)],
         fill=(204, 200, 188), outline=INK, w=2, a=215)
    poly(d, box, [(0.34, 0.84), (0.66, 0.84), (0.62, 0.78), (0.38, 0.78)],
         fill=(186, 182, 168), outline=INK, w=2, a=200)
    for k in range(4):
        line(d, box, [(0.44, 0.46 + k * 0.08), (0.56, 0.46 + k * 0.08)], col=INK2, w=1, a=170)


def ge(d, box):
    line(d, box, [(0.12, 0.82), (0.88, 0.82)], col=INK2, w=1, a=140)
    line(d, box, [(0.30, 0.80), (0.74, 0.44)], col=(140, 120, 92), w=4)
    poly(d, box, [(0.70, 0.40), (0.80, 0.30), (0.78, 0.44)], fill=(166, 168, 160), outline=INK, w=2, a=215)


def armor(d, box):
    line(d, box, [(0.14, 0.84), (0.86, 0.84)], col=INK2, w=1, a=140)
    poly(d, box, [(0.34, 0.42), (0.66, 0.42), (0.62, 0.72), (0.38, 0.72)],
         fill=(186, 190, 184), outline=INK, w=2, a=215)
    for k in range(4):
        line(d, box, [(0.36, 0.46 + k * 0.07), (0.64, 0.46 + k * 0.07)], col=INK2, w=1, a=170)
    for side in (-1, 1):
        poly(d, box, [(0.50 + side * 0.14, 0.42), (0.50 + side * 0.24, 0.46), (0.50 + side * 0.20, 0.60)],
             fill=(176, 182, 176), outline=INK, w=2, a=200)
    ellipse(d, box, 0.50, 0.38, 0.045, 0.032, fill=(206, 202, 190), outline=INK, w=2, a=215)


def bird(d, box, col=(198, 172, 150), tail="fork"):
    ellipse(d, box, 0.50, 0.52, 0.10, 0.055, fill=col, outline=INK, w=2, a=220)
    ellipse(d, box, 0.60, 0.44, 0.042, 0.034, fill=col, outline=INK, w=2, a=220)
    line(d, box, [(0.635, 0.44), (0.70, 0.43)], col=(196, 156, 104), w=2)
    d.ellipse([box[0] + (box[2] - box[0]) * 0.598, box[1] + (box[3] - box[1]) * 0.432,
               box[0] + (box[2] - box[0]) * 0.608, box[1] + (box[3] - box[1]) * 0.442], fill=INK + (230,))
    poly(d, box, [(0.46, 0.50), (0.34, 0.40), (0.45, 0.46)], fill=col, outline=INK, w=2, a=205)
    poly(d, box, [(0.54, 0.50), (0.62, 0.38), (0.57, 0.47)], fill=col, outline=INK, w=2, a=200)
    if tail == "fork":
        for side in (-1, 1):
            poly(d, box, [(0.40, 0.53), (0.24, 0.50 + side * 0.04), (0.26, 0.56 + side * 0.03)],
                 fill=col, outline=INK, w=1, a=200)
    else:
        poly(d, box, [(0.40, 0.53), (0.22, 0.47), (0.22, 0.60)], fill=col, outline=INK, w=1, a=200)


def eyes_brows(d, box, kind="green"):
    if kind == "green":
        poly(d, box, [(0.24, 0.46), (0.50, 0.36), (0.76, 0.46), (0.50, 0.60)],
             fill=(246, 244, 234), outline=INK, w=2, a=220)
        ellipse(d, box, 0.50, 0.46, 0.10, 0.065, fill=(150, 170, 140), outline=INK, w=2, a=220)
        ellipse(d, box, 0.50, 0.46, 0.035, 0.035, fill=INK, outline=INK, w=1, a=230)
        line(d, box, [(0.26, 0.34), (0.50, 0.26), (0.74, 0.34)], col=INK, w=3)
    else:
        # 白眉：一段面部，眉上一撮白毛，眼下一条闭着的线
        poly(d, box, [(0.26, 0.42), (0.74, 0.42), (0.70, 0.80), (0.30, 0.80)],
             fill=(232, 216, 196), outline=(196, 178, 156), w=1, a=190)
        line(d, box, [(0.30, 0.56), (0.44, 0.52), (0.58, 0.56)], col=INK, w=2)
        line(d, box, [(0.30, 0.66), (0.44, 0.63), (0.58, 0.66)], col=INK, w=2)
        for k in range(9):
            x = 0.36 + k * 0.04
            line(d, box, [(x, 0.47), (x - 0.02, 0.40)], col=(250, 248, 238), w=3, a=230)
        line(d, box, [(0.36, 0.45), (0.62, 0.45)], col=INK2, w=1, a=150)


# ---------------- 图版 ----------------

BANDS = {
    1: [
        ("云对雨", "雨对风", None, None),
    ]
}


def panel(d, box, draw_fn, label):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill=(249, 246, 236, 255))
    # 天光：上淡下暖，薄薄一层
    for k in range(40):
        yy = y0 + (y1 - y0) * k / 40
        a = int(10 * (1 - k / 40))
        d.line([(x0, yy), (x1, yy)], fill=(186, 200, 206, a))
    d.rectangle([x0, y1 - int((y1 - y0) * 0.22), x1, y1], fill=(226, 220, 200, 40))
    d.line([(x0 + 8, y1 - int((y1 - y0) * 0.22)), (x1 - 8, y1 - int((y1 - y0) * 0.22))],
           fill=(170, 160, 138, 60), width=1)
    d.rectangle([x0, y0, x1, y1], outline=(150, 144, 128, 80), width=1)
    hills(d, box)
    draw_fn(d, box)
    f = font(24)
    tw = d.textlength(label, font=f)
    d.text((x0 + (x1 - x0 - tw) / 2, y1 + 10), label, font=f, fill=INK2 + (230,))


def hills(d, box):
    """远山两道，极淡：给画面一个地平，也给「对」一个共同的天。"""
    for k, (base, amp, a) in enumerate([(0.80, 0.06, 34), (0.84, 0.04, 26)]):
        pts = [(0.0, 0.90)]
        for i in range(13):
            u = i / 12
            pts.append((u, base - amp * math.sin(u * 3.1 + k * 1.7) - 0.01 * k))
        pts.append((1.0, 0.90))
        poly(d, box, pts, fill=(172, 178, 164), outline=None, w=1, a=a)


def seal(d, x, y, s, txt="声律"):
    d.rectangle([x, y, x + s, y + s], fill=RED + (235,))
    f = font(int(s * 0.42))
    tw = d.textlength(txt[:1], font=f)
    d.text((x + s * 0.5 - tw / 2, y + s * 0.12), txt[:1], font=f, fill=(250, 244, 230, 240))
    if len(txt) > 1:
        d.text((x + s * 0.5 - tw / 2, y + s * 0.52), txt[1], font=f, fill=(250, 244, 230, 240))


def draw_band(d, y, left_fn, left_label, right_fn, right_label, h=380):
    xm = W // 2
    box_l = (120, y, xm - 24, y + h - 60)
    box_r = (xm + 24, y, W - 120, y + h - 60)
    panel(d, box_l, left_fn, left_label)
    panel(d, box_r, right_fn, right_label)
    # 中线：朱点一串，像对仗的中缝
    for k in range(int((h - 40) // 26)):
        d.ellipse([xm - 2, y + 20 + k * 26, xm + 2, y + 24 + k * 26], fill=RED + (110,))
    d.ellipse([xm - 7, y + h / 2 - 7, xm + 7, y + h / 2 + 7], fill=RED + (170,))


def build(no, title, yun, seg, bands, out):
    img, d = paper()
    frame(d)
    # 题头
    f1, f2, f3 = font(52), font(26), font(24)
    d.text((90, 96), title, font=f1, fill=INK + (240,))
    d.text((92, 168), f"{yun} · 六则一课　清 · 佚名《增广贤文》", font=f2, fill=INK2 + (235,))
    d.text((W - 210, 104), f"{no:03d}", font=font(64), fill=(170, 160, 140, 200))
    seal(d, W - 150, 196, 66, "文")
    y = 300
    for (lf, ll, rf, rl) in bands:
        draw_band(d, y, lf, ll, rf, rl)
        y += 400
    # 题款
    d.line([(120, 1596), (W - 120, 1596)], fill=(190, 182, 162, 160), width=1)
    d.text((120, 1616), "润泽说 道可道之增广贤文", font=f2, fill=INK2 + (235,))
    d.text((120, 1652), "六则一课；左为上句，右为下句，中缝即「接」。", font=f3, fill=(140, 132, 116, 220))
    cn = "〇一二三四五六七八九"
    lab = "".join(cn[int(c)] for c in f"{no:03d}")
    d.text((W - 260, 1652), f"第{lab}课", font=f3, fill=INK2 + (220,))
    img.save(out)


def pair_walk(d, box, coming=True):
    """来对往：一道门。左图一人进门（来），右图一人出门（往）。"""
    line(d, box, [(0.12, 0.84), (0.88, 0.84)], col=INK2, w=1, a=140)
    poly(d, box, [(0.44, 0.80), (0.44, 0.30), (0.56, 0.30), (0.56, 0.80)], fill=None, outline=INK, w=3, a=200)
    line(d, box, [(0.44, 0.30), (0.56, 0.30)], col=INK, w=2)
    if coming:
        figure(d, box, 0.34, 0.58, 1.0, robe=WASH["blue"])
        line(d, box, [(0.20, 0.42), (0.30, 0.42)], col=(150, 52, 42), w=2, a=180)
        poly(d, box, [(0.32, 0.42), (0.27, 0.385), (0.27, 0.455)], fill=(150, 52, 42), outline=None, w=0, a=180)
    else:
        figure(d, box, 0.66, 0.58, 1.0, robe=WASH["grey"])
        line(d, box, [(0.70, 0.42), (0.82, 0.42)], col=(150, 52, 42), w=2, a=180)
        poly(d, box, [(0.84, 0.42), (0.79, 0.385), (0.79, 0.455)], fill=(150, 52, 42), outline=None, w=0, a=180)


def dense_sparse(d, box, dense=True):
    """密对稀：左图一丛挤着的竹（密），右图三株疏疏的草（稀）。"""
    line(d, box, [(0.12, 0.84), (0.88, 0.84)], col=INK2, w=1, a=140)
    if dense:
        for k in range(15):
            x = 0.22 + k * 0.034
            line(d, box, [(x, 0.82), (x + 0.02, 0.30 + 0.05 * (k % 3))], col=(96, 116, 96), w=3)
            line(d, box, [(x, 0.54), (x + 0.07, 0.48)], col=(96, 116, 96), w=2)
    else:
        for k, x in enumerate([0.30, 0.50, 0.70]):
            for j in range(3):
                ang = -1.2 + 0.4 * j
                line(d, box, [(x, 0.82), (x + 0.14 * math.cos(ang), 0.82 + 0.14 * math.sin(ang))],
                     col=(96, 116, 96), w=2, a=190)


def coral(d, box):
    """珊瑚：海里分叉的红枝。"""
    line(d, box, [(0.14, 0.82), (0.86, 0.82)], col=INK2, w=1, a=120)
    base = (0.50, 0.80)
    for dx, dy, lvl in [(0, 0.0, 0), (-0.10, -0.16, 1), (0.10, -0.16, 1), (-0.20, -0.30, 2),
                        (0.02, -0.34, 2), (0.22, -0.30, 2), (-0.14, -0.44, 3), (0.14, -0.46, 3)]:
        line(d, box, [(base[0] + dx * 0.6, base[1] + dy * 0.6), (base[0] + dx, base[1] + dy)],
             col=(178, 108, 98), w=4 - min(lvl, 2), a=205)
    for dx, dy in [(-0.14, -0.52), (0.14, -0.54), (0.02, -0.42), (-0.22, -0.38), (0.24, -0.38)]:
        ellipse(d, box, base[0] + dx, base[1] + dy, 0.018, 0.026, fill=(190, 120, 110), outline=None, w=0, a=200)


def tortoise_shell(d, box):
    """玳瑁：一片带斑的龟甲。"""
    ellipse(d, box, 0.50, 0.56, 0.22, 0.15, fill=(176, 138, 92), outline=INK, w=2, a=215)
    ellipse(d, box, 0.50, 0.56, 0.17, 0.11, fill=(206, 172, 124), outline=INK2, w=1, a=200)
    random.seed(11)
    for k in range(14):
        u = 0.50 + random.uniform(-0.15, 0.15)
        v = 0.56 + random.uniform(-0.09, 0.09)
        ellipse(d, box, u, v, random.uniform(0.010, 0.022), random.uniform(0.008, 0.016),
                 fill=(126, 88, 60), outline=None, w=0, a=int(random.uniform(150, 210)))
    for side in (-1, 1):
        ellipse(d, box, 0.50 + side * 0.24, 0.76, 0.035, 0.022, fill=(186, 150, 104), outline=INK, w=2, a=205)


def willow(d, box):
    """柳依依：垂下来的柳条。"""
    line(d, box, [(0.50, 0.86), (0.50, 0.26)], col=(126, 104, 78), w=4)
    for k in range(7):
        ang = (k - 3) * 0.34
        pts = []
        for i in range(12):
            t = i / 11
            pts.append((0.50 + math.sin(ang) * t * 0.30 + 0.03 * math.sin(t * 5 + k),
                        0.26 + t * 0.56))
        line(d, box, pts, col=(112, 132, 100), w=2, a=180)
    for k in range(16):
        u = 0.26 + random.uniform(0, 0.48)
        v = 0.44 + random.uniform(0, 0.40)
        ellipse(d, box, u, v, 0.008, 0.014, fill=(136, 152, 114), outline=None, w=0, a=190)


def tiger_tally(d, box):
    """虎节：一枚虎形的符节。"""
    poly(d, box, [(0.34, 0.42), (0.62, 0.38), (0.66, 0.52), (0.60, 0.62), (0.38, 0.62), (0.32, 0.52)],
         fill=(196, 178, 140), outline=INK, w=2, a=215)
    ellipse(d, box, 0.62, 0.44, 0.026, 0.020, fill=INK2, outline=INK, w=1, a=210)
    poly(d, box, [(0.32, 0.44), (0.24, 0.40), (0.26, 0.50)], fill=(196, 178, 140), outline=INK, w=2, a=200)
    for k in range(3):
        line(d, box, [(0.36, 0.58 + k * 0.01), (0.30, 0.70 + k * 0.03)], col=INK2, w=2, a=150)
    line(d, box, [(0.50, 0.40), (0.50, 0.30)], col=(150, 52, 42), w=3)
    ellipse(d, box, 0.50, 0.28, 0.025, 0.016, fill=(150, 52, 42), outline=None, w=0, a=200)


def catkin(d, box):
    """杨花：一树飞絮。"""
    line(d, box, [(0.46, 0.86), (0.52, 0.36)], col=(126, 104, 78), w=3)
    for k in range(4):
        line(d, box, [(0.52, 0.44), (0.52 - 0.14 + k * 0.09, 0.34)], col=(126, 104, 78), w=2, a=180)
    random.seed(5)
    for k in range(34):
        u, v = random.uniform(0.16, 0.88), random.uniform(0.20, 0.62)
        r = random.uniform(0.010, 0.018)
        ellipse(d, box, u, v, r, r * 0.8, fill=(250, 248, 240), outline=(206, 202, 190), w=1, a=225)


def laurel(d, box):
    """桂叶：厚而硬的椭圆叶。"""
    line(d, box, [(0.50, 0.86), (0.52, 0.28)], col=(120, 104, 80), w=3)
    for k in range(8):
        side = -1 if k % 2 else 1
        y = 0.34 + k * 0.06
        ellipse(d, box, 0.52 + side * 0.14, y + 0.02, 0.085, 0.030, fill=(146, 152, 116),
                 outline=INK, w=1, a=210)
        line(d, box, [(0.52 + side * 0.06, y), (0.52 + side * 0.22, y + 0.03)], col=INK2, w=1, a=130)


def green_window(d, box):
    """绿窗：一扇绿纱窗，看得见外面一点树。"""
    poly(d, box, [(0.26, 0.24), (0.74, 0.24), (0.74, 0.78), (0.26, 0.78)], fill=(206, 216, 196), outline=INK, w=3, a=215)
    for k in range(5):
        x = 0.26 + k * 0.12
        line(d, box, [(x, 0.24), (x, 0.78)], col=(120, 96, 76), w=2, a=190)
    for k in range(5):
        y = 0.24 + k * 0.135
        line(d, box, [(0.26, y), (0.74, y)], col=(120, 96, 76), w=2, a=190)
    line(d, box, [(0.22, 0.80), (0.78, 0.80)], col=(120, 96, 76), w=3)


def red_door(d, box):
    """朱户：两扇朱红大门，一对铜环。"""
    line(d, box, [(0.10, 0.86), (0.90, 0.86)], col=INK2, w=1, a=140)
    poly(d, box, [(0.28, 0.22), (0.72, 0.22), (0.72, 0.86), (0.28, 0.86)], fill=(160, 74, 62), outline=INK, w=3, a=220)
    line(d, box, [(0.50, 0.22), (0.50, 0.86)], col=(96, 44, 38), w=3, a=220)
    for side in (-1, 1):
        ellipse(d, box, 0.50 + side * 0.075, 0.56, 0.022, 0.022, fill=None, outline=(196, 160, 96), w=3, a=220)
        line(d, box, [(0.50 + side * 0.075, 0.58), (0.50 + side * 0.075, 0.66)], col=(196, 160, 96), w=3)
    poly(d, box, [(0.24, 0.22), (0.76, 0.22), (0.76, 0.18), (0.24, 0.18)], fill=(96, 78, 60), outline=INK, w=2, a=210)


def horse(d, box, dark=False):
    """一匹马，侧身：躯干、斜颈、头、四腿、尾。"""
    col = (118, 108, 104) if dark else (176, 148, 116)
    dark2 = (96, 86, 84) if dark else (146, 120, 92)
    ellipse(d, box, 0.46, 0.50, 0.135, 0.052, fill=col, outline=INK, w=2, a=215)
    poly(d, box, [(0.56, 0.48), (0.64, 0.30), (0.68, 0.30), (0.61, 0.51)],
         fill=col, outline=INK, w=2, a=212)
    poly(d, box, [(0.64, 0.30), (0.72, 0.26), (0.74, 0.30), (0.68, 0.34)],
         fill=col, outline=INK, w=2, a=212)
    line(d, box, [(0.73, 0.285), (0.76, 0.275)], col=INK, w=2, a=170)
    line(d, box, [(0.685, 0.285), (0.688, 0.255)], col=INK, w=2, a=180)
    for dx in (-0.085, -0.035, 0.045, 0.10):
        line(d, box, [(0.46 + dx, 0.545), (0.46 + dx + 0.010, 0.66)], col=INK, w=3, a=205)
        line(d, box, [(0.46 + dx + 0.010, 0.66), (0.46 + dx - 0.004, 0.78)], col=INK, w=3, a=205)
        line(d, box, [(0.46 + dx - 0.016, 0.78), (0.46 + dx + 0.008, 0.78)], col=INK, w=3, a=190)
    pts = [(0.33, 0.47), (0.27, 0.55), (0.24, 0.66), (0.26, 0.74)]
    line(d, box, pts, col=dark2, w=3, a=200)
    line(d, box, [(0.62, 0.335), (0.66, 0.40)], col=dark2, w=2, a=170)


def cart(d, box, fragrant=False):
    """香车：一辆带篷的车。"""
    poly(d, box, [(0.26, 0.52), (0.72, 0.52), (0.72, 0.72), (0.26, 0.72)], fill=(176, 152, 116), outline=INK, w=2, a=215)
    poly(d, box, [(0.30, 0.52), (0.68, 0.52), (0.60, 0.34), (0.38, 0.34)], fill=(206, 186, 150), outline=INK, w=2, a=205)
    for k in range(3):
        line(d, box, [(0.36 + k * 0.10, 0.34), (0.34 + k * 0.10, 0.52)], col=INK2, w=1, a=150)
    for cx in (0.36, 0.64):
        ellipse(d, box, cx, 0.78, 0.06, 0.06, fill=(214, 204, 184), outline=INK, w=3, a=215)
        for j in range(4):
            ang = j * math.pi / 4
            line(d, box, [(cx - 0.05 * math.cos(ang), 0.78 - 0.05 * math.sin(ang)),
                          (cx + 0.05 * math.cos(ang), 0.78 + 0.05 * math.sin(ang))], col=INK2, w=1, a=160)
    if fragrant:
        for k in range(4):
            line(d, box, [(0.40 + k * 0.06, 0.30), (0.38 + k * 0.06, 0.20)], col=(198, 176, 150), w=1, a=110)


def short_robe(d, box):
    """短褐：一件短打粗衣（粗麻、短摆、束腰）。"""
    poly(d, box, [(0.40, 0.26), (0.60, 0.26), (0.66, 0.60), (0.34, 0.60)],
         fill=(184, 174, 152), outline=INK, w=2, a=220)
    poly(d, box, [(0.40, 0.26), (0.50, 0.40), (0.60, 0.26)], fill=(214, 206, 186), outline=INK, w=2, a=210)
    for side in (-1, 1):
        poly(d, box, [(0.50 + side * 0.10, 0.28), (0.50 + side * 0.22, 0.34), (0.50 + side * 0.20, 0.44),
                      (0.50 + side * 0.10, 0.40)], fill=(176, 166, 146), outline=INK, w=2, a=205)
    line(d, box, [(0.34, 0.50), (0.66, 0.50)], col=(120, 104, 84), w=4, a=200)
    for k in range(2):
        line(d, box, [(0.37, 0.55 + k * 0.03), (0.63, 0.55 + k * 0.03)], col=INK2, w=1, a=110)


def long_robe(d, box):
    """华裾：一件曳地长袍，宽袖、束腰、下摆铺开。"""
    poly(d, box, [(0.42, 0.22), (0.58, 0.22), (0.62, 0.46), (0.74, 0.86), (0.26, 0.86), (0.38, 0.46)],
         fill=(150, 168, 176), outline=INK, w=2, a=220)
    poly(d, box, [(0.42, 0.22), (0.50, 0.36), (0.58, 0.22)], fill=(212, 216, 206), outline=INK, w=2, a=195)
    for side in (-1, 1):
        poly(d, box, [(0.50 + side * 0.08, 0.24), (0.50 + side * 0.26, 0.40), (0.50 + side * 0.24, 0.54),
                      (0.50 + side * 0.10, 0.42)], fill=(138, 156, 166), outline=INK, w=2, a=205)
    line(d, box, [(0.36, 0.44), (0.64, 0.44)], col=(96, 112, 120), w=4, a=200)
    line(d, box, [(0.46, 0.44), (0.42, 0.86)], col=INK2, w=1, a=130)
    line(d, box, [(0.54, 0.44), (0.58, 0.86)], col=INK2, w=1, a=130)
    line(d, box, [(0.26, 0.86), (0.74, 0.86)], col=INK, w=2, a=200)


def fading_flower(d, box):
    """花残：一朵剩几瓣的花，地上落了花瓣，无蝶。"""
    line(d, box, [(0.50, 0.82), (0.50, 0.56)], col=(126, 108, 84), w=2)
    line(d, box, [(0.50, 0.66), (0.62, 0.60)], col=(126, 108, 84), w=2, a=160)
    for k in range(3):
        ang = math.pi * (k / 2) - math.pi
        poly(d, box, [(0.50, 0.56), (0.50 + 0.13 * math.cos(ang), 0.56 - 0.06 - 0.02 * math.sin(abs(ang))),
                      (0.50 + 0.15 * math.cos(ang), 0.58)], fill=(172, 148, 140), outline=INK, w=2, a=200)
    ellipse(d, box, 0.50, 0.55, 0.028, 0.018, fill=(190, 176, 140), outline=None, w=0, a=180)
    random.seed(4)
    for k in range(5):
        u, v = 0.30 + random.uniform(0, 0.40), 0.76 + random.uniform(0, 0.06)
        ellipse(d, box, u, v, 0.020, 0.010, fill=(176, 150, 142), outline=(150, 126, 118), w=1, a=190)


def weed_fish(d, box):
    """藻密：水草密处藏着鱼。"""
    line(d, box, [(0.08, 0.50), (0.92, 0.50)], col=(140, 164, 164), w=1, a=110)
    random.seed(6)
    for k in range(16):
        x = 0.14 + k * 0.048
        h = 0.20 + random.uniform(0, 0.12)
        pts = [(x, 0.80), (x + 0.02, 0.80 - h * 0.5), (x - 0.01, 0.80 - h)]
        line(d, box, pts, col=(118, 140, 112), w=2, a=185)
    ellipse(d, box, 0.48, 0.62, 0.075, 0.032, fill=(196, 178, 146), outline=INK, w=2, a=215)
    poly(d, box, [(0.55, 0.62), (0.64, 0.56), (0.64, 0.68)], fill=(186, 168, 136), outline=INK, w=2, a=200)
    ellipse(d, box, 0.44, 0.615, 0.010, 0.010, fill=INK, outline=None, w=0, a=220)


def curled_lotus(d, box):
    """小荷：一叶卷着，一叶舒开。"""
    for k, y in enumerate([0.56, 0.66, 0.74]):
        line(d, box, [(0.08, y), (0.92, y + 0.008)], col=(130, 154, 152), w=1, a=100)
    # 舒：平展的一叶
    ellipse(d, box, 0.34, 0.62, 0.11, 0.032, fill=(160, 184, 152), outline=INK, w=2, a=215)
    line(d, box, [(0.34, 0.62), (0.34, 0.70)], col=(130, 152, 126), w=2)
    # 卷：卷成筒的一叶
    poly(d, box, [(0.62, 0.62), (0.68, 0.52), (0.74, 0.58), (0.72, 0.68), (0.64, 0.70)],
         fill=(176, 196, 162), outline=INK, w=2, a=215)
    line(d, box, [(0.68, 0.52), (0.66, 0.62)], col=(130, 152, 126), w=1, a=170)
    line(d, box, [(0.70, 0.62), (0.70, 0.72)], col=(130, 152, 126), w=2)


def qilin(d, box):
    """麟：独角、鳞身、瑞兽。"""
    ellipse(d, box, 0.46, 0.56, 0.17, 0.080, fill=(214, 198, 168), outline=INK, w=2, a=215)
    poly(d, box, [(0.62, 0.50), (0.70, 0.34), (0.74, 0.36), (0.68, 0.54)], fill=(214, 198, 168), outline=INK, w=2, a=210)
    line(d, box, [(0.70, 0.34), (0.72, 0.26)], col=(196, 176, 120), w=3)
    for k in range(4):
        line(d, box, [(0.36 + k * 0.045, 0.60), (0.36 + k * 0.045, 0.80)], col=INK, w=3, a=200)
        line(d, box, [(0.36 + k * 0.045, 0.80), (0.39 + k * 0.045, 0.80)], col=INK, w=2, a=190)
    line(d, box, [(0.36, 0.52), (0.26, 0.44)], col=INK, w=2, a=180)
    for k in range(6):
        ellipse(d, box, 0.42 + k * 0.028, 0.56 + 0.012 * (k % 2), 0.012, 0.008,
                 fill=None, outline=(160, 140, 110), w=1, a=170)


def phoenix(d, box):
    """凤：展翅的鸟，长尾。"""
    ellipse(d, box, 0.42, 0.52, 0.06, 0.045, fill=(206, 150, 130), outline=INK, w=2, a=215)
    ellipse(d, box, 0.50, 0.42, 0.028, 0.024, fill=(206, 150, 130), outline=INK, w=2, a=215)
    poly(d, box, [(0.496, 0.41), (0.58, 0.38), (0.50, 0.44)], fill=(206, 176, 100), outline=INK, w=1, a=210)
    for side, sx in ((1, 1), (-1, -1)):
        poly(d, box, [(0.40, 0.50), (0.40 + sx * 0.22, 0.30), (0.46 + sx * 0.10, 0.50)],
             fill=(196, 132, 116), outline=INK, w=2, a=205)
    for k in range(3):
        pts = [(0.38, 0.56), (0.28, 0.66 + k * 0.06), (0.20 + k * 0.02, 0.60 + k * 0.08)]
        line(d, box, pts, col=(186, 120, 104), w=3 - k, a=200)


def horn_belt(d, box):
    """犀角带：一条带，中间一块角饰。"""
    line(d, box, [(0.14, 0.56), (0.86, 0.56)], col=(120, 96, 74), w=9, a=210)
    poly(d, box, [(0.42, 0.44), (0.58, 0.44), (0.60, 0.68), (0.40, 0.68)], fill=(198, 186, 158), outline=INK, w=2, a=220)
    poly(d, box, [(0.50, 0.46), (0.53, 0.56), (0.50, 0.66), (0.47, 0.56)], fill=(176, 160, 130), outline=INK, w=1, a=190)


def ivory_comb(d, box):
    """象牙梳：一把带齿的梳。"""
    poly(d, box, [(0.24, 0.44), (0.76, 0.44), (0.74, 0.56), (0.26, 0.56)], fill=(246, 242, 228), outline=INK, w=2, a=220)
    for k in range(11):
        x = 0.28 + k * 0.042
        line(d, box, [(x, 0.56), (x, 0.68)], col=(206, 200, 182), w=3, a=215)
    line(d, box, [(0.24, 0.50), (0.76, 0.50)], col=(200, 190, 164), w=1, a=180)


def leaves_falling(d, box):
    """落叶舞风：叶被风卷起又落下。"""
    random.seed(13)
    pts = [(0.10 + i * 0.08, 0.44 + 0.18 * math.sin(i * 0.9)) for i in range(9)]
    line(d, box, pts, col=INK2, w=1, a=90)
    for k in range(11):
        u = random.uniform(0.14, 0.86)
        v = random.uniform(0.24, 0.72)
        ang = random.uniform(-1.4, 1.4)
        ellipse(d, box, u, v, 0.030, 0.014, fill=(190, 164, 120), outline=(150, 126, 92), w=1, a=205)


def small_lotus(d, box):
    """小荷浮水：两片小荷叶浮在水上，一叶卷，一叶舒。"""
    for k, y in enumerate([0.62, 0.74]):
        line(d, box, [(0.10, y), (0.90, y + 0.01)], col=(120, 146, 140), w=1, a=110)
    ellipse(d, box, 0.36, 0.60, 0.10, 0.035, fill=(160, 182, 152), outline=INK, w=2, a=215)
    poly(d, box, [(0.60, 0.66), (0.70, 0.58), (0.72, 0.66), (0.62, 0.70)],
         fill=(176, 194, 162), outline=INK, w=2, a=215)
    line(d, box, [(0.66, 0.66), (0.66, 0.74)], col=(130, 150, 126), w=2)


def boat_wave(d, box):
    """波浪拍船：一条小船在浪里。"""
    for k, (y, w) in enumerate([(0.56, 3), (0.66, 4), (0.76, 3)]):
        pts = [(0.06 + i * 0.044, y + 0.035 * math.sin(i * 0.7 + k)) for i in range(21)]
        line(d, box, pts, col=(110, 140, 150), w=w, a=190)
    poly(d, box, [(0.30, 0.52), (0.70, 0.52), (0.64, 0.62), (0.36, 0.62)], fill=(176, 154, 120), outline=INK, w=2, a=215)
    line(d, box, [(0.50, 0.52), (0.50, 0.30)], col=INK, w=2)
    poly(d, box, [(0.50, 0.30), (0.64, 0.44), (0.50, 0.44)], fill=(210, 204, 186), outline=INK, w=2, a=210)


def house_mountain(d, box):
    """峰峦绕舍：山把一座小屋围在中间。"""
    poly(d, box, [(0.06, 0.86), (0.28, 0.40), (0.40, 0.60), (0.50, 0.86)], fill=(178, 186, 168), outline=INK, w=2, a=200)
    poly(d, box, [(0.52, 0.86), (0.66, 0.54), (0.78, 0.68), (0.94, 0.86)], fill=(168, 178, 162), outline=INK, w=2, a=200)
    poly(d, box, [(0.40, 0.70), (0.62, 0.70), (0.62, 0.84), (0.40, 0.84)], fill=(206, 194, 168), outline=INK, w=2, a=215)
    poly(d, box, [(0.36, 0.70), (0.66, 0.70), (0.51, 0.62)], fill=(146, 134, 112), outline=INK, w=2, a=215)
    line(d, box, [(0.51, 0.70), (0.51, 0.84)], col=INK2, w=2, a=180)


def rabbit(d, box, moon=False):
    """兔：蹲坐，长耳。"""
    if moon:
        ellipse(d, box, 0.52, 0.46, 0.13, 0.13, fill=(238, 236, 226), outline=(206, 202, 190), w=2, a=180)
    ellipse(d, box, 0.46, 0.64, 0.10, 0.075, fill=(240, 238, 230), outline=INK, w=2, a=215)
    ellipse(d, box, 0.53, 0.55, 0.05, 0.045, fill=(240, 238, 230), outline=INK, w=2, a=215)
    for dx in (-0.018, 0.014):
        poly(d, box, [(0.52 + dx, 0.52), (0.50 + dx, 0.34), (0.55 + dx, 0.36)],
             fill=(240, 238, 230), outline=INK, w=2, a=205)
    ellipse(d, box, 0.555, 0.545, 0.008, 0.008, fill=INK, outline=None, w=0, a=220)
    line(d, box, [(0.375, 0.66), (0.35, 0.72)], col=INK, w=2, a=180)


def sun_crow(d, box):
    """金乌：日中三足乌。"""
    ellipse(d, box, 0.50, 0.50, 0.24, 0.24, fill=(214, 176, 120), outline=(190, 150, 96), w=2, a=150)
    ellipse(d, box, 0.48, 0.48, 0.09, 0.055, fill=INK, outline=INK, w=2, a=215)
    ellipse(d, box, 0.56, 0.42, 0.035, 0.028, fill=INK, outline=INK, w=2, a=215)
    poly(d, box, [(0.59, 0.42), (0.66, 0.41), (0.59, 0.44)], fill=(150, 120, 80), outline=INK, w=1, a=210)
    poly(d, box, [(0.44, 0.45), (0.32, 0.36), (0.43, 0.46)], fill=INK, outline=INK, w=1, a=200)
    poly(d, box, [(0.50, 0.52), (0.40, 0.60), (0.52, 0.56)], fill=INK, outline=INK, w=1, a=200)
    for dx in (-0.03, 0.03, 0.0):
        line(d, box, [(0.48 + dx, 0.56), (0.48 + dx, 0.64)], col=INK, w=2, a=200)


def one_goose(d, box):
    """一雁：天上一只雁，作「人」字一笔。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=(150, 160, 150), w=1, a=70)
    line(d, box, [(0.24, 0.34), (0.50, 0.56)], col=(120, 116, 112), w=5, a=215)
    line(d, box, [(0.50, 0.56), (0.76, 0.32)], col=(120, 116, 112), w=5, a=215)
    ellipse(d, box, 0.505, 0.575, 0.022, 0.018, fill=(120, 116, 112), outline=None, w=0, a=215)
    line(d, box, [(0.50, 0.59), (0.50, 0.66)], col=INK2, w=2, a=170)


def two_ducks(d, box):
    """双凫：水上两只野鸭。"""
    for y in (0.66, 0.74):
        line(d, box, [(0.08, y), (0.92, y)], col=(126, 150, 148), w=1, a=110)
    for cx, cy in ((0.36, 0.64), (0.64, 0.72)):
        ellipse(d, box, cx, cy, 0.075, 0.032, fill=(168, 150, 118), outline=INK, w=2, a=215)
        ellipse(d, box, cx + 0.07, cy - 0.030, 0.024, 0.020, fill=(150, 172, 140), outline=INK, w=2, a=215)
        line(d, box, [(cx + 0.09, cy - 0.03), (cx + 0.125, cy - 0.03)], col=(190, 154, 100), w=2)
        line(d, box, [(cx + 0.03, cy - 0.02), (cx + 0.03, cy - 0.08)], col=INK2, w=1, a=130)


def elephant(d, box):
    """巨象：侧身，大耳、卷鼻、长牙。"""
    line(d, box, [(0.08, 0.82), (0.92, 0.82)], col=INK2, w=1, a=120)
    ellipse(d, box, 0.52, 0.52, 0.20, 0.11, fill=(178, 176, 170), outline=INK, w=2, a=215)
    ellipse(d, box, 0.31, 0.48, 0.085, 0.095, fill=(170, 168, 162), outline=INK, w=2, a=212)
    poly(d, box, [(0.36, 0.46), (0.46, 0.40), (0.44, 0.56), (0.36, 0.60)],
         fill=(160, 158, 152), outline=INK, w=2, a=205)
    pts = [(0.24, 0.52), (0.17, 0.62), (0.18, 0.72), (0.24, 0.78)]
    line(d, box, pts, col=(170, 168, 162), w=5, a=215)
    line(d, box, [(0.245, 0.545), (0.15, 0.60), (0.12, 0.70)], col=(250, 248, 240), w=6, a=220)
    line(d, box, [(0.245, 0.565), (0.16, 0.615), (0.135, 0.71)], col=(206, 200, 186), w=2, a=150)
    for k, x in enumerate((0.42, 0.52, 0.62, 0.70)):
        line(d, box, [(x, 0.60), (x, 0.80)], col=(160, 158, 152), w=7, a=210)
    line(d, box, [(0.72, 0.48), (0.76, 0.56)], col=INK2, w=2, a=160)


def dragon_pearl(d, box):
    """骊龙颔珠：一条龙，颔下悬一颗珠。"""
    dragon(d, box)
    ellipse(d, box, 0.17, 0.64, 0.030, 0.030, fill=(240, 236, 210), outline=(196, 186, 150), w=2, a=215)
    line(d, box, [(0.20, 0.585), (0.175, 0.615)], col=INK2, w=1, a=140)


def powder_rouge(d, box, rouge=False):
    """傅粉／施朱：一只妆盒。"""
    ellipse(d, box, 0.50, 0.60, 0.17, 0.075, fill=(234, 230, 220) if not rouge else (196, 130, 120),
             outline=INK, w=2, a=215)
    ellipse(d, box, 0.50, 0.56, 0.155, 0.062, fill=(246, 244, 236) if not rouge else (176, 96, 88),
             outline=None, w=0, a=200)
    ellipse(d, box, 0.50, 0.44, 0.10, 0.048, fill=(230, 226, 214), outline=INK, w=2, a=205)
    line(d, box, [(0.43, 0.44), (0.57, 0.44)], col=INK2, w=1, a=140)
    ellipse(d, box, 0.50, 0.40, 0.020, 0.020, fill=(190, 170, 120), outline=None, w=0, a=180)


def feeding_bird(d, box, training=False):
    """鸠哺子／燕调雏：母鸟与小雏。"""
    ellipse(d, box, 0.48, 0.44, 0.085, 0.048, fill=(170, 158, 140), outline=INK, w=2, a=215)
    ellipse(d, box, 0.565, 0.375, 0.028, 0.024, fill=(170, 158, 140), outline=INK, w=2, a=215)
    line(d, box, [(0.59, 0.375), (0.64, 0.37)], col=(190, 154, 100), w=2)
    poly(d, box, [(0.41, 0.43), (0.31, 0.34), (0.40, 0.47)], fill=(156, 146, 130), outline=INK, w=2, a=200)
    if training:
        line(d, box, [(0.50, 0.50), (0.50, 0.56)], col=INK2, w=1, a=120)
        ellipse(d, box, 0.62, 0.60, 0.036, 0.022, fill=(176, 164, 146), outline=INK, w=2, a=205)
        line(d, box, [(0.64, 0.60), (0.68, 0.60)], col=(200, 160, 106), w=2)
        line(d, box, [(0.10, 0.72), (0.90, 0.72)], col=(150, 160, 150), w=1, a=80)
    else:
        for cx in (0.40, 0.54):
            ellipse(d, box, cx, 0.66, 0.030, 0.022, fill=(206, 196, 176), outline=INK, w=2, a=205)
            poly(d, box, [(cx - 0.02, 0.64), (cx - 0.03, 0.60), (cx, 0.63)], fill=(206, 196, 176), outline=INK, w=1, a=190)
        line(d, box, [(0.10, 0.76), (0.90, 0.76)], col=(150, 160, 150), w=1, a=80)


def inkstone(d, box):
    """鸜眼端石砚：一方砚，石上有眼斑。"""
    poly(d, box, [(0.26, 0.52), (0.74, 0.52), (0.78, 0.74), (0.22, 0.74)], fill=(126, 122, 120), outline=INK, w=2, a=215)
    poly(d, box, [(0.31, 0.55), (0.69, 0.55), (0.71, 0.70), (0.29, 0.70)], fill=(96, 94, 94), outline=None, w=0, a=200)
    ellipse(d, box, 0.40, 0.63, 0.035, 0.024, fill=(176, 172, 164), outline=(140, 134, 124), w=1, a=200)
    ellipse(d, box, 0.40, 0.63, 0.012, 0.010, fill=(120, 118, 112), outline=None, w=0, a=200)
    ellipse(d, box, 0.62, 0.588, 0.026, 0.018, fill=(176, 172, 164), outline=(140, 134, 124), w=1, a=200)


def incense_burner(d, box):
    """博山炉：一只炉，三炷香。"""
    poly(d, box, [(0.32, 0.56), (0.68, 0.56), (0.64, 0.76), (0.36, 0.76)], fill=(150, 148, 138), outline=INK, w=2, a=215)
    poly(d, box, [(0.34, 0.56), (0.66, 0.56), (0.58, 0.44), (0.42, 0.44)], fill=(168, 166, 154), outline=INK, w=2, a=210)
    line(d, box, [(0.50, 0.44), (0.50, 0.38)], col=INK, w=2)
    for k, x in enumerate((0.40, 0.50, 0.60)):
        pts = [(x, 0.42), (x + 0.02, 0.34), (x - 0.015, 0.26), (x + 0.012, 0.18)]
        line(d, box, pts, col=(190, 186, 174), w=1, a=110 + k * 20)
    ellipse(d, box, 0.50, 0.78, 0.10, 0.020, fill=(140, 138, 128), outline=INK, w=2, a=200)


def hare_fox(d, box, fox=False):
    """狡兔／妖狐：一只蹲着的小兽。"""
    col = (196, 150, 112) if fox else (196, 188, 168)
    ellipse(d, box, 0.46, 0.62, 0.105, 0.062, fill=col, outline=INK, w=2, a=215)
    ellipse(d, box, 0.545, 0.50, 0.048, 0.040, fill=col, outline=INK, w=2, a=215)
    ellipse(d, box, 0.565, 0.492, 0.008, 0.008, fill=INK, outline=None, w=0, a=220)
    poly(d, box, [(0.585, 0.49), (0.63, 0.485), (0.585, 0.505)], fill=(150, 120, 90), outline=INK, w=1, a=190)
    if fox:
        for dx in (-0.02, 0.02):
            poly(d, box, [(0.53 + dx, 0.475), (0.525 + dx, 0.40), (0.55 + dx, 0.44)],
                 fill=col, outline=INK, w=1, a=200)
        pts = [(0.355, 0.60), (0.28, 0.54), (0.24, 0.62), (0.30, 0.68)]
        poly(d, box, pts, fill=(214, 186, 148), outline=INK, w=2, a=205)
    else:
        for dx in (-0.018, 0.016):
            poly(d, box, [(0.54 + dx, 0.47), (0.535 + dx, 0.36), (0.56 + dx, 0.38)],
                 fill=col, outline=INK, w=2, a=210)
    line(d, box, [(0.10, 0.82), (0.90, 0.82)], col=INK2, w=1, a=120)


def study_awl(d, box):
    """读书甘刺股：一案书，一锥。"""
    line(d, box, [(0.14, 0.80), (0.86, 0.80)], col=(140, 120, 96), w=4, a=200)
    poly(d, box, [(0.30, 0.62), (0.62, 0.62), (0.60, 0.78), (0.32, 0.78)], fill=(222, 214, 196), outline=INK, w=2, a=215)
    for k in range(3):
        line(d, box, [(0.36, 0.66 + k * 0.04), (0.56, 0.66 + k * 0.04)], col=INK2, w=1, a=140)
    line(d, box, [(0.72, 0.34), (0.76, 0.72)], col=(120, 118, 116), w=3)
    poly(d, box, [(0.715, 0.34), (0.755, 0.30), (0.745, 0.36)], fill=(150, 150, 146), outline=INK, w=1, a=200)
    ellipse(d, box, 0.30, 0.42, 0.08, 0.06, fill=(240, 224, 186), outline=(206, 186, 146), w=1, a=110)


def porridge_pot(d, box):
    """煮粥惜焚须：一炉一锅，火苗。"""
    poly(d, box, [(0.30, 0.62), (0.70, 0.62), (0.66, 0.52), (0.34, 0.52)], fill=(150, 148, 138), outline=INK, w=2, a=215)
    for k in range(4):
        pts = [(0.36 + k * 0.10, 0.62), (0.38 + k * 0.10, 0.54), (0.34 + k * 0.10, 0.46)]
        line(d, box, pts, col=(200, 140, 100), w=2, a=170)
    ellipse(d, box, 0.50, 0.50, 0.115, 0.030, fill=(206, 202, 190), outline=INK, w=2, a=210)
    for k in range(3):
        line(d, box, [(0.44 + k * 0.06, 0.48), (0.42 + k * 0.06, 0.38)], col=(218, 214, 202), w=1, a=100)
    line(d, box, [(0.22, 0.84), (0.78, 0.84)], col=(120, 100, 78), w=3, a=200)


def hut_fence(d, box):
    """竹篱茅舍：篱笆围着茅屋。"""
    poly(d, box, [(0.36, 0.54), (0.64, 0.54), (0.64, 0.78), (0.36, 0.78)], fill=(214, 200, 168), outline=INK, w=2, a=215)
    poly(d, box, [(0.31, 0.54), (0.69, 0.54), (0.50, 0.40)], fill=(180, 164, 128), outline=INK, w=2, a=215)
    for k in range(4):
        line(d, box, [(0.36 + k * 0.03, 0.42), (0.38 + k * 0.03, 0.53)], col=(150, 132, 100), w=1, a=150)
    for k in range(9):
        x = 0.10 + k * 0.045
        if 0.34 < x < 0.66:
            continue
        line(d, box, [(x, 0.82), (x, 0.66)], col=(150, 132, 100), w=2, a=190)
    line(d, box, [(0.10, 0.72), (0.90, 0.72)], col=(150, 132, 100), w=2, a=180)


def willow_lane(d, box):
    """柳陌花衢：一条街，两旁柳，一道门。"""
    line(d, box, [(0.10, 0.84), (0.90, 0.84)], col=INK2, w=1, a=130)
    poly(d, box, [(0.42, 0.36), (0.58, 0.36), (0.62, 0.56), (0.38, 0.56)], fill=None, outline=(150, 120, 96), w=3, a=200)
    line(d, box, [(0.42, 0.36), (0.50, 0.44), (0.58, 0.36)], col=(150, 120, 96), w=2, a=190)
    for x in (0.22, 0.80):
        line(d, box, [(x, 0.84), (x, 0.40)], col=(126, 104, 78), w=3)
        for k in range(4):
            pts = [(x, 0.42), (x - 0.06 + k * 0.04, 0.62), (x - 0.03 + k * 0.03, 0.80)]
            line(d, box, pts, col=(120, 140, 108), w=2, a=170)
    for k in range(6):
        ellipse(d, box, 0.30 + k * 0.08, 0.76, 0.012, 0.010, fill=(196, 150, 148), outline=None, w=0, a=200)



# ---------- 八齐（022–024） ----------

def star_north(d, box):
    """星拱北：众星围北极。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=INK2, w=1, a=90)
    ellipse(d, box, 0.50, 0.34, 0.020, 0.020, fill=(228, 196, 120), outline=(196, 160, 92), w=1, a=220)
    for k in range(12):
        ang = k * math.pi / 6
        x = 0.50 + 0.26 * math.cos(ang)
        y = 0.34 + 0.17 * math.sin(ang)
        ellipse(d, box, x, y, 0.013, 0.013, fill=(120, 124, 132), outline=None, w=0, a=210)
    for k in range(6):
        t = k / 5
        line(d, box, [(0.50 + 0.16 * t, 0.44), (0.50 + 0.18 * t, 0.50)], col=(150, 120, 80), w=1, a=140)


def moon_west(d, box):
    """月流西：月已偏西。"""
    line(d, box, [(0.10, 0.82), (0.90, 0.82)], col=INK2, w=1, a=110)
    ellipse(d, box, 0.76, 0.36, 0.055, 0.055, fill=(240, 232, 200), outline=(206, 196, 160), w=2, a=225)
    ellipse(d, box, 0.795, 0.355, 0.038, 0.040, fill=(249, 246, 236), outline=None, w=0, a=225)
    for k in range(3):
        pts = [(0.62 - k * 0.02, 0.30 + k * 0.03), (0.72 - k * 0.02, 0.30 + k * 0.03)]
        line(d, box, pts, col=(160, 156, 140), w=3, a=120 + k * 20)


def duck_short(d, box):
    """凫短：短腿野鸭浮水。"""
    line(d, box, [(0.10, 0.66), (0.90, 0.66)], col=(150, 160, 150), w=1, a=90)
    ellipse(d, box, 0.48, 0.60, 0.130, 0.048, fill=(176, 168, 150), outline=INK, w=2, a=215)
    ellipse(d, box, 0.63, 0.50, 0.038, 0.032, fill=(170, 162, 146), outline=INK, w=2, a=215)
    poly(d, box, [(0.655, 0.50), (0.70, 0.497), (0.655, 0.515)], fill=(190, 150, 100), outline=INK, w=1, a=195)
    ellipse(d, box, 0.64, 0.492, 0.007, 0.007, fill=INK, outline=None, w=0, a=220)
    for dx in (-0.03, 0.03):
        line(d, box, [(0.48 + dx, 0.64), (0.48 + dx, 0.70)], col=(190, 150, 100), w=2, a=190)


def peony_butterfly(d, box):
    """芍药丛中蝴蝶舞。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=INK2, w=1, a=100)
    for k, (x, y, sc) in enumerate(((0.26, 0.68, 1.0), (0.46, 0.72, 0.85), (0.66, 0.66, 0.95))):
        line(d, box, [(x, y + 0.02 * sc), (x, 0.80)], col=(120, 140, 108), w=2, a=175)
        for j in range(6):
            ang = j * math.pi / 3 + 0.3
            ellipse(d, box, x + 0.050 * sc * math.cos(ang), y + 0.040 * sc * math.sin(ang),
                    0.034 * sc, 0.030 * sc, fill=(224, 174, 176), outline=(176, 128, 130), w=1, a=190)
        ellipse(d, box, x, y, 0.022 * sc, 0.018 * sc, fill=(222, 196, 150), outline=None, w=0, a=200)
    butterfly(d, box, (206, 174, 146))


def crabapple_bird(d, box):
    """海棠枝上子规啼。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.62)], col=(126, 104, 78), w=3, a=205)
    for k, x in enumerate((0.26, 0.40, 0.54)):
        yb = 0.80 - (x - 0.10) / 0.80 * 0.18
        ellipse(d, box, x, yb - 0.055, 0.040, 0.034, fill=(228, 180, 174), outline=(180, 132, 130), w=1, a=190)
        ellipse(d, box, x, yb - 0.055, 0.014, 0.012, fill=(214, 186, 140), outline=None, w=0, a=200)
    # 子规栖枝：身、头、喙、尾
    ellipse(d, box, 0.56, 0.52, 0.062, 0.040, fill=(154, 142, 128), outline=INK, w=2, a=215)
    ellipse(d, box, 0.615, 0.465, 0.024, 0.021, fill=(150, 138, 126), outline=INK, w=2, a=210)
    line(d, box, [(0.636, 0.463), (0.672, 0.458)], col=(190, 150, 100), w=2, a=195)
    ellipse(d, box, 0.620, 0.457, 0.006, 0.006, fill=INK, outline=None, w=0, a=220)
    line(d, box, [(0.500, 0.545), (0.432, 0.585)], col=(150, 138, 126), w=3, a=195)
    for dx in (-0.006, 0.010):
        line(d, box, [(0.560 + dx, 0.560), (0.558 + dx, 0.596)], col=(190, 150, 100), w=1, a=180)


def jade_bi(d, box):
    """白璧：中有好孔的圆玉。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=INK2, w=1, a=120)
    ellipse(d, box, 0.50, 0.52, 0.210, 0.210, fill=(240, 238, 226), outline=INK, w=2, a=215)
    ellipse(d, box, 0.50, 0.52, 0.062, 0.062, fill=(249, 246, 236), outline=INK, w=2, a=210)
    for k in range(8):
        ang = k * math.pi / 4
        ellipse(d, box, 0.50 + 0.135 * math.cos(ang), 0.52 + 0.135 * math.sin(ang),
                0.013, 0.013, fill=(206, 200, 178), outline=None, w=0, a=180)


def jade_gui(d, box):
    """玄圭：上尖下方的黑玉。"""
    line(d, box, [(0.10, 0.82), (0.90, 0.82)], col=INK2, w=1, a=120)
    poly(d, box, [(0.50, 0.24), (0.62, 0.40), (0.62, 0.74), (0.38, 0.74), (0.38, 0.40)],
         fill=(96, 98, 104), outline=INK, w=2, a=220)
    for k in range(3):
        line(d, box, [(0.41, 0.50 + k * 0.07), (0.59, 0.50 + k * 0.07)], col=(160, 162, 168), w=1, a=140)


def guest_bed(d, box):
    """徐稚榻：一张榻，墙上一钩。"""
    for x in (0.30, 0.70):
        line(d, box, [(x, 0.52), (x, 0.76)], col=(140, 120, 96), w=4, a=205)
    poly(d, box, [(0.24, 0.50), (0.76, 0.50), (0.70, 0.56), (0.30, 0.56)],
         fill=(214, 206, 186), outline=INK, w=2, a=215)
    line(d, box, [(0.24, 0.50), (0.24, 0.42)], col=(140, 120, 96), w=3, a=190)
    line(d, box, [(0.76, 0.50), (0.76, 0.42)], col=(140, 120, 96), w=3, a=190)
    ellipse(d, box, 0.86, 0.34, 0.014, 0.014, fill=(150, 150, 146), outline=None, w=0, a=205)
    line(d, box, [(0.86, 0.34), (0.86, 0.42)], col=(150, 150, 146), w=2, a=170)


def siege_ladder(d, box):
    """鲁班梯：云梯倚城。"""
    for k, x in enumerate((0.34, 0.62)):
        line(d, box, [(x - 0.10, 0.82), (x + 0.14, 0.30)], col=(140, 120, 96), w=3, a=205)
    for k in range(7):
        t = k / 6
        ax, ay = 0.24 + 0.24 * t, 0.82 - 0.52 * t
        bx, by = 0.52 + 0.24 * t, 0.82 - 0.52 * t
        line(d, box, [(ax, ay), (bx, by)], col=(150, 130, 104), w=2, a=190)
    poly(d, box, [(0.70, 0.30), (0.86, 0.30), (0.86, 0.82), (0.70, 0.82)], fill=(206, 200, 182), outline=INK, w=2, a=205)
    for k in range(4):
        line(d, box, [(0.70, 0.40 + k * 0.11), (0.86, 0.40 + k * 0.11)], col=INK2, w=1, a=140)


def shears_hair(d, box):
    """截发：剪与一缕发。"""
    line(d, box, [(0.10, 0.82), (0.90, 0.82)], col=INK2, w=1, a=110)
    for a in ((0.30, 0.34), (0.30, 0.34)):
        pass
    line(d, box, [(0.38, 0.34), (0.56, 0.62)], col=(120, 118, 116), w=3)
    line(d, box, [(0.54, 0.34), (0.40, 0.62)], col=(120, 118, 116), w=3)
    ellipse(d, box, 0.58, 0.34, 0.030, 0.022, fill=None, outline=(120, 118, 116), w=2, a=190)
    ellipse(d, box, 0.34, 0.34, 0.030, 0.022, fill=None, outline=(120, 118, 116), w=2, a=190)
    for k in range(4):
        pts = [(0.66 - k * 0.01, 0.56 + k * 0.03), (0.74 + k * 0.01, 0.60 + k * 0.03), (0.70, 0.72 + k * 0.03)]
        line(d, box, pts, col=(60, 56, 54), w=2, a=190 - k * 10)


def loom_cut(d, box):
    """断机：机上一匹布，中间断了。"""
    line(d, box, [(0.14, 0.80), (0.86, 0.80)], col=(140, 120, 96), w=4, a=200)
    poly(d, box, [(0.22, 0.34), (0.78, 0.34), (0.78, 0.40), (0.22, 0.40)], fill=(150, 130, 104), outline=INK, w=2, a=205)
    poly(d, box, [(0.26, 0.44), (0.52, 0.44), (0.52, 0.72), (0.26, 0.72)], fill=(226, 214, 190), outline=INK, w=2, a=210)
    poly(d, box, [(0.56, 0.44), (0.78, 0.44), (0.78, 0.72), (0.56, 0.72)], fill=(226, 214, 190), outline=INK, w=2, a=210)
    for k in range(3):
        line(d, box, [(0.29, 0.50 + k * 0.06), (0.49, 0.50 + k * 0.06)], col=INK2, w=1, a=140)
        line(d, box, [(0.59, 0.50 + k * 0.06), (0.75, 0.50 + k * 0.06)], col=INK2, w=1, a=140)
    line(d, box, [(0.535, 0.42), (0.545, 0.74)], col=(176, 90, 80), w=2, a=200)


def bear(d, box):
    """熊。"""
    line(d, box, [(0.08, 0.82), (0.92, 0.82)], col=INK2, w=1, a=110)
    ellipse(d, box, 0.52, 0.58, 0.170, 0.105, fill=(96, 92, 88), outline=INK, w=2, a=215)
    ellipse(d, box, 0.31, 0.46, 0.072, 0.066, fill=(104, 100, 96), outline=INK, w=2, a=215)
    for dx in (-0.032, 0.028):
        ellipse(d, box, 0.31 + dx, 0.40, 0.022, 0.022, fill=(104, 100, 96), outline=INK, w=1, a=200)
    ellipse(d, box, 0.285, 0.465, 0.008, 0.008, fill=INK, outline=None, w=0, a=220)
    for x in (0.42, 0.56):
        line(d, box, [(x, 0.66), (x, 0.80)], col=(92, 88, 84), w=5, a=210)


def tiger(d, box):
    """虎：侧身带斑纹。"""
    line(d, box, [(0.08, 0.82), (0.92, 0.82)], col=INK2, w=1, a=110)
    ellipse(d, box, 0.42, 0.62, 0.175, 0.078, fill=(198, 158, 98), outline=INK, w=2, a=215)
    line(d, box, [(0.57, 0.60), (0.66, 0.56)], col=(198, 158, 98), w=10, a=215)
    ellipse(d, box, 0.71, 0.54, 0.070, 0.058, fill=(202, 162, 102), outline=INK, w=2, a=215)
    for dx in (-0.026, 0.024):
        ellipse(d, box, 0.71 + dx, 0.487, 0.020, 0.018, fill=(202, 162, 102), outline=INK, w=1, a=200)
    ellipse(d, box, 0.685, 0.535, 0.007, 0.007, fill=INK, outline=None, w=0, a=220)
    for k in range(3):
        line(d, box, [(0.720, 0.525 + k * 0.012), (0.762, 0.528 + k * 0.012)], col=INK2, w=1, a=140)
    for k in range(5):
        x = 0.32 + k * 0.055
        line(d, box, [(x, 0.565), (x - 0.006, 0.625), (x, 0.675)], col=(58, 54, 50), w=2, a=190)
    for x in (0.34, 0.46):
        line(d, box, [(x, 0.69), (x, 0.80)], col=(192, 152, 94), w=6, a=210)
    line(d, box, [(0.26, 0.60), (0.135, 0.50), (0.120, 0.58)], col=(198, 158, 98), w=4, a=205)


def peacock(d, box):
    """孔雀开屏：扇形羽，每羽一眼斑。"""
    line(d, box, [(0.10, 0.84), (0.90, 0.84)], col=(150, 160, 150), w=1, a=90)
    cx, cy = 0.50, 0.74
    for k in range(9):
        ang = math.pi * (0.10 + 0.80 * k / 8)
        x2 = cx + 0.30 * math.cos(ang)
        y2 = cy - 0.34 * math.sin(ang)
        line(d, box, [(cx, cy - 0.06), (x2, y2)], col=(104, 138, 124), w=2, a=175)
        ellipse(d, box, x2, y2, 0.030, 0.030, fill=(96, 148, 132), outline=(64, 108, 94), w=1, a=205)
        ellipse(d, box, x2, y2, 0.013, 0.013, fill=(58, 92, 126), outline=None, w=0, a=210)
    ellipse(d, box, cx, cy - 0.04, 0.052, 0.066, fill=(76, 106, 136), outline=INK, w=2, a=215)
    ellipse(d, box, cx + 0.02, cy - 0.15, 0.020, 0.018, fill=(66, 98, 130), outline=INK, w=2, a=210)
    line(d, box, [(cx + 0.034, cy - 0.152), (cx + 0.062, cy - 0.158)], col=(190, 150, 100), w=2, a=190)


def cuckoo(d, box):
    """杜鹃：枝上一只小鸟。"""
    line(d, box, [(0.16, 0.72), (0.84, 0.66)], col=(126, 104, 78), w=3, a=200)
    ellipse(d, box, 0.48, 0.56, 0.060, 0.040, fill=(160, 150, 136), outline=INK, w=2, a=215)
    ellipse(d, box, 0.535, 0.50, 0.024, 0.020, fill=(150, 140, 128), outline=INK, w=2, a=210)
    poly(d, box, [(0.555, 0.500), (0.60, 0.496), (0.555, 0.512)], fill=(190, 150, 100), outline=INK, w=1, a=195)
    poly(d, box, [(0.43, 0.55), (0.36, 0.50), (0.38, 0.60)], fill=(150, 140, 128), outline=INK, w=1, a=190)
    for k in range(2):
        line(d, box, [(0.47 + k * 0.01, 0.60), (0.46 + k * 0.01, 0.66)], col=INK2, w=1, a=150)


def horse_lane(d, box):
    """闲骤玉骢游绮陌。"""
    line(d, box, [(0.06, 0.82), (0.94, 0.82)], col=(150, 130, 104), w=2, a=190)
    for k in range(5):
        ellipse(d, box, 0.18 + k * 0.16, 0.76, 0.014, 0.011, fill=(196, 150, 148), outline=None, w=0, a=190)
    horse(d, box, True)
    figure(d, box, 0.22, 0.52, 0.95, robe=WASH["blue"])


def curtain_pillow(d, box):
    """闷欹珊枕掩香闺：帘半掩，佳人斜倚。"""
    # 帘
    poly(d, box, [(0.10, 0.20), (0.44, 0.20), (0.47, 0.36), (0.07, 0.36)], fill=(176, 158, 138), outline=INK, w=2, a=200)
    for k in range(5):
        line(d, box, [(0.10 + k * 0.028, 0.22), (0.11 + k * 0.028, 0.35)], col=(138, 120, 100), w=1, a=140)
    line(d, box, [(0.10, 0.20), (0.44, 0.20)], col=(120, 104, 86), w=3, a=190)
    # 矮榻
    poly(d, box, [(0.16, 0.70), (0.80, 0.70), (0.84, 0.82), (0.12, 0.82)], fill=(212, 198, 174), outline=INK, w=2, a=210)
    # 珊枕
    ellipse(d, box, 0.26, 0.64, 0.090, 0.038, fill=(198, 152, 146), outline=INK, w=2, a=210)
    # 佳人：斜倚，头枕在左
    ellipse(d, box, 0.335, 0.585, 0.040, 0.042, fill=(238, 232, 218), outline=INK, w=2, a=210)
    for k in range(2):
        line(d, box, [(0.312 + k * 0.012, 0.556), (0.352 + k * 0.012, 0.556)], col=INK, w=2, a=200)
    poly(d, box, [(0.360, 0.600), (0.620, 0.640), (0.640, 0.700), (0.330, 0.690)],
         fill=(188, 202, 206), outline=INK, w=2, a=205)
    line(d, box, [(0.390, 0.610), (0.520, 0.640)], col=(150, 168, 172), w=2, a=160)
    line(d, box, [(0.600, 0.668), (0.700, 0.628)], col=(188, 202, 206), w=4, a=200)



# ---------- 九佳（025–027） ----------

def egret_fly(d, box):
    """鹭飞：白鹭侧身掠水，翼以羽笔出之。"""
    line(d, box, [(0.08, 0.74), (0.92, 0.74)], col=(150, 162, 158), w=1, a=100)
    ellipse(d, box, 0.55, 0.50, 0.110, 0.033, fill=(250, 248, 240), outline=INK, w=2, a=212)
    # 上翼：自肩向后上，六笔羽，越长越淡
    for k in range(6):
        t = k / 5
        x0 = 0.565 + 0.02 * t
        pts = [(x0, 0.487), (0.62 + 0.06 * t, 0.44 - 0.06 * t), (0.68 + 0.07 * t, 0.33 - 0.05 * t)]
        line(d, box, pts, col=(120, 118, 112), w=2, a=200 - k * 12)
        line(d, box, [(0.68 + 0.07 * t, 0.33 - 0.05 * t), (0.70 + 0.07 * t, 0.35 - 0.05 * t)],
             col=(150, 148, 140), w=1, a=170)
    # 下翼：短促一笔
    line(d, box, [(0.60, 0.515), (0.72, 0.560), (0.74, 0.545)], col=(120, 118, 112), w=2, a=190)
    # 颈：粗白曲线，胸前起，向左上，头略低
    pts = [(0.455, 0.486), (0.400, 0.452), (0.352, 0.430), (0.322, 0.424)]
    line(d, box, pts, col=(250, 248, 240), w=8, a=235)
    line(d, box, pts, col=(96, 94, 90), w=1, a=170)
    ellipse(d, box, 0.306, 0.421, 0.024, 0.019, fill=(250, 248, 242), outline=INK, w=2, a=212)
    line(d, box, [(0.284, 0.421), (0.240, 0.414)], col=(198, 156, 100), w=2, a=205)
    line(d, box, [(0.650, 0.505), (0.700, 0.510)], col=(140, 138, 132), w=2, a=170)
    for dy in (0.030, 0.040):
        line(d, box, [(0.600, 0.505 + dy), (0.720, 0.590 + dy), (0.800, 0.625 + dy)],
             col=(196, 154, 100), w=2, a=180)


def fish_jump(d, box):
    """鱼跃：一尾鱼跃出水面。"""
    line(d, box, [(0.08, 0.62), (0.92, 0.62)], col=(140, 156, 156), w=2, a=170)
    for k in range(3):
        line(d, box, [(0.34 + k * 0.02, 0.64 + k * 0.03), (0.50 + k * 0.02, 0.64 + k * 0.03)],
             col=(150, 166, 166), w=1, a=120)
    ellipse(d, box, 0.50, 0.44, 0.105, 0.045, fill=(206, 214, 208), outline=INK, w=2, a=215)
    poly(d, box, [(0.395, 0.44), (0.325, 0.38), (0.335, 0.50)], fill=(200, 208, 202), outline=INK, w=2, a=205)
    ellipse(d, box, 0.575, 0.425, 0.008, 0.008, fill=INK, outline=None, w=0, a=220)
    for k in range(3):
        line(d, box, [(0.30, 0.52), (0.24, 0.58), (0.28, 0.63)], col=(206, 214, 208), w=2, a=150)


def _shoe(d, box, x, upper=(210, 196, 156)):
    """鞋的侧形：底、面、口。"""
    poly(d, box, [(x - 0.115, 0.690), (x + 0.105, 0.690), (x + 0.120, 0.665), (x - 0.125, 0.665)],
         fill=(176, 158, 116), outline=INK, w=2, a=205)
    poly(d, box, [(x - 0.110, 0.665), (x - 0.020, 0.610), (x + 0.055, 0.612), (x + 0.095, 0.665)],
         fill=upper, outline=INK, w=2, a=210)
    line(d, box, [(x - 0.020, 0.612), (x + 0.020, 0.690)], col=INK2, w=1, a=160)


def straw_sandal(d, box):
    """草履：一双草编履，编纹在外。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=INK2, w=1, a=100)
    for x in (0.32, 0.62):
        _shoe(d, box, x, (216, 200, 158))
        for j in range(5):
            line(d, box, [(x - 0.09 + j * 0.038, 0.687), (x - 0.075 + j * 0.038, 0.668)],
                 col=(176, 156, 112), w=1, a=150)


def hemp_shoe(d, box):
    """芒鞋：布口芒草鞋，鞋口系带。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=INK2, w=1, a=100)
    for x in (0.34, 0.64):
        _shoe(d, box, x, (192, 186, 166))
        for j in range(3):
            line(d, box, [(x - 0.030 + j * 0.035, 0.622), (x - 0.020 + j * 0.035, 0.596)],
                 col=(150, 144, 126), w=1, a=165)


def qin(d, box):
    """琴：七弦横张。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=(140, 120, 96), w=3, a=195)
    poly(d, box, [(0.22, 0.56), (0.80, 0.50), (0.80, 0.60), (0.22, 0.66)], fill=(176, 156, 128), outline=INK, w=2, a=215)
    for k in range(7):
        t = k / 6
        line(d, box, [(0.235, 0.575 + 0.085 * t), (0.785, 0.515 + 0.085 * t)], col=(120, 116, 110), w=1, a=190)
    for k, x in enumerate((0.30, 0.42, 0.54, 0.66)):
        line(d, box, [(x, 0.545), (x, 0.665)], col=(146, 126, 100), w=2, a=170)


def zheng(d, box):
    """筝：斜排筝柱，如过雁。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=(140, 120, 96), w=3, a=195)
    poly(d, box, [(0.24, 0.62), (0.78, 0.48), (0.78, 0.58), (0.24, 0.72)], fill=(176, 156, 128), outline=INK, w=2, a=215)
    for k in range(7):
        t = k / 6
        line(d, box, [(0.25 + 0.02 * t, 0.63 + 0.02 * t), (0.775, 0.485 + 0.017 * t)], col=(120, 116, 110), w=1, a=180)
    for k in range(5):
        x = 0.34 + k * 0.10
        y = 0.685 - k * 0.026
        poly(d, box, [(x, y), (x + 0.030, y - 0.014), (x + 0.036, y + 0.012)], fill=(150, 138, 116), outline=INK, w=1, a=195)


def padded_jacket(d, box):
    """布袄：一件厚夹袄。"""
    poly(d, box, [(0.34, 0.30), (0.66, 0.30), (0.74, 0.74), (0.26, 0.74)], fill=(186, 176, 152), outline=INK, w=2, a=215)
    line(d, box, [(0.50, 0.30), (0.44, 0.48), (0.50, 0.76)], col=INK2, w=2, a=180)
    for k in range(3):
        line(d, box, [(0.30, 0.42 + k * 0.12), (0.44, 0.40 + k * 0.12)], col=(160, 150, 128), w=1, a=150)
    for k in range(3):
        line(d, box, [(0.56, 0.40 + k * 0.12), (0.72, 0.42 + k * 0.12)], col=(160, 150, 128), w=1, a=150)


def thorn_hairpin(d, box):
    """荆钗：一根荆枝钗。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=INK2, w=1, a=100)
    line(d, box, [(0.26, 0.68), (0.74, 0.40)], col=(150, 130, 100), w=3, a=205)
    poly(d, box, [(0.24, 0.70), (0.30, 0.66), (0.32, 0.71)], fill=(160, 140, 108), outline=INK, w=1, a=195)
    for k in range(3):
        line(d, box, [(0.44 + k * 0.07, 0.60 - k * 0.04), (0.40 + k * 0.07, 0.52 - k * 0.04)],
             col=(146, 126, 96), w=2, a=170)
    poly(d, box, [(0.76, 0.40), (0.80, 0.34), (0.79, 0.42)], fill=(150, 130, 100), outline=INK, w=1, a=195)


def chrys_path(d, box):
    """菊径：菊夹小路。"""
    poly(d, box, [(0.42, 0.84), (0.58, 0.84), (0.54, 0.50), (0.46, 0.50)], fill=(216, 206, 184), outline=None, w=0, a=180)
    for x in (0.24, 0.36, 0.64, 0.76):
        for k in range(3):
            ellipse(d, box, x + 0.03 * k, 0.62 + 0.07 * k, 0.028, 0.026, fill=(214, 176, 116), outline=(170, 136, 84), w=1, a=190)
        line(d, box, [(x, 0.68), (x - 0.02, 0.84)], col=(120, 140, 108), w=2, a=170)


def moss_step(d, box):
    """苔阶：三级石阶生苔。"""
    for k, (w2, y) in enumerate(((0.36, 0.76), (0.30, 0.66), (0.24, 0.56))):
        poly(d, box, [(0.50 - w2, y), (0.50 + w2, y), (0.50 + w2 - 0.02, y - 0.08), (0.50 - w2 + 0.02, y - 0.08)],
             fill=(198, 192, 176), outline=INK, w=2, a=210)
        for j in range(5):
            ellipse(d, box, 0.50 - w2 + 0.10 * j + 0.05, y - 0.02 - 0.01 * (j % 2),
                    0.012, 0.010, fill=(140, 156, 122), outline=None, w=0, a=185)


def ant_line(d, box):
    """蚁阵：蚂蚁排队，前有蚁丘。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=INK2, w=1, a=110)
    pts = [(0.18 + k * 0.055, 0.74 - 0.02 * math.sin(k)) for k in range(10)]
    for i, (x, y) in enumerate(pts):
        ellipse(d, box, x, y, 0.014, 0.010, fill=(70, 64, 60), outline=None, w=0, a=215)
        line(d, box, [(x + 0.012, y - 0.006), (x + 0.026, y - 0.012)], col=(70, 64, 60), w=1, a=200)
    poly(d, box, [(0.74, 0.80), (0.86, 0.80), (0.82, 0.66), (0.78, 0.68)], fill=(150, 132, 104), outline=INK, w=2, a=205)
    ellipse(d, box, 0.80, 0.64, 0.030, 0.024, fill=(160, 142, 112), outline=INK, w=1, a=195)


def goose_flock(d, box):
    """鸿行已过：一行雁远去。"""
    line(d, box, [(0.10, 0.82), (0.90, 0.82)], col=(150, 160, 150), w=1, a=80)
    for k in range(6):
        x = 0.20 + k * 0.11
        y = 0.40 + 0.045 * math.sin(k * 1.2)
        s = 1.0 - 0.06 * k
        line(d, box, [(x - 0.035 * s, y - 0.014), (x, y), (x + 0.035 * s, y - 0.016)],
             col=(110, 106, 102), w=2, a=200 - k * 10)
    line(d, box, [(0.86, 0.30), (0.94, 0.26)], col=(180, 176, 160), w=2, a=110)


def peach_branch(d, box):
    """桃枝。"""
    line(d, box, [(0.14, 0.78), (0.84, 0.48)], col=(126, 104, 78), w=3, a=205)
    for k in range(3):
        x = 0.34 + k * 0.16
        y = 0.68 - k * 0.09
        ellipse(d, box, x, y, 0.042, 0.046, fill=(226, 176, 164), outline=(184, 132, 124), w=1, a=200)
        line(d, box, [(x, y - 0.046), (x + 0.005, y - 0.070)], col=(140, 120, 92), w=2, a=180)
    for k in range(4):
        x = 0.40 + k * 0.10
        poly(d, box, [(x, 0.62 - k * 0.06), (x + 0.06, 0.55 - k * 0.06), (x + 0.02, 0.50 - k * 0.06)],
             fill=(146, 166, 124), outline=(110, 132, 96), w=1, a=180)


def cassia_branch(d, box):
    """桂叶：对生叶，小花。"""
    line(d, box, [(0.16, 0.80), (0.80, 0.38)], col=(126, 104, 78), w=3, a=205)
    for k in range(5):
        x = 0.30 + k * 0.10
        y = 0.72 - k * 0.09
        for sgn in (-1, 1):
            poly(d, box, [(x, y), (x + sgn * 0.10, y - 0.06), (x + sgn * 0.02, y - 0.02)],
                 fill=(128, 152, 118), outline=(96, 118, 88), w=1, a=190)
    for k in range(6):
        ellipse(d, box, 0.56 + 0.045 * (k % 3), 0.50 - 0.05 * (k // 3), 0.010, 0.010,
                fill=(226, 204, 130), outline=None, w=0, a=200)


def earthworm_brick(d, box):
    """砌蚓：砖缝里一条蚯蚓。"""
    for k in range(3):
        poly(d, box, [(0.18, 0.44 + k * 0.14), (0.82, 0.44 + k * 0.14), (0.82, 0.55 + k * 0.14), (0.18, 0.55 + k * 0.14)],
             fill=(196, 176, 152), outline=(150, 132, 108), w=1, a=170)
    pts = [(0.30 + 0.03 * i, 0.58 + 0.03 * math.sin(i * 1.2)) for i in range(12)]
    for i in range(1, len(pts)):
        line(d, box, [pts[i - 1], pts[i]], col=(196, 138, 130), w=4, a=210)
    ellipse(d, box, 0.30, 0.58, 0.010, 0.008, fill=(170, 110, 104), outline=None, w=0, a=215)


def snail_wall(d, box):
    """墙蜗：墙上一只蜗牛。"""
    poly(d, box, [(0.14, 0.30), (0.86, 0.30), (0.86, 0.78), (0.14, 0.78)], fill=(202, 188, 164), outline=(152, 136, 112), w=1, a=170)
    for k in range(3):
        line(d, box, [(0.14, 0.44 + k * 0.14), (0.86, 0.44 + k * 0.14)], col=(152, 136, 112), w=1, a=150)
    cx, cy = 0.58, 0.44
    ellipse(d, box, 0.50, 0.50, 0.085, 0.020, fill=(206, 196, 174), outline=INK, w=2, a=200)
    for i in range(3):
        r = 0.070 - i * 0.020
        ellipse(d, box, cx - 0.01 + i * 0.012, cy, r, r, fill=None, outline=(150, 120, 92), w=2, a=195)
    ellipse(d, box, cx + 0.005, cy, 0.008, 0.008, fill=(150, 120, 92), outline=None, w=0, a=200)
    line(d, box, [(0.47, 0.495), (0.42, 0.515), (0.40, 0.500)], col=(206, 196, 174), w=4, a=200)
    for k in range(2):
        line(d, box, [(0.402, 0.498), (0.392 + k * 0.016, 0.452)], col=(150, 130, 104), w=1, a=185)


def rhino_belt(d, box):
    """乌犀带：一条黑带，带钩嵌犀。"""
    poly(d, box, [(0.14, 0.52), (0.84, 0.48), (0.84, 0.60), (0.14, 0.64)], fill=(58, 56, 58), outline=INK, w=2, a=220)
    for k in range(4):
        x = 0.26 + k * 0.16
        ellipse(d, box, x, 0.575 - k * 0.004, 0.022, 0.016, fill=(176, 172, 158), outline=(130, 126, 112), w=1, a=190)
    poly(d, box, [(0.80, 0.46), (0.88, 0.44), (0.90, 0.56), (0.82, 0.60)], fill=(150, 148, 136), outline=INK, w=2, a=205)


def swallow_pin(d, box):
    """白燕钗：宝髻一支燕钗。"""
    # 髻：盘起的发，留出束发的纹
    ellipse(d, box, 0.40, 0.62, 0.100, 0.078, fill=(86, 76, 68), outline=INK, w=2, a=218)
    for k in range(4):
        line(d, box, [(0.325 + k * 0.045, 0.560), (0.345 + k * 0.045, 0.680)], col=(120, 108, 96), w=1, a=160)
    ellipse(d, box, 0.40, 0.62, 0.030, 0.024, fill=(104, 92, 82), outline=None, w=0, a=200)
    # 钗股
    line(d, box, [(0.47, 0.585), (0.68, 0.500)], col=(170, 168, 160), w=3, a=205)
    # 白燕
    ellipse(d, box, 0.70, 0.478, 0.070, 0.030, fill=(250, 248, 242), outline=INK, w=2, a=215)
    ellipse(d, box, 0.762, 0.462, 0.020, 0.016, fill=(250, 248, 242), outline=INK, w=2, a=210)
    line(d, box, [(0.778, 0.462), (0.806, 0.458)], col=(190, 150, 100), w=2, a=195)
    poly(d, box, [(0.695, 0.452), (0.660, 0.398), (0.712, 0.446)], fill=(246, 244, 236), outline=INK, w=2, a=205)
    poly(d, box, [(0.712, 0.450), (0.756, 0.394), (0.734, 0.462)], fill=(246, 244, 236), outline=INK, w=2, a=205)



# ---------- 十灰（028–030） ----------

def bookmark(d, box):
    """书签：一册书，夹着签。"""
    line(d, box, [(0.12, 0.80), (0.88, 0.80)], col=(140, 120, 96), w=3, a=195)
    poly(d, box, [(0.30, 0.46), (0.68, 0.46), (0.68, 0.70), (0.30, 0.70)], fill=(226, 216, 192), outline=INK, w=2, a=215)
    for k in range(3):
        line(d, box, [(0.35, 0.50 + k * 0.06), (0.63, 0.50 + k * 0.06)], col=INK2, w=1, a=140)
    poly(d, box, [(0.44, 0.30), (0.52, 0.30), (0.52, 0.48), (0.48, 0.44), (0.44, 0.48)],
         fill=(198, 176, 132), outline=INK, w=2, a=205)


def brush_rack(d, box):
    """笔架：三峰架，搁两支笔。"""
    line(d, box, [(0.12, 0.80), (0.88, 0.80)], col=(140, 120, 96), w=3, a=195)
    # 架身：一道横托，三个峰
    line(d, box, [(0.22, 0.68), (0.78, 0.68)], col=(150, 132, 104), w=4, a=200)
    for k, x in enumerate((0.36, 0.50, 0.64)):
        poly(d, box, [(x - 0.075, 0.68), (x, 0.550), (x + 0.075, 0.68)],
             fill=(198, 188, 168), outline=INK, w=2, a=205)
    # 两支笔：杆斜搁在峰间，笔头朝左下
    for k, (bx, by, tx, ty) in enumerate(((0.30, 0.60, 0.66, 0.44), (0.34, 0.66, 0.72, 0.50))):
        line(d, box, [(bx, by), (tx, ty)], col=(150, 128, 100), w=3, a=210)
        line(d, box, [(bx, by), (bx - 0.04, by + 0.055)], col=(60, 58, 56), w=3, a=215)
        ellipse(d, box, bx - 0.048, by + 0.070, 0.016, 0.024, fill=(58, 56, 54), outline=None, w=0, a=220)


def hall_wind(d, box):
    """薰风生殿阁。"""
    poly(d, box, [(0.40, 0.52), (0.60, 0.52), (0.66, 0.34), (0.34, 0.34)], fill=(214, 202, 178), outline=INK, w=2, a=210)
    poly(d, box, [(0.30, 0.34), (0.70, 0.34), (0.50, 0.22)], fill=(180, 164, 130), outline=INK, w=2, a=210)
    for x in (0.42, 0.50, 0.58):
        line(d, box, [(x, 0.52), (x, 0.78)], col=(146, 126, 100), w=3, a=200)
    for k in range(4):
        pts = [(0.14, 0.36 + k * 0.10), (0.24, 0.33 + k * 0.10), (0.32, 0.36 + k * 0.10)]
        line(d, box, pts, col=(150, 176, 178), w=2, a=150 - k * 10)


def moon_tower(d, box):
    """皓月照楼台。"""
    poly(d, box, [(0.34, 0.46), (0.66, 0.46), (0.66, 0.78), (0.34, 0.78)], fill=(206, 196, 174), outline=INK, w=2, a=210)
    line(d, box, [(0.50, 0.46), (0.50, 0.78)], col=(146, 126, 100), w=2, a=170)
    for y in (0.56, 0.68):
        line(d, box, [(0.34, y), (0.66, y)], col=(146, 126, 100), w=2, a=170)
    ellipse(d, box, 0.78, 0.30, 0.055, 0.055, fill=(240, 232, 198), outline=(202, 192, 156), w=2, a=215)
    for k in range(3):
        line(d, box, [(0.70, 0.42 + k * 0.06), (0.66, 0.46 + k * 0.06)], col=(190, 186, 168), w=1, a=110)


def autumn_sun(d, box):
    """赫赫丽天秋日。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=INK2, w=1, a=100)
    ellipse(d, box, 0.50, 0.42, 0.115, 0.115, fill=(226, 176, 112), outline=(190, 140, 80), w=2, a=220)
    for k in range(12):
        ang = k * math.pi / 6
        line(d, box, [(0.50 + 0.135 * math.cos(ang), 0.42 + 0.135 * math.sin(ang)),
                      (0.50 + 0.195 * math.cos(ang), 0.42 + 0.195 * math.sin(ang))],
             col=(192, 148, 96), w=2, a=180)


def spring_thunder(d, box):
    """轰轰出地春雷。"""
    line(d, box, [(0.08, 0.72), (0.92, 0.72)], col=(150, 160, 150), w=1, a=110)
    for k, (cx, cy, r) in enumerate(((0.36, 0.34, 0.10), (0.52, 0.28, 0.12), (0.70, 0.35, 0.09))):
        ellipse(d, box, cx, cy, r * 1.5, r, fill=(176, 178, 176), outline=INK, w=2, a=195)
    line(d, box, [(0.52, 0.40), (0.46, 0.52), (0.54, 0.52), (0.44, 0.72)], col=(214, 168, 106), w=3, a=225)
    line(d, box, [(0.30, 0.66), (0.30, 0.72)], col=(176, 178, 176), w=2, a=170)
    line(d, box, [(0.72, 0.64), (0.72, 0.72)], col=(176, 178, 176), w=2, a=170)


def song_stage(d, box):
    """歌台：台上一人按拍而歌。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=(140, 120, 96), w=3, a=195)
    poly(d, box, [(0.22, 0.72), (0.78, 0.72), (0.74, 0.64), (0.26, 0.64)], fill=(206, 194, 170), outline=INK, w=2, a=210)
    figure(d, box, 0.50, 0.50, 1.05)
    for k in range(3):
        pts = [(0.66 + k * 0.02, 0.44), (0.78 + k * 0.02, 0.40), (0.86 + k * 0.02, 0.44)]
        line(d, box, pts, col=(150, 156, 150), w=1, a=120)


def dance_hall(d, box):
    """舞馆：一人扬袖而舞。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=(140, 120, 96), w=3, a=195)
    poly(d, box, [(0.24, 0.74), (0.76, 0.74), (0.72, 0.66), (0.28, 0.66)], fill=(206, 194, 170), outline=INK, w=2, a=205)
    ellipse(d, box, 0.48, 0.44, 0.024, 0.026, fill=(238, 232, 218), outline=INK, w=2, a=215)
    poly(d, box, [(0.455, 0.468), (0.505, 0.468), (0.545, 0.560), (0.555, 0.660), (0.405, 0.660), (0.415, 0.560)],
         fill=(176, 192, 200), outline=INK, w=2, a=210)
    for k in range(3):
        line(d, box, [(0.44 + k * 0.03, 0.560), (0.42 + k * 0.03, 0.655)], col=(140, 158, 168), w=1, a=150)
    # 扬起的双袖
    for sgn, pts in ((-1, [(0.455, 0.500), (0.380, 0.470), (0.300, 0.520), (0.255, 0.575)]),
                     (1, [(0.505, 0.500), (0.580, 0.455), (0.660, 0.500), (0.720, 0.560)])):
        line(d, box, pts, col=(180, 196, 204), w=4, a=205)


def crabapple_rain(d, box):
    """春棠经雨放：垂丝海棠，雨中花正开。"""
    line(d, box, [(0.14, 0.78), (0.78, 0.56)], col=(126, 104, 78), w=3, a=205)
    for k, (x, y, sc) in enumerate(((0.30, 0.60, 1.0), (0.46, 0.52, 0.9), (0.62, 0.44, 0.8))):
        line(d, box, [(x, y + 0.05), (x + 0.004, y - 0.03)], col=(130, 146, 116), w=2, a=185)
        for j in range(5):
            ang = j * 2 * math.pi / 5 - 0.4
            ellipse(d, box, x + 0.044 * sc * math.cos(ang), y + 0.036 * sc * math.sin(ang),
                    0.030 * sc, 0.026 * sc, fill=(228, 182, 176), outline=(180, 134, 128), w=1, a=195)
        ellipse(d, box, x, y, 0.014 * sc, 0.012 * sc, fill=(214, 188, 140), outline=None, w=0, a=200)
    for k in range(7):
        line(d, box, [(0.20 + k * 0.10, 0.26), (0.17 + k * 0.10, 0.44)], col=(144, 172, 178), w=1, a=120)


def chrys_frost(d, box):
    """秋菊傲霜开。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=(140, 120, 96), w=3, a=195)
    for k, x in enumerate((0.34, 0.50, 0.66)):
        line(d, box, [(x, 0.56 + 0.02 * k), (x, 0.80)], col=(120, 140, 108), w=2, a=180)
        for j in range(8):
            ang = j * math.pi / 4
            ellipse(d, box, x + 0.05 * math.cos(ang), 0.54 + 0.02 * k + 0.042 * math.sin(ang),
                    0.022, 0.018, fill=(216, 180, 120), outline=(170, 138, 88), w=1, a=185)
    for k in range(8):
        line(d, box, [(0.20 + k * 0.09, 0.30), (0.22 + k * 0.09, 0.30)], col=(150, 156, 160), w=2, a=170)


def yu_moon_stool(d, box):
    """月满庾楼，据胡床而可玩。"""
    tower(d, box, "楼")
    ellipse(d, box, 0.80, 0.26, 0.062, 0.062, fill=(240, 232, 198), outline=(202, 192, 156), w=2, a=220)
    # 胡床
    line(d, box, [(0.62, 0.70), (0.74, 0.82)], col=(146, 126, 100), w=2, a=190)
    line(d, box, [(0.74, 0.70), (0.62, 0.82)], col=(146, 126, 100), w=2, a=190)
    line(d, box, [(0.60, 0.68), (0.76, 0.68)], col=(146, 126, 100), w=3, a=195)


def tang_drum(d, box):
    """花开唐苑，轰羯鼓以奚催：一面羯鼓，两枝鼓杖，花已开。"""
    line(d, box, [(0.08, 0.80), (0.92, 0.80)], col=(140, 120, 96), w=3, a=195)
    # 鼓：侧放的两面鼓
    poly(d, box, [(0.26, 0.56), (0.50, 0.52), (0.52, 0.66), (0.28, 0.70)], fill=(170, 138, 106), outline=INK, w=2, a=215)
    ellipse(d, box, 0.505, 0.59, 0.020, 0.070, fill=(206, 190, 168), outline=INK, w=2, a=210)
    ellipse(d, box, 0.275, 0.63, 0.018, 0.068, fill=(196, 178, 156), outline=INK, w=2, a=205)
    # 鼓架
    line(d, box, [(0.28, 0.70), (0.24, 0.80)], col=(146, 126, 100), w=3, a=190)
    line(d, box, [(0.52, 0.66), (0.56, 0.80)], col=(146, 126, 100), w=3, a=190)
    # 鼓杖两支
    line(d, box, [(0.58, 0.44), (0.46, 0.58)], col=(180, 150, 112), w=3, a=200)
    line(d, box, [(0.64, 0.48), (0.52, 0.62)], col=(180, 150, 112), w=3, a=195)
    # 催开的花
    for k, (x, y) in enumerate(((0.72, 0.44), (0.82, 0.52), (0.74, 0.60))):
        for j in range(5):
            ang = j * 2 * math.pi / 5
            ellipse(d, box, x + 0.030 * math.cos(ang), y + 0.026 * math.sin(ang),
                    0.022, 0.020, fill=(226, 180, 174), outline=(180, 134, 128), w=1, a=190)
        ellipse(d, box, x, y, 0.010, 0.010, fill=(214, 188, 140), outline=None, w=0, a=200)


def ivory_chopsticks(d, box, cup=False):
    """象箸／犀杯。"""
    line(d, box, [(0.10, 0.80), (0.90, 0.80)], col=(140, 120, 96), w=3, a=195)
    if cup:
        poly(d, box, [(0.34, 0.42), (0.66, 0.42), (0.61, 0.70), (0.39, 0.70)],
             fill=(150, 138, 116), outline=INK, w=2, a=215)
        line(d, box, [(0.39, 0.435), (0.61, 0.435)], col=(216, 206, 184), w=2, a=180)
        # 杯耳（犀角形），贴在杯身右侧
        poly(d, box, [(0.615, 0.470), (0.700, 0.500), (0.690, 0.560), (0.605, 0.545)],
             fill=(206, 198, 176), outline=INK, w=2, a=205)
    else:
        for k in ((0.42, 0.28, 0.50, 0.72), (0.50, 0.30, 0.58, 0.70)):
            x0, y0, x1, y1 = k
            poly(d, box, [(x0 - 0.008, y0), (x0 + 0.008, y0), (x1 + 0.008, y1), (x1 - 0.008, y1)],
                 fill=(246, 242, 226), outline=(70, 66, 60), w=2, a=225)


def bud(d, box):
    """花蓓蕾：三枚含苞未放。"""
    line(d, box, [(0.12, 0.78), (0.86, 0.56)], col=(120, 140, 108), w=2, a=190)
    for k, (x, y) in enumerate(((0.34, 0.66), (0.52, 0.58), (0.68, 0.50))):
        line(d, box, [(x, y - 0.02), (x, y + 0.14)], col=(120, 140, 108), w=2, a=185)
        ellipse(d, box, x, y, 0.034, 0.048, fill=(212, 168, 166), outline=(166, 122, 120), w=2, a=200)
        # 外瓣两笔，包着
        line(d, box, [(x - 0.026, y + 0.030), (x - 0.008, y - 0.040)], col=(166, 122, 120), w=1, a=175)
        line(d, box, [(x + 0.026, y + 0.030), (x + 0.008, y - 0.040)], col=(166, 122, 120), w=1, a=175)
        # 萼
        poly(d, box, [(x, y + 0.044), (x - 0.022, y + 0.066), (x + 0.022, y + 0.066)],
             fill=(132, 152, 118), outline=(100, 118, 94), w=1, a=185)


def grass_root(d, box):
    """草根荄：草上见叶，下见根。"""
    line(d, box, [(0.08, 0.56), (0.92, 0.56)], col=(160, 146, 120), w=2, a=200)
    for k in range(5):
        x = 0.30 + k * 0.10
        line(d, box, [(x, 0.56), (x - 0.02, 0.34)], col=(120, 144, 108), w=2, a=190)
        line(d, box, [(x, 0.56), (x + 0.02, 0.36)], col=(120, 144, 108), w=2, a=190)
        line(d, box, [(x, 0.56), (x - 0.01 + 0.02 * (k % 2), 0.74)], col=(150, 130, 100), w=2, a=185)


def soft_grass(d, box):
    """平展青茵：野外茸茸软草。"""
    for k, (base, amp) in enumerate([(0.46, 0.05), (0.60, 0.06), (0.74, 0.07)]):
        pts = [(0.0, 0.90)]
        for i in range(15):
            u = i / 14
            pts.append((u, base - amp * math.sin(u * 4.1 + k)))
        pts.append((1.0, 0.90))
        poly(d, box, pts, fill=(150, 172, 128), outline=None, w=1, a=30 + k * 12)
    for k in range(14):
        x = 0.10 + k * 0.06
        line(d, box, [(x, 0.78), (x - 0.01, 0.66)], col=(118, 140, 106), w=1, a=130)


def shade_locust(d, box):
    """高张翠幄：庭前郁郁凉槐。"""
    line(d, box, [(0.10, 0.84), (0.90, 0.84)], col=INK2, w=1, a=110)
    line(d, box, [(0.50, 0.84), (0.50, 0.50)], col=(130, 108, 82), w=6, a=210)
    for k, (r, a0) in enumerate([(0.28, 40), (0.20, 60), (0.13, 70)]):
        pts = [(0.50 + 0.34 * math.cos(t * math.pi / 8 + 0.2), 0.42 - 0.30 * math.sin(t * math.pi / 8 + 0.2))
               for t in range(9)]
        poly(d, box, [(0.22, 0.44)] + pts + [(0.78, 0.46), (0.50, 0.56)],
             fill=(126, 148, 116), outline=None, w=1, a=a0)
    poly(d, box, [(0.34, 0.82), (0.66, 0.82), (0.62, 0.86), (0.38, 0.86)], fill=(176, 152, 120), outline=None, w=0, a=60)



def beast(d, box, fill, legs=(0.415, 0.470, 0.590, 0.645), horn=None, tail_col=None):
    """四足兽：身为椭圆，颈短头小，四足着地。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=125)
    for x in legs:
        line(d, box, [(x, 0.660), (x, 0.800)], col=INK, w=3, a=205)
    ellipse(d, box, 0.520, 0.600, 0.160, 0.086, fill=fill, outline=INK, w=2, a=232)
    # 颈：自胸前斜上，接到头
    poly(d, box, [(0.372, 0.640), (0.352, 0.548), (0.310, 0.522), (0.300, 0.632), (0.360, 0.672)],
         fill=fill, outline=INK, w=2, a=232)
    ellipse(d, box, 0.300, 0.520, 0.056, 0.044, fill=fill, outline=INK, w=2, a=232)
    # 口吻
    poly(d, box, [(0.258, 0.512), (0.238, 0.524), (0.262, 0.548)], fill=fill, outline=INK, w=1, a=225)
    ellipse(d, box, 0.286, 0.508, 0.008, 0.008, fill=(28, 26, 24), a=235)


def xiezhi(d, box):
    """獬豸：独角神羊，触不正者。"""
    beast(d, box, (232, 226, 212))
    poly(d, box, [(0.296, 0.478), (0.274, 0.472), (0.240, 0.356), (0.262, 0.364)],
         fill=(172, 154, 118), outline=INK, w=2, a=232)
    line(d, box, [(0.680, 0.588), (0.742, 0.628), (0.768, 0.556)], col=INK2, w=2, a=170)


def qilin_s(d, box):
    """麒麟：独角、鳞身、四蹄。"""
    beast(d, box, (210, 194, 164))
    poly(d, box, [(0.296, 0.478), (0.276, 0.472), (0.250, 0.372), (0.268, 0.380)],
         fill=(188, 168, 116), outline=INK, w=2, a=232)
    for k in range(5):
        ellipse(d, box, 0.462 + k * 0.042, 0.578, 0.014, 0.010,
                fill=None, outline=(148, 128, 96), w=1, a=170)
    for x in (0.415, 0.470, 0.590, 0.645):
        line(d, box, [(x - 0.014, 0.800), (x + 0.014, 0.800)], col=INK, w=2, a=200)
    line(d, box, [(0.680, 0.588), (0.744, 0.636), (0.770, 0.558)], col=(168, 148, 96), w=3, a=215)


def hound(d, box):
    """韩卢：天下疾犬，头尖尾高举。"""
    beast(d, box, (106, 96, 88))
    poly(d, box, [(0.300, 0.478), (0.282, 0.450), (0.318, 0.474)], fill=(96, 86, 80), outline=INK, w=2, a=220)
    line(d, box, [(0.680, 0.596), (0.748, 0.470), (0.776, 0.498)], col=(106, 96, 88), w=4, a=220)
    line(d, box, [(0.680, 0.596), (0.748, 0.470)], col=INK, w=1, a=160)


def goose_letter(d, box):
    """苏雁：雁足系帛书，飞归汉廷。"""
    line(d, box, [(0.10, 0.84), (0.90, 0.84)], col=(150, 160, 150), w=1, a=80)
    # 身与翅
    ellipse(d, box, 0.520, 0.560, 0.130, 0.062, fill=(232, 228, 216), outline=INK, w=2, a=225)
    poly(d, box, [(0.430, 0.545), (0.520, 0.478), (0.612, 0.545), (0.520, 0.520)],
         fill=(222, 216, 202), outline=INK, w=2, a=210)
    # 长颈与头
    line(d, box, [(0.640, 0.545), (0.700, 0.400)], col=INK2, w=4, a=215)
    ellipse(d, box, 0.712, 0.386, 0.034, 0.028, fill=(236, 232, 220), outline=INK, w=2, a=225)
    poly(d, box, [(0.740, 0.382), (0.772, 0.392), (0.740, 0.402)], fill=(206, 168, 108), outline=INK, w=1, a=215)
    ellipse(d, box, 0.704, 0.378, 0.006, 0.006, fill=(30, 28, 26), a=235)
    # 立水
    for k in range(2):
        line(d, box, [(0.470 + k * 0.05, 0.620), (0.470 + k * 0.05, 0.700)], col=(206, 148, 96), w=2, a=200)
    # 足上帛书
    poly(d, box, [(0.505, 0.690), (0.560, 0.686), (0.562, 0.756), (0.507, 0.760)],
         fill=(244, 238, 220), outline=(156, 146, 128), w=2, a=225)
    line(d, box, [(0.516, 0.712), (0.552, 0.712)], col=INK2, w=1, a=150)
    line(d, box, [(0.516, 0.734), (0.552, 0.734)], col=INK2, w=1, a=150)


def hat(d, box):
    """弹冠：进贤冠置案，拂去浮尘。"""
    line(d, box, [(0.18, 0.760), (0.82, 0.760)], col=INK2, w=2, a=185)
    poly(d, box, [(0.395, 0.760), (0.605, 0.760), (0.660, 0.735), (0.340, 0.735)],
         fill=(200, 190, 172), outline=INK, w=2, a=225)
    poly(d, box, [(0.415, 0.735), (0.585, 0.735), (0.545, 0.520), (0.455, 0.520)],
         fill=(92, 88, 84), outline=INK, w=2, a=235)
    poly(d, box, [(0.455, 0.520), (0.545, 0.520), (0.560, 0.480), (0.440, 0.480)],
         fill=(76, 72, 68), outline=INK, w=2, a=235)
    line(d, box, [(0.455, 0.478), (0.455, 0.392)], col=INK, w=2, a=215)
    line(d, box, [(0.545, 0.478), (0.545, 0.392)], col=INK, w=2, a=215)
    for k in range(3):
        line(d, box, [(0.690 + k * 0.018, 0.560 + k * 0.020), (0.760 + k * 0.020, 0.640 + k * 0.014)],
             col=INK2, w=1, a=110)


def seal_ribbon(d, box):
    """结绶：系印之丝带。"""
    poly(d, box, [(0.320, 0.520), (0.480, 0.520), (0.480, 0.690), (0.320, 0.690)],
         fill=(198, 176, 138), outline=INK, w=2, a=232)
    for k in range(3):
        line(d, box, [(0.352, 0.560 + k * 0.042), (0.450, 0.560 + k * 0.042)], col=INK2, w=1, a=150)
    for k, x in enumerate((0.505, 0.545)):
        line(d, box, [(0.480, 0.612), (x + 0.060, 0.470), (x + 0.086, 0.740)],
             col=(152, 104, 96), w=4, a=225)
        line(d, box, [(0.480, 0.612), (x + 0.060, 0.470), (x + 0.086, 0.740)],
             col=INK, w=1, a=140)
    line(d, box, [(0.500, 0.690), (0.640, 0.720)], col=(152, 104, 96), w=3, a=200)



def _willow_at(d, box, x, top, spread=0.34, fall=0.30, a_=190):
    """一株垂柳：干直立，枝条自冠部散出、垂落，长短不一。"""
    line(d, box, [(x, 0.836), (x, top + 0.03)], col=(96, 88, 78), w=4, a=218)
    # 冠：一团柔绿，压住枝条散出的点
    random.seed(43)
    for k in range(11):
        ang = 2 * math.pi * k / 11
        ellipse(d, box, x + spread * 0.42 * math.cos(ang), top + 0.010 + 0.055 * math.sin(ang),
                spread * 0.30, 0.030, fill=(172, 186, 148), outline=None, w=0, a=175)
    random.seed(41)
    for k in range(8):
        u = (k / 7.0 - 0.5) * 2.0
        drift = u * spread * (0.75 + 0.25 * random.random())
        y_end = top + fall * (0.70 + 0.55 * random.random())
        xm = x + drift * 0.55
        ym = top + fall * (0.30 + 0.20 * random.random())
        line(d, box, [(x + u * spread * 0.30, top + 0.030 + 0.012 * abs(u)), (xm, ym), (x + drift, y_end)],
             col=(128, 148, 110), w=2, a=a_)
        for j in range(4):
            ellipse(d, box, x + drift + (j - 1.5) * 0.015, y_end + 0.018 * j,
                    0.009, 0.0045, fill=(150, 168, 126), outline=None, w=0, a=a_)

def willow_pond(d, box):
    """柳塘生细浪。"""
    for k, (y, a_) in enumerate([(0.78, 185), (0.84, 165), (0.90, 145)]):
        for j in range(3):
            line(d, box, [(0.08 + j * 0.30, y), (0.24 + j * 0.30, y + 0.012)],
                 col=(140, 160, 152), w=2, a=a_)
    _willow_at(d, box, 0.320, 0.390, spread=0.36, fall=0.34)


def pine_bamboo(d, box):
    """松筠同傲岁：左松右竹。"""
    line(d, box, [(0.10, 0.830), (0.90, 0.830)], col=INK2, w=1, a=130)
    # 松，取左半
    line(d, box, [(0.28, 0.826), (0.30, 0.520)], col=(104, 88, 72), w=5, a=225)
    for k, (dx, dy, r) in enumerate([(-0.10, -0.06, 0.11), (0.06, -0.14, 0.10), (-0.02, -0.22, 0.09)]):
        for j in range(3):
            poly(d, box, [(0.30 + dx - r, 0.520 + dy + 0.02 * j),
                          (0.30 + dx, 0.512 + dy - 0.02 + 0.02 * j),
                          (0.30 + dx + r, 0.520 + dy + 0.02 * j)],
                 fill=(112, 134, 108), outline=None, w=0, a=205)
    # 竹，取右半
    for k in range(3):
        x = 0.640 + k * 0.070
        line(d, box, [(x, 0.826), (x + 0.020, 0.300)], col=(122, 146, 106), w=3, a=215)
        for j in range(5):
            y = 0.380 + j * 0.110
            line(d, box, [(x + 0.018, y), (x + 0.110, y - 0.060)], col=(126, 152, 108), w=2, a=195)
            line(d, box, [(x + 0.018, y + 0.008), (x - 0.070, y - 0.048)], col=(126, 152, 108), w=2, a=180)


def blossom_willow(d, box):
    """花柳各争春。"""
    line(d, box, [(0.10, 0.840), (0.90, 0.840)], col=INK2, w=1, a=125)
    # 柳，右半
    _willow_at(d, box, 0.720, 0.400, spread=0.30, fall=0.30, a_=185)
    # 花，左半
    line(d, box, [(0.240, 0.838), (0.226, 0.660)], col=(112, 100, 84), w=3, a=210)
    for k, (x, y, r_) in enumerate([(0.180, 0.600, 0.070), (0.300, 0.560, 0.060), (0.230, 0.470, 0.052)]):
        for j in range(5):
            ang = 2 * math.pi * j / 5 - math.pi / 2
            ellipse(d, box, x + r_ * math.cos(ang) * 0.86, y + r_ * math.sin(ang) * 0.86,
                    r_ * 0.52, r_ * 0.46, fill=(206, 160, 152), outline=(172, 128, 120), w=1, a=215)
        ellipse(d, box, x, y, r_ * 0.26, r_ * 0.22, fill=(214, 186, 120), outline=None, w=0, a=210)


def flame(d, box):
    """火：炉上一焰。"""
    line(d, box, [(0.28, 0.800), (0.72, 0.800)], col=INK2, w=3, a=200)
    poly(d, box, [(0.30, 0.800), (0.34, 0.740), (0.66, 0.740), (0.70, 0.800)],
         fill=(188, 176, 156), outline=INK, w=2, a=215)
    poly(d, box, [(0.500, 0.740), (0.442, 0.632), (0.470, 0.560), (0.500, 0.452),
                  (0.540, 0.520), (0.566, 0.596), (0.552, 0.686), (0.526, 0.740)],
         fill=(212, 148, 100), outline=(158, 100, 68), w=2, a=222)
    poly(d, box, [(0.500, 0.716), (0.478, 0.640), (0.492, 0.576), (0.508, 0.540),
                  (0.522, 0.600), (0.520, 0.680)],
         fill=(236, 200, 136), outline=None, w=0, a=205)


def sun_peak(d, box):
    """日观：泰山绝顶观日。"""
    line(d, box, [(0.06, 0.840), (0.94, 0.840)], col=INK2, w=1, a=130)
    # 先日，后山，日自山后出
    for k in range(7):
        ang = math.pi + k * math.pi / 6.0
        line(d, box, [(0.240 + 0.150 * math.cos(ang), 0.560 + 0.150 * math.sin(ang)),
                      (0.240 + 0.200 * math.cos(ang), 0.560 + 0.200 * math.sin(ang))],
             col=(216, 186, 140), w=1, a=120)
    ellipse(d, box, 0.240, 0.560, 0.070, 0.070, fill=(230, 214, 172), outline=(196, 176, 132), w=2, a=215)
    poly(d, box, [(0.060, 0.840), (0.300, 0.560), (0.400, 0.640), (0.480, 0.430),
                  (0.600, 0.620), (0.700, 0.520), (0.940, 0.840)],
         fill=(176, 186, 166), outline=INK, w=2, a=205)
    line(d, box, [(0.480, 0.430), (0.480, 0.330)], col=INK2, w=1, a=150)


def gorge_water(d, box):
    """滔滔三峡水：两山夹一江。"""
    line(d, box, [(0.06, 0.840), (0.94, 0.840)], col=INK2, w=1, a=125)
    poly(d, box, [(0.060, 0.790), (0.180, 0.400), (0.320, 0.760), (0.320, 0.790)],
         fill=(176, 186, 166), outline=INK, w=2, a=205)
    poly(d, box, [(0.680, 0.790), (0.820, 0.360), (0.940, 0.790)],
         fill=(176, 186, 166), outline=INK, w=2, a=205)
    for k, (y, a_) in enumerate([(0.782, 200), (0.812, 180), (0.836, 160), (0.856, 140)]):
        line(d, box, [(0.300, y), (0.700, y + 0.004)], col=(150, 168, 168), w=2, a=a_)
    for k in range(3):
        ellipse(d, box, 0.400 + k * 0.100, 0.818, 0.030, 0.010, fill=(240, 240, 236),
                outline=None, w=0, a=150)


def bridge(d, box):
    """天津桥：跨水之桥。"""
    for k, (y, a) in enumerate([(0.74, 195), (0.81, 170), (0.87, 150)]):
        line(d, box, [(0.06, y - 0.01 * k), (0.94, y + 0.01)], col=(140, 152, 150), w=2, a=a)
    poly(d, box, [(0.08, 0.680), (0.24, 0.560), (0.50, 0.512), (0.76, 0.560), (0.92, 0.680)],
         fill=(200, 190, 172), outline=INK, w=2, a=222)
    line(d, box, [(0.08, 0.680), (0.24, 0.566), (0.50, 0.522), (0.76, 0.566), (0.92, 0.680)],
         col=INK, w=3, a=215)
    for x, y in ((0.22, 0.612), (0.36, 0.560), (0.50, 0.548), (0.64, 0.560), (0.78, 0.612)):
        line(d, box, [(x, y), (x, y - 0.058)], col=INK, w=2, a=195)
    for x in (0.36, 0.64):
        line(d, box, [(x, 0.545), (x, 0.430)], col=INK, w=2, a=185)


def ice_floes(d, box):
    """一溪冰：冰浮水面。"""
    for k in range(4):
        y = 0.48 + k * 0.10
        line(d, box, [(0.06, y), (0.94, y + 0.01)], col=(150, 160, 158), w=2, a=150)
    random.seed(21)
    for k in range(5):
        x = 0.20 + (k % 3) * 0.26 + random.randint(-6, 6) / 100.0
        y = 0.54 + (k // 3) * 0.16
        poly(d, box, [(x, y), (x + 0.14, y - 0.025), (x + 0.21, y + 0.03), (x + 0.06, y + 0.045)],
             fill=(232, 238, 238), outline=(176, 186, 188), w=2, a=225)



def scroll(d, box, col=(236, 228, 208)):
    """经卷：一卷摊开的书。"""
    line(d, box, [(0.10, 0.780), (0.90, 0.780)], col=INK2, w=1, a=120)
    poly(d, box, [(0.22, 0.330), (0.78, 0.330), (0.78, 0.726), (0.22, 0.726)],
         fill=col, outline=INK, w=2, a=225)
    for k in range(7):
        line(d, box, [(0.27, 0.376 + k * 0.050), (0.72, 0.376 + k * 0.050)], col=INK2, w=1, a=120)
    for x in (0.16, 0.84):
        line(d, box, [(x, 0.300), (x, 0.756)], col=(150, 120, 96), w=4, a=210)


def talisman(d, box, marks=3):
    """灵符：黄纸朱笔，笔画作篆。"""
    line(d, box, [(0.12, 0.800), (0.88, 0.800)], col=INK2, w=1, a=120)
    poly(d, box, [(0.360, 0.230), (0.640, 0.230), (0.640, 0.790), (0.360, 0.790)],
         fill=(230, 210, 158), outline=(150, 120, 80), w=2, a=232)
    for k in range(6):
        y = 0.280 + k * 0.082
        poly(d, box, [(0.500, y - 0.030), (0.560, y - 0.012), (0.545, y + 0.010), (0.560, y + 0.030)],
             fill=None, outline=(152, 58, 48), w=2, a=215)
        line(d, box, [(0.500, y - 0.030), (0.440, y + 0.006), (0.466, y + 0.028)],
             col=(152, 58, 48), w=2, a=215)
    line(d, box, [(0.500, 0.250), (0.500, 0.770)], col=(152, 58, 48), w=1, a=150)


def leek(d, box):
    """烹早韭：一畦春韭。"""
    poly(d, box, [(0.10, 0.820), (0.90, 0.820), (0.86, 0.790), (0.14, 0.790)],
         fill=(196, 184, 156), outline=(150, 138, 112), w=1, a=210)
    for k in range(11):
        x = 0.200 + k * 0.058
        h = 0.300 + 0.040 * ((k * 5) % 4) / 3.0
        line(d, box, [(x, 0.790), (x + 0.012, h)], col=(118, 146, 96), w=4, a=222)
        line(d, box, [(x + 0.014, h), (x + 0.020, h - 0.050)], col=(96, 122, 80), w=2, a=200)
    line(d, box, [(0.14, 0.790), (0.86, 0.790)], col=(150, 138, 112), w=2, a=185)


def celery(d, box):
    """剪春芹：芹有分叉的叶。"""
    line(d, box, [(0.14, 0.800), (0.86, 0.800)], col=(150, 140, 110), w=2, a=170)
    for k, x in enumerate((0.38, 0.52, 0.66)):
        line(d, box, [(x, 0.790), (x + 0.010, 0.360)], col=(128, 154, 108), w=3, a=215)
        for j in range(2):
            for m in range(2):
                line(d, box, [(x + 0.010, 0.400 + j * 0.060),
                              (x + 0.010 + (0.055 if m == 0 else -0.045), 0.330 + j * 0.055)],
                     col=(120, 148, 104), w=2, a=200)


def water_clock(d, box):
    """宫漏：铜壶滴漏。"""
    line(d, box, [(0.14, 0.800), (0.86, 0.800)], col=INK2, w=1, a=125)
    poly(d, box, [(0.34, 0.440), (0.66, 0.440), (0.70, 0.780), (0.30, 0.780)],
         fill=(150, 140, 120), outline=INK, w=2, a=225)
    poly(d, box, [(0.40, 0.320), (0.60, 0.320), (0.62, 0.440), (0.38, 0.440)],
         fill=(160, 150, 128), outline=INK, w=2, a=220)
    ellipse(d, box, 0.500, 0.318, 0.075, 0.030, fill=(150, 140, 120), outline=INK, w=2, a=220)
    # 箭尺
    line(d, box, [(0.500, 0.300), (0.500, 0.130)], col=(184, 168, 138), w=4, a=225)
    for k in range(5):
        line(d, box, [(0.478, 0.150 + k * 0.030), (0.522, 0.150 + k * 0.030)], col=INK2, w=1, a=150)
    # 滴
    for k in range(3):
        ellipse(d, box, 0.500, 0.240 + k * 0.045, 0.006, 0.010, fill=(150, 168, 168), outline=None, w=0, a=180)



def paixiao(d, box):
    """鸾箫：排箫，长短管并列。"""
    line(d, box, [(0.14, 0.800), (0.86, 0.800)], col=INK2, w=1, a=120)
    for k in range(5):
        x = 0.400 + k * 0.055
        top = 0.300 + abs(2 - k) * 0.045
        line(d, box, [(x, 0.760), (x, top)], col=(206, 176, 126), w=5, a=228)
        line(d, box, [(x - 0.014, 0.760), (x + 0.014, 0.760)], col=INK, w=1, a=150)
        line(d, box, [(x - 0.014, top), (x + 0.014, top)], col=INK, w=1, a=150)
        ellipse(d, box, x, 0.640, 0.005, 0.009, fill=(90, 82, 72), outline=None, w=0, a=200)


def dual_que(d, box):
    """汉阙：双阙夹道，阙上陈书一卷。"""
    line(d, box, [(0.10, 0.810), (0.90, 0.810)], col=INK2, w=1, a=130)
    for x in (0.300, 0.700):
        poly(d, box, [(x - 0.085, 0.810), (x + 0.085, 0.810), (x + 0.070, 0.470), (x - 0.070, 0.470)],
             fill=(206, 196, 178), outline=INK, w=2, a=222)
        poly(d, box, [(x - 0.100, 0.470), (x + 0.100, 0.470), (x + 0.086, 0.428), (x - 0.086, 0.428)],
             fill=(186, 174, 154), outline=INK, w=2, a=220)
        poly(d, box, [(x - 0.070, 0.430), (x - 0.020, 0.430), (x - 0.020, 0.320), (x - 0.070, 0.320)],
             fill=(214, 202, 182), outline=INK, w=2, a=220)
    # 两阙之间一卷书
    poly(d, box, [(0.420, 0.560), (0.580, 0.560), (0.580, 0.700), (0.420, 0.700)],
         fill=(238, 230, 210), outline=INK, w=2, a=225)
    for k in range(2):
        line(d, box, [(0.440, 0.600 + k * 0.045), (0.560, 0.600 + k * 0.045)], col=INK2, w=1, a=150)


def tang_hall(d, box):
    """唐廷：金殿对策，丹墀列班。"""
    line(d, box, [(0.08, 0.820), (0.92, 0.820)], col=INK2, w=1, a=130)
    # 台基
    poly(d, box, [(0.140, 0.820), (0.860, 0.820), (0.840, 0.748), (0.160, 0.748)],
         fill=(206, 198, 180), outline=INK, w=2, a=220)
    poly(d, box, [(0.160, 0.748), (0.840, 0.748), (0.820, 0.700), (0.180, 0.700)],
         fill=(196, 186, 168), outline=INK, w=2, a=215)
    # 柱与墙
    for x in (0.240, 0.360, 0.640, 0.760):
        line(d, box, [(x, 0.700), (x, 0.400)], col=(150, 108, 92), w=5, a=222)
    poly(d, box, [(0.380, 0.700), (0.620, 0.700), (0.620, 0.420), (0.380, 0.420)],
         fill=(232, 226, 210), outline=INK, w=2, a=222)
    line(d, box, [(0.500, 0.420), (0.500, 0.700)], col=INK2, w=1, a=160)
    # 屋顶
    poly(d, box, [(0.180, 0.400), (0.820, 0.400), (0.740, 0.300), (0.260, 0.300)],
         fill=(184, 172, 152), outline=INK, w=2, a=225)
    line(d, box, [(0.180, 0.400), (0.140, 0.376)], col=INK, w=2, a=200)
    line(d, box, [(0.820, 0.400), (0.860, 0.376)], col=INK, w=2, a=200)
    # 丹墀上两人侍立
    for x in (0.320, 0.680):
        line(d, box, [(x, 0.820), (x, 0.760)], col=INK, w=3, a=200)
        ellipse(d, box, x, 0.744, 0.016, 0.014, fill=(96, 92, 84), outline=INK, w=1, a=210)



def flute(d, box):
    """凤笛：一支横笛。"""
    line(d, box, [(0.14, 0.800), (0.86, 0.800)], col=INK2, w=1, a=120)
    poly(d, box, [(0.14, 0.540), (0.86, 0.500), (0.86, 0.560), (0.14, 0.592)],
         fill=(216, 190, 146), outline=INK, w=2, a=228)
    for k in range(5):
        ellipse(d, box, 0.28 + k * 0.110, 0.556 - k * 0.006, 0.014, 0.008,
                fill=(96, 88, 78), outline=None, w=0, a=210)
    for k in range(2):
        line(d, box, [(0.74 + k * 0.030, 0.530), (0.74 + k * 0.030, 0.575)], col=(190, 120, 100), w=2, a=205)


def brush(d, box):
    """燕许笔：一支大笔。"""
    line(d, box, [(0.14, 0.800), (0.86, 0.800)], col=INK2, w=1, a=120)
    line(d, box, [(0.62, 0.180), (0.42, 0.640)], col=(150, 116, 86), w=8, a=225)
    poly(d, box, [(0.44, 0.620), (0.36, 0.740), (0.44, 0.660)], fill=(70, 66, 62), outline=INK, w=2, a=225)
    poly(d, box, [(0.62, 0.180), (0.68, 0.210), (0.60, 0.250)], fill=(206, 190, 152), outline=INK, w=2, a=215)


def deer(d, box):
    """鹿。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=125)
    line(d, box, [(0.400, 0.650), (0.400, 0.800)], col=INK, w=3, a=205)
    line(d, box, [(0.500, 0.650), (0.500, 0.800)], col=INK, w=3, a=205)
    line(d, box, [(0.640, 0.660), (0.640, 0.800)], col=INK, w=3, a=205)
    line(d, box, [(0.700, 0.660), (0.700, 0.800)], col=INK, w=3, a=205)
    ellipse(d, box, 0.560, 0.600, 0.150, 0.062, fill=(198, 164, 120), outline=INK, w=2, a=228)
    poly(d, box, [(0.404, 0.610), (0.372, 0.500), (0.342, 0.486), (0.330, 0.600), (0.386, 0.640)],
         fill=(198, 164, 120), outline=INK, w=2, a=228)
    ellipse(d, box, 0.342, 0.480, 0.046, 0.036, fill=(204, 170, 126), outline=INK, w=2, a=228)
    for k, u in enumerate((-0.020, 0.004)):
        line(d, box, [(0.348 + u, 0.450), (0.330 + u * 3, 0.352)], col=(150, 116, 86), w=2, a=210)
        line(d, box, [(0.336 + u * 3, 0.382), (0.310 + u * 3, 0.372)], col=(150, 116, 86), w=1, a=190)
    ellipse(d, box, 0.326, 0.472, 0.007, 0.007, fill=(28, 26, 24), a=230)



def star_crown(d, box):
    """星冠：道冠缀星。"""
    line(d, box, [(0.16, 0.790), (0.84, 0.790)], col=INK2, w=2, a=175)
    poly(d, box, [(0.340, 0.786), (0.660, 0.786), (0.640, 0.752), (0.360, 0.752)],
         fill=(150, 140, 126), outline=INK, w=2, a=225)
    poly(d, box, [(0.400, 0.752), (0.600, 0.752), (0.560, 0.430), (0.440, 0.430)],
         fill=(88, 84, 80), outline=INK, w=2, a=232)
    poly(d, box, [(0.440, 0.430), (0.560, 0.430), (0.522, 0.362), (0.478, 0.362)],
         fill=(74, 70, 66), outline=INK, w=2, a=232)
    for k, (x, y) in enumerate(((0.470, 0.700), (0.530, 0.650), (0.495, 0.560), (0.520, 0.480))):
        for j in range(4):
            ang = math.pi / 2 * j
            line(d, box, [(x, y), (x + 0.022 * math.cos(ang), y + 0.022 * math.sin(ang))],
                 col=(226, 218, 190), w=1, a=205)
        ellipse(d, box, x, y, 0.012, 0.012, fill=(232, 224, 196), outline=None, w=0, a=210)


def songbird(d, box, fill=(110, 128, 146), tail_col=None):
    """一只鸟：身、头、喙、翼、尾、足，一体相接。"""
    line(d, box, [(0.10, 0.790), (0.90, 0.790)], col=INK2, w=1, a=115)
    # 足
    for x in (0.500, 0.545):
        line(d, box, [(x, 0.660), (x, 0.790)], col=(170, 146, 110), w=2, a=200)
    ellipse(d, box, 0.540, 0.590, 0.135, 0.072, fill=fill, outline=INK, w=2, a=232)
    # 头
    ellipse(d, box, 0.390, 0.500, 0.052, 0.046, fill=fill, outline=INK, w=2, a=232)
    poly(d, box, [(0.348, 0.498), (0.296, 0.512), (0.348, 0.524)], fill=(200, 172, 118), outline=INK, w=1, a=220)
    ellipse(d, box, 0.374, 0.492, 0.008, 0.008, fill=(240, 236, 224), a=232)
    # 翼
    poly(d, box, [(0.470, 0.560), (0.640, 0.520), (0.660, 0.600), (0.500, 0.630)],
         fill=tail_col or fill, outline=INK, w=1, a=222)
    # 尾
    poly(d, box, [(0.665, 0.600), (0.820, 0.640), (0.826, 0.586), (0.672, 0.552)],
         fill=tail_col or fill, outline=INK, w=1, a=225)



def crow(d, box):
    """黑鸦。"""
    line(d, box, [(0.10, 0.820), (0.90, 0.820)], col=INK2, w=1, a=110)
    ellipse(d, box, 0.520, 0.540, 0.110, 0.055, fill=(58, 56, 58), outline=INK, w=2, a=232)
    ellipse(d, box, 0.380, 0.470, 0.048, 0.040, fill=(58, 56, 58), outline=INK, w=2, a=232)
    poly(d, box, [(0.340, 0.468), (0.290, 0.486), (0.344, 0.500)], fill=(120, 104, 84), outline=INK, w=1, a=215)
    ellipse(d, box, 0.372, 0.462, 0.007, 0.007, fill=(230, 226, 214), a=225)
    poly(d, box, [(0.470, 0.500), (0.600, 0.430), (0.640, 0.520), (0.520, 0.560)],
         fill=(52, 50, 54), outline=INK, w=2, a=225)
    line(d, box, [(0.630, 0.545), (0.740, 0.596)], col=(58, 56, 58), w=5, a=215)
    line(d, box, [(0.500, 0.592), (0.500, 0.720)], col=(96, 88, 78), w=2, a=195)
    line(d, box, [(0.560, 0.592), (0.560, 0.720)], col=(96, 88, 78), w=2, a=195)


def fan(d, box):
    """月扇：圆如满月之团扇。"""
    line(d, box, [(0.14, 0.800), (0.86, 0.800)], col=INK2, w=1, a=120)
    ellipse(d, box, 0.500, 0.500, 0.172, 0.236, fill=(242, 236, 220), outline=INK, w=2, a=228)
    ellipse(d, box, 0.500, 0.500, 0.146, 0.200, fill=None, outline=(196, 182, 156), w=1, a=180)
    for k in range(4):
        ang = math.pi / 4 + k * math.pi / 2
        line(d, box, [(0.500 + 0.048 * math.cos(ang), 0.500 + 0.062 * math.sin(ang)),
                      (0.500 + 0.140 * math.cos(ang), 0.500 + 0.192 * math.sin(ang))],
             col=INK2, w=1, a=130)
    line(d, box, [(0.500, 0.730), (0.500, 0.820)], col=(128, 100, 78), w=4, a=215)


def _willow_tree(d, box, x, top=0.400, spread=0.26, fall=0.30):
    """一株柳：干、四枝、垂条成帘。"""
    line(d, box, [(x, 0.836), (x + 0.010, top + 0.03)], col=(104, 92, 78), w=5, a=225)
    tips = []
    for u in (-1.0, -0.40, 0.40, 1.0):
        xa = x + u * spread * 0.62
        ya = top - 0.012 + 0.014 * abs(u)
        line(d, box, [(x, top + 0.05), (x + u * spread * 0.30, top - 0.008), (xa, ya)],
             col=(104, 92, 78), w=3, a=212)
        tips.append((xa, ya))
    # 冠：三团柔绿
    for (dx, dy, rx, ry) in ((-0.16, 0.010, 0.150, 0.052), (0.00, -0.012, 0.165, 0.058),
                             (0.16, 0.010, 0.145, 0.050), (-0.08, -0.030, 0.110, 0.040),
                             (0.09, -0.028, 0.105, 0.038)):
        ellipse(d, box, x + dx * spread / 0.26, top + dy, rx * spread / 0.26, ry,
                fill=(168, 184, 146), outline=None, w=0, a=175)
    random.seed(47)
    for (xa, ya) in tips:
        for j in range(4):
            dx = (j - 1.5) * 0.026 + 0.016 * random.uniform(-1, 1)
            ln = fall * (0.60 + 0.50 * random.random())
            line(d, box, [(xa, ya), (xa + dx * 0.45, ya + ln * 0.52),
                          (xa + dx, ya + ln * 0.94), (xa + dx - 0.006, ya + ln)],
                 col=(142, 162, 124), w=2, a=175)
            for xx in (0.40, 0.72):
                line(d, box, [(xa + dx * xx, ya + ln * xx),
                              (xa + dx * xx + 0.012, ya + ln * xx + 0.012)],
                     col=(150, 168, 130), w=1, a=165)


def willow_shore(d, box):
    """柳岸：水岸，两株垂柳。"""
    line(d, box, [(0.06, 0.726), (0.94, 0.726)], col=(182, 196, 182), w=6, a=115)
    line(d, box, [(0.04, 0.764), (0.96, 0.764)], col=INK2, w=1, a=120)
    _willow_tree(d, box, 0.300, top=0.430, spread=0.24, fall=0.30)
    _willow_tree(d, box, 0.700, top=0.500, spread=0.20, fall=0.26)


def peach_spring(d, box):
    """桃源：桃树临水，落英浮波。"""
    line(d, box, [(0.06, 0.756), (0.94, 0.756)], col=(196, 206, 196), w=7, a=115)
    line(d, box, [(0.04, 0.792), (0.96, 0.792)], col=INK2, w=1, a=110)
    line(d, box, [(0.500, 0.792), (0.470, 0.560), (0.430, 0.440)], col=(122, 100, 76), w=5, a=222)
    line(d, box, [(0.472, 0.578), (0.640, 0.500), (0.720, 0.470)], col=(122, 100, 76), w=4, a=215)
    line(d, box, [(0.452, 0.640), (0.300, 0.520), (0.230, 0.480)], col=(122, 100, 76), w=4, a=215)
    for (x, y, r) in ((0.430, 0.432, 0.042), (0.650, 0.478, 0.040), (0.726, 0.464, 0.032),
                      (0.292, 0.500, 0.034), (0.222, 0.472, 0.028), (0.560, 0.520, 0.030)):
        for k in range(5):
            ang = 2 * math.pi * k / 5 - math.pi / 2
            ellipse(d, box, x + r * 0.50 * math.cos(ang), y + r * 0.48 * math.sin(ang),
                    r * 0.50, r * 0.46, fill=(228, 186, 188), outline=(176, 128, 126), w=1, a=212)
        ellipse(d, box, x, y, r * 0.20, r * 0.20, fill=(206, 158, 130), outline=None, w=0, a=200)
    random.seed(77)
    for _ in range(8):
        x, y = 0.26 + 0.56 * random.random(), 0.706 + 0.070 * random.random()
        ellipse(d, box, x, y, 0.010, 0.009, fill=(228, 190, 190), outline=None, w=0, a=185)


def dust_pot(d, box):
    """范甑：瓦甑久冷，甑中生尘。"""
    line(d, box, [(0.10, 0.792), (0.90, 0.792)], col=INK2, w=1, a=130)
    # 灶座
    poly(d, box, [(0.310, 0.792), (0.690, 0.792), (0.664, 0.652), (0.336, 0.652)],
         fill=(168, 162, 148), outline=INK, w=2, a=215)
    # 甑身
    poly(d, box, [(0.352, 0.652), (0.648, 0.652), (0.612, 0.436), (0.388, 0.436)],
         fill=(198, 192, 178), outline=INK, w=2, a=228)
    # 口沿
    ellipse(d, box, 0.500, 0.436, 0.126, 0.026, fill=(182, 176, 162), outline=INK, w=2, a=228)
    ellipse(d, box, 0.500, 0.436, 0.098, 0.018, fill=(160, 154, 140), outline=None, w=0, a=210)
    # 双耳
    for x in (0.372, 0.628):
        line(d, box, [(x, 0.520), (x - 0.026, 0.512), (x - 0.026, 0.556)], col=INK, w=2, a=205)
    # 灰
    random.seed(31)
    for _ in range(16):
        px, py = 0.410 + 0.180 * random.random(), 0.388 + 0.062 * random.random()
        ellipse(d, box, px, py, 0.006, 0.005, fill=(152, 146, 132), outline=None, w=0, a=165)
    for _ in range(6):
        px, py = 0.330 + 0.340 * random.random(), 0.300 + 0.080 * random.random()
        ellipse(d, box, px, py, 0.0045, 0.004, fill=(160, 154, 140), outline=None, w=0, a=140)


def snow_door(d, box):
    """袁门：大雪拥门，门前无履。"""
    line(d, box, [(0.06, 0.700), (0.94, 0.700)], col=(206, 206, 196), w=3, a=140)
    # 门框与门扇
    poly(d, box, [(0.340, 0.700), (0.660, 0.700), (0.660, 0.404), (0.340, 0.404)],
         fill=(206, 196, 176), outline=INK, w=2, a=214)
    poly(d, box, [(0.398, 0.700), (0.602, 0.700), (0.602, 0.478), (0.500, 0.446), (0.398, 0.478)],
         fill=(146, 134, 114), outline=INK, w=2, a=228)
    for y in (0.640, 0.590, 0.540):
        line(d, box, [(0.398, y), (0.602, y)], col=INK2, w=1, a=150)
    # 门前雪堆
    poly(d, box, [(0.240, 0.760), (0.760, 0.760), (0.700, 0.700), (0.560, 0.676),
                  (0.440, 0.676), (0.300, 0.700)],
         fill=(242, 242, 236), outline=(198, 202, 196), w=1, a=205)
    # 门楣积雪
    poly(d, box, [(0.326, 0.404), (0.674, 0.404), (0.660, 0.376), (0.340, 0.376)],
         fill=(246, 246, 240), outline=(202, 206, 200), w=1, a=210)


def jue_book(d, box):
    """诣阙献策：双阙夹道，一人执简而前。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=130)
    for x in (0.220, 0.780):
        poly(d, box, [(x - 0.086, 0.800), (x + 0.086, 0.800), (x + 0.070, 0.572), (x - 0.070, 0.572)],
             fill=(202, 192, 172), outline=INK, w=2, a=214)
        poly(d, box, [(x - 0.104, 0.572), (x + 0.104, 0.572), (x + 0.090, 0.520), (x - 0.090, 0.520)],
             fill=(162, 150, 126), outline=INK, w=2, a=216)
        poly(d, box, [(x - 0.070, 0.800), (x - 0.048, 0.800), (x - 0.048, 0.596), (x - 0.070, 0.596)],
             fill=(150, 138, 116), outline=INK, w=1, a=200)
    # 道
    poly(d, box, [(0.330, 0.800), (0.670, 0.800), (0.620, 0.688), (0.380, 0.688)],
         fill=(216, 208, 190), outline=None, w=0, a=170)
    figure(d, box, 0.500, 0.640, s=0.80, robe=(152, 140, 118))
    poly(d, box, [(0.552, 0.628), (0.596, 0.628), (0.596, 0.578), (0.552, 0.578)],
         fill=(234, 226, 200), outline=INK, w=1, a=222)
    for y in (0.616, 0.606, 0.596):
        line(d, box, [(0.558, y), (0.590, y)], col=(140, 126, 100), w=1, a=170)


def chu_guan(d, box):
    """出关：山、关墙、门洞，一人持杖西行。"""
    line(d, box, [(0.08, 0.802), (0.92, 0.802)], col=INK2, w=1, a=130)
    poly(d, box, [(0.06, 0.730), (0.30, 0.360), (0.40, 0.500), (0.47, 0.330), (0.56, 0.730)],
         fill=(180, 184, 166), outline=INK, w=2, a=185)
    # 关墙：城墙垛口 + 门洞
    poly(d, box, [(0.640, 0.802), (0.900, 0.802), (0.900, 0.500), (0.640, 0.500)],
         fill=(206, 196, 176), outline=INK, w=2, a=212)
    for k in range(4):
        x = 0.652 + k * 0.062
        poly(d, box, [(x, 0.500), (x + 0.040, 0.500), (x + 0.040, 0.474), (x, 0.474)],
             fill=(170, 158, 134), outline=INK, w=1, a=200)
    poly(d, box, [(0.742, 0.802), (0.812, 0.802), (0.812, 0.612), (0.777, 0.586), (0.742, 0.612)],
         fill=(126, 114, 94), outline=INK, w=2, a=228)
    figure(d, box, 0.614, 0.706, s=0.72, robe=(196, 184, 158), staff=True)
    line(d, box, [(0.575, 0.760), (0.640, 0.790)], col=(182, 170, 148), w=1, a=135)


def high_tower(d, box):
    """高楼：三层飞檐，层层收高。"""
    line(d, box, [(0.10, 0.842), (0.90, 0.842)], col=INK2, w=1, a=130)
    ys = (0.780, 0.620, 0.470)
    ws = (0.300, 0.240, 0.180)
    for k, (y, w) in enumerate(zip(ys, ws)):
        # 屋身
        poly(d, box, [(0.500 - w * 0.62, y), (0.500 + w * 0.62, y),
                      (0.500 + w * 0.62, y - 0.090), (0.500 - w * 0.62, y - 0.090)],
             fill=(212, 202, 178), outline=INK, w=2, a=205)
        # 窗
        poly(d, box, [(0.500 - w * 0.30, y - 0.018), (0.500 + w * 0.30, y - 0.018),
                      (0.500 + w * 0.30, y - 0.072), (0.500 - w * 0.30, y - 0.072)],
             fill=(120, 108, 90), outline=INK, w=1, a=190)
        # 飞檐
        poly(d, box, [(0.500 - w, y - 0.090), (0.500 + w, y - 0.090),
                      (0.500 + w * 0.74, y - 0.140), (0.500 - w * 0.74, y - 0.140)],
             fill=(160, 148, 122), outline=INK, w=2, a=210)
        line(d, box, [(0.500 - w, y - 0.090), (0.500 - w * 1.14, y - 0.112)], col=INK, w=2, a=195)
        line(d, box, [(0.500 + w, y - 0.090), (0.500 + w * 1.14, y - 0.112)], col=INK, w=2, a=195)
    line(d, box, [(0.500, 0.330), (0.500, 0.282)], col=INK, w=3, a=210)
    ellipse(d, box, 0.500, 0.268, 0.022, 0.020, fill=(176, 150, 108), outline=INK, w=1, a=215)


def deep_pavilion(d, box):
    """邃阁：一阁入深，门洞低回。"""
    line(d, box, [(0.10, 0.842), (0.90, 0.842)], col=INK2, w=1, a=130)
    poly(d, box, [(0.180, 0.842), (0.820, 0.842), (0.820, 0.470), (0.180, 0.470)],
         fill=(206, 196, 172), outline=INK, w=2, a=212)
    poly(d, box, [(0.140, 0.470), (0.860, 0.470), (0.760, 0.372), (0.240, 0.372)],
         fill=(158, 146, 120), outline=INK, w=2, a=214)
    for x in (0.268, 0.348, 0.660, 0.740):
        poly(d, box, [(x, 0.720), (x + 0.056, 0.720), (x + 0.056, 0.648), (x, 0.648)],
             fill=(122, 110, 92), outline=INK, w=1, a=185)
        line(d, box, [(x, 0.684), (x + 0.056, 0.684)], col=(196, 186, 164), w=1, a=170)
    poly(d, box, [(0.420, 0.842), (0.580, 0.842), (0.580, 0.600), (0.500, 0.540), (0.420, 0.600)],
         fill=(96, 86, 74), outline=INK, w=2, a=222)
    for x in (0.430, 0.570):
        line(d, box, [(x, 0.842), (x, 0.640)], col=INK2, w=2, a=190)


def leopard(d, box):
    """赤豹：赤色一身，斑如钱。"""
    line(d, box, [(0.10, 0.804), (0.90, 0.804)], col=INK2, w=1, a=125)
    for x in (0.395, 0.455, 0.585, 0.645):
        line(d, box, [(x, 0.668), (x, 0.800)], col=INK, w=4, a=205)
    ellipse(d, box, 0.520, 0.606, 0.170, 0.094, fill=(198, 118, 96), outline=INK, w=2, a=232)
    poly(d, box, [(0.366, 0.640), (0.344, 0.556), (0.306, 0.528), (0.296, 0.628), (0.356, 0.664)],
         fill=(198, 118, 96), outline=INK, w=2, a=232)
    ellipse(d, box, 0.292, 0.524, 0.058, 0.046, fill=(198, 118, 96), outline=INK, w=2, a=232)
    poly(d, box, [(0.240, 0.512), (0.228, 0.470), (0.262, 0.462), (0.272, 0.508)],
         fill=(198, 118, 96), outline=INK, w=1, a=225)
    poly(d, box, [(0.330, 0.470), (0.352, 0.440), (0.376, 0.476)], fill=(198, 118, 96), outline=INK, w=1, a=225)
    ellipse(d, box, 0.282, 0.512, 0.008, 0.008, fill=(38, 30, 26), a=235)
    # 尾
    line(d, box, [(0.678, 0.628), (0.782, 0.596), (0.822, 0.652), (0.800, 0.720)],
         col=(198, 118, 96), w=5, a=222)
    random.seed(19)
    for _ in range(16):
        x, y = 0.420 + 0.200 * random.random(), 0.560 + 0.080 * random.random()
        ellipse(d, box, x, y, 0.011, 0.009, fill=(92, 54, 44), outline=None, w=0, a=210)
    for _ in range(5):
        x, y = 0.300 + 0.020 * random.random(), 0.490 + 0.030 * random.random()
        ellipse(d, box, x, y, 0.007, 0.006, fill=(92, 54, 44), outline=None, w=0, a=205)


def ape(d, box):
    """玄猿：挂枝，长臂，垂足。"""
    line(d, box, [(0.08, 0.386), (0.92, 0.344)], col=(126, 104, 78), w=5, a=212)
    # 躯干
    poly(d, box, [(0.452, 0.760), (0.560, 0.760), (0.548, 0.500), (0.464, 0.500)],
         fill=(88, 80, 76), outline=INK, w=2, a=230)
    # 头
    ellipse(d, box, 0.506, 0.446, 0.052, 0.048, fill=(88, 80, 76), outline=INK, w=2, a=230)
    ellipse(d, box, 0.506, 0.452, 0.030, 0.032, fill=(206, 190, 168), outline=None, w=0, a=205)
    for dx in (-0.010, 0.010):
        ellipse(d, box, 0.506 + dx, 0.442, 0.005, 0.005, fill=(30, 26, 24), a=232)
    # 长臂上举
    for (x0, x1) in ((0.470, 0.350), (0.545, 0.665)):
        line(d, box, [(x0, 0.560), (x1, 0.420), (x1 + 0.014, 0.384)], col=(88, 80, 76), w=6, a=228)
        line(d, box, [(x1, 0.392), (x1 + 0.028, 0.372)], col=(88, 80, 76), w=4, a=225)
    # 垂足
    for x in (0.478, 0.536):
        line(d, box, [(x, 0.760), (x - 0.006, 0.822), (x - 0.024, 0.842)], col=(88, 80, 76), w=4, a=218)
    line(d, box, [(0.560, 0.740), (0.660, 0.700), (0.690, 0.720)], col=(88, 80, 76), w=3, a=200)


def cliff_moon(d, box):
    """赤壁秋月：崖、江水、月、一叶舟。"""
    poly(d, box, [(0.08, 0.780), (0.16, 0.320), (0.34, 0.420), (0.44, 0.300), (0.52, 0.780)],
         fill=(176, 138, 118), outline=INK, w=2, a=200)
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=(176, 190, 184), w=8, a=120)
    ellipse(d, box, 0.760, 0.340, 0.070, 0.086, fill=(240, 234, 214), outline=None, w=0, a=225)
    poly(d, box, [(0.620, 0.740), (0.780, 0.740), (0.752, 0.712), (0.648, 0.712)],
         fill=(120, 108, 92), outline=INK, w=2, a=225)
    line(d, box, [(0.700, 0.712), (0.700, 0.640)], col=INK, w=2, a=205)


def golden_valley(d, box):
    """金谷园：园门大开，花木繁盛。"""
    line(d, box, [(0.08, 0.800), (0.92, 0.800)], col=INK2, w=1, a=130)
    poly(d, box, [(0.340, 0.800), (0.660, 0.800), (0.660, 0.480), (0.340, 0.480)],
         fill=(196, 186, 164), outline=INK, w=2, a=210)
    poly(d, box, [(0.400, 0.800), (0.600, 0.800), (0.600, 0.520), (0.500, 0.484), (0.400, 0.520)],
         fill=(120, 108, 90), outline=INK, w=2, a=225)
    poly(d, box, [(0.300, 0.480), (0.700, 0.480), (0.640, 0.420), (0.360, 0.420)],
         fill=(158, 146, 122), outline=INK, w=2, a=210)
    for (x, y, r) in ((0.200, 0.660, 0.040), (0.800, 0.680, 0.044), (0.260, 0.560, 0.030), (0.740, 0.582, 0.032)):
        for k in range(6):
            ang = 2 * math.pi * k / 6
            ellipse(d, box, x + r * 0.55 * math.cos(ang), y + r * 0.55 * math.sin(ang),
                    r * 0.50, r * 0.46, fill=(224, 176, 178), outline=(170, 126, 126), w=1, a=200)


def dog_horse(d, box):
    """犬马：一犬一马。"""
    horse(d, box, dark=False)
    line(d, box, [(0.10, 0.860), (0.90, 0.860)], col=INK2, w=1, a=120)
    poly(d, box, [(0.720, 0.820), (0.900, 0.820), (0.900, 0.740), (0.860, 0.720), (0.760, 0.740)],
         fill=(106, 96, 88), outline=INK, w=2, a=225)
    poly(d, box, [(0.880, 0.742), (0.936, 0.720), (0.930, 0.760), (0.884, 0.772)],
         fill=(106, 96, 88), outline=INK, w=1, a=220)
    for x in (0.766, 0.866):
        line(d, box, [(x, 0.820), (x, 0.878)], col=INK, w=2, a=200)


def hen_pig(d, box):
    """鸡豚：一鸡一豕。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=120)
    # 豚
    ellipse(d, box, 0.740, 0.700, 0.150, 0.090, fill=(214, 194, 186), outline=INK, w=2, a=228)
    ellipse(d, box, 0.856, 0.694, 0.036, 0.030, fill=(214, 194, 186), outline=INK, w=2, a=228)
    ellipse(d, box, 0.884, 0.700, 0.012, 0.012, fill=(150, 120, 116), a=215)
    for x in (0.660, 0.700, 0.790, 0.826):
        line(d, box, [(x, 0.780), (x, 0.812)], col=INK, w=2, a=205)
    # 鸡
    ellipse(d, box, 0.300, 0.660, 0.070, 0.050, fill=(228, 216, 198), outline=INK, w=2, a=228)
    ellipse(d, box, 0.390, 0.594, 0.034, 0.030, fill=(228, 216, 198), outline=INK, w=2, a=228)
    poly(d, box, [(0.386, 0.566), (0.372, 0.532), (0.404, 0.560)], fill=(192, 96, 88), outline=INK, w=1, a=220)
    poly(d, box, [(0.418, 0.600), (0.446, 0.606), (0.418, 0.616)], fill=(200, 172, 110), outline=INK, w=1, a=220)
    line(d, box, [(0.276, 0.706), (0.276, 0.796)], col=(190, 160, 104), w=2, a=205)
    line(d, box, [(0.320, 0.706), (0.320, 0.796)], col=(190, 160, 104), w=2, a=205)


def library_pavilion(d, box):
    """刘向阁：阁中堆书，窗格透光。"""
    line(d, box, [(0.10, 0.830), (0.90, 0.830)], col=INK2, w=1, a=130)
    poly(d, box, [(0.260, 0.830), (0.740, 0.830), (0.740, 0.470), (0.260, 0.470)],
         fill=(208, 198, 176), outline=INK, w=2, a=212)
    poly(d, box, [(0.230, 0.470), (0.770, 0.470), (0.700, 0.392), (0.300, 0.392)],
         fill=(160, 148, 122), outline=INK, w=2, a=215)
    for k in range(3):
        y = 0.760 - k * 0.090
        for j in range(7):
            x = 0.300 + j * 0.028
            poly(d, box, [(x, y), (x + 0.022, y), (x + 0.022, y - 0.062), (x, y - 0.062)],
                 fill=(228, 218, 196), outline=(140, 128, 106), w=1, a=210)


def crowd_door(d, box):
    """李膺门：门前候见者如林。"""
    line(d, box, [(0.08, 0.820), (0.92, 0.820)], col=INK2, w=1, a=130)
    poly(d, box, [(0.320, 0.820), (0.680, 0.820), (0.680, 0.420), (0.320, 0.420)],
         fill=(204, 194, 172), outline=INK, w=2, a=212)
    poly(d, box, [(0.390, 0.820), (0.610, 0.820), (0.610, 0.480), (0.500, 0.446), (0.390, 0.480)],
         fill=(126, 114, 94), outline=INK, w=2, a=225)
    for (x, y, s) in ((0.230, 0.700, 0.66), (0.160, 0.740, 0.64), (0.820, 0.700, 0.66), (0.890, 0.745, 0.62)):
        figure(d, box, x, y, s=s, robe=(160, 150, 128))


def cicada(d, box):
    """齐蝉：枝上一蝉，侧身鼓翅。"""
    line(d, box, [(0.10, 0.620), (0.90, 0.560)], col=(126, 104, 78), w=4, a=205)
    # 翅：两片顺着身侧
    ellipse(d, box, 0.520, 0.520, 0.088, 0.044, fill=(238, 234, 220), outline=(150, 140, 120), w=1, a=185)
    ellipse(d, box, 0.500, 0.536, 0.072, 0.034, fill=(240, 236, 222), outline=(152, 142, 122), w=1, a=170)
    # 身
    ellipse(d, box, 0.470, 0.540, 0.058, 0.034, fill=(150, 126, 92), outline=INK, w=2, a=230)
    # 头与眼
    ellipse(d, box, 0.398, 0.520, 0.030, 0.028, fill=(120, 100, 76), outline=INK, w=2, a=230)
    for dx in (-0.010, 0.010):
        ellipse(d, box, 0.392 + dx, 0.512, 0.006, 0.006, fill=(34, 30, 26), a=235)
    # 足
    for k in range(3):
        x = 0.452 + k * 0.020
        line(d, box, [(x, 0.574), (x - 0.006, 0.610)], col=INK, w=1, a=200)
    # 腹纹
    for k in range(4):
        line(d, box, [(0.440 + k * 0.016, 0.526), (0.440 + k * 0.016, 0.556)], col=(110, 88, 62), w=1, a=170)



def lotus_fish(d, box):
    """荷叶沼里游鱼。"""
    for k, y in enumerate((0.560, 0.660, 0.760)):
        line(d, box, [(0.08, y), (0.92, y + 0.008)], col=(126, 150, 142), w=1, a=110)
    for (x, y, rx) in ((0.300, 0.540, 0.110), (0.640, 0.500, 0.090), (0.760, 0.590, 0.070)):
        ellipse(d, box, x, y, rx, rx * 0.40, fill=(158, 180, 150), outline=INK, w=2, a=215)
        line(d, box, [(x, y - rx * 0.36), (x, y + rx * 0.38)], col=(120, 142, 110), w=1, a=150)
    # 一朵荷
    for k in range(5):
        ang = math.pi * (0.15 + 0.7 * k / 4)
        ellipse(d, box, 0.470 + 0.052 * math.cos(ang), 0.432 + 0.026 * math.sin(ang),
                0.026, 0.038, fill=(232, 196, 200), outline=(178, 132, 136), w=1, a=205)
    line(d, box, [(0.470, 0.462), (0.470, 0.540)], col=(140, 158, 120), w=2, a=185)
    # 鱼
    ellipse(d, box, 0.270, 0.680, 0.070, 0.026, fill=(186, 196, 190), outline=INK, w=2, a=215)
    poly(d, box, [(0.198, 0.680), (0.150, 0.652), (0.150, 0.708)], fill=(186, 196, 190), outline=INK, w=1, a=212)
    ellipse(d, box, 0.322, 0.672, 0.005, 0.005, fill=(40, 36, 32), a=230)


def egret_shore(d, box):
    """蓼花滩上一鹭立。"""
    line(d, box, [(0.10, 0.780), (0.90, 0.780)], col=(178, 186, 172), w=6, a=125)
    random.seed(61)
    for _ in range(9):
        x = 0.120 + 0.760 * random.random()
        h = 0.100 + 0.100 * random.random()
        line(d, box, [(x, 0.780), (x + 0.014, 0.780 - h)], col=(158, 158, 120), w=2, a=170)
        for dx, dy in ((0.004, 0.70), (0.010, 0.52)):
            ellipse(d, box, x + 0.014 + dx, 0.780 - h * dy, 0.010, 0.008,
                    fill=(214, 166, 168), outline=None, w=0, a=190)
    # 足
    for x in (0.524, 0.566):
        line(d, box, [(x, 0.688), (x, 0.780)], col=(150, 140, 110), w=2, a=200)
    # 身
    ellipse(d, box, 0.548, 0.648, 0.082, 0.044, fill=(250, 248, 240), outline=INK, w=2, a=228)
    # 颈：以窄四边形接身与头
    poly(d, box, [(0.486, 0.636), (0.506, 0.626), (0.464, 0.430), (0.444, 0.436)],
         fill=(250, 248, 240), outline=INK, w=2, a=228)
    ellipse(d, box, 0.452, 0.416, 0.032, 0.026, fill=(250, 248, 240), outline=INK, w=2, a=228)
    poly(d, box, [(0.420, 0.414), (0.374, 0.422), (0.420, 0.430)], fill=(212, 176, 100), outline=INK, w=1, a=220)
    ellipse(d, box, 0.444, 0.406, 0.006, 0.006, fill=(40, 36, 32), a=230)
    line(d, box, [(0.462, 0.300), (0.456, 0.322)], col=(250, 248, 240), w=3, a=200)
    poly(d, box, [(0.622, 0.646), (0.700, 0.666), (0.702, 0.620)], fill=(230, 228, 218), outline=INK, w=1, a=205)


def xiu_gu(d, box):
    """绣毂：华车，轮毂缀纹。"""
    line(d, box, [(0.10, 0.820), (0.90, 0.820)], col=INK2, w=1, a=130)
    poly(d, box, [(0.300, 0.500), (0.720, 0.500), (0.700, 0.680), (0.320, 0.680)],
         fill=(176, 152, 116), outline=INK, w=2, a=215)
    poly(d, box, [(0.330, 0.500), (0.690, 0.500), (0.620, 0.360), (0.400, 0.360)],
         fill=(208, 188, 152), outline=INK, w=2, a=205)
    for k in range(3):
        line(d, box, [(0.390 + k * 0.10, 0.362), (0.372 + k * 0.10, 0.500)], col=INK2, w=1, a=155)
    for cx in (0.370, 0.650):
        ellipse(d, box, cx, 0.720, 0.086, 0.086, fill=(206, 196, 176), outline=INK, w=3, a=225)
        for k in range(8):
            ang = 2 * math.pi * k / 8
            line(d, box, [(cx, 0.720), (cx + 0.080 * math.cos(ang), 0.720 + 0.080 * math.sin(ang))],
                 col=INK2, w=1, a=170)
        ellipse(d, box, cx, 0.720, 0.024, 0.024, fill=(150, 118, 84), outline=INK, w=2, a=220)
    line(d, box, [(0.720, 0.560), (0.836, 0.540)], col=(120, 100, 74), w=3, a=200)


def diao_an(d, box):
    """雕鞍：鞍桥前后翘，鞍下垫毡。"""
    line(d, box, [(0.10, 0.790), (0.90, 0.790)], col=INK2, w=1, a=130)
    # 垫
    poly(d, box, [(0.260, 0.742), (0.760, 0.742), (0.726, 0.690), (0.294, 0.690)],
         fill=(196, 168, 124), outline=INK, w=2, a=210)
    # 鞍座：中间凹陷
    poly(d, box, [(0.300, 0.690), (0.400, 0.640), (0.500, 0.672), (0.600, 0.640), (0.700, 0.690),
                  (0.700, 0.640), (0.600, 0.580), (0.500, 0.606), (0.400, 0.580), (0.300, 0.640)],
         fill=(152, 100, 78), outline=INK, w=2, a=230)
    # 前桥与后桥
    poly(d, box, [(0.286, 0.646), (0.352, 0.612), (0.372, 0.480), (0.300, 0.474), (0.272, 0.600)],
         fill=(138, 88, 70), outline=INK, w=2, a=228)
    poly(d, box, [(0.714, 0.646), (0.650, 0.612), (0.632, 0.500), (0.702, 0.492), (0.730, 0.604)],
         fill=(138, 88, 70), outline=INK, w=2, a=228)
    for k in range(4):
        line(d, box, [(0.318 + k * 0.088, 0.700), (0.306 + k * 0.088, 0.748)], col=(184, 158, 104), w=2, a=195)
    for (x, y) in ((0.430, 0.648), (0.500, 0.660), (0.570, 0.648)):
        for k in range(4):
            ang = math.pi * k / 3
            ellipse(d, box, x, y + 0.006 * math.sin(ang), 0.011, 0.008,
                    fill=(220, 190, 122), outline=None, w=0, a=195)


def meng_song(d, box):
    """丁固梦松：卧榻之上，一松生腹间。"""
    for y in (0.760, 0.790):
        line(d, box, [(0.14, y), (0.86, y)], col=(150, 136, 110), w=3, a=175)
    ellipse(d, box, 0.480, 0.706, 0.150, 0.036, fill=(232, 224, 206), outline=INK, w=2, a=205)
    ellipse(d, box, 0.400, 0.690, 0.036, 0.030, fill=(246, 240, 224), outline=INK, w=2, a=225)
    poly(d, box, [(0.430, 0.700), (0.620, 0.700), (0.630, 0.664), (0.470, 0.660)],
         fill=(150, 138, 116), outline=INK, w=2, a=220)
    line(d, box, [(0.470, 0.712), (0.336, 0.744)], col=(150, 138, 116), w=4, a=210)
    line(d, box, [(0.610, 0.712), (0.740, 0.742)], col=(150, 138, 116), w=4, a=210)
    # 腹上之松
    line(d, box, [(0.520, 0.664), (0.516, 0.408)], col=(112, 92, 70), w=4, a=215)
    for k in range(3):
        y = 0.470 + k * 0.070
        line(d, box, [(0.516, y), (0.420 + k * 0.010, y - 0.045)], col=(112, 92, 70), w=2, a=195)
        line(d, box, [(0.516, y), (0.612 - k * 0.010, y - 0.045)], col=(112, 92, 70), w=2, a=195)
    for (x, y, rx, ry) in ((0.470, 0.420, 0.070, 0.030), (0.560, 0.404, 0.076, 0.032), (0.516, 0.370, 0.062, 0.028)):
        ellipse(d, box, x, y, rx, ry, fill=(128, 152, 112), outline=None, w=0, a=200)


def hua_zhu(d, box):
    """文同画竹：笔起，竹出。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=130)
    for (x, h) in ((0.420, 0.300), (0.520, 0.240), (0.640, 0.360)):
        line(d, box, [(x, 0.800), (x + 0.006, h)], col=(126, 150, 116), w=4, a=215)
        for j in range(4):
            y = h + 0.040 + j * 0.090
            if y > 0.760:
                continue
            line(d, box, [(x - 0.004, y), (x - 0.060, y - 0.040)], col=(126, 150, 116), w=2, a=190)
            line(d, box, [(x + 0.010, y - 0.020), (x + 0.074, y - 0.060)], col=(126, 150, 116), w=2, a=190)
    # 笔
    line(d, box, [(0.760, 0.800), (0.560, 0.560)], col=(120, 96, 72), w=4, a=215)
    poly(d, box, [(0.560, 0.560), (0.520, 0.520), (0.544, 0.512), (0.572, 0.540)],
         fill=(52, 46, 42), outline=INK, w=1, a=225)


def han_zhan(d, box):
    """寒毡：叠毡三层，边起绒。"""
    for k, (y, w) in enumerate(((0.720, 0.330), (0.680, 0.310), (0.640, 0.286))):
        poly(d, box, [(0.500 - w, y), (0.500 + w, y), (0.500 + w - 0.020, y - 0.044),
                      (0.500 - w + 0.020, y - 0.044)],
             fill=(178, 152, 132) if k % 2 == 0 else (196, 172, 150), outline=INK, w=2, a=215)
    random.seed(13)
    for _ in range(26):
        x = 0.300 + 0.400 * random.random()
        y = 0.640 + 0.070 * random.random()
        line(d, box, [(x, y), (x + 0.012, y - 0.020)], col=(150, 126, 108), w=1, a=160)
    line(d, box, [(0.10, 0.760), (0.90, 0.760)], col=INK2, w=1, a=120)


def nuan_xi(d, box):
    """暖席：一床竹席摊开，席纹如人字。"""
    line(d, box, [(0.10, 0.796), (0.90, 0.796)], col=INK2, w=1, a=125)
    poly(d, box, [(0.250, 0.556), (0.750, 0.556), (0.836, 0.744), (0.164, 0.744)],
         fill=(216, 200, 160), outline=INK, w=2, a=215)
    for k in range(9):
        t = k / 8
        line(d, box, [(0.250 + 0.500 * t, 0.556), (0.164 + 0.672 * t, 0.744)],
             col=(178, 158, 116), w=1, a=155)
    for k in range(6):
        y = 0.580 + k * 0.030
        x0 = 0.250 - (y - 0.556) * 0.44
        x1 = 0.750 + (y - 0.556) * 0.44
        line(d, box, [(x0, y), (x1, y - 0.004)], col=(178, 158, 116), w=1, a=145)
    poly(d, box, [(0.250, 0.556), (0.750, 0.556), (0.760, 0.534), (0.240, 0.534)],
         fill=(200, 184, 144), outline=INK, w=2, a=205)


def yuanliang_zhai(d, box):
    """元亮宅：茅屋一间，五柳当门。"""
    line(d, box, [(0.10, 0.816), (0.90, 0.816)], col=INK2, w=1, a=130)
    poly(d, box, [(0.360, 0.816), (0.640, 0.816), (0.640, 0.560), (0.360, 0.560)],
         fill=(206, 196, 174), outline=INK, w=2, a=212)
    poly(d, box, [(0.320, 0.560), (0.680, 0.560), (0.600, 0.470), (0.400, 0.470)],
         fill=(160, 142, 108), outline=INK, w=2, a=215)
    poly(d, box, [(0.460, 0.816), (0.540, 0.816), (0.540, 0.660), (0.500, 0.636), (0.460, 0.660)],
         fill=(126, 112, 92), outline=INK, w=2, a=225)
    for x in (0.180, 0.240, 0.760):
        _willow_tree(d, box, x, top=0.400, spread=0.15, fall=0.26)
    line(d, box, [(0.680, 0.640), (0.700, 0.440)], col=(104, 92, 78), w=3, a=210)
    for k in range(5):
        line(d, box, [(0.700, 0.470), (0.660 - k * 0.006, 0.400 + k * 0.020)], col=(142, 162, 124), w=1, a=175)


def zhongni_tan(d, box):
    """仲尼杏坛：坛上一树杏花。"""
    line(d, box, [(0.10, 0.816), (0.90, 0.816)], col=INK2, w=1, a=130)
    poly(d, box, [(0.280, 0.816), (0.720, 0.816), (0.700, 0.700), (0.300, 0.700)],
         fill=(204, 196, 176), outline=INK, w=2, a=212)
    poly(d, box, [(0.300, 0.700), (0.700, 0.700), (0.680, 0.616), (0.320, 0.616)],
         fill=(176, 168, 148), outline=INK, w=2, a=210)
    line(d, box, [(0.500, 0.616), (0.490, 0.420), (0.430, 0.340)], col=(122, 100, 76), w=5, a=222)
    line(d, box, [(0.492, 0.470), (0.640, 0.400), (0.700, 0.372)], col=(122, 100, 76), w=4, a=212)
    line(d, box, [(0.488, 0.520), (0.350, 0.440), (0.300, 0.412)], col=(122, 100, 76), w=4, a=212)
    for (x, y, r) in ((0.432, 0.332, 0.038), (0.690, 0.364, 0.034), (0.302, 0.406, 0.032),
                      (0.560, 0.372, 0.028), (0.500, 0.298, 0.026)):
        for k in range(5):
            ang = 2 * math.pi * k / 5 - math.pi / 2
            ellipse(d, box, x + r * 0.50 * math.cos(ang), y + r * 0.46 * math.sin(ang),
                    r * 0.48, r * 0.44, fill=(238, 208, 206), outline=(184, 144, 140), w=1, a=210)


def qingluo_dai(d, box):
    """江水如带：一带绕山，横过腰间。"""
    line(d, box, [(0.04, 0.792), (0.96, 0.792)], col=INK2, w=1, a=110)
    pts_top = [(0.04, 0.470), (0.24, 0.452), (0.44, 0.500), (0.66, 0.474), (0.86, 0.508), (0.96, 0.500)]
    pts_bot = [(0.04, 0.398), (0.24, 0.382), (0.44, 0.428), (0.66, 0.402), (0.86, 0.436), (0.96, 0.428)]
    poly(d, box, pts_top + pts_bot[::-1], fill=(150, 176, 168), outline=INK, w=2, a=196)
    line(d, box, pts_top, col=(96, 126, 118), w=2, a=200)
    line(d, box, pts_bot, col=(96, 126, 118), w=2, a=200)
    random.seed(9)
    for _ in range(16):
        x = 0.08 + 0.84 * random.random()
        y = 0.412 + 0.070 * random.random()
        line(d, box, [(x, y), (x + 0.030, y + 0.006)], col=(212, 220, 212), w=1, a=140)
    poly(d, box, [(0.180, 0.700), (0.260, 0.560), (0.330, 0.680)], fill=(172, 180, 156), outline=INK, w=1, a=180)
    poly(d, box, [(0.760, 0.690), (0.840, 0.540), (0.910, 0.680)], fill=(184, 190, 168), outline=INK, w=1, a=175)


def baiyu_pan(d, box):
    """月如白玉盘：一轮满月，一盘在下。"""
    line(d, box, [(0.10, 0.780), (0.90, 0.780)], col=INK2, w=1, a=120)
    ellipse(d, box, 0.500, 0.360, 0.166, 0.166, fill=(248, 244, 232), outline=INK, w=2, a=228)
    for (x, y, r) in ((0.436, 0.324, 0.028), (0.566, 0.386, 0.022), (0.508, 0.290, 0.016), (0.470, 0.410, 0.018)):
        ellipse(d, box, x, y, r, r * 0.88, fill=(226, 220, 204), outline=None, w=0, a=195)
    ellipse(d, box, 0.500, 0.640, 0.206, 0.048, fill=(244, 240, 228), outline=INK, w=2, a=220)
    ellipse(d, box, 0.500, 0.618, 0.206, 0.044, fill=None, outline=INK, w=2, a=205)
    ellipse(d, box, 0.500, 0.656, 0.150, 0.026, fill=(232, 226, 212), outline=None, w=0, a=180)
    line(d, box, [(0.294, 0.662), (0.706, 0.662)], col=(198, 192, 176), w=1, a=170)


def zhu_lian(d, box):
    """朱帘：一串红帘垂地，帘钩半卷。"""
    line(d, box, [(0.16, 0.360), (0.84, 0.360)], col=(120, 96, 74), w=5, a=215)
    for k in range(6):
        x = 0.200 + k * 0.120
        poly(d, box, [(x, 0.366), (x + 0.104, 0.366), (x + 0.098, 0.780), (x + 0.008, 0.780)],
             fill=(198, 116, 106) if k % 2 == 0 else (186, 104, 96), outline=INK, w=1, a=205)
    for k in range(6):
        x = 0.200 + k * 0.120
        for y in (0.470, 0.610, 0.740):
            line(d, box, [(x + 0.010, y), (x + 0.098, y)], col=(150, 84, 78), w=1, a=160)
    ellipse(d, box, 0.150, 0.360, 0.030, 0.030, fill=(206, 182, 116), outline=INK, w=2, a=220)
    line(d, box, [(0.150, 0.330), (0.150, 0.300)], col=INK2, w=2, a=190)


def hua_dong(d, box):
    """画栋：一梁横陈，梁上彩画。"""
    line(d, box, [(0.10, 0.520), (0.90, 0.520)], col=INK2, w=1, a=140)
    poly(d, box, [(0.140, 0.446), (0.860, 0.446), (0.860, 0.560), (0.140, 0.560)],
         fill=(196, 168, 128), outline=INK, w=2, a=215)
    for k in range(4):
        x = 0.200 + k * 0.180
        for j in range(3):
            ang = 2 * math.pi * j / 3
            ellipse(d, box, x + 0.030 * math.cos(ang), 0.503 + 0.024 * math.sin(ang),
                    0.020, 0.018, fill=(150, 176, 156), outline=(96, 120, 100), w=1, a=195)
        ellipse(d, box, x, 0.503, 0.010, 0.010, fill=(190, 110, 96), outline=None, w=0, a=200)
    for k in range(2):
        y = 0.600 + k * 0.070
        line(d, box, [(0.180, y), (0.820, y)], col=(160, 142, 110), w=2, a=165)


def shi_gu(d, box):
    """君王市骨：千金买马骨。"""
    line(d, box, [(0.10, 0.804), (0.90, 0.804)], col=(160, 158, 146), w=2, a=160)
    # 钱堆
    for row in range(3):
        for k in range(4 - row):
            cx = 0.150 + k * 0.036 + row * 0.018
            cy = 0.776 - row * 0.028
            ellipse(d, box, cx, cy, 0.024, 0.018, fill=(206, 174, 98), outline=(120, 96, 54), w=1, a=232)
            ellipse(d, box, cx, cy, 0.007, 0.005, fill=None, outline=(120, 96, 54), w=1, a=215)
    # 马头骨（侧置）
    poly(d, box, [(0.300, 0.740), (0.276, 0.688), (0.352, 0.664), (0.470, 0.686), (0.512, 0.742), (0.470, 0.788), (0.322, 0.788)],
         fill=(238, 234, 220), outline=INK, w=2, a=235)
    ellipse(d, box, 0.400, 0.712, 0.020, 0.016, fill=(88, 80, 68), outline=None, w=0, a=235)
    line(d, box, [(0.330, 0.772), (0.470, 0.772)], col=(150, 144, 126), w=1, a=205)
    for k in range(4):
        line(d, box, [(0.372 + k * 0.028, 0.772), (0.374 + k * 0.028, 0.790)], col=(150, 144, 126), w=1, a=195)
    # 长骨两根
    for (x0, x1, y) in ((0.560, 0.712, 0.784), (0.590, 0.746, 0.742)):
        line(d, box, [(x0, y), (x1, y)], col=(238, 234, 220), w=7, a=232)
        line(d, box, [(x0, y), (x1, y)], col=(150, 144, 126), w=1, a=170)
        for x in (x0, x1):
            ellipse(d, box, x, y, 0.019, 0.017, fill=(238, 234, 220), outline=INK, w=1, a=225)
    figure(d, box, 0.866, 0.700, s=0.72, robe=(150, 128, 156))


def si_gan(d, box):
    """处士思肝：一片猪肝，粗盘一只。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=125)
    ellipse(d, box, 0.500, 0.720, 0.230, 0.060, fill=(206, 198, 182), outline=INK, w=2, a=215)
    ellipse(d, box, 0.500, 0.700, 0.140, 0.038, fill=(196, 188, 172), outline=INK, w=1, a=200)
    poly(d, box, [(0.440, 0.700), (0.540, 0.688), (0.590, 0.640), (0.520, 0.610),
                  (0.420, 0.628), (0.386, 0.676)],
         fill=(152, 84, 78), outline=INK, w=2, a=225)
    for (x, y) in ((0.470, 0.648), (0.520, 0.636), (0.542, 0.660)):
        ellipse(d, box, x, y, 0.008, 0.006, fill=(110, 58, 54), outline=None, w=0, a=200)
    line(d, box, [(0.720, 0.700), (0.860, 0.700)], col=(140, 120, 94), w=3, a=190)


def shuang_xian(d, box):
    """舟中双仙：一舟两人，衣袂当风。"""
    for i in range(3):
        line(d, box, [(0.06, 0.780 + i * 0.020), (0.94, 0.780 + i * 0.020)], col=(120, 150, 156), w=1, a=95)
    poly(d, box, [(0.180, 0.756), (0.820, 0.756), (0.740, 0.820), (0.260, 0.820)],
         fill=(112, 88, 64), outline=INK, w=2, a=225)
    poly(d, box, [(0.200, 0.740), (0.320, 0.740), (0.310, 0.700), (0.214, 0.700)],
         fill=(134, 106, 78), outline=INK, w=2, a=215)
    figure(d, box, 0.470, 0.640, s=0.80, robe=(236, 232, 222))
    figure(d, box, 0.580, 0.634, s=0.80, robe=(222, 214, 200))
    line(d, box, [(0.470, 0.684), (0.560, 0.676)], col=(186, 178, 160), w=2, a=180)


def lian_bi(d, box):
    """车上连璧：车侧悬双璧。"""
    line(d, box, [(0.10, 0.820), (0.90, 0.820)], col=INK2, w=1, a=125)
    poly(d, box, [(0.300, 0.700), (0.700, 0.700), (0.680, 0.780), (0.320, 0.780)],
         fill=(176, 152, 116), outline=INK, w=2, a=218)
    line(d, box, [(0.300, 0.780), (0.700, 0.780)], col=(120, 100, 74), w=2, a=200)
    for cx in (0.376, 0.624):
        ellipse(d, box, cx, 0.742, 0.060, 0.060, fill=(214, 226, 206), outline=INK, w=2, a=235)
        ellipse(d, box, cx, 0.742, 0.022, 0.022, fill=(176, 192, 174), outline=INK, w=1, a=230)
        ellipse(d, box, cx, 0.742, 0.060, 0.060, fill=None, outline=(110, 130, 112), w=1, a=200)
    figure(d, box, 0.400, 0.606, s=0.68, robe=(232, 226, 214))
    figure(d, box, 0.520, 0.600, s=0.68, robe=(220, 212, 198))
    for cxb in (0.320, 0.680):
        ellipse(d, box, cxb, 0.800, 0.052, 0.052, fill=(206, 196, 176), outline=INK, w=2, a=222)
        for k in range(6):
            ang = 2 * math.pi * k / 6
            line(d, box, [(cxb, 0.800), (cxb + 0.048 * math.cos(ang), 0.800 + 0.048 * math.sin(ang))],
                 col=INK2, w=1, a=160)
    line(d, box, [(0.700, 0.740), (0.828, 0.726)], col=(120, 100, 74), w=3, a=190)




def mountain_layers(d, box):
    """山垒垒：三重山脊，层层叠起。"""
    line(d, box, [(0.04, 0.800), (0.96, 0.800)], col=(160, 158, 146), w=2, a=150)
    back = [(0.04, 0.620), (0.220, 0.452), (0.340, 0.590), (0.500, 0.398), (0.660, 0.586),
            (0.800, 0.470), (0.960, 0.600), (0.960, 0.800), (0.04, 0.800)]
    poly(d, box, back, fill=(200, 202, 188), outline=INK, w=1, a=175)
    mid = [(0.04, 0.700), (0.200, 0.556), (0.330, 0.688), (0.470, 0.520), (0.620, 0.690),
           (0.780, 0.560), (0.960, 0.700), (0.960, 0.800), (0.04, 0.800)]
    poly(d, box, mid, fill=(188, 194, 176), outline=INK, w=1, a=195)
    front = [(0.04, 0.780), (0.170, 0.664), (0.300, 0.780), (0.430, 0.640), (0.560, 0.780),
             (0.700, 0.672), (0.840, 0.780), (0.960, 0.700), (0.960, 0.800), (0.04, 0.800)]
    poly(d, box, front, fill=(172, 182, 160), outline=INK, w=2, a=210)
    random.seed(37)
    for _ in range(16):
        x = 0.10 + 0.80 * random.random()
        y = 0.640 + 0.120 * random.random()
        line(d, box, [(x, y), (x + 0.020, y + 0.014)], col=(140, 150, 132), w=1, a=150)


def stream_curves(d, box):
    """水潺潺：一道细溪斜下，岸石夹之。"""
    line(d, box, [(0.04, 0.792), (0.96, 0.792)], col=(160, 158, 146), w=2, a=140)
    top = [(0.060, 0.560), (0.300, 0.542), (0.560, 0.596), (0.940, 0.576)]
    bot = [(0.060, 0.640), (0.300, 0.658), (0.560, 0.712), (0.940, 0.694)]
    poly(d, box, top + bot[::-1], fill=(198, 216, 210), outline=INK, w=2, a=200)
    for k in range(3):
        line(d, box, [(0.080, 0.578 + k * 0.016), (0.300, 0.566 + k * 0.016),
                      (0.560, 0.620 + k * 0.016), (0.920, 0.600 + k * 0.016)],
             col=(144, 176, 172), w=2, a=155)
    random.seed(11)
    for _ in range(12):
        x = 0.10 + 0.80 * random.random()
        y = 0.576 + 0.030 * random.random() + (0.030 if x > 0.500 else 0)
        line(d, box, [(x, y), (x + 0.032, y + 0.004)], col=(240, 246, 242), w=2, a=150)
    for (x, y, rx, ry) in ((0.180, 0.700, 0.046, 0.022), (0.700, 0.520, 0.040, 0.020), (0.860, 0.700, 0.034, 0.018)):
        ellipse(d, box, x, y, rx, ry, fill=(198, 200, 180), outline=INK, w=1, a=208)


def bi_stand(d, box):
    """奉璧：一块玉璧立在木座上。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=120)
    poly(d, box, [(0.340, 0.800), (0.660, 0.800), (0.630, 0.740), (0.370, 0.740)],
         fill=(150, 120, 88), outline=INK, w=2, a=222)
    line(d, box, [(0.370, 0.786), (0.630, 0.786)], col=(120, 96, 70), w=2, a=190)
    ellipse(d, box, 0.500, 0.480, 0.200, 0.214, fill=(226, 236, 222), outline=INK, w=2, a=232)
    ellipse(d, box, 0.500, 0.480, 0.070, 0.076, fill=(238, 232, 214), outline=INK, w=2, a=225)
    for k in range(8):
        ang = 2 * math.pi * k / 8
        ellipse(d, box, 0.500 + 0.132 * math.cos(ang), 0.480 + 0.142 * math.sin(ang),
                0.016, 0.014, fill=(196, 214, 196), outline=None, w=0, a=200)
    ellipse(d, box, 0.500, 0.480, 0.200, 0.214, fill=None, outline=(148, 172, 148), w=6, a=140)


def geese_pass(d, box):
    """苍鸿辞北塞：雁阵斜飞，远处关塞一线。"""
    poly(d, box, [(0.640, 0.800), (0.780, 0.800), (0.780, 0.640), (0.710, 0.600), (0.640, 0.640)],
         fill=(206, 198, 180), outline=INK, w=2, a=205)
    poly(d, box, [(0.700, 0.600), (0.740, 0.560), (0.780, 0.600)], fill=(206, 198, 180), outline=INK, w=1, a=190)
    line(d, box, [(0.600, 0.800), (0.860, 0.800)], col=INK2, w=1, a=130)
    line(d, box, [(0.04, 0.800), (0.60, 0.800)], col=(196, 192, 176), w=1, a=140)
    for k in range(6):
        x = 0.120 + k * 0.070
        y = 0.360 + k * 0.062 + (0.040 if k % 2 else 0.0)
        sc = 0.62 + 0.06 * k
        # 翅
        line(d, box, [(x - 0.040 * sc, y - 0.006), (x, y - 0.026 * sc), (x + 0.034 * sc, y + 0.004)],
             col=(96, 92, 84), w=2, a=225)
        line(d, box, [(x - 0.040 * sc, y - 0.006), (x - 0.006, y + 0.014), (x + 0.034 * sc, y + 0.004)],
             col=(96, 92, 84), w=2, a=200)
        ellipse(d, box, x - 0.044 * sc, y + 0.002, 0.012, 0.008, fill=(96, 92, 84), outline=None, w=0, a=225)


def gold_ring(d, box):
    """探镮：桑树中藏一只金环（羊祜探环故事）。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=120)
    line(d, box, [(0.420, 0.800), (0.432, 0.470), (0.400, 0.400)], col=(120, 100, 76), w=6, a=222)
    line(d, box, [(0.428, 0.560), (0.560, 0.500), (0.640, 0.470)], col=(120, 100, 76), w=4, a=212)
    line(d, box, [(0.424, 0.620), (0.320, 0.560), (0.260, 0.520)], col=(120, 100, 76), w=4, a=212)
    for (x, y, r) in ((0.596, 0.452, 0.060), (0.284, 0.500, 0.056), (0.400, 0.386, 0.058),
                      (0.470, 0.470, 0.048), (0.520, 0.520, 0.040), (0.350, 0.520, 0.040)):
        for k in range(4):
            ang = math.pi * (0.15 + 0.75 * k / 3)
            ellipse(d, box, x + r * 0.36 * math.cos(ang), y + r * 0.30 * math.sin(ang),
                    r * 0.36, r * 0.24, fill=(176, 192, 152), outline=(120, 138, 104), w=1, a=205)
    # 环，挂在枝上
    line(d, box, [(0.628, 0.486), (0.652, 0.520)], col=(150, 126, 84), w=2, a=200)
    ellipse(d, box, 0.664, 0.552, 0.046, 0.048, fill=(212, 178, 94), outline=INK, w=2, a=235)
    ellipse(d, box, 0.664, 0.552, 0.020, 0.021, fill=(236, 230, 208), outline=INK, w=1, a=222)
    # 落下的叶，示「探」过
    for (x, y) in ((0.700, 0.620), (0.742, 0.664)):
        ellipse(d, box, x, y, 0.018, 0.010, fill=(176, 192, 152), outline=(120, 138, 104), w=1, a=205)


def leopard_mist(d, box):
    """玄豹隐南山：雾中山影，一头黑豹伏着，只露脊、尾与眼。"""
    for k in range(4):
        ellipse(d, box, 0.260 + k * 0.200, 0.700 + (k % 2) * 0.026, 0.200, 0.052,
                fill=(240, 236, 224), outline=None, w=0, a=110)
    poly(d, box, [(0.060, 0.560), (0.300, 0.430), (0.560, 0.520), (0.940, 0.470), (0.940, 0.800), (0.060, 0.800)],
         fill=(226, 222, 208), outline=None, w=0, a=85)
    # 身：伏卧，背微弓
    poly(d, box, [(0.330, 0.716), (0.470, 0.690), (0.630, 0.686), (0.730, 0.716), (0.726, 0.752),
                  (0.560, 0.762), (0.400, 0.758)],
         fill=(72, 70, 68), outline=INK, w=2, a=228)
    # 头
    poly(d, box, [(0.290, 0.700), (0.348, 0.690), (0.360, 0.726), (0.336, 0.752), (0.286, 0.742)],
         fill=(72, 70, 68), outline=INK, w=2, a=230)
    for k in range(2):
        ellipse(d, box, 0.300 + k * 0.010, 0.706 + k * 0.006, 0.010, 0.008,
                fill=(120, 112, 96), outline=None, w=0, a=215)
    ellipse(d, box, 0.310, 0.712, 0.005, 0.004, fill=(238, 210, 128), a=238)
    # 腿
    for x in (0.380, 0.470, 0.640, 0.712):
        line(d, box, [(x, 0.756), (x - 0.006, 0.792)], col=(66, 64, 62), w=5, a=220)
        ellipse(d, box, x - 0.006, 0.794, 0.016, 0.008, fill=(66, 64, 62), outline=None, w=0, a=215)
    # 尾
    line(d, box, [(0.730, 0.740), (0.820, 0.700), (0.846, 0.660)], col=(66, 64, 62), w=5, a=220)
    # 斑
    for (x, y) in ((0.420, 0.716), (0.500, 0.706), (0.580, 0.716), (0.660, 0.730), (0.460, 0.744), (0.620, 0.746)):
        for k in range(3):
            ellipse(d, box, x + k * 0.008, y + k * 0.004, 0.011, 0.009,
                    fill=(150, 142, 120), outline=None, w=0, a=185)
    for k in range(2):
        ellipse(d, box, 0.300 + k * 0.300, 0.800, 0.220, 0.036, fill=(240, 236, 224), outline=None, w=0, a=150)


def bun_mist(d, box):
    """雾髻：女子侧影，顶上双髻高盘，雾自髻间起。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=118)
    for k in range(2):
        ellipse(d, box, 0.300 + k * 0.240, 0.500 + k * 0.030, 0.140, 0.032,
                fill=(245, 241, 231), outline=(228, 222, 210), w=1, a=120)
    poly(d, box, [(0.336, 0.800), (0.612, 0.800), (0.598, 0.690), (0.556, 0.616),
                  (0.452, 0.604), (0.376, 0.656), (0.350, 0.740)],
         fill=(150, 156, 174), outline=INK, w=2, a=215)
    ellipse(d, box, 0.480, 0.536, 0.106, 0.118, fill=(240, 226, 208), outline=INK, w=2, a=225)
    # 发：罩住上半个头，左右垂到耳
    poly(d, box, [(0.372, 0.556), (0.380, 0.470), (0.428, 0.428), (0.532, 0.424),
                  (0.582, 0.468), (0.584, 0.540), (0.556, 0.470), (0.470, 0.462), (0.392, 0.480)],
         fill=(72, 66, 60), outline=INK, w=1, a=226)
    # 双髻
    for (x, y, r) in ((0.424, 0.382, 0.056), (0.548, 0.372, 0.058)):
        ellipse(d, box, x, y, r, r, fill=(72, 66, 60), outline=INK, w=2, a=226)
        ellipse(d, box, x - r * 0.24, y - r * 0.26, r * 0.32, r * 0.28, fill=(108, 98, 88), outline=None, w=0, a=190)
    line(d, box, [(0.402, 0.424), (0.452, 0.440)], col=(72, 66, 60), w=4, a=215)
    line(d, box, [(0.568, 0.418), (0.516, 0.438)], col=(72, 66, 60), w=4, a=215)
    # 眉眼
    line(d, box, [(0.426, 0.542), (0.462, 0.528)], col=(70, 64, 58), w=2, a=215)
    line(d, box, [(0.424, 0.572), (0.448, 0.570)], col=(154, 122, 112), w=2, a=200)
    line(d, box, [(0.360, 0.400), (0.474, 0.368)], col=(190, 160, 108), w=2, a=210)


def coil_mist(d, box):
    """烟鬟：鬓边环髻低垂，烟自环间散。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=118)
    poly(d, box, [(0.330, 0.800), (0.620, 0.800), (0.606, 0.696), (0.566, 0.620),
                  (0.444, 0.608), (0.366, 0.664), (0.346, 0.744)],
         fill=(158, 148, 166), outline=INK, w=2, a=215)
    ellipse(d, box, 0.484, 0.532, 0.100, 0.114, fill=(240, 226, 208), outline=INK, w=2, a=225)
    poly(d, box, [(0.392, 0.496), (0.436, 0.436), (0.524, 0.430), (0.572, 0.484),
                  (0.542, 0.450), (0.456, 0.444)],
         fill=(74, 68, 62), outline=INK, w=1, a=220)
    # 顶上单髻
    ellipse(d, box, 0.484, 0.400, 0.070, 0.048, fill=(74, 68, 62), outline=INK, w=2, a=226)
    # 两垂环
    for cx in (0.386, 0.582):
        ellipse(d, box, cx, 0.566, 0.050, 0.062, fill=(74, 68, 62), outline=INK, w=2, a=226)
        line(d, box, [(cx - 0.040, 0.548), (cx - 0.030, 0.596)], col=(120, 108, 96), w=2, a=190)
    line(d, box, [(0.440, 0.540), (0.470, 0.522)], col=(70, 64, 58), w=2, a=210)
    line(d, box, [(0.498, 0.522), (0.532, 0.536)], col=(70, 64, 58), w=2, a=210)
    for k in range(3):
        ellipse(d, box, 0.560 + k * 0.060, 0.420 - k * 0.014, 0.046, 0.020,
                fill=(244, 240, 230), outline=(226, 220, 208), w=1, a=130)


def one_crane(d, box):
    """独鹤：一只白鹤独立，长颈回首。"""
    line(d, box, [(0.10, 0.780), (0.90, 0.780)], col=(174, 182, 170), w=5, a=125)
    for x in (0.486, 0.518):
        line(d, box, [(x, 0.600), (x, 0.780)], col=(162, 150, 116), w=3, a=215)
    ellipse(d, box, 0.512, 0.560, 0.150, 0.082, fill=(252, 250, 242), outline=INK, w=2, a=230)
    poly(d, box, [(0.394, 0.540), (0.370, 0.534), (0.300, 0.380), (0.326, 0.372)],
         fill=(252, 250, 242), outline=INK, w=2, a=230)
    ellipse(d, box, 0.318, 0.356, 0.044, 0.034, fill=(252, 250, 242), outline=INK, w=2, a=230)
    ellipse(d, box, 0.318, 0.330, 0.030, 0.012, fill=(190, 88, 74), outline=None, w=0, a=210)
    poly(d, box, [(0.278, 0.356), (0.212, 0.366), (0.278, 0.378)], fill=(206, 172, 96), outline=INK, w=1, a=222)
    ellipse(d, box, 0.304, 0.350, 0.006, 0.006, fill=(40, 36, 32), a=230)
    poly(d, box, [(0.646, 0.548), (0.740, 0.560), (0.744, 0.512)], fill=(228, 226, 216), outline=INK, w=1, a=212)
    poly(d, box, [(0.420, 0.520), (0.520, 0.512), (0.516, 0.480), (0.428, 0.488)],
         fill=(60, 56, 52), outline=INK, w=1, a=215)


def two_pheasants(d, box):
    """双鹇：一对白鹇，长尾低垂。"""
    line(d, box, [(0.10, 0.778), (0.90, 0.778)], col=(174, 182, 170), w=5, a=122)
    for (cx, cy, flip) in ((0.352, 0.646, False), (0.664, 0.660, True)):
        sg = -1 if flip else 1
        # 尾（先画，垂在身后）
        for k in range(3):
            line(d, box, [(cx + sg * 0.088, cy + 0.030), (cx + sg * 0.190, cy + 0.090),
                          (cx + sg * 0.236, cy + 0.150)], col=(226, 224, 212), w=3, a=205)
        ellipse(d, box, cx, cy, 0.108, 0.066, fill=(252, 250, 242), outline=INK, w=2, a=232)
        poly(d, box, [(cx - sg * 0.062, cy - 0.038), (cx - sg * 0.086, cy - 0.030),
                      (cx - sg * 0.118, cy - 0.108), (cx - sg * 0.096, cy - 0.112)],
             fill=(252, 250, 242), outline=INK, w=2, a=232)
        hx, hy = cx - sg * 0.112, cy - 0.122
        ellipse(d, box, hx, hy, 0.032, 0.026, fill=(252, 250, 242), outline=INK, w=2, a=232)
        ellipse(d, box, hx, hy - 0.024, 0.024, 0.011, fill=(196, 74, 66), outline=None, w=0, a=215)
        poly(d, box, [(hx + sg * 0.022, hy + 0.002), (hx + sg * 0.058, hy + 0.010), (hx + sg * 0.022, hy + 0.016)],
             fill=(206, 168, 96), outline=INK, w=1, a=222)
        ellipse(d, box, hx + sg * 0.006, hy - 0.008, 0.005, 0.005, fill=(40, 36, 32), a=230)
        for x in (cx - 0.026, cx + 0.026):
            line(d, box, [(x, cy + 0.058), (x, cy + 0.132)], col=(160, 150, 116), w=2, a=210)


def ox_gorge(d, box):
    """黄牛峡：两岸峭壁夹江，崖上一头黄牛。"""
    line(d, box, [(0.02, 0.800), (0.98, 0.800)], col=(158, 158, 146), w=2, a=150)
    poly(d, box, [(0.030, 0.800), (0.310, 0.800), (0.300, 0.600), (0.268, 0.430),
                  (0.180, 0.404), (0.120, 0.430), (0.070, 0.600)],
         fill=(190, 188, 170), outline=INK, w=2, a=208)
    poly(d, box, [(0.690, 0.800), (0.970, 0.800), (0.930, 0.590), (0.860, 0.452),
                  (0.760, 0.470), (0.706, 0.600)],
         fill=(192, 190, 172), outline=INK, w=2, a=206)
    for (x0, x1) in ((0.070, 0.120), (0.930, 0.860)):
        line(d, box, [(x0, 0.600), (x1, 0.452)], col=(148, 148, 132), w=1, a=170)
    poly(d, box, [(0.300, 0.740), (0.700, 0.740), (0.700, 0.800), (0.300, 0.800)],
         fill=(158, 180, 172), outline=INK, w=1, a=205)
    for k in range(4):
        line(d, box, [(0.330 + k * 0.096, 0.766), (0.372 + k * 0.096, 0.758)], col=(212, 222, 214), w=1, a=145)
    # 崖顶黄牛
    poly(d, box, [(0.132, 0.394), (0.236, 0.386), (0.252, 0.414), (0.232, 0.442), (0.142, 0.440)],
         fill=(206, 174, 112), outline=INK, w=2, a=228)
    poly(d, box, [(0.132, 0.394), (0.104, 0.378), (0.098, 0.352), (0.116, 0.344)],
         fill=(206, 174, 112), outline=INK, w=2, a=228)
    line(d, box, [(0.098, 0.352), (0.078, 0.334)], col=(130, 106, 74), w=2, a=215)
    ellipse(d, box, 0.112, 0.360, 0.005, 0.005, fill=(40, 36, 32), a=230)
    for k in range(4):
        line(d, box, [(0.150 + k * 0.028, 0.440), (0.148 + k * 0.028, 0.466)], col=(150, 126, 86), w=2, a=205)


def horse_mount(d, box):
    """金马山：山巅一匹金马，昂首。"""
    poly(d, box, [(0.100, 0.800), (0.500, 0.450), (0.900, 0.800)],
         fill=(192, 190, 170), outline=INK, w=2, a=205)
    line(d, box, [(0.500, 0.450), (0.560, 0.800)], col=(146, 146, 130), w=1, a=165)
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=120)
    # 身
    ellipse(d, box, 0.470, 0.372, 0.116, 0.056, fill=(212, 176, 96), outline=INK, w=2, a=232)
    # 颈
    poly(d, box, [(0.372, 0.360), (0.352, 0.288), (0.330, 0.264), (0.306, 0.286), (0.320, 0.322), (0.348, 0.392)],
         fill=(212, 176, 96), outline=INK, w=2, a=230)
    # 头
    poly(d, box, [(0.330, 0.264), (0.288, 0.262), (0.274, 0.284), (0.306, 0.294)],
         fill=(212, 176, 96), outline=INK, w=2, a=228)
    ellipse(d, box, 0.316, 0.268, 0.005, 0.004, fill=(40, 36, 32), a=235)
    # 耳与鬃
    line(d, box, [(0.330, 0.262), (0.334, 0.240)], col=(150, 116, 60), w=2, a=210)
    for k in range(4):
        line(d, box, [(0.348 + k * 0.010, 0.276 + k * 0.026), (0.368 + k * 0.010, 0.282 + k * 0.026)],
             col=(150, 116, 60), w=3, a=205)
    # 四腿
    for (x, y) in ((0.396, 0.412), (0.436, 0.418), (0.512, 0.418), (0.552, 0.410)):
        line(d, box, [(x, y), (x - 0.002, y + 0.048)], col=(150, 116, 60), w=3, a=214)
    # 尾
    line(d, box, [(0.582, 0.386), (0.626, 0.440), (0.636, 0.490)], col=(150, 116, 60), w=4, a=215)


def north_sea_hall(d, box):
    """孔北海：北海相府，门前客满。"""
    line(d, box, [(0.10, 0.816), (0.90, 0.816)], col=INK2, w=1, a=125)
    poly(d, box, [(0.200, 0.816), (0.800, 0.816), (0.800, 0.560), (0.200, 0.560)],
         fill=(210, 200, 178), outline=INK, w=2, a=212)
    poly(d, box, [(0.150, 0.560), (0.850, 0.560), (0.800, 0.480), (0.200, 0.480)],
         fill=(152, 134, 104), outline=INK, w=2, a=215)
    poly(d, box, [(0.440, 0.816), (0.560, 0.816), (0.560, 0.600), (0.500, 0.576), (0.440, 0.600)],
         fill=(120, 100, 80), outline=INK, w=2, a=222)
    for k in range(4):
        line(d, box, [(0.260 + k * 0.150, 0.560), (0.260 + k * 0.150, 0.480)], col=(120, 100, 80), w=3, a=205)
    figure(d, box, 0.276, 0.700, s=0.60, robe=(176, 160, 130))
    figure(d, box, 0.352, 0.706, s=0.60, robe=(150, 142, 168))
    figure(d, box, 0.690, 0.700, s=0.60, robe=(198, 186, 160))
    figure(d, box, 0.500, 0.690, s=0.64, robe=(120, 128, 148))


def east_mountain(d, box):
    """谢东山：山腰平石，一人在石上抱膝坐着看云。"""
    poly(d, box, [(0.030, 0.800), (0.470, 0.400), (0.960, 0.800)],
         fill=(192, 190, 168), outline=INK, w=2, a=205)
    line(d, box, [(0.470, 0.400), (0.530, 0.800)], col=(146, 146, 130), w=1, a=165)
    line(d, box, [(0.02, 0.800), (0.98, 0.800)], col=INK2, w=1, a=118)
    poly(d, box, [(0.140, 0.610), (0.360, 0.596), (0.386, 0.628), (0.156, 0.646)],
         fill=(208, 202, 184), outline=INK, w=2, a=215)
    # 坐者
    ellipse(d, box, 0.246, 0.526, 0.030, 0.030, fill=(240, 226, 208), outline=INK, w=2, a=228)
    poly(d, box, [(0.216, 0.512), (0.246, 0.488), (0.280, 0.514), (0.246, 0.498)],
         fill=(72, 66, 60), outline=INK, w=1, a=222)
    poly(d, box, [(0.216, 0.556), (0.278, 0.556), (0.286, 0.608), (0.206, 0.608)],
         fill=(150, 160, 178), outline=INK, w=2, a=222)
    poly(d, box, [(0.206, 0.608), (0.300, 0.604), (0.310, 0.626), (0.212, 0.630)],
         fill=(140, 150, 168), outline=INK, w=2, a=218)
    line(d, box, [(0.284, 0.572), (0.330, 0.590)], col=(238, 224, 206), w=5, a=225)
    # 松
    line(d, box, [(0.760, 0.740), (0.752, 0.540)], col=(120, 98, 74), w=4, a=218)
    for k in range(3):
        y = 0.578 + k * 0.054
        line(d, box, [(0.752, y), (0.688 - k * 0.008, y - 0.028)], col=(128, 148, 112), w=2, a=180)
        line(d, box, [(0.752, y), (0.820 + k * 0.008, y - 0.028)], col=(128, 148, 112), w=2, a=180)


def envoy_boat(d, box):
    """使越：一舟南下，使者持节立船头。"""
    for i in range(3):
        line(d, box, [(0.04, 0.772 + i * 0.018), (0.96, 0.772 + i * 0.018)], col=(120, 150, 156), w=1, a=100)
    poly(d, box, [(0.140, 0.746), (0.860, 0.746), (0.780, 0.812), (0.220, 0.812)],
         fill=(112, 88, 64), outline=INK, w=2, a=225)
    poly(d, box, [(0.760, 0.746), (0.860, 0.746), (0.880, 0.700), (0.790, 0.700)],
         fill=(134, 108, 80), outline=INK, w=2, a=218)
    figure(d, box, 0.500, 0.612, s=0.82, robe=(206, 200, 188))
    # 节
    line(d, box, [(0.560, 0.650), (0.600, 0.380)], col=(120, 96, 72), w=4, a=225)
    for k in range(3):
        poly(d, box, [(0.596, 0.392), (0.634 + k * 0.016, 0.360 + k * 0.014), (0.606, 0.348 + k * 0.013)],
             fill=(178, 130, 96), outline=INK, w=1, a=210)


def army_camp(d, box):
    """征蛮：连营三帐，枪旗列前。"""
    line(d, box, [(0.03, 0.800), (0.97, 0.800)], col=(158, 158, 146), w=2, a=150)
    for (cx, r) in ((0.240, 0.150), (0.520, 0.176), (0.780, 0.124)):
        poly(d, box, [(cx - r, 0.780), (cx + r, 0.780), (cx, 0.780 - r * 1.70)],
             fill=(216, 208, 188), outline=INK, w=2, a=222)
        line(d, box, [(cx, 0.780 - r * 1.70), (cx, 0.780 - r * 1.86)], col=(120, 96, 72), w=2, a=210)
        poly(d, box, [(cx, 0.780 - r * 1.86), (cx + 0.044, 0.780 - r * 1.82), (cx, 0.780 - r * 1.72)],
             fill=(186, 106, 90), outline=INK, w=1, a=215)
        line(d, box, [(cx - r * 0.16, 0.780), (cx - r * 0.16, 0.706)], col=(150, 128, 96), w=1, a=185)
    for k in range(5):
        x = 0.120 + k * 0.195
        line(d, box, [(x, 0.790), (x + 0.014, 0.640)], col=(120, 100, 74), w=2, a=205)
        poly(d, box, [(x + 0.014, 0.640), (x + 0.014, 0.662), (x + 0.018, 0.652)], fill=(120, 100, 74), outline=None, w=0, a=180)


def white_general(d, box):
    """骁将白袍：白袍一将，持戟而立。"""
    line(d, box, [(0.03, 0.800), (0.97, 0.800)], col=INK2, w=1, a=125)
    # 盔
    poly(d, box, [(0.396, 0.616), (0.460, 0.552), (0.524, 0.616), (0.460, 0.638)],
         fill=(206, 210, 214), outline=INK, w=2, a=230)
    line(d, box, [(0.460, 0.552), (0.460, 0.516)], col=(170, 96, 82), w=3, a=220)
    ellipse(d, box, 0.460, 0.508, 0.014, 0.018, fill=(178, 98, 84), outline=INK, w=1, a=220)
    # 面
    ellipse(d, box, 0.460, 0.656, 0.032, 0.030, fill=(240, 226, 208), outline=INK, w=2, a=228)
    # 甲身
    poly(d, box, [(0.392, 0.686), (0.528, 0.686), (0.548, 0.790), (0.372, 0.790)],
         fill=(246, 244, 238), outline=INK, w=2, a=230)
    for k in range(3):
        line(d, box, [(0.382 + k * 0.004, 0.712 + k * 0.026), (0.538 - k * 0.004, 0.712 + k * 0.026)],
             col=(188, 192, 198), w=2, a=200)
    for side in (-1, 1):
        ellipse(d, box, 0.460 + side * 0.076, 0.696, 0.028, 0.019,
                fill=(238, 236, 230), outline=INK, w=2, a=228)
        line(d, box, [(0.460 + side * 0.074, 0.706), (0.460 + side * 0.108, 0.752)],
             col=(238, 236, 230), w=7, a=228)
    for x in (0.436, 0.486):
        line(d, box, [(x, 0.782), (x - 0.004, 0.800)], col=(120, 116, 108), w=4, a=220)
    # 戟
    line(d, box, [(0.588, 0.560), (0.606, 0.800)], col=(120, 100, 76), w=4, a=224)
    poly(d, box, [(0.588, 0.560), (0.556, 0.534), (0.588, 0.506), (0.618, 0.534)],
         fill=(206, 212, 218), outline=INK, w=2, a=228)
    poly(d, box, [(0.588, 0.534), (0.634, 0.548), (0.584, 0.556)], fill=(206, 212, 218), outline=INK, w=1, a=222)


def patched_child(d, box):
    """小儿斑衣：一个背影小孩，衣上百衲五色。"""
    line(d, box, [(0.03, 0.800), (0.97, 0.800)], col=INK2, w=1, a=118)
    # 背影：发与双髻
    ellipse(d, box, 0.500, 0.556, 0.036, 0.042, fill=(74, 68, 62), outline=INK, w=2, a=228)
    for k in range(2):
        ellipse(d, box, 0.500 + (k * 2 - 1) * 0.034, 0.516, 0.014, 0.014,
                fill=(74, 68, 62), outline=INK, w=1, a=222)
    # 颈
    line(d, box, [(0.500, 0.600), (0.500, 0.620)], col=(238, 224, 206), w=8, a=225)
    # 衣身
    poly(d, box, [(0.440, 0.628), (0.560, 0.628), (0.576, 0.762), (0.424, 0.762)],
         fill=(238, 232, 218), outline=INK, w=2, a=228)
    random.seed(23)
    colors = [(196, 116, 102), (176, 186, 140), (148, 162, 186), (212, 176, 110), (188, 144, 166), (150, 174, 156)]
    for k in range(18):
        cx = 0.442 + 0.017 * (k % 9)
        cy = 0.638 + 0.030 * (k // 9)
        w_ = 0.014 + 0.004 * (k % 2)
        poly(d, box, [(cx, cy), (cx + w_, cy + 0.004), (cx + w_ - 0.002, cy + 0.024), (cx - 0.002, cy + 0.020)],
             fill=colors[k % 6], outline=None, w=0, a=200)
    # 袖
    line(d, box, [(0.442, 0.660), (0.404, 0.712)], col=(238, 232, 218), w=7, a=225)
    line(d, box, [(0.558, 0.660), (0.596, 0.712)], col=(238, 232, 218), w=7, a=225)
    # 腿
    for x in (0.472, 0.528):
        line(d, box, [(x, 0.762), (x, 0.800)], col=(176, 168, 156), w=4, a=222)


# ── 下平一先（046–048）新增画具 ────────────────────────────────


def sun_clear(d, box):
    """晴：一轮大日，天空横纹，远鸟两点。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=(160, 158, 146), w=2, a=140)
    for k in range(4):
        line(d, box, [(0.08, 0.230 + k * 0.052), (0.92, 0.222 + k * 0.052)], col=(186, 196, 198), w=2, a=110)
    ellipse(d, box, 0.500, 0.470, 0.150, 0.152, fill=(238, 214, 158), outline=None, w=0, a=170)
    ellipse(d, box, 0.500, 0.470, 0.108, 0.110, fill=(230, 178, 120), outline=INK, w=2, a=215)
    for k in range(8):
        ang = 2 * math.pi * k / 8
        line(d, box, [(0.500 + 0.152 * math.cos(ang), 0.470 + 0.158 * math.sin(ang)),
                      (0.500 + 0.196 * math.cos(ang), 0.470 + 0.204 * math.sin(ang))],
             col=(206, 176, 130), w=2, a=150)
    birds_far(d, box, "goose", 2, 0.190)
    for (x, y) in ((0.180, 0.720), (0.800, 0.700)):
        line(d, box, [(x, y), (x + 0.030, y - 0.028)], col=(150, 168, 140), w=2, a=170)


def rain_sky(d, box):
    """雨：一片云，斜雨成行，地上有水纹。"""
    cloud(d, box, 4)
    rain(d, box, 5)
    line(d, box, [(0.06, 0.796), (0.94, 0.796)], col=(150, 168, 172), w=2, a=170)
    for k, (x, w) in enumerate(((0.26, 0.14), (0.58, 0.20), (0.80, 0.10))):
        ellipse(d, box, x, 0.788 + 0.010 * k, w, 0.014, fill=(190, 208, 210), outline=None, w=0, a=150)


def dew_blossom(d, box):
    """珠缀花梢：一枝斜出，花上挂露，露点垂而将坠。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=115)
    line(d, box, [(0.120, 0.700), (0.520, 0.470), (0.850, 0.320)], col=(126, 104, 78), w=5, a=225)
    for k, (x, y, r) in enumerate(((0.500, 0.440, 0.052), (0.680, 0.380, 0.044), (0.820, 0.318, 0.038))):
        for i in range(5):
            ang = 2 * math.pi * i / 5 - 1.2
            ellipse(d, box, x + r * 0.62 * math.cos(ang), y + r * 0.58 * math.sin(ang),
                    r * 0.46, r * 0.40, fill=(232, 210, 214), outline=(178, 150, 156), w=1, a=205)
        ellipse(d, box, x, y, r * 0.30, r * 0.30, fill=(224, 190, 146), outline=None, w=0, a=200)
        ellipse(d, box, x + r * 0.10, y + r * 0.62, 0.014, 0.020, fill=(206, 226, 232), outline=(140, 168, 178), w=1, a=225)
        ellipse(d, box, x + r * 0.10, y + r * 0.60, 0.005, 0.008, fill=(248, 250, 250), outline=None, w=0, a=235)
    for x in (0.300, 0.420, 0.760):
        line(d, box, [(x, 0.560), (x, 0.660)], col=(140, 122, 96), w=1, a=150)


def mist_tree(d, box):
    """练横树杪：树梢上一道白练似的雾，横着不动。"""
    line(d, box, [(0.10, 0.800), (0.90, 0.800)], col=INK2, w=1, a=115)
    line(d, box, [(0.460, 0.800), (0.470, 0.560), (0.452, 0.440)], col=(112, 92, 68), w=7, a=228)
    for (x, y, dx, dy) in ((0.340, 0.500, -0.140, -0.070), (0.600, 0.480, 0.150, -0.080),
                           (0.470, 0.400, 0.000, -0.130), (0.400, 0.560, -0.120, 0.010),
                           (0.560, 0.560, 0.130, 0.000)):
        line(d, box, [(0.470, 0.560), (x, y), (x + dx, y + dy)], col=(112, 92, 68), w=4, a=210)
    random.seed(51)
    for _ in range(26):
        x = 0.180 + 0.640 * random.random()
        y = 0.330 + 0.180 * random.random()
        line(d, box, [(x, y), (x + 0.026, y + 0.016)], col=(138, 152, 122), w=2, a=170)
    for k, y in enumerate((0.396, 0.428, 0.460)):
        pts = [(0.08 + 0.020 * k, y + 0.006 * math.sin(k)), (0.30, y - 0.010), (0.52, y + 0.008),
               (0.74, y - 0.006), (0.92 - 0.020 * k, y + 0.004)]
        poly(d, box, pts + [(0.92 - 0.020 * k, y + 0.026), (0.08 + 0.020 * k, y + 0.030)],
             fill=(240, 242, 238), outline=(206, 208, 200), w=1, a=185 - 18 * k)


def wine_flag(d, box):
    """沽酒旆：村店门前，酒旗被旋风卷起。"""
    wine_house(d, box)
    pts = []
    for k in range(30):
        t = k / 29
        r = 0.030 + 0.070 * t
        pts.append((0.300 + r * math.cos(4.4 * t + 1.2), 0.560 - 0.040 * t - r * math.sin(4.4 * t + 1.2) * 0.5))
    line(d, box, [(0.150, 0.700), (0.180, 0.640)], col=(150, 140, 120), w=2, a=160)
    line(d, box, pts, col=(154, 144, 124), w=2, a=180)
    for k in range(3):
        line(d, box, [(0.170 + k * 0.030, 0.588 - k * 0.016), (0.246 + k * 0.030, 0.560 - k * 0.020)],
             col=(170, 160, 138), w=1, a=160)


def fish_boat(d, box):
    """卖鱼船：长川绿波上一条小船，船头摆两尾鲜鱼。"""
    boat_wave(d, box)
    for (x, y) in ((0.368, 0.500), (0.468, 0.492)):
        ellipse(d, box, x, y, 0.048, 0.019, fill=(202, 212, 202), outline=INK, w=2, a=226)
        poly(d, box, [(x + 0.042, y), (x + 0.082, y - 0.022), (x + 0.082, y + 0.022)],
             fill=(202, 212, 202), outline=INK, w=2, a=220)
        ellipse(d, box, x - 0.030, y - 0.004, 0.006, 0.006, fill=INK, outline=None, w=0, a=230)
        line(d, box, [(x - 0.008, y - 0.012), (x - 0.008, y + 0.012)], col=(150, 166, 154), w=1, a=175)
    poly(d, box, [(0.560, 0.466), (0.640, 0.466), (0.626, 0.512), (0.572, 0.512)],
         fill=(200, 186, 158), outline=INK, w=2, a=220)


def suwu_staff(d, box):
    """苏武节：雪地上一人持节，节旄已落；旁一羊低头。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=(178, 188, 192), w=2, a=150)
    figure(d, box, 0.310, 0.470, 1.05, hair=INK, robe=(228, 226, 214), hat=True)
    line(d, box, [(0.392, 0.796), (0.386, 0.246)], col=(120, 96, 66), w=4, a=228)
    ellipse(d, box, 0.386, 0.240, 0.016, 0.012, fill=(150, 126, 92), outline=INK, w=1, a=220)
    for k in range(5):
        x = 0.386 + (k - 2) * 0.014
        line(d, box, [(x, 0.250), (x + (k - 2) * 0.006, 0.312 + 0.020 * (k % 2))], col=(196, 170, 142), w=2, a=185)
    # 羊
    ellipse(d, box, 0.690, 0.664, 0.104, 0.060, fill=(242, 240, 230), outline=INK, w=2, a=228)
    ellipse(d, box, 0.586, 0.628, 0.032, 0.028, fill=(238, 234, 222), outline=INK, w=2, a=224)
    poly(d, box, [(0.562, 0.618), (0.540, 0.612), (0.560, 0.634)], fill=(226, 220, 206), outline=INK, w=1, a=210)
    ellipse(d, box, 0.578, 0.622, 0.006, 0.006, fill=INK, outline=None, w=0, a=228)
    for dx in (-0.058, -0.014, 0.046, 0.086):
        line(d, box, [(0.690 + dx, 0.716), (0.690 + dx, 0.794)], col=(140, 132, 118), w=3, a=205)
    line(d, box, [(0.790, 0.660), (0.828, 0.628)], col=(226, 220, 206), w=3, a=190)


def zhengqian_felt(d, box):
    """郑虔毡：一条冷毡铺在地上，人坐毡上就着柿叶写字。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=120)
    poly(d, box, [(0.200, 0.712), (0.780, 0.700), (0.820, 0.788), (0.170, 0.792)],
         fill=(198, 186, 162), outline=INK, w=2, a=222)
    for k in range(9):
        x = 0.210 + k * 0.062
        line(d, box, [(x, 0.720 + 0.006 * (k % 2)), (x + 0.010, 0.786)], col=(170, 158, 136), w=1, a=150)
    # 坐者
    ellipse(d, box, 0.400, 0.492, 0.048, 0.054, fill=(246, 240, 224), outline=INK, w=2, a=232)
    poly(d, box, [(0.344, 0.430), (0.400, 0.396), (0.456, 0.430)], fill=INK2, outline=INK, w=1, a=170)
    poly(d, box, [(0.324, 0.548), (0.476, 0.548), (0.516, 0.706), (0.286, 0.706)],
         fill=WASH["grey"], outline=INK, w=2, a=210)
    line(d, box, [(0.330, 0.640), (0.476, 0.700)], col=(186, 180, 164), w=2, a=170)
    # 笔下柿叶
    poly(d, box, [(0.560, 0.700), (0.720, 0.664), (0.760, 0.712), (0.586, 0.744)],
         fill=(214, 190, 160), outline=INK, w=2, a=218)
    line(d, box, [(0.470, 0.560), (0.600, 0.664)], col=(120, 96, 66), w=3, a=210)
    for k in range(3):
        line(d, box, [(0.610 + k * 0.028, 0.676 + k * 0.014), (0.650 + k * 0.028, 0.700 + k * 0.014)],
             col=(120, 108, 92), w=1, a=170)


def pillow_dream(d, box):
    """枕中之客：榻上一客枕着，梦里楼台浮在枕上。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=120)
    # 榻
    poly(d, box, [(0.150, 0.700), (0.700, 0.700), (0.700, 0.742), (0.150, 0.742)],
         fill=(158, 128, 94), outline=INK, w=2, a=220)
    for x in (0.190, 0.420, 0.660):
        line(d, box, [(x, 0.742), (x, 0.796)], col=(124, 100, 74), w=4, a=210)
    # 枕
    poly(d, box, [(0.196, 0.652), (0.336, 0.646), (0.340, 0.700), (0.198, 0.706)],
         fill=(230, 224, 208), outline=INK, w=2, a=226)
    # 客：侧卧，头在枕，身覆被
    ellipse(d, box, 0.372, 0.638, 0.044, 0.044, fill=(244, 236, 220), outline=INK, w=2, a=228)
    poly(d, box, [(0.344, 0.602), (0.372, 0.586), (0.402, 0.602)], fill=INK2, outline=INK, w=1, a=170)
    line(d, box, [(0.388, 0.640), (0.408, 0.640)], col=INK, w=2, a=210)
    poly(d, box, [(0.414, 0.646), (0.664, 0.664), (0.680, 0.700), (0.414, 0.700)],
         fill=(206, 200, 182), outline=INK, w=2, a=222)
    for k in range(2):
        line(d, box, [(0.446 + k * 0.070, 0.664), (0.446 + k * 0.070, 0.700)], col=(176, 170, 152), w=2, a=170)
    # 梦：云头里一座楼
    for k in range(3):
        ellipse(d, box, 0.560 + k * 0.048, 0.532 - k * 0.026, 0.030 + 0.012 * k, 0.026 + 0.010 * k,
                fill=(246, 244, 236), outline=(186, 184, 172), w=1, a=185)
    poly(d, box, [(0.660, 0.470), (0.760, 0.400), (0.860, 0.470), (0.760, 0.510)],
         fill=(234, 232, 220), outline=(168, 166, 154), w=1, a=195)
    poly(d, box, [(0.716, 0.492), (0.760, 0.452), (0.804, 0.492), (0.760, 0.512)],
         fill=(196, 194, 182), outline=(150, 148, 136), w=1, a=190)
    for k in range(2):
        line(d, box, [(0.736 + k * 0.040, 0.506), (0.736 + k * 0.040, 0.540)], col=(150, 148, 136), w=1, a=160)


def gourd_world(d, box):
    """壶中日月：药葫芦一只，壶里有日、有月、有楼。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=120)
    # 葫芦：上小下大，腰束
    for (cx, cy, rx, ry) in ((0.500, 0.470, 0.088, 0.080), (0.500, 0.616, 0.130, 0.116)):
        ellipse(d, box, cx, cy, rx, ry, fill=(216, 202, 174), outline=INK, w=2, a=228)
    line(d, box, [(0.412, 0.532), (0.442, 0.556)], col=INK, w=2, a=200)
    line(d, box, [(0.588, 0.532), (0.558, 0.556)], col=INK, w=2, a=200)
    poly(d, box, [(0.456, 0.402), (0.544, 0.402), (0.540, 0.382), (0.460, 0.382)],
         fill=(190, 178, 152), outline=INK, w=2, a=222)
    # 壶口
    poly(d, box, [(0.470, 0.344), (0.530, 0.344), (0.526, 0.386), (0.474, 0.386)],
         fill=(206, 192, 166), outline=INK, w=2, a=220)
    # 壶内：日、月、楼
    ellipse(d, box, 0.432, 0.570, 0.026, 0.028, fill=(234, 196, 132), outline=None, w=0, a=205)
    ellipse(d, box, 0.578, 0.556, 0.020, 0.026, fill=(238, 238, 226), outline=(186, 186, 174), w=1, a=200)
    poly(d, box, [(0.452, 0.690), (0.512, 0.638), (0.560, 0.690)], fill=(198, 192, 174), outline=INK, w=1, a=190)
    for k in range(2):
        line(d, box, [(0.476 + k * 0.026, 0.690), (0.476 + k * 0.026, 0.714)], col=(160, 154, 136), w=2, a=175)
    for k in range(3):
        line(d, box, [(0.430 + k * 0.050, 0.724), (0.436 + k * 0.050, 0.740)], col=(150, 158, 132), w=1, a=160)


def halberd_sun(d, box):
    """挥戈退日：一人横戈，日轮西退，天边留一道回弧。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=125)
    figure(d, box, 0.300, 0.500, 1.05, hair=INK, robe=WASH["blue"], hat=True)
    line(d, box, [(0.376, 0.796), (0.560, 0.240)], col=(128, 104, 74), w=4, a=228)
    # 戈援：横出的一撇
    poly(d, box, [(0.548, 0.258), (0.640, 0.222), (0.646, 0.246), (0.554, 0.284)],
         fill=(170, 172, 164), outline=INK, w=2, a=222)
    # 戈柲上端小刺
    poly(d, box, [(0.552, 0.238), (0.578, 0.206), (0.574, 0.246)], fill=(170, 172, 164), outline=INK, w=1, a=215)
    ellipse(d, box, 0.756, 0.404, 0.084, 0.086, fill=(232, 186, 128), outline=INK, w=2, a=215)
    for k in range(6):
        ang = -0.9 + 1.5 * k / 5
        line(d, box, [(0.756 + 0.098 * math.cos(ang), 0.404 + 0.100 * math.sin(ang)),
                      (0.756 + 0.134 * math.cos(ang), 0.404 + 0.138 * math.sin(ang))],
             col=(204, 172, 126), w=2, a=150)
    for k in range(5):
        t = k / 4
        ax = 0.756 + 0.146 * math.cos(-0.4 + 0.9 * t)
        ay = 0.404 - 0.186 * math.sin(-0.4 + 0.9 * t) - 0.062 * t
        ellipse(d, box, ax, ay, 0.007, 0.007, fill=(178, 158, 130), outline=None, w=0, a=190)


def tube_sky(d, box):
    """持管窥天：一人举竹管对眼，管口只圈出一小块天。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=125)
    figure(d, box, 0.300, 0.510, 1.02, hair=INK, robe=WASH["grey"], hat=True)
    # 竹管：自手举至眼前
    line(d, box, [(0.368, 0.596), (0.486, 0.470)], col=(176, 156, 112), w=9, a=228)
    line(d, box, [(0.368, 0.596), (0.486, 0.470)], col=(136, 116, 80), w=2, a=200)
    ellipse(d, box, 0.486, 0.470, 0.016, 0.016, fill=(246, 248, 244), outline=INK, w=2, a=225)
    # 一小块天：虚线圆圈住管口所见
    ellipse(d, box, 0.660, 0.352, 0.120, 0.142, fill=None, outline=(186, 182, 168), w=1, a=145)
    for (sx, sy, r) in ((0.700, 0.286, 0.007), (0.612, 0.420, 0.008), (0.792, 0.404, 0.006)):
        ellipse(d, box, sx, sy, r, r, fill=(178, 174, 158), outline=None, w=0, a=170)
    # 天上大片的云，只在圈外
    for k in range(3):
        line(d, box, [(0.700 + k * 0.030, 0.250 + k * 0.020), (0.900, 0.236 + k * 0.020)],
             col=(196, 200, 196), w=2, a=120)


def jiaying_ding(d, box):
    """郏鄏鼎：一只方鼎，两耳三足，腹上一道饕餮纹。"""
    line(d, box, [(0.08, 0.800), (0.92, 0.800)], col=INK2, w=1, a=125)
    poly(d, box, [(0.310, 0.470), (0.690, 0.470), (0.664, 0.706), (0.336, 0.706)],
         fill=(170, 174, 166), outline=INK, w=2, a=222)
    poly(d, box, [(0.290, 0.452), (0.710, 0.452), (0.700, 0.482), (0.300, 0.482)],
         fill=(184, 188, 178), outline=INK, w=2, a=225)
    # 两耳
    for x0 in (0.300, 0.640):
        x, y = P(box, x0 + 0.032, 0.456)
        rx = 0.044 * (box[2] - box[0]); ry = 0.056 * (box[3] - box[1])
        d.arc([x - rx, y - ry, x + rx, y + ry], 180, 360, fill=(150, 154, 146, 232), width=5)
    # 三足
    for x in (0.372, 0.500, 0.628):
        line(d, box, [(x, 0.702), (x + 0.004, 0.792)], col=(150, 154, 146), w=7, a=222)
        ellipse(d, box, x + 0.004, 0.792, 0.024, 0.010, fill=(160, 164, 156), outline=INK, w=1, a=215)
    # 腹纹
    for k in range(2):
        line(d, box, [(0.340, 0.512 + k * 0.032), (0.660, 0.512 + k * 0.032)], col=(126, 130, 122), w=2, a=185)
    line(d, box, [(0.336, 0.614), (0.664, 0.614)], col=(126, 130, 122), w=2, a=185)
    for k in range(4):
        x = 0.372 + k * 0.086
        poly(d, box, [(x, 0.638), (x + 0.034, 0.660), (x + 0.034, 0.686)], fill=None, outline=(132, 136, 128), w=1, a=170)


def wucheng_xian(d, box):
    """武城弦：小城墙下一张琴案，弦上有人弹，城外一人听。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=(160, 158, 146), w=2, a=140)
    poly(d, box, [(0.060, 0.800), (0.060, 0.600), (0.290, 0.600), (0.290, 0.800)],
         fill=(206, 198, 180), outline=INK, w=2, a=205)
    for k in range(6):
        poly(d, box, [(0.060 + k * 0.042, 0.600), (0.084 + k * 0.042, 0.578), (0.108 + k * 0.042, 0.600)],
             fill=(206, 198, 180), outline=INK, w=1, a=190)
    line(d, box, [(0.180, 0.640), (0.180, 0.800)], col=(184, 176, 158), w=1, a=165)
    # 琴案
    poly(d, box, [(0.330, 0.660), (0.800, 0.660), (0.790, 0.688), (0.340, 0.688)],
         fill=(168, 140, 108), outline=INK, w=2, a=220)
    for x in (0.372, 0.470, 0.660, 0.762):
        line(d, box, [(x, 0.688), (x + (-0.012 if x < 0.55 else 0.012), 0.796)], col=(150, 128, 100), w=3, a=205)
    # 琴
    poly(d, box, [(0.372, 0.618), (0.742, 0.618), (0.742, 0.652), (0.372, 0.652)],
         fill=(178, 156, 126), outline=INK, w=2, a=224)
    poly(d, box, [(0.352, 0.612), (0.386, 0.604), (0.386, 0.652), (0.356, 0.656)],
         fill=(150, 130, 104), outline=INK, w=2, a=218)
    for k in range(7):
        line(d, box, [(0.390, 0.624 + 0.004 * k), (0.738, 0.624 + 0.004 * k)], col=(112, 106, 100), w=1, a=200)
    figure(d, box, 0.868, 0.548, 0.70, hair=INK, robe=WASH["blue"], hat=True)

def warbler_reeds(d, box):
    """莺簧：芦苇上一只黄莺，张口在唱。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=(160, 158, 146), w=2, a=140)
    for k, x in enumerate((0.150, 0.235, 0.830)):
        line(d, box, [(x, 0.796), (x - 0.010 + 0.02 * (k % 2), 0.400)], col=(164, 156, 120), w=2, a=190)
        line(d, box, [(x - 0.006, 0.430), (x + 0.050, 0.396)], col=(164, 156, 120), w=2, a=180)
    # 身
    ellipse(d, box, 0.540, 0.586, 0.104, 0.058, fill=(206, 186, 122), outline=INK, w=2, a=232)
    # 头
    ellipse(d, box, 0.432, 0.532, 0.045, 0.043, fill=(212, 192, 128), outline=INK, w=2, a=232)
    poly(d, box, [(0.392, 0.530), (0.344, 0.546), (0.392, 0.560)], fill=(214, 168, 96), outline=INK, w=1, a=222)
    ellipse(d, box, 0.420, 0.526, 0.008, 0.008, fill=INK, outline=None, w=0, a=232)
    # 翼
    poly(d, box, [(0.492, 0.556), (0.646, 0.520), (0.664, 0.588), (0.512, 0.618)],
         fill=(188, 168, 108), outline=INK, w=1, a=224)
    # 尾
    line(d, box, [(0.640, 0.566), (0.820, 0.530)], col=(188, 168, 108), w=5, a=220)
    line(d, box, [(0.640, 0.592), (0.812, 0.596)], col=(188, 168, 108), w=4, a=210)
    for x in (0.512, 0.556):
        line(d, box, [(x, 0.640), (x, 0.796)], col=(170, 146, 110), w=2, a=200)


def butterfly_pairs(d, box):
    """蝶板：一只蝶正面停着，四翅开合如拍板。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=(160, 158, 146), w=2, a=140)
    for k in range(3):
        line(d, box, [(0.700 + k * 0.020, 0.790), (0.690 + k * 0.026, 0.600)], col=(150, 164, 130), w=2, a=170)
    ellipse(d, box, 0.500, 0.570, 0.013, 0.076, fill=(96, 86, 74), outline=INK, w=2, a=230)
    ellipse(d, box, 0.500, 0.492, 0.021, 0.019, fill=(96, 86, 74), outline=INK, w=2, a=228)
    for side in (-1, 1):
        ellipse(d, box, 0.500 + side * 0.082, 0.520, 0.078, 0.048, fill=(216, 184, 178), outline=INK, w=2, a=228)
        ellipse(d, box, 0.500 + side * 0.064, 0.632, 0.054, 0.042, fill=(206, 168, 166), outline=INK, w=2, a=222)
        ellipse(d, box, 0.500 + side * 0.098, 0.516, 0.020, 0.014, fill=(150, 116, 116), outline=None, w=0, a=190)
        d.line([], fill=None)
        x, y = P(box, 0.500 + side * 0.010, 0.478)
        d.arc([x - 0.034, y - 0.046, x + 0.034, y + 0.010], 200, 340, fill=INK + (220,), width=2)


def stone_chime(d, box):
    """击石磬：架上悬一枚石磬，槌起未落。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=(160, 158, 146), w=2, a=140)
    for x in (0.180, 0.800):
        line(d, box, [(x, 0.796), (x, 0.330)], col=(120, 100, 74), w=5, a=226)
    line(d, box, [(0.140, 0.334), (0.860, 0.334)], col=(120, 100, 74), w=5, a=226)
    line(d, box, [(0.500, 0.336), (0.500, 0.400)], col=(96, 88, 76), w=2, a=210)
    poly(d, box, [(0.500, 0.400), (0.686, 0.424), (0.700, 0.560), (0.520, 0.560)],
         fill=(212, 208, 194), outline=INK, w=2, a=226)
    for k in range(3):
        line(d, box, [(0.516 + k * 0.056, 0.428), (0.524 + k * 0.056, 0.546)], col=(178, 174, 160), w=1, a=160)
    line(d, box, [(0.300, 0.760), (0.430, 0.520)], col=(140, 116, 84), w=4, a=220)
    ellipse(d, box, 0.300, 0.762, 0.030, 0.020, fill=(170, 146, 112), outline=INK, w=2, a=215)


def bamboo_book(d, box):
    """观韦编：竹简一束摊在案上，皮绳两道。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=(160, 158, 146), w=2, a=140)
    poly(d, box, [(0.140, 0.680), (0.860, 0.680), (0.860, 0.712), (0.140, 0.712)],
         fill=(166, 138, 106), outline=INK, w=2, a=218)
    for x in (0.180, 0.440, 0.820):
        line(d, box, [(x, 0.712), (x + 0.010, 0.796)], col=(146, 122, 96), w=3, a=205)
    for k in range(15):
        x = 0.180 + k * 0.046
        poly(d, box, [(x, 0.404), (x + 0.034, 0.404), (x + 0.034, 0.680), (x, 0.680)],
             fill=(214, 204, 172), outline=(150, 140, 116), w=1, a=210)
    for k in range(3):
        line(d, box, [(0.208 + k * 0.012, 0.470), (0.208 + k * 0.012, 0.560)], col=(120, 108, 92), w=1, a=160)
    for y in (0.470, 0.600):
        line(d, box, [(0.170, y), (0.860, y)], col=(110, 84, 60), w=3, a=222)

# ── 下平二萧（049–051）新增画具 ────────────────────────────────


def pine_window(d, box):
    """松轩：松下开一扇大窗，窗有方格。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=(160, 158, 146), w=2, a=140)
    line(d, box, [(0.200, 0.798), (0.186, 0.300)], col=(124, 104, 78), w=6, a=220)
    for k, (y, hw, drop) in enumerate(((0.330, 0.150, 0.052), (0.430, 0.185, 0.060), (0.530, 0.150, 0.050))):
        pts = [(0.186, y - 0.066), (0.100, y + 0.004), (0.186 - hw * 0.35, y + 0.010),
               (0.186 - hw * 0.75, y + drop), (0.186 - hw * 0.15, y + drop - 0.006),
               (0.186 + hw * 0.30, y + drop + 0.020), (0.186 + hw * 0.90, y + drop - 0.010),
               (0.186 + hw * 0.55, y + 0.008), (0.186 + hw * 0.30, y - 0.020)]
        poly(d, box, pts, fill=(140, 160, 124), outline=(104, 120, 92), w=2, a=215)
        for j in range(3):
            yy = y + 0.014 + j * 0.026
            line(d, box, [(0.186 - hw * 0.68, yy), (0.186 + hw * 0.80, yy + 0.006)], col=(104, 120, 92), w=1, a=165)
    x0, y0, x1, y1 = box
    bx0, by0 = x0 + (x1 - x0) * 0.470, y0 + (y1 - y0) * 0.380
    bx1, by1 = x0 + (x1 - x0) * 0.880, y0 + (y1 - y0) * 0.760
    d.rectangle([bx0, by0, bx1, by1], fill=(244, 242, 232, 238), outline=(112, 104, 88, 228), width=3)
    for k in range(1, 3):
        xx = bx0 + (bx1 - bx0) * k / 3
        d.line([(xx, by0), (xx, by1)], fill=(146, 138, 122, 200), width=1)
        yy = by0 + (by1 - by0) * k / 3
        d.line([(bx0, yy), (bx1, yy)], fill=(146, 138, 122, 200), width=1)
    poly(d, box, [(0.452, 0.800), (0.900, 0.800), (0.900, 0.784), (0.454, 0.784)],
         fill=(176, 152, 118), outline=INK, w=2, a=210)

def bamboo_rail(d, box):
    """竹槛：一丛竹，前有横栏。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=(160, 158, 146), w=2, a=140)
    for k, x in enumerate((0.220, 0.330, 0.440)):
        line(d, box, [(x, 0.796), (x + 0.030, 0.300 + 0.040 * k)], col=(150, 168, 116), w=6, a=225)
        for j in range(3):
            yy = 0.470 - j * 0.070
            line(d, box, [(x + 0.010 + 0.006 * j, yy), (x + 0.090, yy - 0.030)], col=(150, 168, 116), w=2, a=200)
            line(d, box, [(x + 0.012 + 0.006 * j, yy), (x - 0.048, yy - 0.036)], col=(150, 168, 116), w=2, a=200)
    line(d, box, [(0.480, 0.740), (0.900, 0.740)], col=(150, 126, 92), w=5, a=220)
    line(d, box, [(0.480, 0.664), (0.900, 0.664)], col=(150, 126, 92), w=4, a=210)
    for x in (0.520, 0.690, 0.860):
        line(d, box, [(x, 0.780), (x, 0.660)], col=(150, 126, 92), w=4, a=215)


def moon_allnight(d, box):
    """明蟾常彻夜：月在中天，一道长弧自暮达晓，远处一脉低山。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=(152, 154, 142), w=2, a=140)
    poly(d, box, [(0.140, 0.790), (0.240, 0.712), (0.400, 0.760), (0.520, 0.716),
                  (0.700, 0.766), (0.820, 0.724), (0.900, 0.790)],
         fill=(206, 202, 184), outline=(176, 172, 154), w=1, a=185)
    ellipse(d, box, 0.560, 0.300, 0.100, 0.102, fill=(242, 238, 222), outline=(198, 192, 174), w=2, a=228)
    for (x, y, r) in ((0.594, 0.284, 0.020), (0.532, 0.336, 0.013), (0.578, 0.352, 0.009)):
        ellipse(d, box, x, y, r, r, fill=(224, 218, 200), outline=None, w=0, a=200)
    pts = [(0.110 + 0.040 * k, 0.556 - 0.220 * math.sin(math.pi * k / 19)) for k in range(20)]
    line(d, box, pts, col=(192, 190, 172), w=2, a=145)
    for k, (x, y) in enumerate(((0.156, 0.616), (0.880, 0.612), (0.300, 0.400), (0.760, 0.386))):
        ellipse(d, box, x, y, 0.007, 0.007, fill=(150, 146, 132), outline=None, w=0, a=180)

def sudden_rain(d, box):
    """骤雨不终朝：云将散而雨脚已疏，地上积水成洼。"""
    for (cx, cy, rx, ry) in ((0.240, 0.352, 0.130, 0.056), (0.400, 0.318, 0.130, 0.062),
                             (0.560, 0.336, 0.120, 0.056), (0.680, 0.310, 0.100, 0.048)):
        ellipse(d, box, cx, cy, rx, ry, fill=(162, 164, 160), outline=None, w=0, a=205)
    poly(d, box, [(0.110, 0.352), (0.150, 0.300), (0.500, 0.286), (0.790, 0.302), (0.800, 0.352), (0.110, 0.360)],
         fill=(162, 164, 160), outline=None, w=0, a=205)
    for (cx, cy, rx, ry) in ((0.240, 0.352, 0.130, 0.056), (0.400, 0.318, 0.126, 0.060),
                             (0.560, 0.336, 0.116, 0.054), (0.680, 0.310, 0.096, 0.046)):
        d.arc([cx * (box[2] - box[0]) - rx * (box[2] - box[0]) + box[0],
               cy * (box[3] - box[1]) - ry * (box[3] - box[1]) + box[1],
               cx * (box[2] - box[0]) + rx * (box[2] - box[0]) + box[0],
               cy * (box[3] - box[1]) + ry * (box[3] - box[1]) + box[1]],
              180, 360, fill=(120, 124, 120, 190), width=2)
    random.seed(19)
    for _ in range(10):
        x = 0.190 + 0.600 * random.random()
        y0 = 0.400 + 0.170 * random.random()
        line(d, box, [(x, y0), (x - 0.032, y0 + 0.086)], col=(150, 176, 180), w=2, a=175)
    line(d, box, [(0.06, 0.782), (0.94, 0.782)], col=(150, 168, 172), w=2, a=170)
    for k, x in enumerate((0.300, 0.560, 0.790)):
        ellipse(d, box, x, 0.772, 0.086 - 0.018 * k, 0.013, fill=(188, 208, 210), outline=None, w=0, a=155)

def egret_reeds(d, box):
    """红蓼岸：岸边红蓼成穗，一只鹭鸶独立。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=(156, 156, 142), w=2, a=145)
    for k, x in enumerate((0.150, 0.245, 0.700, 0.800)):
        top = 0.470 + 0.036 * (k % 2)
        line(d, box, [(x, 0.796), (x + 0.014, top)], col=(146, 156, 118), w=2, a=200)
        for j in range(6):
            ellipse(d, box, x + 0.014 + (0.004 if j % 2 else -0.004), top + 0.006 + j * 0.024,
                    0.014, 0.010, fill=(198, 126, 118), outline=None, w=0, a=190)
    # 鹭：身、颈、头、喙、腿
    poly(d, box, [(0.470, 0.588), (0.552, 0.572), (0.632, 0.584), (0.676, 0.600),
                  (0.640, 0.620), (0.560, 0.634), (0.486, 0.626)], fill=(246, 244, 236), outline=INK, w=2, a=228)
    poly(d, box, [(0.496, 0.592), (0.472, 0.512), (0.486, 0.470), (0.508, 0.476),
                  (0.502, 0.516), (0.520, 0.588)], fill=(246, 244, 236), outline=INK, w=2, a=228)
    ellipse(d, box, 0.498, 0.462, 0.019, 0.016, fill=(246, 244, 236), outline=INK, w=2, a=225)
    poly(d, box, [(0.486, 0.458), (0.424, 0.462), (0.486, 0.470)], fill=(216, 180, 100), outline=INK, w=1, a=220)
    ellipse(d, box, 0.505, 0.460, 0.005, 0.005, fill=INK, outline=None, w=0, a=232)
    poly(d, box, [(0.652, 0.596), (0.706, 0.606), (0.650, 0.622)], fill=(242, 240, 232), outline=INK, w=1, a=215)
    for x in (0.540, 0.566):
        line(d, box, [(x, 0.622), (x - 0.006, 0.792)], col=(170, 150, 118), w=2, a=205)
    ellipse(d, box, 0.900, 0.794, 0.030, 0.008, fill=(198, 196, 176), outline=None, w=0, a=150)

def duck_bridge(d, box):
    """绿杨桥：柳枝垂到水面，一拱桥跨过，桥下双鸳鸯。"""
    line(d, box, [(0.06, 0.786), (0.94, 0.786)], col=(150, 168, 172), w=2, a=150)
    line(d, box, [(0.200, 0.792), (0.186, 0.360)], col=(126, 104, 78), w=6, a=220)
    for k in range(7):
        off = (k - 3) * 0.030
        pts = [(0.186 + off * 0.5, 0.372), (0.186 + off, 0.440), (0.186 + off * 1.3, 0.520),
               (0.186 + off * 1.25, 0.600)]
        line(d, box, pts, col=(114, 136, 100), w=2, a=190)
        for t in (0.55, 0.75, 0.95):
            ellipse(d, box, 0.186 + off * (1.3 * t), 0.440 + 0.230 * t, 0.007, 0.013,
                    fill=(136, 152, 114), outline=None, w=0, a=180)
    pts = [(0.400, 0.786)] + [(0.400 + 0.050 * k, 0.786 - 0.146 * math.sin(math.pi * k / 11)) for k in range(1, 11)] + [(0.900, 0.786)]
    line(d, box, pts, col=(152, 142, 120), w=3, a=215)
    for k in range(1, 6):
        x = 0.400 + k * 0.083
        yy = 0.786 - 0.146 * math.sin(math.pi * k / 6)
        line(d, box, [(x, yy), (x, 0.786)], col=(152, 142, 120), w=2, a=185)
    poly(d, box, [(0.300, 0.800), (0.940, 0.800), (0.940, 0.768), (0.300, 0.772)],
         fill=(198, 216, 216), outline=None, w=0, a=155)
    line(d, box, [(0.300, 0.770), (0.940, 0.766)], col=(150, 168, 172), w=1, a=170)
    for x in (0.470, 0.640):
        ellipse(d, box, x, 0.760, 0.036, 0.019, fill=(158, 132, 146), outline=INK, w=2, a=222)
        ellipse(d, box, x - 0.028, 0.734, 0.013, 0.012, fill=(158, 132, 146), outline=INK, w=1, a=215)
        poly(d, box, [(x - 0.040, 0.730), (x - 0.054, 0.724), (x - 0.040, 0.738)], fill=(212, 172, 92), outline=INK, w=1, a=210)
        poly(d, box, [(x + 0.028, 0.754), (x + 0.052, 0.746), (x + 0.028, 0.768)], fill=(188, 168, 150), outline=None, w=0, a=200)

def rolled_sleeve(d, box):
    """羞攘臂：一人捋起袖子、伸臂向前，是逞勇争强的样子。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=125)
    figure(d, box, 0.400, 0.470, 1.05, hair=INK, robe=WASH["grey"], hat=True)
    poly(d, box, [(0.424, 0.548), (0.500, 0.542), (0.506, 0.586), (0.428, 0.592)],
         fill=(190, 184, 168), outline=INK, w=2, a=220)
    line(d, box, [(0.498, 0.544), (0.510, 0.588)], col=INK, w=3, a=215)
    line(d, box, [(0.508, 0.566), (0.612, 0.544)], col=(234, 210, 180), w=10, a=228)
    line(d, box, [(0.508, 0.562), (0.612, 0.540)], col=(188, 162, 132), w=1, a=180)
    ellipse(d, box, 0.624, 0.542, 0.020, 0.017, fill=(232, 206, 176), outline=INK, w=2, a=225)
    for k in range(3):
        line(d, box, [(0.614 + k * 0.006, 0.530), (0.620 + k * 0.006, 0.556)], col=(196, 172, 142), w=1, a=165)
    for k in range(2):
        line(d, box, [(0.378, 0.404 + k * 0.020), (0.404, 0.396 + k * 0.020)], col=INK, w=2, a=200)
        line(d, box, [(0.392, 0.386 + k * 0.018), (0.414, 0.400 + k * 0.018)], col=INK, w=2, a=190)

def straight_waist(d, box):
    """懒折腰：一人直腰而立，脚边一斗米也不看一眼。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=125)
    figure(d, box, 0.400, 0.440, 1.10, hair=INK, robe=(226, 224, 210), hat=True)
    for x in (0.318, 0.482):
        line(d, box, [(x, 0.690), (x + (-0.008 if x < 0.4 else 0.008), 0.782)], col=INK, w=3, a=190)
    poly(d, box, [(0.660, 0.740), (0.800, 0.736), (0.788, 0.794), (0.672, 0.798)],
         fill=(206, 190, 158), outline=INK, w=2, a=215)
    for k in range(4):
        line(d, box, [(0.676 + k * 0.032, 0.746), (0.684 + k * 0.032, 0.792)], col=(176, 160, 128), w=1, a=150)
    line(d, box, [(0.604, 0.744), (0.660, 0.760)], col=(176, 160, 128), w=2, a=160)


def dusty_pot(d, box):
    """范甑：甑上生尘，蛛网牵挂。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=125)
    poly(d, box, [(0.360, 0.560), (0.640, 0.560), (0.620, 0.780), (0.380, 0.780)],
         fill=(198, 194, 180), outline=INK, w=2, a=220)
    poly(d, box, [(0.340, 0.536), (0.660, 0.536), (0.640, 0.564), (0.360, 0.564)],
         fill=(184, 180, 166), outline=INK, w=2, a=216)
    random.seed(7)
    for _ in range(14):
        x = 0.400 + 0.200 * random.random()
        y = 0.596 + 0.150 * random.random()
        ellipse(d, box, x, y, 0.006, 0.005, fill=(150, 142, 124), outline=None, w=0, a=170)
    for k in range(3):
        line(d, box, [(0.560 + k * 0.020, 0.470), (0.640 + k * 0.026, 0.560)], col=(206, 206, 200), w=1, a=170)
    line(d, box, [(0.560, 0.470), (0.680, 0.470)], col=(206, 206, 200), w=1, a=170)


def empty_ladle(d, box):
    """颜瓢：壁上挂一只半瓢，地上一个空碗。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=125)
    line(d, box, [(0.420, 0.300), (0.700, 0.300)], col=(140, 120, 92), w=4, a=215)
    line(d, box, [(0.560, 0.300), (0.560, 0.352)], col=(140, 120, 92), w=3, a=210)
    pts = [(0.470 + 0.020 * k / 4, 0.352 + 0.086 * math.sin(math.pi * k / 8)) for k in range(8)] 
    half = [(0.470, 0.352), (0.510, 0.404), (0.560, 0.422), (0.610, 0.404), (0.650, 0.352)]
    poly(d, box, half, fill=(216, 204, 174), outline=INK, w=2, a=228)
    line(d, box, [(0.470, 0.352), (0.650, 0.352)], col=INK, w=2, a=220)
    for k in range(3):
        line(d, box, [(0.510 + k * 0.048, 0.360), (0.520 + k * 0.048, 0.330)], col=(178, 166, 140), w=1, a=170)
    poly(d, box, [(0.400, 0.752), (0.560, 0.744), (0.548, 0.800), (0.412, 0.804)],
         fill=(212, 208, 194), outline=INK, w=2, a=218)
    line(d, box, [(0.410, 0.766), (0.550, 0.760)], col=(176, 172, 158), w=1, a=165)

def spring_grass(d, box):
    """南陌草青：一条土路穿过青草，草色新绿，旁有远树。"""
    line(d, box, [(0.06, 0.796), (0.94, 0.796)], col=(146, 164, 128), w=2, a=160)
    poly(d, box, [(0.060, 0.790), (0.060, 0.660), (0.400, 0.690), (0.700, 0.684), (0.940, 0.700), (0.940, 0.790)],
         fill=(192, 208, 156), outline=None, w=0, a=180)
    poly(d, box, [(0.140, 0.796), (0.300, 0.706), (0.460, 0.700), (0.520, 0.712), (0.560, 0.796)],
         fill=(212, 198, 160), outline=(178, 164, 128), w=1, a=190)
    random.seed(23)
    for _ in range(26):
        x = 0.080 + 0.840 * random.random()
        y = 0.690 + 0.070 * random.random()
        if 0.140 < x < 0.560 and y > 0.700:
            continue
        h = 0.036 + 0.030 * random.random()
        for side in (-1, 1):
            line(d, box, [(x, y), (x + side * 0.012, y - h)], col=(140, 168, 106), w=2, a=185)
    for (x, y) in ((0.250, 0.716), (0.660, 0.708), (0.800, 0.724)):
        ellipse(d, box, x, y, 0.011, 0.009, fill=(230, 216, 132), outline=None, w=0, a=195)
    line(d, box, [(0.755, 0.700), (0.748, 0.600)], col=(124, 104, 78), w=4, a=200)
    for k in range(3):
        ellipse(d, box, 0.748 + (k - 1) * 0.024, 0.566 - abs(k - 1) * 0.010, 0.040, 0.026,
                fill=(156, 176, 132), outline=(128, 148, 108), w=1, a=200)

def banana_shade(d, box):
    """东堂蕉绿：庭前一丛芭蕉，叶大而垂，影落在席上。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=(160, 158, 146), w=2, a=140)
    poly(d, box, [(0.346, 0.796), (0.360, 0.796), (0.372, 0.540), (0.352, 0.520)],
         fill=(168, 178, 130), outline=INK, w=2, a=215)
    leaves = [(0.360, 0.480, -0.150, -0.086, 0.104),
              (0.360, 0.470, 0.140, -0.092, 0.100),
              (0.360, 0.500, -0.190, 0.020, 0.092),
              (0.360, 0.505, 0.180, 0.032, 0.090),
              (0.360, 0.460, 0.010, -0.140, 0.098),
              (0.360, 0.520, -0.060, 0.120, 0.080)]
    for (bx, by, dx, dy, half) in leaves:
        tx, ty = bx + dx, by + dy
        nx, ny = -dy, dx
        poly(d, box, [(bx, by),
                      (bx + dx * 0.42 + nx * half, by + dy * 0.42 + ny * half),
                      (tx + nx * half * 0.30, ty + ny * half * 0.30),
                      (tx - nx * half * 0.20, ty - ny * half * 0.20),
                      (bx + dx * 0.42 - nx * half, by + dy * 0.42 - ny * half)],
             fill=(174, 194, 146), outline=(118, 136, 102), w=1, a=215)
        line(d, box, [(bx, by), (tx, ty)], col=(198, 212, 176), w=1, a=190)
    poly(d, box, [(0.600, 0.792), (0.930, 0.788), (0.910, 0.752), (0.618, 0.756)],
         fill=(228, 218, 192), outline=INK, w=2, a=212)
    for k in range(4):
        poly(d, box, [(0.660 + k * 0.056, 0.780), (0.716 + k * 0.056, 0.762), (0.686 + k * 0.056, 0.782)],
             fill=(164, 184, 150), outline=None, w=0, a=145)

def thunder_cloud(d, box):
    """雷声：乌云压顶，雷自云中滚出。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(154, 156, 144), w=2, a=140)
    for (cx, cy, rx, ry) in ((0.260, 0.352, 0.130, 0.054), (0.410, 0.316, 0.132, 0.062),
                             (0.560, 0.332, 0.122, 0.056), (0.686, 0.306, 0.098, 0.046)):
        ellipse(d, box, cx, cy, rx, ry, fill=(146, 148, 146), outline=None, w=0, a=210)
        d.arc([(cx - rx) * (box[2] - box[0]) + box[0], (cy - ry) * (box[3] - box[1]) + box[1],
               (cx + rx) * (box[2] - box[0]) + box[0], (cy + ry) * (box[3] - box[1]) + box[1]],
              178, 362, fill=(112, 116, 112, 200), width=2)
    poly(d, box, [(0.084, 0.348), (0.130, 0.300), (0.480, 0.288), (0.780, 0.296), (0.800, 0.348), (0.084, 0.356)],
         fill=(146, 148, 146), outline=None, w=0, a=210)
    for k in range(4):
        rr = 0.080 + 0.052 * k
        d.arc([(0.700 - rr) * (box[2] - box[0]) + box[0], (0.300 - rr) * (box[3] - box[1]) + box[1],
               (0.700 + rr) * (box[2] - box[0]) + box[0], (0.300 + rr) * (box[3] - box[1]) + box[1]],
              288, 52, fill=(118, 122, 118, 205), width=2)
    for (x, y0, y1) in ((0.250, 0.420, 0.560), (0.340, 0.440, 0.540), (0.470, 0.430, 0.580)):
        line(d, box, [(x, y0), (x - 0.008, y1)], col=(150, 168, 172), w=2, a=175)

def flash_light(d, box):
    """电影：一道折光自云中直下，照彻半空。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(154, 156, 144), w=2, a=140)
    for (cx, cy, rx, ry) in ((0.260, 0.352, 0.130, 0.054), (0.410, 0.316, 0.132, 0.062),
                             (0.560, 0.332, 0.122, 0.056), (0.686, 0.306, 0.098, 0.046)):
        ellipse(d, box, cx, cy, rx, ry, fill=(146, 148, 146), outline=None, w=0, a=210)
        d.arc([(cx - rx) * (box[2] - box[0]) + box[0], (cy - ry) * (box[3] - box[1]) + box[1],
               (cx + rx) * (box[2] - box[0]) + box[0], (cy + ry) * (box[3] - box[1]) + box[1]],
              178, 362, fill=(112, 116, 112, 200), width=2)
    poly(d, box, [(0.084, 0.348), (0.130, 0.300), (0.480, 0.288), (0.780, 0.296), (0.800, 0.348), (0.084, 0.356)],
         fill=(146, 148, 146), outline=None, w=0, a=210)
    pts = [(0.540, 0.350), (0.452, 0.480), (0.548, 0.492), (0.420, 0.646), (0.516, 0.650), (0.392, 0.790)]
    line(d, box, pts, col=(230, 214, 140), w=6, a=228)
    line(d, box, pts, col=(252, 246, 208), w=2, a=215)
    for k in range(3):
        line(d, box, [(0.600 + k * 0.062, 0.470 + k * 0.046), (0.648 + k * 0.062, 0.470 + k * 0.046)],
             col=(224, 216, 184), w=2, a=175)
    ellipse(d, box, 0.330, 0.760, 0.010, 0.008, fill=(236, 226, 168), outline=None, w=0, a=200)
    ellipse(d, box, 0.680, 0.744, 0.008, 0.007, fill=(236, 226, 168), outline=None, w=0, a=190)

def child_horns(d, box):
    """总角：一个孩子，头发束成两角。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=120)
    ellipse(d, box, 0.500, 0.470, 0.048, 0.054, fill=(246, 236, 218), outline=INK, w=2, a=228)
    for side in (-1, 1):
        ellipse(d, box, 0.500 + side * 0.042, 0.416, 0.021, 0.022, fill=(74, 68, 60), outline=INK, w=1, a=222)
        line(d, box, [(0.500 + side * 0.028, 0.434), (0.500 + side * 0.044, 0.428)], col=INK, w=1, a=200)
    ellipse(d, box, 0.500, 0.440, 0.045, 0.019, fill=(74, 68, 60), outline=INK, w=1, a=220)
    for side in (-1, 1):
        ellipse(d, box, 0.500 + side * 0.018, 0.478, 0.005, 0.006, fill=INK, outline=None, w=0, a=230)
    poly(d, box, [(0.452, 0.548), (0.548, 0.548), (0.566, 0.720), (0.434, 0.720)],
         fill=(206, 214, 224), outline=INK, w=2, a=225)
    line(d, box, [(0.500, 0.556), (0.500, 0.700)], col=(176, 186, 198), w=1, a=170)
    for x in (0.470, 0.530):
        line(d, box, [(x, 0.720), (x, 0.796)], col=(150, 140, 126), w=3, a=195)


def child_loose(d, box):
    """垂髫：更小的孩子，短发垂在耳畔。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=120)
    ellipse(d, box, 0.500, 0.486, 0.040, 0.045, fill=(248, 238, 220), outline=INK, w=2, a=228)
    ellipse(d, box, 0.500, 0.452, 0.044, 0.026, fill=(78, 70, 62), outline=INK, w=1, a=220)
    for side in (-1, 1):
        poly(d, box, [(0.500 + side * 0.036, 0.452), (0.500 + side * 0.056, 0.500),
                      (0.500 + side * 0.044, 0.512), (0.500 + side * 0.030, 0.470)],
             fill=(78, 70, 62), outline=INK, w=1, a=215)
    for side in (-1, 1):
        ellipse(d, box, 0.500 + side * 0.016, 0.492, 0.005, 0.005, fill=INK, outline=None, w=0, a=230)
    poly(d, box, [(0.462, 0.556), (0.538, 0.556), (0.552, 0.700), (0.448, 0.700)],
         fill=(228, 216, 196), outline=INK, w=2, a=225)
    for x in (0.478, 0.522):
        line(d, box, [(x, 0.700), (x, 0.780)], col=(150, 140, 126), w=3, a=195)


def temple_gate(d, box):
    """幽寺寻僧：山门半掩，一径入林，僧人独立于阶前。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(154, 156, 144), w=2, a=145)
    for k, (x, top) in enumerate(((0.140, 0.400), (0.880, 0.430))):
        line(d, box, [(x, 0.792), (x + 0.010, top + 0.060)], col=(124, 104, 78), w=3, a=200)
        for j, (yy, hw) in enumerate(((top + 0.070, 0.062), (top + 0.110, 0.080), (top + 0.150, 0.058))):
            poly(d, box, [(x + 0.006, yy - 0.048), (x + 0.006 - hw, yy + 0.014),
                          (x + 0.006 + hw, yy + 0.014)],
                 fill=(174, 188, 158), outline=(132, 146, 118), w=1, a=205)
    poly(d, box, [(0.360, 0.492), (0.640, 0.492), (0.640, 0.790), (0.360, 0.790)],
         fill=(206, 198, 178), outline=INK, w=2, a=208)
    poly(d, box, [(0.318, 0.488), (0.682, 0.488), (0.500, 0.418)], fill=(142, 132, 112), outline=INK, w=2, a=208)
    poly(d, box, [(0.470, 0.620), (0.538, 0.620), (0.538, 0.790), (0.470, 0.790)],
         fill=(100, 92, 78), outline=INK, w=2, a=215)
    line(d, box, [(0.504, 0.620), (0.504, 0.790)], col=(146, 136, 120), w=1, a=150)
    poly(d, box, [(0.240, 0.790), (0.300, 0.756), (0.380, 0.744), (0.460, 0.742)],
         fill=(212, 204, 182), outline=(180, 172, 150), w=1, a=175)
    # 僧：短身、缁衣、空手相迎
    ellipse(d, box, 0.700, 0.606, 0.026, 0.030, fill=(240, 228, 208), outline=INK, w=2, a=225)
    ellipse(d, box, 0.700, 0.590, 0.026, 0.014, fill=(112, 104, 96), outline=INK, w=1, a=215)
    poly(d, box, [(0.664, 0.640), (0.736, 0.640), (0.748, 0.744), (0.652, 0.744)],
         fill=(150, 146, 138), outline=INK, w=2, a=222)
    for x in (0.678, 0.716):
        line(d, box, [(x, 0.744), (x, 0.786)], col=(140, 132, 122), w=3, a=195)
    line(d, box, [(0.672, 0.664), (0.640, 0.700)], col=(150, 146, 138), w=4, a=200)

def pavilion_farewell(d, box):
    """长亭送客：亭下两人拱手作别，一马系在柳边。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(154, 156, 144), w=2, a=145)
    for x in (0.180, 0.420):
        line(d, box, [(x, 0.520), (x, 0.792)], col=(138, 116, 90), w=4, a=215)
    poly(d, box, [(0.120, 0.520), (0.480, 0.520), (0.300, 0.430)], fill=(132, 120, 100), outline=INK, w=2, a=218)
    line(d, box, [(0.300, 0.430), (0.300, 0.400)], col=INK, w=2, a=190)
    ellipse(d, box, 0.300, 0.394, 0.011, 0.010, fill=(192, 170, 132), outline=INK, w=1, a=200)
    line(d, box, [(0.160, 0.560), (0.440, 0.560)], col=(150, 128, 98), w=2, a=180)
    figure(d, box, 0.572, 0.520, 0.78, hair=INK, robe=(228, 224, 208), hat=True)
    figure(d, box, 0.700, 0.520, 0.78, hair=INK, robe=WASH["blue"], hat=True)
    line(d, box, [(0.598, 0.596), (0.616, 0.580)], col=INK, w=2, a=190)
    line(d, box, [(0.616, 0.600), (0.598, 0.576)], col=INK, w=2, a=185)
    # 马：身、颈、头、四足、尾
    ellipse(d, box, 0.850, 0.672, 0.078, 0.042, fill=(200, 186, 160), outline=INK, w=2, a=222)
    poly(d, box, [(0.900, 0.646), (0.938, 0.586), (0.956, 0.596), (0.922, 0.676)],
         fill=(200, 186, 160), outline=INK, w=2, a=220)
    poly(d, box, [(0.932, 0.582), (0.978, 0.562), (0.982, 0.594), (0.944, 0.602)],
         fill=(200, 186, 160), outline=INK, w=2, a=218)
    ellipse(d, box, 0.980, 0.578, 0.005, 0.005, fill=INK, outline=None, w=0, a=232)
    for side in (-1, 1):
        line(d, box, [(0.944, 0.560 + 0.006 * side), (0.938, 0.536 + 0.006 * side)], col=(176, 160, 136), w=2, a=195)
    for x in (0.806, 0.842, 0.866, 0.898):
        line(d, box, [(x, 0.706), (x + (-0.008 if x < 0.86 else 0.006), 0.784)], col=(160, 148, 124), w=2, a=200)
        line(d, box, [(x, 0.706), (x, 0.784)], col=(160, 148, 124), w=2, a=170)
    poly(d, box, [(0.780, 0.650), (0.756, 0.716), (0.772, 0.720), (0.796, 0.662)],
         fill=(164, 152, 130), outline=INK, w=1, a=195)
    ellipse(d, box, 0.700, 0.640, 0.006, 0.010, fill=INK, outline=None, w=0, a=235)

# ── 下平三肴（052–054）新增画具 ────────────────────────────────


def wind_sweep(d, box):
    """风：三道回旋的风线，卷起一片叶。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(158, 158, 146), w=2, a=140)
    for k in range(3):
        y = 0.380 + k * 0.130
        pts = [(0.120 + 0.080 * i, y - 0.026 * math.sin(math.pi * i / 6) - 0.010 * k) for i in range(9)]
        line(d, box, pts, col=(150, 168, 168), w=3 - k, a=200 - 20 * k)
        ellipse(d, box, 0.780 + 0.020 * k, y - 0.020 - 0.012 * k, 0.026, 0.020,
                fill=None, outline=(150, 168, 168), w=2, a=190 - 20 * k)
    poly(d, box, [(0.640, 0.520), (0.700, 0.472), (0.716, 0.492), (0.660, 0.540)],
         fill=(196, 186, 132), outline=(160, 150, 104), w=1, a=205)
    line(d, box, [(0.640, 0.520), (0.716, 0.492)], col=(160, 150, 104), w=1, a=170)


def hexagram(d, box):
    """象：一卦六爻，三连三断。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(158, 158, 146), w=2, a=140)
    pattern = [1, 0, 0, 1, 0, 1]
    for k, yang in enumerate(pattern):
        y = 0.740 - k * 0.078
        if yang:
            line(d, box, [(0.340, y), (0.660, y)], col=INK, w=5, a=225)
        else:
            line(d, box, [(0.340, y), (0.470, y)], col=INK, w=5, a=225)
            line(d, box, [(0.530, y), (0.660, y)], col=INK, w=5, a=225)
    line(d, box, [(0.700, 0.400), (0.700, 0.760)], col=(190, 188, 176), w=2, a=150)


def cricket(d, box):
    """蟋蟀：一头蟋蟀侧立草间，长须前探、后足高撑。"""
    line(d, box, [(0.06, 0.788), (0.94, 0.788)], col=(156, 158, 146), w=2, a=145)
    grass(d, box)
    # 后足（折成三角）
    for k in range(2):
        line(d, box, [(0.540, 0.676 + k * 0.008), (0.600, 0.740 + k * 0.008)], col=(96, 88, 68), w=2, a=205)
        line(d, box, [(0.600, 0.740 + k * 0.008), (0.566, 0.788)], col=(96, 88, 68), w=2, a=205)
    # 身
    ellipse(d, box, 0.516, 0.650, 0.086, 0.040, fill=(104, 96, 74), outline=INK, w=2, a=228)
    line(d, box, [(0.446, 0.646), (0.586, 0.640)], col=(140, 130, 100), w=1, a=200)
    # 翅
    poly(d, box, [(0.486, 0.618), (0.586, 0.610), (0.578, 0.636), (0.484, 0.642)],
         fill=(126, 116, 88), outline=INK, w=1, a=205)
    # 头与触须
    ellipse(d, box, 0.424, 0.636, 0.032, 0.028, fill=(112, 102, 80), outline=INK, w=2, a=225)
    ellipse(d, box, 0.406, 0.630, 0.006, 0.006, fill=INK, outline=None, w=0, a=232)
    line(d, box, [(0.410, 0.614), (0.300, 0.556), (0.230, 0.548)], col=(96, 88, 68), w=2, a=205)
    line(d, box, [(0.418, 0.616), (0.320, 0.596), (0.246, 0.602)], col=(96, 88, 68), w=2, a=200)
    for k, x in enumerate((0.480, 0.530)):
        line(d, box, [(x, 0.688), (x - 0.016, 0.760)], col=(96, 88, 68), w=2, a=200)

def egg_case(d, box):
    """螵蛸：桑枝上挂着螳螂的卵鞘，一团白絮。"""
    line(d, box, [(0.06, 0.788), (0.94, 0.788)], col=(156, 158, 146), w=2, a=145)
    line(d, box, [(0.180, 0.786), (0.560, 0.360)], col=(126, 108, 82), w=5, a=222)
    poly(d, box, [(0.560, 0.360), (0.700, 0.300), (0.706, 0.316), (0.566, 0.376)],
         fill=(126, 108, 82), outline=INK, w=2, a=215)
    for k in range(3):
        t = 0.30 + k * 0.14
        x = 0.180 + t * 0.380
        y = 0.786 - t * 0.426
        line(d, box, [(x, y), (x + 0.120, y - 0.090)], col=(126, 108, 82), w=2, a=200)
    ellipse(d, box, 0.470, 0.508, 0.052, 0.082, fill=(242, 240, 230), outline=(204, 200, 188), w=2, a=226)
    for k in range(5):
        yy = 0.452 + k * 0.028
        line(d, box, [(0.424, yy), (0.516, yy + 0.004)], col=(214, 210, 198), w=1, a=160)
    line(d, box, [(0.470, 0.426), (0.452, 0.400)], col=(150, 140, 118), w=2, a=195)
    line(d, box, [(0.470, 0.426), (0.488, 0.398)], col=(150, 140, 118), w=2, a=195)

def autumn_fu(d, box):
    """潘岳秋兴：案上摊开一卷赋，风来落叶。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    poly(d, box, [(0.200, 0.640), (0.760, 0.640), (0.760, 0.658), (0.200, 0.658)],
         fill=(160, 136, 104), outline=INK, w=2, a=215)
    for x in (0.230, 0.730):
        line(d, box, [(x, 0.658), (x, 0.788)], col=(140, 118, 92), w=4, a=205)
    # 摊开的卷
    poly(d, box, [(0.330, 0.600), (0.690, 0.596), (0.690, 0.640), (0.330, 0.644)],
         fill=(240, 234, 218), outline=INK, w=2, a=228)
    for k in range(5):
        line(d, box, [(0.352, 0.612 + k * 0.006), (0.664, 0.610 + k * 0.006)], col=(198, 190, 172), w=1, a=155)
    line(d, box, [(0.690, 0.620), (0.724, 0.620)], col=(176, 156, 126), w=2, a=190)
    ellipse(d, box, 0.322, 0.622, 0.012, 0.024, fill=(198, 180, 150), outline=INK, w=1, a=205)
    # 落叶
    for (x, y, a_) in ((0.700, 0.480, 0.20), (0.780, 0.420, -0.30), (0.640, 0.400, 0.50)):
        poly(d, box, [(x - 0.046, y), (x + 0.046, y - 0.014), (x + 0.040, y + 0.018), (x - 0.038, y + 0.012)],
             fill=(206, 178, 122), outline=(172, 144, 94), w=1, a=205)
    line(d, box, [(0.640, 0.300), (0.660, 0.360)], col=(180, 176, 160), w=1, a=150)

def sleep_scholar(d, box):
    """边韶昼眠：榻上一人盖衾假寐，头枕圆枕。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    poly(d, box, [(0.200, 0.716), (0.820, 0.716), (0.800, 0.770), (0.220, 0.770)],
         fill=(204, 192, 170), outline=INK, w=2, a=215)
    for x in (0.240, 0.780):
        line(d, box, [(x, 0.770), (x, 0.790)], col=(160, 140, 114), w=3, a=195)
    # 圆枕
    ellipse(d, box, 0.318, 0.680, 0.056, 0.030, fill=(230, 222, 204), outline=INK, w=2, a=222)
    # 头（侧向，闭目）
    ellipse(d, box, 0.392, 0.668, 0.038, 0.032, fill=(244, 232, 212), outline=INK, w=2, a=230)
    ellipse(d, box, 0.392, 0.646, 0.038, 0.018, fill=(84, 78, 70), outline=INK, w=1, a=222)
    line(d, box, [(0.374, 0.672), (0.388, 0.676)], col=INK, w=1, a=205)
    line(d, box, [(0.396, 0.678), (0.410, 0.674)], col=INK, w=1, a=205)
    # 衾
    poly(d, box, [(0.430, 0.648), (0.760, 0.640), (0.780, 0.720), (0.452, 0.724)],
         fill=(214, 208, 192), outline=INK, w=2, a=228)
    for k in range(3):
        line(d, box, [(0.470 + k * 0.090, 0.660), (0.464 + k * 0.090, 0.714)], col=(190, 184, 168), w=1, a=165)
    line(d, box, [(0.436, 0.664), (0.410, 0.690)], col=(232, 222, 204), w=4, a=215)
    for k in range(3):
        rr = 0.024 + 0.016 * k
        d.arc([(0.560 - rr) * (box[2] - box[0]) + box[0], (0.560 - rr) * (box[3] - box[1]) + box[1],
               (0.560 + rr) * (box[2] - box[0]) + box[0], (0.560 + rr) * (box[3] - box[1]) + box[1]],
              40, 140, fill=(196, 196, 192, 170), width=2)

def deer_marsh(d, box):
    """麟薮：水泽边一头鹿涉草而立，角如枯枝。"""
    line(d, box, [(0.06, 0.786), (0.94, 0.786)], col=(152, 158, 142), w=2, a=145)
    for k, x in enumerate((0.120, 0.190, 0.830, 0.890)):
        line(d, box, [(x, 0.784), (x + 0.010, 0.500 + 0.030 * (k % 2))], col=(146, 156, 118), w=2, a=195)
        for j in range(3):
            line(d, box, [(x + 0.010, 0.540 + j * 0.040), (x + 0.048, 0.514 + j * 0.040)], col=(146, 156, 118), w=1, a=175)
    ellipse(d, box, 0.500, 0.646, 0.098, 0.040, fill=(196, 176, 148), outline=INK, w=2, a=228)
    poly(d, box, [(0.420, 0.620), (0.362, 0.494), (0.402, 0.480), (0.470, 0.606)],
         fill=(196, 176, 148), outline=INK, w=2, a=226)
    poly(d, box, [(0.356, 0.486), (0.312, 0.462), (0.330, 0.502), (0.372, 0.510)],
         fill=(200, 180, 152), outline=INK, w=2, a=222)
    ellipse(d, box, 0.314, 0.470, 0.006, 0.005, fill=INK, outline=None, w=0, a=232)
    for (x0, y0, x1, y1, x2, y2) in ((0.342, 0.462, 0.322, 0.384, 0.294, 0.348),
                                     (0.352, 0.460, 0.374, 0.380, 0.406, 0.344)):
        line(d, box, [(x0, y0), (x1, y1)], col=(150, 134, 108), w=2, a=205)
        line(d, box, [(x1, y1), (x2, y2)], col=(150, 134, 108), w=2, a=200)
        line(d, box, [(x1, y1), (x1 + 0.026, y1 - 0.030)], col=(150, 134, 108), w=1, a=190)
    for x in (0.424, 0.468, 0.540, 0.580):
        line(d, box, [(x, 0.680), (x + (-0.004 if x < 0.5 else 0.004), 0.786)], col=(168, 150, 124), w=2, a=208)
    poly(d, box, [(0.594, 0.626), (0.610, 0.588), (0.622, 0.632)], fill=(196, 176, 148), outline=INK, w=1, a=205)

def magpie_nest(d, box):
    """鹊巢：老树杈上垒一个巢，一只鹊立于枝头。"""
    line(d, box, [(0.06, 0.786), (0.94, 0.786)], col=(152, 158, 142), w=2, a=145)
    line(d, box, [(0.420, 0.786), (0.436, 0.320)], col=(126, 104, 78), w=7, a=222)
    line(d, box, [(0.432, 0.640), (0.200, 0.560)], col=(126, 104, 78), w=4, a=212)
    line(d, box, [(0.434, 0.520), (0.700, 0.440)], col=(126, 104, 78), w=4, a=212)
    line(d, box, [(0.436, 0.400), (0.780, 0.350)], col=(126, 104, 78), w=3, a=205)
    poly(d, box, [(0.520, 0.430), (0.660, 0.418), (0.646, 0.478), (0.536, 0.486)],
         fill=(182, 160, 126), outline=INK, w=2, a=225)
    for k in range(4):
        d.arc([(0.520 + k * 0.006) * (box[2] - box[0]) + box[0], (0.412 + k * 0.004) * (box[3] - box[1]) + box[1],
               (0.664 - k * 0.006) * (box[2] - box[0]) + box[0], (0.462 + k * 0.004) * (box[3] - box[1]) + box[1]],
              200, 340, fill=(150, 130, 100, 195), width=2)
    ellipse(d, box, 0.760, 0.342, 0.052, 0.028, fill=(58, 58, 62), outline=INK, w=2, a=230)
    ellipse(d, box, 0.706, 0.318, 0.024, 0.020, fill=(50, 50, 54), outline=INK, w=2, a=228)
    poly(d, box, [(0.700, 0.330), (0.810, 0.352), (0.782, 0.360)], fill=(50, 50, 54), outline=INK, w=1, a=220)
    poly(d, box, [(0.792, 0.356), (0.834, 0.372), (0.796, 0.382)], fill=(50, 50, 54), outline=INK, w=1, a=218)
    poly(d, box, [(0.686, 0.314), (0.664, 0.310), (0.686, 0.324)], fill=(212, 192, 150), outline=INK, w=1, a=215)
    ellipse(d, box, 0.706, 0.316, 0.005, 0.005, fill=(226, 226, 222), outline=None, w=0, a=215)


def wind_reed(d, box):
    """风声：芦苇被风压弯，苇叶横披。"""
    line(d, box, [(0.06, 0.788), (0.94, 0.788)], col=(150, 158, 142), w=2, a=145)
    for k, x in enumerate((0.180, 0.290, 0.400, 0.510, 0.620)):
        pts = [(x, 0.786), (x - 0.026, 0.660), (x - 0.078, 0.532)]
        line(d, box, pts, col=(146, 158, 116), w=2, a=205)
        for j in range(3):
            t = 0.35 + j * 0.22
            bx = x - 0.078 * t
            by = 0.786 - 0.254 * t
            line(d, box, [(bx, by), (bx - 0.066, by + 0.016)], col=(146, 158, 116), w=2, a=190)
        ellipse(d, box, x - 0.082, 0.522, 0.010, 0.022, fill=(160, 152, 112), outline=None, w=0, a=190)
    for k in range(3):
        y = 0.470 + k * 0.086
        pts = [(0.520 + 0.078 * i, y - 0.026 * math.sin(math.pi * i / 5) - 0.008 * k) for i in range(6)]
        line(d, box, pts, col=(158, 170, 170), w=2, a=185 - 18 * k)


def moon_water(d, box):
    """月色：月悬中天，一水铺开，月光在水上断成几节。"""
    line(d, box, [(0.06, 0.706), (0.94, 0.706)], col=(150, 158, 162), w=2, a=165)
    poly(d, box, [(0.060, 0.800), (0.940, 0.800), (0.940, 0.706), (0.060, 0.706)],
         fill=(196, 210, 216), outline=None, w=0, a=165)
    ellipse(d, box, 0.600, 0.290, 0.078, 0.080, fill=(242, 238, 222), outline=(196, 190, 172), w=2, a=228)
    for k in range(5):
        w_ = 0.070 - k * 0.010
        y = 0.726 + k * 0.015
        line(d, box, [(0.600 - w_, y), (0.600 + w_, y)], col=(238, 236, 220), w=3 - (k // 2), a=225 - 12 * k)
    random.seed(31)
    for _ in range(14):
        x = 0.120 + 0.780 * random.random()
        y = 0.742 + 0.048 * random.random()
        line(d, box, [(x, y), (x + 0.046 + 0.030 * random.random(), y)], col=(164, 182, 188), w=1, a=165)


def debate_pair(d, box):
    """何妥难：一人指对方，一人抬手挡，争辩于案前。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=140)
    poly(d, box, [(0.420, 0.700), (0.640, 0.700), (0.626, 0.716), (0.434, 0.716)],
         fill=(160, 136, 104), outline=INK, w=2, a=208)
    for x in (0.450, 0.610):
        line(d, box, [(x, 0.716), (x, 0.792)], col=(140, 118, 92), w=3, a=200)
    figure(d, box, 0.320, 0.470, 0.92, hair=INK, robe=WASH["grey"], hat=True)
    poly(d, box, [(0.300, 0.556), (0.384, 0.548), (0.386, 0.572), (0.302, 0.578)],
         fill=(180, 174, 158), outline=INK, w=2, a=218)
    line(d, box, [(0.386, 0.560), (0.500, 0.540)], col=(232, 208, 178), w=6, a=228)
    ellipse(d, box, 0.510, 0.538, 0.016, 0.014, fill=(232, 208, 178), outline=INK, w=1, a=220)
    figure(d, box, 0.700, 0.470, 0.92, hair=INK, robe=(226, 224, 210), hat=True)
    line(d, box, [(0.668, 0.564), (0.608, 0.520)], col=(226, 224, 210), w=5, a=215)
    ellipse(d, box, 0.600, 0.516, 0.016, 0.014, fill=(232, 208, 178), outline=INK, w=1, a=218)


def mock_self(d, box):
    """子云嘲：一人袖手而立，自解自嘲，案上一卷《解嘲》。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=140)
    figure(d, box, 0.380, 0.460, 1.02, hair=INK, robe=(226, 224, 210), hat=True)
    line(d, box, [(0.356, 0.480), (0.300, 0.508)], col=(226, 224, 210), w=4, a=200)
    line(d, box, [(0.306, 0.508), (0.318, 0.498)], col=INK, w=2, a=200)
    poly(d, box, [(0.660, 0.706), (0.880, 0.700), (0.872, 0.720), (0.668, 0.726)],
         fill=(160, 136, 104), outline=INK, w=2, a=208)
    for x in (0.686, 0.856):
        line(d, box, [(x, 0.726), (x, 0.792)], col=(140, 118, 92), w=3, a=200)
    poly(d, box, [(0.700, 0.680), (0.840, 0.674), (0.838, 0.702), (0.702, 0.706)],
         fill=(238, 232, 216), outline=INK, w=2, a=222)
    for k in range(3):
        line(d, box, [(0.714, 0.684 + k * 0.006), (0.826, 0.680 + k * 0.006)], col=(198, 190, 172), w=1, a=155)


def ox_plow(d, box):
    """牛：一头牛侧立，背平腹圆，双角上弯。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 154, 142), w=2, a=145)
    body = [(0.680, 0.660), (0.690, 0.612), (0.640, 0.596), (0.520, 0.590), (0.430, 0.594),
            (0.360, 0.606), (0.316, 0.556), (0.262, 0.528), (0.222, 0.540), (0.216, 0.566),
            (0.268, 0.582), (0.312, 0.612), (0.330, 0.664), (0.420, 0.690), (0.560, 0.692),
            (0.660, 0.680)]
    poly(d, box, body, fill=(150, 142, 130), outline=INK, w=2, a=230)
    for x in (0.362, 0.416, 0.572, 0.632):
        line(d, box, [(x, 0.680), (x + (-0.008 if x < 0.5 else 0.006), 0.786)], col=(122, 114, 102), w=3, a=210)
    for x in (0.222, 0.238):
        line(d, box, [(x, 0.792), (x, 0.740)], col=(122, 114, 102), w=3, a=200)
    for side in (-1, 1):
        d.arc([(0.246 + side * 0.034 - 0.028) * (box[2] - box[0]) + box[0],
               (0.508 - 0.022) * (box[3] - box[1]) + box[1],
               (0.246 + side * 0.034 + 0.028) * (box[2] - box[0]) + box[0],
               (0.508 + 0.028) * (box[3] - box[1]) + box[1]], 188, 352,
              fill=(118, 108, 94, 240), width=4)
    ellipse(d, box, 0.240, 0.552, 0.005, 0.005, fill=INK, outline=None, w=0, a=232)
    poly(d, box, [(0.210, 0.578), (0.196, 0.590), (0.218, 0.592)], fill=(186, 176, 162), outline=None, w=0, a=200)
    line(d, box, [(0.686, 0.664), (0.706, 0.740), (0.690, 0.780)], col=(122, 114, 102), w=2, a=198)


def horse_rear(d, box):
    """马：一匹马侧立，颈高头小，鬃披于颈背。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 154, 142), w=2, a=145)
    body = [(0.680, 0.650), (0.692, 0.604), (0.630, 0.586), (0.500, 0.582), (0.420, 0.588),
            (0.372, 0.596), (0.322, 0.474), (0.276, 0.444), (0.240, 0.456), (0.234, 0.480),
            (0.284, 0.500), (0.320, 0.606), (0.336, 0.660), (0.430, 0.686), (0.570, 0.686),
            (0.658, 0.672)]
    poly(d, box, body, fill=(176, 158, 134), outline=INK, w=2, a=230)
    for x in (0.368, 0.420, 0.576, 0.632):
        line(d, box, [(x, 0.678), (x + (-0.006 if x < 0.5 else 0.006), 0.786)], col=(146, 130, 108), w=3, a=208)
    for k in range(4):
        line(d, box, [(0.322 - k * 0.004, 0.486 + k * 0.008), (0.360 - k * 0.004, 0.472 + k * 0.008)],
             col=(118, 102, 82), w=2, a=195)
    ellipse(d, box, 0.252, 0.464, 0.004, 0.004, fill=INK, outline=None, w=0, a=232)
    poly(d, box, [(0.236, 0.444), (0.212, 0.432), (0.222, 0.450)], fill=(176, 158, 134), outline=INK, w=1, a=215)
    line(d, box, [(0.686, 0.656), (0.706, 0.740), (0.690, 0.782)], col=(130, 112, 92), w=3, a=200)


def dog_sit(d, box):
    """犬：一条狗侧立，耳竖尾翘，头略低。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 154, 142), w=2, a=145)
    body = [(0.640, 0.668), (0.648, 0.626), (0.596, 0.612), (0.500, 0.608), (0.440, 0.612),
            (0.410, 0.620), (0.380, 0.572), (0.352, 0.552), (0.330, 0.566), (0.326, 0.590),
            (0.360, 0.602), (0.386, 0.632), (0.398, 0.676), (0.470, 0.696), (0.580, 0.696),
            (0.626, 0.686)]
    poly(d, box, body, fill=(198, 174, 140), outline=INK, w=2, a=230)
    for x in (0.420, 0.462, 0.566, 0.610):
        line(d, box, [(x, 0.690), (x + (-0.004 if x < 0.5 else 0.004), 0.786)], col=(166, 144, 114), w=3, a=205)
    poly(d, box, [(0.354, 0.546), (0.338, 0.504), (0.372, 0.524)], fill=(158, 136, 106), outline=INK, w=1, a=218)
    poly(d, box, [(0.386, 0.560), (0.398, 0.514), (0.368, 0.532)], fill=(158, 136, 106), outline=INK, w=1, a=218)
    poly(d, box, [(0.322, 0.582), (0.296, 0.588), (0.324, 0.594)], fill=(110, 96, 82), outline=INK, w=1, a=205)
    ellipse(d, box, 0.344, 0.562, 0.004, 0.004, fill=INK, outline=None, w=0, a=232)
    line(d, box, [(0.632, 0.676), (0.664, 0.616), (0.646, 0.590)], col=(184, 160, 126), w=3, a=200)


def cat_sit(d, box):
    """猫：一只猫端坐，尾绕身前。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 154, 142), w=2, a=145)
    ellipse(d, box, 0.480, 0.660, 0.070, 0.090, fill=(148, 142, 136), outline=INK, w=2, a=225)
    ellipse(d, box, 0.480, 0.552, 0.046, 0.040, fill=(152, 146, 140), outline=INK, w=2, a=225)
    for side in (-1, 1):
        poly(d, box, [(0.480 + side * 0.034, 0.532), (0.480 + side * 0.048, 0.486),
                      (0.480 + side * 0.014, 0.514)], fill=(140, 134, 128), outline=INK, w=1, a=218)
    for side in (-1, 1):
        ellipse(d, box, 0.480 + side * 0.016, 0.552, 0.006, 0.008, fill=(214, 200, 130), outline=None, w=0, a=222)
    poly(d, box, [(0.476, 0.562), (0.484, 0.562), (0.480, 0.570)], fill=(190, 150, 140), outline=None, w=0, a=210)
    for side in (-1, 1):
        line(d, box, [(0.480 + side * 0.030, 0.560 + 0.006), (0.480 + side * 0.080, 0.552 + 0.004)],
             col=(120, 118, 112), w=1, a=190)
    line(d, box, [(0.546, 0.700), (0.610, 0.720), (0.596, 0.676)], col=(140, 134, 128), w=4, a=205)


def girl_swing(d, box):
    """秋千舞：一架秋千，女子背影立于板上，双臂举绳，衣带飘出。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 154, 142), w=2, a=145)
    for x in (0.276, 0.724):
        line(d, box, [(x, 0.790), (x + (-0.030 if x < 0.5 else 0.030), 0.246)], col=(142, 120, 94), w=5, a=218)
    line(d, box, [(0.248, 0.250), (0.752, 0.250)], col=(142, 120, 94), w=4, a=212)
    for x in (0.436, 0.564):
        line(d, box, [(x, 0.254), (x, 0.628)], col=(166, 152, 126), w=2, a=200)
    poly(d, box, [(0.404, 0.626), (0.596, 0.626), (0.596, 0.640), (0.404, 0.640)],
         fill=(172, 150, 118), outline=INK, w=2, a=215)
    ellipse(d, box, 0.500, 0.396, 0.026, 0.029, fill=(64, 58, 54), outline=INK, w=2, a=230)
    poly(d, box, [(0.500, 0.412), (0.470, 0.436), (0.530, 0.436)], fill=(58, 52, 48), outline=None, w=0, a=215)
    poly(d, box, [(0.468, 0.446), (0.532, 0.446), (0.566, 0.596), (0.436, 0.596)],
         fill=(216, 194, 200), outline=INK, w=2, a=226)
    poly(d, box, [(0.500, 0.446), (0.500, 0.596)], fill=(198, 176, 182), outline=None, w=0, a=190)
    for side in (-1, 1):
        line(d, box, [(0.500 + side * 0.030, 0.462), (0.500 + side * 0.070, 0.352)],
             col=(220, 198, 204), w=4, a=212)
        line(d, box, [(0.500 + side * 0.070, 0.352), (0.500 + side * 0.064, 0.256)],
             col=(150, 130, 104), w=2, a=185)
        line(d, box, [(0.500 + side * 0.030, 0.500), (0.500 + side * 0.070, 0.560)],
             col=(214, 192, 198), w=3, a=200)
    poly(d, box, [(0.560, 0.520), (0.700, 0.452), (0.716, 0.486), (0.572, 0.566)],
         fill=(226, 206, 210), outline=INK, w=1, a=208)
    poly(d, box, [(0.436, 0.560), (0.322, 0.502), (0.336, 0.536), (0.446, 0.592)],
         fill=(226, 206, 210), outline=INK, w=1, a=205)
    for x in (0.478, 0.522):
        line(d, box, [(x, 0.596), (x, 0.626)], col=(170, 162, 152), w=3, a=195)


def kick_ball(d, box):
    """蹴踘抛：少年侧身抬足，球在半空。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 154, 142), w=2, a=145)
    figure(d, box, 0.440, 0.500, 0.86, hair=(72, 66, 60), robe=(198, 206, 196))
    line(d, box, [(0.470, 0.700), (0.580, 0.640)], col=(150, 150, 144), w=4, a=210)
    line(d, box, [(0.420, 0.700), (0.400, 0.780)], col=(150, 150, 144), w=3, a=195)
    ellipse(d, box, 0.700, 0.700, 0.040, 0.038, fill=(228, 220, 200), outline=INK, w=2, a=228)
    for k in range(2):
        d.arc([(0.700 - 0.040 + k * 0.012) * (box[2] - box[0]) + box[0],
               (0.700 - 0.038) * (box[3] - box[1]) + box[1],
               (0.700 + 0.040 - k * 0.012) * (box[2] - box[0]) + box[0],
               (0.700 + 0.038) * (box[3] - box[1]) + box[1]], 0, 180,
              fill=(180, 158, 122, 190), width=2)
    for k in range(3):
        line(d, box, [(0.620 - k * 0.020, 0.640 + k * 0.030), (0.660 - k * 0.020, 0.646 + k * 0.030)],
             col=(190, 192, 186), w=2, a=165)


def lens(d, box, x, y, ang, L=0.070, Wd=0.026, col=(120, 140, 104), a=200, w=1):
    """一枚细叶：沿 ang 方向的两道弧合成梭形。"""
    pts_a, pts_b = [], []
    for i in range(7):
        t = i / 6.0
        dx = math.cos(ang); dy = math.sin(ang)
        px = x + dx * L * t
        py = y + dy * L * t
        off = Wd * math.sin(math.pi * t) * 0.5
        pts_a.append((px - dy * off, py + dx * off))
        pts_b.append((px + dy * off, py - dx * off))
    poly(d, box, pts_a + pts_b[::-1], fill=col, outline=None, w=0, a=a)
    line(d, box, [(x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L)], col=(96, 112, 84), w=w, a=a - 40)


def bloom5(d, box, x, y, r=0.016, petal=(226, 178, 176), core=(178, 88, 82)):
    """五瓣花：五枚小椭圆环一芯。"""
    for k in range(5):
        ang = -math.pi / 2 + k * 2 * math.pi / 5
        ellipse(d, box, x + r * 1.10 * math.cos(ang), y + r * 1.10 * math.sin(ang),
                r * 0.78, r * 0.62, fill=petal, outline=(190, 140, 138), w=1, a=212)
    ellipse(d, box, x, y, r * 0.34, r * 0.34, fill=core, outline=None, w=0, a=200)


def eave(d, box, x0, x1, y, over=0.036, th=0.020, fill=(150, 128, 100)):
    """一层屋檐：两端挑出，下缘平直。"""
    poly(d, box, [(x0 - over, y + th), (x0, y), (x1, y), (x1 + over, y + th),
                  (x1, y + th + 0.006), (x0, y + th + 0.006)],
         fill=fill, outline=INK, w=2, a=222)


def bird_wing(d, box, x, y, s=1.0, col=(206, 172, 148)):
    """一只展翅之鸟：两翼、身、头、尾。"""
    poly(d, box, [(x - 0.130 * s, y - 0.030 * s), (x, y - 0.062 * s), (x + 0.030 * s, y - 0.020 * s),
                  (x - 0.100 * s, y - 0.006 * s)], fill=col, outline=(158, 126, 106), w=1, a=205)
    poly(d, box, [(x + 0.028 * s, y - 0.024 * s), (x + 0.150 * s, y - 0.052 * s),
                  (x + 0.096 * s, y + 0.016 * s)], fill=col, outline=(158, 126, 106), w=1, a=200)
    ellipse(d, box, x + 0.020 * s, y + 0.004 * s, 0.048 * s, 0.018 * s, fill=col,
            outline=INK, w=1, a=215)
    ellipse(d, box, x + 0.076 * s, y - 0.014 * s, 0.020 * s, 0.016 * s, fill=col,
            outline=INK, w=1, a=215)
    line(d, box, [(x + 0.086 * s, y - 0.016 * s), (x + 0.108 * s, y - 0.012 * s)], col=(150, 110, 84), w=1, a=200)
    poly(d, box, [(x - 0.048 * s, y + 0.006 * s), (x - 0.104 * s, y + 0.052 * s),
                  (x - 0.070 * s, y + 0.006 * s)], fill=(178, 128, 96), outline=None, w=0, a=190)


# ---------------- 四豪（055–057） ----------------

def qin_se(d, box):
    """琴瑟：一琴七弦、一瑟多弦，并陈于席。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    # 琴
    poly(d, box, [(0.100, 0.500), (0.470, 0.486), (0.474, 0.556), (0.104, 0.570)],
         fill=(108, 76, 52), outline=INK, w=2, a=230)
    for k in range(7):
        t = (k + 1) / 8.0
        x0 = 0.110 + 0.352 * t
        line(d, box, [(x0, 0.496 + 0.006 * t), (x0 + 0.002, 0.562 - 0.004 * t)],
             col=(244, 238, 220), w=1, a=232)
    poly(d, box, [(0.100, 0.492), (0.116, 0.490), (0.118, 0.570), (0.102, 0.572)],
         fill=(178, 158, 122), outline=(132, 108, 78), w=1, a=225)
    poly(d, box, [(0.456, 0.484), (0.472, 0.484), (0.476, 0.554), (0.460, 0.556)],
         fill=(178, 158, 122), outline=(132, 108, 78), w=1, a=225)
    # 瑟
    poly(d, box, [(0.510, 0.610), (0.930, 0.586), (0.936, 0.664), (0.516, 0.688)],
         fill=(120, 86, 58), outline=INK, w=2, a=232)
    for k in range(13):
        t = (k + 1) / 14.0
        x0 = 0.520 + 0.408 * t
        line(d, box, [(x0, 0.606 + 0.003 * t), (x0 + 0.002, 0.680 - 0.004 * t)],
             col=(246, 240, 222), w=1, a=228)
    poly(d, box, [(0.510, 0.600), (0.528, 0.598), (0.532, 0.688), (0.514, 0.690)],
         fill=(184, 162, 124), outline=(136, 112, 80), w=1, a=228)
    poly(d, box, [(0.916, 0.586), (0.934, 0.585), (0.940, 0.664), (0.922, 0.665)],
         fill=(184, 162, 124), outline=(136, 112, 80), w=1, a=228)
    for x in (0.150, 0.400, 0.560, 0.890):
        line(d, box, [(x, 0.688), (x, 0.786)], col=(118, 92, 64), w=3, a=205)



def sword_sabre(d, box):
    """剑刀：一柄直剑、一口弯刀，并立于阶。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    # 剑
    poly(d, box, [(0.340, 0.230), (0.372, 0.230), (0.376, 0.586), (0.336, 0.586)],
         fill=(178, 186, 196), outline=INK, w=2, a=232)
    line(d, box, [(0.356, 0.234), (0.356, 0.580)], col=(224, 228, 234), w=2, a=190)
    poly(d, box, [(0.296, 0.586), (0.418, 0.586), (0.418, 0.604), (0.296, 0.604)],
         fill=(120, 98, 70), outline=INK, w=2, a=228)
    poly(d, box, [(0.344, 0.604), (0.372, 0.604), (0.374, 0.690), (0.342, 0.690)],
         fill=(96, 76, 54), outline=INK, w=2, a=228)
    ellipse(d, box, 0.358, 0.706, 0.020, 0.018, fill=(120, 98, 70), outline=INK, w=1, a=225)
    # 刀
    pts = [(0.660 + 0.056 * math.sin(k / 8 * math.pi * 0.9), 0.250 + k * 0.040) for k in range(9)]
    poly(d, box, [(x - 0.016, y) for x, y in pts] + [(x + 0.016, y) for x, y in pts[::-1]],
         fill=(184, 190, 198), outline=INK, w=2, a=230)
    poly(d, box, [(0.600, 0.592), (0.720, 0.592), (0.720, 0.610), (0.600, 0.610)],
         fill=(120, 98, 70), outline=INK, w=2, a=226)
    poly(d, box, [(0.646, 0.610), (0.674, 0.610), (0.672, 0.692), (0.648, 0.692)],
         fill=(96, 76, 54), outline=INK, w=2, a=226)
    ellipse(d, box, 0.660, 0.708, 0.020, 0.018, fill=(120, 98, 70), outline=INK, w=1, a=225)



def guan_robe(d, box):
    """峨冠博带：梁冠置于木架，绯袍紫绶挂于衣架。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    # 木架与梁冠
    line(d, box, [(0.190, 0.782), (0.190, 0.360)], col=(130, 108, 82), w=3, a=208)
    line(d, box, [(0.120, 0.782), (0.262, 0.782)], col=(130, 108, 82), w=3, a=200)
    poly(d, box, [(0.096, 0.360), (0.286, 0.360), (0.262, 0.280), (0.120, 0.280)],
         fill=(44, 42, 40), outline=INK, w=2, a=225)
    line(d, box, [(0.096, 0.360), (0.286, 0.360)], col=INK, w=2, a=220)
    for k in range(3):
        line(d, box, [(0.112 + 0.012 * k, 0.352 - 0.024 * k), (0.270 - 0.012 * k, 0.352 - 0.024 * k)],
             col=(150, 146, 136), w=1, a=170)
    poly(d, box, [(0.060, 0.352), (0.096, 0.344), (0.096, 0.366), (0.060, 0.362)],
         fill=(44, 42, 40), outline=INK, w=1, a=215)
    poly(d, box, [(0.286, 0.344), (0.322, 0.352), (0.322, 0.362), (0.286, 0.366)],
         fill=(44, 42, 40), outline=INK, w=1, a=215)
    # 衣架与绯袍
    line(d, box, [(0.520, 0.786), (0.520, 0.320)], col=(130, 108, 82), w=3, a=205)
    line(d, box, [(0.820, 0.786), (0.820, 0.320)], col=(130, 108, 82), w=3, a=205)
    line(d, box, [(0.500, 0.320), (0.840, 0.320)], col=(130, 108, 82), w=3, a=205)
    poly(d, box, [(0.580, 0.330), (0.760, 0.330), (0.800, 0.660), (0.540, 0.660)],
         fill=(206, 148, 140), outline=INK, w=2, a=222)
    poly(d, box, [(0.580, 0.330), (0.620, 0.330), (0.596, 0.560), (0.560, 0.556)],
         fill=(190, 130, 124), outline=INK, w=1, a=200)
    line(d, box, [(0.670, 0.334), (0.672, 0.656)], col=(176, 118, 112), w=1, a=185)
    line(d, box, [(0.600, 0.356), (0.748, 0.352)], col=(176, 118, 112), w=2, a=185)
    # 紫绶
    poly(d, box, [(0.690, 0.372), (0.706, 0.372), (0.722, 0.300), (0.706, 0.300)],
         fill=(128, 96, 146), outline=INK, w=1, a=210)
    poly(d, box, [(0.606, 0.400), (0.626, 0.404), (0.640, 0.500), (0.618, 0.508)],
         fill=(128, 96, 146), outline=INK, w=1, a=205)



def silk_reel(d, box):
    """蚕缫：竹匾上三茧，丝引上轴轮。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    ellipse(d, box, 0.290, 0.652, 0.170, 0.052, fill=(222, 206, 170), outline=(172, 152, 112), w=2, a=225)
    ellipse(d, box, 0.290, 0.640, 0.168, 0.046, fill=(238, 228, 200), outline=(172, 152, 112), w=1, a=210)
    for (cx, cy, r) in ((0.230, 0.626, 0.034), (0.300, 0.610, 0.032), (0.368, 0.628, 0.030)):
        ellipse(d, box, cx, cy, r, r * 0.70, fill=(252, 248, 238), outline=(186, 178, 160), w=2, a=235)
    for k in range(4):
        line(d, box, [(0.160 + 0.070 * k, 0.674), (0.190 + 0.070 * k, 0.700)], col=(180, 160, 120), w=1, a=175)
    line(d, box, [(0.660, 0.786), (0.660, 0.470)], col=(130, 108, 82), w=3, a=208)
    line(d, box, [(0.560, 0.786), (0.760, 0.786)], col=(130, 108, 82), w=3, a=200)
    ellipse(d, box, 0.660, 0.428, 0.076, 0.076, fill=(234, 226, 206), outline=INK, w=2, a=228)
    ellipse(d, box, 0.660, 0.428, 0.022, 0.022, fill=(178, 158, 122), outline=INK, w=1, a=215)
    for k in range(4):
        line(d, box, [(0.660 + 0.020 * math.cos(k * math.pi / 2), 0.428 + 0.020 * math.sin(k * math.pi / 2)),
                      (0.660 + 0.072 * math.cos(k * math.pi / 2), 0.428 + 0.072 * math.sin(k * math.pi / 2))],
             col=(176, 158, 124), w=1, a=190)
    pts = [(0.368, 0.628), (0.450, 0.600), (0.530, 0.560), (0.610, 0.470)]
    line(d, box, jitter(pts, 0.004, 11), col=(240, 234, 216), w=1, a=220)



def qi_bamboo(d, box):
    """淇澳竹：淇水一曲，竹三竿，秋雨斜落。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    line(d, box, [(0.06, 0.716), (0.94, 0.708)], col=(150, 170, 178), w=2, a=145)
    random.seed(77)
    for (x0, lean, top, ln) in ((0.270, 0.010, 0.170, 1.00), (0.470, -0.014, 0.300, 0.86),
                                (0.640, 0.020, 0.520, 0.60)):
        n = 6
        for k in range(n):
            y0 = 0.762 - (0.762 - top) * k / n
            y1 = 0.762 - (0.762 - top) * (k + 1) / n
            line(d, box, [(x0 + lean * k, y0), (x0 + lean * (k + 1), y1)], col=(106, 130, 92), w=4, a=228)
            line(d, box, [(x0 + lean * (k + 1) - 0.020, y1 + 0.004), (x0 + lean * (k + 1) + 0.020, y1 + 0.004)],
                 col=(90, 110, 78), w=2, a=205)
        bx = x0 + lean * n
        for j in range(3):
            ang = 0.46 + 0.34 * j
            lens(d, box, bx, top + 0.010, ang, 0.112 * ln, 0.030, col=(168, 190, 148), a=205)
            lens(d, box, bx, top + 0.010, ang - 0.18, 0.090 * ln, 0.024, col=(184, 202, 162), a=196)
        for k in range(2, n):
            bx = x0 + lean * k
            by = 0.762 - (0.762 - top) * k / n
            for sgn in (-1, 1):
                lens(d, box, bx, by, math.pi * (0.86 if sgn < 0 else 0.14) - 0.10 * sgn,
                     0.100 * ln, 0.030, col=(172, 192, 152), a=200)
                lens(d, box, bx, by, math.pi * (0.86 if sgn < 0 else 0.14) - 0.10 * sgn - 0.20 * sgn,
                     0.076 * ln, 0.022, col=(188, 204, 166), a=192)
    for k in range(16):
        u = random.uniform(0.08, 0.92)
        v = 0.290 + 0.038 * k
        line(d, box, [(u, v), (u - 0.022, v + 0.046)], col=(152, 172, 186), w=1, a=165)



def wuling_peach(d, box):
    """武陵桃：一枝桃花横出，溪水在其下。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    line(d, box, [(0.06, 0.700), (0.94, 0.692)], col=(158, 176, 184), w=2, a=150)
    pts = [(0.060, 0.700), (0.230, 0.640), (0.420, 0.590), (0.640, 0.536), (0.860, 0.470)]
    line(d, box, jitter(pts, 0.004, 5), col=(118, 94, 70), w=4, a=225)
    for (bx, by, ang) in ((0.230, 0.652, -0.60), (0.300, 0.660, 0.50), (0.470, 0.582, -0.80),
                          (0.560, 0.566, 0.60), (0.720, 0.510, -0.70), (0.820, 0.488, 0.55)):
        line(d, box, [(bx, by), (bx + 0.060 * math.cos(ang), by - 0.060 * abs(math.sin(ang)) - 0.030)],
             col=(118, 94, 70), w=2, a=200)
    for (cx, cy) in ((0.290, 0.612), (0.360, 0.596), (0.500, 0.548), (0.610, 0.520),
                     (0.760, 0.462), (0.880, 0.436)):
        bloom5(d, box, cx, cy, 0.018)
    for (cx, cy) in ((0.330, 0.640), (0.680, 0.520), (0.930, 0.420)):
        ellipse(d, box, cx, cy, 0.010, 0.012, fill=(222, 168, 166), outline=(182, 128, 126), w=1, a=205)
    for k in range(4):
        line(d, box, [(0.140 + 0.180 * k, 0.714), (0.240 + 0.180 * k, 0.706)], col=(170, 186, 192), w=1, a=150)



def axe_robe(d, box):
    """破斧征袍：一柄斧头斜插，甲袍挂于衣架。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    line(d, box, [(0.236, 0.760), (0.318, 0.400)], col=(122, 98, 72), w=4, a=222)
    poly(d, box, [(0.300, 0.408), (0.470, 0.352), (0.486, 0.400), (0.462, 0.462), (0.312, 0.462)],
         fill=(156, 158, 162), outline=INK, w=2, a=228)
    poly(d, box, [(0.462, 0.352), (0.486, 0.400), (0.462, 0.462)],
         fill=(198, 200, 204), outline=(140, 142, 146), w=1, a=205)
    line(d, box, [(0.318, 0.430), (0.466, 0.406)], col=(120, 122, 126), w=1, a=185)
    line(d, box, [(0.560, 0.780), (0.560, 0.300)], col=(130, 108, 82), w=4, a=208)
    line(d, box, [(0.560, 0.300), (0.820, 0.300)], col=(130, 108, 82), w=3, a=205)
    line(d, box, [(0.820, 0.780), (0.820, 0.300)], col=(130, 108, 82), w=3, a=205)
    poly(d, box, [(0.580, 0.316), (0.760, 0.316), (0.800, 0.640), (0.546, 0.640)],
         fill=(178, 148, 138), outline=INK, w=2, a=215)
    line(d, box, [(0.670, 0.320), (0.672, 0.636)], col=(150, 122, 112), w=1, a=180)
    for k in range(3):
        line(d, box, [(0.600 - 0.008 * k, 0.372 + 0.034 * k), (0.752 - 0.006 * k, 0.368 + 0.034 * k)],
             col=(128, 102, 94), w=2, a=190)



def wutong_citrus(d, box):
    """梧桐橘柚：梧桐一株，橘柚一枝垂果。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    line(d, box, [(0.240, 0.780), (0.280, 0.520)], col=(122, 100, 74), w=5, a=225)
    for (dx, dy, ln) in ((-0.150, -0.090, 0.120), (0.150, -0.120, 0.130), (-0.090, -0.180, 0.110)):
        line(d, box, [(0.276, 0.560), (0.276 + dx, 0.560 + dy)], col=(122, 100, 74), w=3, a=210)
        line(d, box, [(0.276 + dx, 0.560 + dy), (0.276 + dx + 0.030 * math.copysign(1, dx), 0.560 + dy - ln)],
             col=(122, 100, 74), w=2, a=200)
        for k in range(3):
            lens(d, box, 0.276 + dx, 0.548 + dy + 0.012 * k, math.pi * (0.95 if dx < 0 else 0.05),
                 0.130, 0.056, col=(150, 176, 136), a=205)
    # 桐叶：三裂
    for (lx, ly, ang) in ((0.150, 0.470, -0.30), (0.400, 0.436, 0.30), (0.230, 0.380, -0.10)):
        for j in range(3):
            lens(d, box, lx, ly, ang + (j - 1) * 0.55, 0.098, 0.042, col=(154, 180, 140), a=200)
    # 橘柚
    line(d, box, [(0.700, 0.780), (0.730, 0.520)], col=(122, 100, 74), w=4, a=220)
    for (dx, dy) in ((-0.140, -0.070), (0.140, -0.100), (0.020, -0.170)):
        line(d, box, [(0.728, 0.560), (0.728 + dx, 0.560 + dy)], col=(122, 100, 74), w=2, a=205)
        for k in range(3):
            lens(d, box, 0.728 + dx * 0.8, 0.560 + dy * 0.8 + 0.014 * k, math.pi * (0.9 if dx < 0 else 0.1),
                 0.098, 0.040, col=(146, 172, 132), a=200)
    for (cx, cy) in ((0.610, 0.520), (0.860, 0.468), (0.740, 0.400), (0.680, 0.470)):
        ellipse(d, box, cx, cy, 0.030, 0.030, fill=(218, 162, 78), outline=(170, 120, 52), w=2, a=228)
        line(d, box, [(cx, cy - 0.030), (cx + 0.004, cy - 0.046)], col=(112, 94, 66), w=1, a=190)



def thorn_weed(d, box):
    """枳棘蓬蒿：多刺之木一丛，蓬蒿数茎生其侧。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    line(d, box, [(0.280, 0.782), (0.312, 0.540)], col=(108, 90, 70), w=4, a=222)
    for (dx, dy) in ((-0.110, -0.070), (0.120, -0.100), (-0.060, -0.180)):
        ex = 0.310 + dx
        ey = 0.560 + dy
        line(d, box, [(0.312, 0.588), (ex, ey)], col=(102, 86, 66), w=2, a=205)
        for k in range(4):
            t = 0.34 + 0.17 * k
            px = 0.312 + (ex - 0.312) * t
            py = 0.588 + (ey - 0.588) * t
            for sgn in (-1, 1):
                line(d, box, [(px, py), (px + sgn * 0.018, py - 0.022)], col=(84, 72, 56), w=1, a=215)
        for k in range(3):
            lens(d, box, ex, ey + 0.010 * k, math.pi * (0.92 if dx < 0 else 0.08), 0.050, 0.018,
                 col=(146, 152, 118), a=190)
    random.seed(87)
    for k in range(5):
        x = 0.570 + 0.076 * k
        h = 0.140 + random.uniform(0.000, 0.050)
        top_y = 0.782 - h
        line(d, box, [(x, 0.782), (x + 0.008, top_y)], col=(170, 174, 138), w=2, a=200)
        for j in range(3):
            t = 0.42 + 0.20 * j
            yv = 0.782 - h * t
            for sgn in (-1, 1):
                lens(d, box, x + 0.006, yv, math.pi * (0.72 if sgn < 0 else 0.28), 0.052, 0.014,
                     col=(186, 190, 150), a=188)
        for j in range(6):
            ang = -2.5 + 0.34 * j
            line(d, box, [(x + 0.008, top_y), (x + 0.008 + 0.030 * math.cos(ang),
                                                      top_y + 0.026 * math.sin(ang))],
                 col=(198, 200, 168), w=1, a=175)



def olive_grape(d, box):
    """橄榄葡萄：橄榄一枝，葡萄垂架。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    pts = [(0.090, 0.320), (0.200, 0.400), (0.300, 0.470), (0.400, 0.520)]
    line(d, box, pts, col=(112, 96, 72), w=3, a=210)
    for k in range(3):
        lens(d, box, 0.150 + 0.070 * k, 0.330 + 0.024 * k, math.pi * 0.14, 0.090, 0.032,
             col=(150, 172, 132), a=205)
    for (cx, cy) in ((0.240, 0.470), (0.300, 0.444), (0.232, 0.408)):
        ellipse(d, box, cx, cy, 0.026, 0.040, fill=(150, 146, 96), outline=(106, 102, 64), w=2, a=230)
    line(d, box, [(0.520, 0.280), (0.880, 0.272)], col=(128, 106, 80), w=4, a=215)
    line(d, box, [(0.700, 0.276), (0.700, 0.316)], col=(112, 132, 96), w=2, a=190)
    for k in range(3):
        lens(d, box, 0.700, 0.330 + 0.010 * k, math.pi * (0.86 if k % 2 else 0.14), 0.086, 0.040,
             col=(126, 150, 108), a=205)
    rows = [(0.360, 5), (0.404, 4), (0.446, 3), (0.482, 2)]
    for (y, n) in rows:
        for j in range(n):
            cx = 0.706 - (n - 1) * 0.024 + j * 0.048
            ellipse(d, box, cx, y, 0.024, 0.022, fill=(132, 112, 148), outline=(96, 80, 112), w=1, a=228)
    line(d, box, [(0.706, 0.316), (0.706, 0.344)], col=(110, 92, 74), w=1, a=190)



def hut_tower(d, box):
    """书舍酒楼：一椽小屋与百尺高楼并立，楼上挂酒旗。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    # 书舍
    poly(d, box, [(0.120, 0.640), (0.370, 0.640), (0.370, 0.780), (0.120, 0.780)],
         fill=(232, 224, 206), outline=INK, w=2, a=222)
    poly(d, box, [(0.086, 0.644), (0.245, 0.556), (0.404, 0.644)],
         fill=(148, 126, 98), outline=INK, w=2, a=222)
    poly(d, box, [(0.222, 0.690), (0.286, 0.690), (0.286, 0.780), (0.222, 0.780)],
         fill=(186, 172, 148), outline=INK, w=1, a=205)
    poly(d, box, [(0.150, 0.664), (0.196, 0.664), (0.196, 0.700), (0.150, 0.700)],
         fill=(196, 204, 200), outline=INK, w=1, a=195)
    # 酒楼：三层，层层出檐
    for k in range(3):
        y = 0.660 - 0.098 * k
        poly(d, box, [(0.600, y), (0.860, y), (0.860, y + 0.062), (0.600, y + 0.062)],
             fill=(236, 226, 204), outline=INK, w=2, a=218)
        eave(d, box, 0.600, 0.860, y - 0.006)
        for j in range(3):
            line(d, box, [(0.606, y + 0.020 + 0.018 * j), (0.854, y + 0.020 + 0.018 * j)],
                 col=(186, 168, 138), w=1, a=175)
    eave(d, box, 0.600, 0.860, 0.470, over=0.050)
    poly(d, box, [(0.640, 0.470), (0.820, 0.470), (0.796, 0.418), (0.664, 0.418)],
         fill=(150, 128, 100), outline=INK, w=2, a=222)
    # 酒旗
    line(d, box, [(0.880, 0.470), (0.880, 0.330)], col=(130, 108, 82), w=3, a=205)
    poly(d, box, [(0.884, 0.334), (0.930, 0.340), (0.926, 0.410), (0.884, 0.404)],
         fill=(198, 168, 120), outline=INK, w=1, a=215)



def stars_east(d, box):
    """拱北众星：北辰居中，众星环拱；下有一水向东。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    ellipse(d, box, 0.480, 0.290, 0.020, 0.020, fill=(238, 226, 180), outline=(186, 166, 112), w=2, a=225)
    random.seed(61)
    for k in range(11):
        ang = 2 * math.pi * k / 11
        rr = 0.200 + 0.030 * (k % 3)
        cx = 0.480 + rr * math.cos(ang)
        cy = 0.290 + rr * 0.62 * math.sin(ang)
        ellipse(d, box, cx, cy, 0.008, 0.008, fill=(196, 200, 208), outline=None, w=0, a=210)
        if k % 3 == 0:
            line(d, box, [(0.480 + 0.060 * math.cos(ang), 0.290 + 0.038 * math.sin(ang)),
                          (cx - 0.030 * math.cos(ang), cy - 0.020 * math.sin(ang))],
                 col=(190, 196, 204), w=1, a=130)
    for k in range(3):
        y = 0.640 + 0.040 * k
        line(d, box, [(0.070, y), (0.560, y - 0.010)], col=(160, 176, 186), w=3 - k, a=190)
        line(d, box, [(0.930, y + 0.010), (0.640, y)], col=(160, 176, 186), w=2, a=175)
    for k in range(3):
        line(d, box, [(0.560 + 0.030 * k, 0.640 + 0.030 * k), (0.660 + 0.026 * k, 0.640 + 0.030 * k)],
             col=(130, 146, 156), w=2, a=160)
    for k in range(4):
        line(d, box, [(0.180 + 0.140 * k, 0.700), (0.220 + 0.140 * k, 0.700)], col=(136, 152, 162), w=1, a=150)


def melon_fruit(d, box):
    """瓜果：一瓜在藤，一果在案。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    ellipse(d, box, 0.320, 0.660, 0.140, 0.086, fill=(168, 190, 142), outline=(116, 138, 100), w=2, a=225)
    for k in range(3):
        line(d, box, [(0.200 + 0.090 * k, 0.600), (0.240 + 0.090 * k, 0.730)], col=(120, 142, 104), w=2, a=180)
    line(d, box, [(0.320, 0.574), (0.360, 0.532)], col=(112, 132, 96), w=2, a=190)
    poly(d, box, [(0.332, 0.572), (0.392, 0.540), (0.396, 0.572), (0.340, 0.592)],
         fill=(144, 168, 124), outline=(100, 122, 88), w=1, a=200)
    poly(d, box, [(0.560, 0.700), (0.830, 0.700), (0.830, 0.716), (0.560, 0.716)],
         fill=(160, 136, 104), outline=INK, w=2, a=215)
    for x in (0.590, 0.800):
        line(d, box, [(x, 0.716), (x, 0.786)], col=(140, 118, 92), w=3, a=205)
    ellipse(d, box, 0.700, 0.648, 0.062, 0.056, fill=(214, 156, 132), outline=(166, 108, 86), w=1, a=225)
    line(d, box, [(0.700, 0.592), (0.706, 0.566)], col=(112, 88, 66), w=2, a=200)


def pup_lamb(d, box):
    """犬子对羊羔：一条幼犬、一头羊羔，并立草地。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    body = [(0.400, 0.680), (0.408, 0.640), (0.360, 0.626), (0.300, 0.622),
            (0.268, 0.632), (0.246, 0.600), (0.226, 0.584), (0.208, 0.596),
            (0.204, 0.616), (0.230, 0.624), (0.238, 0.646), (0.252, 0.690),
            (0.320, 0.706), (0.382, 0.700)]
    poly(d, box, body, fill=(204, 180, 146), outline=INK, w=2, a=228)
    for x in (0.262, 0.300, 0.360, 0.392):
        line(d, box, [(x, 0.700), (x, 0.786)], col=(172, 148, 118), w=3, a=205)
    poly(d, box, [(0.250, 0.582), (0.238, 0.548), (0.268, 0.560)], fill=(168, 144, 112), outline=INK, w=1, a=215)
    ellipse(d, box, 0.222, 0.594, 0.004, 0.004, fill=INK, outline=None, w=0, a=230)
    line(d, box, [(0.392, 0.690), (0.420, 0.638)], col=(188, 164, 130), w=3, a=200)
    # 羊羔：团毛身、短腿、低头
    ellipse(d, box, 0.640, 0.664, 0.108, 0.056, fill=(242, 238, 226), outline=(182, 176, 160), w=1, a=232)
    for k in range(10):
        ang = 2 * math.pi * k / 10
        ellipse(d, box, 0.640 + 0.100 * math.cos(ang), 0.664 + 0.052 * math.sin(ang),
                0.020, 0.016, fill=(246, 242, 232), outline=(188, 182, 166), w=1, a=220)
    ellipse(d, box, 0.736, 0.608, 0.040, 0.034, fill=(206, 194, 176), outline=INK, w=2, a=228)
    poly(d, box, [(0.706, 0.588), (0.692, 0.560), (0.720, 0.574)], fill=(186, 172, 152), outline=INK, w=1, a=210)
    line(d, box, [(0.760, 0.612), (0.770, 0.626)], col=INK2, w=1, a=190)
    ellipse(d, box, 0.748, 0.602, 0.004, 0.004, fill=INK, outline=None, w=0, a=230)
    for x in (0.588, 0.640, 0.690):
        line(d, box, [(x, 0.700), (x, 0.786)], col=(180, 176, 166), w=3, a=205)



def equinox_solstice(d, box):
    """春分夏至：春苗初萌，夏禾垂穗，日行于上。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    ellipse(d, box, 0.250, 0.304, 0.038, 0.038, fill=(238, 226, 180), outline=(186, 166, 112), w=2, a=222)
    ellipse(d, box, 0.760, 0.272, 0.038, 0.038, fill=(234, 206, 156), outline=(182, 148, 94), w=2, a=228)
    poly(d, box, [(0.070, 0.706), (0.430, 0.700), (0.430, 0.724), (0.070, 0.732)],
         fill=(190, 178, 152), outline=(158, 146, 122), w=1, a=185)
    poly(d, box, [(0.570, 0.700), (0.930, 0.704), (0.930, 0.730), (0.570, 0.724)],
         fill=(190, 178, 152), outline=(158, 146, 122), w=1, a=185)
    for k in range(4):
        x = 0.140 + 0.078 * k
        h = 0.104 + 0.016 * (k % 2)
        line(d, box, [(x, 0.706), (x + 0.006, 0.706 - h)], col=(150, 172, 116), w=2, a=205)
        for sgn in (-1, 1):
            lens(d, box, x + 0.006, 0.706 - h * 0.52, math.pi * (0.66 if sgn < 0 else 0.34),
                 0.058, 0.019, col=(172, 194, 138), a=198)
            lens(d, box, x + 0.006, 0.706 - h * 0.80, math.pi * (0.70 if sgn < 0 else 0.30),
                 0.046, 0.016, col=(182, 202, 148), a=192)
    for k in range(4):
        x = 0.630 + 0.076 * k
        h = 0.180 + 0.018 * (k % 2)
        line(d, box, [(x, 0.702), (x + 0.004, 0.702 - h)], col=(164, 170, 112), w=2, a=208)
        for j in range(2):
            for sgn in (-1, 1):
                lens(d, box, x + 0.004, 0.702 - h * (0.28 + 0.16 * j), math.pi * (0.64 if sgn < 0 else 0.36),
                     0.052, 0.014, col=(178, 184, 122), a=190)
        ey = 0.702 - h
        lens(d, box, x + 0.004, ey + 0.006, -math.pi / 2, 0.062, 0.022, col=(214, 190, 132), a=215)
        for j in range(6):
            for sgn in (-1, 1):
                line(d, box, [(x + 0.004 + sgn * 0.004, ey + 0.010 - 0.012 * j),
                              (x + 0.004 + sgn * 0.020, ey + 0.004 - 0.012 * j)],
                     col=(196, 176, 124), w=1, a=185)



def wings_hair(d, box):
    """双凤翼：双鸟比翼；九牛毛：一撮牛毛。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    for (bx, by, s) in ((0.300, 0.520, 1.00), (0.500, 0.446, 0.82)):
        ellipse(d, box, bx, by, 0.046 * s, 0.030 * s, fill=(212, 178, 152), outline=(158, 124, 102), w=1, a=208)
        line(d, box, [(bx + 0.006 * s, by - 0.026 * s), (bx + 0.020 * s, by - 0.062 * s)],
             col=(178, 140, 116), w=2, a=205)
        ellipse(d, box, bx + 0.024 * s, by - 0.070 * s, 0.016 * s, 0.014 * s,
                fill=(212, 178, 152), outline=INK, w=1, a=218)
        line(d, box, [(bx + 0.038 * s, by - 0.072 * s), (bx + 0.056 * s, by - 0.066 * s)],
             col=(150, 110, 84), w=1, a=205)
        for side in (-1, 1):
            base_u = bx + side * 0.030 * s
            lens(d, box, base_u, by - 0.010 * s, -0.62 + (0.0 if side < 0 else -0.10),
                 0.148 * s, 0.048 * s, col=(222, 190, 166), a=200)
            lens(d, box, base_u, by - 0.002 * s, -0.42 + (0.0 if side < 0 else -0.12),
                 0.120 * s, 0.034 * s, col=(228, 198, 174), a=192)
        for k in range(3):
            lens(d, box, bx - 0.030 * s, by + 0.014 * s, 2.5 + 0.22 * k, 0.104 * s, 0.022 * s,
                 col=(194, 154, 128), a=195)
    for k in range(9):
        ang = -2.20 + 0.20 * k
        line(d, box, [(0.720, 0.700), (0.720 + 0.130 * math.cos(ang), 0.700 - 0.200 * math.sin(-ang))],
             col=(168, 142, 108), w=1, a=200)
    line(d, box, [(0.678, 0.750), (0.720, 0.704)], col=(140, 118, 90), w=2, a=205)
    ellipse(d, box, 0.668, 0.756, 0.020, 0.014, fill=(196, 186, 168), outline=(150, 140, 122), w=1, a=205)



def hat_robe(d, box):
    """牧笠对征袍：一顶新竹笠，一件旧甲袍。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    # 竹笠
    for k in range(3):
        ellipse(d, box, 0.290, 0.556 + 0.022 * k, 0.140 - 0.016 * k, 0.040, fill=(228, 210, 168),
                outline=(176, 156, 116), w=1, a=205)
    poly(d, box, [(0.290, 0.436), (0.352, 0.520), (0.228, 0.520)], fill=(234, 216, 176),
         outline=(176, 156, 116), w=2, a=215)
    for k in range(3):
        line(d, box, [(0.290, 0.442), (0.246 + 0.020 * k, 0.512)], col=(188, 168, 128), w=1, a=180)
    line(d, box, [(0.290, 0.434), (0.290, 0.418)], col=(170, 150, 112), w=2, a=200)
    # 甲袍
    line(d, box, [(0.560, 0.786), (0.560, 0.320)], col=(130, 108, 82), w=3, a=205)
    line(d, box, [(0.560, 0.320), (0.800, 0.320)], col=(130, 108, 82), w=3, a=200)
    poly(d, box, [(0.586, 0.330), (0.740, 0.330), (0.780, 0.640), (0.546, 0.640)],
         fill=(172, 162, 142), outline=INK, w=2, a=215)
    for k in range(3):
        for j in range(4):
            x = 0.560 + 0.050 * j + 0.008 * k
            y = 0.420 + 0.054 * k
            poly(d, box, [(x, y), (x + 0.042, y), (x + 0.042, y + 0.026), (x, y + 0.026)],
                 fill=(196, 188, 168), outline=(146, 136, 118), w=1, a=185)
    line(d, box, [(0.556, 0.396), (0.774, 0.392)], col=(132, 116, 96), w=2, a=190)
    for k in range(2):
        line(d, box, [(0.586, 0.560 + 0.030 * k), (0.756, 0.556 + 0.030 * k)], col=(140, 126, 104), w=1, a=175)



def yuan_hong(d, box):
    """鹓鸿之序：一行飞鸟次第如列，前后相接。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=(156, 156, 144), w=2, a=145)
    for k in range(6):
        x = 0.160 + 0.130 * k
        y = 0.400 + 0.030 * (k % 2) + 0.020 * k
        s = 0.90 - 0.05 * k
        line(d, box, [(x - 0.062 * s, y - 0.020 * s), (x, y + 0.022 * s), (x + 0.062 * s, y - 0.020 * s)],
             col=(92, 88, 78), w=2, a=205)
        line(d, box, [(x, y + 0.022 * s), (x - 0.018 * s, y + 0.060 * s)], col=(92, 88, 78), w=1, a=180)
        line(d, box, [(x, y + 0.022 * s), (x + 0.022 * s, y + 0.060 * s)], col=(92, 88, 78), w=1, a=180)
    for k in range(4):
        line(d, box, [(0.240 + 0.070 * k, 0.660), (0.246 + 0.070 * k, 0.660)], col=(180, 176, 162), w=2, a=170)



# ===== 五歌 058–060 画具 =====
def w_mount_river(d, box):
    """山对水，海对河：左一重山，右一条河，海在下。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    poly(d, box, [(0.10, 0.800), (0.30, 0.300), (0.50, 0.800)], fill=(214, 218, 208), outline=INK, w=2, a=225)
    poly(d, box, [(0.34, 0.800), (0.60, 0.410), (0.86, 0.800)], fill=(198, 206, 196), outline=INK, w=2, a=225)
    line(d, box, [(0.30, 0.300), (0.38, 0.560), (0.36, 0.800)], col=INK2, w=1, a=150)
    for k in range(4):
        y = 0.812 + k * 0.014
        line(d, box, [(0.08, y), (0.92, y + 0.004)], col=(150, 162, 170), w=1, a=140 - k * 10)

def w_snow_bamboo(d, box):
    """雪竹对烟萝：雪压竹叶，烟里松萝垂丝。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    for (x0, top, k) in ((0.180, 0.300, 1), (0.270, 0.380, 2)):
        line(d, box, [(x0, 0.796), (x0 + 0.014, top)], col=(104, 122, 92), w=5, a=215)
        for j in range(5):
            y = top + 0.040 + j * 0.085
            line(d, box, [(x0 + 0.012, y), (x0 + 0.010, y + 0.004)], col=(88, 104, 78), w=3, a=190)
            for s in (-1, 1):
                line(d, box, [(x0 + 0.012, y), (x0 + 0.012 + s * 0.075, y - 0.030)], col=(104, 122, 92), w=2, a=190)
                for t in (0, 1):
                    xx = x0 + 0.012 + s * (0.030 + 0.028 * t)
                    lens(d, box, xx, y - 0.014 - 0.010 * t, -0.55 if s > 0 else math.pi + 0.55, 0.060, 0.020,
                         col=(112, 132, 98), a=200)
                    lens(d, box, xx, y - 0.030 - 0.010 * t, -0.75 if s > 0 else math.pi + 0.75, 0.050, 0.018,
                         col=(126, 146, 110), a=195)
                ellipse(d, box, x0 + 0.012 + s * 0.060, y - 0.038, 0.020, 0.010,
                        fill=(252, 250, 244), outline=(208, 204, 192), w=1, a=225)
    ellipse(d, box, 0.194, 0.288, 0.032, 0.012, fill=(252, 250, 244), outline=(208, 204, 192), w=1, a=228)
    ellipse(d, box, 0.284, 0.368, 0.028, 0.011, fill=(252, 250, 244), outline=(208, 204, 192), w=1, a=228)
    # 烟萝：一枝横出，垂下数十条丝
    line(d, box, [(0.520, 0.780), (0.600, 0.470), (0.880, 0.430)], col=(124, 106, 82), w=3, a=205)
    for k in range(13):
        x = 0.596 + k * 0.026
        y0 = 0.468 - 0.006 * (k % 2)
        line(d, box, jitter([(x, y0), (x + 0.004, y0 + 0.070), (x - 0.002, y0 + 0.140), (x + 0.003, y0 + 0.200)],
                            0.004, k), col=(198, 196, 182), w=1, a=180)
        ellipse(d, box, x + 0.003, y0 + 0.206, 0.006, 0.004, fill=(206, 204, 190), outline=None, w=0, a=175)
    for k in range(4):
        ellipse(d, box, 0.740, 0.520 + k * 0.040, 0.150 - k * 0.020, 0.014,
                fill=(236, 234, 224), outline=None, w=0, a=60 - k * 8)

def w_qin_sword(d, box):
    """琴再抚，剑重磨：琴一张，剑一柄拄在磨石上。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    poly(d, box, [(0.090, 0.610), (0.480, 0.592), (0.484, 0.652), (0.096, 0.672)],
         fill=(108, 76, 52), outline=INK, w=2, a=228)
    for k in range(7):
        t = (k + 1) / 8.0
        x0 = 0.104 + 0.360 * t
        line(d, box, [(x0, 0.604 + 0.006 * t), (x0 + 0.002, 0.664 - 0.004 * t)], col=(246, 240, 222), w=1, a=232)
    poly(d, box, [(0.092, 0.602), (0.110, 0.600), (0.112, 0.672), (0.094, 0.674)], fill=(182, 160, 124),
         outline=(134, 110, 80), w=1, a=225)
    poly(d, box, [(0.464, 0.590), (0.482, 0.590), (0.486, 0.652), (0.468, 0.654)], fill=(182, 160, 124),
         outline=(134, 110, 80), w=1, a=225)
    for x in (0.150, 0.340, 0.440):
        line(d, box, [(x, 0.672), (x, 0.796)], col=(120, 94, 66), w=3, a=205)
    for k in range(3):
        line(d, box, [(0.520 + k * 0.020, 0.330), (0.560 + k * 0.020, 0.336)], col=(176, 168, 150), w=1, a=140)
    # 剑：柄上锋下，拄在磨石上
    poly(d, box, [(0.660, 0.360), (0.702, 0.360), (0.696, 0.736), (0.666, 0.736)],
         fill=(198, 206, 212), outline=INK2, w=2, a=230)
    poly(d, box, [(0.666, 0.736), (0.696, 0.736), (0.681, 0.772)], fill=(186, 196, 202), outline=INK2, w=2, a=228)
    line(d, box, [(0.638, 0.360), (0.724, 0.360)], col=(150, 124, 88), w=4, a=222)
    poly(d, box, [(0.666, 0.360), (0.696, 0.360), (0.694, 0.330), (0.668, 0.330)],
         fill=(108, 82, 56), outline=INK, w=2, a=220)
    line(d, box, [(0.681, 0.330), (0.681, 0.300)], col=(128, 100, 72), w=3, a=215)
    ellipse(d, box, 0.681, 0.292, 0.020, 0.018, fill=(158, 138, 106), outline=INK, w=1, a=218)
    for k in range(3):
        line(d, box, [(0.620 - k * 0.010, 0.800 - k * 0.020), (0.746 + k * 0.010, 0.798 - k * 0.020)],
             col=(176, 176, 168), w=1, a=150)
    poly(d, box, [(0.590, 0.772), (0.770, 0.772), (0.760, 0.800), (0.600, 0.800)],
         fill=(184, 182, 172), outline=INK2, w=1, a=205)


def w_willow_lotus(d, box):
    """媚柳对枯荷：一株青柳垂丝，一丛败荷在水。"""
    line(d, box, [(0.06, 0.796), (0.94, 0.796)], col=INK2, w=1, a=140)
    poly(d, box, [(0.208, 0.796), (0.238, 0.796), (0.250, 0.560), (0.232, 0.470), (0.214, 0.560)],
         fill=(126, 108, 80), outline=None, w=0, a=205)
    line(d, box, [(0.228, 0.520), (0.150, 0.470)], col=(126, 108, 80), w=3, a=200)
    line(d, box, [(0.230, 0.470), (0.310, 0.430)], col=(126, 108, 80), w=2, a=195)
    for k in range(8):
        x0 = 0.150 + k * 0.020
        y0 = 0.460 + 0.014 * abs(k - 3.5)
        arc = []
        for j in range(6):
            arc.append((x0 + 0.010 * math.sin(j * 0.6) - 0.004 * j, y0 + 0.050 * j))
        line(d, box, arc, col=(122, 146, 100), w=2, a=200)
    for k in range(8):
        for j in range(6):
            x0 = 0.150 + k * 0.020
            y0 = 0.460 + 0.014 * abs(k - 3.5)
            for t in (0.6, 1.6, 2.6, 3.6, 4.6):
                px = x0 + 0.010 * math.sin(t * 0.6) - 0.004 * t
                py = y0 + 0.050 * t
                lens(d, box, px, py, 2.5, 0.028, 0.010, col=(132, 156, 108), a=188)
    # 败荷：三叶垂折如伞骨
    for (cx, top, fall) in ((0.600, 0.600, -0.030), (0.740, 0.640, 0.024), (0.860, 0.700, -0.014)):
        line(d, box, [(cx, 0.796), (cx + fall * 0.4, top)], col=(148, 122, 84), w=3, a=202)
        px, py = cx + fall * 0.4, top
        leaf = [(px, py)]
        for j in range(6):
            a = -0.30 - j * 0.36
            leaf.append((px + 0.085 * math.cos(a), py + 0.085 * math.sin(a) + 0.010 * j))
        for j in range(6, 0, -1):
            a = -0.30 - j * 0.36
            leaf.append((px + 0.085 * math.cos(a) * 0.82, py + 0.085 * math.sin(a) * 0.82 + 0.026))
        poly(d, box, leaf, fill=(188, 158, 114), outline=(130, 102, 72), w=2, a=218)
        for j in range(1, 6):
            a = -0.30 - j * 0.36
            line(d, box, [(px, py), (px + 0.086 * math.cos(a), py + 0.086 * math.sin(a) + 0.012 * j)],
                 col=(134, 106, 76), w=1, a=168)
    line(d, box, [(0.936, 0.740), (0.944, 0.640)], col=(148, 122, 84), w=2, a=192)
    ellipse(d, box, 0.946, 0.634, 0.016, 0.011, fill=(160, 134, 98), outline=(122, 98, 70), w=1, a=210)
    for k in range(3):
        line(d, box, [(0.540, 0.790 + k * 0.007), (0.920, 0.786 + k * 0.007)], col=(156, 158, 148), w=1, a=125 - k * 10)

def w_drunk_chess(d, box):
    """饮酒欹醉帽，观棋烂樵柯。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    figure(d, box, 0.250, 0.566, 1.10, robe=WASH["blue"], hat=False)
    ellipse(d, box, 0.250, 0.432, 0.050, 0.022, fill=(168, 154, 128), outline=(132, 120, 98), w=2, a=228)
    for k in range(3):
        line(d, box, [(0.204, 0.424 + k * 0.008), (0.296, 0.414 + k * 0.008)], col=(150, 138, 116), w=1, a=175)
    poly(d, box, [(0.202, 0.404), (0.290, 0.392), (0.302, 0.360), (0.214, 0.372)],
         fill=(56, 52, 48), outline=None, w=0, a=230)
    ellipse(d, box, 0.244, 0.352, 0.054, 0.014, fill=(56, 52, 48), outline=None, w=0, a=228)
    for k in range(3):
        line(d, box, [(0.212, 0.408), (0.196, 0.444)], col=INK, w=1, a=185)
    # 手中杯，杯口斜
    poly(d, box, [(0.352, 0.598), (0.384, 0.590), (0.378, 0.622), (0.352, 0.628)],
         fill=(198, 190, 168), outline=INK2, w=2, a=215)
    line(d, box, [(0.352, 0.628), (0.340, 0.660)], col=(176, 168, 150), w=1, a=160)
    poly(d, box, [(0.590, 0.780), (0.880, 0.780), (0.860, 0.670), (0.612, 0.670)],
         fill=(224, 208, 176), outline=INK, w=2, a=222)
    for k in range(1, 7):
        x = 0.612 + k * 0.035
        line(d, box, [(x, 0.672), (x - 0.014, 0.778)], col=(150, 132, 104), w=1, a=175)
    for k in range(1, 4):
        y = 0.670 + k * 0.030
        line(d, box, [(0.614, y), (0.878, y)], col=(150, 132, 104), w=1, a=175)
    for (cx, cy) in ((0.652, 0.712), (0.722, 0.730), (0.800, 0.700), (0.688, 0.752), (0.760, 0.688)):
        ellipse(d, box, cx, cy, 0.013, 0.011, fill=INK2, outline=None, w=0, a=232)
    for (cx, cy) in ((0.672, 0.698), (0.772, 0.714), (0.712, 0.702), (0.830, 0.740)):
        ellipse(d, box, cx, cy, 0.012, 0.010, fill=(250, 246, 234), outline=INK2, w=1, a=225)
    poly(d, box, [(0.500, 0.850), (0.700, 0.814), (0.704, 0.838), (0.504, 0.874)],
         fill=(132, 104, 74), outline=(96, 74, 52), w=2, a=205)
    for k in range(5):
        line(d, box, [(0.520 + k * 0.036, 0.852), (0.532 + k * 0.036, 0.870)], col=(96, 74, 52), w=1, a=160)
    poly(d, box, [(0.694, 0.820), (0.742, 0.808), (0.748, 0.836), (0.700, 0.846)],
         fill=(170, 174, 178), outline=INK2, w=2, a=215)

def w_temple_tower(d, box):
    """山寺清幽踞云岭；江楼宏敞临烟波。"""
    line(d, box, [(0.06, 0.784), (0.94, 0.784)], col=INK2, w=1, a=140)
    poly(d, box, [(0.060, 0.784), (0.210, 0.520), (0.300, 0.660), (0.380, 0.470), (0.470, 0.784)],
         fill=(206, 212, 200), outline=INK2, w=1, a=215)
    poly(d, box, [(0.400, 0.950), (0.520, 0.950), (0.520, 0.784), (0.400, 0.784)],
         fill=(206, 212, 200), outline=None, w=0, a=0)
    poly(d, box, [(0.560, 0.784), (0.640, 0.600), (0.720, 0.740), (0.800, 0.520), (0.900, 0.784)],
         fill=(198, 206, 194), outline=INK2, w=1, a=215)
    for k in range(3):
        line(d, box, [(0.150 + k * 0.026, 0.700 + k * 0.020), (0.230 + k * 0.026, 0.640 + k * 0.020)],
             col=(182, 190, 182), w=2, a=160)
    # 山寺
    poly(d, box, [(0.130, 0.560), (0.330, 0.560), (0.330, 0.630), (0.130, 0.630)],
         fill=(232, 224, 208), outline=INK, w=2, a=225)
    poly(d, box, [(0.108, 0.560), (0.352, 0.560), (0.230, 0.500)], fill=(116, 92, 72), outline=INK, w=2, a=228)
    line(d, box, [(0.230, 0.500), (0.230, 0.466)], col=INK, w=2, a=200)
    poly(d, box, [(0.206, 0.652), (0.256, 0.652), (0.256, 0.606), (0.206, 0.606)],
         fill=(168, 132, 104), outline=INK2, w=1, a=208)
    for k in range(3):
        line(d, box, [(0.160 + k * 0.030, 0.760), (0.260 + k * 0.030, 0.760)], col=(180, 176, 158), w=1, a=130)
    # 江楼：三层
    for k in range(3):
        y = 0.500 + k * 0.090
        poly(d, box, [(0.650 - k * 0.010, y), (0.830 + k * 0.010, y), (0.830 + k * 0.010, y + 0.062), (0.650 - k * 0.010, y + 0.062)],
             fill=(236, 228, 210), outline=INK2, w=1, a=222)
        for j in range(3):
            line(d, box, [(0.664 - k * 0.006 + j * 0.056, y + 0.010), (0.664 - k * 0.006 + j * 0.056, y + 0.056)],
                 col=(178, 164, 138), w=1, a=170)
        poly(d, box, [(0.626 - k * 0.028, y), (0.854 + k * 0.028, y), (0.740, y - 0.046)],
             fill=(120, 96, 74), outline=INK, w=2, a=228)
    line(d, box, [(0.740, 0.408), (0.740, 0.366)], col=INK, w=2, a=200)
    ellipse(d, box, 0.740, 0.362, 0.014, 0.010, fill=(120, 96, 74), outline=None, w=0, a=200)
    for k in range(5):
        line(d, box, [(0.560, 0.790 + k * 0.016), (0.940, 0.786 + k * 0.016)], col=(146, 160, 172), w=1, a=140 - k * 12)
    for k in range(3):
        ellipse(d, box, 0.240 + k * 0.220, 0.756 + 0.010 * k, 0.070, 0.016, fill=(240, 238, 230), outline=None, w=0, a=150)
def w_dense_sparse(d, box):
    """繁对简，少对多：一林密不透风，两树疏可走马。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    for k in range(4):
        x = 0.130 + k * 0.062
        line(d, box, [(x, 0.798), (x + 0.004, 0.480)], col=(112, 106, 82), w=3, a=195)
    for k in range(11):
        cx = 0.116 + (k % 5) * 0.062
        cy = 0.400 + (k // 5) * 0.070 + 0.010 * (k % 2)
        ellipse(d, box, cx, cy, 0.052, 0.046, fill=(116, 130, 104), outline=(94, 108, 86), w=1, a=205)
    for k, x in enumerate((0.640, 0.820)):
        line(d, box, [(x, 0.798), (x + 0.008, 0.520)], col=(112, 106, 82), w=2, a=195)
        line(d, box, [(x + 0.006, 0.600), (x + 0.060, 0.556)], col=(112, 106, 82), w=1, a=180)
        line(d, box, [(x + 0.006, 0.660), (x - 0.040, 0.610)], col=(112, 106, 82), w=1, a=180)
        ellipse(d, box, x + 0.004, 0.500, 0.044, 0.038, fill=(124, 138, 110), outline=(98, 112, 90), w=1, a=205)
        ellipse(d, box, x + 0.056, 0.552, 0.026, 0.022, fill=(130, 144, 116), outline=None, w=0, a=195)
        ellipse(d, box, x - 0.038, 0.606, 0.026, 0.022, fill=(130, 144, 116), outline=None, w=0, a=195)



def w_lane_road_song(d, box):
    """里咏对途歌：巷里一人在唱，路上行人也在唱。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    # 巷
    for k in range(2):
        poly(d, box, [(0.100 + k * 0.020, 0.800), (0.100 + k * 0.020, 0.470), (0.300 + k * 0.020, 0.500), (0.300 + k * 0.020, 0.800)],
             fill=(232, 224, 208), outline=INK2, w=2, a=210)
    figure(d, box, 0.200, 0.590, 0.85, robe=WASH["gold"])
    for k in range(3):
        line(d, box, [(0.235 + k * 0.014, 0.510 - k * 0.020), (0.252 + k * 0.014, 0.480 - k * 0.020)],
             col=(150, 52, 42), w=1, a=170)
    # 路
    line(d, box, [(0.560, 0.800), (0.660, 0.800)], col=(178, 172, 156), w=1, a=150)
    poly(d, box, [(0.570, 0.796), (0.760, 0.560), (0.780, 0.796)], fill=(214, 208, 190), outline=None, w=0, a=170)
    figure(d, box, 0.680, 0.580, 0.85, robe=WASH["grey"], staff=True)
    for k in range(3):
        line(d, box, [(0.716 + k * 0.014, 0.500 - k * 0.020), (0.734 + k * 0.014, 0.470 - k * 0.020)],
             col=(120, 96, 70), w=1, a=165)

def w_deer_camel(d, box):
    """银鹿对铜驼：一鹿昂首，一驼双峰。"""
    line(d, box, [(0.06, 0.792), (0.94, 0.792)], col=INK2, w=1, a=140)
    # 鹿
    body = (0.150, 0.640)
    poly(d, box, [(0.150, 0.646), (0.168, 0.612), (0.250, 0.606), (0.296, 0.634),
                  (0.300, 0.684), (0.276, 0.702), (0.196, 0.706), (0.150, 0.688)],
         fill=(228, 230, 230), outline=INK2, w=2, a=232)
    poly(d, box, [(0.286, 0.642), (0.312, 0.560), (0.330, 0.556), (0.306, 0.660)],
         fill=(228, 230, 230), outline=INK2, w=2, a=232)
    ellipse(d, box, 0.338, 0.550, 0.030, 0.020, fill=(236, 238, 238), outline=INK2, w=2, a=232)
    poly(d, box, [(0.360, 0.546), (0.386, 0.556), (0.360, 0.562)], fill=(216, 218, 218), outline=INK2, w=1, a=228)
    poly(d, box, [(0.322, 0.532), (0.340, 0.512), (0.330, 0.542)], fill=(228, 230, 230), outline=INK2, w=1, a=228)
    line(d, box, [(0.330, 0.534), (0.318, 0.470)], col=INK2, w=2, a=205)
    line(d, box, [(0.318, 0.470), (0.306, 0.492)], col=INK2, w=2, a=200)
    line(d, box, [(0.318, 0.470), (0.330, 0.452)], col=INK2, w=2, a=200)
    line(d, box, [(0.320, 0.500), (0.348, 0.484)], col=INK2, w=2, a=200)
    line(d, box, [(0.348, 0.484), (0.352, 0.460)], col=INK2, w=2, a=195)
    for x in (0.178, 0.278):
        line(d, box, [(x, 0.702), (x - 0.004, 0.790)], col=INK2, w=2, a=208)
    line(d, box, [(0.152, 0.650), (0.128, 0.628)], col=INK2, w=2, a=195)
    # 驼
    poly(d, box, [(0.510, 0.664), (0.528, 0.630), (0.600, 0.626), (0.640, 0.596),
                  (0.676, 0.622), (0.716, 0.632), (0.726, 0.664), (0.716, 0.706),
                  (0.640, 0.716), (0.528, 0.712), (0.512, 0.694)],
         fill=(190, 150, 98), outline=INK, w=2, a=232)
    for cx in (0.590, 0.668):
        poly(d, box, [(cx - 0.048, 0.630), (cx, 0.574), (cx + 0.048, 0.630)], fill=(202, 160, 106),
             outline=INK, w=1, a=225)
    poly(d, box, [(0.700, 0.650), (0.740, 0.596), (0.762, 0.590), (0.736, 0.664)],
         fill=(190, 150, 98), outline=INK, w=2, a=230)
    ellipse(d, box, 0.772, 0.586, 0.026, 0.016, fill=(200, 160, 108), outline=INK, w=2, a=230)
    poly(d, box, [(0.794, 0.586), (0.816, 0.594), (0.794, 0.598)], fill=(184, 146, 96), outline=INK, w=1, a=222)
    for x in (0.552, 0.664):
        line(d, box, [(x, 0.706), (x, 0.790)], col=INK, w=2, a=205)
    line(d, box, [(0.512, 0.674), (0.488, 0.652)], col=INK, w=2, a=195)


def w_duck_goose(d, box):
    """刺史鸭，将军鹅：一鸭短颈扁喙，一鹅长颈高额。"""
    line(d, box, [(0.06, 0.760), (0.94, 0.760)], col=(150, 162, 172), w=1, a=150)
    # 鸭
    poly(d, box, [(0.150, 0.700), (0.190, 0.664), (0.280, 0.660), (0.330, 0.682),
                  (0.320, 0.722), (0.240, 0.734), (0.170, 0.726)],
         fill=(238, 232, 214), outline=INK2, w=2, a=232)
    poly(d, box, [(0.150, 0.702), (0.140, 0.660), (0.156, 0.672)], fill=(226, 220, 202), outline=INK2, w=1, a=222)
    poly(d, box, [(0.320, 0.680), (0.360, 0.612), (0.372, 0.616), (0.336, 0.694)],
         fill=(238, 232, 214), outline=INK2, w=2, a=232)
    ellipse(d, box, 0.372, 0.606, 0.028, 0.020, fill=(232, 226, 208), outline=INK2, w=2, a=232)
    poly(d, box, [(0.396, 0.606), (0.434, 0.598), (0.396, 0.616)], fill=(214, 160, 74), outline=(172, 122, 52), w=1, a=228)
    ellipse(d, box, 0.382, 0.599, 0.005, 0.004, fill=INK, outline=None, w=0, a=232)
    for k in range(2):
        line(d, box, [(0.196 + k * 0.014, 0.734), (0.200 + k * 0.014, 0.756)], col=(196, 158, 96), w=2, a=205)
    # 鹅
    poly(d, box, [(0.580, 0.706), (0.630, 0.668), (0.720, 0.666), (0.772, 0.690),
                  (0.760, 0.726), (0.664, 0.736), (0.600, 0.728)],
         fill=(250, 248, 240), outline=INK2, w=2, a=236)
    for k in range(5):
        line(d, box, [(0.720 + k * 0.014, 0.700), (0.734 + k * 0.012, 0.686)], col=(194, 190, 176), w=1, a=185)
    poly(d, box, [(0.600, 0.700), (0.590, 0.664), (0.606, 0.674)], fill=(244, 242, 234), outline=INK2, w=1, a=222)
    poly(d, box, [(0.760, 0.686), (0.800, 0.540), (0.818, 0.540), (0.786, 0.692)],
         fill=(250, 248, 240), outline=INK2, w=2, a=236)
    ellipse(d, box, 0.814, 0.532, 0.030, 0.022, fill=(250, 248, 240), outline=INK2, w=2, a=236)
    ellipse(d, box, 0.804, 0.510, 0.014, 0.009, fill=(220, 156, 88), outline=None, w=0, a=228)
    poly(d, box, [(0.842, 0.528), (0.876, 0.518), (0.842, 0.542)], fill=(214, 138, 64), outline=(170, 102, 42), w=1, a=228)
    for k in range(2):
        line(d, box, [(0.630 + k * 0.014, 0.736), (0.634 + k * 0.014, 0.756)], col=(196, 158, 96), w=2, a=205)
    for k in range(3):
        line(d, box, [(0.120, 0.762 + k * 0.006), (0.900, 0.760 + k * 0.006)], col=(170, 178, 186), w=1, a=145 - k * 12)


def w_willow_bend_lotus(d, box):
    """古堤垂亸柳，曲沼长新荷。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    poly(d, box, [(0.060, 0.782), (0.400, 0.744), (0.400, 0.802), (0.060, 0.802)],
         fill=(216, 208, 188), outline=INK2, w=1, a=205)
    for k in range(8):
        line(d, box, [(0.086 + k * 0.036, 0.776), (0.090 + k * 0.036, 0.756)], col=(176, 168, 148), w=1, a=140)
    poly(d, box, [(0.214, 0.772), (0.238, 0.772), (0.246, 0.480), (0.208, 0.480)],
         fill=(124, 106, 78), outline=None, w=0, a=200)
    line(d, box, [(0.226, 0.520), (0.150, 0.474)], col=(124, 106, 78), w=3, a=200)
    line(d, box, [(0.228, 0.470), (0.300, 0.438)], col=(124, 106, 78), w=2, a=195)
    for k in range(7):
        x0 = 0.148 + k * 0.020
        y0 = 0.470 + 0.010 * abs(k - 3)
        arc = [(x0 + 0.008 * math.sin(j * 0.55) - 0.003 * j, y0 + 0.048 * j) for j in range(6)]
        line(d, box, arc, col=(120, 144, 98), w=2, a=198)
        for t in (0.8, 1.9, 3.0, 4.1, 5.0):
            px = x0 + 0.008 * math.sin(t * 0.55) - 0.003 * t
            py = y0 + 0.048 * t
            lens(d, box, px, py, 2.45, 0.026, 0.009, col=(132, 156, 108), a=185)
    # 曲沼：一池，二叶二苞
    ellipse(d, box, 0.700, 0.782, 0.180, 0.030, fill=(208, 218, 212), outline=(160, 174, 170), w=1, a=205)
    for (cx, cy, r) in ((0.630, 0.712, 0.060), (0.760, 0.700, 0.052)):
        line(d, box, [(cx + 0.010, 0.780), (cx + 0.006, cy + 0.010)], col=(112, 134, 90), w=2, a=200)
        lotus_leaf(d, box, cx + 0.006, cy, r)
        for j in range(6):
            ang = -1.0 + j * 0.44
            line(d, box, [(cx + 0.006, cy + 0.010), (cx + 0.006 + r * 0.80 * math.cos(ang),
                                                     cy + 0.010 + r * 0.50 * math.sin(ang))],
                 col=(112, 134, 90), w=1, a=165)
    line(d, box, [(0.700, 0.776), (0.706, 0.686)], col=(120, 142, 96), w=2, a=200)
    lotus_bud(d, box, 0.706, 0.686, 0.060)


def w_water_curtain_moon(d, box):
    """千尺水帘无人卷；一轮月镜何匠磨。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.090, 0.352), (0.330, 0.352), (0.316, 0.784), (0.104, 0.784)],
         fill=(214, 226, 226), outline=None, w=0, a=180)
    line(d, box, [(0.090, 0.352), (0.104, 0.784)], col=(176, 196, 196), w=2, a=175)
    line(d, box, [(0.330, 0.352), (0.316, 0.784)], col=(176, 196, 196), w=2, a=175)
    for k in range(10):
        x = 0.108 + k * 0.021
        line(d, box, jitter([(x, 0.372), (x + 0.005, 0.520), (x - 0.003, 0.680), (x, 0.780)], 0.003, k),
             col=(186, 206, 206), w=1, a=168)
    poly(d, box, [(0.074, 0.352), (0.346, 0.352), (0.346, 0.372), (0.074, 0.372)],
         fill=(148, 138, 118), outline=INK2, w=2, a=218)
    for k in range(4):
        ellipse(d, box, 0.150 + k * 0.040, 0.760, 0.018, 0.010, fill=(248, 250, 248), outline=None, w=0, a=170)
    ellipse(d, box, 0.680, 0.470, 0.140, 0.140, fill=(246, 242, 222), outline=(214, 200, 164), w=2, a=232)
    for k in range(3):
        ellipse(d, box, 0.680, 0.470, 0.152 + k * 0.014, 0.152 + k * 0.014, fill=None,
                outline=(224, 212, 180), w=1, a=130 - k * 30)
    poly(d, box, [(0.646, 0.768), (0.714, 0.768), (0.696, 0.706), (0.664, 0.706)],
         fill=(150, 140, 120), outline=INK2, w=2, a=212)
    line(d, box, [(0.680, 0.706), (0.680, 0.616)], col=(150, 140, 120), w=3, a=195)

def w_frost_waves(d, box):
    """霜对露，浪对波：一地带霜之草，一河翻起之浪。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=140)
    poly(d, box, [(0.060, 0.780), (0.200, 0.700), (0.360, 0.760), (0.400, 0.780)],
         fill=(232, 234, 232), outline=None, w=0, a=190)
    for k in range(9):
        x = 0.110 + k * 0.030
        h = 0.120 + 0.040 * (k % 3)
        line(d, box, [(x, 0.784), (x + 0.008, 0.784 - h)], col=(140, 156, 128), w=2, a=190)
        line(d, box, [(x + 0.008, 0.784 - h), (x - 0.016, 0.784 - h - 0.020)], col=(140, 156, 128), w=2, a=180)
        for j in range(4):
            yy = 0.784 - h * (0.35 + 0.20 * j)
            for ang in (0.6, 2.0, 3.4, 4.6):
                line(d, box, [(x + 0.002, yy), (x + 0.002 + 0.012 * math.cos(ang), yy - 0.012 * math.sin(ang))],
                     col=(252, 252, 250), w=1, a=215)
        ellipse(d, box, x + 0.008, 0.784 - h - 0.024, 0.010, 0.007, fill=(250, 252, 250), outline=(214, 222, 224), w=1, a=225)
    # 露珠数点
    for k, (cx, cy, r) in enumerate(((0.300, 0.760, 0.012), (0.246, 0.734, 0.009), (0.352, 0.730, 0.008))):
        ellipse(d, box, cx, cy, r, r * 1.15, fill=(226, 238, 240), outline=(186, 204, 208), w=1, a=225)
        ellipse(d, box, cx - r * 0.3, cy - r * 0.4, r * 0.28, r * 0.24, fill=(252, 254, 254), outline=None, w=0, a=230)
    # 浪：三重卷浪（逗号形卷首）
    for (cx, cy, r, flip) in ((0.600, 0.716, 0.080, 1), (0.740, 0.680, 0.100, 1), (0.860, 0.722, 0.076, 1)):
        pts = []
        for j in range(14):
            ang = math.pi * 0.15 + j * 0.20
            rr = r * (1 - 0.045 * j)
            pts.append((cx + flip * rr * math.cos(ang), cy - rr * math.sin(ang) * 1.05))
        for j in range(13, -1, -1):
            ang = math.pi * 0.15 + j * 0.20
            rr = r * (1 - 0.045 * j) - r * 0.30
            pts.append((cx + flip * max(rr, 0.006) * math.cos(ang), cy - max(rr, 0.006) * math.sin(ang) * 1.05))
        poly(d, box, pts, fill=(206, 220, 228), outline=(132, 160, 180), w=2, a=225)
        ellipse(d, box, cx - flip * r * 0.42, cy + r * 0.10, r * 0.20, r * 0.16, fill=(150, 176, 194),
                outline=(132, 160, 180), w=1, a=205)
    for k in range(4):
        y = 0.772 + k * 0.010
        line(d, box, [(0.440, y), (0.930, y + 0.004)], col=(156, 174, 184), w=1, a=140 - k * 12)


def w_path_chrys_pool_lotus(d, box):
    """径菊对池荷：道旁一丛菊，池里一荷一苞。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    for k in range(3):
        x = 0.200 + k * 0.070
        line(d, box, [(x, 0.796), (x + 0.010, 0.560)], col=(104, 122, 92), w=2, a=200)
        line(d, box, [(x + 0.008, 0.700), (x - 0.048, 0.640)], col=(104, 122, 92), w=2, a=195)
        lens(d, box, x - 0.052, 0.630, 2.6, 0.038, 0.014, col=(120, 138, 102), a=190)
        line(d, box, [(x + 0.008, 0.760), (x + 0.062, 0.706)], col=(104, 122, 92), w=2, a=195)
        lens(d, box, x + 0.066, 0.700, -0.4, 0.038, 0.014, col=(120, 138, 102), a=190)
        cx, cy = x + 0.010, 0.552
        for j in range(9):
            a = -math.pi / 2 + (j - 4) * 0.34
            lens(d, box, cx + 0.014 * math.cos(a), cy + 0.014 * math.sin(a), a, 0.040, 0.012,
                 col=(224, 190, 108), a=215)
        ellipse(d, box, cx, cy, 0.014, 0.012, fill=(198, 156, 62), outline=(166, 126, 50), w=1, a=222)
    # 池荷
    ellipse(d, box, 0.700, 0.784, 0.170, 0.028, fill=(208, 218, 212), outline=(160, 174, 170), w=1, a=205)
    line(d, box, [(0.706, 0.782), (0.700, 0.712)], col=(112, 134, 90), w=2, a=200)
    lotus_leaf(d, box, 0.700, 0.708, 0.078)
    line(d, box, [(0.780, 0.782), (0.784, 0.700)], col=(120, 142, 96), w=2, a=200)
    lotus_bud(d, box, 0.784, 0.700, 0.062)


def w_release_crane_watch_goose(d, box):
    """放鹤对观鹅：开笼纵鹤，倚栏看鹅。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    # 鹤立：细腿、长颈、白身、黑翅尖
    poly(d, box, [(0.230, 0.620), (0.330, 0.588), (0.386, 0.616), (0.360, 0.664), (0.250, 0.672)],
         fill=(250, 248, 242), outline=INK2, w=2, a=232)
    poly(d, box, [(0.240, 0.660), (0.300, 0.672), (0.286, 0.690), (0.232, 0.680)],
         fill=(64, 60, 56), outline=None, w=0, a=215)
    line(d, box, [(0.386, 0.606), (0.420, 0.560), (0.424, 0.494), (0.440, 0.466)],
         col=INK2, w=3, a=215)
    ellipse(d, box, 0.446, 0.458, 0.020, 0.014, fill=(250, 248, 242), outline=INK2, w=2, a=232)
    line(d, box, [(0.466, 0.458), (0.500, 0.448)], col=(178, 148, 94), w=2, a=210)
    ellipse(d, box, 0.450, 0.452, 0.004, 0.004, fill=INK, outline=None, w=0, a=230)
    for x in (0.288, 0.330):
        line(d, box, [(x, 0.672), (x + 0.002, 0.788)], col=(168, 150, 120), w=2, a=205)
    # 笼：门已开，斜靠
    poly(d, box, [(0.106, 0.560), (0.216, 0.560), (0.212, 0.784), (0.110, 0.784)],
         fill=(244, 238, 222), outline=(158, 144, 116), w=2, a=205)
    for k in range(4):
        line(d, box, [(0.128 + k * 0.026, 0.562), (0.126 + k * 0.026, 0.782)], col=(172, 158, 128), w=1, a=180)
    line(d, box, [(0.104, 0.560), (0.218, 0.560)], col=(150, 136, 108), w=3, a=210)
    poly(d, box, [(0.216, 0.562), (0.262, 0.520), (0.268, 0.700), (0.220, 0.700)],
         fill=None, outline=(158, 144, 116), w=2, a=195)
    # 栏与池中鹅
    for k in range(5):
        line(d, box, [(0.590 + k * 0.070, 0.706), (0.590 + k * 0.070, 0.782)], col=(142, 126, 102), w=2, a=195)
    line(d, box, [(0.578, 0.706), (0.902, 0.706)], col=(142, 126, 102), w=3, a=205)
    poly(d, box, [(0.700, 0.830), (0.760, 0.812), (0.820, 0.818), (0.836, 0.840), (0.740, 0.850)],
         fill=(250, 248, 242), outline=INK2, w=2, a=230)
    line(d, box, [(0.820, 0.818), (0.846, 0.756)], col=INK2, w=3, a=215)
    ellipse(d, box, 0.852, 0.748, 0.020, 0.014, fill=(250, 248, 242), outline=INK2, w=2, a=230)
    poly(d, box, [(0.872, 0.748), (0.900, 0.742), (0.872, 0.756)], fill=(214, 138, 64), outline=(170, 102, 42), w=1, a=222)


def w_history_brush(d, box):
    """史才推永叔，刀笔仰萧何：一叠史书，一支笔，一柄削简之刀。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    for k in range(4):
        y = 0.640 + k * 0.040
        poly(d, box, [(0.120, y), (0.330, y - 0.008), (0.330, y + 0.020), (0.120, y + 0.028)],
             fill=(228, 214, 184), outline=(176, 160, 130), w=1, a=218)
        line(d, box, [(0.126, y + 0.006), (0.324, y - 0.002)], col=(176, 160, 130), w=1, a=170)
        for j in range(5):
            line(d, box, [(0.140 + j * 0.038, y + 0.024), (0.140 + j * 0.038, y + 0.006)], col=(150, 136, 112), w=1, a=160)
    poly(d, box, [(0.120, 0.632), (0.330, 0.616), (0.330, 0.640), (0.120, 0.656)], fill=(198, 182, 148),
         outline=(156, 140, 110), w=2, a=215)
    # 笔：竹管，锋下垂
    line(d, box, [(0.640, 0.400), (0.668, 0.680)], col=(196, 178, 128), w=5, a=225)
    for k in range(3):
        line(d, box, [(0.638 + k * 0.008, 0.470 + k * 0.060), (0.656 + k * 0.008, 0.470 + k * 0.060)],
             col=(150, 130, 92), w=1, a=180)
    poly(d, box, [(0.668, 0.680), (0.654, 0.740), (0.676, 0.734)], fill=(52, 48, 44), outline=INK, w=1, a=228)
    # 削简之刀
    poly(d, box, [(0.740, 0.760), (0.860, 0.700), (0.874, 0.716), (0.756, 0.782)],
         fill=(190, 194, 198), outline=INK, w=2, a=225)
    poly(d, box, [(0.860, 0.700), (0.890, 0.676), (0.886, 0.704), (0.874, 0.716)], fill=(178, 182, 186),
         outline=INK, w=1, a=220)
    line(d, box, [(0.742, 0.762), (0.752, 0.790)], col=(120, 124, 130), w=2, a=200)



def w_plant_orange_send_plum(d, box):
    """种橘犹嫌千树少，寄梅谁信一枝多。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    for k in range(4):
        x = 0.150 + k * 0.056
        line(d, box, [(x, 0.798), (x + 0.004, 0.500 - 0.030 * (k % 2))], col=(118, 104, 74), w=2, a=200)
        for j in range(4):
            ellipse(d, box, x + (0.024 if j % 2 == 0 else -0.020), 0.560 + j * 0.062, 0.026, 0.024,
                    fill=(216, 158, 82), outline=(176, 122, 58), w=1, a=222)
    # 寄梅：一枝折枝，驿使背包
    line(d, box, [(0.620, 0.700), (0.760, 0.470), (0.860, 0.400)], col=(134, 112, 82), w=3, a=208)
    line(d, box, [(0.700, 0.570), (0.680, 0.500)], col=(134, 112, 82), w=2, a=200)
    for (cx, cy) in ((0.720, 0.500), (0.790, 0.440), (0.850, 0.392), (0.676, 0.494), (0.760, 0.478)):
        bloom5(d, box, cx, cy, 0.016, petal=(234, 198, 200), core=(182, 96, 96))
    figure(d, box, 0.470, 0.640, 0.95, robe=WASH["grey"], staff=True)
    poly(d, box, [(0.400, 0.580), (0.450, 0.560), (0.452, 0.620), (0.402, 0.640)],
         fill=(196, 186, 160), outline=INK2, w=2, a=215)

def w_child_hat_angler_coat(d, box):
    """林下风生黄发村童推牧笠；江头日出皓眉溪叟晒渔蓑。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    for k, x in enumerate((0.110, 0.200)):
        poly(d, box, [(x - 0.010, 0.792), (x + 0.010, 0.792), (x + 0.006, 0.470), (x - 0.006, 0.470)],
             fill=(120, 104, 76), outline=None, w=0, a=200)
        for j in range(4):
            line(d, box, [(x + 0.006, 0.478 + j * 0.060), (x + 0.070, 0.440 + j * 0.060)], col=(120, 104, 76), w=1, a=175)
            line(d, box, [(x - 0.006, 0.478 + j * 0.060), (x - 0.070, 0.446 + j * 0.060)], col=(120, 104, 76), w=1, a=175)
            ellipse(d, box, x + 0.074, 0.436 + j * 0.060, 0.014, 0.010, fill=(126, 142, 108), outline=None, w=0, a=180)
            ellipse(d, box, x - 0.074, 0.442 + j * 0.060, 0.014, 0.010, fill=(126, 142, 108), outline=None, w=0, a=180)
    for k in range(4):
        y = 0.500 + k * 0.056
        line(d, box, jitter([(0.054, y), (0.240, y + 0.010)], 0.005, k), col=(178, 172, 156), w=1, a=155)
    # 村童：小身形，双手推笠
    figure(d, box, 0.360, 0.664, 0.70, robe=WASH["gold"], hat=False)
    ellipse(d, box, 0.360, 0.596, 0.026, 0.022, fill=(202, 176, 116), outline=(168, 146, 100), w=1, a=228)
    poly(d, box, [(0.300, 0.582), (0.420, 0.582), (0.360, 0.532)], fill=(210, 186, 132), outline=(170, 148, 100), w=2, a=228)
    line(d, box, [(0.322, 0.582), (0.290, 0.596)], col=(196, 168, 116), w=1, a=200)
    line(d, box, [(0.398, 0.582), (0.430, 0.596)], col=(196, 168, 116), w=1, a=200)
    line(d, box, [(0.360, 0.532), (0.360, 0.512)], col=(170, 148, 100), w=2, a=200)
    # 江头日出
    poly(d, box, [(0.640, 0.790), (0.940, 0.790), (0.940, 0.700), (0.640, 0.700)],
         fill=(228, 226, 208), outline=None, w=0, a=150)
    ellipse(d, box, 0.900, 0.470, 0.062, 0.062, fill=(228, 172, 116), outline=(198, 144, 96), w=2, a=215)
    for k in range(6):
        ang = -0.9 + k * 0.36
        line(d, box, [(0.900 + 0.070 * math.cos(ang), 0.470 + 0.070 * math.sin(ang)),
                      (0.900 + 0.108 * math.cos(ang), 0.470 + 0.108 * math.sin(ang))],
             col=(214, 158, 106), w=1, a=170)
    for k in range(4):
        y = 0.720 + k * 0.014
        line(d, box, [(0.620, y), (0.940, y + 0.004)], col=(150, 164, 172), w=1, a=135 - k * 10)
    # 溪叟：竹笠、蓑衣、白眉
    figure(d, box, 0.740, 0.628, 0.92, hair=(246, 244, 234), robe=WASH["grey"], hat=False)
    poly(d, box, [(0.672, 0.520), (0.808, 0.520), (0.740, 0.470)], fill=(200, 184, 140), outline=(160, 146, 108), w=2, a=228)
    for k in range(4):
        line(d, box, [(0.690 + k * 0.030, 0.520), (0.700 + k * 0.030, 0.470)], col=(170, 156, 118), w=1, a=170)
    # 蓑衣：披在背上，草茎外露
    poly(d, box, [(0.700, 0.578), (0.782, 0.578), (0.792, 0.700), (0.690, 0.700)],
         fill=(208, 194, 154), outline=(168, 152, 112), w=2, a=222)
    for k in range(7):
        line(d, box, [(0.706 + k * 0.013, 0.582), (0.700 + k * 0.014, 0.696)], col=(176, 162, 124), w=1, a=190)
    line(d, box, [(0.700, 0.640), (0.648, 0.660)], col=(150, 136, 104), w=2, a=190)
    line(d, box, [(0.790, 0.640), (0.842, 0.660)], col=(150, 136, 104), w=2, a=190)


def lotus_leaf(d, box, cx, cy, r, col=(150, 172, 124), notch=0.30, a=225):
    """荷叶：一圆有缺，缺处向内。"""
    pts = []
    for k in range(26):
        ang = notch + (2 * math.pi - 2 * notch) * k / 25.0
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang) * 0.62))
    pts.append((cx, cy))
    poly(d, box, pts, fill=col, outline=(108, 132, 88), w=2, a=a)


def lotus_bud(d, box, x, y, h=0.075, petal=(224, 176, 182)):
    """莲苞：一枚尖顶水滴，外包两片。"""
    poly(d, box, [(x, y), (x - 0.022, y - h * 0.55), (x - 0.012, y - h), (x + 0.012, y - h),
                  (x + 0.022, y - h * 0.55)], fill=petal, outline=(188, 132, 140), w=2, a=222)
    line(d, box, [(x, y), (x, y - h * 0.9)], col=(188, 140, 148), w=1, a=180)

def w_pine_cypress(d, box):
    """松对柏：一株针松，一株扁柏。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    line(d, box, [(0.290, 0.796), (0.286, 0.620)], col=(120, 100, 74), w=4, a=210)
    for k in range(5):
        y = 0.660 - k * 0.078
        wd = 0.150 - k * 0.026
        for s in (-1, 1):
            for j in range(3):
                line(d, box, [(0.288, y + 0.020), (0.288 + s * (wd - j * 0.030), y - 0.048 - j * 0.012)],
                     col=(88, 116, 88), w=2, a=195)
                line(d, box, [(0.288 + s * (wd - j * 0.030), y - 0.048 - j * 0.012),
                              (0.288 + s * (wd - j * 0.030 + 0.012), y - 0.030 - j * 0.010)],
                     col=(96, 124, 94), w=1, a=180)
    ellipse(d, box, 0.288, 0.372, 0.030, 0.018, fill=(84, 112, 86), outline=None, w=0, a=200)
    # 柏：干短、冠圆而密
    line(d, box, [(0.680, 0.796), (0.676, 0.640)], col=(120, 100, 74), w=4, a=208)
    for (cx, cy, r) in ((0.676, 0.560, 0.090), (0.620, 0.610, 0.060), (0.736, 0.606, 0.058), (0.676, 0.490, 0.062)):
        ellipse(d, box, cx, cy, r, r * 0.92, fill=(76, 98, 78), outline=(60, 80, 64), w=1, a=210)
    for k in range(6):
        line(d, box, [(0.640 + k * 0.014, 0.640), (0.634 + k * 0.014, 0.680)], col=(96, 112, 86), w=1, a=170)

def w_thread_hemp(d, box):
    """缕对麻：一丝缠紬，一捆麻与一匹麻布。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    # 紬：木架两支，中横一轴，丝缠成筒
    for x in (0.240, 0.360):
        line(d, box, [(x, 0.796), (x, 0.400)], col=(146, 124, 94), w=3, a=205)
    line(d, box, [(0.200, 0.430), (0.400, 0.430)], col=(146, 124, 94), w=3, a=200)
    poly(d, box, [(0.234, 0.560), (0.250, 0.470), (0.350, 0.470), (0.366, 0.560)],
         fill=(238, 232, 214), outline=(188, 178, 154), w=2, a=228)
    for k in range(6):
        line(d, box, [(0.240 + k * 0.006, 0.480 + k * 0.014), (0.360 - k * 0.006, 0.478 + k * 0.014)],
             col=(202, 192, 168), w=1, a=195)
    line(d, box, [(0.366, 0.540), (0.430, 0.640), (0.470, 0.740)], col=(236, 228, 208), w=1, a=200)
    ellipse(d, box, 0.478, 0.760, 0.020, 0.012, fill=(240, 234, 216), outline=(196, 186, 162), w=1, a=200)
    # 麻：一捆茎，叶在梢
    for k in range(5):
        x = 0.620 + k * 0.018
        line(d, box, [(x, 0.796), (x + 0.028, 0.500)], col=(152, 140, 96), w=2, a=198)
        lens(d, box, x + 0.024, 0.540, -1.25, 0.054, 0.020, col=(126, 142, 96), a=195)
        lens(d, box, x + 0.026, 0.588, -1.00, 0.044, 0.016, col=(134, 150, 102), a=190)
    line(d, box, [(0.596, 0.620), (0.716, 0.614)], col=(112, 96, 70), w=3, a=198)
    # 一匹麻布
    poly(d, box, [(0.780, 0.784), (0.930, 0.780), (0.936, 0.678), (0.786, 0.690)],
         fill=(214, 200, 170), outline=(160, 146, 118), w=2, a=222)
    for k in range(4):
        line(d, box, [(0.790 + k * 0.034, 0.690), (0.792 + k * 0.034, 0.780)], col=(176, 162, 132), w=1, a=182)


def w_ant_bees(d, box):
    """蚁阵对蜂衙：蚁成行列而行，蜂簇蜂王如衙参。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=140)
    line(d, box, [(0.100, 0.786), (0.400, 0.786)], col=(196, 186, 166), w=2, a=170)
    ants = [(0.120, 0.740), (0.180, 0.716), (0.240, 0.692), (0.300, 0.668),
            (0.180, 0.764), (0.240, 0.740), (0.300, 0.716), (0.360, 0.692)]
    for (x, y) in ants:
        ellipse(d, box, x - 0.010, y + 0.004, 0.010, 0.007, fill=INK2, outline=None, w=0, a=228)
        ellipse(d, box, x, y, 0.007, 0.008, fill=(62, 58, 54), outline=None, w=0, a=230)
        ellipse(d, box, x + 0.009, y - 0.004, 0.006, 0.006, fill=(62, 58, 54), outline=None, w=0, a=230)
        line(d, box, [(x + 0.013, y - 0.007), (x + 0.020, y - 0.014)], col=INK2, w=1, a=200)
        line(d, box, [(x + 0.013, y - 0.005), (x + 0.021, y - 0.008)], col=INK2, w=1, a=200)
        for j in (-1, 0, 1):
            line(d, box, [(x - 0.004 + 0.006 * j, y + 0.010), (x - 0.008 + 0.008 * j, y + 0.022)],
                 col=INK2, w=1, a=195)
    # 蜂巢：悬枝，环蜂而聚
    line(d, box, [(0.560, 0.420), (0.700, 0.404)], col=(120, 100, 74), w=2, a=195)
    for k in range(5):
        ellipse(d, box, 0.630, 0.470 + k * 0.034, 0.110 - k * 0.012, 0.026,
                fill=(218, 192, 140), outline=(172, 146, 100), w=1, a=218)
    for k in range(4):
        line(d, box, [(0.536 + k * 0.012, 0.500 + k * 0.030), (0.724 - k * 0.012, 0.500 + k * 0.030)],
             col=(188, 160, 112), w=1, a=175)
    for k in range(7):
        ang = -1.1 + k * 0.42
        bx, by = 0.630 + 0.120 * math.cos(ang), 0.510 + 0.100 * math.sin(ang)
        ellipse(d, box, bx, by, 0.012, 0.008, fill=(206, 158, 74), outline=(160, 116, 52), w=1, a=228)
        line(d, box, [(bx - 0.008, by - 0.006), (bx + 0.008, by + 0.006)], col=(92, 74, 52), w=1, a=200)
        line(d, box, [(bx - 0.014, by - 0.008), (bx - 0.006, by - 0.008)], col=(160, 160, 156), w=1, a=175)
        line(d, box, [(bx + 0.006, by + 0.008), (bx + 0.014, by + 0.010)], col=(160, 160, 156), w=1, a=175)
    for k in range(3):
        line(d, box, [(0.560 + k * 0.030, 0.630), (0.556 + k * 0.030, 0.700)], col=(206, 194, 160), w=1, a=150)



def w_fish_egret(d, box):
    """赪鳞对白鹭：红鲤一尾，白鹭一只。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=140)
    ellipse(d, box, 0.300, 0.660, 0.110, 0.048, fill=(226, 178, 146), outline=(178, 126, 100), w=2, a=225)
    poly(d, box, [(0.190, 0.660), (0.140, 0.620), (0.146, 0.700)], fill=(206, 158, 128), outline=(170, 120, 96), w=2, a=222)
    ellipse(d, box, 0.398, 0.646, 0.020, 0.014, fill=(226, 178, 146), outline=(178, 126, 100), w=1, a=222)
    for k in range(6):
        line(d, box, [(0.230 + k * 0.026, 0.626), (0.228 + k * 0.026, 0.694)], col=(178, 114, 96), w=1, a=190)
    for k in range(5):
        ellipse(d, box, 0.220 + k * 0.030, 0.706, 0.014, 0.008, fill=(190, 108, 88), outline=None, w=0, a=190)
    line(d, box, [(0.412, 0.650), (0.418, 0.660)], col=INK, w=1, a=200)
    for k in range(3):
        line(d, box, [(0.150, 0.784 + k * 0.006), (0.460, 0.782 + k * 0.006)], col=(156, 170, 180), w=1, a=130 - k * 10)
    # 白鹭
    poly(d, box, [(0.640, 0.660), (0.700, 0.620), (0.760, 0.630), (0.786, 0.664), (0.720, 0.690), (0.658, 0.686)],
         fill=(250, 248, 242), outline=INK2, w=2, a=232)
    line(d, box, [(0.760, 0.624), (0.790, 0.540), (0.806, 0.518)], col=INK2, w=3, a=215)
    ellipse(d, box, 0.812, 0.512, 0.020, 0.013, fill=(250, 248, 242), outline=INK2, w=2, a=230)
    line(d, box, [(0.832, 0.512), (0.870, 0.504)], col=(196, 158, 92), w=2, a=210)
    for x in (0.694, 0.740):
        line(d, box, [(x, 0.688), (x + 0.002, 0.780)], col=(170, 152, 122), w=2, a=205)
    line(d, box, [(0.640, 0.666), (0.616, 0.650)], col=INK2, w=1, a=190)
    for k in range(4):
        ellipse(d, box, 0.560 + k * 0.060, 0.766, 0.020, 0.008, fill=(228, 218, 196), outline=None, w=0, a=170)


def w_wine_tea_named(d, box):
    """白堕酒，碧沉茶：酒瓮一只，茶瓯一盏。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.170, 0.780), (0.190, 0.560), (0.230, 0.520), (0.300, 0.520), (0.340, 0.560), (0.358, 0.780)],
         fill=(196, 174, 140), outline=INK, w=2, a=225)
    ellipse(d, box, 0.264, 0.516, 0.056, 0.018, fill=(168, 146, 112), outline=INK2, w=1, a=212)
    ellipse(d, box, 0.264, 0.505, 0.022, 0.012, fill=(110, 84, 62), outline=None, w=0, a=200)
    for k in range(3):
        line(d, box, [(0.176 + k * 0.012, 0.640), (0.348 - k * 0.010, 0.640)], col=(160, 138, 106), w=1, a=170)
    poly(d, box, [(0.190, 0.556), (0.150, 0.640), (0.176, 0.664)], fill=(184, 162, 128), outline=INK2, w=1, a=205)
    # 茶瓯：敞口、托
    poly(d, box, [(0.600, 0.660), (0.760, 0.660), (0.730, 0.740), (0.630, 0.740)],
         fill=(226, 230, 216), outline=(140, 150, 130), w=2, a=228)
    ellipse(d, box, 0.680, 0.658, 0.086, 0.022, fill=(180, 196, 168), outline=(140, 150, 130), w=2, a=222)
    ellipse(d, box, 0.680, 0.762, 0.070, 0.020, fill=(206, 200, 176), outline=(160, 154, 130), w=1, a=215)
    for k in range(3):
        line(d, box, jitter([(0.640 + k * 0.030, 0.646), (0.634 + k * 0.030, 0.596), (0.648 + k * 0.030, 0.548)], 0.006, k),
             col=(200, 206, 198), w=1, a=150)


def w_flute_jia(d, box):
    """品笛对吹笳：横笛一枝，胡笳一管。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=140)
    line(d, box, [(0.120, 0.700), (0.480, 0.600)], col=(214, 190, 132), w=6, a=225)
    for k in range(5):
        ellipse(d, box, 0.180 + k * 0.056, 0.686 - k * 0.020, 0.007, 0.006, fill=(84, 74, 58), outline=None, w=0, a=215)
    line(d, box, [(0.470, 0.604), (0.510, 0.594)], col=(160, 128, 86), w=4, a=215)
    for k in range(3):
        line(d, box, [(0.200 + k * 0.060, 0.760), (0.230 + k * 0.060, 0.700)], col=(180, 190, 190), w=1, a=150)
    # 笳：芦苇管，端有哨
    line(d, box, [(0.700, 0.760), (0.760, 0.480)], col=(206, 190, 152), w=6, a=228)
    poly(d, box, [(0.760, 0.480), (0.782, 0.430), (0.764, 0.436)], fill=(150, 132, 100), outline=INK2, w=1, a=222)
    for k in range(4):
        ellipse(d, box, 0.712 + k * 0.012, 0.680 - k * 0.052, 0.006, 0.005, fill=(96, 84, 64), outline=None, w=0, a=200)
    line(d, box, [(0.694, 0.762), (0.800, 0.700)], col=(150, 136, 108), w=2, a=195)


def w_wutong_apricot(d, box):
    """秋凉梧堕叶，春暖杏开花。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=140)
    line(d, box, [(0.240, 0.780), (0.236, 0.480), (0.280, 0.400)], col=(126, 108, 80), w=4, a=208)
    line(d, box, [(0.238, 0.560), (0.150, 0.500)], col=(126, 108, 80), w=2, a=195)
    line(d, box, [(0.240, 0.470), (0.330, 0.430)], col=(126, 108, 80), w=2, a=195)
    for (lx, ly, ang) in ((0.150, 0.500, -3.6), (0.320, 0.424, -0.5)):
        poly(d, box, [(lx, ly), (lx + 0.080 * math.cos(ang) + 0.010, ly + 0.080 * math.sin(ang)),
                      (lx + 0.120 * math.cos(ang), ly + 0.120 * math.sin(ang) + 0.020),
                      (lx + 0.050 * math.cos(ang) - 0.010, ly + 0.060 * math.sin(ang) + 0.024)],
             fill=(160, 138, 92), outline=(122, 100, 70), w=2, a=218)
    for (fx, fy, rot) in ((0.180, 0.700, 0.30), (0.300, 0.760, -0.15), (0.400, 0.700, 0.44)):
        poly(d, box, [(fx, fy), (fx + 0.050, fy - 0.010), (fx + 0.056, fy + 0.028), (fx + 0.006, fy + 0.036)],
             fill=(182, 158, 110), outline=(140, 118, 84), w=1, a=212)
    # 杏花
    line(d, box, [(0.700, 0.780), (0.696, 0.480), (0.660, 0.400)], col=(128, 110, 82), w=4, a=208)
    line(d, box, [(0.698, 0.560), (0.790, 0.500)], col=(128, 110, 82), w=2, a=195)
    line(d, box, [(0.698, 0.500), (0.600, 0.446)], col=(128, 110, 82), w=2, a=195)
    for (cx, cy) in ((0.790, 0.496), (0.740, 0.462), (0.660, 0.398), (0.602, 0.444), (0.860, 0.520)):
        bloom5(d, box, cx, cy, 0.020, petal=(238, 208, 206), core=(182, 108, 100))
    bloom5(d, box, 0.830, 0.470, 0.016, petal=(242, 214, 212), core=(182, 108, 100))


def w_bili_pipa(d, box):
    """度城头之筚篥；动江上之琵琶。"""
    line(d, box, [(0.06, 0.760), (0.94, 0.760)], col=INK2, w=1, a=140)
    # 城头：一垛
    poly(d, box, [(0.080, 0.760), (0.440, 0.760), (0.440, 0.520), (0.080, 0.520)],
         fill=(214, 206, 186), outline=INK2, w=2, a=215)
    for k in range(4):
        poly(d, box, [(0.100 + k * 0.090, 0.520), (0.150 + k * 0.090, 0.520), (0.150 + k * 0.090, 0.478),
                      (0.100 + k * 0.090, 0.478)], fill=(200, 192, 170), outline=INK2, w=1, a=210)
    line(d, box, [(0.240, 0.660), (0.276, 0.500)], col=(204, 186, 148), w=5, a=225)
    poly(d, box, [(0.276, 0.500), (0.292, 0.456), (0.276, 0.462)], fill=(150, 132, 100), outline=INK2, w=1, a=222)
    for k in range(4):
        ellipse(d, box, 0.248 + k * 0.006, 0.640 - k * 0.040, 0.005, 0.004, fill=(92, 80, 62), outline=None, w=0, a=195)
    for k in range(3):
        line(d, box, [(0.300, 0.520 + k * 0.030), (0.360, 0.500 + k * 0.030)], col=(176, 180, 180), w=1, a=150)
    # 江上：小舟，琵琶在舟上
    line(d, box, [(0.480, 0.780), (0.940, 0.780)], col=(150, 164, 174), w=1, a=150)
    poly(d, box, [(0.560, 0.760), (0.880, 0.760), (0.840, 0.800), (0.600, 0.800)],
         fill=(204, 178, 138), outline=(150, 124, 90), w=2, a=222)
    poly(d, box, [(0.660, 0.748), (0.700, 0.660), (0.740, 0.660), (0.760, 0.748)],
         fill=(190, 156, 112), outline=(146, 116, 82), w=2, a=225)
    line(d, box, [(0.700, 0.740), (0.722, 0.640)], col=(120, 96, 70), w=2, a=205)
    for k in range(4):
        line(d, box, [(0.686 + k * 0.014, 0.720), (0.700 + k * 0.014, 0.670)], col=(238, 230, 210), w=1, a=200)
    for k in range(3):
        ellipse(d, box, 0.640 + k * 0.070, 0.700 - k * 0.006, 0.020, 0.010, fill=(228, 214, 190), outline=None, w=0, a=170)
    for k in range(3):
        line(d, box, [(0.540, 0.784 + k * 0.006), (0.900, 0.782 + k * 0.006)], col=(160, 174, 184), w=1, a=130 - k * 10)


def w_convex_concave(d, box):
    """凸对凹：一土丘鼓起，一石臼陷下。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.080, 0.790), (0.130, 0.700), (0.200, 0.620), (0.290, 0.590), (0.380, 0.630),
                  (0.430, 0.720), (0.460, 0.790)], fill=(206, 196, 172), outline=INK2, w=2, a=218)
    for k in range(3):
        line(d, box, [(0.150 + k * 0.030, 0.720 + k * 0.020), (0.240 + k * 0.030, 0.680 + k * 0.020)],
             col=(176, 166, 142), w=1, a=160)
    poly(d, box, [(0.560, 0.790), (0.560, 0.640), (0.680, 0.600), (0.860, 0.606), (0.900, 0.660), (0.900, 0.790)],
         fill=(190, 182, 164), outline=INK2, w=2, a=220)
    poly(d, box, [(0.596, 0.640), (0.660, 0.600), (0.800, 0.606), (0.860, 0.646), (0.800, 0.700),
                  (0.700, 0.700), (0.630, 0.672)], fill=(150, 142, 126), outline=INK2, w=2, a=215)
    ellipse(d, box, 0.730, 0.646, 0.070, 0.022, fill=(120, 114, 102), outline=None, w=0, a=205)


def w_bamboo_chrys(d, box):
    """翠竹对黄花：青竹一丛，黄菊一丛。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    for (x0, top) in ((0.170, 0.360), (0.250, 0.420)):
        line(d, box, [(x0, 0.790), (x0 + 0.014, top)], col=(100, 122, 92), w=5, a=215)
        for j in range(4):
            y = top + 0.060 + j * 0.090
            for s in (-1, 1):
                line(d, box, [(x0 + 0.012, y), (x0 + 0.012 + s * 0.070, y - 0.028)], col=(100, 122, 92), w=2, a=190)
                for t in (0, 1):
                    lens(d, box, x0 + 0.012 + s * (0.028 + 0.026 * t), y - 0.014 - 0.008 * t,
                         -0.5 if s > 0 else math.pi + 0.5, 0.056, 0.018, col=(110, 134, 100), a=200)
    for k in range(3):
        x = 0.640 + k * 0.070
        line(d, box, [(x, 0.788), (x + 0.010, 0.560)], col=(112, 128, 94), w=2, a=200)
        line(d, box, [(x + 0.008, 0.700), (x - 0.050, 0.648)], col=(112, 128, 94), w=2, a=190)
        lens(d, box, x - 0.054, 0.640, 2.6, 0.036, 0.014, col=(126, 142, 104), a=190)
        cx, cy = x + 0.010, 0.552
        for j in range(9):
            a = -math.pi / 2 + (j - 4) * 0.34
            lens(d, box, cx + 0.014 * math.cos(a), cy + 0.014 * math.sin(a), a, 0.040, 0.012,
                 col=(226, 192, 108), a=215)
        ellipse(d, box, cx, cy, 0.013, 0.011, fill=(198, 156, 62), outline=(166, 126, 50), w=1, a=222)


def w_wine_pot_tea_stove(d, box):
    """煮酒对烹茶：炉上一壶，案上一瓯。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.140, 0.780), (0.320, 0.780), (0.310, 0.680), (0.150, 0.680)],
         fill=(176, 160, 138), outline=INK2, w=2, a=218)
    poly(d, box, [(0.200, 0.700), (0.260, 0.700), (0.250, 0.740), (0.210, 0.740)],
         fill=(206, 140, 78), outline=(160, 100, 50), w=1, a=210)
    ellipse(d, box, 0.230, 0.640, 0.056, 0.040, fill=(168, 152, 128), outline=INK2, w=1, a=205)
    for k in range(3):
        line(d, box, jitter([(0.220 + k * 0.020, 0.596), (0.214 + k * 0.020, 0.548), (0.226 + k * 0.020, 0.500)], 0.005, k),
             col=(206, 208, 200), w=1, a=145)
    ellipse(d, box, 0.600, 0.760, 0.080, 0.028, fill=(196, 190, 170), outline=(158, 152, 132), w=1, a=205)
    poly(d, box, [(0.560, 0.700), (0.648, 0.700), (0.636, 0.748), (0.572, 0.748)],
         fill=(226, 230, 216), outline=(140, 150, 130), w=2, a=225)
    ellipse(d, box, 0.604, 0.698, 0.046, 0.014, fill=(178, 194, 168), outline=(140, 150, 130), w=2, a=218)
    poly(d, box, [(0.648, 0.712), (0.686, 0.720), (0.682, 0.728), (0.646, 0.724)],
         fill=(216, 220, 206), outline=(140, 150, 130), w=1, a=215)
    for k in range(2):
        line(d, box, jitter([(0.590 + k * 0.030, 0.686), (0.586 + k * 0.030, 0.644), (0.596 + k * 0.030, 0.606)], 0.005, k),
             col=(204, 210, 202), w=1, a=140)


def w_fish_egret_shore(d, box):
    """鱼游池面水，鹭立岸头沙。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=140)
    poly(d, box, [(0.060, 0.780), (0.400, 0.780), (0.400, 0.720), (0.060, 0.726)],
         fill=(210, 222, 226), outline=(154, 168, 174), w=1, a=205)
    ellipse(d, box, 0.210, 0.700, 0.080, 0.032, fill=(214, 176, 132), outline=(168, 130, 96), w=2, a=222)
    poly(d, box, [(0.132, 0.700), (0.098, 0.674), (0.104, 0.726)], fill=(200, 162, 122), outline=(164, 126, 92), w=2, a=220)
    ellipse(d, box, 0.286, 0.690, 0.014, 0.010, fill=INK, outline=None, w=0, a=225)
    for k in range(3):
        line(d, box, [(0.180 + k * 0.020, 0.676), (0.178 + k * 0.020, 0.724)], col=(176, 138, 104), w=1, a=180)
    for k in range(4):
        line(d, box, [(0.100, 0.766 + k * 0.006), (0.396, 0.764 + k * 0.006)], col=(160, 176, 186), w=1, a=130 - k * 12)
    # 岸沙与鹭
    poly(d, box, [(0.460, 0.780), (0.940, 0.780), (0.940, 0.700), (0.520, 0.690), (0.460, 0.720)],
         fill=(226, 214, 190), outline=None, w=0, a=200)
    for k in range(6):
        ellipse(d, box, 0.560 + k * 0.062, 0.738, 0.012, 0.006, fill=(206, 192, 166), outline=None, w=0, a=170)
    poly(d, box, [(0.660, 0.620), (0.706, 0.586), (0.760, 0.594), (0.784, 0.622), (0.720, 0.646), (0.672, 0.642)],
         fill=(250, 248, 242), outline=INK2, w=2, a=232)
    line(d, box, [(0.760, 0.588), (0.786, 0.510), (0.800, 0.492)], col=INK2, w=3, a=215)
    ellipse(d, box, 0.806, 0.486, 0.019, 0.012, fill=(250, 248, 242), outline=INK2, w=2, a=230)
    line(d, box, [(0.824, 0.486), (0.858, 0.478)], col=(196, 158, 92), w=2, a=210)
    for x in (0.700, 0.744):
        line(d, box, [(x, 0.646), (x + 0.002, 0.734)], col=(170, 152, 122), w=2, a=205)


def w_sorghum_melon(d, box):
    """百亩风翻陶令秫，一畦雨熟邵平瓜。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=140)
    for row in range(2):
        for k in range(7):
            x = 0.110 + k * 0.040 + row * 0.020
            y = 0.740 - row * 0.046
            line(d, box, [(x, 0.780 - row * 0.020), (x + 0.016, y - 0.130 + row * 0.020)], col=(120, 132, 94), w=2, a=195)
            ellipse(d, box, x + 0.016, y - 0.136 + row * 0.020, 0.024, 0.016, fill=(190, 152, 108),
                    outline=(150, 116, 80), w=1, a=214)
            for j in range(3):
                line(d, box, [(x + 0.002, y - 0.060 + j * 0.010), (x + 0.040, y - 0.096 + j * 0.014)],
                     col=(140, 150, 106), w=1, a=180)
    for k in range(4):
        line(d, box, [(0.060, 0.530 + k * 0.020), (0.400, 0.514 + k * 0.020)], col=(196, 200, 196), w=1, a=155)
    for k in range(3):
        line(d, box, [(0.060, 0.600 + k * 0.030), (0.320, 0.588 + k * 0.030)], col=(196, 200, 196), w=1, a=145)
    # 瓜畦
    for k in range(4):
        line(d, box, [(0.470, 0.700 + k * 0.026), (0.940, 0.694 + k * 0.026)], col=(160, 150, 126), w=1, a=170)
    for k in range(2):
        cx = 0.600 + k * 0.260
        ellipse(d, box, cx, 0.720, 0.080, 0.062, fill=(150, 174, 118), outline=(108, 132, 88), w=2, a=225)
        for j in range(3):
            line(d, box, [(cx - 0.060, 0.700 + j * 0.016), (cx + 0.060, 0.706 + j * 0.016)], col=(108, 132, 88), w=1, a=165)
        line(d, box, [(cx, 0.658), (cx + 0.006, 0.640)], col=(120, 144, 96), w=2, a=200)
        lens(d, box, cx + 0.020, 0.634, -0.6, 0.056, 0.022, col=(120, 144, 96), a=195)
    for k in range(3):
        ellipse(d, box, 0.520 + k * 0.140, 0.676, 0.010, 0.008, fill=(196, 212, 216), outline=None, w=0, a=175)


def w_bamboo_leaf_cup(d, box):
    """闲捧竹根，饮李白一壶之酒；偶擎桐叶，啜卢仝七碗之茶。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=140)
    poly(d, box, [(0.140, 0.640), (0.320, 0.640), (0.300, 0.750), (0.166, 0.750)],
         fill=(198, 178, 138), outline=(150, 132, 96), w=2, a=222)
    ellipse(d, box, 0.232, 0.638, 0.092, 0.026, fill=(178, 154, 112), outline=(142, 122, 88), w=2, a=215)
    for k in range(4):
        line(d, box, [(0.160 + k * 0.044, 0.646), (0.166 + k * 0.044, 0.748)], col=(160, 140, 100), w=1, a=180)
    for k in range(3):
        line(d, box, jitter([(0.200 + k * 0.028, 0.620), (0.192 + k * 0.028, 0.560), (0.206 + k * 0.028, 0.508)], 0.005, k),
             col=(200, 200, 192), w=1, a=145)
    # 桐叶为盏
    poly(d, box, [(0.560, 0.640), (0.640, 0.580), (0.760, 0.606), (0.740, 0.700), (0.620, 0.716), (0.566, 0.680)],
         fill=(150, 170, 118), outline=(110, 132, 88), w=2, a=222)
    for j in range(4):
        line(d, box, [(0.640, 0.586), (0.580 + j * 0.046, 0.690)], col=(112, 134, 90), w=1, a=170)
    ellipse(d, box, 0.650, 0.606, 0.026, 0.010, fill=(186, 198, 166), outline=(120, 140, 96), w=1, a=210)
    for k in range(2):
        line(d, box, jitter([(0.622 + k * 0.026, 0.570), (0.616 + k * 0.026, 0.530)], 0.004, k),
             col=(200, 206, 198), w=1, a=135)


def w_sunset_cloud(d, box):
    """落日对流霞：日将落，霞正流。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.060, 0.790), (0.240, 0.600), (0.420, 0.790)], fill=(206, 200, 186), outline=INK2, w=1, a=210)
    ellipse(d, box, 0.300, 0.596, 0.070, 0.070, fill=(232, 176, 122), outline=(200, 144, 100), w=2, a=215)
    for k in range(6):
        ang = -1.0 + k * 0.36
        line(d, box, [(0.300 + 0.078 * math.cos(ang), 0.596 + 0.078 * math.sin(ang)),
                      (0.300 + 0.116 * math.cos(ang), 0.596 + 0.116 * math.sin(ang))],
             col=(220, 164, 116), w=1, a=165)
    for k in range(3):
        line(d, box, [(0.100, 0.700 + k * 0.020), (0.430, 0.700 + k * 0.020)], col=(150, 164, 172), w=1, a=135 - k * 10)
    # 流霞：横陈数条
    for k, (y0, ln, a) in enumerate(((0.400, 0.420, 218), (0.470, 0.360, 205), (0.540, 0.300, 195))):
        pts = [(0.560 + j * ln / 10.0, y0 + 0.010 * math.sin(j * 0.7)) for j in range(11)]
        line(d, box, pts, col=(222, 172, 162), w=5, a=a)
        line(d, box, [(0.560 + j * ln / 10.0, y0 + 0.020 + 0.012 * math.sin(j * 0.7)) for j in range(11)],
             col=(236, 200, 186), w=3, a=a - 40)

def w_cypress_pine_flower(d, box):
    """柏叶对松花：柏枝扁叶，松花成穗。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    line(d, box, [(0.120, 0.740), (0.360, 0.560), (0.440, 0.520)], col=(122, 104, 78), w=3, a=205)
    for k in range(3):
        bx = 0.200 + k * 0.090
        by = 0.694 - k * 0.048
        for s in (-1, 1):
            poly(d, box, [(bx, by), (bx + s * 0.052, by - 0.030), (bx + s * 0.046, by - 0.058),
                          (bx + s * 0.008, by - 0.026)], fill=(84, 110, 84), outline=(66, 90, 68), w=1, a=210)
            poly(d, box, [(bx + s * 0.010, by - 0.030), (bx + s * 0.058, by - 0.070), (bx + s * 0.050, by - 0.096),
                          (bx + s * 0.014, by - 0.056)], fill=(92, 118, 90), outline=(70, 94, 72), w=1, a=205)
    # 松花：一枝上五穗（雄花穗）
    line(d, box, [(0.620, 0.720), (0.740, 0.500), (0.860, 0.420)], col=(122, 104, 78), w=3, a=205)
    for k in range(5):
        cx, cy = 0.664 + k * 0.042, 0.660 - k * 0.058
        poly(d, box, [(cx - 0.016, cy), (cx, cy - 0.062), (cx + 0.016, cy)],
             fill=(216, 188, 134), outline=(172, 148, 102), w=1, a=220)
        for j in range(4):
            line(d, box, [(cx - 0.012, cy - 0.012 - j * 0.014), (cx + 0.012, cy - 0.014 - j * 0.014)],
                 col=(178, 152, 108), w=1, a=172)
    for k in range(3):
        ellipse(d, box, 0.856, 0.418 - k * 0.012, 0.012, 0.007, fill=(204, 176, 124), outline=None, w=0, a=192)



def w_courier_boat(d, box):
    """驰驿骑，泛仙槎：驿马疾驰，木筏浮江。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=140)
    # 马：身、颈、头、四腿、尾
    poly(d, box, [(0.130, 0.660), (0.300, 0.640), (0.360, 0.656), (0.376, 0.690), (0.290, 0.712), (0.146, 0.700)],
         fill=(196, 168, 128), outline=INK, w=2, a=232)
    poly(d, box, [(0.352, 0.652), (0.396, 0.566), (0.416, 0.568), (0.372, 0.670)],
         fill=(196, 168, 128), outline=INK, w=2, a=230)
    poly(d, box, [(0.404, 0.570), (0.440, 0.548), (0.446, 0.566), (0.412, 0.584)],
         fill=(200, 172, 132), outline=INK, w=2, a=230)
    poly(d, box, [(0.410, 0.548), (0.420, 0.516), (0.428, 0.520), (0.420, 0.552)],
         fill=(188, 160, 120), outline=INK, w=1, a=222)
    line(d, box, [(0.396, 0.566), (0.380, 0.510)], col=(120, 96, 70), w=2, a=205)
    for (x, y0) in ((0.164, 0.706), (0.248, 0.708), (0.300, 0.700), (0.352, 0.688)):
        line(d, box, [(x, y0), (x + 0.004, 0.780)], col=(150, 128, 96), w=3, a=212)
        line(d, box, [(x + 0.004, 0.780), (x + 0.012, 0.784)], col=(120, 100, 74), w=2, a=205)
    line(d, box, [(0.130, 0.666), (0.100, 0.700), (0.092, 0.742)], col=(160, 136, 104), w=3, a=205)
    # 骑者
    figure(d, box, 0.252, 0.560, 0.62, robe=WASH["rose"], hat=False)
    ellipse(d, box, 0.252, 0.512, 0.014, 0.008, fill=(212, 184, 140), outline=(170, 146, 108), w=1, a=220)
    for k in range(3):
        line(d, box, [(0.070, 0.784 + k * 0.006), (0.470, 0.782 + k * 0.006)], col=(198, 192, 174), w=1, a=140 - k * 10)
    for k in range(4):
        line(d, box, [(0.480, 0.700 + k * 0.016), (0.520, 0.688 + k * 0.016)], col=(200, 204, 198), w=1, a=152)
    # 仙槎：木排数根，上有篷
    for k in range(4):
        y = 0.762 + k * 0.010
        poly(d, box, [(0.580, y), (0.900, y - 0.004), (0.900, y + 0.010), (0.580, y + 0.014)],
             fill=(200, 174, 134), outline=(154, 128, 94), w=1, a=218)
    for k in range(4):
        x = 0.640 + k * 0.070
        poly(d, box, [(x, 0.560), (x + 0.056, 0.560), (x + 0.048, 0.690), (x + 0.008, 0.690)],
             fill=(230, 218, 194), outline=(174, 158, 130), w=2, a=220)
    line(d, box, [(0.624, 0.562), (0.888, 0.556)], col=(160, 146, 118), w=3, a=212)
    poly(d, box, [(0.616, 0.560), (0.896, 0.552), (0.756, 0.512)], fill=(168, 148, 116), outline=INK2, w=2, a=218)
    for k in range(3):
        line(d, box, [(0.560, 0.790 + k * 0.006), (0.920, 0.788 + k * 0.006)], col=(160, 174, 184), w=1, a=130 - k * 10)



def w_jade_cinnabar(d, box):
    """碧玉对丹砂：一块青玉璧，一碟朱砂。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    ellipse(d, box, 0.240, 0.640, 0.110, 0.096, fill=(150, 190, 168), outline=(100, 140, 120), w=3, a=228)
    ellipse(d, box, 0.240, 0.640, 0.034, 0.030, fill=(249, 246, 236), outline=(120, 156, 136), w=2, a=225)
    for k in range(3):
        ellipse(d, box, 0.240, 0.640, 0.114 + k * 0.010, 0.100 + k * 0.010, fill=None,
                outline=(112, 156, 132), w=1, a=110 - k * 25)
    for k in range(4):
        line(d, box, [(0.170 + k * 0.030, 0.596), (0.196 + k * 0.030, 0.632)], col=(120, 164, 140), w=1, a=170)
    # 丹砂
    poly(d, box, [(0.560, 0.760), (0.880, 0.760), (0.856, 0.712), (0.584, 0.712)],
         fill=(226, 220, 204), outline=(170, 160, 140), w=2, a=218)
    for k in range(5):
        ellipse(d, box, 0.610 + k * 0.056, 0.716 + 0.004 * (k % 2), 0.026, 0.014,
                fill=(180, 74, 62), outline=(146, 56, 46), w=1, a=222)
    for k in range(3):
        ellipse(d, box, 0.640 + k * 0.070, 0.700, 0.014, 0.008, fill=(196, 96, 80), outline=None, w=0, a=210)
    poly(d, box, [(0.700, 0.660), (0.760, 0.612), (0.790, 0.640), (0.730, 0.690)],
         fill=(176, 70, 60), outline=(140, 52, 44), w=2, a=220)

def w_bridge_shoot_melon(d, box):
    """设桥偏送笋，开道竟还瓜。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    for k in range(3):
        line(d, box, [(0.120 + k * 0.026, 0.790), (0.120 + k * 0.026, 0.640)], col=(152, 134, 106), w=2, a=192)
    poly(d, box, [(0.070, 0.640), (0.330, 0.640), (0.318, 0.618), (0.082, 0.618)],
         fill=(198, 178, 144), outline=(154, 132, 102), w=2, a=216)
    line(d, box, [(0.052, 0.618), (0.348, 0.618)], col=(152, 132, 102), w=3, a=208)
    line(d, box, [(0.052, 0.618), (0.070, 0.600)], col=(152, 132, 102), w=2, a=200)
    line(d, box, [(0.348, 0.618), (0.330, 0.600)], col=(152, 132, 102), w=2, a=200)
    # 竹篮三笋
    poly(d, box, [(0.150, 0.618), (0.280, 0.618), (0.264, 0.534), (0.166, 0.534)],
         fill=(214, 196, 160), outline=(164, 146, 114), w=2, a=220)
    for k in range(4):
        line(d, box, [(0.160 + k * 0.030, 0.536), (0.156 + k * 0.030, 0.614)], col=(176, 158, 126), w=1, a=185)
    for k in range(3):
        sx = 0.180 + k * 0.034
        poly(d, box, [(sx, 0.520), (sx + 0.014, 0.520), (sx + 0.010, 0.430), (sx + 0.004, 0.410)],
             fill=(206, 190, 142), outline=(166, 150, 106), w=1, a=222)
        for j in range(3):
            line(d, box, [(sx + 0.002, 0.480 + j * 0.018), (sx + 0.016, 0.484 + j * 0.018)],
                 col=(166, 150, 106), w=1, a=175)
    # 路上还瓜
    for k in range(4):
        line(d, box, [(0.620, 0.780 + k * 0.006), (0.920, 0.780 + k * 0.006)], col=(192, 188, 170), w=1, a=135 - k * 10)
    ellipse(d, box, 0.770, 0.706, 0.072, 0.054, fill=(152, 176, 120), outline=(110, 134, 90), w=2, a=226)
    for j in range(3):
        line(d, box, [(0.706, 0.696 + j * 0.014), (0.834, 0.700 + j * 0.014)], col=(110, 134, 90), w=1, a=168)
    line(d, box, [(0.770, 0.652), (0.776, 0.630)], col=(122, 146, 98), w=2, a=200)
    lens(d, box, 0.796, 0.624, -0.65, 0.052, 0.020, col=(122, 146, 98), a=198)


def w_book_case_stove(d, box):
    """书箧琴囊，乃士流活计；药炉茶鼎，实闲客生涯。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.120, 0.780), (0.370, 0.780), (0.370, 0.640), (0.120, 0.640)],
         fill=(200, 178, 138), outline=(156, 132, 98), w=2, a=222)
    line(d, box, [(0.120, 0.700), (0.370, 0.700)], col=(150, 128, 96), w=2, a=200)
    line(d, box, [(0.244, 0.640), (0.244, 0.700)], col=(150, 128, 96), w=2, a=195)
    for k in range(2):
        poly(d, box, [(0.150 + k * 0.130, 0.760), (0.230 + k * 0.130, 0.760), (0.230 + k * 0.130, 0.712), (0.150 + k * 0.130, 0.712)],
             fill=(230, 220, 196), outline=(176, 164, 138), w=1, a=215)
    ellipse(d, box, 0.400, 0.700, 0.040, 0.030, fill=(196, 172, 130), outline=(156, 132, 98), w=2, a=218)
    line(d, box, [(0.400, 0.730), (0.420, 0.790)], col=(156, 132, 98), w=3, a=205)
    ellipse(d, box, 0.430, 0.780, 0.086, 0.030, fill=(206, 172, 130), outline=(160, 128, 94), w=2, a=222)
    for k in range(3):
        line(d, box, [(0.360, 0.700), (0.430, 0.660 - k * 0.012)], col=(150, 126, 94), w=1, a=180)
    # 茶鼎
    poly(d, box, [(0.600, 0.760), (0.760, 0.760), (0.740, 0.660), (0.620, 0.660)],
         fill=(172, 180, 168), outline=INK2, w=2, a=222)
    ellipse(d, box, 0.680, 0.658, 0.070, 0.020, fill=(150, 158, 146), outline=INK2, w=1, a=212)
    for (sx, sy) in ((0.640, 0.760), (0.720, 0.760)):
        line(d, box, [(sx, 0.760), (sx - 0.010, 0.790)], col=INK2, w=2, a=200)
    for k in range(3):
        line(d, box, jitter([(0.650 + k * 0.024, 0.640), (0.644 + k * 0.024, 0.590), (0.656 + k * 0.024, 0.540)], 0.005, k),
             col=(204, 210, 202), w=1, a=140)
    poly(d, box, [(0.820, 0.700), (0.910, 0.700), (0.900, 0.740), (0.832, 0.740)],
         fill=(206, 168, 120), outline=(160, 124, 86), w=2, a=218)
    line(d, box, [(0.910, 0.712), (0.936, 0.720)], col=(160, 124, 86), w=2, a=200)

def w_high_low(d, box):
    """高对下：峰在上，水在下。"""
    line(d, box, [(0.06, 0.820), (0.94, 0.820)], col=INK2, w=1, a=140)
    poly(d, box, [(0.060, 0.800), (0.150, 0.560), (0.210, 0.620), (0.290, 0.360), (0.360, 0.640),
                  (0.410, 0.600), (0.460, 0.800)], fill=(180, 190, 172), outline=INK, w=2, a=205)
    poly(d, box, [(0.290, 0.360), (0.360, 0.640), (0.330, 0.640), (0.284, 0.470)],
         fill=(196, 204, 188), outline=None, w=0, a=180)
    for k in range(3):
        line(d, box, [(0.150 + k * 0.026, 0.660 + k * 0.040), (0.196 + k * 0.026, 0.620 + k * 0.040)],
             col=INK2, w=1, a=115)
    for k in range(3):
        line(d, box, [(0.060, 0.800 + k * 0.012), (0.460, 0.798 + k * 0.012)], col=(158, 172, 182), w=1, a=130 - k * 10)
    poly(d, box, [(0.560, 0.820), (0.940, 0.820), (0.940, 0.740), (0.820, 0.756), (0.700, 0.742), (0.560, 0.760)],
         fill=(214, 224, 226), outline=(160, 174, 180), w=1, a=210)
    poly(d, box, [(0.580, 0.812), (0.900, 0.812), (0.880, 0.788), (0.600, 0.788)],
         fill=(198, 212, 218), outline=None, w=0, a=200)
    line(d, box, [(0.760, 0.742), (0.760, 0.660)], col=(130, 112, 84), w=2, a=200)
    lens(d, box, 0.782, 0.648, -0.5, 0.050, 0.018, col=(120, 142, 100), a=195)


def w_willow_bloom(d, box):
    """柳影对花香：柳垂影，花送香。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    line(d, box, [(0.180, 0.796), (0.176, 0.470), (0.230, 0.400)], col=(122, 104, 78), w=4, a=212)
    line(d, box, [(0.178, 0.520), (0.100, 0.470)], col=(122, 104, 78), w=2, a=196)
    for k in range(6):
        x0 = 0.120 + k * 0.036
        y0 = 0.462 + 0.014 * (k % 2)
        pts = [(x0, y0), (x0 + 0.006, y0 + 0.090), (x0 - 0.004, y0 + 0.180), (x0 + 0.002, y0 + 0.250)]
        line(d, box, pts, col=(126, 148, 112), w=1, a=190)
        for j in range(3):
            lens(d, box, pts[1][0] + 0.014, pts[1][1] + j * 0.060 - 0.020, 0.9, 0.036, 0.011, col=(134, 156, 116), a=185)
    line(d, box, [(0.620, 0.796), (0.618, 0.560), (0.660, 0.500)], col=(128, 110, 82), w=3, a=208)
    line(d, box, [(0.620, 0.640), (0.700, 0.590)], col=(128, 110, 82), w=2, a=196)
    line(d, box, [(0.622, 0.590), (0.560, 0.548)], col=(128, 110, 82), w=2, a=196)
    for (cx, cy) in ((0.700, 0.586), (0.640, 0.516), (0.560, 0.544), (0.760, 0.560), (0.600, 0.560)):
        bloom5(d, box, cx, cy, 0.020, petal=(238, 212, 204), core=(182, 118, 104))
    for k in range(3):
        line(d, box, jitter([(0.660 + k * 0.030, 0.560), (0.680 + k * 0.032, 0.520), (0.700 + k * 0.030, 0.470)], 0.006, k),
             col=(206, 190, 180), w=1, a=140)


def w_dawn_dusk(d, box):
    """晚眺对晨妆：向西远望，对镜梳头。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    sun(d, box, hour="set")
    poly(d, box, [(0.060, 0.800), (0.180, 0.680), (0.320, 0.800)], fill=(212, 206, 192), outline=None, w=0, a=190)
    figure(d, box, 0.300, 0.660, 0.64, robe=WASH["indigo"], hat=False)
    line(d, box, [(0.286, 0.600), (0.210, 0.596)], col=INK2, w=2, a=200)
    for k in range(3):
        line(d, box, [(0.070, 0.796 + k * 0.010), (0.420, 0.794 + k * 0.010)], col=(160, 174, 182), w=1, a=125 - k * 10)
    ellipse(d, box, 0.780, 0.560, 0.070, 0.070, fill=(226, 232, 232), outline=(150, 162, 168), w=2, a=218)
    line(d, box, [(0.780, 0.630), (0.780, 0.760)], col=(150, 132, 104), w=2, a=200)
    ellipse(d, box, 0.780, 0.770, 0.062, 0.016, fill=(196, 178, 146), outline=(152, 134, 104), w=1, a=205)
    ellipse(d, box, 0.780, 0.548, 0.026, 0.024, fill=(238, 226, 210), outline=(158, 148, 132), w=1, a=210)
    figure(d, box, 0.640, 0.700, 0.66, robe=WASH["rose"], hat=False)
    line(d, box, [(0.664, 0.640), (0.716, 0.600)], col=(120, 100, 74), w=2, a=205)
    line(d, box, [(0.716, 0.600), (0.736, 0.566)], col=(120, 100, 74), w=2, a=200)
    for k in range(4):
        line(d, box, [(0.720 + k * 0.004, 0.596), (0.742 + k * 0.006, 0.556)], col=(150, 132, 104), w=1, a=190)


def w_snow_frost_hair(d, box):
    """寒集谢庄衣上雪，秋添潘岳鬓边霜。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    figure(d, box, 0.210, 0.660, 0.74, robe=WASH["indigo"], hat=True)
    for k in range(4):
        ellipse(d, box, 0.176 + k * 0.024, 0.588 - k * 0.004, 0.016, 0.009,
                fill=(250, 250, 246), outline=(196, 202, 204), w=1, a=225)
    for k in range(3):
        ellipse(d, box, 0.196 + k * 0.020, 0.620, 0.013, 0.007, fill=(250, 250, 246), outline=None, w=0, a=215)
    for k in range(6):
        ellipse(d, box, 0.110 + (k * 0.041) % 0.140, 0.500 + (k % 3) * 0.048, 0.007, 0.005,
                fill=(252, 252, 248), outline=(200, 206, 206), w=1, a=200)
    for k in range(4):
        line(d, box, [(0.150 + k * 0.028, 0.560 - k * 0.006), (0.156 + k * 0.028, 0.520 - k * 0.006)],
             col=(206, 210, 212), w=1, a=160)
    figure(d, box, 0.680, 0.660, 0.74, robe=WASH["clay"], hat=True)
    for s2 in (-1, 1):
        line(d, box, [(0.680 + s2 * 0.026, 0.640), (0.680 + s2 * 0.030, 0.586)], col=(250, 250, 246), w=2, a=222)
        line(d, box, [(0.680 + s2 * 0.030, 0.600), (0.680 + s2 * 0.034, 0.566)], col=(248, 248, 244), w=1, a=205)
    for k in range(3):
        line(d, box, [(0.660 + k * 0.014, 0.652), (0.656 + k * 0.014, 0.606)], col=(244, 244, 238), w=1, a=200)
    for k in range(3):
        line(d, box, [(0.560, 0.740 + k * 0.012), (0.700, 0.738 + k * 0.012)], col=(194, 188, 174), w=1, a=130 - k * 10)


def w_herb_bath(d, box):
    """人浴兰汤：端午浴兰。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    poly(d, box, [(0.180, 0.660), (0.560, 0.660), (0.520, 0.780), (0.220, 0.780)],
         fill=(196, 206, 202), outline=(132, 148, 144), w=2, a=222)
    ellipse(d, box, 0.370, 0.658, 0.190, 0.030, fill=(178, 198, 196), outline=(132, 148, 144), w=2, a=215)
    for k in range(8):
        ang = 0.3 + k * 0.42
        lens(d, box, 0.370 + 0.150 * math.cos(ang), 0.648 + 0.020 * math.sin(ang), ang + math.pi / 2,
             0.070, 0.022, col=(108, 140, 106), a=205)
    for k in range(3):
        line(d, box, jitter([(0.300 + k * 0.060, 0.640), (0.292 + k * 0.060, 0.590), (0.306 + k * 0.060, 0.540)], 0.006, k),
             col=(206, 212, 206), w=1, a=150)
    poly(d, box, [(0.180, 0.700), (0.120, 0.700), (0.120, 0.740), (0.180, 0.740)],
         fill=(186, 176, 152), outline=(146, 136, 112), w=1, a=205)
    poly(d, box, [(0.560, 0.700), (0.612, 0.704), (0.610, 0.744), (0.560, 0.740)],
         fill=(186, 176, 152), outline=(146, 136, 112), w=1, a=205)
    for k in range(3):
        ellipse(d, box, 0.700 + k * 0.050, 0.760, 0.014, 0.008, fill=(140, 150, 130), outline=None, w=0, a=185)


def w_chrys_wine(d, box):
    """客斟菊酒：重阳对菊。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    poly(d, box, [(0.180, 0.680), (0.360, 0.680), (0.340, 0.780), (0.200, 0.780)],
         fill=(198, 178, 138), outline=(150, 132, 96), w=2, a=222)
    ellipse(d, box, 0.270, 0.678, 0.092, 0.024, fill=(178, 154, 112), outline=(142, 122, 88), w=2, a=212)
    poly(d, box, [(0.348, 0.712), (0.404, 0.690), (0.406, 0.706), (0.346, 0.740)],
         fill=(190, 168, 128), outline=(148, 128, 96), w=1, a=212)
    line(d, box, [(0.600, 0.796), (0.596, 0.560), (0.640, 0.500)], col=(112, 130, 96), w=2, a=205)
    line(d, box, [(0.600, 0.690), (0.660, 0.636)], col=(112, 130, 96), w=2, a=195)
    for (cx, cy) in ((0.640, 0.496), (0.664, 0.626), (0.700, 0.660), (0.600, 0.640)):
        for j in range(8):
            a = -math.pi / 2 + (j - 3.5) * 0.36
            lens(d, box, cx + 0.014 * math.cos(a), cy + 0.014 * math.sin(a), a, 0.038, 0.012,
                 col=(226, 192, 106), a=210)
        ellipse(d, box, cx, cy, 0.012, 0.010, fill=(198, 156, 62), outline=(164, 124, 50), w=1, a=218)
    ellipse(d, box, 0.470, 0.752, 0.044, 0.014, fill=(224, 226, 212), outline=(150, 156, 138), w=1, a=205)
    poly(d, box, [(0.446, 0.716), (0.496, 0.716), (0.490, 0.748), (0.452, 0.748)],
         fill=(234, 236, 224), outline=(150, 156, 138), w=2, a=218)
    ellipse(d, box, 0.470, 0.714, 0.026, 0.008, fill=(206, 168, 120), outline=None, w=0, a=200)


def w_four_kings(d, box):
    """尧对舜，禹对汤：四冕并列。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    for k in range(4):
        cx = 0.160 + k * 0.220
        line(d, box, [(cx, 0.790), (cx, 0.640)], col=(150, 132, 102), w=2, a=198)
        line(d, box, [(cx - 0.060, 0.790), (cx + 0.060, 0.790)], col=(150, 132, 102), w=2, a=195)
        poly(d, box, [(cx - 0.070, 0.640), (cx + 0.070, 0.640), (cx + 0.056, 0.600), (cx - 0.056, 0.600)],
             fill=(72, 62, 54), outline=(44, 38, 32), w=2, a=228)
        poly(d, box, [(cx - 0.062, 0.600), (cx + 0.062, 0.596), (cx + 0.110, 0.566), (cx + 0.104, 0.552),
                      (cx - 0.056, 0.576), (cx - 0.108, 0.552), (cx - 0.100, 0.566)],
             fill=(84, 74, 62), outline=(48, 42, 34), w=2, a=224)
        for j in range(3):
            ellipse(d, box, cx - 0.030 + j * 0.030, 0.548, 0.005, 0.005, fill=(206, 176, 116), outline=None, w=0, a=200)


def w_odd_blooms(d, box):
    """奇花对异卉。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    stems = [(0.180, 0.400), (0.330, 0.470), (0.470, 0.380), (0.620, 0.450), (0.760, 0.400)]
    for (x, top) in stems:
        line(d, box, [(x, 0.796), (x + 0.014, top + 0.060)], col=(112, 132, 96), w=2, a=200)
        lens(d, box, x + 0.040, 0.690, -0.5, 0.058, 0.018, col=(122, 142, 104), a=190)
        lens(d, box, x - 0.020, 0.630, 2.4, 0.052, 0.016, col=(130, 150, 108), a=186)
    for k in range(5):
        cx, cy = stems[k][0] + 0.014, stems[k][1]
        r = 0.026 + 0.010 * (k % 3)
        col = [(232, 190, 190), (236, 214, 160), (198, 200, 224), (232, 176, 148), (236, 226, 186)][k]
        for j in range(6):
            a = j * math.pi / 3
            lens(d, box, cx + r * 0.4 * math.cos(a), cy + r * 0.4 * math.sin(a), a, r, r * 0.40, col=col, a=215)
        ellipse(d, box, cx, cy, 0.008, 0.007, fill=(176, 130, 76), outline=None, w=0, a=215)

def w_cross_hands(d, box):
    """八叉手：两手十指相叉。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    for s in (-1, 1):
        poly(d, box, [(0.500 + s * 0.008, 0.800), (0.500 + s * 0.030, 0.700),
                      (0.500 + s * 0.026, 0.660), (0.500 - s * 0.010, 0.664),
                      (0.500 - s * 0.008, 0.760)], fill=(234, 216, 196), outline=(184, 162, 138), w=2, a=228)
    poly(d, box, [(0.462, 0.668), (0.538, 0.668), (0.534, 0.628), (0.466, 0.628)],
         fill=(236, 218, 198), outline=(184, 162, 138), w=2, a=228)
    for s in (-1, 1):
        for j in range(4):
            x0 = 0.500 + s * (0.006 + j * 0.028)
            line(d, box, [(x0, 0.632), (x0 + s * 0.010, 0.578 - j * 0.004)], col=(214, 192, 170), w=3, a=218)
            ellipse(d, box, x0 + s * 0.010, 0.574 - j * 0.004, 0.007, 0.008,
                    fill=(238, 220, 200), outline=(186, 164, 140), w=1, a=222)
    line(d, box, [(0.500, 0.628), (0.500, 0.600)], col=(200, 178, 154), w=2, a=200)
    for k in range(4):
        line(d, box, [(0.560 + k * 0.030, 0.556), (0.578 + k * 0.030, 0.520)], col=(206, 196, 176), w=1, a=150)



def w_willow_chrys_path(d, box):
    """一堤杨柳绿，三径菊花黄。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    poly(d, box, [(0.060, 0.800), (0.440, 0.800), (0.440, 0.720), (0.060, 0.700)],
         fill=(204, 208, 190), outline=(158, 164, 146), w=1, a=205)
    for k in range(3):
        x = 0.150 + k * 0.110
        line(d, box, [(x, 0.716), (x + 0.014, 0.492)], col=(122, 104, 78), w=3, a=210)
        for j in range(4):
            line(d, box, [(x + 0.012, 0.500 + j * 0.020), (x + 0.012 + (0.030 + j * 0.014), 0.470 + j * 0.026)],
                 col=(126, 148, 112), w=1, a=185)
            line(d, box, [(x + 0.012, 0.500 + j * 0.020), (x + 0.012 - (0.030 + j * 0.014), 0.470 + j * 0.026)],
                 col=(126, 148, 112), w=1, a=185)
        for j in range(5):
            lens(d, box, x + 0.010, 0.520 + j * 0.040, 1.5, 0.054, 0.016, col=(138, 158, 118), a=190)
    for k in range(3):
        line(d, box, [(0.500 + k * 0.006, 0.800), (0.480 + k * 0.020, 0.740), (0.470 + k * 0.030, 0.680)],
             col=(170, 156, 130), w=1, a=185)
    for k in range(4):
        cx = 0.560 + k * 0.090
        cy = 0.720 + (k % 2) * 0.030
        line(d, box, [(cx, cy + 0.070), (cx + 0.006, cy)], col=(112, 130, 96), w=2, a=198)
        for j in range(8):
            a = -math.pi / 2 + (j - 3.5) * 0.36
            lens(d, box, cx + 0.012 * math.cos(a), cy + 0.012 * math.sin(a), a, 0.036, 0.012,
                 col=(224, 190, 104), a=212)
        ellipse(d, box, cx, cy, 0.011, 0.010, fill=(196, 154, 60), outline=(162, 122, 48), w=1, a=218)

def w_drum_soldiers(d, box):
    """闻鼓塞兵方战斗。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    poly(d, box, [(0.060, 0.800), (0.940, 0.800), (0.940, 0.744), (0.060, 0.744)],
         fill=(216, 210, 192), outline=(154, 148, 130), w=1, a=205)
    for k in range(4):
        x = 0.160 + k * 0.100
        line(d, box, [(x, 0.744), (x + 0.010, 0.560)], col=(132, 116, 94), w=2, a=205)
        poly(d, box, [(x + 0.010, 0.560), (x + 0.020, 0.516), (x + 0.002, 0.524)],
             fill=(182, 186, 184), outline=(126, 132, 132), w=1, a=222)
        line(d, box, [(x + 0.010, 0.610), (x + 0.028, 0.596)], col=(156, 154, 150), w=1, a=190)
    ellipse(d, box, 0.640, 0.660, 0.088, 0.070, fill=(176, 84, 66), outline=(122, 54, 42), w=2, a=228)
    ellipse(d, box, 0.640, 0.660, 0.044, 0.034, fill=(196, 158, 118), outline=(140, 108, 76), w=1, a=220)
    for k in range(3):
        line(d, box, [(0.600, 0.744), (0.600 + k * 0.022, 0.760)], col=(120, 100, 74), w=2, a=195)
    figure(d, box, 0.760, 0.640, 0.68, robe=WASH["indigo"], hat=True)
    line(d, box, [(0.738, 0.600), (0.690, 0.640)], col=(150, 128, 96), w=3, a=210)
    for k in range(3):
        line(d, box, [(0.800, 0.680 + k * 0.016), (0.880, 0.660 + k * 0.016)], col=(206, 200, 186), w=1, a=140 - k * 12)
    line(d, box, [(0.470, 0.740), (0.470, 0.560)], col=(120, 102, 76), w=2, a=200)
    poly(d, box, [(0.470, 0.560), (0.560, 0.540), (0.556, 0.564), (0.472, 0.584)],
         fill=(178, 76, 62), outline=(130, 52, 42), w=1, a=218)


def w_bell_maid(d, box):
    """听钟宫女正梳妆。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    line(d, box, [(0.090, 0.240), (0.390, 0.240)], col=(122, 104, 78), w=4, a=215)
    line(d, box, [(0.240, 0.240), (0.240, 0.286)], col=(122, 104, 78), w=2, a=205)
    poly(d, box, [(0.240, 0.290), (0.160, 0.520), (0.190, 0.560), (0.290, 0.560), (0.320, 0.520)],
         fill=(164, 176, 174), outline=(106, 118, 116), w=2, a=228)
    poly(d, box, [(0.190, 0.560), (0.290, 0.560), (0.286, 0.586), (0.194, 0.586)],
         fill=(150, 164, 162), outline=(104, 116, 114), w=2, a=218)
    line(d, box, [(0.240, 0.586), (0.240, 0.616)], col=(106, 118, 116), w=2, a=205)
    ellipse(d, box, 0.240, 0.622, 0.010, 0.010, fill=(96, 92, 84), outline=None, w=0, a=225)
    for k in range(3):
        arc_r = 0.070 + k * 0.026
        d.arc([P(box, 0.240 - arc_r, 0.600)[0], P(box, 0.240 - arc_r, 0.600)[1],
               P(box, 0.240 + arc_r, 0.600)[0], P(box, 0.240 + arc_r, 0.600)[1]], 200, 340,
              fill=(196, 202, 200, 150), width=2)
    ellipse(d, box, 0.700, 0.500, 0.056, 0.056, fill=(230, 232, 228), outline=(150, 158, 156), w=2, a=222)
    ellipse(d, box, 0.700, 0.500, 0.020, 0.018, fill=(214, 220, 216), outline=None, w=0, a=205)
    line(d, box, [(0.700, 0.556), (0.700, 0.700)], col=(146, 128, 100), w=2, a=205)
    ellipse(d, box, 0.700, 0.708, 0.048, 0.012, fill=(198, 180, 148), outline=(152, 134, 104), w=1, a=205)
    figure(d, box, 0.630, 0.730, 0.62, robe=WASH["rose"], hat=False)
    line(d, box, [(0.654, 0.686), (0.690, 0.660)], col=(140, 120, 92), w=2, a=208)
    for k in range(3):
        line(d, box, [(0.690 + k * 0.004, 0.658), (0.706 + k * 0.004, 0.634)], col=(172, 156, 128), w=1, a=195)


def w_four_sages(d, box):
    """荀对孟，老对庄：四士各执一卷。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    for k in range(4):
        cx = 0.180 + k * 0.220
        figure(d, box, cx, 0.650, 0.72, robe=[WASH["indigo"], WASH["clay"], WASH["rose"], WASH["olive"]][k], hat=False)
        poly(d, box, [(cx - 0.056, 0.620), (cx + 0.050, 0.620), (cx + 0.044, 0.590), (cx - 0.050, 0.590)],
             fill=(238, 230, 210), outline=(176, 166, 142), w=1, a=215)
        line(d, box, [(cx - 0.040, 0.606), (cx + 0.034, 0.606)], col=(186, 176, 152), w=1, a=190)
        for j in range(3):
            line(d, box, [(cx - 0.030 + j * 0.020, 0.470), (cx - 0.032 + j * 0.020, 0.500)], col=(84, 74, 62), w=2, a=200)


def w_bend_willow(d, box):
    """亸柳对垂杨。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    line(d, box, [(0.230, 0.796), (0.226, 0.560), (0.320, 0.480), (0.400, 0.500)],
         col=(126, 108, 80), w=4, a=212)
    for k in range(5):
        x0 = 0.310 + k * 0.022
        line(d, box, [(x0, 0.492 + k * 0.004), (x0 + 0.010, 0.540), (x0 + 0.004, 0.600), (x0 + 0.014, 0.648)],
             col=(128, 150, 114), w=1, a=190)
        for j in range(3):
            lens(d, box, x0 + 0.020, 0.540 + j * 0.040, 1.1, 0.036, 0.011, col=(140, 160, 120), a=185)
    line(d, box, [(0.700, 0.796), (0.696, 0.500), (0.760, 0.420)], col=(122, 104, 78), w=4, a=212)
    line(d, box, [(0.700, 0.600), (0.780, 0.556)], col=(122, 104, 78), w=2, a=196)
    for k in range(6):
        x0 = 0.700 + k * 0.020
        pts = [(x0, 0.470 - k * 0.004), (x0 + 0.008, 0.530), (x0 + 0.002, 0.600), (x0 + 0.006, 0.700)]
        line(d, box, pts, col=(124, 146, 110), w=1, a=188)
        for j in range(4):
            lens(d, box, pts[2][0] + 0.014, pts[1][1] + j * 0.042, 1.2, 0.034, 0.010, col=(136, 156, 118), a=182)


def w_temple_pavilion(d, box):
    """仙宫对梵宇，小阁对长廊。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    poly(d, box, [(0.120, 0.700), (0.340, 0.700), (0.340, 0.620), (0.120, 0.620)],
         fill=(226, 220, 204), outline=(164, 156, 138), w=2, a=218)
    for k in range(3):
        poly(d, box, [(0.100, 0.620 - k * 0.070), (0.360, 0.620 - k * 0.070), (0.230, 0.560 - k * 0.070)],
             fill=(176, 168, 150), outline=(128, 120, 104), w=2, a=216)
    line(d, box, [(0.230, 0.456), (0.230, 0.418)], col=(128, 120, 104), w=3, a=205)
    for k in range(3):
        line(d, box, [(0.150 + k * 0.062, 0.700), (0.150 + k * 0.062, 0.660)], col=(150, 142, 126), w=1, a=180)
    poly(d, box, [(0.470, 0.700), (0.780, 0.700), (0.760, 0.640), (0.490, 0.640)],
         fill=(226, 220, 204), outline=(164, 156, 138), w=2, a=218)
    for k in range(4):
        line(d, box, [(0.500 + k * 0.066, 0.640), (0.500 + k * 0.066, 0.596)], col=(158, 148, 130), w=1, a=185)
    poly(d, box, [(0.452, 0.596), (0.796, 0.596), (0.760, 0.566), (0.490, 0.566)],
         fill=(176, 168, 150), outline=(128, 120, 104), w=2, a=214)
    for k in range(4):
        line(d, box, [(0.520 + k * 0.062, 0.790), (0.520 + k * 0.062, 0.706)], col=(150, 142, 126), w=2, a=195)
    for k in range(3):
        line(d, box, [(0.470, 0.786 + k * 0.008), (0.790, 0.784 + k * 0.008)], col=(200, 196, 182), w=1, a=120)


def w_two_insects(d, box):
    """蟋蟀对螳螂。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    ellipse(d, box, 0.240, 0.660, 0.070, 0.036, fill=(120, 100, 76), outline=INK2, w=2, a=226)
    ellipse(d, box, 0.318, 0.646, 0.026, 0.022, fill=(132, 110, 82), outline=INK2, w=2, a=226)
    for k in range(3):
        line(d, box, [(0.320 + k * 0.006, 0.626), (0.348 + k * 0.008, 0.594)], col=INK2, w=1, a=200)
    for k in range(2):
        line(d, box, [(0.196 + k * 0.016, 0.628), (0.150 + k * 0.014, 0.596)], col=INK2, w=1, a=190)
    for k in range(3):
        line(d, box, [(0.200 + k * 0.036, 0.688), (0.176 + k * 0.038, 0.760)], col=INK2, w=1, a=195)
    for k in range(2):
        line(d, box, [(0.300, 0.626), (0.330, 0.560)], col=INK2, w=1, a=190)
    poly(d, box, [(0.600, 0.680), (0.760, 0.700), (0.760, 0.722), (0.600, 0.706)],
         fill=(122, 140, 100), outline=(84, 100, 72), w=2, a=226)
    poly(d, box, [(0.760, 0.700), (0.790, 0.646), (0.800, 0.660), (0.762, 0.720)],
         fill=(130, 148, 108), outline=(88, 104, 76), w=2, a=224)
    for k in range(2):
        line(d, box, [(0.786, 0.654), (0.812, 0.596)], col=(88, 104, 76), w=1, a=190)
        ellipse(d, box, 0.816, 0.588, 0.008, 0.007, fill=(58, 52, 44), outline=None, w=0, a=220)
    line(d, box, [(0.660, 0.700), (0.640, 0.560)], col=(90, 106, 78), w=3, a=210)
    line(d, box, [(0.700, 0.704), (0.712, 0.588)], col=(90, 106, 78), w=3, a=210)
    for k in range(3):
        line(d, box, [(0.610 + k * 0.030, 0.722), (0.596 + k * 0.034, 0.790)], col=(96, 84, 64), w=1, a=195)
    for k in range(2):
        line(d, box, [(0.712 + k * 0.020, 0.722), (0.706 + k * 0.022, 0.784)], col=(96, 84, 64), w=1, a=190)


def w_sword_gift(d, box):
    """伍子欲酬渔父剑：解剑相赠。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    for k in range(3):
        line(d, box, [(0.060, 0.796 + k * 0.008), (0.520, 0.794 + k * 0.008)], col=(160, 174, 182), w=1, a=125 - k * 10)
    poly(d, box, [(0.120, 0.760), (0.460, 0.760), (0.436, 0.788), (0.144, 0.788)],
         fill=(198, 172, 132), outline=(150, 124, 90), w=2, a=218)
    figure(d, box, 0.560, 0.640, 0.70, robe=WASH["indigo"], hat=True)
    line(d, box, [(0.586, 0.612), (0.660, 0.596)], col=(148, 128, 98), w=4, a=215)
    poly(d, box, [(0.660, 0.700), (0.676, 0.700), (0.674, 0.596), (0.662, 0.592)],
         fill=(182, 186, 184), outline=(126, 132, 132), w=1, a=225)
    poly(d, box, [(0.648, 0.700), (0.688, 0.700), (0.686, 0.714), (0.650, 0.714)],
         fill=(140, 118, 88), outline=(104, 84, 60), w=2, a=222)
    line(d, box, [(0.668, 0.714), (0.668, 0.740)], col=(120, 100, 72), w=2, a=210)
    for k in range(3):
        line(d, box, [(0.642 + k * 0.004, 0.700), (0.640 + k * 0.004, 0.740)], col=(174, 156, 128), w=2, a=200)
    for k in range(3):
        line(d, box, [(0.700, 0.660 + k * 0.020), (0.760, 0.640 + k * 0.020)], col=(206, 200, 186), w=1, a=140 - k * 12)


def w_incense_theft(d, box):
    """韩生尝窃贾公香。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    poly(d, box, [(0.180, 0.760), (0.380, 0.760), (0.360, 0.680), (0.200, 0.680)],
         fill=(172, 180, 176), outline=(120, 128, 126), w=2, a=222)
    ellipse(d, box, 0.280, 0.678, 0.084, 0.022, fill=(150, 158, 154), outline=(120, 128, 126), w=1, a=212)
    for (sx, sy) in ((0.230, 0.760), (0.330, 0.760)):
        line(d, box, [(sx, 0.760), (sx - 0.012, 0.796)], col=INK2, w=2, a=200)
    for k in range(3):
        line(d, box, jitter([(0.250 + k * 0.026, 0.660), (0.244 + k * 0.026, 0.610), (0.256 + k * 0.026, 0.560)], 0.006, k),
             col=(200, 196, 184), w=1, a=155)
    figure(d, box, 0.640, 0.640, 0.70, robe=WASH["clay"], hat=False)
    line(d, box, [(0.600, 0.616), (0.480, 0.596)], col=(148, 126, 96), w=4, a=215)
    for k in range(4):
        line(d, box, [(0.404 + k * 0.014, 0.586), (0.392 + k * 0.016, 0.566)], col=(148, 126, 96), w=2, a=205)
    for k in range(3):
        line(d, box, jitter([(0.404 + k * 0.010, 0.566), (0.398 + k * 0.010, 0.540)], 0.004, k), col=(206, 202, 190), w=1, a=150)

def w_deep_shallow(d, box):
    """深对浅，重对轻。"""
    line(d, box, [(0.06, 0.740), (0.94, 0.740)], col=INK2, w=1, a=150)
    poly(d, box, [(0.070, 0.740), (0.360, 0.740), (0.320, 0.860), (0.110, 0.860)],
         fill=(206, 194, 168), outline=(160, 150, 128), w=2, a=215)
    poly(d, box, [(0.110, 0.760), (0.320, 0.760), (0.300, 0.848), (0.130, 0.848)],
         fill=(74, 96, 106), outline=(52, 70, 78), w=1, a=232)
    ellipse(d, box, 0.216, 0.762, 0.104, 0.020, fill=(120, 144, 152), outline=(84, 106, 114), w=1, a=222)
    for k in range(3):
        ellipse(d, box, 0.216, 0.790 + k * 0.024, 0.070 - k * 0.014, 0.008, fill=None, outline=(150, 172, 178), w=1, a=150 - k * 34)
    poly(d, box, [(0.560, 0.740), (0.940, 0.740), (0.940, 0.776), (0.560, 0.776)],
         fill=(214, 226, 228), outline=(168, 182, 188), w=1, a=212)
    for k in range(3):
        line(d, box, [(0.590, 0.752 + k * 0.008), (0.920, 0.750 + k * 0.008)], col=(188, 204, 210), w=1, a=150 - k * 22)
    for k in range(3):
        ellipse(d, box, 0.660 + k * 0.070, 0.782, 0.014, 0.007, fill=(196, 186, 164), outline=None, w=0, a=180)
    ellipse(d, box, 0.400, 0.660, 0.054, 0.038, fill=(150, 148, 138), outline=(104, 102, 94), w=2, a=226)
    for k in range(3):
        line(d, box, [(0.362, 0.666 + k * 0.012), (0.438, 0.662 + k * 0.012)], col=(114, 112, 102), w=1, a=175)
    lens(d, box, 0.700, 0.600, -0.9, 0.080, 0.026, col=(242, 240, 232), a=228)
    line(d, box, [(0.700, 0.664), (0.730, 0.622)], col=(206, 202, 190), w=1, a=195)


def w_wasp_butterfly(d, box):
    """蜂腰对蝶翅。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=140)
    ellipse(d, box, 0.250, 0.520, 0.034, 0.070, fill=(196, 158, 74), outline=(150, 116, 50), w=2, a=226)
    for k in range(3):
        line(d, box, [(0.220, 0.480 + k * 0.040), (0.280, 0.478 + k * 0.040)], col=(120, 88, 40), w=2, a=205)
    ellipse(d, box, 0.250, 0.440, 0.024, 0.020, fill=(120, 96, 66), outline=(84, 66, 46), w=1, a=222)
    ellipse(d, box, 0.250, 0.612, 0.020, 0.026, fill=(120, 96, 66), outline=(84, 66, 46), w=1, a=222)
    for k in range(2):
        line(d, box, [(0.250 + k * 0.008, 0.424), (0.276 + k * 0.008, 0.390)], col=INK2, w=1, a=200)
    for s in (-1, 1):
        poly(d, box, [(0.250 + s * 0.034, 0.500), (0.250 + s * 0.110, 0.520), (0.250 + s * 0.096, 0.470),
                      (0.250 + s * 0.044, 0.478)], fill=(216, 214, 224), outline=(150, 150, 164), w=1, a=200)
    for s in (-1, 1):
        poly(d, box, [(0.640 - s * 0.006, 0.600), (0.640 - s * 0.110, 0.680), (0.640 - s * 0.150, 0.620),
                      (0.640 - s * 0.120, 0.540), (0.640 - s * 0.050, 0.548)],
             fill=(236, 206, 200), outline=(182, 148, 142), w=2, a=218)
        poly(d, box, [(0.640 - s * 0.020, 0.640), (0.640 - s * 0.090, 0.760), (0.640 - s * 0.126, 0.700),
                      (0.640 - s * 0.078, 0.628)], fill=(232, 190, 186), outline=(180, 144, 140), w=2, a=214)
        ellipse(d, box, 0.640 - s * 0.104, 0.618, 0.011, 0.011, fill=(206, 168, 128), outline=(160, 122, 88), w=1, a=210)
        ellipse(d, box, 0.640 - s * 0.086, 0.700, 0.010, 0.010, fill=(206, 168, 128), outline=(160, 122, 88), w=1, a=205)
    ellipse(d, box, 0.640, 0.640, 0.014, 0.070, fill=(92, 76, 58), outline=INK2, w=1, a=228)
    for s in (-1, 1):
        line(d, box, [(0.640 + s * 0.008, 0.580), (0.640 + s * 0.026, 0.548)], col=INK2, w=1, a=200)


def w_dipper_sun(d, box):
    """天北缺，日东生。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    stars = [(0.160, 0.300), (0.250, 0.270), (0.340, 0.250), (0.430, 0.240), (0.470, 0.330),
             (0.400, 0.410), (0.300, 0.400)]
    for k, (x, y) in enumerate(stars):
        ellipse(d, box, x, y, 0.011, 0.011, fill=(228, 226, 210), outline=(150, 146, 130), w=1, a=220)
        if k:
            line(d, box, [(stars[k - 1][0], stars[k - 1][1]), (x, y)], col=(180, 176, 160), w=1, a=150)
    for k in range(3):
        line(d, box, [(0.040, 0.116 + k * 0.030), (0.440, 0.150 + k * 0.030)], col=(150, 164, 172), w=2, a=110)
    line(d, box, [(0.560, 0.500), (0.940, 0.500)], col=(150, 164, 172), w=1, a=170)
    poly(d, box, [(0.560, 0.500), (0.700, 0.420), (0.860, 0.500)], fill=(206, 198, 180), outline=None, w=0, a=190)
    ellipse(d, box, 0.760, 0.392, 0.048, 0.048, fill=(232, 178, 122), outline=(198, 146, 100), w=2, a=222)
    for k in range(5):
        ang = -2.4 + k * 0.30
        line(d, box, [(0.760 + 0.058 * math.cos(ang), 0.392 + 0.058 * math.sin(ang)),
                      (0.760 + 0.086 * math.cos(ang), 0.392 + 0.086 * math.sin(ang))],
             col=(220, 166, 118), w=1, a=170)


def w_ice_moon(d, box):
    """寒冰三尺厚，秋月十分明。"""
    line(d, box, [(0.06, 0.800), (0.94, 0.800)], col=INK2, w=1, a=140)
    poly(d, box, [(0.120, 0.760), (0.480, 0.760), (0.560, 0.660), (0.200, 0.660)],
         fill=(220, 232, 234), outline=(158, 178, 184), w=2, a=220)
    poly(d, box, [(0.120, 0.760), (0.480, 0.760), (0.480, 0.640), (0.120, 0.640)],
         fill=(196, 216, 222), outline=(152, 174, 182), w=2, a=222)
    for k in range(3):
        line(d, box, [(0.150, 0.732 - k * 0.030), (0.450, 0.730 - k * 0.030)], col=(232, 242, 244), w=2, a=200)
    line(d, box, [(0.300, 0.754), (0.330, 0.700)], col=(232, 242, 244), w=1, a=190)
    line(d, box, [(0.400, 0.740), (0.420, 0.680)], col=(232, 242, 244), w=1, a=180)
    for k in range(3):
        ellipse(d, box, 0.560 + k * 0.030, 0.776, 0.014, 0.008, fill=(210, 226, 228), outline=None, w=0, a=180)
    ellipse(d, box, 0.760, 0.340, 0.082, 0.082, fill=(246, 242, 224), outline=(208, 200, 174), w=2, a=230)
    for k in range(2):
        r = 0.098 + k * 0.022
        ellipse(d, box, 0.760, 0.340, r, r, fill=None, outline=(216, 210, 190), w=1, a=110 - k * 36)
    for k in range(4):
        line(d, box, [(0.690, 0.470 + k * 0.014), (0.830, 0.468 + k * 0.014)], col=(214, 208, 188), w=1, a=130 - k * 20)
    for k in range(2):
        line(d, box, [(0.720 + k * 0.070, 0.470), (0.714 + k * 0.070, 0.520)], col=(200, 194, 174), w=1, a=120)


def w_books_wine(d, box):
    """万卷书容闲客览，一樽酒待故人倾。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    for k in range(5):
        poly(d, box, [(0.120, 0.780 - k * 0.034), (0.360, 0.782 - k * 0.034), (0.360, 0.740 - k * 0.034),
                      (0.120, 0.738 - k * 0.034)], fill=(232, 224, 200), outline=(178, 170, 146), w=1, a=212)
        line(d, box, [(0.284, 0.778 - k * 0.034), (0.284, 0.740 - k * 0.034)], col=(182, 174, 150), w=1, a=190)
    poly(d, box, [(0.400, 0.780), (0.560, 0.780), (0.560, 0.660), (0.400, 0.660)],
         fill=(236, 232, 214), outline=(182, 176, 154), w=2, a=222)
    line(d, box, [(0.400, 0.720), (0.560, 0.720)], col=(184, 178, 156), w=1, a=190)
    for k in range(2):
        line(d, box, [(0.470 + k * 0.030, 0.700), (0.470 + k * 0.030, 0.740)], col=(196, 190, 168), w=1, a=180)
    poly(d, box, [(0.640, 0.780), (0.660, 0.560), (0.700, 0.520), (0.780, 0.520), (0.820, 0.560), (0.840, 0.780)],
         fill=(196, 176, 142), outline=INK, w=2, a=224)
    ellipse(d, box, 0.740, 0.516, 0.056, 0.018, fill=(168, 148, 114), outline=INK2, w=1, a=212)
    ellipse(d, box, 0.740, 0.508, 0.020, 0.010, fill=(108, 84, 62), outline=None, w=0, a=200)
    poly(d, box, [(0.700, 0.556), (0.652, 0.640), (0.678, 0.664)], fill=(184, 164, 130), outline=INK2, w=1, a=205)


def w_dance_tree(d, box):
    """心侈唐玄，厌看霓裳之曲；意骄陈主，饱闻玉树之赓。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    figure(d, box, 0.250, 0.560, 0.90, hair=(62, 56, 50), robe=WASH["rose"], hat=False)
    for s_ in (-1, 1):
        line(d, box, [(0.250 + s_ * 0.040, 0.600), (0.250 + s_ * 0.130, 0.556)], col=WASH["rose"], w=5, a=222)
        line(d, box, [(0.250 + s_ * 0.130, 0.556), (0.250 + s_ * 0.165, 0.700)], col=(234, 206, 202), w=3, a=215)
    for k in range(3):
        line(d, box, [(0.196, 0.690 + k * 0.010), (0.304, 0.688 + k * 0.010)], col=(214, 186, 182), w=1, a=150 - k * 14)
    line(d, box, [(0.720, 0.790), (0.716, 0.520), (0.660, 0.460)], col=(126, 112, 86), w=3, a=212)
    line(d, box, [(0.720, 0.600), (0.800, 0.556)], col=(126, 112, 86), w=2, a=198)
    for (cx, cy) in ((0.660, 0.456), (0.804, 0.550), (0.720, 0.482)):
        ellipse(d, box, cx, cy, 0.038, 0.034, fill=(184, 200, 180), outline=(132, 150, 130), w=2, a=215)
    for k in range(4):
        lens(d, box, 0.600 + k * 0.030, 0.690 + k * 0.008, 0.5, 0.040, 0.014, col=(196, 186, 152), a=185)


def w_empty_solid(d, box):
    """虚对实，送对迎。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    ellipse(d, box, 0.180, 0.480, 0.090, 0.090, fill=None, outline=INK, w=3, a=230)
    poly(d, box, [(0.400, 0.400), (0.560, 0.400), (0.560, 0.560), (0.400, 0.560)],
         fill=(72, 64, 54), outline=INK, w=3, a=235)
    figure(d, box, 0.700, 0.700, 0.62, robe=WASH["indigo"], hat=True)
    figure(d, box, 0.870, 0.700, 0.62, robe=WASH["rose"], hat=True)
    line(d, box, [(0.740, 0.660), (0.790, 0.650)], col=(148, 128, 98), w=3, a=205)
    line(d, box, [(0.830, 0.650), (0.880, 0.660)], col=(148, 128, 98), w=3, a=205)
    for k in range(2):
        line(d, box, [(0.600, 0.744 + k * 0.010), (0.900, 0.742 + k * 0.010)], col=(190, 184, 170), w=1, a=130 - k * 12)


def w_qin_se(d, box):
    """鼓琴对舍瑟。"""
    line(d, box, [(0.06, 0.760), (0.94, 0.760)], col=INK2, w=1, a=150)
    poly(d, box, [(0.070, 0.61), (0.420, 0.61), (0.420 - 0.012, 0.61 + 0.048), (0.070 + 0.012, 0.61 + 0.048)],
         fill=(198,160,118), outline=(146, 116, 84), w=2, a=224)
    for k in range(5):
        u = 0.070 + 0.018 + k * (0.420 - 0.070 - 0.040) / 4.0
        line(d, box, [(u, 0.61 + 0.004), (u, 0.61 + 0.044)], col=(234, 226, 206), w=1, a=205)
    line(d, box, [(0.070 + 0.020, 0.61 + 0.048), (0.070 + 0.020, 0.61 + 0.070)], col=(146, 116, 84), w=2, a=200)
    line(d, box, [(0.420 - 0.024, 0.61 + 0.048), (0.420 - 0.024, 0.61 + 0.070)], col=(146, 116, 84), w=2, a=200)
    figure(d, box, 0.250, 0.560, 1.0, robe=WASH["clay"], hat=True)
    line(d, box, [(0.290, 0.600), (0.360, 0.622)], col=(146, 126, 96), w=3, a=212)
    poly(d, box, [(0.560, 0.63), (0.930, 0.63), (0.930 - 0.012, 0.63 + 0.048), (0.560 + 0.012, 0.63 + 0.048)],
         fill=(184,148,108), outline=(146, 116, 84), w=2, a=224)
    for k in range(5):
        u = 0.560 + 0.018 + k * (0.930 - 0.560 - 0.040) / 4.0
        line(d, box, [(u, 0.63 + 0.004), (u, 0.63 + 0.044)], col=(234, 226, 206), w=1, a=205)
    line(d, box, [(0.560 + 0.020, 0.63 + 0.048), (0.560 + 0.020, 0.63 + 0.070)], col=(146, 116, 84), w=2, a=200)
    line(d, box, [(0.930 - 0.024, 0.63 + 0.048), (0.930 - 0.024, 0.63 + 0.070)], col=(146, 116, 84), w=2, a=200)
    for k in range(3):
        line(d, box, [(0.540, 0.500 + k * 0.026), (0.470, 0.470 + k * 0.026)], col=(206, 198, 178), w=1, a=150 - k * 22)
    line(d, box, [(0.940, 0.740), (0.940, 0.700)], col=(176, 168, 150), w=1, a=170)
    line(d, box, [(0.940, 0.700), (0.968, 0.726)], col=(176, 168, 150), w=1, a=160)


def w_gold_jade(d, box):
    """金匼匝，玉瑽琤。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    ellipse(d, box, 0.230, 0.560, 0.100, 0.070, fill=None, outline=(184, 156, 92), w=6, a=228)
    for k in range(3):
        ellipse(d, box, 0.230, 0.560, 0.082, 0.056, fill=None, outline=(204, 176, 110), w=2, a=190 - k * 40)
    for k in range(5):
        ellipse(d, box, 0.150 + k * 0.040, 0.618, 0.008, 0.008, fill=(214, 184, 118), outline=None, w=0, a=210)
    ellipse(d, box, 0.640, 0.360, 0.028, 0.028, fill=(186, 208, 186), outline=(130, 154, 132), w=2, a=222)
    poly(d, box, [(0.616, 0.382), (0.664, 0.382), (0.656, 0.470), (0.624, 0.470)],
         fill=(174, 198, 178), outline=(126, 150, 130), w=2, a=220)
    line(d, box, [(0.640, 0.330), (0.640, 0.300)], col=(130, 154, 132), w=2, a=205)
    for k in range(3):
        r = 0.056 + k * 0.028
        for j in range(6):
            a0 = -0.9 + j * 0.30
            line(d, box, [(0.700 + r * math.cos(a0), 0.360 + r * math.sin(a0)),
                          (0.700 + (r + 0.014) * math.cos(a0), 0.360 + (r + 0.014) * math.sin(a0))],
                 col=(150, 160, 156), w=2, a=150 - k * 20)
    line(d, box, [(0.560, 0.560), (0.700, 0.556)], col=(196, 190, 176), w=1, a=150)


def w_butterflies_orioles(d, box):
    """花间双粉蝶，柳内几黄莺。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    for (cx, cy) in ((0.110, 0.660), (0.200, 0.616), (0.286, 0.672)):
        line(d, box, [(cx, 0.680), (cx + 0.006, 0.780)], col=(124, 142, 100), w=2, a=195)
        bloom5(d, box, cx, cy, 0.034, petal=(238, 210, 206), core=(184, 126, 112))
    line(d, box, [(0.660, 0.780), (0.656, 0.430), (0.600, 0.392)], col=(124, 106, 78), w=3, a=215)
    for k in range(6):
        line(d, box, [(0.658, 0.470 + k * 0.030), (0.680 + k * 0.010, 0.440 + k * 0.030)], col=(130, 150, 112), w=1, a=180)
    for (x, y) in ((0.560, 0.440), (0.560, 0.530), (0.548, 0.610)):
        ellipse(d, box, x, y, 0.030, 0.022, fill=(216, 188, 98), outline=(166, 140, 66), w=2, a=226)
        ellipse(d, box, x - 0.024, y - 0.016, 0.013, 0.012, fill=(224, 198, 110), outline=(166, 140, 66), w=1, a=222)
        poly(d, box, [(x - 0.024, y - 0.012), (x - 0.044, y - 0.008), (x - 0.026, y - 0.002)],
             fill=(190, 160, 74), outline=None, w=0, a=215)
        poly(d, box, [(x + 0.026, y), (x + 0.056, y + 0.012), (x + 0.040, y + 0.020), (x + 0.022, y + 0.014)],
             fill=(186, 158, 76), outline=(150, 124, 58), w=1, a=218)
        line(d, box, [(x, y - 0.014), (x - 0.004, y - 0.030)], col=(150, 124, 58), w=1, a=190)
    for (bx, by, s) in ((0.380, 0.500, 1), (0.440, 0.596, -1)):
        for w_ in (1, -1):
            ellipse(d, box, bx - w_ * 0.026, by - 0.026, 0.026, 0.020, fill=(238, 212, 208), outline=(186, 152, 148), w=2, a=218)
            ellipse(d, box, bx - w_ * 0.020, by + 0.020, 0.019, 0.016, fill=(232, 200, 200), outline=(184, 150, 146), w=1, a=212)
        ellipse(d, box, bx, by, 0.007, 0.026, fill=(96, 80, 62), outline=None, w=0, a=228)
        line(d, box, [(bx, by - 0.026), (bx + 0.014 * s, by - 0.044)], col=INK2, w=1, a=200)


def w_herbs_strings(d, box):
    """贫里每甘藜藿味，醉中厌听管弦声。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.120, 0.700), (0.380, 0.700), (0.356, 0.780), (0.144, 0.780)],
         fill=(206, 200, 178), outline=(160, 154, 132), w=2, a=222)
    for k in range(7):
        ang = 0.2 + k * 0.44
        lens(d, box, 0.250 + 0.100 * math.cos(ang), 0.692 + 0.014 * math.sin(ang), ang + 1.57,
             0.070, 0.026, col=(112, 138, 106), a=205)
    for k in range(3):
        line(d, box, jitter([(0.200 + k * 0.040, 0.660), (0.194 + k * 0.040, 0.616)], 0.004, k), col=(200, 202, 192), w=1, a=145)
    poly(d, box, [(0.560, 0.740), (0.860, 0.740), (0.836, 0.700), (0.584, 0.700)],
         fill=(190, 154, 114), outline=(146, 116, 84), w=2, a=222)
    for k in range(4):
        line(d, box, [(0.600 + k * 0.056, 0.704), (0.600 + k * 0.052, 0.736)], col=(230, 222, 202), w=1, a=195)
    ellipse(d, box, 0.700, 0.700, 0.030, 0.012, fill=(156, 120, 86), outline=None, w=0, a=200)
    for k in range(3):
        line(d, box, [(0.900, 0.720 + k * 0.014), (0.930, 0.700 + k * 0.014)], col=(176, 148, 108), w=2, a=190)
    for k in range(2):
        line(d, box, [(0.720, 0.680), (0.760, 0.640 - k * 0.020)], col=(210, 200, 180), w=1, a=150)


def w_autumn_window(d, box):
    """肠断秋闺，凉吹已侵重被冷；梦惊晓枕，残蟾犹照半窗明。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.100, 0.790), (0.560, 0.790), (0.560, 0.320), (0.100, 0.320)],
         fill=(232, 226, 208), outline=INK2, w=2, a=215)
    poly(d, box, [(0.150, 0.760), (0.510, 0.760), (0.510, 0.400), (0.150, 0.400)],
         fill=(214, 222, 224), outline=(150, 162, 168), w=2, a=210)
    line(d, box, [(0.330, 0.760), (0.330, 0.400)], col=(150, 132, 102), w=3, a=210)
    line(d, box, [(0.150, 0.580), (0.510, 0.580)], col=(150, 132, 102), w=3, a=205)
    ellipse(d, box, 0.430, 0.460, 0.030, 0.030, fill=(244, 240, 224), outline=(204, 198, 176), w=1, a=222)
    for k in range(3):
        line(d, box, [(0.520, 0.480 + k * 0.040), (0.560, 0.500 + k * 0.040)], col=(190, 206, 210), w=1, a=140 - k * 12)
    poly(d, box, [(0.600, 0.790), (0.900, 0.790), (0.880, 0.760), (0.620, 0.760)],
         fill=(198, 176, 146), outline=(152, 132, 102), w=2, a=218)
    for k in range(3):
        poly(d, box, [(0.640, 0.760 + k * 0.014), (0.880, 0.760 + k * 0.014), (0.870, 0.782 + k * 0.014), (0.650, 0.782 + k * 0.014)],
             fill=(206, 196, 182), outline=(166, 156, 142), w=1, a=205)
    figure(d, box, 0.760, 0.678, 0.60, robe=WASH["moon"], hat=False)
    for k in range(3):
        line(d, box, [(0.700, 0.700 + k * 0.020), (0.760, 0.690 + k * 0.020)], col=(206, 200, 188), w=1, a=150)


def w_fish_hunt_plough(d, box):
    """渔对猎，钓对耕。"""
    line(d, box, [(0.06, 0.700), (0.94, 0.700)], col=INK2, w=1, a=150)
    # 渔：水塘 + 竿 + 鱼
    ellipse(d, box, 0.180, 0.700, 0.130, 0.048, fill=(192, 212, 218), outline=(150, 172, 178), w=2, a=214)
    for k in range(2):
        ellipse(d, box, 0.180, 0.700, 0.100 - k * 0.030, 0.034 - k * 0.012, fill=None, outline=(172, 192, 198), w=1, a=140 - k * 40)
    ellipse(d, box, 0.150, 0.700, 0.040, 0.017, fill=(190, 164, 130), outline=(148, 124, 94), w=2, a=222)
    line(d, box, [(0.150, 0.700), (0.106, 0.440)], col=(140, 118, 88), w=4, a=222)
    line(d, box, [(0.106, 0.440), (0.300, 0.320)], col=(140, 118, 88), w=3, a=218)
    line(d, box, [(0.300, 0.320), (0.260, 0.690)], col=(210, 204, 186), w=1, a=200)
    ellipse(d, box, 0.180, 0.560, 0.020, 0.016, fill=(214, 208, 190), outline=(170, 164, 148), w=1, a=205)
    # 猎：弓 + 箭
    d.arc([P(box, 0.360, 0.330)[0], P(box, 0.360, 0.330)[1],
           P(box, 0.600, 0.720)[0], P(box, 0.600, 0.720)[1]], 250, 365, fill=(112, 94, 72, 228), width=5)
    line(d, box, [(0.366, 0.348), (0.368, 0.700)], col=(210, 204, 186), w=1, a=195)
    line(d, box, [(0.594, 0.356), (0.592, 0.700)], col=(210, 204, 186), w=1, a=190)
    line(d, box, [(0.400, 0.560), (0.540, 0.560)], col=(140, 120, 92), w=3, a=212)
    poly(d, box, [(0.540, 0.560), (0.586, 0.546), (0.586, 0.578)], fill=(172, 172, 168), outline=(122, 124, 122), w=1, a=220)
    line(d, box, [(0.586, 0.548), (0.598, 0.540)], col=(122, 124, 122), w=1, a=200)
    line(d, box, [(0.586, 0.576), (0.598, 0.584)], col=(122, 124, 122), w=1, a=200)
    # 耕：田垄 + 犁
    for k in range(3):
        line(d, box, [(0.630, 0.720 + k * 0.030), (0.940, 0.706 + k * 0.030)], col=(190, 176, 150), w=2, a=170 - k * 26)
    poly(d, box, [(0.700, 0.700), (0.790, 0.700), (0.780, 0.672), (0.712, 0.672)],
         fill=(150, 126, 96), outline=(108, 88, 62), w=2, a=224)
    poly(d, box, [(0.712, 0.672), (0.780, 0.672), (0.760, 0.620), (0.730, 0.620)],
         fill=(166, 142, 108), outline=(112, 92, 66), w=2, a=218)
    line(d, box, [(0.746, 0.616), (0.746, 0.500)], col=(130, 110, 80), w=4, a=216)
    line(d, box, [(0.746, 0.502), (0.820, 0.492)], col=(130, 110, 80), w=3, a=210)
    ellipse(d, box, 0.828, 0.492, 0.012, 0.012, fill=(150, 150, 146), outline=None, w=0, a=200)
    poly(d, box, [(0.784, 0.700), (0.880, 0.708), (0.876, 0.736), (0.780, 0.728)],
         fill=(168, 168, 162), outline=(120, 122, 118), w=2, a=216)


def w_wall_pass(d, box):
    """雉城对雁塞。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.100, 0.780), (0.520, 0.780), (0.520, 0.620), (0.100, 0.620)],
         fill=(214, 206, 186), outline=INK2, w=2, a=218)
    for k in range(5):
        poly(d, box, [(0.116 + k * 0.084, 0.620), (0.160 + k * 0.084, 0.620), (0.160 + k * 0.084, 0.588),
                      (0.116 + k * 0.084, 0.588)], fill=(200, 192, 172), outline=INK2, w=1, a=208)
    poly(d, box, [(0.250, 0.700), (0.340, 0.700), (0.340, 0.620), (0.290, 0.596), (0.250, 0.620)],
         fill=(150, 140, 120), outline=INK2, w=2, a=215)
    poly(d, box, [(0.640, 0.780), (0.940, 0.780), (0.940, 0.640), (0.640, 0.640)],
         fill=(204, 198, 182), outline=INK2, w=2, a=212)
    poly(d, box, [(0.740, 0.780), (0.840, 0.780), (0.840, 0.680), (0.790, 0.648), (0.740, 0.680)],
         fill=(120, 112, 96), outline=INK, w=2, a=222)
    for k in range(3):
        line(d, box, [(0.680 + k * 0.020, 0.470), (0.700 + k * 0.020, 0.500)],
             col=(226, 222, 206), w=2, a=205)
    for k in range(3):
        line(d, box, [(0.800 + k * 0.030, 0.430), (0.840 + k * 0.030, 0.400)], col=(214, 210, 196), w=2, a=195)
    for (cx, cy) in ((0.700, 0.480), (0.860, 0.460)):
        d.arc([P(box, cx - 0.050, cy - 0.030)[0], P(box, cx - 0.050, cy - 0.030)[1],
               P(box, cx + 0.050, cy + 0.050)[0], P(box, cx + 0.050, cy + 0.050)[1]],
              200, 330, fill=(190, 188, 174, 160), width=2)


def w_cane_zheng(d, box):
    """阮杖对桓筝。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    line(d, box, [(0.150, 0.780), (0.166, 0.330)], col=(136, 114, 84), w=3, a=220)
    ellipse(d, box, 0.166, 0.318, 0.016, 0.014, fill=(158, 134, 98), outline=(114, 94, 68), w=2, a=222)
    line(d, box, [(0.166, 0.340), (0.172, 0.420)], col=(150, 150, 146), w=2, a=205)
    for k in range(2):
        ellipse(d, box, 0.172, 0.444 + k * 0.040, 0.016, 0.016, fill=(212, 190, 146), outline=(166, 144, 104), w=1, a=218)
    figure(d, box, 0.230, 0.640, 0.72, robe=WASH["clay"], hat=True)
    line(d, box, [(0.216, 0.600), (0.166, 0.470)], col=(146, 126, 96), w=3, a=210)
    poly(d, box, [(0.500, 0.740), (0.920, 0.740), (0.896, 0.686), (0.522, 0.686)],
         fill=(192, 158, 118), outline=(146, 116, 84), w=2, a=224)
    for k in range(5):
        u = 0.530 + k * 0.076
        line(d, box, [(u, 0.690), (u, 0.736)], col=(232, 224, 204), w=1, a=205)
    line(d, box, [(0.540, 0.744), (0.540, 0.772)], col=(146, 116, 84), w=2, a=200)
    line(d, box, [(0.880, 0.744), (0.880, 0.772)], col=(146, 116, 84), w=2, a=200)
    for k in range(3):
        line(d, box, [(0.430, 0.500 + k * 0.026), (0.360, 0.470 + k * 0.026)], col=(206, 198, 178), w=1, a=155 - k * 24)


def w_ink_paper(d, box):
    """墨呼松处士，纸号楮先生。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.120, 0.640), (0.240, 0.640), (0.240, 0.560), (0.120, 0.560)],
         fill=(66, 60, 52), outline=(34, 30, 26), w=2, a=232)
    line(d, box, [(0.150, 0.640), (0.210, 0.640)], col=(150, 144, 128), w=1, a=180)
    poly(d, box, [(0.120, 0.560), (0.240, 0.560), (0.236, 0.544), (0.124, 0.544)],
         fill=(196, 158, 84), outline=(150, 116, 60), w=1, a=215)
    line(d, box, [(0.180, 0.544), (0.180, 0.520)], col=(60, 56, 48), w=1, a=200)
    for k in range(3):
        poly(d, box, [(0.320, 0.760 - k * 0.020), (0.520, 0.756 - k * 0.020), (0.520, 0.740 - k * 0.020),
                      (0.320, 0.744 - k * 0.020)], fill=(240, 235, 220), outline=(190, 184, 166), w=1, a=200)
    poly(d, box, [(0.360, 0.750), (0.480, 0.746), (0.480, 0.600), (0.360, 0.604)],
         fill=(244, 240, 226), outline=(196, 190, 172), w=2, a=215)
    for k in range(4):
        line(d, box, [(0.376, 0.700 - k * 0.020), (0.464, 0.698 - k * 0.020)], col=(198, 190, 172), w=1, a=170)
    figure(d, box, 0.640, 0.660, 0.62, robe=WASH["indigo"], hat=True)
    line(d, box, [(0.664, 0.628), (0.560, 0.640)], col=(148, 128, 98), w=3, a=210)
    line(d, box, [(0.664, 0.628), (0.730, 0.600)], col=(148, 128, 98), w=3, a=205)
    for k in range(3):
        line(d, box, [(0.500, 0.760 + k * 0.008), (0.560, 0.758 + k * 0.008)], col=(198, 192, 178), w=1, a=130 - k * 12)


def w_flowers_camp(d, box):
    """露浥好花潘岳县，风搓细柳亚夫营。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.060, 0.790), (0.440, 0.790), (0.440, 0.740), (0.060, 0.740)],
         fill=(208, 200, 178), outline=(166, 158, 138), w=1, a=200)
    for k in range(4):
        x = 0.130 + k * 0.080
        line(d, box, [(x, 0.744), (x + 0.006, 0.600)], col=(118, 136, 98), w=2, a=200)
        bloom5(d, box, x + 0.006, 0.594, 0.030, petal=(236, 210, 206), core=(182, 128, 112))
        for j in range(3):
            ellipse(d, box, x - 0.030 + j * 0.028, 0.660, 0.006, 0.006, fill=(226, 232, 230), outline=None, w=0, a=190)
    poly(d, box, [(0.480, 0.790), (0.940, 0.790), (0.940, 0.700), (0.480, 0.700)],
         fill=(198, 194, 176), outline=(156, 152, 134), w=1, a=200)
    poly(d, box, [(0.700, 0.700), (0.860, 0.700), (0.830, 0.580), (0.730, 0.580)],
         fill=(224, 216, 196), outline=(176, 168, 148), w=2, a=218)
    poly(d, box, [(0.760, 0.580), (0.900, 0.560), (0.740, 0.560)], fill=(196, 186, 164), outline=(158, 148, 128), w=2, a=212)
    for k in range(3):
        line(d, box, [(0.690, 0.700), (0.870, 0.700)], col=(150, 132, 102), w=1, a=190)
    for k in range(3):
        x = 0.520 + k * 0.056
        line(d, box, [(x, 0.700), (x, 0.560)], col=(126, 108, 80), w=2, a=200)
        for j in range(4):
            lens(d, box, x + 0.010, 0.600 + j * 0.024, 1.3, 0.040, 0.012, col=(128, 148, 112), a=190)


def w_qin_rain_ghost(d, box):
    """抚动琴弦，遽觉座中风雨至；哦成诗句，应知窗外鬼神惊。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=140)
    poly(d, box, [(0.090, 0.740), (0.400, 0.740), (0.380, 0.700), (0.110, 0.700)],
         fill=(190, 152, 110), outline=(146, 114, 80), w=2, a=224)
    for k in range(5):
        line(d, box, [(0.130 + k * 0.052, 0.700), (0.130 + k * 0.046, 0.736)], col=(230, 222, 202), w=1, a=200)
    for k in range(4):
        line(d, box, [(0.100 + k * 0.030, 0.440), (0.170 + k * 0.030, 0.300)], col=(170, 178, 180), w=1, a=140)
        line(d, box, [(0.120 + k * 0.030, 0.440), (0.190 + k * 0.030, 0.320)], col=(190, 196, 198), w=1, a=110)
    for k in range(3):
        line(d, box, [(0.320 + k * 0.020, 0.660 - k * 0.010), (0.360 + k * 0.020, 0.600 - k * 0.010)], col=(150, 154, 152), w=1, a=160)
    poly(d, box, [(0.560, 0.700), (0.760, 0.700), (0.760, 0.520), (0.560, 0.520)],
         fill=(240, 234, 218), outline=(188, 182, 164), w=2, a=218)
    for k in range(3):
        line(d, box, [(0.580, 0.660 - k * 0.040), (0.740, 0.658 - k * 0.040)], col=(192, 184, 166), w=1, a=170)
    poly(d, box, [(0.830, 0.700), (0.900, 0.700), (0.900, 0.560), (0.830, 0.560)],
         fill=(176, 186, 180), outline=(128, 140, 134), w=2, a=205)
    ellipse(d, box, 0.862, 0.520, 0.030, 0.026, fill=(196, 204, 198), outline=(140, 150, 144), w=1, a=200)
    for k in range(2):
        line(d, box, [(0.836, 0.560), (0.836, 0.600)], col=(150, 160, 154), w=2, a=190)
def _bird(d, box, x, y, s=1.0, col=(206,182,120), beak=(196,160,90)):
    ellipse(d, box, x, y, 0.038 * s, 0.026 * s, fill=col, outline=(150, 130, 86), w=2, a=222)
    ellipse(d, box, x - 0.030 * s, y - 0.018 * s, 0.017 * s, 0.015 * s, fill=col, outline=(150, 130, 86), w=1, a=218)
    poly(d, box, [(x + 0.036 * s, y), (x + 0.062 * s, y + 0.006 * s), (x + 0.038 * s, y + 0.014 * s)],
         fill=beak, outline=None, w=0, a=215)
    poly(d, box, [(x - 0.008 * s, y + 0.020 * s), (x + 0.020 * s, y + 0.048 * s), (x + 0.006 * s, y + 0.026 * s)],
         fill=col, outline=(150, 130, 86), w=1, a=210)
    line(d, box, [(x - 0.006 * s, y + 0.024 * s), (x - 0.006 * s, y + 0.040 * s)], col=(150, 130, 86), w=1, a=190)


def w_red_purple(d, box):
    """红对紫，白对青，渔火对禅扃。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    ellipse(d, box, 0.140, 0.420, 0.070, 0.070, fill=(198, 96, 88), outline=(160, 72, 66), w=2, a=222)
    ellipse(d, box, 0.320, 0.470, 0.062, 0.062, fill=(150, 108, 160), outline=(118, 82, 128), w=2, a=218)
    ellipse(d, box, 0.140, 0.630, 0.056, 0.056, fill=(240, 238, 228), outline=(196, 194, 182), w=2, a=218)
    ellipse(d, box, 0.320, 0.640, 0.050, 0.050, fill=(120, 156, 152), outline=(88, 124, 120), w=2, a=216)
    poly(d, box, [(0.560, 0.700), (0.640, 0.700), (0.640, 0.640), (0.600, 0.612), (0.560, 0.640)],
         fill=(150, 130, 100), outline=(110, 92, 66), w=2, a=218)
    ellipse(d, box, 0.600, 0.596, 0.016, 0.010, fill=(214, 196, 150), outline=None, w=0, a=210)
    for k in range(3):
        line(d, box, [(0.560, 0.720 + k * 0.012), (0.640, 0.718 + k * 0.012)], col=(190, 174, 148), w=1, a=160 - k * 22)
    poly(d, box, [(0.700, 0.760), (0.920, 0.760), (0.920, 0.520), (0.700, 0.520)],
         fill=(186, 170, 142), outline=(140, 126, 102), w=2, a=214)
    poly(d, box, [(0.760, 0.740), (0.880, 0.740), (0.880, 0.560), (0.760, 0.560)],
         fill=(92, 76, 60), outline=(56, 46, 38), w=2, a=225)
    for k in range(3):
        line(d, box, [(0.700, 0.548 + k * 0.026), (0.780, 0.548 + k * 0.026)], col=(160, 148, 126), w=1, a=150 - k * 22)


def w_crane_turtle(d, box):
    """龟曳尾，鹤梳翎。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    # 龟
    ellipse(d, box, 0.220, 0.720, 0.090, 0.042, fill=(154, 168, 138), outline=(110, 124, 98), w=2, a=226)
    for k in range(3):
        ellipse(d, box, 0.220, 0.720, 0.058 - k * 0.016, 0.026 - k * 0.006, fill=None,
                outline=(128, 142, 112), w=1, a=170 - k * 40)
    ellipse(d, box, 0.322, 0.726, 0.026, 0.019, fill=(146, 160, 132), outline=(104, 118, 94), w=1, a=220)
    line(d, box, [(0.344, 0.722), (0.372, 0.716)], col=(96, 110, 88), w=2, a=200)
    poly(d, box, [(0.132, 0.726), (0.050, 0.760), (0.140, 0.740)], fill=(150, 164, 136), outline=(110, 124, 98), w=1, a=215)
    for k in range(2):
        line(d, box, [(0.176 + k * 0.070, 0.760), (0.172 + k * 0.070, 0.780)], col=(120, 134, 106), w=2, a=195)
    # 鹤
    body = (250, 248, 240)
    edge = (186, 186, 178)
    poly(d, box, [(0.560, 0.640), (0.700, 0.690), (0.720, 0.630), (0.640, 0.590), (0.570, 0.596)],
         fill=body, outline=edge, w=2, a=224)
    d.arc([P(box, 0.560, 0.600)[0], P(box, 0.560, 0.600)[1],
           P(box, 0.680, 0.720)[0], P(box, 0.680, 0.720)[1]], 190, 340, fill=(214, 214, 206, 220), width=8)
    neck = [(0.720, 0.640), (0.764, 0.560), (0.790, 0.480), (0.796, 0.410), (0.784, 0.360)]
    line(d, box, neck, col=body, w=7, a=225)
    line(d, box, neck, col=(206, 206, 198), w=2, a=170)
    ellipse(d, box, 0.780, 0.346, 0.021, 0.017, fill=body, outline=(160, 160, 152), w=2, a=222)
    poly(d, box, [(0.798, 0.344), (0.834, 0.352), (0.798, 0.358)], fill=(198, 160, 96), outline=(158, 124, 70), w=1, a=218)
    for k in range(2):
        line(d, box, [(0.572 + k * 0.026, 0.690), (0.566 + k * 0.026, 0.780)], col=(200, 150, 96), w=2, a=205)
    poly(d, box, [(0.640, 0.586), (0.690, 0.560), (0.664, 0.512), (0.622, 0.540)],
         fill=(240, 238, 230), outline=edge, w=1, a=206)
    for k in range(3):
        line(d, box, [(0.646, 0.556 - k * 0.020), (0.680, 0.540 - k * 0.020)], col=(204, 204, 196), w=1, a=175)


def w_moon_stars(d, box):
    """一轮秋夜月，几点晓天星。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    ellipse(d, box, 0.280, 0.420, 0.110, 0.110, fill=(244, 240, 220), outline=(204, 196, 170), w=2, a=228)
    for k in range(2):
        ellipse(d, box, 0.280, 0.420, 0.126 + k * 0.020, 0.126 + k * 0.020, fill=None,
                outline=(212, 206, 186), w=1, a=110 - k * 40)
    for (x, y, r) in ((0.600, 0.300, 0.010), (0.680, 0.380, 0.007), (0.760, 0.300, 0.012),
                      (0.840, 0.420, 0.008), (0.900, 0.330, 0.006), (0.640, 0.470, 0.005)):
        ellipse(d, box, x, y, r, r, fill=(226, 224, 208), outline=(160, 158, 142), w=1, a=215)
    for k in range(2):
        line(d, box, [(0.600, 0.520 + k * 0.020), (0.780, 0.516 + k * 0.020)], col=(210, 206, 190), w=1, a=140 - k * 30)
    for k in range(3):
        line(d, box, [(0.100, 0.700 + k * 0.016), (0.400, 0.696 + k * 0.016)], col=(196, 186, 162), w=1, a=150 - k * 26)


def w_four_books(d, box):
    """唐诗对汉史，释典对仙经。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    specs = [((0.100, 0.700), (232, 222, 198)), ((0.100, 0.560), (216, 200, 176)),
             ((0.520, 0.700), (206, 196, 176)), ((0.520, 0.560), (196, 190, 174))]
    for (x, y), col in specs:
        poly(d, box, [(x, y), (x + 0.280, y), (x + 0.280, y - 0.100), (x, y - 0.100)],
             fill=col, outline=(162, 152, 130), w=2, a=216)
        line(d, box, [(x + 0.016, y - 0.014), (x + 0.264, y - 0.014)], col=(180, 170, 148), w=1, a=190)
        line(d, box, [(x + 0.016, y - 0.082), (x + 0.264, y - 0.082)], col=(180, 170, 148), w=1, a=180)
        for k in range(3):
            line(d, box, [(x + 0.140 + k * 0.010, y - 0.020), (x + 0.140 + k * 0.010, y - 0.080)],
                 col=(176, 166, 144), w=9, a=170 - k * 22)
    for k in range(3):
        line(d, box, [(0.140, 0.780 + k * 0.010), (0.860, 0.776 + k * 0.010)], col=(200, 190, 166), w=1, a=150 - k * 24)


def w_drunk_sober(d, box):
    """晋士只知山简醉，楚人谁识屈原醒。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    # 醉者倚瓮
    ellipse(d, box, 0.330, 0.700, 0.046, 0.038, fill=(176, 158, 122), outline=(132, 116, 84), w=2, a=218)
    ellipse(d, box, 0.330, 0.680, 0.018, 0.010, fill=(92, 76, 58), outline=None, w=0, a=205)
    poly(d, box, [(0.180, 0.700), (0.286, 0.700), (0.268, 0.780), (0.198, 0.780)],
         fill=WASH["clay"], outline=(160, 140, 116), w=2, a=218)
    ellipse(d, box, 0.262, 0.686, 0.030, 0.032, fill=(236, 216, 190), outline=(190, 168, 142), w=2, a=224)
    ellipse(d, box, 0.266, 0.672, 0.031, 0.021, fill=(62, 56, 50), outline=None, w=0, a=222)
    line(d, box, [(0.216, 0.722), (0.160, 0.752)], col=WASH["clay"], w=5, a=215)
    ellipse(d, box, 0.146, 0.760, 0.022, 0.020, fill=(160, 176, 168), outline=(120, 136, 130), w=2, a=216)
    line(d, box, [(0.286, 0.712), (0.312, 0.700)], col=(160, 140, 116), w=4, a=208)
    # 醒者立
    figure(d, box, 0.660, 0.580, 0.92, hair=(58, 54, 48), robe=WASH["indigo"], hat=True)
    line(d, box, [(0.664, 0.640), (0.580, 0.672)], col=(148, 128, 98), w=3, a=212)
    for k in range(3):
        line(d, box, [(0.536, 0.540 + k * 0.026), (0.516, 0.500 + k * 0.026)], col=(206, 202, 186), w=1, a=140 - k * 22)


def w_stitch_paint(d, box):
    """倦绣佳人，慵把鸳鸯文作枕；吮毫画者，思将孔雀写为屏。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    poly(d, box, [(0.090, 0.730), (0.390, 0.730), (0.390, 0.650), (0.090, 0.650)],
         fill=(232, 216, 206), outline=(186, 168, 158), w=2, a=218)
    for k in range(2):
        ellipse(d, box, 0.190 + k * 0.100, 0.692, 0.022, 0.014, fill=(188, 150, 146), outline=(150, 116, 112), w=1, a=212)
        ellipse(d, box, 0.204 + k * 0.100, 0.688, 0.010, 0.008, fill=(212, 190, 168), outline=None, w=0, a=205)
    figure(d, box, 0.250, 0.570, 0.84, hair=(58, 54, 48), robe=WASH["rose"], hat=False)
    line(d, box, [(0.270, 0.610), (0.330, 0.650)], col=(148, 128, 98), w=2, a=205)
    line(d, box, [(0.336, 0.646), (0.356, 0.706)], col=(184, 180, 164), w=1, a=195)
    # 屏
    poly(d, box, [(0.540, 0.760), (0.940, 0.760), (0.940, 0.420), (0.540, 0.420)],
         fill=(238, 232, 214), outline=(184, 176, 156), w=3, a=218)
    for k in range(4):
        line(d, box, [(0.556, 0.444 + k * 0.016), (0.644, 0.442 + k * 0.016)], col=(196, 190, 170), w=1, a=140 - k * 22)
    # 孔雀：身、颈、冠、尾屏
    ellipse(d, box, 0.760, 0.690, 0.042, 0.030, fill=(112, 150, 152), outline=(76, 116, 118), w=2, a=224)
    neck = [(0.760, 0.672), (0.766, 0.620), (0.772, 0.576), (0.780, 0.540)]
    line(d, box, neck, col=(120, 158, 158), w=5, a=222)
    ellipse(d, box, 0.782, 0.526, 0.018, 0.015, fill=(128, 166, 164), outline=(84, 124, 124), w=2, a=220)
    poly(d, box, [(0.798, 0.524), (0.822, 0.530), (0.798, 0.536)], fill=(198, 160, 96), outline=None, w=0, a=215)
    for k in range(3):
        line(d, box, [(0.780, 0.512), (0.776 - k * 0.008, 0.492)], col=(96, 132, 132), w=1, a=190)
        ellipse(d, box, 0.776 - k * 0.008, 0.488, 0.006, 0.006, fill=(148, 178, 158), outline=None, w=0, a=200)
    fan_y = 0.660
    for k in range(9):
        ang = -1.30 + k * 0.325
        ex = 0.760 + 0.230 * math.cos(ang)
        ey = fan_y + 0.215 * math.sin(ang)
        line(d, box, [(0.760, fan_y), (ex, ey)], col=(120, 158, 148), w=2, a=205)
        ellipse(d, box, ex, ey, 0.013, 0.010, fill=(150, 182, 158), outline=(96, 132, 112), w=1, a=210)
        ellipse(d, box, ex, ey, 0.006, 0.005, fill=(92, 128, 120), outline=None, w=0, a=200)
    for k in range(2):
        line(d, box, [(0.748 + k * 0.022, 0.720), (0.744 + k * 0.022, 0.756)], col=(96, 132, 132), w=2, a=200)



def w_walk_sit(d, box):
    """行对坐，醉对醒，佩紫对纡青。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    figure(d, box, 0.180, 0.560, 0.86, robe=WASH["indigo"], hat=True)
    line(d, box, [(0.180, 0.620), (0.234, 0.660)], col=(148, 128, 98), w=3, a=210)
    line(d, box, [(0.234, 0.660), (0.264, 0.660)], col=(150, 110, 150), w=4, a=215)
    line(d, box, [(0.180, 0.700), (0.246, 0.780)], col=(104, 92, 76), w=3, a=200)
    figure(d, box, 0.470, 0.620, 0.86, robe=WASH["clay"], hat=True)
    poly(d, box, [(0.400, 0.700), (0.540, 0.700), (0.540, 0.744), (0.400, 0.744)],
         fill=(206, 190, 164), outline=(162, 148, 124), w=2, a=214)
    line(d, box, [(0.446, 0.660), (0.446, 0.700)], col=(150, 110, 150), w=4, a=212)
    line(d, box, [(0.494, 0.660), (0.494, 0.700)], col=(110, 148, 156), w=4, a=212)
    poly(d, box, [(0.660, 0.790), (0.940, 0.790), (0.940, 0.700), (0.660, 0.700)],
         fill=(210, 202, 180), outline=(166, 158, 136), w=1, a=198)
    ellipse(d, box, 0.740, 0.746, 0.040, 0.026, fill=(184, 166, 130), outline=(140, 124, 92), w=2, a=215)
    for k in range(4):
        line(d, box, [(0.700, 0.722 + k * 0.014), (0.780, 0.720 + k * 0.014)], col=(196, 186, 162), w=1, a=140 - k * 22)

def w_board_brush(d, box):
    """棋枰对笔架。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    poly(d, box, [(0.100, 0.740), (0.440, 0.740), (0.440, 0.470), (0.100, 0.470)],
         fill=(214, 192, 154), outline=(166, 146, 112), w=2, a=216)
    for k in range(5):
        line(d, box, [(0.150 + k * 0.062, 0.480), (0.150 + k * 0.062, 0.732)], col=(140, 124, 96), w=1, a=190)
        line(d, box, [(0.110, 0.520 + k * 0.052), (0.432, 0.520 + k * 0.052)], col=(140, 124, 96), w=1, a=190)
    for (x, y, c) in ((0.212, 0.572, (60, 56, 50)), (0.212, 0.624, (238, 234, 222)),
                      (0.336, 0.572, (238, 234, 222)), (0.398, 0.676, (60, 56, 50))):
        ellipse(d, box, x, y, 0.018, 0.018, fill=c, outline=(140, 132, 112), w=1, a=220)
    poly(d, box, [(0.600, 0.740), (0.900, 0.740), (0.880, 0.690), (0.620, 0.690)],
         fill=(176, 148, 108), outline=(134, 108, 78), w=2, a=220)
    for k in range(4):
        line(d, box, [(0.640, 0.690), (0.640, 0.740)], col=(160, 134, 98), w=1, a=195)
    for k in range(4):
        u = 0.660 + k * 0.062
        line(d, box, [(u, 0.690), (u + 0.010, 0.560)], col=(190, 176, 152), w=2, a=210)
        poly(d, box, [(u + 0.006, 0.560), (u + 0.018, 0.560), (u + 0.012, 0.520)],
             fill=(72, 66, 58), outline=(44, 40, 34), w=1, a=222)


def w_butterfly_dragon(d, box):
    """狂蛱蝶，小蜻蜓，水岸对沙汀。"""
    line(d, box, [(0.06, 0.700), (0.94, 0.700)], col=INK2, w=1, a=150)
    ellipse(d, box, 0.150, 0.700, 0.070, 0.024, fill=(206, 216, 212), outline=(166, 178, 174), w=1, a=205)
    for (bx, by) in ((0.230, 0.380), (0.330, 0.480)):
        for s_ in (-1, 1):
            ellipse(d, box, bx + s_ * 0.040, by - 0.026, 0.040, 0.030, fill=(232, 202, 148), outline=(180, 148, 96), w=2, a=214)
            ellipse(d, box, bx + s_ * 0.032, by + 0.026, 0.028, 0.022, fill=(226, 190, 132), outline=(176, 144, 94), w=1, a=208)
        ellipse(d, box, bx, by, 0.008, 0.032, fill=(86, 72, 56), outline=None, w=0, a=228)
        line(d, box, [(bx, by - 0.032), (bx + 0.018, by - 0.056)], col=INK2, w=1, a=200)
    ellipse(d, box, 0.700, 0.400, 0.011, 0.056, fill=(112, 148, 148), outline=(76, 112, 112), w=2, a=222)
    ellipse(d, box, 0.700, 0.336, 0.019, 0.016, fill=(128, 162, 162), outline=(84, 120, 120), w=1, a=218)
    for s_ in (-1, 1):
        for k in range(2):
            poly(d, box, [(0.700, 0.392 + k * 0.016), (0.700 + s_ * 0.116, 0.344 + k * 0.056),
                          (0.700 + s_ * 0.104, 0.386 + k * 0.056), (0.700 + s_ * 0.010, 0.402 + k * 0.016)],
                 fill=(222, 234, 232), outline=(168, 186, 184), w=1, a=190)
    for k in range(4):
        line(d, box, [(0.700 + k * 0.010, 0.456), (0.694 + k * 0.010, 0.520)], col=(112, 148, 148), w=1, a=190)
    for k in range(3):
        ellipse(d, box, 0.400 + k * 0.070, 0.720, 0.016, 0.006, fill=(208, 200, 176), outline=None, w=0, a=180)


def w_peak_stele(d, box):
    """天台孙绰赋，剑阁孟阳铭。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    poly(d, box, [(0.060, 0.780), (0.300, 0.290), (0.480, 0.780)], fill=(198, 194, 176), outline=(158, 154, 138), w=2, a=210)
    poly(d, box, [(0.150, 0.720), (0.300, 0.300), (0.420, 0.720)], fill=(210, 206, 190), outline=None, w=0, a=180)
    for k in range(3):
        line(d, box, [(0.330, 0.520 + k * 0.030), (0.400, 0.548 + k * 0.030)], col=(178, 174, 158), w=1, a=150 - k * 24)
    poly(d, box, [(0.210, 0.700), (0.270, 0.700), (0.270, 0.560), (0.240, 0.540), (0.210, 0.560)],
         fill=(180, 168, 144), outline=(136, 126, 106), w=2, a=220)
    for k in range(3):
        line(d, box, [(0.226, 0.660 - k * 0.026), (0.254, 0.658 - k * 0.026)], col=(150, 140, 120), w=1, a=170)
    poly(d, box, [(0.560, 0.780), (0.940, 0.780), (0.940, 0.500), (0.820, 0.470), (0.560, 0.500)],
         fill=(192, 190, 174), outline=(150, 148, 134), w=2, a=214)
    poly(d, box, [(0.700, 0.780), (0.800, 0.780), (0.800, 0.640), (0.750, 0.600), (0.700, 0.640)],
         fill=(126, 118, 102), outline=(88, 82, 70), w=2, a=224)
    for k in range(3):
        line(d, box, [(0.640, 0.520 + k * 0.020), (0.860, 0.516 + k * 0.020)], col=(166, 164, 148), w=1, a=150 - k * 24)
    for k in range(2):
        line(d, box, [(0.560, 0.740 + k * 0.014), (0.940, 0.736 + k * 0.014)], col=(178, 176, 160), w=1, a=140 - k * 30)


def w_goose_firefly(d, box):
    """传信子卿千里雁，照书车胤一囊萤。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    poly(d, box, [(0.300, 0.320), (0.420, 0.190), (0.480, 0.330), (0.360, 0.420)],
         fill=(238, 232, 214), outline=(196, 190, 172), w=2, a=216)
    line(d, box, [(0.240, 0.380), (0.300, 0.330)], col=(200, 194, 176), w=2, a=205)
    line(d, box, [(0.480, 0.330), (0.560, 0.300)], col=(200, 194, 176), w=2, a=200)
    poly(d, box, [(0.340, 0.360), (0.396, 0.376), (0.396, 0.412), (0.340, 0.396)],
         fill=(202, 190, 160), outline=(162, 150, 124), w=2, a=220)
    line(d, box, [(0.340, 0.396), (0.300, 0.404)], col=(162, 150, 124), w=1, a=200)
    for k in range(2):
        line(d, box, [(0.350, 0.300 - k * 0.020), (0.320, 0.270 - k * 0.020)], col=(206, 200, 182), w=1, a=150)
    poly(d, box, [(0.580, 0.720), (0.760, 0.720), (0.740, 0.560), (0.600, 0.560)],
         fill=(196, 182, 152), outline=(152, 140, 114), w=2, a=218)
    for k in range(4):
        ellipse(d, box, 0.620 + k * 0.034, 0.600 + (k % 2) * 0.026, 0.008, 0.008, fill=(226, 220, 150), outline=None, w=0, a=215)
    for k in range(3):
        line(d, box, [(0.640, 0.560), (0.646, 0.520 - k * 0.014)], col=(212, 206, 160), w=1, a=150)
    poly(d, box, [(0.820, 0.760), (0.930, 0.760), (0.930, 0.640), (0.820, 0.640)],
         fill=(240, 236, 220), outline=(192, 186, 168), w=2, a=216)
    for k in range(3):
        line(d, box, [(0.838, 0.710 - k * 0.022), (0.912, 0.708 - k * 0.022)], col=(192, 186, 168), w=1, a=170)


def w_cloud_star_water(d, box):
    """冉冉白云，夜半高遮千里月；澄澄碧水，宵中寒映一天星。"""
    line(d, box, [(0.06, 0.620), (0.94, 0.620)], col=INK2, w=1, a=150)
    ellipse(d, box, 0.640, 0.300, 0.070, 0.070, fill=(244, 240, 220), outline=(200, 194, 172), w=2, a=226)
    for k in range(3):
        cloud(d, box, seed=k + 3)
    for k in range(2):
        line(d, box, [(0.480, 0.360 + k * 0.030), (0.800, 0.354 + k * 0.030)], col=(208, 204, 190), w=2, a=150 - k * 40)
    poly(d, box, [(0.060, 0.760), (0.940, 0.760), (0.940, 0.620), (0.060, 0.620)],
         fill=(186, 204, 206), outline=(148, 168, 172), w=1, a=205)
    for k in range(4):
        line(d, box, [(0.120 + k * 0.030, 0.720 + k * 0.014), (0.780 + k * 0.030, 0.716 + k * 0.014)],
             col=(206, 222, 224), w=1, a=150 - k * 22)
    for k in range(5):
        ellipse(d, box, 0.240 + k * 0.120, 0.780, 0.008, 0.008, fill=(240, 236, 190), outline=None, w=0, a=215)

def w_birds_pair(d, box):
    """鹦鹉对鹡鸰。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    _bird(d, box, 0.330, 0.560, 1.5, col=(196, 208, 186), beak=(198, 156, 88))
    for k in range(3):
        poly(d, box, [(0.306, 0.520 - k * 0.014), (0.290, 0.470 - k * 0.014), (0.322, 0.500 - k * 0.014)],
             fill=(180, 206, 178), outline=(132, 160, 132), w=1, a=205)
    _bird(d, box, 0.700, 0.640, 1.1, col=(206, 190, 158), beak=(150, 128, 88))
    _bird(d, box, 0.780, 0.560, 0.9, col=(198, 182, 150), beak=(150, 128, 88))
    for k in range(3):
        line(d, box, [(0.120, 0.770 + k * 0.010), (0.900, 0.768 + k * 0.010)], col=(198, 190, 168), w=1, a=140 - k * 24)


def w_grasses(d, box):
    """黄茅对白荻，绿草对青萍。"""
    line(d, box, [(0.06, 0.760), (0.94, 0.760)], col=INK2, w=1, a=150)
    for k in range(6):
        x = 0.120 + k * 0.044
        line(d, box, [(x, 0.760), (x + 0.010, 0.480 + (k % 3) * 0.020)], col=(196, 180, 134), w=2, a=200)
        poly(d, box, [(x + 0.006, 0.480 + (k % 3) * 0.020), (x + 0.018, 0.430 + (k % 3) * 0.020), (x - 0.004, 0.440 + (k % 3) * 0.020)],
             fill=(214, 196, 146), outline=(168, 150, 108), w=1, a=210)
    for k in range(5):
        x = 0.360 + k * 0.044
        line(d, box, [(x, 0.760), (x + 0.006, 0.500)], col=(196, 194, 176), w=2, a=200)
        for j in range(3):
            line(d, box, [(x + 0.006, 0.500), (x - 0.020 + j * 0.018, 0.440 + j * 0.010)], col=(228, 226, 212), w=1, a=180)
    for k in range(3):
        line(d, box, [(0.600, 0.760 + k * 0.014), (0.930, 0.756 + k * 0.014)], col=(120, 150, 108), w=2, a=185 - k * 22)
        for j in range(4):
            line(d, box, [(0.640 + j * 0.070, 0.760 + k * 0.014), (0.646 + j * 0.070, 0.700 + k * 0.014)],
                 col=(124, 152, 112), w=1, a=170)
    for k in range(5):
        ellipse(d, box, 0.660 + (k % 3) * 0.050, 0.740 + (k // 3) * 0.020, 0.014, 0.009,
                fill=(150, 184, 140), outline=(112, 146, 106), w=1, a=195)


def w_wind_rain_bell(d, box):
    """风绕铎，雨淋铃。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    poly(d, box, [(0.190, 0.340), (0.310, 0.340), (0.290, 0.480), (0.210, 0.480)],
         fill=(184, 164, 118), outline=(138, 120, 84), w=2, a=224)
    line(d, box, [(0.250, 0.340), (0.250, 0.300)], col=(138, 120, 84), w=2, a=205)
    ellipse(d, box, 0.250, 0.492, 0.020, 0.012, fill=(150, 132, 96), outline=None, w=0, a=210)
    for k in range(4):
        line(d, box, [(0.060 + k * 0.010, 0.380 + k * 0.046), (0.160 + k * 0.010, 0.372 + k * 0.046)],
             col=(190, 202, 202), w=2, a=150 - k * 22)
    poly(d, box, [(0.620, 0.340), (0.740, 0.340), (0.720, 0.480), (0.640, 0.480)],
         fill=(176, 168, 128), outline=(132, 126, 92), w=2, a=222)
    line(d, box, [(0.680, 0.340), (0.680, 0.300)], col=(132, 126, 92), w=2, a=205)
    ellipse(d, box, 0.680, 0.492, 0.020, 0.012, fill=(146, 138, 104), outline=None, w=0, a=210)
    for k in range(5):
        line(d, box, [(0.500 + k * 0.040, 0.330 + k * 0.020), (0.518 + k * 0.040, 0.420 + k * 0.020)],
             col=(150, 176, 190), w=1, a=170 - k * 18)


def w_lotus_willow(d, box):
    """渚莲千朵白，岸柳两行青。"""
    line(d, box, [(0.06, 0.640), (0.94, 0.640)], col=INK2, w=1, a=150)
    poly(d, box, [(0.060, 0.700), (0.520, 0.700), (0.520, 0.640), (0.060, 0.640)],
         fill=(192, 210, 212), outline=(154, 174, 178), w=1, a=200)
    for k in range(3):
        cx = 0.140 + k * 0.130
        line(d, box, [(cx, 0.690), (cx + 0.004, 0.520)], col=(140, 160, 120), w=2, a=200)
        for j in range(5):
            ang = 2 * math.pi * j / 5 - 1.4
            poly(d, box, [(cx, 0.512), (cx + 0.048 * math.cos(ang), 0.512 - 0.052 * math.sin(ang) - 0.010),
                          (cx + 0.030 * math.cos(ang + 0.4), 0.520 - 0.030 * math.sin(ang + 0.4))],
                 fill=(244, 242, 234), outline=(200, 198, 188), w=1, a=212)
        ellipse(d, box, cx, 0.512, 0.010, 0.008, fill=(204, 184, 128), outline=None, w=0, a=210)
    poly(d, box, [(0.560, 0.790), (0.940, 0.790), (0.940, 0.700), (0.560, 0.700)],
         fill=(204, 198, 176), outline=(164, 158, 138), w=1, a=198)
    for row in range(2):
        base = 0.740 + row * 0.040
        for k in range(4):
            x = 0.590 + k * 0.090
            line(d, box, [(x, base), (x, 0.440 - row * 0.020)], col=(122, 140, 104), w=2, a=205)
            for j in range(3):
                lens(d, box, x + 0.014, 0.500 + j * 0.040 - row * 0.020, 1.35, 0.052, 0.013, col=(126, 154, 112), a=195)
    for k in range(3):
        ellipse(d, box, 0.620 + k * 0.120, 0.790, 0.016, 0.007, fill=(198, 192, 168), outline=None, w=0, a=180)


def w_auspice(d, box):
    """汉代宫中生秀柞，尧时阶畔长祥蓂。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    line(d, box, [(0.180, 0.790), (0.176, 0.520), (0.120, 0.470)], col=(126, 112, 86), w=3, a=212)
    line(d, box, [(0.250, 0.790), (0.256, 0.560), (0.310, 0.510)], col=(126, 112, 86), w=3, a=208)
    for (cx, cy) in ((0.124, 0.462), (0.316, 0.502), (0.216, 0.480)):
        ellipse(d, box, cx, cy, 0.048, 0.040, fill=(176, 192, 160), outline=(128, 146, 118), w=2, a=214)
    for k in range(4):
        lens(d, box, 0.140 + k * 0.048, 0.560 + k * 0.010, 0.6, 0.040, 0.015, col=(190, 186, 148), a=190)
    poly(d, box, [(0.560, 0.790), (0.940, 0.790), (0.940, 0.740), (0.560, 0.740)],
         fill=(206, 200, 180), outline=(166, 160, 140), w=1, a=198)
    for k in range(3):
        x = 0.600 + k * 0.100
        line(d, box, [(x, 0.744), (x + 0.006, 0.560)], col=(128, 146, 110), w=2, a=205)
        for j in range(3):
            ellipse(d, box, x + 0.006, 0.600 + j * 0.036, 0.016, 0.011, fill=(148, 178, 130), outline=(108, 138, 100), w=1, a=200)
        for j in range(3):
            line(d, box, [(x + 0.006, 0.720 - j * 0.020), (x + 0.030, 0.700 - j * 0.020)], col=(196, 186, 148), w=1, a=180)


def w_chess_paint(d, box):
    """一枰决胜，棋子分黑白；半幅通灵，画色间丹青。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    poly(d, box, [(0.090, 0.740), (0.430, 0.740), (0.430, 0.520), (0.090, 0.520)],
         fill=(214, 192, 154), outline=(166, 146, 112), w=2, a=216)
    for k in range(5):
        line(d, box, [(0.140 + k * 0.062, 0.530), (0.140 + k * 0.062, 0.732)], col=(140, 124, 96), w=1, a=190)
        line(d, box, [(0.100, 0.560 + k * 0.042), (0.420, 0.560 + k * 0.042)], col=(140, 124, 96), w=1, a=190)
    for (x, y, c) in ((0.170, 0.600, (58, 54, 48)), (0.234, 0.648, (240, 236, 224)),
                      (0.296, 0.600, (58, 54, 48)), (0.360, 0.690, (240, 236, 224)),
                      (0.234, 0.690, (58, 54, 48))):
        ellipse(d, box, x, y, 0.020, 0.020, fill=c, outline=(140, 132, 112), w=1, a=222)
    poly(d, box, [(0.540, 0.760), (0.940, 0.760), (0.940, 0.500), (0.540, 0.500)],
         fill=(238, 232, 216), outline=(186, 178, 158), w=3, a=214)
    poly(d, box, [(0.580, 0.720), (0.740, 0.720), (0.740, 0.580), (0.580, 0.580)],
         fill=(198, 104, 96), outline=(158, 78, 72), w=2, a=214)
    poly(d, box, [(0.740, 0.720), (0.900, 0.720), (0.900, 0.580), (0.740, 0.580)],
         fill=(120, 168, 164), outline=(88, 130, 126), w=2, a=212)
    poly(d, box, [(0.580, 0.580), (0.740, 0.580), (0.740, 0.520), (0.580, 0.520)],
         fill=(178, 198, 170), outline=(134, 156, 128), w=2, a=206)
    poly(d, box, [(0.740, 0.580), (0.900, 0.580), (0.900, 0.520), (0.740, 0.520)],
         fill=(232, 190, 130), outline=(186, 150, 98), w=2, a=208)

def _arrow(d, box, x, y, up=True, col=(150, 132, 104)):
    if up:
        line(d, box, [(x, y + 0.070), (x, y - 0.070)], col=col, w=2, a=205)
        poly(d, box, [(x, y - 0.086), (x - 0.018, y - 0.050), (x + 0.018, y - 0.050)], fill=col, outline=None, w=0, a=210)
    else:
        line(d, box, [(x, y - 0.070), (x, y + 0.070)], col=col, w=2, a=205)
        poly(d, box, [(x, y + 0.086), (x - 0.018, y + 0.050), (x + 0.018, y + 0.050)], fill=col, outline=None, w=0, a=210)


def w_new_old(d, box):
    """新对旧，降对升。"""
    line(d, box, [(0.06, 0.760), (0.94, 0.760)], col=INK2, w=1, a=150)
    for k in range(2):
        poly(d, box, [(0.090 + k * 0.022, 0.740 - k * 0.030), (0.310 + k * 0.022, 0.736 - k * 0.030),
                      (0.310 + k * 0.022, 0.660 - k * 0.030), (0.090 + k * 0.022, 0.664 - k * 0.030)],
             fill=(240, 236, 220), outline=(196, 190, 172), w=2, a=214)
        for j in range(2):
            line(d, box, [(0.106 + k * 0.022, 0.708 - k * 0.030 - j * 0.018), (0.294 + k * 0.022, 0.706 - k * 0.030 - j * 0.018)],
                 col=(200, 194, 176), w=1, a=160)
    poly(d, box, [(0.560, 0.740), (0.780, 0.744), (0.792, 0.668), (0.566, 0.600)],
         fill=(212, 198, 166), outline=(168, 156, 128), w=2, a=216)
    for k in range(3):
        line(d, box, [(0.600 + k * 0.060, 0.706 - k * 0.014), (0.600 + k * 0.060, 0.640 - k * 0.010)],
             col=(178, 166, 138), w=1, a=170)
    _arrow(d, box, 0.420, 0.430, up=False, col=(176, 128, 108))
    _arrow(d, box, 0.860, 0.430, up=True, col=(120, 148, 128))


def w_dog_eagle(d, box):
    """白犬对苍鹰。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    ellipse(d, box, 0.200, 0.660, 0.094, 0.048, fill=(244, 240, 226), outline=(188, 184, 166), w=2, a=224)
    ellipse(d, box, 0.312, 0.628, 0.038, 0.032, fill=(244, 240, 226), outline=(188, 184, 166), w=2, a=222)
    poly(d, box, [(0.300, 0.606), (0.306, 0.578), (0.322, 0.604)], fill=(226, 220, 204), outline=(188, 184, 166), w=1, a=212)
    poly(d, box, [(0.332, 0.604), (0.348, 0.578), (0.352, 0.608)], fill=(226, 220, 204), outline=(188, 184, 166), w=1, a=208)
    ellipse(d, box, 0.340, 0.626, 0.008, 0.007, fill=(60, 56, 50), outline=None, w=0, a=220)
    ellipse(d, box, 0.352, 0.636, 0.008, 0.006, fill=(70, 66, 58), outline=None, w=0, a=215)
    for k in range(4):
        line(d, box, [(0.150 + k * 0.050, 0.706), (0.148 + k * 0.050, 0.778)], col=(190, 186, 168), w=2, a=200)
    line(d, box, [(0.108, 0.640), (0.076, 0.594)], col=(190, 186, 168), w=3, a=205)
    # 苍鹰：展翅 + 羽尖
    poly(d, box, [(0.700, 0.470), (0.600, 0.392), (0.612, 0.366), (0.706, 0.436)], fill=(126, 130, 124), outline=(84, 88, 84), w=2, a=218)
    poly(d, box, [(0.700, 0.470), (0.812, 0.366), (0.836, 0.396), (0.712, 0.444)], fill=(126, 130, 124), outline=(84, 88, 84), w=2, a=218)
    for k in range(3):
        line(d, box, [(0.618 + k * 0.028, 0.386 + k * 0.010), (0.606 + k * 0.028, 0.350 + k * 0.006)],
             col=(92, 96, 92), w=1, a=175)
        line(d, box, [(0.796 + k * 0.024, 0.390 + k * 0.010), (0.812 + k * 0.024, 0.352 + k * 0.006)],
             col=(92, 96, 92), w=1, a=175)
    ellipse(d, box, 0.702, 0.500, 0.038, 0.030, fill=(118, 122, 116), outline=(80, 84, 80), w=2, a=222)
    ellipse(d, box, 0.742, 0.462, 0.021, 0.018, fill=(132, 136, 130), outline=(86, 90, 86), w=1, a=220)
    poly(d, box, [(0.758, 0.456), (0.782, 0.462), (0.758, 0.468)], fill=(198, 162, 90), outline=None, w=0, a=214)
    poly(d, box, [(0.684, 0.520), (0.694, 0.572), (0.708, 0.556), (0.702, 0.520)], fill=(110, 114, 110), outline=(78, 82, 78), w=1, a=210)

def w_cap_staff_water(d, box):
    """葛巾对藜杖，涧水对池冰。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    poly(d, box, [(0.120, 0.470), (0.220, 0.420), (0.320, 0.470), (0.290, 0.512), (0.150, 0.512)],
         fill=(196, 184, 152), outline=(150, 140, 114), w=2, a=218)
    for k in range(3):
        line(d, box, [(0.150 + k * 0.010, 0.492), (0.290 + k * 0.010, 0.492)], col=(172, 162, 132), w=1, a=175)
    line(d, box, [(0.130, 0.620), (0.170, 0.300)], col=(150, 130, 96), w=3, a=218)
    for k in range(3):
        line(d, box, [(0.166, 0.380 + k * 0.026), (0.192, 0.360 + k * 0.026)], col=(150, 130, 96), w=2, a=195)
    poly(d, box, [(0.560, 0.760), (0.720, 0.760), (0.700, 0.620), (0.580, 0.620)],
         fill=(196, 214, 218), outline=(154, 174, 180), w=2, a=214)
    for k in range(3):
        line(d, box, [(0.580, 0.700 + k * 0.020), (0.690, 0.698 + k * 0.020)], col=(176, 196, 202), w=1, a=150 - k * 24)
    poly(d, box, [(0.780, 0.760), (0.930, 0.760), (0.930, 0.690), (0.780, 0.690)],
         fill=(210, 228, 232), outline=(158, 180, 186), w=2, a=216)
    for k in range(2):
        line(d, box, [(0.800 + k * 0.040, 0.700), (0.840 + k * 0.040, 0.752)], col=(178, 202, 208), w=2, a=190)


def w_nets(d, box):
    """张兔网，挂鱼罾。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    # 兔网：两根立柱 + 网格 + 小兔
    for x in (0.108, 0.316):
        line(d, box, [(x, 0.782), (x, 0.400)], col=(146, 126, 92), w=3, a=212)
    rect = (0.108, 0.400, 0.316, 0.778)
    for k in range(5):
        xx = rect[0] + (rect[2] - rect[0]) * k / 4.0
        line(d, box, [(xx, rect[1]), (xx, rect[3])], col=(206, 200, 180), w=1, a=165 - abs(2 - k) * 14)
    for k in range(6):
        yy = rect[1] + (rect[3] - rect[1]) * k / 5.0
        line(d, box, [(rect[0], yy), (rect[2], yy)], col=(206, 200, 180), w=1, a=int(165 - abs(2.5 - k) * 12))
    ellipse(d, box, 0.214, 0.706, 0.030, 0.020, fill=(232, 226, 208), outline=(190, 184, 166), w=1, a=200)
    ellipse(d, box, 0.238, 0.690, 0.014, 0.012, fill=(236, 230, 212), outline=(190, 184, 166), w=1, a=200)
    poly(d, box, [(0.240, 0.676), (0.245, 0.652), (0.252, 0.678)], fill=(226, 220, 202), outline=(190, 184, 166), w=1, a=195)
    # 鱼罾：支杆 + 方口网 + 吊绳
    line(d, box, [(0.760, 0.780), (0.700, 0.440)], col=(146, 126, 92), w=3, a=212)
    poly(d, box, [(0.600, 0.470), (0.880, 0.470), (0.830, 0.610), (0.650, 0.610)],
         fill=(222, 216, 196), outline=(176, 170, 150), w=2, a=206)
    for k in range(5):
        line(d, box, [(0.612 + k * 0.048, 0.474), (0.660 + k * 0.038, 0.606)], col=(188, 182, 162), w=1, a=170)
    for k in range(3):
        line(d, box, [(0.596 + k * 0.010, 0.500 + k * 0.044), (0.856 - k * 0.006, 0.500 + k * 0.044)],
             col=(188, 182, 162), w=1, a=165 - k * 22)
    line(d, box, [(0.700, 0.440), (0.740, 0.468)], col=(146, 126, 92), w=1, a=195)
    ellipse(d, box, 0.706, 0.642, 0.030, 0.014, fill=(188, 162, 126), outline=(146, 122, 90), w=1, a=212)

def w_small_big_bird(d, box):
    """燕雀对鹍鹏。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    line(d, box, [(0.230, 0.780), (0.226, 0.540), (0.150, 0.478)], col=(112, 94, 70), w=4, a=214)
    line(d, box, [(0.226, 0.600), (0.300, 0.560)], col=(112, 94, 70), w=3, a=205)
    lens(d, box, 0.180, 0.520, 0.3, 0.038, 0.014, col=(150, 166, 128), a=190)
    lens(d, box, 0.286, 0.556, 1.9, 0.038, 0.014, col=(150, 166, 128), a=190)
    _bird(d, box, 0.196, 0.492, 0.9, col=(198, 178, 146), beak=(150, 128, 88))
    _bird(d, box, 0.300, 0.556, 0.8, col=(190, 172, 142), beak=(150, 128, 88))
    for s_ in (-1, 1):
        poly(d, box, [(0.660, 0.470), (0.760 + s_ * 0.150, 0.300), (0.780 + s_ * 0.070, 0.460),
                      (0.760 + s_ * 0.040, 0.500)], fill=(158, 164, 156), outline=(112, 118, 112), w=2, a=214)
    for k in range(3):
        line(d, box, [(0.700 + s_ * 0 - 0.020 + k * 0.016, 0.360 + k * 0.030), (0.680 + k * 0.012, 0.330 + k * 0.028)],
             col=(120, 126, 120), w=1, a=170)
    ellipse(d, box, 0.740, 0.490, 0.048, 0.032, fill=(150, 156, 148), outline=(108, 114, 108), w=2, a=220)
    poly(d, box, [(0.708, 0.520), (0.724, 0.580), (0.742, 0.578), (0.744, 0.518)], fill=(140, 146, 138), outline=None, w=0, a=200)
    ellipse(d, box, 0.796, 0.462, 0.022, 0.018, fill=(162, 168, 160), outline=(112, 118, 112), w=1, a=216)
    poly(d, box, [(0.814, 0.458), (0.842, 0.464), (0.814, 0.470)], fill=(198, 162, 90), outline=None, w=0, a=212)


def w_loom_screen(d, box):
    """织锦逐梭成舞凤，画屏误笔作飞蝇。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    for k in range(3):
        line(d, box, [(0.120, 0.760 - k * 0.070), (0.440, 0.756 - k * 0.070)], col=(150, 130, 96), w=2, a=205)
    for k in range(4):
        line(d, box, [(0.140 + k * 0.076, 0.700), (0.140 + k * 0.076, 0.780)], col=(168, 146, 110), w=2, a=195)
    poly(d, box, [(0.150, 0.680), (0.408, 0.680), (0.408, 0.600), (0.150, 0.600)],
         fill=(212, 174, 154), outline=(170, 134, 116), w=2, a=214)
    for k in range(2):
        poly(d, box, [(0.210 + k * 0.060, 0.640), (0.270 + k * 0.060, 0.616), (0.240 + k * 0.060, 0.660)],
             fill=(188, 148, 132), outline=None, w=0, a=205)
        line(d, box, [(0.240 + k * 0.060, 0.640), (0.262 + k * 0.060, 0.600)], col=(176, 138, 120), w=1, a=195)
    ellipse(d, box, 0.426, 0.640, 0.012, 0.008, fill=(160, 130, 104), outline=None, w=0, a=200)
    poly(d, box, [(0.560, 0.760), (0.940, 0.760), (0.940, 0.460), (0.560, 0.460)],
         fill=(238, 234, 218), outline=(186, 180, 160), w=3, a=216)
    ellipse(d, box, 0.760, 0.600, 0.016, 0.013, fill=(70, 66, 58), outline=None, w=0, a=215)
    for s_ in (-1, 1):
        ellipse(d, box, 0.760 + s_ * 0.024, 0.588, 0.016, 0.010, fill=(190, 200, 208), outline=(150, 160, 168), w=1, a=160)
    for k in range(3):
        line(d, box, [(0.580, 0.480 + k * 0.020), (0.680, 0.478 + k * 0.020)], col=(192, 186, 168), w=1, a=140 - k * 22)


def w_scholar_monk(d, box):
    """儒对士，佛对僧。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    figure(d, box, 0.250, 0.580, 0.92, robe=WASH["indigo"], hat=True)
    poly(d, box, [(0.300, 0.660), (0.340, 0.636), (0.338, 0.672), (0.300, 0.690)],
         fill=(238, 232, 216), outline=(192, 186, 168), w=1, a=212)
    line(d, box, [(0.250, 0.650), (0.306, 0.664)], col=(148, 128, 98), w=3, a=205)
    figure(d, box, 0.700, 0.560, 0.92, hair=(58, 54, 48), robe=WASH["clay"], hat=False)
    line(d, box, [(0.680, 0.620), (0.700, 0.660)], col=(148, 128, 98), w=3, a=205)
    line(d, box, [(0.720, 0.620), (0.700, 0.660)], col=(148, 128, 98), w=3, a=205)
    for k in range(3):
        line(d, box, [(0.690 + k * 0.012, 0.600), (0.700 + k * 0.012, 0.700)], col=(206, 200, 184), w=1, a=120)


def w_face_heart_friend(d, box):
    """面友对心朋。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    figure(d, box, 0.180, 0.620, 0.80, robe=WASH["clay"], hat=True)
    figure(d, box, 0.330, 0.620, 0.80, robe=WASH["indigo"], hat=True)
    line(d, box, [(0.240, 0.660), (0.264, 0.646)], col=(148, 128, 98), w=3, a=210)
    line(d, box, [(0.272, 0.660), (0.290, 0.646)], col=(148, 128, 98), w=3, a=205)
    for k in range(2):
        line(d, box, [(0.400, 0.560 + k * 0.020), (0.450, 0.540 + k * 0.020)], col=(206, 198, 180), w=1, a=140)
    figure(d, box, 0.600, 0.620, 0.80, robe=WASH["indigo"], hat=True)
    figure(d, box, 0.750, 0.620, 0.80, robe=WASH["rose"], hat=True)
    line(d, box, [(0.660, 0.650), (0.690, 0.650)], col=(148, 128, 98), w=3, a=212)
    ellipse(d, box, 0.690, 0.560, 0.026, 0.024, fill=(198, 128, 122), outline=(150, 96, 92), w=2, a=220)
    for k in range(3):
        line(d, box, [(0.680 + k * 0.010, 0.530), (0.674 + k * 0.010, 0.502)], col=(206, 160, 152), w=1, a=150)


def w_season_night(d, box):
    """春残对夏老，夜寝对晨兴。"""
    line(d, box, [(0.06, 0.706), (0.94, 0.706)], col=INK2, w=1, a=150)
    line(d, box, [(0.300, 0.770), (0.298, 0.520)], col=(124, 106, 78), w=4, a=210)
    for k in range(3):
        line(d, box, [(0.298, 0.600 + k * 0.060), (0.330, 0.586 + k * 0.060)], col=(124, 106, 78), w=2, a=200)
        lens(d, box, 0.336, 0.578 + k * 0.060, 1.0, 0.040, 0.014, col=(178, 168, 136), a=190)
    for k in range(3):
        lens(d, box, 0.150 + k * 0.058, 0.700 + (k % 2) * 0.014, 1.2, 0.026, 0.010, col=(202, 176, 156), a=195)
    poly(d, box, [(0.520, 0.706), (0.700, 0.706), (0.700, 0.560), (0.520, 0.560)],
         fill=(214, 202, 182), outline=(170, 158, 140), w=2, a=212)
    for k in range(2):
        poly(d, box, [(0.530, 0.706 - k * 0.030), (0.690, 0.706 - k * 0.030), (0.678, 0.660 - k * 0.030), (0.542, 0.660 - k * 0.030)],
             fill=(232, 224, 208), outline=(182, 174, 158), w=1, a=206)
    for k in range(2):
        line(d, box, [(0.520, 0.600 - k * 0.020), (0.470, 0.560 - k * 0.020)], col=(170, 158, 140), w=2, a=200)
    figure(d, box, 0.850, 0.660, 0.78, robe=WASH["moon"], hat=True)
    for k in range(3):
        line(d, box, [(0.800, 0.500 + k * 0.024), (0.866, 0.474 + k * 0.024)], col=(212, 206, 190), w=1, a=145 - k * 24)
    for k in range(2):
        line(d, box, [(0.800, 0.560 + k * 0.030), (0.470, 0.700)], col=(214, 208, 192), w=1, a=110)


def w_horse_peng(d, box):
    """千里马，九霄鹏。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    ellipse(d, box, 0.196, 0.664, 0.090, 0.048, fill=(190, 168, 130), outline=(142, 122, 88), w=2, a=222)
    poly(d, box, [(0.264, 0.640), (0.316, 0.586), (0.336, 0.604), (0.290, 0.664)],
         fill=(186, 164, 126), outline=(142, 122, 88), w=2, a=218)
    poly(d, box, [(0.316, 0.580), (0.372, 0.566), (0.378, 0.596), (0.338, 0.612)],
         fill=(192, 170, 132), outline=(142, 122, 88), w=2, a=218)
    poly(d, box, [(0.324, 0.578), (0.316, 0.552), (0.334, 0.570)], fill=(150, 130, 96), outline=None, w=0, a=210)
    ellipse(d, box, 0.358, 0.582, 0.007, 0.007, fill=(58, 54, 48), outline=None, w=0, a=222)
    for k in range(4):
        line(d, box, [(0.146 + k * 0.044, 0.702), (0.142 + k * 0.044, 0.778)], col=(142, 122, 88), w=3, a=206)
    poly(d, box, [(0.112, 0.646), (0.068, 0.706), (0.082, 0.736)], fill=(184, 162, 124), outline=(142, 122, 88), w=2, a=206)
    poly(d, box, [(0.290, 0.640), (0.300, 0.560), (0.288, 0.556)], fill=(160, 138, 102), outline=None, w=0, a=200)
    for s_ in (-1, 1):
        poly(d, box, [(0.660, 0.474), (0.700 + s_ * 0.104, 0.330), (0.716 + s_ * 0.092, 0.374),
                      (0.676 + s_ * 0.078, 0.470)], fill=(166, 170, 162), outline=(114, 118, 112), w=2, a=214)
    ellipse(d, box, 0.706, 0.492, 0.046, 0.030, fill=(152, 158, 150), outline=(110, 116, 110), w=2, a=220)
    ellipse(d, box, 0.760, 0.458, 0.022, 0.018, fill=(164, 170, 162), outline=(112, 118, 112), w=1, a=216)
    poly(d, box, [(0.778, 0.454), (0.806, 0.460), (0.778, 0.466)], fill=(198, 162, 90), outline=None, w=0, a=212)
    poly(d, box, [(0.680, 0.520), (0.692, 0.574), (0.708, 0.570), (0.708, 0.516)], fill=(142, 148, 140), outline=None, w=0, a=206)


def w_cloud_rise(d, box):
    """霞蔚对云蒸。"""
    line(d, box, [(0.06, 0.700), (0.94, 0.700)], col=INK2, w=1, a=150)
    for k in range(3):
        ellipse(d, box, 0.160 + k * 0.060, 0.560 - (k % 2) * 0.040, 0.070, 0.040, fill=(228, 200, 190), outline=(196, 168, 158), w=1, a=185)
    for k in range(3):
        ellipse(d, box, 0.300 - k * 0.050, 0.520 + k * 0.026, 0.060, 0.034, fill=(238, 214, 200), outline=(202, 178, 164), w=1, a=175)
    for k in range(4):
        ellipse(d, box, 0.620 + k * 0.070, 0.620 + (k % 2) * 0.050, 0.060, 0.034, fill=(222, 226, 220), outline=(184, 190, 184), w=1, a=180)
    for k in range(3):
        ellipse(d, box, 0.660 + k * 0.070, 0.480 - k * 0.030, 0.054, 0.030, fill=(232, 234, 228), outline=(190, 194, 188), w=1, a=172)
    for k in range(3):
        line(d, box, [(0.640 + k * 0.040, 0.400 + k * 0.020), (0.650 + k * 0.040, 0.340 + k * 0.020)], col=(172, 182, 178), w=1, a=140)


def w_snow_thaw(d, box):
    """寒堆阴岭雪，春泮水池冰。"""
    line(d, box, [(0.06, 0.720), (0.94, 0.720)], col=INK2, w=1, a=150)
    poly(d, box, [(0.070, 0.720), (0.180, 0.420), (0.320, 0.720)], fill=(190, 196, 190), outline=(150, 158, 152), w=2, a=212)
    poly(d, box, [(0.110, 0.640), (0.180, 0.430), (0.240, 0.640)], fill=(236, 238, 234), outline=(196, 200, 194), w=1, a=215)
    for k in range(3):
        line(d, box, [(0.140 + k * 0.030, 0.620 + k * 0.014), (0.250 + k * 0.026, 0.610 + k * 0.014)], col=(214, 218, 212), w=1, a=170)
    poly(d, box, [(0.480, 0.780), (0.940, 0.780), (0.940, 0.720), (0.480, 0.720)],
         fill=(206, 222, 226), outline=(166, 186, 192), w=1, a=212)
    for k in range(3):
        poly(d, box, [(0.500 + k * 0.130, 0.776), (0.560 + k * 0.130, 0.776), (0.576 + k * 0.130, 0.726),
                      (0.520 + k * 0.130, 0.730)], fill=(228, 238, 240), outline=(184, 200, 206), w=1, a=205)
    for k in range(3):
        line(d, box, [(0.560 + k * 0.060, 0.760), (0.566 + k * 0.060, 0.740)], col=(192, 208, 212), w=1, a=160)


def w_square_rule(d, box):
    """规对矩，墨对绳。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    ellipse(d, box, 0.190, 0.620, 0.070, 0.070, fill=None, outline=(150, 130, 96), w=2, a=214)
    line(d, box, [(0.190, 0.620), (0.250, 0.560)], col=(150, 130, 96), w=2, a=210)
    line(d, box, [(0.250, 0.560), (0.290, 0.700)], col=(150, 130, 96), w=2, a=205)
    ellipse(d, box, 0.190, 0.620, 0.008, 0.008, fill=(120, 104, 76), outline=None, w=0, a=210)
    poly(d, box, [(0.360, 0.760), (0.480, 0.760), (0.480, 0.740), (0.376, 0.740), (0.376, 0.600), (0.360, 0.600)],
         fill=(176, 156, 120), outline=(134, 116, 86), w=2, a=218)
    poly(d, box, [(0.560, 0.700), (0.660, 0.700), (0.660, 0.560), (0.560, 0.560)],
         fill=(196, 176, 138), outline=(150, 132, 100), w=2, a=216)
    line(d, box, [(0.600, 0.700), (0.608, 0.560)], col=(120, 104, 76), w=2, a=205)
    line(d, box, [(0.700, 0.560), (0.860, 0.560)], col=(96, 92, 84), w=2, a=215)
    ellipse(d, box, 0.714, 0.560, 0.020, 0.016, fill=(140, 120, 88), outline=(104, 88, 64), w=1, a=216)
    line(d, box, [(0.860, 0.560), (0.880, 0.680)], col=(120, 116, 104), w=1, a=200)


def w_chant(d, box):
    """吟哦对讽咏。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    figure(d, box, 0.220, 0.600, 0.88, robe=WASH["indigo"], hat=True)
    poly(d, box, [(0.260, 0.660), (0.300, 0.646), (0.300, 0.678), (0.262, 0.690)],
         fill=(238, 232, 216), outline=(192, 186, 168), w=1, a=210)
    for k in range(2):
        line(d, box, [(0.170, 0.540 + k * 0.020), (0.130, 0.520 + k * 0.020)], col=(204, 198, 180), w=1, a=140 - k * 22)
    figure(d, box, 0.700, 0.590, 0.92, robe=WASH["rose"], hat=True)
    poly(d, box, [(0.660, 0.656), (0.620, 0.620), (0.648, 0.690)], fill=(238, 232, 216), outline=(192, 186, 168), w=1, a=208)
    for k in range(3):
        line(d, box, [(0.760, 0.520 + k * 0.024), (0.810, 0.504 + k * 0.024)], col=(204, 198, 180), w=2, a=150 - k * 26)


def w_visit(d, box):
    """访友对寻僧。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    poly(d, box, [(0.100, 0.780), (0.380, 0.780), (0.380, 0.520), (0.240, 0.460), (0.100, 0.520)],
         fill=(226, 218, 198), outline=(180, 172, 154), w=2, a=214)
    poly(d, box, [(0.200, 0.780), (0.280, 0.780), (0.280, 0.680), (0.240, 0.648), (0.200, 0.680)],
         fill=(132, 118, 94), outline=(96, 86, 68), w=2, a=222)
    figure(d, box, 0.420, 0.640, 0.68, robe=WASH["clay"], hat=True)
    line(d, box, [(0.396, 0.620), (0.372, 0.604)], col=(148, 128, 98), w=2, a=200)
    poly(d, box, [(0.560, 0.780), (0.930, 0.780), (0.930, 0.520), (0.760, 0.440), (0.560, 0.520)],
         fill=(210, 206, 190), outline=(166, 162, 146), w=2, a=210)
    poly(d, box, [(0.700, 0.780), (0.790, 0.780), (0.790, 0.680), (0.745, 0.650), (0.700, 0.680)],
         fill=(112, 104, 88), outline=(78, 72, 60), w=2, a=220)
    figure(d, box, 0.830, 0.610, 0.62, hair=(58, 54, 48), robe=WASH["clay"], hat=False)


def w_wind_water(d, box):
    """风绕屋，水襄陵。"""
    line(d, box, [(0.06, 0.700), (0.94, 0.700)], col=INK2, w=1, a=150)
    poly(d, box, [(0.120, 0.700), (0.380, 0.700), (0.380, 0.500), (0.250, 0.440), (0.120, 0.500)],
         fill=(214, 206, 186), outline=(170, 162, 144), w=2, a=214)
    for k in range(3):
        d.arc([P(box, 0.060 + k * 0.010, 0.420 + k * 0.020)[0], P(box, 0.060 + k * 0.010, 0.420 + k * 0.020)[1],
               P(box, 0.400 + k * 0.010, 0.560 + k * 0.020)[0], P(box, 0.400 + k * 0.010, 0.560 + k * 0.020)[1]],
              150, 250, fill=(178, 188, 186, 170), width=2)
    poly(d, box, [(0.520, 0.700), (0.700, 0.520), (0.900, 0.700)], fill=(198, 202, 190), outline=(158, 162, 152), w=2, a=205)
    poly(d, box, [(0.520, 0.780), (0.940, 0.780), (0.940, 0.660), (0.520, 0.660)],
         fill=(176, 200, 206), outline=(138, 162, 168), w=1, a=208)
    for k in range(3):
        line(d, box, [(0.540, 0.740 - k * 0.024), (0.920, 0.736 - k * 0.024)], col=(196, 216, 220), w=1, a=160 - k * 26)
    for k in range(3):
        line(d, box, [(0.620 + k * 0.030, 0.660), (0.630 + k * 0.030, 0.620)], col=(168, 194, 200), w=1, a=150)


def w_geese_eagle(d, box):
    """紫鹄对苍鹰。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    ellipse(d, box, 0.170, 0.590, 0.078, 0.040, fill=(182, 162, 200), outline=(138, 118, 158), w=2, a=222)
    line(d, box, [(0.238, 0.566), (0.276, 0.462)], col=(178, 158, 196), w=4, a=216)
    ellipse(d, box, 0.282, 0.450, 0.021, 0.018, fill=(188, 168, 206), outline=(140, 122, 160), w=2, a=220)
    poly(d, box, [(0.300, 0.446), (0.330, 0.452), (0.300, 0.460)], fill=(198, 162, 92), outline=None, w=0, a=214)
    lens(d, box, 0.150, 0.572, 1.5, 0.058, 0.024, col=(200, 184, 214), a=200)
    for k in range(3):
        poly(d, box, [(0.100, 0.578 + k * 0.008), (0.060 + k * 0.006, 0.556 + k * 0.010), (0.104, 0.590 + k * 0.008)],
             fill=(190, 172, 206), outline=None, w=0, a=190)
    for k in range(2):
        line(d, box, [(0.160 + k * 0.024, 0.626), (0.156 + k * 0.024, 0.760)], col=(150, 130, 178), w=2, a=206)
    for s_ in (-1, 1):
        poly(d, box, [(0.660, 0.480), (0.770 + s_ * 0.140, 0.360), (0.770 + s_ * 0.060, 0.470),
                      (0.770 + s_ * 0.030, 0.500)], fill=(128, 132, 126), outline=(86, 90, 86), w=2, a=216)
    ellipse(d, box, 0.700, 0.498, 0.040, 0.028, fill=(120, 124, 118), outline=(80, 84, 80), w=2, a=220)
    ellipse(d, box, 0.744, 0.462, 0.020, 0.017, fill=(132, 136, 130), outline=(86, 90, 86), w=1, a=216)
    poly(d, box, [(0.760, 0.458), (0.786, 0.464), (0.760, 0.470)], fill=(196, 160, 88), outline=None, w=0, a=212)


def w_bird_fish(d, box):
    """鸟寒惊夜月，鱼暖上春冰。"""
    line(d, box, [(0.06, 0.700), (0.94, 0.700)], col=INK2, w=1, a=150)
    ellipse(d, box, 0.250, 0.300, 0.056, 0.056, fill=(244, 240, 220), outline=(202, 196, 172), w=2, a=226)
    line(d, box, [(0.120, 0.780), (0.118, 0.470), (0.060, 0.430)], col=(122, 104, 78), w=3, a=210)
    _bird(d, box, 0.220, 0.470, 0.8, col=(160, 168, 176), beak=(146, 128, 92))
    for k in range(3):
        line(d, box, [(0.100 + k * 0.030, 0.360 + k * 0.020), (0.160 + k * 0.030, 0.352 + k * 0.020)],
             col=(204, 206, 202), w=1, a=140 - k * 22)
    poly(d, box, [(0.520, 0.700), (0.940, 0.700), (0.940, 0.660), (0.520, 0.660)],
         fill=(214, 228, 232), outline=(174, 194, 200), w=1, a=212)
    for k in range(3):
        line(d, box, [(0.560 + k * 0.120, 0.680), (0.600 + k * 0.120, 0.700)], col=(186, 206, 212), w=1, a=170)
    ellipse(d, box, 0.720, 0.680, 0.048, 0.018, fill=(190, 168, 134), outline=(146, 126, 96), w=2, a=220)
    poly(d, box, [(0.768, 0.680), (0.800, 0.668), (0.800, 0.692)], fill=(184, 162, 128), outline=(146, 126, 96), w=1, a=210)
    for k in range(2):
        line(d, box, [(0.660, 0.640 + k * 0.016), (0.720, 0.632 + k * 0.016)], col=(200, 190, 168), w=1, a=150)


def w_phoenix_fly(d, box):
    """扬子口中飞白凤，何郎鼻上集青蝇。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    figure(d, box, 0.150, 0.610, 0.86, robe=WASH["clay"], hat=True)
    # 白凤：自口中飞起
    ellipse(d, box, 0.322, 0.470, 0.040, 0.024, fill=(246, 242, 230), outline=(196, 192, 178), w=2, a=222)
    poly(d, box, [(0.352, 0.462), (0.380, 0.456), (0.380, 0.470)], fill=(198, 162, 92), outline=None, w=0, a=212)
    poly(d, box, [(0.318, 0.448), (0.362, 0.384), (0.404, 0.438)], fill=(244, 240, 228), outline=(196, 192, 178), w=2, a=214)
    poly(d, box, [(0.286, 0.452), (0.252, 0.386), (0.320, 0.446)], fill=(244, 240, 228), outline=(196, 192, 178), w=2, a=214)
    for k in range(3):
        line(d, box, [(0.290, 0.486 + k * 0.010), (0.240 - k * 0.014, 0.520 + k * 0.024)], col=(222, 216, 198), w=2, a=190)
    for k in range(2):
        line(d, box, [(0.350, 0.400 + k * 0.016), (0.372, 0.372 + k * 0.016)], col=(206, 200, 184), w=1, a=160)
    # 何郎与青蝇
    figure(d, box, 0.700, 0.630, 0.86, robe=WASH["indigo"], hat=True)
    for (x, y) in ((0.688, 0.542), (0.716, 0.524), (0.674, 0.520)):
        for s_ in (-1, 1):
            ellipse(d, box, x + s_ * 0.016, y - 0.006, 0.012, 0.007, fill=(206, 216, 212), outline=None, w=0, a=165)
        ellipse(d, box, x, y, 0.013, 0.009, fill=(92, 116, 100), outline=(60, 84, 72), w=1, a=222)
    for k in range(3):
        line(d, box, [(0.640, 0.474 + k * 0.018), (0.616, 0.452 + k * 0.018)], col=(206, 200, 184), w=1, a=140 - k * 22)


def w_carp_ape(d, box):
    """巨鲤跃池，翻几重之密藻；颠猿饮涧，挂百尺之垂藤。"""
    line(d, box, [(0.06, 0.660), (0.94, 0.660)], col=INK2, w=1, a=150)
    poly(d, box, [(0.060, 0.760), (0.460, 0.760), (0.460, 0.680), (0.060, 0.680)],
         fill=(192, 210, 214), outline=(152, 172, 178), w=1, a=208)
    for k in range(4):
        lens(d, box, 0.110 + k * 0.080, 0.742, 1.4, 0.052, 0.014, col=(114, 142, 110), a=195)
    ellipse(d, box, 0.210, 0.500, 0.098, 0.052, fill=(200, 166, 122), outline=(152, 122, 86), w=2, a=224)
    poly(d, box, [(0.116, 0.500), (0.062, 0.452), (0.070, 0.552)], fill=(194, 160, 116), outline=(152, 122, 86), w=2, a=212)
    poly(d, box, [(0.300, 0.500), (0.362, 0.470), (0.356, 0.532)], fill=(196, 162, 118), outline=(152, 122, 86), w=2, a=214)
    ellipse(d, box, 0.272, 0.492, 0.009, 0.009, fill=(64, 58, 50), outline=None, w=0, a=222)
    for k in range(3):
        line(d, box, [(0.180 + k * 0.026, 0.462), (0.192 + k * 0.026, 0.500)], col=(170, 138, 100), w=1, a=180)
    for k in range(3):
        line(d, box, [(0.150 + k * 0.024, 0.484), (0.168 + k * 0.022, 0.508)], col=(170, 138, 100), w=1, a=165)
    poly(d, box, [(0.560, 0.250), (0.700, 0.250), (0.700, 0.204), (0.560, 0.204)],
         fill=(196, 180, 146), outline=(152, 138, 108), w=2, a=210)
    for k in range(4):
        line(d, box, [(0.590 + k * 0.032, 0.250), (0.582 + k * 0.040, 0.330)], col=(122, 146, 110), w=2, a=195)
        line(d, box, [(0.582 + k * 0.040, 0.330), (0.596 + k * 0.042, 0.410)], col=(122, 146, 110), w=1, a=175)
    # 猿：挂藤下饮
    ellipse(d, box, 0.742, 0.560, 0.036, 0.044, fill=(122, 106, 88), outline=(86, 74, 60), w=2, a=222)
    ellipse(d, box, 0.744, 0.492, 0.028, 0.026, fill=(146, 128, 106), outline=(96, 84, 68), w=2, a=222)
    ellipse(d, box, 0.752, 0.500, 0.012, 0.012, fill=(206, 186, 158), outline=None, w=0, a=210)
    for k in range(2):
        ellipse(d, box, 0.742 + k * 0.008, 0.488, 0.006, 0.005, fill=(48, 42, 36), outline=None, w=0, a=225)
    for s_ in (-1, 1):
        line(d, box, [(0.730 + (0.012 if s_ > 0 else -0.004), 0.532), (0.776 + s_ * 0.026, 0.440)],
             col=(96, 84, 68), w=3, a=212)
    for s_ in (-1, 1):
        line(d, box, [(0.736 + s_ * 0.014, 0.600), (0.726 + s_ * 0.020, 0.650)], col=(96, 84, 68), w=3, a=205)
    line(d, box, [(0.776, 0.466), (0.744, 0.560)], col=(96, 84, 68), w=3, a=206)


def w_teeth_lips(d, box):
    """唇对齿。"""
    line(d, box, [(0.06, 0.740), (0.94, 0.740)], col=INK2, w=1, a=150)
    for dy in (0.0, 0.052):
        cx, cy = 0.250, 0.500 + dy
        poly(d, box, [(cx - 0.090, cy), (cx - 0.040, cy - 0.034), (cx, cy - 0.010),
                      (cx + 0.040, cy - 0.034), (cx + 0.090, cy),
                      (cx + 0.040, cy + 0.040), (cx, cy + 0.006), (cx - 0.040, cy + 0.040)],
             fill=(196, 118, 116) if dy == 0 else (206, 132, 128), outline=(160, 92, 92), w=1, a=214)
    # 齿：白齿列
    rect_ = (0.560, 0.430, 0.860, 0.560)
    d.rectangle([P(box, rect_[0], rect_[1]), P(box, rect_[2], rect_[3])], outline=(186, 182, 164, 210), width=2)
    d.rectangle([P(box, 0.572, 0.444), P(box, 0.848, 0.546)], fill=(250, 247, 236, 232), outline=None, width=0)
    for k in range(7):
        x = 0.572 + k * 0.0394
        line(d, box, [(x, 0.444), (x, 0.546)], col=(214, 210, 194), w=1, a=200)


def w_horse_cow(d, box):
    """策马对骑牛。"""
    d_ = d
    line(d, box, [(0.06, 0.775), (0.94, 0.775)], col=INK2, w=1, a=150)
    # 马
    ellipse(d, box, 0.190, 0.640, 0.092, 0.044, fill=(176, 152, 124), outline=(130, 110, 88), w=2, a=224)
    poly(d, box, [(0.262, 0.626), (0.300, 0.548), (0.330, 0.556), (0.300, 0.646)], fill=(176, 152, 124), outline=(130, 110, 88), w=2, a=222)
    poly(d, box, [(0.316, 0.556), (0.360, 0.542), (0.352, 0.572), (0.322, 0.578)], fill=(180, 156, 128), outline=(130, 110, 88), w=2, a=220)
    for k in range(6):
        line(d, box, [(0.298 + k * 0.008, 0.556), (0.286 + k * 0.008, 0.596)], col=(120, 102, 80), w=1, a=200)
    ellipse(d, box, 0.344, 0.552, 0.006, 0.006, fill=(58, 54, 48), outline=None, w=0, a=224)
    for k in range(4):
        line(d, box, [(0.130 + k * 0.042, 0.678), (0.126 + k * 0.042, 0.772)], col=(130, 110, 88), w=3, a=208)
    line(d, box, [(0.100, 0.630), (0.072, 0.726)], col=(130, 110, 88), w=3, a=204)
    # 牛
    poly(d, box, [(0.560, 0.700), (0.760, 0.696), (0.792, 0.640), (0.744, 0.596), (0.584, 0.604)],
         fill=(150, 138, 120), outline=(112, 100, 82), w=2, a=224)
    ellipse(d, box, 0.796, 0.628, 0.044, 0.038, fill=(154, 142, 124), outline=(112, 100, 82), w=2, a=222)
    for x0, x1 in ((0.740, 0.788), (0.804, 0.852)):
        d.arc([P(box, x0, 0.566), P(box, x1, 0.614)], start=190, end=350, fill=(126, 112, 92, 214), width=3)
    ellipse(d, box, 0.822, 0.632, 0.006, 0.006, fill=(58, 54, 48), outline=None, w=0, a=224)
    for k in range(4):
        line(d, box, [(0.598 + k * 0.050, 0.700), (0.594 + k * 0.050, 0.772)], col=(112, 100, 82), w=3, a=210)
    line(d, box, [(0.566, 0.622), (0.528, 0.706)], col=(112, 100, 82), w=3, a=204)


def w_dragon_long(d, box):
    """蛟龙得水。"""
    line(d, box, [(0.06, 0.760), (0.94, 0.760)], col=INK2, w=1, a=150)
    for k in range(3):
        line(d, box, [(0.100, 0.700 + k * 0.026), (0.520, 0.690 + k * 0.026)], col=(168, 190, 196), w=2, a=160)
    pts = [(0.140, 0.700), (0.230, 0.640), (0.330, 0.660), (0.420, 0.590), (0.510, 0.600), (0.600, 0.530)]
    for i in range(len(pts) - 1):
        line(d, box, [pts[i], pts[i + 1]], col=(104, 128, 120), w=9, a=210)
    for p_ in pts:
        line(d, box, [(p_[0], p_[1] - 0.014), (p_[0] - 0.004, p_[1] + 0.020)], col=(120, 146, 136), w=2, a=180)
    ellipse(d, box, 0.640, 0.508, 0.040, 0.034, fill=(112, 138, 128), outline=(84, 108, 100), w=2, a=222)
    for s_ in (-1, 1):
        line(d, box, [(0.640 + s_ * 0.014, 0.478), (0.640 + s_ * 0.038, 0.436)], col=(84, 108, 100), w=2, a=206)
        line(d, box, [(0.640 + s_ * 0.030, 0.470), (0.640 + s_ * 0.052, 0.452)], col=(84, 108, 100), w=2, a=200)
    ellipse(d, box, 0.660, 0.506, 0.005, 0.005, fill=(240, 238, 226), outline=None, w=0, a=230)
    for s_ in (-1, 1):
        line(d, box, [(0.640 + s_ * 0.006, 0.522), (0.700 + s_ * 0.030, 0.548)], col=(196, 190, 172), w=1, a=170)
    # 雕鹗（右侧）
    ellipse(d, box, 0.860, 0.560, 0.040, 0.026, fill=(146, 126, 100), outline=(104, 88, 68), w=2, a=222)
    ellipse(d, box, 0.836, 0.520, 0.020, 0.018, fill=(152, 132, 104), outline=(104, 88, 68), w=2, a=222)
    poly(d, box, [(0.820, 0.518), (0.800, 0.510), (0.818, 0.532)], fill=(196, 160, 100), outline=(140, 112, 68), w=1, a=214)
    for s_ in (-1, 1):
        line(d, box, [(0.860, 0.548), (0.898 + s_ * 0.006, 0.500)], col=(140, 118, 88), w=2, a=200)


def w_ox(d, box):
    """童牛。"""
    line(d, box, [(0.06, 0.775), (0.94, 0.775)], col=INK2, w=1, a=150)
    poly(d, box, [(0.200, 0.700), (0.620, 0.694), (0.672, 0.618), (0.596, 0.556), (0.236, 0.566)],
         fill=(168, 150, 124), outline=(126, 110, 86), w=2, a=226)
    ellipse(d, box, 0.700, 0.586, 0.072, 0.060, fill=(172, 154, 128), outline=(126, 110, 86), w=2, a=224)
    for x0, x1 in ((0.616, 0.694), (0.706, 0.784)):
        d.arc([P(box, x0, 0.506), P(box, x1, 0.566)], start=190, end=350, fill=(140, 124, 100, 214), width=3)
    ellipse(d, box, 0.732, 0.592, 0.007, 0.007, fill=(58, 54, 48), outline=None, w=0, a=228)
    line(d, box, [(0.766, 0.606), (0.794, 0.596)], col=(150, 132, 106), w=2, a=200)
    for k in range(4):
        line(d, box, [(0.268 + k * 0.084, 0.700), (0.262 + k * 0.084, 0.772)], col=(126, 110, 86), w=4, a=212)
    line(d, box, [(0.226, 0.590), (0.166, 0.700)], col=(126, 110, 86), w=3, a=206)
    for k in range(2):
        line(d, box, [(0.780, 0.560 + k * 0.034), (0.830, 0.548 + k * 0.034)], col=(198, 192, 176), w=1, a=152)




def w_dog_cow(d, box):
    """蜀犬对吴牛。"""
    line(d, box, [(0.06, 0.775), (0.94, 0.775)], col=INK2, w=1, a=150)
    # 蜀犬：横椭圆身 + 抬头 + 竖耳 + 四腿 + 卷尾
    ellipse(d, box, 0.200, 0.640, 0.098, 0.052, fill=(246, 242, 228), outline=(186, 182, 164), w=2, a=224)
    ellipse(d, box, 0.310, 0.592, 0.036, 0.030, fill=(246, 242, 228), outline=(186, 182, 164), w=2, a=222)
    poly(d, box, [(0.298, 0.568), (0.300, 0.536), (0.314, 0.566)], fill=(228, 222, 206), outline=(186, 182, 164), w=1, a=214)
    poly(d, box, [(0.318, 0.566), (0.330, 0.536), (0.336, 0.568)], fill=(228, 222, 206), outline=(186, 182, 164), w=1, a=210)
    ellipse(d, box, 0.330, 0.590, 0.005, 0.005, fill=(58, 54, 48), outline=None, w=0, a=225)
    for k in range(4):
        line(d, box, [(0.140 + k * 0.048, 0.684), (0.136 + k * 0.048, 0.772)], col=(188, 184, 166), w=2, a=205)
    line(d, box, [(0.104, 0.626), (0.068, 0.566)], col=(188, 184, 166), w=2, a=210)
    # 吴牛：厚身 + 高肩 + 弯角 + 喘气
    poly(d, box, [(0.560, 0.690), (0.760, 0.686), (0.792, 0.630), (0.744, 0.586), (0.584, 0.594)],
         fill=(172, 154, 128), outline=(130, 114, 90), w=2, a=224)
    ellipse(d, box, 0.796, 0.618, 0.044, 0.038, fill=(176, 158, 132), outline=(130, 114, 90), w=2, a=222)
    for x0, x1 in ((0.740, 0.788), (0.804, 0.852)):
        d.arc([P(box, x0, 0.556), P(box, x1, 0.604)], start=190, end=350,
              fill=(150, 132, 104, 212), width=3)
    ellipse(d, box, 0.822, 0.622, 0.006, 0.006, fill=(58, 54, 48), outline=None, w=0, a=225)
    for k in range(4):
        line(d, box, [(0.598 + k * 0.050, 0.690), (0.594 + k * 0.050, 0.772)], col=(130, 114, 90), w=3, a=208)
    line(d, box, [(0.566, 0.612), (0.528, 0.700)], col=(130, 114, 90), w=2, a=202)
    for k in range(2):
        line(d, box, [(0.844, 0.600 + k * 0.026), (0.892, 0.588 + k * 0.026)], col=(198, 192, 176), w=1, a=155)


def w_pass_water(d, box):
    """燕关对楚水。"""
    line(d, box, [(0.06, 0.740), (0.94, 0.740)], col=INK2, w=1, a=150)
    poly(d, box, [(0.060, 0.740), (0.180, 0.470), (0.330, 0.740)], fill=(198, 202, 188), outline=(156, 162, 148), w=1, a=196)
    for k in range(2):
        rect = (0.196 + k * 0.006, 0.560 + k * 0.056, 0.258 - k * 0.004, 0.596 + k * 0.056)
        d.rectangle([P(box, *rect[:2]), P(box, *rect[2:])], outline=(120, 112, 96, 200), width=2)
    poly(d, box, [(0.184, 0.472), (0.244, 0.472), (0.244, 0.520), (0.184, 0.520)],
         fill=(176, 168, 148), outline=(126, 118, 100), w=1, a=214)
    figure(d, box, 0.214, 0.700, 0.44, robe=WASH["clay"], hat=True)
    poly(d, box, [(0.520, 0.740), (0.940, 0.740), (0.940, 0.600), (0.520, 0.600)],
         fill=(188, 208, 214), outline=(148, 168, 174), w=1, a=212)
    for k in range(3):
        line(d, box, [(0.560, 0.640 + k * 0.040), (0.640, 0.628 + k * 0.040)], col=(160, 182, 188), w=2, a=170)
        line(d, box, [(0.700, 0.660 - k * 0.030), (0.790, 0.650 - k * 0.030)], col=(160, 182, 188), w=2, a=165)
        line(d, box, [(0.820, 0.690 + k * 0.016), (0.910, 0.680 + k * 0.016)], col=(160, 182, 188), w=2, a=160)


def duo(*fns, split_gap=0.5):
    def _m(d, box):
        n = len(fns)
        w = (box[2] - box[0]) / n
        for i, f in enumerate(fns):
            f(d, (box[0] + w * i, box[1], box[0] + w * (i + 1), box[3]))
            if i:
                line(d, box, [(i * 1.0 / n, 0.062), (i * 1.0 / n, 0.938)], col=(198, 190, 170), w=1, a=88)
    return _m


def lessons90():
    return None
def merge2(f1, f2, split=0.5):
    def _m(d, box):
        w = box[2] - box[0]
        f1(d, (box[0], box[1], box[0] + w * split, box[3]))
        f2(d, (box[0] + w * split, box[1], box[2], box[3]))
        line(d, box, [(split, 0.060), (split, 0.940)], col=(198, 190, 170), w=1, a=90)
    return _m


def w_stove_lamp(d, box):
    """炉中煎药火，窗下读书灯。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    # 药炉
    ellipse(d, box, 0.230, 0.660, 0.070, 0.036, fill=(140, 128, 112), outline=(96, 88, 76), w=2, a=222)
    poly(d, box, [(0.176, 0.680), (0.284, 0.680), (0.270, 0.780), (0.190, 0.780)],
         fill=(160, 148, 128), outline=(112, 102, 86), w=2, a=214)
    for k in range(3):
        line(d, box, [(0.176, 0.700 + k * 0.030), (0.284, 0.698 + k * 0.030)], col=(126, 114, 96), w=1, a=160)
    for k in range(3):
        ang = 0.4 + k * 0.5
        poly(d, box, [(0.226, 0.636), (0.226 + 0.030 * math.cos(ang), 0.560 + k * 0.010),
                      (0.238, 0.610)], fill=(214, 168, 116), outline=(176, 132, 86), w=1, a=180)
    ellipse(d, box, 0.240, 0.520, 0.020, 0.014, fill=(206, 200, 184), outline=None, w=0, a=150)
    # 书灯
    poly(d, box, [(0.600, 0.780), (0.760, 0.780), (0.750, 0.660), (0.610, 0.660)],
         fill=(226, 218, 200), outline=(180, 172, 154), w=2, a=214)
    line(d, box, [(0.606, 0.720), (0.754, 0.718)], col=(190, 182, 164), w=1, a=180)
    poly(d, box, [(0.660, 0.660), (0.720, 0.660), (0.708, 0.560), (0.672, 0.560)],
         fill=(182, 168, 142), outline=(140, 128, 104), w=1, a=212)
    ellipse(d, box, 0.690, 0.548, 0.020, 0.016, fill=(230, 196, 130), outline=(196, 160, 96), w=1, a=222)
    for k in range(3):
        line(d, box, [(0.690, 0.590), (0.660 + k * 0.030, 0.520)], col=(214, 186, 128), w=1, a=150)
    for k in range(3):
        line(d, box, [(0.660, 0.700 - k * 0.018), (0.720, 0.698 - k * 0.018)], col=(196, 188, 170), w=1, a=160)


def w_feast_fairy(d, box):
    """宴客刘公，座上满斟三雅爵；迎仙汉帝，宫中高插九光灯。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    poly(d, box, [(0.060, 0.740), (0.420, 0.740), (0.420, 0.700), (0.060, 0.700)],
         fill=(206, 194, 170), outline=(166, 154, 132), w=2, a=212)
    for k in range(3):
        poly(d, box, [(0.110 + k * 0.100, 0.700), (0.150 + k * 0.100, 0.700), (0.144 + k * 0.100, 0.620), (0.116 + k * 0.100, 0.620)],
             fill=(186, 168, 126), outline=(142, 126, 92), w=1, a=218)
        ellipse(d, box, 0.130 + k * 0.100, 0.620, 0.016, 0.008, fill=(212, 194, 156), outline=None, w=0, a=200)
    figure(d, box, 0.390, 0.660, 0.52, robe=WASH["clay"], hat=True)
    for k in range(3):
        line(d, box, [(0.520 + k * 0.020, 0.680), (0.520 + k * 0.020, 0.560 - k * 0.040)], col=(150, 130, 96), w=2, a=205)
        poly(d, box, [(0.510 + k * 0.020, 0.560 - k * 0.040), (0.548 + k * 0.020, 0.552 - k * 0.040), (0.520 + k * 0.020, 0.520 - k * 0.040)],
             fill=(228, 196, 132), outline=(186, 156, 100), w=1, a=212)
        ellipse(d, box, 0.520 + k * 0.020, 0.512 - k * 0.040, 0.016, 0.020, fill=(240, 216, 156), outline=None, w=0, a=190)
    for k in range(3):
        ellipse(d, box, 0.720 + k * 0.070, 0.700, 0.016, 0.016, fill=(150, 130, 100), outline=None, w=0, a=200)
    for k in range(2):
        figure(d, box, 0.860, 0.660, 0.46, robe=WASH["rose"], hat=True)


def w_yufu_jin(d, box):
    """亚父愤生撞玉斗，周公誓死作金縢。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    figure(d, box, 0.190, 0.600, 0.86, robe=WASH["indigo"], hat=True)
    line(d, box, [(0.220, 0.640), (0.310, 0.560)], col=(148, 128, 98), w=3, a=212)
    ellipse(d, box, 0.330, 0.560, 0.026, 0.020, fill=(190, 200, 180), outline=(140, 152, 130), w=2, a=220)
    for k in range(5):
        ang = 0.6 + k * 0.5
        poly(d, box, [(0.334, 0.558), (0.334 + 0.050 * math.cos(ang), 0.558 + 0.040 * math.sin(ang)),
                      (0.336, 0.566)], fill=(186, 198, 176), outline=(140, 152, 130), w=1, a=198)
    for k in range(3):
        line(d, box, [(0.140, 0.470 + k * 0.020), (0.180, 0.440 + k * 0.020)], col=(200, 194, 178), w=1, a=140 - k * 22)
    poly(d, box, [(0.600, 0.760), (0.800, 0.760), (0.790, 0.560), (0.610, 0.560)],
         fill=(200, 172, 118), outline=(154, 130, 84), w=2, a=220)
    for k in range(3):
        line(d, box, [(0.640, 0.700 - k * 0.040), (0.760, 0.698 - k * 0.040)], col=(172, 148, 100), w=1, a=170)
    ellipse(d, box, 0.700, 0.560, 0.020, 0.012, fill=(120, 100, 70), outline=None, w=0, a=200)
    figure(d, box, 0.880, 0.620, 0.70, robe=WASH["clay"], hat=True)
    line(d, box, [(0.840, 0.660), (0.790, 0.660)], col=(148, 128, 98), w=2, a=200)


def w_tiger_eagle(d, box):
    """将军元晖饿虎；侍中卢昶饥鹰。"""
    line(d, box, [(0.06, 0.790), (0.94, 0.790)], col=INK2, w=1, a=150)
    ellipse(d, box, 0.190, 0.660, 0.105, 0.046, fill=(206, 174, 116), outline=(160, 132, 84), w=2, a=224)
    ellipse(d, box, 0.296, 0.622, 0.042, 0.034, fill=(200, 168, 110), outline=(158, 130, 82), w=2, a=222)
    poly(d, box, [(0.280, 0.644), (0.292, 0.588), (0.312, 0.644)], fill=(198, 166, 108), outline=(158, 130, 82), w=1, a=210)
    poly(d, box, [(0.318, 0.640), (0.338, 0.586), (0.336, 0.646)], fill=(198, 166, 108), outline=(158, 130, 82), w=1, a=206)
    ellipse(d, box, 0.312, 0.614, 0.008, 0.007, fill=(52, 46, 40), outline=None, w=0, a=222)
    ellipse(d, box, 0.326, 0.618, 0.008, 0.007, fill=(52, 46, 40), outline=None, w=0, a=218)
    line(d, box, [(0.300, 0.640), (0.270, 0.652)], col=(140, 112, 70), w=1, a=200)
    line(d, box, [(0.330, 0.644), (0.352, 0.656)], col=(140, 112, 70), w=1, a=196)
    for k in range(4):
        line(d, box, [(0.130 + k * 0.044, 0.700), (0.126 + k * 0.044, 0.778)], col=(160, 132, 84), w=3, a=205)
    for k in range(4):
        line(d, box, [(0.150 + k * 0.040, 0.638), (0.170 + k * 0.040, 0.664)], col=(136, 108, 68), w=2, a=185)
    for k in range(3):
        line(d, box, [(0.096, 0.612 + k * 0.016), (0.070 - k * 0.004, 0.594 + k * 0.014)], col=(160, 132, 84), w=2, a=190)
    for s_ in (-1, 1):
        poly(d, box, [(0.620, 0.500), (0.640 + s_ * 0.140, 0.394), (0.660 + s_ * 0.120, 0.430),
                      (0.636 + s_ * 0.066, 0.506)], fill=(136, 130, 116), outline=(94, 90, 80), w=2, a=216)
    ellipse(d, box, 0.640, 0.528, 0.040, 0.028, fill=(128, 122, 108), outline=(90, 86, 76), w=2, a=220)
    ellipse(d, box, 0.684, 0.506, 0.018, 0.016, fill=(140, 134, 120), outline=(94, 90, 80), w=1, a=216)
    poly(d, box, [(0.700, 0.502), (0.726, 0.508), (0.700, 0.512)], fill=(198, 162, 90), outline=None, w=0, a=212)
    poly(d, box, [(0.616, 0.552), (0.628, 0.596), (0.644, 0.592), (0.646, 0.548)], fill=(118, 112, 100), outline=None, w=0, a=204)


def w_walk_climb(d, box):
    """独步对同登。"""
    line(d, box, [(0.06, 0.780), (0.94, 0.780)], col=INK2, w=1, a=150)
    figure(d, box, 0.200, 0.600, 0.92, robe=WASH["clay"], hat=True)
    for k in range(3):
        line(d, box, [(0.120, 0.700 + k * 0.020), (0.270, 0.698 + k * 0.020)], col=(200, 190, 168), w=1, a=120)
    poly(d, box, [(0.560, 0.780), (0.940, 0.780), (0.860, 0.500), (0.640, 0.500)],
         fill=(196, 192, 176), outline=(154, 150, 136), w=2, a=208)
    figure(d, box, 0.700, 0.580, 0.55, robe=WASH["indigo"], hat=True)
    figure(d, box, 0.790, 0.540, 0.55, robe=WASH["rose"], hat=True)
    figure(d, box, 0.860, 0.600, 0.50, robe=WASH["clay"], hat=True)

def lessons():
    return {
        1: ("一东 · 上", "上平一东", "上", [
            (duo(lambda d, b: cloud(d, b, 1), flowers), "天 · 山花",
             duo(lambda d, b: rain(d, b, 7), willow), "雨 · 海树"),
            (duo(lambda d, b: sun(d, b, "noon"), lambda d, b: thunder_cloud(d, b)), "赤日 · 雷隐隐",
             duo(lambda d, b: cloud(d, b, 9), lambda d, b: sun(d, b, "set")), "雾蒙蒙 · 日下"),
            (duo(crescent, stars_east), "秋月 · 牛女二星",
             duo(lambda d, b: w_sunset_cloud(d, b), boatman), "晚霞 · 渔翁"),
        ]),
        2: ("一东 · 中", "上平一东", "中", [
            (duo(waves, lambda d, b: w_red_purple(d, b)), "河汉 · 绿对红",
             duo(thunder_cloud, snow_door), "雨伯雷公 · 雪洞"),
            (duo(moon_tower, palace), "月殿 · 天宫",
             duo(lambda d, b: sun(d, b, "rise"), boatman), "日曈曚 · 渔篷"),
            (duo(stars_east, bow), "星似箭 · 月如弓",
             duo(traveler, lambda d, b: horse(d, b)), "驿旅客 · 马行踪"),
        ]),
        3: ("一东 · 下", "上平一东", "下", [
            (duo(mountain_steep, waves), "山 · 海",
             duo(palace, flowers), "四岳三公 · 宫花"),
            (duo(lambda d, b: birds_far(d, b, "goose", 5, 0.3), palace), "塞雁 · 清暑殿",
             duo(moon_tower, lambda d, b: w_red_purple(d, b)), "广寒宫 · 题红"),
            (duo(butterfly, bear), "梦蝶 · 飞熊",
             duo(crane, phoenix), "鹤舞 · 凤翔"),
        ]),
        4: ("二冬 · 上", "上平二冬", "上", [
            (duo(lambda d, b: sun(d, b, "rise"), lambda d, b: sun(d, b, "noon")), "晨 · 午",
             duo(fan, snow_door), "夏 · 冬"),
            (duo(pine, lambda d, b: pine(d, b)), "古柏 · 苍松",
             duo(boatman, hoe_man), "垂钓客 · 荷锄翁"),
            (duo(crane, dragon), "仙鹤 · 神龙",
             duo(lambda d, b: tower(d, b, "楼"), lambda d, b: w_temple_pavilion(d, b)), "花萼楼 · 沉香亭"),
        ]),
        5: ("二冬 · 中", "上平二冬", "中", [
            (duo(drum, bell), "暮鼓 · 晨钟",
             duo(cloud, mountain_steep), "烟锁 · 云封"),
            (duo(lotus, qin), "金菡萏 · 绿绮",
             duo(sword, lambda d, b: tea_wine(d, b, wine=True)), "青锋 · 早汤"),
            (duo(lambda d, b: dragon_pearl(d, b), butterfly), "金钱化蝶",
             duo(mountain_steep, birds_far), "巫峡 · 岱宗"),
        ]),
        6: ("二冬 · 下", "上平二冬", "下", [
            (duo(flowers, grass), "花灼灼 · 草茸茸",
             duo(butterfly, bee), "浪蝶 · 狂蜂"),
            (duo(bamboo, pine), "君子竹 · 大夫松",
             duo(traveler, bridge), "边关过客"),
            (duo(gate, mountain_steep), "内苑 · 边关",
             duo(drum, sword), "灭项 · 殛凶"),
        ]),
        7: ("三江 · 上", "上平三江", "上", [
            (duo(gorge_water, bridge), "大海 · 长江",
             duo(lambda d, b: tea_wine(d, b, wine=True), lambda d, b: ivory_chopsticks(d, b, cup=True)), "金盘 · 玉盏"),
            (duo(red_door, book_window), "朱漆槛 · 碧纱窗",
             duo(flute, qin), "舞调 · 歌腔"),
            (duo(phoenix, tower), "跨凤登台",
             duo(sword, lambda d, b: horse(d, b)), "斩蛇 · 天子"),
        ]),
        8: ("三江 · 下", "上平三江", "下", [
            (duo(brush, inkstone), "停针 · 搁笔",
             duo(crescent, stars_east), "灯闪闪 · 月幢幢"),
            (duo(lambda d, b: horse(d, b), fish_boat), "揽辔 · 飞艭",
             duo(lambda d, b: w_dog_cow(d, b), willow), "柳堤骏马 · 花院村尨"),
            (duo(w_ink_paper, bookmark), "诗写丹枫",
             duo(bamboo, waves), "泪弹斑竹 · 湡江"),
        ]),
        9: ("四支 · 上", "上平四支", "上", [
            (duo(waves, inkstone), "泉 · 石",
             duo(flute, qin), "吹竹 · 弹丝"),
            (duo(lambda d, b: w_temple_pavilion(d, b), bridge), "山亭 · 水榭",
             duo(bird, lambda d, b: feeding_bird(d, b, True)), "鹦鹉 · 鸬鹚"),
            (duo(brush, w_ink_paper), "五色笔 · 泼墨",
             duo(lambda d, b: horse(d, b), scroll), "韩干画 · 李陵诗"),
        ]),
        10: ("四支 · 中", "上平四支", "中", [
            (duo(lambda d, b: tea_wine(d, b, wine=True), flowers), "沽酒价 · 国色",
             duo(sword, qin), "剑客 · 琴师"),
            (duo(lambda d, b: w_sunset_cloud(d, b), rain), "晚霞 · 春雨",
             duo(willow, flowers), "柳堤 · 花寺"),
            (duo(cloud, palace), "紫盖 · 黄旗",
             duo(lambda d, b: horse(d, b, True), gate), "青袍 · 白马"),
        ]),
        11: ("四支 · 下", "上平四支", "下", [
            (duo(brush, scroll), "箴 · 赞",
             duo(lambda d, b: tea_wine(d, b, wine=True), inkstone), "缶 · 卮"),
            (duo(lambda d, b: w_goose_firefly(d, b), silk_reel), "萤炤 · 蚕丝",
             duo(blossom, willow), "瑞草 · 灵芝"),
            (duo(temple_gate, mountain_steep), "禹庙 · 尧阶",
             duo(bamboo, blossom), "湘竹 · 海棠"),
        ]),
        12: ("四支 · 末", "上平四支", "末", [
            (duo(grass, flowers), "野葛 · 山栀",
             duo(crane, pine), "仙风 · 道骨"),
            (duo(sword, stone_chime), "专诸剑 · 博浪椎",
             duo(scroll, bridge), "经纬 · 干支"),
            (duo(palace, lambda d, b: w_temple_pavilion(d, b)), "金屋 · 玉楼",
             duo(brush, bamboo), "题柱笔 · 负囊词"),
        ]),
        13: ("五微 · 上", "上平五微", "上", [
            (duo(scroll, goose_letter), "鱼书 · 雁字",
             duo(hut_fence, path_flowers), "草舍 · 柴扉"),
            (duo(two_pheasants, lambda d, b: sun(d, b, "rise")), "雉朝飞 · 鸡晓唱",
             duo(fading_flower, grass), "红瘦 · 绿肥"),
            (duo(flame, armor), "赤壁捷 · 白登危",
             duo(w_water_curtain_moon, w_pine_cypress), "瀑泉 · 老柏"),
        ]),
        14: ("五微 · 中", "上平五微", "中", [
            (duo(ge, armor), "戈 · 甲",
             duo(army_camp, flag), "幄 · 帏"),
            (duo(waves, mountain_steep), "荡荡 · 巍巍",
             duo(angler, melon_fruit), "严滩 · 邵圃"),
            (duo(chrys, grass), "靖菊 · 夷薇",
             duo(hound, rabbit), "狡兔 · 走狗"),
        ]),
        15: ("五微 · 下", "上平五微", "下", [
            (duo(alley, cliff_moon), "乌衣巷 · 燕子矶",
             duo(bamboo_window, pagoda), "鸡窗 · 雁塔"),
            (duo(hat_robe, guan_robe), "祭服 · 朝衣",
             duo(peach_branch, olive_grape), "蟠桃 · 岭荔"),
            (duo(traveler, gate), "久别 · 初归",
             duo(jade_bi, wine_house), "亚父玉斗 · 谪仙酒市"),
        ]),

        16: ("六鱼 · 上", "上平六鱼", "上", [
            (duo(porridge_pot, willow), "羹饭 · 柳榆",
             duo(short_robe, long_robe), "短袖 · 长裾"),
            (duo(blossom, grass), "鸡冠 · 凤尾",
             duo(chrys, lotus), "芍药 · 芙蕖"),
            (duo(sword, scroll), "三尺剑 · 五车书",
             duo(blossom_willow, w_temple_pavilion), "梅蕊 · 山寺"),
        ]),
        17: ("六鱼 · 中", "上平六鱼", "中", [
            (duo(book_window, w_herb_bath), "书箱 · 药柜",
             duo(ox_plow, hoe_man), "耒耜 · 耰锄"),
            (duo(cloud, hound), "采药 · 仙犬",
             duo(snow_door, blossom), "踏雪 · 寻梅"),
            (duo(lambda d, b: rabbit(d, b, moon=True), sun_crow), "玉兔 · 金乌",
             duo(tortoise_shell, lambda d, b: horse(d, b)), "洛龟 · 河马"),
        ]),
        18: ("六鱼 · 下", "上平六鱼", "下", [
            (duo(w_convex_concave, w_dense_sparse), "欹 · 正 · 密 · 疏",
             duo(mountain_layers, stream_curves), "罗浮壶峤 · 水曲山纡"),
            (duo(tiger, bear), "搏虎 · 当熊",
             duo(brush, w_ink_paper), "吟梁父 · 赋子虚"),
            (duo(path_flowers, w_temple_pavilion), "三径风光",
             duo(boatman, waves), "五湖烟景"),
        ]),

        19: ("七虞 · 上", "上平七虞", "上", [
            (duo(lambda d, b: birds_far(d, b, "bird", 3, 0.3), lambda d, b: wine_house(d, b)), "布谷 · 提壶",
             duo(brush, fan), "毛椎 · 羽扇"),
            (duo(palace, gate), "天阙 · 皇都",
             duo(butterfly, bird), "谢蝴蝶 · 郑鹧鸪"),
            (duo(blossom, bamboo), "花肥 · 竹瘦",
             duo(qin, wine_flag), "月下听琴 · 杏花沽酒"),
        ]),
        20: ("七虞 · 中", "上平七虞", "中", [
            (duo(silk_reel, tea_wine), "罗绮 · 茗蔬",
             duo(pine, lambda d, b: pine(d, b)), "柏秀 · 松枯"),
            (duo(jade_bi, dragon_pearl), "返璧 · 还珠",
             duo(waves, boatman), "云梦 · 洞庭"),
            (duo(lamp, ice_floes), "玉烛 · 冰壶",
             duo(hat_robe, ivory_comb), "苍头带 · 绿鬓梳"),
        ]),
        21: ("七虞 · 下", "上平七虞", "下", [
            (duo(tea_wine, guest_bed), "宾主 · 升堂入室",
             duo(qin, go_board), "鼓瑟 · 投壶"),
            (duo(inkstone, dragon_pearl), "砚合璧 · 颂联珠",
             duo(w_wine_pot_tea_stove, wine_house), "提饔 · 当垆"),
            (duo(lambda d, b: sun(d, b, "set"), cloud), "红日尽 · 白云孤",
             duo(w_book_case_stove, w_temple_pavilion), "二酉藏书 · 三吴"),
        ]),
        22: ("七虞 · 末", "上平七虞", "末", [
            (duo(mountain_layers, waves), "北岳 · 西湖",
             duo(leek, w_herb_bath), "苣笋 · 菖蒲"),
            (duo(blossom, bamboo), "梅花数 · 竹叶符",
             duo(w_ink_paper, go_board), "两都赋 · 八阵图"),
            (duo(blossom, lambda d, b: pine(d, b)), "紫荆茂 · 青柏枯",
             duo(sheep, lambda d, b: horse(d, b)), "羝乳 · 马角"),
        ]),

        23: ("八齐 · 上", "上平八齐", "上", [
            (duo(phoenix, lambda d, b: w_dog_cow(d, b)), "鸾凤 · 犬鸡",
             duo(mountain_steep, waves), "塞北 · 关西"),
            (duo(grass_root, peach_branch), "长生 · 益智",
             duo(scroll, jade_gui), "竹策 · 桐圭"),
            (duo(rabbit, lambda d, b: birds_far(d, b, "bird", 2, 0.3)), "狡兔三穴 · 鹪鹩一枝",
             duo(traveler, willow), "甪里策杖 · 於陵辟纑"),
        ]),
        24: ("八齐 · 中", "上平八齐", "中", [
            (duo(bird, hound), "鸣 · 吠",
             duo(lambda d, b: birds_far(d, b, "bird", 2, 0.25), lambda d, b: birds_far(d, b, "bird", 1, 0.7)), "燕语 · 莺啼"),
            (duo(coral, jade_bi), "珊瑚 · 玛瑙",
             duo(w_jade_cinnabar, ice_floes), "琥珀 · 玻璃"),
            (duo(water_clock, lamp), "测蠡 · 燃犀",
             duo(shade_locust, blossom), "榆槐作荫 · 桃李成蹊"),
        ]),
        25: ("八齐 · 下", "上平八齐", "下", [
            (duo(ge, armor), "越赵 · 楚齐",
             duo(willow, peach_branch), "柳岸 · 桃蹊"),
            (duo(bamboo_window, red_door), "纱窗 · 绣户",
             duo(axe_robe, moon_water), "修月斧 · 上天梯"),
            (duo(bow, deer), "射虎 · 存麑",
             duo(lambda d, b: horse(d, b), child_loose), "细柳按辔 · 临泾止啼"),
        ]),

        26: ("九佳 · 上", "上平九佳", "上", [
            (duo(red_door, gate), "门 · 户",
             duo(road_end, alley), "陌 · 街"),
            (duo(two_pheasants, fan), "斗鸡 · 挥麈",
             duo(bun_mist, swallow_pin), "凤髻 · 鸾钗"),
            (duo(mountain_steep, boatman), "楚岫 · 秦淮",
             duo(ding, qin), "石鼎 · 银筝"),
        ]),
        27: ("九佳 · 中", "上平九佳", "中", [
            (duo(hat_robe, straw_sandal), "冠 · 履",
             duo(straw_sandal, hemp_shoe), "袜 · 鞋"),
            (duo(stele, flag), "海角 · 天涯",
             duo(drum, army_camp), "鸡人 · 虎旅"),
            (duo(w_temple_tower, w_temple_pavilion), "东阁 · 小斋",
             duo(w_book_case_stove, bamboo_book), "越绝 · 齐谐"),
        ]),
        28: ("九佳 · 下", "上平九佳", "下", [
            (duo(w_water_curtain_moon, w_temple_pavilion), "水榭 · 山斋",
             duo(peach_branch, lotus), "冰桃 · 雪藕"),
            (duo(water_clock, bell), "漏箭 · 更牌",
             duo(guan_robe, ivory_comb), "翠袖 · 荆钗"),
            (duo(bamboo, moon_water), "竹径风声 · 花溪月影",
             duo(scroll, hoe_man), "携囊贮句 · 荷锸沉酣"),
        ]),
        29: ("九佳 · 末", "上平九佳", "末", [
            (duo(olive_grape, pine), "杞梓 · 桧楷",
             duo(waves, mountain_steep), "水泊 · 山崖"),
            (duo(rolled_sleeve, guan_robe), "舞裙 · 歌袖",
             duo(stele, jade_gui), "玉陛 · 瑶阶"),
            (duo(halberd_sun, tiger), "虎兕 · 狼豺",
             duo(w_book_case_stove, boatman), "马融帐 · 羊侃水斋"),
        ]),

        30: ("十灰 · 上", "上平十灰", "上", [
            (duo(soft_grass, moss_step), "碧草 · 苍苔",
             duo(bookmark, brush_rack), "书签 · 笔架"),
            (duo(lambda d, b: merge2(sun_peak, crescent)(d, b), star_north), "两曜 · 三台",
             duo(palace, w_mount_river), "阆苑 · 蓬莱"),
            (duo(hall_wind, moon_tower), "薰风殿阁 · 皓月楼台",
             duo(lambda d, b: horse(d, b), ant_line), "却马 · 吞蝗"),
        ]),
        31: ("十灰 · 中", "上平十灰", "中", [
            (duo(stream, waves), "沙 · 水",
             duo(flame, dust_pot), "火 · 灰"),
            (duo(snow_door, thunder_cloud), "雨雪 · 风雷",
             duo(library_pavilion, scroll), "书淫 · 传癖"),
            (duo(gorge_water, mountain_steep), "水浒 · 岩隈",
             duo(crabapple_rain, chrys_frost), "春棠 · 秋菊"),
        ]),
        32: ("十灰 · 下", "上平十灰", "下", [
            (duo(lambda d, b: ivory_chopsticks(d, b, cup=True), lambda d, b: w_bamboo_leaf_cup(d, b)), "象箸 · 犀杯",
             duo(flowers, willow), "宫花 · 御柳"),
            (duo(deep_pavilion, high_tower), "峻阁 · 高台",
             duo(bud, grass_root), "花蓓蕾 · 草根荄"),
            (duo(moss_step, snail_wall), "剔藓 · 剜苔",
             duo(ant_line, goose_flock), "蚁闹 · 鸿哀"),
        ]),

        33: ("十一真 · 上", "上平十一真", "上", [
            (duo(xiezhi, qilin_s), "獬豸 · 麒麟",
             duo(hound, goose_letter), "韩卢 · 苏雁"),
            (duo(w_plant_orange_send_plum, pine), "陆橘 · 庄椿",
             duo(cicada, songbird), "蝉鸣 · 莺啭"),
            (duo(flame, stream), "野烧 · 溪流",
             duo(lambda d, b: tea_wine(d, b, wine=True), coins), "酒德 · 钱神"),
        ]),
        34: ("十一真 · 中", "上平十一真", "中", [
            (duo(hat, seal_ribbon), "弹冠 · 结绶",
             duo(sun_clear, spring_grass), "白日 · 青春"),
            (duo(peacock, qilin_s), "金翡翠 · 玉麒麟",
             duo(willow_pond, path_flowers), "柳塘 · 花径"),
            (duo(straw_sandal, hat), "谢屐 · 陶巾",
             duo(pine_bamboo, blossom_willow), "松筠 · 花柳"),
        ]),
        35: ("十一真 · 下", "上平十一真", "下", [
            (duo(incense_burner, flame), "香 · 火",
             duo(sun_peak, bridge), "日观 · 天津"),
            (duo(lamp, scroll), "禅心 · 道眼",
             duo(gorge_water, ice_floes), "三峡水 · 一溪冰"),
            (duo(palace, scroll), "画阁 · 书绅",
             duo(library_pavilion, mountain_steep), "诗书 · 绝域"),
        ]),

        36: ("十二文 · 上", "上平十二文", "上", [
            (duo(red_door, palace), "家 · 国",
             duo(sword, scroll), "武 · 文"),
            (duo(w_four_sages, army_camp), "四辅 · 三军",
             duo(library_pavilion, w_four_books), "九经 · 三史"),
            (duo(chrys, blossom), "菊馥 · 兰芬",
             duo(ape, goose_flock), "巫峡猿啸 · 衡峰雁飞"),
        ]),
        37: ("十二文 · 中", "上平十二文", "中", [
            (duo(bow, scroll), "偃武 · 修文",
             duo(cart, crane), "羊车 · 鹤驾"),
            (duo(sun_peak, w_dawn_dusk), "朝旭 · 晚曛",
             duo(flowers, bamboo), "花艳 · 竹文"),
            (duo(curtain_pillow, wine_house), "道韫解围 · 文君沽酒",
             duo(blossom, spring_grass), "梅似雪 · 稼如云"),
        ]),
        38: ("十二文 · 下", "上平十二文", "下", [
            (duo(mountain_steep, stream), "山明 · 水秀",
             duo(w_four_books, scroll), "五典 · 三坟"),
            (duo(w_ink_paper, scroll), "李杜 · 机云",
             duo(bird, goose_flock), "鸠唤妇 · 雁呼群"),
            (duo(lambda d, b: tea_wine(d, b, wine=True), scroll), "周仆射酒量 · 鲍参军诗才",
             duo(phoenix, tiger), "凤为禽长 · 虎为兽尊"),
        ]),

        39: ("十三元 · 上", "上平十三元", "上", [
            (duo(willow, peach_branch), "柳岸 · 桃源",
             duo(songbird, bird), "莺朋 · 燕友"),
            (duo(fish_jump, crane), "鱼跃沼 · 鹤乘轩",
             duo(dust_pot, snow_door), "范甑 · 袁门"),
            (duo(boatman, blossom_willow), "芳草渡 · 杏花村",
             duo(scroll, chu_guan), "王通献策 · 老子出关"),
        ]),
        40: ("十三元 · 中", "上平十三元", "中", [
            (duo(w_herb_bath, blossom_willow), "药圃 · 花村",
             duo(high_tower, deep_pavilion), "高楼 · 邃阁"),
            (duo(leopard, ape), "赤豹 · 玄猿",
             duo(qin_se, sheng), "鼓瑟 · 吹埙"),
            (duo(blossom, spring_grass), "早梅 · 芳草",
             duo(cliff_moon, golden_valley), "黄岗绝壁 · 金谷芳园"),
        ]),

        41: ("十四寒 · 上", "上平十四寒", "上", [
            (duo(tiger, dragon), "虎踞 · 龙蟠",
             duo(boatman, cart), "龙舟 · 凤辇"),
            (duo(crane, phoenix), "白鹤 · 青鸾",
             duo(lotus_fish, egret_shore), "鱼游荷叶沼 · 鹭立蓼花滩"),
            (duo(lambda d, b: tea_wine(d, b, wine=True), sword_sabre), "阮貂 · 冯铗",
             duo(pillow_dream, bamboo), "梦松 · 画竹"),
        ]),
        42: ("十四寒 · 中", "上平十四寒", "中", [
            (duo(padded_jacket, pillow_dream), "寒毡 · 暖席",
             duo(tea_wine, porridge_pot), "夜饮 · 晨餐"),
            (duo(seal_ribbon, hat), "叔子带 · 仲由冠",
             duo(gate, w_temple_tower), "郏鄏 · 邯郸"),
            (duo(w_sorghum_melon, willow), "嘉禾 · 衰柳",
             duo(yuanliang_zhai, zhongni_tan), "元亮宅 · 仲尼坛"),
        ]),
        43: ("十四寒 · 下", "上平十四寒", "下", [
            (duo(zhu_lian, hua_dong), "朱帘 · 画栋",
             duo(w_bili_pipa, w_temple_pavilion), "彩槛 · 雕栏"),
            (duo(crowd_door, seal_ribbon), "百辟 · 千官",
             duo(phoenix, qilin_s), "怀仁足足 · 抱义般般"),
            (duo(lambda d, b: horse(d, b), lambda d, b: hen_pig(d, b)), "市骨 · 思肝",
             duo(boatman, cart), "双仙同舟 · 连璧同车"),
        ]),

        46: ("一先 · 上", "下平一先", "上", [
            (duo(sun_clear, rain_sky), "晴对雨 · 地对天",
             duo(mountain_layers, spring_grass), "山川 · 草木"),
            (duo(jiaying_ding, wucheng_xian), "郏鄏鼎 · 武城弦",
             duo(w_bend_willow, lotus), "金城柳 · 玉井莲"),
            (duo(blossom_willow, moon_water), "春朝风景 · 秋夜月华",
             duo(dew_blossom, mist_tree), "蔷薇香露 · 杨柳残烟"),
        ]),
        47: ("一先 · 中", "下平一先", "中", [
            (duo(yuan_hong, powder_rouge), "前后相序 · 众丑孤妍",
             duo(warbler_reeds, butterfly_pairs), "莺簧 · 蝶板"),
            (duo(stone_chime, bamboo_book), "击石磬 · 观韦编",
             duo(willow_pond, lotus_fish), "春园花柳 · 秋沼芰荷"),
            (duo(fan, sleep_scholar), "白羽闲客 · 乌纱醉翁",
             duo(wine_flag, fish_boat), "沽酒筛 · 卖鱼船"),
        ]),
        48: ("一先 · 下", "下平一先", "下", [
            (duo(hexagram, water_clock), "离坎震乾 · 一日千年",
             duo(sun_peak, w_mount_river), "尧天舜日 · 蜀水秦川"),
            (duo(suwu_staff, zhengqian_felt), "苏武节 · 郑虔毡",
             duo(halberd_sun, tube_sky), "挥戈退日 · 持管窥天"),
            (duo(blossom, moon_allnight), "寒食花 · 中秋月",
             duo(pillow_dream, gourd_world), "枕中之客 · 壶中之仙"),
        ]),
        49: ("一先 · 末", "下平一先", "末", [
            (duo(w_ink_paper, army_camp), "临仿 · 讨逆平蛮",
             duo(armor, bun_mist), "忠肝义胆 · 雾鬓云鬟"),
            (duo(stele, mountain_steep), "埋笔冢 · 烂柯山",
             duo(w_dragon_long, goose_flock), "龙潜得跃 · 鸟倦知还"),
            (duo(w_birds_pair, qi_bamboo), "鹦鹉绿 · 鹧鸪斑",
             duo(boat_wave, w_snow_thaw), "赤壁夜游 · 蓝关雪拥"),
        ]),

        50: ("二箫 · 上", "下平二箫", "上", [
            (duo(qin_se, sheng), "琴 · 管",
             duo(autumn_sun, spring_thunder), "秋声 · 春色"),
            (duo(star_north, bow), "斗柄 · 弓腰",
             duo(w_drunk_sober, w_flute_jia), "醉客 · 玉箫"),
            (duo(blossom_willow, w_frost_waves), "落花懒扫 · 残叶难烧",
             duo(angler, boat_wave), "渭水投竿 · 江潮万弩"),
        ]),
        51: ("二箫 · 中", "下平二箫", "中", [
            (duo(w_dawn_dusk, w_cloud_rise), "夕 · 朝 · 露地云霄",
             duo(jiaying_ding, w_qin_se), "商彝周鼎 · 殷濩虞韶"),
            (duo(lips, girl_swing), "樊素口 · 小蛮腰",
             duo(cart, horse_rear), "朝天车 · 出塞马"),
            (duo(boat_wave, traveler), "幽兰泛舸 · 芳草联镳",
             duo(autumn_fu, banana_shade), "秋吟蟋蟀 · 雪夜画蕉"),
        ]),
        52: ("二箫 · 下", "下平二箫", "下", [
            (duo(hoe_man, book_window), "耕 · 读",
             duo(ox_plow, hut_fence), "牧 · 樵"),
            (duo(lotus_fish, deer_marsh), "鱼潜藻 · 鹿藏蕉",
             duo(w_qin_se, w_flute_jia), "湘灵鼓瑟 · 嬴女吹箫"),
            (duo(w_snow_bamboo, bridge), "雪点寒梅 · 柳覆平桥",
             duo(moon_water, incense_burner), "月牖 · 篆烟"),
        ]),

        53: ("三肴 · 上", "下平三肴", "上", [
            (duo(bell, drum), "晨钟 · 暮鼓",
             duo(dish if False else porridge_pot, melon_fruit), "野馔 · 山肴"),
            (duo(songbird, magpie_nest), "雉乳 · 鹊巢",
             duo(tiger, hound), "猛虎 · 神獒"),
            (duo(w_moon_stars, w_frost_waves), "疏星荇叶 · 皓月松梢",
             duo(w_face_heart_friend, sword_sabre), "胶漆之交 · 刎颈之交"),
        ]),
        54: ("三肴 · 中", "下平三肴", "中", [
            (duo(song_stage, dance_hall), "歌 · 舞",
             duo(w_ink_paper, w_stitch_paint), "焉乌亥豕 · 獭髓鸾胶"),
            (duo(pup_lamb, w_birds_pair), "一气 · 同胞",
             duo(padded_jacket, hat_robe), "布被 · 绨袍"),
            (duo(w_visit, temple_gate), "花径客访 · 柴扉僧敲",
             duo(rain_sky, w_frost_waves), "夜雨柰 · 秋风茅"),
        ]),
        55: ("三肴 · 下", "下平三肴", "下", [
            (duo(stone_chime, w_bell_maid), "玉磬 · 金铙",
             duo(w_bamboo_chrys, w_dragon_long), "竹林梅岭 · 起凤腾蛟"),
            (duo(curtain_pillow, hat_robe), "鲛绡帐 · 兽锦袍",
             duo(wutong_citrus, spring_grass), "扬州橘柚 · 荆土菁茅"),
            (duo(ant_line, stele), "渡蚁作桥 · 断蛇埋地",
             duo(cricket, w_visit), "蛩响阶前 · 鸡声窗外"),
        ]),

        56: ("四豪 · 上", "下平四豪", "上", [
            (duo(warbler_reeds, butterfly_pairs), "莺簧 · 蝶板",
             duo(w_sorghum_melon, blossom), "麦浪 · 桃涛"),
            (duo(horse_rear, phoenix), "骐骥足 · 凤凰毛",
             duo(bamboo_book, brush), "蠹简 · 兔毫"),
            (duo(w_sorghum_melon, olive_grape), "薏苡 · 葡萄",
             duo(debate_pair, stream_curves), "悬河之口 · 倒峡之词"),
        ]),
        57: ("四豪 · 中", "下平四豪", "中", [
            (duo(peach_branch, blossom), "梅杏 · 李桃",
             duo(flag, pine_bamboo), "棫朴 · 旌旄"),
            (duo(w_wine_tea_named, scroll), "酒仙 · 诗史",
             duo(guest_bed, sword_sabre), "悬一榻 · 梦三刀"),
            (duo(palace, moon_water), "玉堂花烛 · 金殿月轮",
             duo(crane, ape), "孤山看鹤 · 蜀道闻猿"),
        ]),
        58: ("四豪 · 下", "下平四豪", "下", [
            (duo(palace, gate), "台省 · 署曹",
             duo(pavilion_farewell, pup_lamb), "分袂 · 同胞"),
            (duo(w_qin_sword), "鸣琴 · 击剑",
             duo(cart, boat_wave), "返辙 · 回艚"),
            (duo(ivory_chopsticks, sword_sabre), "良借箸 · 操提刀",
             duo(w_wine_tea_named, w_wine_pot_tea_stove), "雀舌 · 羊羔"),
        ]),

        88: ("十五咸 · 上", "下平十五咸", "上", [
            (duo(w_pine_cypress, seal_ribbon), "栽植剃芟 · 二伯三监",
             duo(w_four_sages, w_four_books), "朝臣国老 · 职事官衔"),
            (duo(w_deer_camel, w_books_wine), "鹿麌麌兔毚毚 · 启牍开缄",
             duo(willow, w_birds_pair), "绿杨莺声 · 红杏燕语"),
            (duo(w_wine_pot_tea_stove, pillow_dream), "白酒娱陶令 · 黄粱度吕岩",
             duo(w_stove_lamp, w_snow_thaw), "九夏炎飙 · 三冬寒冽"),
        ]),
        89: ("十五咸 · 中", "下平十五咸", "中", [
            (duo(w_wutong_apricot, w_qin_se), "梧杞柏杉 · 夏濩韶咸",
             duo(stream_curves, gate), "涧瀍溱洧 · 巩洛崤函"),
            (duo(w_ink_paper, mountain_steep), "藏书洞 · 避诏岩",
             duo(w_four_sages, seal_ribbon), "羞献媚 · 嫉工谗"),
            (duo(w_qin_sword, white_general), "少伯霸越 · 浑瑊佐唐",
             duo(w_feast_fairy, w_bili_pipa), "羯鼓三挝 · 琵琶一曲"),
        ]),
        90: ("十五咸 · 下", "下平十五咸", "下", [
            (duo(w_child_hat_angler_coat, boat_wave), "袍笏履衫 · 匹马孤帆",
             duo(w_board_brush, w_gold_jade), "琢磨雕镂 · 刻划镌镵"),
            (duo(w_moon_stars, w_stove_lamp), "星北拱 · 日西衔",
             duo(blossom, stream_curves), "江边桂若 · 海外都咸"),
            (duo(w_qin_sword, w_ink_paper), "游刃有余 · 咄咄空函",
             duo(phoenix, w_temple_pavilion), "彩凤九奏 · 金人三缄"),
        ]),

        85: ("十四盐 · 上", "下平十四盐", "上", [
            (duo(w_deep_shallow, w_high_low), "宽猛冷炎 · 清直尊严",
             duo(w_cloud_rise, crane), "云头雨脚 · 鹤发龙髯"),
            (duo(w_temple_pavilion, seal_ribbon), "风台谏 · 肃堂廉",
             duo(boat_wave, willow), "范蠡归湖 · 陶潜隐径"),
            (duo(w_qin_sword, hexagram), "一剑佩印 · 百钱垂帘",
             duo(w_wine_pot_tea_stove, blossom), "浊酒停杯 · 好花傍座"),
        ]),
        86: ("十四盐 · 中", "下平十四盐", "中", [
            (duo(w_wind_water, w_ice_moon), "连断减添 · 淡泊安恬",
             duo(mountain_steep, w_deep_shallow), "回头极目 · 水底山尖"),
            (duo(w_dance_tree, hexagram), "腰袅袅手纤纤 · 凤卜鸾占",
             duo(ox_plow, w_stove_lamp), "开田种粟 · 煮海成盐"),
            (duo(gate, w_feast_fairy), "张公九世 · 范公千人",
             duo(w_flute_jia, high_tower), "箫弄凤来 · 鼎成龙去"),
        ]),
        87: ("十四盐 · 下", "下平十四盐", "下", [
            (duo(w_four_sages, w_visit), "人对己 · 爱对嫌",
             duo(eyes_brows, w_four_books), "举止观瞻 · 四知三语"),
            (duo(w_ink_paper, w_temple_pavilion), "勤雪案 · 课风檐",
             duo(w_books_wine, silk_reel), "漏箭书笺 · 獭祭香奁"),
            (duo(w_board_brush, w_birds_pair), "题诗更一字 · 来燕卷帘",
             duo(w_history_brush, w_ink_paper), "诗史杜甫 · 笔索江淹"),
        ]),

        83: ("十三覃 · 上", "下平十三覃", "上", [
            (duo(palace, w_temple_pavilion), "宫阙座龛 · 水北天南",
             duo(w_cloud_rise, w_four_sages), "蜃楼蚁郡 · 伟论高谈"),
            (duo(w_pine_cypress, hexagram), "遴杞梓楩楠 · 得一对函三",
             duo(w_jade_cinnabar, silk_reel), "珊瑚枕 · 玳瑁簪"),
            (duo(w_gold_jade, seal_ribbon), "萧王待士 · 卢相欺君",
             duo(w_scholar_monk, w_board_brush), "贾岛敲门 · 张颠濡墨"),
        ]),
        84: ("十三覃 · 下", "下平十三覃", "下", [
            (duo(w_four_sages, w_plant_orange_send_plum), "闻见解谙 · 三橘双柑",
             duo(w_child_hat_angler_coat, w_feast_fairy), "黄童白叟 · 静女奇男"),
            (duo(w_autumn_window, mountain_layers), "秋七七径三三 · 海色山岚",
             duo(w_birds_pair, w_dragon_long), "鸾声哕哕 · 虎视眈眈"),
            (duo(seal_ribbon, gate), "封吏知尼父 · 关人识老聃",
             duo(stream_curves, w_wine_pot_tea_stove), "江相止水 · 吴公贪泉"),
        ]),

        81: ("十二侵 · 上", "下平十二侵", "上", [
            (duo(w_dance_tree, w_new_old), "歌啸吟曲 · 往古来今",
             duo(mountain_steep, boat_wave), "山头水面 · 远浦遥岑"),
            (duo(w_stove_lamp, w_ice_moon), "勤三上 · 惜寸阴",
             duo(jade_bi, w_gold_jade), "卞和献玉 · 杨震四知"),
            (duo(blossom, w_temple_tower), "青皇催芳草 · 白帝急暮砧",
             duo(w_board_brush, silk_reel), "绣虎雕龙 · 描鸾刺凤"),
        ]),
        82: ("十二侵 · 下", "下平十二侵", "下", [
            (duo(mountain_steep, w_snow_thaw), "登眺涉临 · 瑞雪甘霖",
             duo(w_feast_fairy, w_visit), "主欢民乐 · 交浅言深"),
            (duo(gate, w_four_sages), "耻三战 · 乐七擒",
             duo(w_qin_se, cart), "顾曲知音 · 大车槛槛"),
            (duo(w_qin_sword, stream_curves), "紫电青虹 · 高山流水",
             duo(w_ink_paper, w_snow_thaw), "屈子泽畔 · 王郎雪访"),
        ]),

        78: ("十一尤 · 上", "下平十一尤", "上", [
            (duo(w_gold_jade, silk_reel), "荣辱喜忧 · 缱绻绸缪",
             duo(girl_swing, w_duck_goose), "吴娃越女 · 野马沙鸥"),
            (duo(w_wine_pot_tea_stove, w_stove_lamp), "茶解渴 · 酒消愁",
             duo(eyes_brows, w_four_books), "白眼苍头 · 马迁孔子"),
            (duo(ox_plow, angler), "莘野举耜 · 渭滨垂钩",
             duo(hexagram, jade_bi), "龙马游河 · 神龟出洛"),
        ]),
        79: ("十一尤 · 中", "下平十一尤", "中", [
            (duo(w_visit, w_temple_pavilion), "冠履舄裘 · 院小庭幽",
             duo(mountain_steep, stream_curves), "孤嶂耸 · 大江流"),
            (duo(blossom, w_dance_tree), "芳泽园丘 · 越唱吴讴",
             duo(w_two_insects, w_birds_pair), "莺懒燕忙 · 蛩摧蝉退"),
            (duo(w_qin_se, w_moon_stars), "钟子听琴 · 谪仙捉月",
             duo(mountain_layers, boat_wave), "山寂寂 · 水悠悠"),
        ]),
        80: ("十一尤 · 下", "下平十一尤", "下", [
            (duo(w_fish_egret, high_tower), "鱼鸟鹡鸠 · 翠馆红楼",
             duo(w_four_sages, w_autumn_window), "七贤三友 · 爱日悲秋"),
            (duo(w_two_insects, ox_plow), "虎类狗 · 蚁如牛",
             duo(seal_ribbon, w_feast_fairy), "列辟诸侯 · 陈唱隋歌"),
            (duo(high_tower, w_birds_pair), "麒麟阁 · 鹦鹉洲",
             duo(horse_rear, ox_plow), "猎士马蹄 · 牧童牛背"),
        ]),

        76: ("十蒸 · 上", "下平十蒸", "上", [
            (duo(w_lotus_willow, w_nets), "苹蓼莆菱 · 雁弋鱼罾",
             duo(w_thread_hemp, silk_reel), "齐纨鲁绮 · 蜀绵吴绫"),
            (duo(w_dawn_dusk, seal_ribbon), "星没日升 · 九聘三征",
             duo(w_books_wine, w_scholar_monk), "萧何作吏 · 贾岛为僧"),
            (duo(w_square_rule, w_board_brush), "视履循规矩 · 挥斤校准绳",
             duo(boat_wave, fish_boat), "野渡酒舫 · 江天渔灯"),
        ]),
        77: ("十蒸 · 下", "下平十蒸", "下", [
            (duo(w_four_sages, w_four_books), "谈吐称谓 · 冉闵颜曾",
             duo(seal_ribbon, w_scholar_monk), "侯嬴伯嚭 · 祖逖孙登"),
            (duo(w_thread_hemp, w_feast_fairy), "抛白纻 · 宴红绫",
             duo(w_deer_camel, w_two_insects), "逐鹿 · 趋蝇"),
            (duo(w_bell_maid, w_visit), "仁杰姨惭 · 王陵母识",
             duo(w_ink_paper, w_history_brush), "浣花工部 · 凝碧右丞"),
        ]),

        74: ("九青 · 上", "下平九青", "上", [
            (duo(gate, palace), "庚甲巳丁 · 魏阙彤庭",
             duo(blossom, crane), "梅妻鹤子 · 珠箔银屏"),
            (duo(w_duck_goose, w_fish_egret), "鸳浴沼 · 鹭飞汀",
             duo(w_four_sages, w_moon_stars), "寿者相 · 老人星"),
            (duo(w_history_brush, w_wind_rain_bell), "攀桂斧 · 护花铃",
             duo(w_temple_pavilion, mountain_layers), "江阁凭临 · 石栏闲倚"),
        ]),
        75: ("九青 · 下", "下平九青", "下", [
            (duo(w_deep_shallow, w_four_sages), "危乱泰宁 · 纳陛趋庭",
             duo(w_wine_tea_named, w_wine_pot_tea_stove), "金盘玉箸 · 泛梗浮萍"),
            (duo(stream_curves, w_flowers_camp), "群玉圃众芳亭 · 旧典新型",
             duo(ox_plow, w_scholar_monk), "骑牛读史 · 牧豕横经"),
            (duo(w_sorghum_melon, blossom), "禾颖重 · 菜花馨",
             duo(w_frost_waves, w_dance_tree), "旅次凄凉 · 筵前欢笑"),
        ]),

        71: ("八庚 · 上", "下平八庚", "上", [
            (duo(palace, high_tower), "形貌色声 · 夏邑周京",
             duo(w_cloud_rise, stone_chime), "江云涧树 · 玉磬银筝"),
            (duo(w_four_sages, w_birds_pair), "人老老我卿卿 · 晓燕春莺",
             duo(w_stove_lamp, w_snow_thaw), "玄霜玉杵 · 白露金茎"),
            (duo(w_flute_jia, sheng), "君山弄笛 · 缑岭吹笙",
             duo(white_general, w_four_books), "汉高用将 · 赵括知兵"),
        ]),
        72: ("八庚 · 中", "下平八庚", "中", [
            (duo(w_cloud_rise, moon_water), "功业性情 · 月上云行",
             duo(w_dragon_long, horse_rear), "乘龙附骥 · 阆苑蓬瀛"),
            (duo(w_history_brush, w_scholar_monk), "春秋笔 · 月旦评",
             duo(w_gold_jade, jade_bi), "隋珠和璧 · 光照连城"),
            (duo(armor, w_qin_se), "三箭唐将 · 一琴一鹤",
             duo(w_visit, w_feast_fairy), "汉帝求贤 · 宋廷优老"),
        ]),
        73: ("八庚 · 下", "下平八庚", "下", [
            (duo(w_dawn_dusk, w_snow_thaw), "昏旦晦明 · 久雨新晴",
             duo(w_lotus_willow, w_pine_cypress), "蓼湾花港 · 竹友梅兄"),
            (duo(w_scholar_monk, w_lane_road_song), "黄石叟丹丘生 · 犬吠鸡鸣",
             duo(mountain_layers, moon_water), "暮山云外 · 新水月中"),
            (duo(pillow_dream, ox_plow), "半榻午梦 · 一犁春耕",
             duo(seal_ribbon, w_history_brush), "王旦作相 · 刘蕡不第"),
        ]),

        67: ("七阳 · 上", "下平七阳", "上", [
            (duo(high_tower, lotus_fish), "台阁 · 沼塘",
             duo(traveler, w_scholar_monk), "游人 · 隐士"),
            (duo(lips, w_wine_tea_named), "三寸舌九回肠 · 玉液琼浆",
             duo(w_ice_moon, incense_burner), "照胆镜 · 返魂香"),
            (duo(w_qin_sword, bamboo_book), "青萍剑 · 黄卷",
             duo(hexagram, w_four_books), "元亨利贞 · 仁义礼智"),
        ]),
        68: ("七阳 · 中", "下平七阳", "中", [
            (duo(w_red_purple, w_dawn_dusk), "红白绿黄 · 昼永更长",
             duo(w_dragon_long, w_courier_boat), "龙飞凤舞 · 锦缆牙樯"),
            (duo(w_wasp_butterfly, w_birds_pair), "云弁使 · 雪衣娘",
             duo(w_history_brush, w_bili_pipa), "徙鳄 · 求凰"),
            (duo(w_scholar_monk, stream_curves), "落帽 · 流觞",
             duo(w_temple_tower, w_temple_pavilion), "僧占名山 · 客栖胜地"),
        ]),
        69: ("七阳 · 下", "下平七阳", "下", [
            (duo(w_new_old, girl_swing), "衰壮弱强 · 艳饰新妆",
             duo(seal_ribbon, w_square_rule), "御龙司马 · 破竹穿杨"),
            (duo(w_four_books, mountain_layers), "读班马 · 水色山光",
             duo(w_chess_paint, pillow_dream), "仙棋绿橘 · 客枕黄粱"),
            (duo(w_ink_paper, blossom), "池草入诗 · 海棠无香",
             duo(hall_wind, w_wutong_apricot), "画堂帘影 · 金井辘轳"),
        ]),
        70: ("七阳 · 末", "下平七阳", "末", [
            (duo(w_four_sages, w_dawn_dusk), "臣子帝王 · 日月风霜",
             duo(w_temple_tower, w_cloud_rise), "乌台紫府 · 雪牖云房"),
            (duo(hut_tower, gate), "香山社昼锦堂 · 茅屋岩廊",
             duo(w_herb_bath, w_wutong_apricot), "椒壁 · 杏梁"),
            (duo(w_scholar_monk, w_autumn_window), "东壁分光 · 北窗高卧",
             duo(girl_swing, w_lotus_willow), "青镜探春 · 碧筒醉夏"),
        ]),

        63: ("六麻 · 上", "下平六麻", "上", [
            (duo(stream_curves, w_wine_tea_named), "清浊 · 美嘉",
             duo(w_willow_bloom, gate), "花须柳眼 · 屋角檐牙"),
            (duo(hut_tower, boat_wave), "志和宅 · 博望槎",
             duo(w_stove_lamp, w_jade_cinnabar), "乾炉白雪 · 坤鼎丹砂"),
            (duo(w_ice_moon, armor), "沙场月 · 野戍笳",
             duo(w_temple_tower, w_wind_water), "僧舍钟声 · 道家锡影"),
        ]),
        64: ("六麻 · 中", "下平六麻", "中", [
            (duo(w_cloud_rise, w_ant_bees), "雷电雾霞 · 蚁阵蜂衙",
             duo(w_plant_orange_send_plum, w_wine_pot_tea_stove), "寄梅怀橘 · 酿酒烹茶"),
            (duo(w_herb_bath, w_willow_bloom), "宜男益母 · 杨柳蒹葭",
             duo(cart, w_bili_pipa), "班姬辞辇 · 蔡琰胡笳"),
            (duo(w_dance_tree, hut_tower), "舞榭歌楼 · 竹篱茅舍",
             duo(w_autumn_window, w_cane_zheng), "珊枕塞外 · 银筝天涯"),
        ]),
        65: ("六麻 · 下", "下平六麻", "下", [
            (duo(w_moon_stars, w_four_sages), "圆缺正斜 · 笑语咨嗟",
             duo(w_walk_sit, w_frost_waves), "沈腰潘鬓 · 孟笋卢茶"),
            (duo(w_bird_fish, palace), "百舌两头蛇 · 帝里仙家",
             duo(w_four_sages, w_four_books), "尧仁率土 · 舜德流沙"),
            (duo(w_bridge_shoot_melon, w_ink_paper), "桥上纳履 · 壁间笼纱",
             duo(mountain_steep, stream_curves), "远塞风沙 · 长沙烟浪"),
        ]),
        66: ("六麻 · 末", "下平六麻", "末", [
            (duo(w_dense_sparse, w_geese_eagle), "疏密朴华 · 义鹘慈鸦",
             duo(goose_flock, w_thread_hemp), "鹤群雁阵 · 白苎黄麻"),
            (duo(w_scholar_monk, w_lane_road_song), "读三到吟八叉 · 肃静喧哗",
             duo(w_chess_paint, w_bridge_shoot_melon), "围棋把钓 · 沉李浮瓜"),
            (duo(w_feast_fairy, w_stove_lamp), "煮石 · 蒸沙",
             duo(w_wine_tea_named, w_wine_pot_tea_stove), "党尉美酒 · 陶生团茶"),
        ]),

        59: ("五歌 · 上", "下平五歌", "上", [
            (duo(w_high_low, w_dense_sparse), "微巨 · 少多",
             duo(w_ant_bees, hat_robe), "蜂媒蝶使 · 雨笠烟蓑"),
            (duo(eyes_brows, lips), "眉扫 · 面酡",
             duo(w_thread_hemp, silk_reel), "夏葛 · 春罗"),
            (duo(white_general, w_books_wine), "李靖 · 萧何",
             duo(w_ice_moon, silk_reel), "窃药 · 投梭"),
        ]),
        60: ("五歌 · 中", "下平五歌", "中", [
            (duo(w_four_sages, w_deep_shallow), "慈善 · 虐苛",
             duo(w_cloud_rise, w_dance_tree), "缥缈 · 婆娑"),
            (duo(w_bend_willow, w_willow_bloom), "长杨细柳 · 嫩蕊寒莎",
             duo(horse_rear, halberd_sun), "追风马 · 挽日戈"),
            (duo(phoenix, w_duck_goose), "紫诏丹凤 · 黄庭白鹅",
             duo(w_snow_thaw, w_frost_waves), "柳絮雪 · 银河瀑"),
        ]),
        61: ("五歌 · 下", "下平五歌", "下", [
            (duo(w_pine_cypress, lotus_fish), "松竹 · 荇荷",
             duo(w_snow_bamboo, moon_water), "薜荔藤萝 · 梯云步月"),
            (duo(w_lane_road_song, angler), "樵唱 · 渔歌",
             duo(jiaying_ding, w_duck_goose), "升鼎雉 · 听经鹅"),
            (duo(scroll, hut_tower), "北海 · 东坡",
             duo(palace, w_lotus_willow), "华清瓦 · 太液波"),
        ]),
        62: ("五歌 · 末", "下平五歌", "末", [
            (duo(w_nets, w_four_books), "笼槛 · 及第",
             duo(w_jade_cinnabar, w_mount_river), "冰清玉润 · 地利人和"),
            (duo(white_general, w_duck_goose), "韩擒虎 · 荣驾鹅",
             duo(w_frost_waves, moon_water), "青女 · 素娥"),
            (duo(w_board_brush, silk_reel), "朱泚笏 · 谢鲲梭",
             duo(w_child_hat_angler_coat, w_courier_boat), "牧笛 · 渔蓑"),
        ]),

        44: ("十五删 · 上", "上平十五删", "上", [
            (duo(soft_grass, thorn_weed), "露草 · 霜菅",
             duo(jade_bi, gold_ring), "奉璧 · 探镮"),
            (duo(mountain_layers, stream), "山垒垒 · 水潺潺",
             duo(scroll, bamboo_book), "公旦制礼 · 仲尼删诗"),
            (duo(traveler, chu_guan), "灞水驴困 · 函关鸡鸣",
             duo(mountain_steep, leopard_mist), "苍鸿辞塞 · 玄豹隐山"),
        ]),
        45: ("十五删 · 下", "上平十五删", "下", [
            (duo(bun_mist, coil_mist), "雾髻 · 烟鬟",
             duo(songbird, crow), "莺啼 · 鹊噪"),
            (duo(crane, two_ducks), "独鹤 · 双鹇",
             duo(ox_gorge, horse_mount), "黄牛峡 · 金马山"),
            (duo(w_jade_cinnabar, dragon_pearl), "昆山玉 · 合浦珠",
             duo(patched_child, powder_rouge), "老莱斑衣 · 倾城红妆"),
        ]),

    }



def zg_lessons():
    """增广贤文 001–003：每课六则，一图三排六格，一格一则（左半上句、右半下句）。"""
    def cell(a, b):
        return duo(a, b, split_gap=0.06)

    return {
        1: ("昔时贤文", "卷上", "课", [
            (cell(w_four_books, w_chant), "昔时贤文 · 诲汝谆谆",
             cell(bookmark, eyes_brows), "集韵增广 · 多见多闻"),
            (cell(stele, gate), "观今宜鉴古 · 无古不成今",
             cell(w_cross_hands, w_face_heart_friend), "知己知彼 · 将心比心"),
            (cell(w_wine_pot_tea_stove, brush_rack), "酒逢知己饮 · 诗向会人吟",
             cell(crowd_door, guest_bed), "相识满天下 · 知心能几人"),
        ]),
        2: ("近水知鱼性", "卷上", "课", [
            (cell(fish, w_birds_pair), "近水知鱼性 · 近山识鸟音",
             cell(stream_curves, w_face_heart_friend), "易涨易退山溪水 · 易反易覆小人心"),
            (cell(coins, gold_ring), "运去金成铁 · 时来铁似金",
             cell(w_four_books, coins), "读书须用意 · 一字值千金"),
            (cell(w_chant, w_face_heart_friend), "逢人且说三分话 · 未可全抛一片心",
             cell(blossom, willow), "有意栽花花不发 · 无心插柳柳成荫"),
        ]),
        3: ("钱财如粪土", "卷上", "课", [
            (cell(tiger, w_face_heart_friend), "画虎画皮难画骨 · 知人知面不知心",
             cell(coins, jade_bi), "钱财如粪土 · 仁义值千金"),
            (cell(stream, w_cloud_rise), "流水下滩非有意 · 白云出岫本无心",
             cell(w_walk_climb, waves), "当时若不登高望 · 谁信东流海洋深"),
            (cell(horse, w_visit), "路遥知马力 · 事久见人心",
             cell(w_cross_hands, silk_reel), "两人一般心 · 一人一般心"),
        ]),
        4: ("马行无力", "卷上", "课", [
            (cell(horse, hut_fence), "马行无力皆因瘦 · 人不风流只为贫",
             cell(w_cross_hands, w_chant), "饶人不是痴汉 · 痴汉不会饶人"),
            (cell(crowd_door, w_face_heart_friend), "是亲不是亲 · 非亲却是亲",
             cell(stream, hut_fence), "美不美，乡中水 · 亲不亲，故乡人"),
            (cell(blossom, sun_clear), "莺花犹怕春光老 · 岂可教人枉度春",
             cell(w_wine_pot_tea_stove, traveler), "相逢不饮空归去 · 洞口桃花也笑人"),
        ]),
        5: ("红粉佳人", "卷上", "课", [
            (cell(peony_butterfly, coins), "红粉佳人休使老 · 风流浪子莫教贫",
             cell(guest_bed, road_end), "在家不会迎宾客 · 出外方知少主人"),
            (cell(coins, w_herbs_strings), "黄金无假 · 阿魏无真",
             cell(crowd_door, w_face_heart_friend), "客来主不顾 · 应恐是痴人"),
            (cell(crowd_door, mountain_layers), "贫居闹市无人问 · 富在深山有远亲",
             cell(w_chant, crowd_door), "谁人背后无人说 · 哪个人前不说人"),
        ]),
        6: ("有钱道真语", "卷上", "课", [
            (cell(coins, w_chant), "有钱道真语 · 无钱语不真",
             cell(w_wine_pot_tea_stove, w_wine_tea_named), "不信但看筵中酒 · 杯杯先劝有钱人"),
            (cell(crowd_door, hut_fence), "闹里有钱 · 静处安身",
             cell(rain, dust_pot), "来如风雨 · 去似微尘"),
            (cell(waves, road_end), "长江后浪推前浪 · 世上新人赶旧人",
             cell(moon_water, peach_spring), "近水楼台先得月 · 向阳花木早逢春"),
        ]),
        7: ("君行早", "卷上", "课", [
            (cell(traveler, mountain_steep), "君行早 · 更有早行人",
             cell(pine, w_face_heart_friend), "莫信直中直 · 须防仁不仁"),
            (cell(pine, w_chant), "山中有直树 · 世上无直人",
             cell(blossom, sun), "自恨枝无叶 · 莫怨太阳偏"),
            (cell(incense_burner, hexagram), "大家都是命 · 半点不由人",
             cell(spring_grass, ox_plow), "一年之计在于春 · 一生之计在于勤"),
        ]),
        8: ("责人之心责己", "卷上", "课", [
            (cell(eyes_brows, w_face_heart_friend), "责人之心责己 · 恕己之心恕人",
             cell(w_wine_pot_tea_stove, gate), "守口如瓶 · 防意如城"),
            (cell(w_chant, w_face_heart_friend), "宁可人负我 · 切莫我负人",
             cell(w_ink_paper, eyes_brows), "再三须慎意 · 第一莫欺心"),
            (cell(hound, crowd_door), "虎生犹可近 · 人熟不堪亲",
             cell(crowd_door, w_chant), "来说是非者 · 便是是非人"),
        ]),
        9: ("远水难救近火", "卷上", "课", [
            (cell(stream_curves, hut_fence), "远水难救近火 · 远亲不如近邻",
             cell(w_wine_pot_tea_stove, w_chant), "有茶有酒多兄弟 · 急难何曾见一人"),
            (cell(bookmark, go_board), "人情似纸张张薄 · 世事如棋局局新",
             cell(pine_bamboo, w_face_heart_friend), "山中也有千年树 · 世上难逢百岁人"),
            (cell(cart, w_chant), "力微休负重 · 言轻莫劝人",
             cell(crowd_door, hut_fence), "无钱休入众 · 遭难莫寻亲"),
        ]),

        10: ("平生莫作皱眉", "卷上", "课", [
            (cell(w_face_heart_friend, crowd_door), "平生莫作皱眉事 · 世上应无切齿人",
             cell(bookmark, guest_bed), "士者国之宝 · 儒为席上珍"),
            (cell(w_wine_pot_tea_stove, w_chant), "若要断酒法 · 醒眼看醉人",
             cell(w_face_heart_friend, hut_fence), "求人须求大丈夫 · 济人须济急时无"),
            (cell(dew_blossom, w_wine_pot_tea_stove), "渴时一滴如甘露 · 醉后添杯不如无",
             cell(hut_fence, guest_bed), "久住令人贱 · 频来亲也疏"),
        ]),
        11: ("酒中不语真君", "卷上", "课", [
            (cell(w_wine_pot_tea_stove, eyes_brows), "酒中不语真君子 · 财上分明大丈夫",
             cell(w_scholar_monk, pagoda), "出家如初 · 成佛有余"),
            (cell(coins, jue_book), "积金千两 · 不如明解经书",
             cell(horse, hen_pig), "养子不教如养驴 · 养女不教如养猪"),
            (cell(ox_plow, library_pavilion), "有田不耕仓廪虚 · 有书不读子孙愚",
             cell(porridge_pot, w_chant), "仓廪虚兮岁月乏 · 子孙愚兮礼义疏"),
        ]),
        12: ("同君一席话", "卷上", "课", [
            (cell(guest_bed, bookmark), "同君一席话 · 胜读十年书",
             cell(horse, guan_robe), "人不通今古 · 马牛如襟裾"),
            (cell(crowd_door, w_face_heart_friend), "茫茫四海人无数 · 哪个男儿是丈夫",
             cell(w_wine_pot_tea_stove, coins), "白酒酿成缘好客 · 黄金散尽为收书"),
            (cell(w_face_heart_friend, pagoda), "救人一命 · 胜造七级浮屠",
             cell(gate, fish), "城门失火 · 殃及池鱼"),
        ]),

        13: ("庭前生瑞草", "卷上", "课", [
            (cell(blossom, hut_fence), "庭前生瑞草 · 好事不如无",
             cell(coins, ox_plow), "欲求生富贵 · 须下死工夫"),
            (cell(library_pavilion, wind_sweep), "百年成之不足 · 一旦败之有余",
             cell(w_face_heart_friend, stele), "人心似铁 · 官法如炉"),
            (cell(w_chant, flame), "善化不足 · 恶化有余",
             cell(stream_curves, crowd_door), "水太清则无鱼 · 人至察则无徒"),
        ]),
        14: ("知者减半", "卷上", "课", [
            (cell(eyes_brows, w_chant), "知者减半 · 省者全无",
             cell(crowd_door, guest_bed), "在家由父 · 出家从夫"),
            (cell(crowd_door, w_face_heart_friend), "痴人畏妇 · 贤女敬夫",
             cell(w_chant, wind_sweep), "是非终日有 · 不听自然无"),
            (cell(stele, coins), "宁可正而不足 · 不可邪而有余",
             cell(incense_burner, hexagram), "宁可信其有 · 不可信其无"),
        ]),
        15: ("竹篱茅舍风光", "卷上", "课", [
            (cell(hut_fence, w_temple_tower), "竹篱茅舍风光好 · 道院僧堂终不如",
             cell(incense_burner, hexagram), "命里有时终须有 · 命里无时莫强求"),
            (cell(w_temple_tower, library_pavilion), "道院迎仙客 · 书堂隐相儒",
             cell(bamboo, lotus_fish), "庭栽栖凤竹 · 池养化龙鱼"),
            (cell(w_chant, w_face_heart_friend), "结交须胜己 · 似我不如无",
             cell(guest_bed, wind_sweep), "但看三五日 · 相见不如初"),
        ]),

        16: ("人情似水分高", "卷上", "课", [
            (cell(stream_curves, w_cloud_rise), "人情似水分高下 · 世事如云任卷舒",
             cell(w_chant, crowd_door), "会说说都是 · 不会说无礼"),
            (cell(sword, w_face_heart_friend), "磨刀恨不利 · 刀利伤人指",
             cell(coins, hut_fence), "求财恨不得 · 财多害自己"),
            (cell(w_face_heart_friend, porridge_pot), "知足常足 · 终身不辱",
             cell(w_face_heart_friend, incense_burner), "知止常止 · 终身不耻"),
        ]),
        17: ("有福伤财", "卷上", "课", [
            (cell(coins, hut_fence), "有福伤财 · 无福伤己",
             cell(path_flowers, mountain_steep), "差之毫厘 · 失之千里"),
            (cell(w_walk_climb, road_end), "若登高必自卑 · 若涉远必自迩",
             cell(w_ink_paper, eyes_brows), "三思而行 · 再思可矣"),
            (cell(crowd_door, traveler), "使口不如自走 · 求人不如求己",
             cell(hut_fence, mountain_layers), "小时是兄弟 · 长大各乡里"),
        ]),
        18: ("妒财莫妒食", "卷上", "课", [
            (cell(coins, porridge_pot), "妒财莫妒食 · 怨生莫怨死",
             cell(w_face_heart_friend, w_snow_frost_hair), "人见白头嗔 · 我见白头喜"),
            (cell(w_face_heart_friend, stele), "多少少年亡 · 不到白头死",
             cell(w_wall_pass, gate), "墙有逢 · 壁有耳"),
            (cell(hut_fence, crowd_door), "好事不出门 · 恶事传千里",
             cell(w_chant, stele), "贼是小人 · 知过君子"),
        ]),

        19: ("君子固穷", "卷上", "课", [
            (cell(stele, w_chant), "君子固穷 · 小人穷斯滥也",
             cell(hut_fence, coins), "贫穷自在 · 富贵多忧"),
            (cell(w_face_heart_friend, w_chant), "不以我为德 · 反以我为仇",
             cell(stele, path_flowers), "宁向直中取 · 不可曲中求"),
            (cell(eyes_brows, mountain_layers), "人无远虑 · 必有近忧",
             cell(w_face_heart_friend, moon_water), "知我者为我心忧 · 不知我者谓我何求"),
        ]),
        20: ("晴天不肯去", "卷上", "课", [
            (cell(sun_clear, rain_sky), "晴天不肯去 · 只待雨淋头",
             cell(water_clock, stream_curves), "成事莫说 · 覆水难收"),
            (cell(w_chant, crowd_door), "是非只为多开口 · 烦恼皆因强出头",
             cell(w_face_heart_friend, incense_burner), "忍得一时之气 · 免得百日之忧"),
            (cell(tortoise_shell, hut_fence), "近来学得乌龟法 · 得缩头时且缩头",
             cell(gate, stele), "惧法朝朝乐 · 欺公日日忧"),
        ]),
        21: ("人生一世", "卷上", "课", [
            (cell(spring_grass, hut_fence), "人生一世 · 草生一春",
             cell(w_snow_frost_hair, w_ink_paper), "黑发不知勤学早 · 看看又是白头翁"),
            (cell(moon_water, w_face_heart_friend), "月到十五光明少 · 人到中年万事休",
             cell(crowd_door, cart), "儿孙自有儿孙福 · 莫为儿孙作马牛"),
            (cell(incense_burner, mountain_layers), "人生不满百 · 常怀千岁忧",
             cell(w_wine_pot_tea_stove, moon_water), "今朝有酒今朝醉 · 明日愁来明日忧"),
        ]),

        22: ("路逢险处难回", "卷上", "课", [
            (cell(road_end, wind_sweep), "路逢险处难回避 · 事到头来不自由",
             cell(porridge_pot, w_wine_pot_tea_stove), "药能医假病 · 酒不解真愁"),
            (cell(w_chant, stream_curves), "人贫不语 · 水平不流",
             cell(crowd_door, cart), "一家有女百家求 · 一马不行百马忧"),
            (cell(blossom, moon_water), "有花方酌酒 · 无月不登楼",
             cell(w_wine_pot_tea_stove, w_face_heart_friend), "三杯通大道 · 一醉解千愁"),
        ]),
        23: ("深山毕竟藏猛", "卷上", "课", [
            (cell(mountain_steep, stream_curves), "深山毕竟藏猛虎 · 大海终须纳细流",
             cell(blossom, moon_water), "惜花须检点 · 爱月不梳头"),
            (cell(w_face_heart_friend, peony_butterfly), "大抵选他肌骨好 · 不擦红粉也风流",
             cell(guest_bed, gate), "受恩深处宜先退 · 得意浓时便可休"),
            (cell(crowd_door, stele), "莫待是非来入耳 · 从前恩爱反为仇",
             cell(moon_water, angler), "留得五湖明月在 · 不愁无处下金钩"),
        ]),
        24: ("休别有鱼处", "卷上", "课", [
            (cell(lotus_fish, stream_curves), "休别有鱼处 · 莫恋浅滩头",
             cell(traveler, road_end), "去时终须去 · 再三留不住"),
            (cell(w_face_heart_friend, w_chant), "忍一句，息一怒 · 饶一着，退一步",
             cell(cart, w_snow_frost_hair), "三十不豪，四十不富 · 五十将来寻死路"),
            (cell(stele, w_chant), "生不论魂 · 死不认尸",
             cell(crowd_door, guest_bed), "父母恩深终有别 · 夫妻义重也分离"),
        ]),

        25: ("人生似鸟同林", "卷上", "课", [
            (cell(bamboo, crowd_door), "人生似鸟同林宿 · 大限来时各自飞",
             cell(w_face_heart_friend, cart), "人善被人欺 · 马善被人骑"),
            (cell(coins, path_flowers), "人无横财不富 · 马无野草不肥",
             cell(w_face_heart_friend, eyes_brows), "人恶人怕天不怕 · 人善人欺天不欺"),
            (cell(talisman, stele), "善恶到头终有报 · 只争来早与来迟",
             cell(waves, sun_clear), "黄河尚有澄清日 · 岂可人无得运时"),
        ]),
        26: ("得宠思辱", "卷上", "课", [
            (cell(gate, hut_fence), "得宠思辱 · 安居虑危",
             cell(sword, w_wall_pass), "念念有如临敌日 · 心心常似过桥时"),
            (cell(sword, blossom), "英雄行险道 · 富贵似花枝",
             cell(blossom, rain_sky), "人情莫道春光好 · 只怕秋来有冷时"),
            (cell(traveler, road_end), "送君千里 · 终须一别",
             cell(eyes_brows, crowd_door), "但将冷眼看螃蟹 · 看你横行到几时"),
        ]),
        27: ("见事莫说", "卷上", "课", [
            (cell(w_chant, eyes_brows), "见事莫说 · 问事不知",
             cell(gate, hut_fence), "闲事休管 · 无事早归"),
            (cell(crowd_door, stele), "假缎染就真红色 · 也被旁人说是非",
             cell(talisman, sword), "善事可作 · 恶事莫为"),
            (cell(coins, w_face_heart_friend), "许人一物 · 千金不移",
             cell(mountain_layers, jue_book), "龙生龙子 · 虎生豹儿"),
        ]),

        28: ("龙游浅水遭虾", "卷上", "课", [
            (cell(waves, stream_curves), "龙游浅水遭虾戏 · 虎落平阳被犬欺",
             cell(stele, pagoda), "一举首登龙虎榜 · 十年身到风凰池"),
            (cell(library_pavilion, w_ink_paper), "十年窗下无人问 · 一举成名天下知",
             cell(coins, w_wine_pot_tea_stove), "酒债寻常行处有 · 人生七十古来稀"),
            (cell(crowd_door, porridge_pot), "养儿待老 · 积谷防饥",
             cell(spring_grass, path_flowers), "鸡豚狗彘之畜 · 无失其时"),
        ]),
        29: ("数家之口", "卷上", "课", [
            (cell(porridge_pot, crowd_door), "数家之口 · 可以无饥矣",
             cell(coins, w_chant), "常将有日思无日 · 莫把无时当有时"),
            (cell(pagoda, waves), "时来风送腾王阁 · 运去雷轰荐福碑",
             cell(gate, eyes_brows), "入门休问荣枯事 · 观看容颜便得知"),
            (cell(stele, coins), "官清书吏瘦 · 神灵庙祝肥",
             cell(sword, flame), "息却雷霆之怒 · 罢却虎狼之威"),
        ]),

        30: ("饶人算人之本", "卷下", "课", [
            (cell(w_face_heart_friend, stream_curves), "饶人算人之本 · 输人算人之机",
             cell(w_chant, crowd_door), "好言难得 · 恶语易施"),
            (cell(stele, cart), "一言既出 · 驷马难追",
             cell(talisman, eyes_brows), "道吾好者是吾贼 · 道吾恶者是吾师"),
            (cell(sword, w_ink_paper), "路逢侠客须呈剑 · 不是才人莫献诗",
             cell(traveler, library_pavilion), "三人同行 · 必有我师"),
        ]),
        31: ("少壮不努力", "卷下", "课", [
            (cell(traveler, w_snow_frost_hair), "少壮不努力 · 老大徒悲伤",
             cell(talisman, sun_clear), "人有善愿 · 天必佑之"),
            (cell(w_wine_pot_tea_stove, water_clock), "莫饮卯时酒 · 昏昏醉到酉",
             cell(crowd_door, moon_water), "莫骂酉时妻 · 一夜受孤凄"),
            (cell(spring_grass, path_flowers), "种麻得麻 · 种豆得豆",
             cell(eyes_brows, stele), "天眼恢恢 · 疏而不漏"),
        ]),
        32: ("见官莫向前", "卷下", "课", [
            (cell(gate, crowd_door), "见官莫向前 · 做客莫在后",
             cell(porridge_pot, hut_fence), "宁添一斗 · 莫添一口"),
            (cell(eyes_brows, traveler), "螳螂捕蝉 · 岂知黄雀在后",
             cell(coins, w_ink_paper), "不求金玉重重贵 · 但愿儿孙个个贤"),
            (cell(blossom, w_face_heart_friend), "一日夫妻 · 百世姻缘",
             cell(boatman, moon_water), "百世修来同船渡 · 千世修来共枕眠"),
        ]),

        33: ("杀人一万", "卷下", "课", [
            (cell(sword, flame), "杀人一万 · 自损三千",
             cell(sword, crowd_door), "伤人一语 · 利如刀割"),
            (cell(blossom, w_snow_frost_hair), "枯木逢春犹再发 · 人无两度再少年",
             cell(traveler, sun_clear), "未晚先投宿 · 鸡鸣早看天"),
            (cell(mountain_layers, boatman), "将相胸前堪走马 · 公候肚里好撑船",
             cell(porridge_pot, coins), "富人思来年 · 穷人思眼前"),
        ]),
        34: ("世上若要人情", "卷下", "课", [
            (cell(coins, w_face_heart_friend), "世上若要人情好 · 赊去物件莫取钱",
             cell(moon_water, gate), "死生有命 · 富贵在天"),
            (cell(flame, stele), "击石原有火 · 不击乃无烟",
             cell(w_ink_paper, library_pavilion), "为学始知道 · 不学亦徒然"),
            (cell(w_snow_frost_hair, crowd_door), "莫笑他人老 · 终须还到老",
             cell(hut_fence, porridge_pot), "但能依本分 · 终须无烦恼"),
        ]),
        35: ("君子爱财", "卷下", "课", [
            (cell(coins, talisman), "君子爱财 · 取之有道",
             cell(blossom, peony_butterfly), "贞妇爱色 · 纳之以礼"),
            (cell(talisman, stele), "善有善报 · 恶有恶报",
             cell(water_clock, sun_clear), "不是不报 · 日子不到"),
            (cell(stele, w_face_heart_friend), "人而无信 · 不知其可也",
             cell(w_chant, crowd_door), "一人道好 · 千人传实"),
        ]),

        36: ("凡事要好", "卷下", "课", [
            (cell(crowd_door, talisman), "凡事要好 · 须问三老",
             cell(stele, mountain_steep), "若争猩 · 便失大道"),
            (cell(porridge_pot, gate), "年年防饥 · 夜夜防盗",
             cell(spring_grass, path_flowers), "学者如禾如稻 · 不学者如蒿如草"),
            (cell(w_wine_pot_tea_stove, w_chant), "遇饮酒时须饮酒 · 得高歌处且高歌",
             cell(flame, waves), "因风吹火 · 用力不多"),
        ]),
        37: ("不因渔父引", "卷下", "课", [
            (cell(boatman, waves), "不因渔父引 · 怎得见波涛",
             cell(coins, w_wine_pot_tea_stove), "无求到处人情好 · 不饮从他酒价高"),
            (cell(w_chant, crowd_door), "知事少时烦恼少 · 识人多处是非多",
             cell(mountain_steep, sword), "入山不怕伤人虎 · 只怕人情两面刀"),
            (cell(sword, flame), "强中更有强中手 · 恶人须用恶人磨",
             cell(blossom, coins), "会使不在家豪富 · 风流不用着衣多"),
        ]),
        38: ("光阴似箭", "卷下", "课", [
            (cell(sun_clear, moon_water), "光阴似箭 · 日月如梭",
             cell(mountain_layers, crowd_door), "天时不如地利 · 地利不如人和"),
            (cell(coins, porridge_pot), "黄金未为贵 · 安乐值钱多",
             cell(w_ink_paper, library_pavilion), "世上万般皆下品 · 思量唯有读书高"),
            (cell(stele, w_temple_tower), "世间好语书说尽 · 天下名山僧占多",
             cell(talisman, water_clock), "为善最乐 · 为恶难逃"),
        ]),

        39: ("羊有跪乳之恩", "卷下", "课", [
            (cell(crowd_door, blossom), "羊有跪乳之恩 · 鸦有反哺之义",
             cell(traveler, water_clock), "你急他未急 · 人闲心不闲"),
            (cell(talisman, stele), "隐恶扬善 · 执其两端",
             cell(hut_fence, w_face_heart_friend), "妻贤夫祸少 · 子孝父心宽"),
            (cell(porridge_pot, waves), "既坠釜甑 · 反顾无益",
             cell(waves, stream_curves), "翻覆之水 · 收之实难"),
        ]),
        40: ("人生知足何时", "卷下", "课", [
            (cell(water_clock, moon_water), "人生知足何时足 · 人老偷闲且是闲",
             cell(bamboo, cart), "但有绿杨堪系马 · 处处有路透长安"),
            (cell(eyes_brows, w_ink_paper), "见者易 · 学者难",
             cell(coins, porridge_pot), "莫将容易得 · 便作等闲看"),
            (cell(stele, water_clock), "用心计较般般错 · 退步思量事事难",
             cell(traveler, road_end), "道路各别 · 养家一般"),
        ]),
        41: ("从俭入奢易", "卷下", "课", [
            (cell(porridge_pot, coins), "从俭入奢易 · 从奢入俭难",
             cell(w_chant, peony_butterfly), "知音说与知音听 · 不是知音莫与弹"),
            (cell(coins, flame), "点石化为金 · 人心犹未足",
             cell(porridge_pot, hut_fence), "信了肚 · 卖了屋"),
            (cell(blossom, eyes_brows), "他人观花 · 不涉你目",
             cell(crowd_door, traveler), "他人碌碌 · 不涉你足"),
        ]),
        42: ("谁人不爱子孙", "卷下", "课", [
            (cell(crowd_door, coins), "谁人不爱子孙贤 · 谁人不爱千钟粟",
             cell(talisman, eyes_brows), "莫把真心空计较 · 五行不是这题目"),
            (cell(crowd_door, hut_fence), "与人不和 · 劝人养鹅",
             cell(hut_fence, w_ink_paper), "与人不睦 · 劝人架屋"),
            (cell(stele, sun_clear), "但行好事 · 莫问前程",
             cell(stream_curves, flame), "河狭水急 · 人急计生"),
        ]),
        43: ("明知山有虎", "卷下", "课", [
            (cell(mountain_steep, sword), "明知山有虎 · 莫向虎山行",
             cell(traveler, road_end), "路不行不到 · 事不为不成"),
            (cell(crowd_door, w_chant), "人不劝不善 · 钟不打不鸣",
             cell(w_wine_pot_tea_stove, jue_book), "无钱方断酒 · 临老始看经"),
            (cell(pagoda, flame), "点塔七层 · 不如暗处一灯",
             cell(eyes_brows, talisman), "万事劝人休瞒昧 · 举头三尺有神明"),
        ]),
        44: ("但存方寸土", "卷下", "课", [
            (cell(hut_fence, w_face_heart_friend), "但存方寸土 · 留与子孙耕",
             cell(flame, incense_burner), "灭却心头火 · 剔起佛前灯"),
            (cell(stele, coins), "惺惺常不足 · 懵懵作公卿",
             cell(moon_water, mountain_layers), "众星朗朗 · 不如孤月独明"),
            (cell(crowd_door, road_end), "兄弟相害 · 不如自生",
             cell(pagoda, coins), "合理可作 · 小利莫争"),
        ]),
        45: ("牡丹花好空入", "卷下", "课", [
            (cell(peony_butterfly, blossom), "牡丹花好空入目，枣花虽小结实成",
             cell(dew_blossom, coins), "欺老莫欺小，欺人心不明"),
            (cell(spring_grass, sun_clear), "随分耕锄收地利，他时饱满谢苍天",
             cell(flame, water_clock), "得忍且忍，得耐且耐"),
            (cell(flame, mountain_layers), "不忍不耐，小事成大",
             cell(sword, coins), "相论逞英雄，家计渐渐退"),
        ]),
        46: ("贤妇令夫贵", "卷下", "课", [
            (cell(w_face_heart_friend, gate), "贤妇令夫贵，恶妇令夫败",
             cell(crowd_door, sun_clear), "一人有庆，兆民咸赖"),
            (cell(w_snow_frost_hair, mountain_steep), "人老心未老，人穷志莫穷",
             cell(blossom, water_clock), "人无千日好，花无百日红"),
            (cell(sword, eyes_brows), "杀人可恕，情理难容",
             cell(coins, hut_fence), "乍富不知新受用，乍贫难改旧家风"),
        ]),
        47: ("座上客常满", "卷下", "课", [
            (cell(crowd_door, w_wine_pot_tea_stove), "座上客常满，樽中酒不空",
             cell(hut_fence, boatman), "屋漏更遭连年雨，行船又遇打头风"),
            (cell(bamboo, fish), "笋因落箨方成竹，鱼为奔波始化龙",
             cell(bamboo, w_snow_frost_hair), "记得少年骑竹马，看看又是白头翁"),
            (cell(stele, sword), "礼义生于富足，盗贼出于贫穷",
             cell(moon_water, waves), "天上众星皆拱北，世间无水不朝东"),
        ]),
        48: ("君子安平", "卷下", "课", [
            (cell(mountain_layers, stele), "君子安平，达人知命",
             cell(porridge_pot, flame), "忠言逆耳利于行，良药苦口利于病"),
            (cell(sun_clear, stream_curves), "顺天者存，逆天者亡",
             cell(coins, sword), "人为财死，鸟为食亡"),
            (cell(w_face_heart_friend, gate), "夫妻相合好，琴瑟与笙簧",
             cell(hut_fence, crowd_door), "有儿贫不久，无子富不长"),
        ]),
        49: ("善必寿老", "卷下", "课", [
            (cell(stele, sun_clear), "善必寿老，恶必早亡",
             cell(w_wine_pot_tea_stove, flame), "爽口食多偏作药，快心事过恐生殃"),
            (cell(coins, mountain_layers), "富贵定要安本分，贫穷不必枉思量",
             cell(stream_curves, blossom), "画水无风空作浪，绣花虽好不闻香"),
            (cell(coins, porridge_pot), "贪他一斗米，失却半年粮",
             cell(sword, coins), "争他一脚豚，反失一肘羊"),
        ]),
        50: ("龙归晚洞云犹", "卷下", "课", [
            (cell(mountain_layers, waves), "龙归晚洞云犹湿，麝过春山草木香",
             cell(eyes_brows, w_face_heart_friend), "平生只会量人短，何不回头把自量"),
            (cell(traveler, road_end), "见善如不及，见恶如探汤",
             cell(porridge_pot, cart), "人贫志短，马瘦毛长"),
            (cell(flame, crowd_door), "自家心里急，他人未知忙",
             cell(coins, talisman), "贫无达士将金赠，病有高人说药方"),
        ]),
        51: ("触来莫与说", "卷下", "课", [
            (cell(flame, traveler), "触来莫与说，事过心清凉",
             cell(mountain_layers, blossom), "秋至满山多秀色，春来无处不花香"),
            (cell(crowd_door, eyes_brows), "凡人不可貌相，海水不可斗量",
             cell(stream_curves, hut_fence), "清清之水，为土所防"),
            (cell(w_wine_pot_tea_stove, flame), "济济之士，为酒所伤",
             cell(bamboo, dew_blossom), "蒿草之下，或有兰香"),
        ]),
        52: ("茅茨之屋", "卷下", "课", [
            (cell(hut_fence, stele), "茅茨之屋，或有侯王",
             cell(gate, porridge_pot), "无限朱门生饿殍，几多白屋出卿"),
            (cell(w_wine_pot_tea_stove, moon_water), "醉后乾坤大，壶中日月长",
             cell(water_clock, mountain_layers), "万事皆已定，浮生空白茫"),
            (cell(coins, w_face_heart_friend), "千里送毫毛，礼轻仁义重",
             cell(crowd_door, talisman), "一人传虚，百人传实"),
        ]),
        53: ("世事明如镜", "卷下", "课", [
            (cell(eyes_brows, rain_sky), "世事明如镜，前程暗似漆",
             cell(water_clock, cart), "光阴黄金难买，一世如驹过隙"),
            (cell(spring_grass, porridge_pot), "良田万倾，日食一升",
             cell(library_pavilion, guest_bed), "大厦千间，夜眠八尺"),
            (cell(jue_book, w_face_heart_friend), "千经万典，孝义为先",
             cell(gate, sword), "一字入公门，九牛拖不出"),
        ]),
        54: ("衙门八字开", "卷下", "课", [
            (cell(gate, coins), "衙门八字开，有理无钱莫进来",
             cell(coins, porridge_pot), "富从升合起，贫因不算来"),
            (cell(w_ink_paper, gate), "家中无才子，官从何处来",
             cell(water_clock, stele), "万事不由人计较，一生都是命安排"),
            (cell(traveler, road_end), "急行慢行，前程只有多少路",
             cell(rain_sky, eyes_brows), "人间私语，天闻若雷"),
        ]),
        55: ("暗室亏心", "卷下", "课", [
            (cell(eyes_brows, flame), "暗室亏心，神目如电",
             cell(flame, talisman), "一毫之恶，劝人莫作"),
            (cell(w_face_heart_friend, crowd_door), "一毫之善，与人方便",
             cell(sword, w_face_heart_friend), "欺人是祸，饶人是福"),
            (cell(sun_clear, eyes_brows), "天眼恢恢，报应甚速",
             cell(w_ink_paper, incense_burner), "圣贤言语，神钦鬼伏"),
        ]),
        56: ("人各有心", "卷下", "课", [
            (cell(crowd_door, w_face_heart_friend), "人各有心，心各有见",
             cell(traveler, eyes_brows), "口说不如身逢，耳闻不如目见"),
            (cell(crowd_door, sword), "养军千日，用在一朝",
             cell(gate, coins), "国清才子贵，家富轩骄"),
            (cell(sword, w_face_heart_friend), "利刀割体痕易合，恶语伤人恨不消",
             cell(w_snow_frost_hair, talisman), "公道世间唯白发，贵人头上不曾饶"),
        ]),
        57: ("有钱堪出众", "卷下", "课", [
            (cell(coins, crowd_door), "有钱堪出众，无衣懒出门",
             cell(gate, stele), "为官须作相，及第必争先"),
            (cell(spring_grass, bamboo), "苗从地发，树向枝分",
             cell(w_face_heart_friend, hut_fence), "父子和而家不退，兄弟和而家不分"),
            (cell(stele, talisman), "官有正条，民有和约",
             cell(incense_burner, traveler), "闲时不烧香，急时抱佛脚"),
        ]),
        58: ("幸生太平无事", "卷下", "课", [
            (cell(sun_clear, w_snow_frost_hair), "幸生太平无事日，恐逢年老不多时",
             cell(sword, crowd_door), "国乱思良将，家贫思贤妻"),
            (cell(stream_curves, spring_grass), "池塘积水须防旱，田地勤耕足养家",
             cell(bamboo, moon_water), "根深不怕风爷，树正无愁月影斜"),
            (cell(crowd_door, stele), "奉劝君子，各宜守己",
             cell(stele, sun_clear), "只此程式，万无一失"),
        ]),
    }


def main():
    outdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "配图")
    os.makedirs(outdir, exist_ok=True)
    for no, (title, yun, seg, bands) in zg_lessons().items():
        out = os.path.join(outdir, f"lesson{no:03d}.png")
        build(no, title, yun, seg, bands, out)
        print("paint", no, out)


if __name__ == "__main__":
    main()
