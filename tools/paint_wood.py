"""室内木料重画：竖板墙 + 横板地，去掉随机噪点，改成有方向的木纹和接缝。

旧图的问题：为了做"质感"，每块板上撒了一堆随机短横线，32px 一格铺满之后
整面墙像照片压缩的噪点，看不出是木板。这一版只保留结构线：接缝、受光边、
钉子、一两道顺纹。
"""
import os
import random

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), "..")
TD = os.path.join(ROOT, "assets/px2/tiles")
T = 32


def C(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def mix(a, b, t):
    ca, cb = C(a), C(b)
    return tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3)) + (255,)


def wall_wood():
    """竖板：4 块 8px 宽，接缝在 x=0/8/16/24。"""
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    base = "#59616a"
    tones = ["#5d656e", "#575f68", "#606871", "#5a626b"]
    rnd = random.Random(11)
    for i in range(4):
        x0 = i * 8
        d.rectangle([x0, 0, x0 + 7, T - 1], fill=C(tones[i]))
        d.line([x0, 0, x0, T - 1], fill=C("#363b40"))
        d.line([x0 + 1, 0, x0 + 1, T - 1], fill=C("#727a83"))
        d.line([x0 + 7, 0, x0 + 7, T - 1], fill=C("#3f454a"))
        # 一道顺纹
        gx = x0 + 3 + (i % 2)
        d.line([gx, 2, gx, T - 3], fill=mix(tones[i], "#3f454a", .35))
        # 钉子：上下各一颗
        for ny in (3, 27):
            d.point((x0 + 4, ny), fill=C("#8b939b"))
            d.point((x0 + 4, ny + 1), fill=C("#3a4045"))
    # 一道横腰线，让整面墙不是纯竖条
    d.rectangle([0, 15, T - 1, 16], fill=C("#4c535a"))
    d.line([0, 17, T - 1, 17], fill=C("#6b737c"))
    return im


def floor_wood(variant):
    """横板：四块 8px 高，压暗一档、减少对比，地面不该抢戏。"""
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bases = ["#4a3322", "#4f3725", "#453020"]
    base = bases[variant % 3]
    rnd = random.Random(7 + variant)
    for row in range(4):
        y0 = row * 8
        d.rectangle([0, y0, T - 1, y0 + 7], fill=C(base))
        d.line([0, y0, T - 1, y0], fill=C("#2b1a0d"))
        d.line([0, y0 + 1, T - 1, y0 + 1], fill=mix(base, "#8a6c48", .30))
        d.line([0, y0 + 7, T - 1, y0 + 7], fill=C("#33200f"))
        jx = (variant * 9 + row * 11 + 4) % T
        d.line([jx, y0 + 1, jx, y0 + 6], fill=C("#33200f"))
        gy = y0 + 4
        gx0 = (variant * 5 + row * 7) % T
        d.line([gx0, gy, min(T - 1, gx0 + 8), gy], fill=mix(base, "#2b1a0d", .35))
        if (variant + row) % 3 == 0:
            kx = (variant * 13 + row * 5 + 6) % (T - 4)
            d.point((kx, y0 + 5), fill=C("#3a2410"))
            d.point((kx + 1, y0 + 5), fill=C("#452c15"))
    return im


def floor_wood_top(variant):
    """靠墙那一排：顶边压一道接触阴影，把地和墙分开。"""
    im = floor_wood(variant)
    px = im.load()
    steps = [0.42, 0.58, 0.72, 0.86]        # 四档，不用连续渐变，免得颜色数爆掉
    for i, f in enumerate(steps):
        for x in range(T):
            r, g, b, a = px[x, i]
            px[x, i] = (int(r * f), int(g * f), int(b * f), a)
    return im


def floor_wood_dark():
    im = floor_wood(2)
    px = im.load()
    for y in range(T):
        for x in range(T):
            r, g, b, a = px[x, y]
            px[x, y] = (int(r * .74), int(g * .74), int(b * .74), a)
    return im


def main():
    wall_wood().save(os.path.join(TD, "wall_wood.png"))
    for i in range(3):
        floor_wood(i).save(os.path.join(TD, "floor_wood%d.png" % i))
        floor_wood_top(i).save(os.path.join(TD, "floor_wood_top%d.png" % i))
    floor_wood_dark().save(os.path.join(TD, "floor_wood_dark.png"))
    print("tiles: wall_wood + floor_wood0..2 + dark")


if __name__ == "__main__":
    main()
