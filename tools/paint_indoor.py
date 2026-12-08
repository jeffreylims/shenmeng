"""室内地板重绘 v2：长木板（顺纹、板缝、磨痕）与错缝石地。

只覆盖 floor_wood0..2、floor_wood_dark、floor_stone。
"""
import os
import random
from PIL import Image

from artkit import C, put, save

ROOT = os.path.join(os.path.dirname(__file__), "..")
TD = os.path.join(ROOT, "assets/px2/tiles")
T = 32

WOOD = ["#4e351f", "#5b3f26", "#67482c", "#735132", "#815c3a", "#8f6742"]
WOOD_HI = "#a1794f"
WOOD_DARK = "#3a2717"

FLOOR = ["#3d3327", "#4a3f31", "#564a39", "#635542", "#705f4a"]
FLOOR_HI = "#8a775d"


def wood_floor(seed=0, dark=False):
    r = random.Random(50 + seed)
    palette = WOOD if not dark else ["#33220f", "#3d2814", "#472f19", "#523720", "#5d3f26", "#6a482c"]
    hi = WOOD_HI if not dark else "#7d5c38"
    im = Image.new("RGBA", (T, T), C(palette[2]))
    load = im.load()
    # 4 块板，每块 8px，板缝在 0/8/16/24
    for band in range(4):
        y0 = band * 8
        base = palette[r.choice([1, 2, 2, 3])]
        for y in range(y0, y0 + 8):
            for x in range(T):
                load[x, y] = C(base)
        # 顺纹：横向长线，少量断续
        for _ in range(3):
            gy = y0 + r.randint(1, 6)
            x = r.randint(0, 8)
            while x < T:
                ln = r.randint(4, 14)
                for i in range(ln):
                    if x + i < T:
                        put(im, x + i, gy, C(palette[3] if r.random() > 0.35 else palette[1]))
                x += ln + r.randint(3, 9)
        # 上缘受光，下缘压暗
        for x in range(T):
            load[x, y0] = C(WOOD_DARK)
            load[x, y0 + 1] = C(palette[4] if not dark else palette[4])
            load[x, y0 + 7] = C(palette[0])
    # 磨痕：斜向的浅划痕
    for _ in range(4):
        x, y = r.randrange(0, 26), r.randrange(1, 31)
        for i in range(r.randint(3, 8)):
            put(im, x + i, y + (i // 3), C(palette[4] if r.random() > 0.4 else palette[1]))
    # 钉眼：板缝上两处
    for _ in range(2):
        x = r.choice([2, 16, 30])
        put(im, x, r.choice([1, 9, 17, 25]), C("#241505"))
    return im


def wall_panel(seed=0, side=False):
    """室内墙：竖向护墙板，比地板暗一档，缝里压深。"""
    r = random.Random(80 + seed)
    im = Image.new("RGBA", (T, T), C("#3b2a1a"))
    load = im.load()
    for bx in range(0, T, 8):
        tone = ["#332413", "#3b2a1a", "#43301d"][r.choice([0, 1, 1, 2])]
        for y in range(3, T):
            for x in range(bx, min(T, bx + 8)):
                load[x, y] = C(tone)
        # 板缝
        for y in range(3, T):
            put(im, bx, y, C("#201509"))
            if bx + 1 < T:
                put(im, bx + 1, y, C("#4c361f") if r.random() > 0.35 else C(tone))
        # 木纹竖线
        for _ in range(3):
            gy = r.randrange(6, 28)
            put(im, bx + r.randint(2, 6), gy, C("#4a3520"))
    # 顶部压条（护墙板顶线）
    for x in range(T):
        load[x, 0] = C("#241708")
        load[x, 1] = C("#5b4227")
        load[x, 2] = C("#4a3520")
    # 底部踢脚
    for x in range(T):
        load[x, T - 2] = C("#1d1208")
        load[x, T - 1] = C("#2a1c0e")
    return im


def stone_floor(seed=0):
    r = random.Random(70 + seed)
    im = Image.new("RGBA", (T, T), C(FLOOR[1]))
    load = im.load()
    rows = [(0, 11), (11, 21), (21, 32)]
    for ri, (y0, y1) in enumerate(rows):
        x = -(16 if ri % 2 else 4)
        while x < T:
            w = r.randint(12, 18)
            col = r.choice([FLOOR[2], FLOOR[3], FLOOR[3], FLOOR[4]])
            for y in range(y0 + 1, y1 - 1):
                for xx in range(max(0, x + 1), min(T, x + w - 1)):
                    load[xx, y] = C(col)
            for xx in range(max(0, x + 1), min(T, x + w - 1)):
                put(im, xx, y0 + 1, C(FLOOR_HI) if r.random() > 0.4 else C(FLOOR[3]))
                put(im, xx, y1 - 2, C(FLOOR[0]))
            for y in range(y0 + 1, y1 - 1):
                if 0 <= x < T:
                    put(im, x, y, C(FLOOR[0]))
            x += w
        for xx in range(T):
            put(im, xx, y0, C(FLOOR[0]))
    for _ in range(6):
        x, y = r.randrange(1, 30), r.randrange(2, 30)
        for i in range(r.randint(3, 6)):
            put(im, min(31, x + i), y + (i // 3), C(FLOOR[0]))
    return im


def main():
    for i in range(3):
        save(wood_floor(i), os.path.join(TD, f"floor_wood{i}.png"))
    save(wood_floor(5, dark=True), os.path.join(TD, "floor_wood_dark.png"))
    save(stone_floor(0), os.path.join(TD, "floor_stone.png"))
    save(wall_panel(0), os.path.join(TD, "wall_wood.png"))
    # 侧墙 / 前墙：同一种护墙板，只在朝向的一侧压一道深边
    for side, name in (("l", "wall_left"), ("r", "wall_right"), ("f", "wall_front")):
        im = wall_panel(1)
        if side == "l":
            im.paste(Image.new("RGBA", (4, T), C("#1a1006")), (T - 4, 0))
        elif side == "r":
            im.paste(Image.new("RGBA", (4, T), C("#1a1006")), (0, 0))
        else:
            im.paste(Image.new("RGBA", (T, 5), C("#1a1006")), (0, 0))
        save(im, os.path.join(TD, name + ".png"))
    print("indoor floors v2 written")


if __name__ == "__main__":
    main()
