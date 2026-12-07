"""地面重绘 v2：低对比、少噪点、柔和草边。

只覆盖草 / 土 / 草土接缝 / 草沙接缝，不动水、岩、栈桥、室内地板。
"""
import math
import os
import random
from PIL import Image

from artkit import P, C, put, save

ROOT = os.path.join(os.path.dirname(__file__), "..")
TD = os.path.join(ROOT, "assets/px2/tiles")
T = 32


def noise2(x, y, seed):
    """确定性低频噪声，0..1，无抖动格感。"""
    v = (math.sin((x * 0.21 + seed) * 1.7) + math.sin((y * 0.17 - seed) * 2.1)
         + math.sin((x + y) * 0.11 + seed * 3.1) + math.sin((x - y) * 0.13 - seed * 1.3))
    return (v + 4) / 8.0


def grass(seed=0):
    r = random.Random(11 + seed)
    px = Image.new("RGBA", (T, T), C(P["grass"][2]))
    load = px.load()
    for y in range(T):
        for x in range(T):
            n = noise2(x, y, seed * 3.3)
            if n > 0.80:
                load[x, y] = C(P["grass"][3])
            elif n < 0.24:
                load[x, y] = C(P["grass"][1])
    # 草叶：短、浅、少量
    for _ in range(14):
        x, y = r.randrange(3, 29), r.randrange(6, 31)
        h = r.randint(2, 4)
        lean = r.choice([-1, 0, 1])
        for i in range(1, h + 1):
            put(px, x + (lean * i) // 2, y - i, C(P["grass"][4]))
        if h > 2:
            put(px, x + (lean * h) // 2, y - h, C(P["grass_hi"]))
    # 一点点深色草丛压形，不做散点
    for _ in range(2):
        cx, cy = r.randrange(6, 26), r.randrange(10, 30)
        for i in range(2):
            put(px, cx + i, cy, C(P["grass"][1]))
    return px


def dirt(seed=0):
    r = random.Random(21 + seed)
    im = Image.new("RGBA", (T, T), C(P["dirt"][2]))
    load = im.load()
    for y in range(T):
        for x in range(T):
            n = noise2(x, y, seed * 2.7 + 5)
            if n > 0.68:
                load[x, y] = C(P["dirt"][3])
            elif n < 0.3:
                load[x, y] = C(P["dirt"][1])
    # 车辙：断续、很浅
    for yc in (11, 23):
        x = 0
        while x < T:
            ln = r.randint(4, 9)
            for i in range(ln):
                if x + i < T:
                    put(im, x + i, yc + r.randint(-1, 1), C(P["dirt"][1]))
            x += ln + r.randint(3, 6)
    # 石子：亮面 + 暗底，少而清楚
    for _ in range(6):
        x, y = r.randrange(1, 29), r.randrange(1, 29)
        put(im, x, y, C(P["pebble"][1]))
        put(im, x + 1, y, C(P["pebble"][1]))
        put(im, x + 1, y + 1, C(P["pebble"][2]))
        put(im, x, y + 1, C("#3a2e20"))
    # 零星亮土
    for _ in range(3):
        x, y = r.randrange(2, 30), r.randrange(2, 30)
        put(im, x, y, C(P["dirt_hi"]))
    return im


def grass_dirt(side, seed=0):
    """土格，靠草的那一侧压一条草边。"""
    g = grass(seed + 40)
    base = dirt(seed)
    out = base.copy()
    band = 7
    r = random.Random(31 + seed)
    for i in range(T):
        depth = band + round((noise2(i, 0, seed + 1) - 0.5) * 4)
        for j in range(depth):
            if side == "n":
                x, y = i, j
            elif side == "s":
                x, y = i, T - 1 - j
            elif side == "w":
                x, y = j, i
            else:
                x, y = T - 1 - j, i
            out.putpixel((x, y), g.getpixel((x, y)))
        # 草根压暗一行
        if depth >= 2:
            if side == "n":
                out.putpixel((i, depth), C(P["grass"][0]))
            elif side == "s":
                out.putpixel((i, T - 1 - depth), C(P["grass"][0]))
            elif side == "w":
                out.putpixel((depth, i), C(P["grass"][0]))
            else:
                out.putpixel((T - 1 - depth, i), C(P["grass"][0]))
    return out


def grass_sand(side, seed=0):
    g = grass(seed + 50)
    out = Image.new("RGBA", (T, T), C(P["sand"][1]))
    for _ in range(50):
        x, y = random.randrange(T), random.randrange(T)
        out.putpixel((x, y), C(P["sand"][2] if random.random() > 0.5 else P["sand"][1]))
    for i in range(T):
        depth = 8 + round((noise2(i, 0, seed + 2) - 0.5) * 4)
        for j in range(depth):
            if side == "n":
                x, y = i, j
            elif side == "s":
                x, y = i, T - 1 - j
            elif side == "w":
                x, y = j, i
            else:
                x, y = T - 1 - j, i
            out.putpixel((x, y), g.getpixel((x, y)))
    return out


def main():
    for i in range(3):
        save(grass(i), os.path.join(TD, f"grass{i}.png"))
        save(dirt(i), os.path.join(TD, f"dirt{i}.png"))
    for side in ("n", "s", "w", "e"):
        save(grass_dirt(side, 0), os.path.join(TD, f"grass_dirt_{side}.png"))
        save(grass_sand(side, 0), os.path.join(TD, f"grass_sand_{side}.png"))
    print("ground v2 written")


if __name__ == "__main__":
    main()
