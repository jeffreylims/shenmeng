"""v24 第三批：室内地板 —— 顺纹木板（错行板头 / 节疤 / 磨损）+ 机房石板。

关键：不要再是整屏一条条横线。每块板自己一个色阶，板头（竖缝）按行错开，
板缝 1px 压暗 + 下沿 1px 受光，磨出来的地方提亮、洒过酒的地方压暖暗。
"""
import os
import random

from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")
TD = os.path.join(ROOT, "assets/px2/tiles")
T = 32

F = ["#4a3220", "#553a26", "#5e412b", "#684a31", "#725236", "#7d5b3c"]
F_HI = "#8d6a46"
F_SEAM = "#33220f"
F_DARK = "#2b1c0e"
# 机房石板
S = ["#45443e", "#4f4e47", "#58564e", "#615f56", "#6a685e"]
S_MORTAR = "#33332e"
S_HI = "#7a786d"


def C(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), C(c) if isinstance(c, str) else c)


def hline(im, y, x0, x1, c):
    for x in range(x0, x1):
        put(im, x, y, c)


def floor_wood(seed, dark=False):
    r = random.Random(600 + seed)
    base = ["#3a2718", "#422d1c", "#4a341f", "#523a23"] if dark else F
    im = Image.new("RGBA", (T, T), C(base[2]))
    BH = 8                       # 板厚 8px
    for bi in range(4):
        y0 = bi * BH
        tone = C(r.choice(base))
        # 板身：底色的同时，沿长度方向加一点明暗起伏
        for y in range(y0, y0 + BH - 1):
            for x in range(T):
                put(im, x, y, tone)
        for _ in range(5):                       # 顺纹长线
            y = y0 + r.randint(1, BH - 3)
            x0 = r.randint(0, T - 4)
            ln = r.randint(4, 16)
            for x in range(x0, min(T, x0 + ln)):
                put(im, x, y, F_DARK if r.random() < 0.6 else C(base[-1]))
        # 板缝：下沿压暗 + 再下方 1px 受光
        hline(im, y0 + BH - 1, 0, T, F_SEAM)
        # 板头（竖缝）：每块板 1–2 个，位置按行错开
        for _ in range(1 if r.random() < 0.55 else 0):
            x = r.randrange(2, T - 2)
            for y in range(y0, y0 + BH - 1):
                put(im, x, y, F_SEAM)
            put(im, x + 1, y0 + BH - 1, F_SEAM)
            # 板头处的钉
            put(im, x - 1, y0 + 2, "#6e5a40")
            put(im, x - 1, y0 + BH - 4, "#6e5a40")
        # 节疤
        if r.random() < 0.28:
            x, y = r.randint(3, T - 4), y0 + r.randint(2, BH - 3)
            put(im, x, y, F_DARK)
            put(im, x + 1, y, F_DARK)
            put(im, x, y - 1, "#5c4230")
        # 磨损/洒痕
        if r.random() < 0.4:
            x, y = r.randint(2, T - 6), y0 + r.randint(1, BH - 2)
            ln = r.randint(3, 7)
            for i in range(ln):
                put(im, x + i, y, F_HI)
            put(im, x, y + 1, C(base[-1]))
    return im


def floor_stone(seed):
    r = random.Random(640 + seed)
    im = Image.new("RGBA", (T, T), C(S_MORTAR))
    # 两行石板，错缝；块大小 12–16×10–14
    rows = [(0, 12), (12, 10), (22, 10)]
    for ri, (y0, hh) in enumerate(rows):
        x = -r.randint(2, 8) if ri % 2 else 0
        while x < T:
            w = r.randint(10, 16)
            tone = C(r.choice(S))
            for y in range(y0, min(T, y0 + hh)):
                for xx in range(max(0, x), min(T, x + w)):
                    put(im, xx, y, tone)
            # 块内受光（左上）与磨损
            for xx in range(max(0, x + 1), min(T, x + w - 1)):
                put(im, xx, y0 + 1, S_HI if r.random() < 0.7 else tone)
            for yy in range(y0 + 1, min(T, y0 + hh - 1)):
                put(im, max(0, x), yy, S[0])
            for yy in range(y0 + 1, min(T, y0 + hh - 1)):
                put(im, min(T - 1, x + w - 1), yy, "#2b2b27")
            for _ in range(r.randint(1, 4)):
                put(im, r.randint(max(0, x + 2), min(T - 1, x + w - 2)),
                    r.randint(y0 + 2, min(T - 1, y0 + hh - 2)), "#3c3c36")
            x += w
            for y in range(y0, min(T, y0 + hh)):
                if x < T:
                    put(im, x, y, S_MORTAR)
    return im


def colors(im):
    return len({p for p in im.convert("RGBA").getdata() if p[3] > 0})


OUTS = {
    "floor_wood0": lambda: floor_wood(0),
    "floor_wood1": lambda: floor_wood(1),
    "floor_wood2": lambda: floor_wood(2),
    "floor_wood_dark": lambda: floor_wood(3, dark=True),
    "floor_stone": lambda: floor_stone(0),
}


def main():
    for name, fn in OUTS.items():
        im = fn()
        im.save(os.path.join(TD, name + ".png"))
        print(f"{name:<16} colors={colors(im)}")


if __name__ == "__main__":
    main()
