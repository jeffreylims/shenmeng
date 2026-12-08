"""家具重绘 v2：给每件家具一点体积感（看得到桌面、腿、缝、把手）。

尺寸按房间里的 w 推：宽 = w*32，高的比例写在各函数里。
只有轮廓和明暗，不加噪点；光仍从左上。
"""
import math
import os
import random
from PIL import Image, ImageDraw

from artkit import C, P

ROOT = os.path.join(os.path.dirname(__file__), "..")
PD = os.path.join(ROOT, "assets/px2/props")

W0, W1, W2, W3, W4 = P["wood"]
W0 = "#33220f"
WH = "#b48d5e"
F0, F1, F2, F3, F4 = P["floor"]
FH = P["floor_hi"]
ST = P["stone"]
BR = "#8a6a3e"
BR_D = "#5d4526"
IRON = ["#2c2b28", "#3b3a35", "#4d4b44"]
IRON_HI = "#6a675c"


def canvas(w, h, col="#00000000"):
    return Image.new("RGBA", (w, h), C(col))


def box(d, x0, y0, x1, y1, fill, top=None, left=None, bottom=None, right=None):
    d.rectangle([x0, y0, x1, y1], fill=C(fill))
    if top: d.line([x0, y0, x1, y0], fill=C(top))
    if left: d.line([x0, y0, x0, y1], fill=C(left))
    if bottom: d.line([x0, y1, x1, y1], fill=C(bottom))
    if right: d.line([x1, y0, x1, y1], fill=C(right))


def grain(d, x0, y0, x1, y1, r, light=None, dark=None, n=5):
    light = light or WH
    dark = dark or W0
    for _ in range(n):
        y = r.randint(y0, y1)
        x = r.randint(x0, x1 - 3)
        ln = r.randint(3, max(4, (x1 - x0) // 3))
        d.line([x, y, min(x1, x + ln), y], fill=C(light if r.random() > 0.5 else dark))


def shadow(d, x0, x1, y):
    d.rectangle([x0, y, x1, y + 2], fill=C("#1c120a"))
    d.rectangle([x0 + 3, y + 2, x1 - 3, y + 3], fill=C("#241809"))


# ---------------- 家具 ----------------

def table():
    w, h = 64, 48
    r = random.Random(3)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    # 桌腿
    for lx in (8, 50):
        box(d, lx, 18, lx + 8, h - 4, W2, top=W4, left=W4, bottom=W0, right=W0)
        d.line([lx + 2, 22, lx + 2, h - 8], fill=C(WH))
    # 横撑
    box(d, 12, 34, 52, 38, W1, top=W3, bottom=W0)
    # 桌面：顶面 + 前立面
    box(d, 0, 4, w - 1, 16, W3, top=WH, left=W4, bottom=W1, right=W0)
    box(d, 2, 6, w - 3, 12, W4, top="#b08a5c")
    grain(d, 2, 7, w - 3, 11, r, n=6)
    box(d, 0, 16, w - 1, 21, W1, top=W2, bottom=W0)
    # 桌沿高光与投影
    d.line([0, 17, w - 1, 17], fill=C(WH))
    shadow(d, 2, w - 3, h - 3)
    return im


def counter():
    w, h = 160, 56
    r = random.Random(4)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    # 柜体
    box(d, 0, 14, w - 1, h - 4, W2, top=W4, left=W3, bottom=W0, right=W0)
    # 台面
    box(d, 0, 6, w - 1, 16, W4, top=WH, left=WH, bottom=W1)
    d.line([0, 7, w - 1, 7], fill=C("#b99566"))
    grain(d, 3, 9, w - 4, 14, r, n=14)
    # 立面门板
    for px in (10, 58, 106):
        box(d, px, 22, px + 42, h - 8, W1, top=W3, left=W3, bottom=W0, right=W0)
        box(d, px + 4, 26, px + 38, h - 12, W2, top=W3, left=W1)
        d.line([px + 4, 26, px + 38, 26], fill=C(W3))
        # 铜把手
        d.ellipse([px + 30, 34, px + 36, 41], fill=C(BR))
        d.ellipse([px + 31, 35, px + 35, 40], fill=C("#c09a63"))
    # 脚踏铜条
    d.line([4, h - 6, w - 5, h - 6], fill=C("#a07a44"))
    d.line([4, h - 5, w - 5, h - 5], fill=C("#5c421f"))
    shadow(d, 2, w - 3, h - 3)
    return im


def cabinet():
    w, h = 64, 92
    r = random.Random(5)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    box(d, 0, 0, w - 1, h - 4, W2, top=W3, left=W4, bottom=W0, right=W0)
    # 顶冠线脚
    box(d, 0, 0, w - 1, 6, W4, top="#b08a5c", bottom=W1)
    box(d, 2, 6, w - 3, h - 8, W1)
    for px in (6, 33):
        box(d, px, 9, px + 25, h - 10, W2, top=W3, left=W3, right=W0, bottom=W0)
        box(d, px + 3, 12, px + 22, h - 13, W1, top=W3)
        grain(d, px + 4, 14, px + 21, h - 15, r, n=3)
        # 铰链
        for hy in (20, h - 24):
            d.rectangle([px + 1, hy, px + 4, hy + 3], fill=C(IRON[1]))
        # 把手
        d.ellipse([px + 18, h // 2 - 3, px + 22, h // 2 + 3], fill=C(BR))
    # 底座
    box(d, 0, h - 6, w - 1, h - 3, W0, top=W1)
    shadow(d, 2, w - 3, h - 3)
    return im


def shelf():
    w, h = 96, 76
    r = random.Random(6)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    # 背板 + 侧板
    box(d, 0, 2, w - 1, h - 3, W1, top=W2, left=W3, bottom=W0, right=W0)
    box(d, 3, 6, w - 4, h - 5, W0)
    # 三层隔板
    for i, y in enumerate((28, 50, 70)):
        box(d, 2, y, w - 3, y + 4, W3, top=WH, bottom=W1)
    # 瓶罐与书
    rng = random.Random(11)
    for i, y in enumerate((10, 32, 54)):
        x = 6
        while x < w - 10:
            kind = rng.choice(["jar", "book", "bottle"])
            if kind == "jar":
                bw = rng.randint(7, 10); bh = rng.randint(11, 16)
                col = rng.choice(["#7d8a76", "#8f7d59", "#6f7f86", "#94795a"])
                box(d, x, y + 18 - bh, x + bw, y + 18, col, top="#b9b39f", left="#a6a08b", bottom="#3a3529")
                box(d, x + 2, y + 15 - bh, x + bw - 2, y + 17 - bh, "#4a3b28")
            elif kind == "book":
                bw = rng.randint(5, 8); bh = rng.randint(12, 16)
                box(d, x, y + 18 - bh, x + bw, y + 18, rng.choice(["#5a3f2c", "#4a3a44", "#3e4a3c"]), top="#8a7150")
            else:
                bw = rng.randint(6, 8); bh = rng.randint(14, 18)
                box(d, x + 1, y + 18 - bh, x + bw - 1, y + 18, "#4f5f56", top="#7d8f7f", left="#6a7c70")
                d.rectangle([x + 3, y + 15 - bh, x + bw - 3, y + 16 - bh], fill=C("#39443c"))
            x += bw + rng.randint(2, 4)
    shadow(d, 2, w - 3, h - 3)
    return im


def bed():
    w, h = 64, 92
    r = random.Random(7)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    # 床头
    box(d, 0, 0, w - 1, 20, W2, top=W3, left=W4, bottom=W0)
    box(d, 3, 4, w - 4, 16, W1, top=W3)
    # 床架
    box(d, 0, 18, w - 1, h - 6, W1, left=W2, bottom=W0, right=W0)
    # 褥子 + 被子
    box(d, 2, 22, w - 3, h - 10, "#8a7f6b", top="#a99d86", left="#9a8f79")
    box(d, 2, 46, w - 3, h - 12, "#6f7c80", top="#93a0a2", left="#828f93", bottom="#4a5256")
    # 被子折边
    box(d, 2, 46, w - 3, 51, "#8e9a9c", top="#b0babb")
    # 枕头
    box(d, 8, 26, w - 9, 42, "#b3ab95", top="#d2c9b0", left="#c6bda3", bottom="#8a8271")
    d.line([12, 30, w - 12, 30], fill=C("#cfc6ad"))
    # 床尾板
    box(d, 0, h - 12, w - 1, h - 6, W2, top=W3, bottom=W0)
    shadow(d, 2, w - 3, h - 3)
    return im


def wardrobe():
    w, h = 64, 96
    r = random.Random(8)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    box(d, 0, 2, w - 1, h - 4, W2, top=W3, left=W4, bottom=W0, right=W0)
    # 顶部线脚
    box(d, 0, 0, w - 1, 7, W4, top="#b08a5c", bottom=W1)
    box(d, 2, 8, w - 3, h - 8, W1, top=W2)
    for px in (5, 33):
        box(d, px, 11, px + 25, h - 10, W2, top=W3, left=W3, right=W0, bottom=W0)
        box(d, px + 3, 14, px + 22, h - 13, W1, top=W3)
        grain(d, px + 4, 16, px + 21, h - 15, r, n=4)
        d.ellipse([px + 18, h // 2 - 4, px + 23, h // 2 + 3], fill=C(BR))
        d.ellipse([px + 19, h // 2 - 3, px + 22, h // 2 + 2], fill=C("#c29c66"))
        for hy in (18, h - 26):
            d.rectangle([px + 1, hy, px + 4, hy + 3], fill=C(IRON[1]))
    box(d, 0, h - 7, w - 1, h - 4, W0, top=W1)
    shadow(d, 2, w - 3, h - 3)
    return im


def chair():
    w, h = 32, 46
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    # 靠背两根立柱 + 三根横档
    for bx in (4, 24):
        box(d, bx, 2, bx + 4, 26, W3, top=WH, left=W4, bottom=W0)
    for y in (6, 12, 18):
        box(d, 5, y, 26, y + 4, W2, top=W4, bottom=W1)
    # 坐面
    box(d, 1, 24, w - 2, 31, W4, top="#b08a5c", left=W4, bottom=W1)
    # 腿
    for lx in (5, 23):
        box(d, lx, 31, lx + 4, h - 4, W2, left=W3, bottom=W0)
    box(d, 6, 36, 26, 39, W1, top=W2)
    shadow(d, 3, w - 4, h - 4)
    return im


def stool():
    w, h = 32, 32
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    box(d, 2, 6, w - 3, 15, W3, top=WH, left=W4, bottom=W1)
    d.line([4, 8, w - 5, 8], fill=C("#b08a5c"))
    for lx in (6, 22):
        box(d, lx, 15, lx + 4, h - 4, W1, left=W2, bottom=W0)
    box(d, 7, 22, 24, 25, W1, top=W2)
    shadow(d, 4, w - 5, h - 4)
    return im


def desk():
    w, h = 96, 52
    r = random.Random(9)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    # 抽屉柜体
    box(d, 2, 16, 30, h - 4, W2, top=W4, left=W3, bottom=W0)
    for y in (22, 34):
        box(d, 5, y, 27, y + 9, W1, top=W3, bottom=W0)
        d.ellipse([14, y + 3, 18, y + 7], fill=C(BR))
    # 桌面
    box(d, 0, 6, w - 1, 18, W3, top=WH, left=W4, bottom=W1)
    grain(d, 3, 9, w - 4, 16, r, n=10)
    # 右侧腿
    box(d, w - 10, 18, w - 4, h - 4, W2, left=W3, bottom=W0)
    box(d, 34, 20, 84, 24, W1, top=W2)
    shadow(d, 2, w - 3, h - 3)
    return im


def ladder():
    w, h = 32, 96
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    for x in (4, 23):
        box(d, x, 2, x + 5, h - 3, W3, top=WH, left=W4, bottom=W0, right=W1)
    for y in range(10, h - 8, 13):
        box(d, 6, y, 26, y + 4, W2, top=W4, bottom=W0)
        d.line([7, y + 1, 25, y + 1], fill=C(WH))
    shadow(d, 2, w - 3, h - 3)
    return im


def cratebig():
    w, h = 64, 58
    r = random.Random(10)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    box(d, 0, 4, w - 1, h - 4, W2, top=W3, left=W3, bottom=W0, right=W0)
    # 横板
    for y in (6, 20, 34, 48):
        box(d, 2, y, w - 3, y + 10, W2, top=W4, bottom=W1)
    # 斜撑
    d.line([2, 6, w - 3, h - 6], fill=C(W1))
    d.line([3, 6, w - 2, h - 6], fill=C(W3))
    d.line([w - 3, 6, 2, h - 6], fill=C(W1))
    for x in (4, w - 6):
        for y in (10, h - 10):
            d.rectangle([x, y, x + 2, y + 2], fill=C(IRON[0]))
    shadow(d, 2, w - 3, h - 3)
    return im


def barrel():
    w, h = 32, 40
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    # 桶身：中间鼓
    for y in range(6, h - 4):
        t = (y - 6) / (h - 10)
        half = int(10 + 3 * math.sin(t * math.pi))
        box(d, 16 - half, y, 16 + half, y + 1, W2 if t < 0.5 else W1)
    for x in range(4, 28, 3):
        d.line([x, 8, x, h - 6], fill=C(W1))
    # 桶箍
    for y in (9, 19, h - 8):
        d.line([5, y, 26, y], fill=C("#5a5248"))
        d.line([5, y + 1, 26, y + 1], fill=C("#7a7060"))
    # 桶盖
    d.ellipse([6, 3, 26, 12], fill=C(W3), outline=C(WH))
    shadow(d, 4, 28, h - 4)
    return im


def drum():
    w, h = 32, 40
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    box(d, 6, 8, 26, h - 4, "#4a4c48", top="#6d6f68", left="#5c5e58", bottom="#2e302c")
    for y in (14, 24, 33):
        d.line([6, y, 26, y], fill=C("#2c2e2a"))
    d.ellipse([6, 3, 26, 12], fill=C("#5a5c55"), outline=C("#83857b"))
    d.ellipse([10, 6, 22, 10], fill=C("#3a3c37"))
    # 油渍
    d.line([8, 20, 12, 30], fill=C("#1f1b12"))
    shadow(d, 5, 27, h - 4)
    return im


def rug():
    w, h = 160, 96
    r = random.Random(12)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    box(d, 2, 4, w - 3, h - 6, "#5d3a30", top="#7a5142", left="#6d463a", bottom="#432a24")
    box(d, 10, 12, w - 11, h - 14, "#4d2f28", top="#6b463a")
    # 菱形纹
    for i in range(4):
        for j in range(2):
            cx = 30 + i * 33
            cy = 30 + j * 36
            d.line([cx - 9, cy, cx, cy - 9], fill=C("#8a5f48"))
            d.line([cx, cy - 9, cx + 9, cy], fill=C("#8a5f48"))
            d.line([cx + 9, cy, cx, cy + 9], fill=C("#8a5f48"))
            d.line([cx, cy + 9, cx - 9, cy], fill=C("#8a5f48"))
    # 磨损
    for _ in range(10):
        x, y = r.randrange(12, w - 16), r.randrange(14, h - 16)
        d.line([x, y, x + r.randint(3, 9), y], fill=C("#3b2520"))
    return im


def machine():
    w, h = 128, 96
    r = random.Random(13)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    # 底座
    box(d, 0, h - 16, w - 1, h - 2, "#3c3b36", top="#5e5d55", bottom="#22221f")
    # 机身
    box(d, 6, 22, w - 26, h - 16, "#4b4d47", top="#6f7268", left="#5c5f57", bottom="#2c2e29", right="#333530")
    # 锅炉门
    box(d, 16, 44, 52, h - 24, "#3a3b36", top="#585a52", bottom="#242521")
    d.ellipse([24, 52, 44, h - 32], fill=C("#2a2b27"), outline=C("#6a6c62"))
    d.ellipse([29, 58, 39, h - 38], fill=C("#c98e3e"))
    # 管道
    for y in (30, 36):
        box(d, 56, y, 78, y + 5, "#5b5a50", top="#8a887a", bottom="#2e2e28")
    d.rectangle([78, 24, 88, 44], fill=C("#4f4e46"), outline=C("#7d7b6e"))
    # 表盘
    for cx in (70, 92, 112):
        d.ellipse([cx - 7, 10, cx + 7, 26], fill=C("#3a3b36"), outline=C("#8b897c"))
        d.ellipse([cx - 5, 12, cx + 5, 24], fill=C("#d8cfb4"))
        d.line([cx, 18, cx + 3, 14], fill=C("#2a2620"))
    # 飞轮
    d.ellipse([w - 30, 30, w - 4, 78], fill=C("#3d3e39"), outline=C("#6c6d63"))
    d.ellipse([w - 25, 35, w - 9, 73], fill=C("#2d2e2a"))
    for a in range(0, 360, 45):
        x = (w - 17) + int(10 * math.cos(math.radians(a)))
        y = 54 + int(10 * math.sin(math.radians(a)))
        d.line([w - 17, 54, x, y], fill=C("#5a5b52"))
    # 煤堆
    for _ in range(20):
        x, y = r.randrange(8, 40), r.randrange(h - 20, h - 8)
        d.rectangle([x, y, x + 2, y + 2], fill=C("#1d1a16"))
    shadow(d, 4, w - 5, h - 4)
    return im


def fireplace():
    w, h = 96, 64
    r = random.Random(14)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    # 石砌外框
    box(d, 0, 8, w - 1, h - 3, ST[2], top=ST[4], left=ST[3], bottom=ST[0], right=ST[1])
    for y in range(12, h - 8, 9):
        d.line([2, y, w - 3, y], fill=C(ST[0]))
    for x in range(10, w - 6, 14):
        d.line([x, 10, x, h - 5], fill=C(ST[1]))
    # 台面
    box(d, 0, 4, w - 1, 12, ST[4], top=ST[4] and "#8b897c", bottom=ST[0])
    # 炉膛
    box(d, 18, 20, w - 19, h - 4, "#221c17", top="#120e0b", left="#3a3129", right="#3a3129")
    d.arc([18, 12, w - 19, 48], 180, 360, fill=C("#5a564b"))
    # 火
    for i, (fx, fw) in enumerate(((34, 12), (46, 16), (58, 10))):
        d.rectangle([fx, h - 12 - fw, fx + fw // 2, h - 6], fill=C("#c9702c" if i % 2 else "#e09a3f"))
        d.rectangle([fx + 2, h - 16 - fw // 2, fx + fw // 2 - 1, h - 10], fill=C("#f0c46a"))
    # 柴
    for dx in (-6, 0, 6):
        d.line([44 + dx, h - 6, 56 + dx, h - 12], fill=C("#3a2716"))
    shadow(d, 3, w - 4, h - 3)
    return im


PROPS = {
    "table": table, "counter": counter, "cabinet": cabinet, "shelf": shelf,
    "bed": bed, "wardrobe": wardrobe, "chair": chair, "stool": stool,
    "desk": desk, "ladder": ladder, "cratebig": cratebig, "barrel": barrel,
    "drum": drum, "rug": rug, "machine": machine, "fireplace": fireplace,
}


def main():
    for name, fn in PROPS.items():
        im = fn()
        im.save(os.path.join(PD, name + ".png"))
        print(name, im.size)


if __name__ == "__main__":
    main()
