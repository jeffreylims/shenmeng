"""重画建筑瓦片：石墙、鳞瓦屋顶、窗、门、木墙、路灯。
鳞瓦行高 8px 可平铺；左上来光，右下压暗；描边用暖黑不用纯黑。
"""
import math
import os
import random
from PIL import Image

from artkit import P, C, mix, canvas, put, speckle, vline, hline, save

ROOT = os.path.join(os.path.dirname(__file__), "..")
TD = os.path.join(ROOT, "assets/px2/tiles")
T = 32


def wall_stone(seed=0):
    r = random.Random(40 + seed)
    im = canvas(T, T, P["stone"][2])
    px = im.load()
    # 不规则石块：3 行，错缝，每块边界抖动
    rows = [(0, 10), (10, 21), (21, 32)]
    for ri, (y0, y1) in enumerate(rows):
        off = 0 if ri % 2 == 0 else -7
        x = off
        while x < T:
            w = r.randint(9, 15)
            shade_i = r.choice([2, 3, 3, 4])
            # 块体
            for y in range(y0 + 1, y1 - 1):
                for xx in range(max(0, x + 1), min(T, x + w - 1)):
                    jitter = 1 if (r.random() < 0.06) else 0
                    px[xx, y] = C(P["stone"][max(0, shade_i - jitter)])
            # 上沿亮、下沿暗
            for xx in range(max(0, x + 1), min(T, x + w - 1)):
                put(im, xx, y0 + 1, C(P["stone_hi"]) if r.random() > 0.25 else C(P["stone"][4]))
                put(im, xx, y1 - 2, C(P["stone"][1]))
            # 左右缝
            for y in range(y0 + 1, y1 - 1):
                if 0 <= x < T:
                    put(im, x, y, C(P["stone"][0]))
            x += w
    # 横向砖缝
    for (y0, y1) in rows:
        hline(im, y0, 0, T, C(P["stone"][0]))
        hline(im, y0 + 1, 0, T, C(P["stone"][4]) if y0 else C(P["stone"][3]))
    speckle(im, P["stone"][0], 12, r)
    speckle(im, P["stone_hi"], 7, r)
    # 苔
    for _ in range(3):
        x, y = r.randrange(0, 30), r.randrange(20, 32)
        for i in range(r.randint(2, 5)):
            put(im, x + i, y, C(P["grass"][1]))
            put(im, x + i, y - 1, C(P["grass"][2]))
    return im


def wall_top():
    im = wall_stone(1)
    px = im.load()
    # 屋檐投影：4 段色阶往下变浅
    for y in range(9):
        c = ["#191713", "#221f1a", "#2b2822", "#35312a"][min(3, y // 2)]
        for x in range(T):
            px[x, y] = C(c)
    for y in range(9, 12):
        for x in range(T):
            px[x, y] = mix(C("#35312a"), px[x, y][:3] + (255,), (y - 8) / 4)
    return im


def wall_eave():
    """木檐：横梁 + 梁下垂影 + 梁头铁件。"""
    r = random.Random(9)
    im = canvas(T, T, P["wood"][2])
    px = im.load()
    for y in range(T):
        c = P["wood"][2] if y < 20 else P["wood"][1]
        for x in range(T):
            px[x, y] = C(c)
    # 横梁木纹
    for _ in range(5):
        gy = r.randrange(1, 19)
        for i in range(r.randint(6, 14)):
            put(im, r.randrange(0, 26) + i, gy, C(P["wood"][1]))
    hline(im, 0, 0, T, C(P["wood"][0]))
    hline(im, 19, 0, T, C(P["wood"][0]))
    hline(im, 20, 0, T, C("#2a1d12"))
    # 梁下深影（别压成纯黑，檐下也要留材质）
    for y in range(20, T):
        a = (y - 20) / 12
        for x in range(T):
            px[x, y] = mix(C(P["wood"][1]), C("#2a1d12"), a * 0.55)
    # 铁件
    for x in (6, 24):
        for y in range(2, 18):
            put(im, x, y, C("#4a4740"))
            put(im, x + 1, y, C("#5c584f"))
        for y in (4, 15):
            put(im, x - 1, y, C("#3a3730"))
    return im


def roof_mid(seed):
    """鳞瓦：行高 8，错缝半片，每片有亮边与暗底。"""
    r = random.Random(70 + seed)
    im = canvas(T, T, P["tile"][2])
    px = im.load()
    for row in range(4):
        y0 = row * 8
        off = 0 if row % 2 == 0 else -4
        x = off
        while x < T:
            w = 8
            ci = r.choice([2, 3, 3, 4])
            for y in range(y0, y0 + 7):
                for xx in range(x, x + w):
                    if 0 <= xx < T:
                        px[xx, y] = C(P["tile"][ci])
            # 瓦片圆弧下缘
            for xx in range(x + 1, x + w - 1):
                if 0 <= xx < T:
                    put(im, xx, y0 + 7, C(P["tile"][0]))
            # 上沿亮
            for xx in range(x + 1, x + w - 1):
                if 0 <= xx < T:
                    put(im, xx, y0, C(P["tile_hi"]))
            # 右缘暗
            if 0 <= x + w - 1 < T:
                for y in range(y0, y0 + 7):
                    put(im, x + w - 1, y, C(P["tile"][0]))
            x += w
        # 行间重影
        hline(im, y0 + 8 if y0 + 8 < T else T - 1, 0, T, C(P["tile"][0]))
    speckle(im, P["tile"][1], 8, r)
    speckle(im, P["tile_hi"], 4, r)
    return im


def roof_ridge():
    """屋脊：一根圆筒瓦压顶，亮在左上。"""
    r = random.Random(88)
    im = canvas(T, T, "#00000000")
    for y in range(0, 14):
        t = y / 14
        c = mix(C(P["tile_hi"]), C(P["tile"][1]), t ** 1.5)
        for x in range(T):
            im.load()[x, y] = c
    hline(im, 0, 0, T, C(P["tile_hi"]))
    hline(im, 1, 0, T, mix(C(P["tile_hi"]), C("#ffffff"), 0.18))
    hline(im, 13, 0, T, C(P["tile"][0]))
    hline(im, 14, 0, T, C("#2a1712"))
    # 脊瓦分节
    for x in range(0, T, 8):
        vline(im, x, 0, 14, C(P["tile"][1]))
    # 脊下瓦面：不留透明（否则屋顶行会露黑底）
    for y in range(15, T):
        t = (y - 15) / 17
        for x in range(T):
            im.load()[x, y] = mix(C(P["tile"][2]), C(P["tile"][0]), t * 0.6)
    for row in range(2):
        yy = 16 + row * 8
        for x in range(4 if row == 0 else 0, T, 8):
            vline(im, x, yy, min(T, yy + 8), C(P["tile"][0]))
    return im


def roof_eave():
    """檐口：瓦口 + 滴水 + 檐下影。"""
    r = random.Random(99)
    im = canvas(T, T, "#00000000")
    for y in range(0, 16):
        ci = 2 if y < 10 else 1
        for x in range(T):
            im.load()[x, y] = C(P["tile"][ci])
    for x in range(0, T, 8):
        # 滴水瓦（半圆）
        for y in range(12, 19):
            for dx in range(-2, 3):
                if abs(dx) <= (18 - y):
                    put(im, x + 4 + dx, y, C(P["tile"][3] if y < 16 else P["tile"][1]))
        vline(im, x, 0, 12, C(P["tile"][0]))
    hline(im, 0, 0, T, C(P["tile_hi"]))
    hline(im, 19, 0, T, C("#22120e"))
    # 檐下：压暗但不留透明（否则铺在屋顶里会露黑底）
    for y in range(20, T):
        a = (y - 20) / 12
        for x in range(T):
            put(im, x, y, mix(C(P["tile"][0]), C("#160c09"), a * 0.7))
    return im


def roof_side():
    """山墙封边：竖向木板 + 压条。"""
    r = random.Random(120)
    im = canvas(T, T, P["wood"][2])
    for x in range(0, T, 8):
        c = P["wood"][3] if (x // 8) % 2 == 0 else P["wood"][2]
        for y in range(T):
            for xx in range(x, x + 8):
                im.load()[xx, y] = C(c)
        vline(im, x, 0, T, C(P["wood"][0]))
        vline(im, x + 1, 0, T, C(P["wood"][4]))
    for _ in range(6):
        gy = r.randrange(0, 30)
        for i in range(r.randint(4, 8)):
            put(im, r.randrange(1, 30) + i, gy, C(P["wood"][1]))
    return im


def window():
    """窗：木框 + 4 格玻璃 + 暖光 + 窗台。"""
    im = canvas(T, T, "#00000000")
    x0, y0, x1, y1 = 3, 6, 29, 26
    # 外框
    for y in range(y0, y1):
        for x in range(x0, x1):
            im.load()[x, y] = C(P["wood"][2])
    for y in range(y0, y0 + 2):
        for x in range(x0, x1):
            im.load()[x, y] = C(P["wood"][4])
    # 玻璃（冷蓝月光 + 一点暖）
    gx0, gy0, gx1, gy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 4
    for y in range(gy0, gy1):
        for x in range(gx0, gx1):
            t = (y - gy0) / (gy1 - gy0)
            im.load()[x, y] = mix(C("#d8b268"), C("#8a6a34"), t)
    # 玻璃反光：左上斜条
    for i in range(6):
        for j in range(2):
            put(im, gx0 + 2 + i, gy0 + 2 + i + j, C("#f0d79a", 210))
    # 窗棂
    mx = (gx0 + gx1) // 2
    my = (gy0 + gy1) // 2
    vline(im, mx, gy0, gy1, C(P["wood"][1]))
    hline(im, my, gx0, gx1, C(P["wood"][1]))
    # 窗台
    hline(im, y1 - 3, x0, x1, C(P["wood"][4]))
    hline(im, y1 - 2, x0, x1, C(P["wood_hi"]))
    hline(im, y1 - 1, x0, x1, C("#1a120c"))
    for y in range(y1, y1 + 3):
        for x in range(x0, x1):
            put(im, x, y, C("#1a120c", 90))
    # 轮廓
    for y in range(y0, y1):
        put(im, x0, y, C(P["wood"][0]))
        put(im, x1 - 1, y, C(P["wood"][0]))
    return im


def door():
    """木门：竖拼板 + 门框 + 铁件 + 门缝光。"""
    im = canvas(T, T, "#00000000")
    x0, y0, x1, y1 = 5, 6, 27, 31
    for y in range(y0, y1):
        for x in range(x0, x1):
            im.load()[x, y] = C(P["wood"][2])
    for col in range(x0 + 1, x1 - 1, 5):
        vline(im, col, y0, y1, C(P["wood"][1]))
        vline(im, col + 1, y0, y1, C(P["wood"][3]))
    # 上中下横档
    for yy in (y0 + 2, y0 + 12, y1 - 4):
        hline(im, yy, x0, x1, C(P["wood"][4]))
        hline(im, yy + 1, x0, x1, C(P["wood"][1]))
    # 门框
    outline_w = C(P["wood"][0])
    for y in range(y0 - 2, y1):
        put(im, x0 - 1, y, outline_w)
        put(im, x1, y, outline_w)
        put(im, x0 - 2, y, C(P["wood"][1]))
        put(im, x1 + 1, y, C(P["wood"][1]))
    hline(im, y0 - 2, x0 - 2, x1 + 2, outline_w)
    hline(im, y0 - 1, x0 - 2, x1 + 2, C(P["wood"][3]))
    # 门把手
    put(im, x1 - 5, y0 + 14, C("#9a8a5e"))
    put(im, x1 - 6, y0 + 15, C("#7a6c48"))
    # 门槛 + 门缝暖光
    hline(im, y1 - 1, x0, x1, C("#2a1d12"))
    for x in range(x0, x1):
        put(im, x, y1 - 2, C("#6a4a2c"))
    return im


def wall_wood():
    r = random.Random(140)
    im = canvas(T, T, P["wood"][3])
    for y in range(0, T, 8):
        c = P["wood"][3] if (y // 8) % 2 == 0 else P["wood"][2]
        for yy in range(y, y + 8):
            for x in range(T):
                im.load()[x, yy] = C(c)
        hline(im, y, 0, T, C(P["wood"][0]))
        hline(im, y + 1, 0, T, C(P["wood"][4]))
        for _ in range(3):
            gx = r.randrange(0, 24)
            gy = y + r.randrange(2, 6)
            for i in range(r.randint(4, 8)):
                put(im, gx + i, gy, C(P["wood"][1]))
    return im


def wall_inner(side):
    """室内墙：护墙板 + 顶线 + 踢脚。"""
    r = random.Random(200 + ord(side))
    im = canvas(T, T, P["wood"][3])
    for y in range(T):
        c = P["wood"][3]
        if y < 3:
            c = P["wood"][1]
        elif y < 5:
            c = P["wood"][4]
        elif y > 27:
            c = P["wood"][1]
        for x in range(T):
            im.load()[x, y] = C(c)
    for x in range(0, T, 8):
        vline(im, x, 5, 27, C(P["wood"][1]))
        vline(im, x + 1, 5, 27, C(P["wood"][4]))
    for _ in range(8):
        gy = r.randrange(7, 26)
        for i in range(r.randint(3, 7)):
            put(im, r.randrange(2, 28) + i, gy, C(P["wood"][2]))
    if side == "l":
        for y in range(3, T):
            for x in range(0, 3):
                im.load()[x, y] = C("#1f1610")
    if side == "r":
        for y in range(3, T):
            for x in range(T - 3, T):
                im.load()[x, y] = C("#1f1610")
    if side == "f":
        for y in range(0, 4):
            for x in range(T):
                im.load()[x, y] = C("#1f1610")
    return im


def lamp():
    im = canvas(T, T, "#00000000")
    # 柔和光晕（低 alpha，别糊成白块）
    for y in range(0, 20):
        for x in range(4, 28):
            d = math.hypot(x - 16, (y - 9) * 1.3) / 11
            if d < 1:
                a = int(34 * (1 - d) ** 2)
                put(im, x, y, C("#f0cf92", a))
    # 立杆
    for y in range(9, T):
        put(im, 16, y, C("#33302a"))
        put(im, 17, y, C("#454138"))
    # 灯箱
    for y in range(4, 11):
        for x in range(13, 20):
            put(im, x, y, C("#3a362f"))
    for y in range(6, 10):
        for x in range(14, 19):
            put(im, x, y, C("#f2d493"))
    # 灯顶与灯底
    hline(im, 3, 13, 20, C("#4a463e"))
    hline(im, 11, 12, 21, C("#2e2b26"))
    put(im, 16, 2, C("#4a463e"))
    return im


def fence(axis):
    im = canvas(T, T, "#00000000")
    if axis == "h":
        for y in range(12, 22):
            for x in range(T):
                im.load()[x, y] = C(P["wood"][3])
        hline(im, 12, 0, T, C(P["wood"][4]))
        hline(im, 21, 0, T, C(P["wood"][0]))
        for x in (4, 20):
            for y in range(6, 28):
                im.load()[x, y] = C(P["wood"][2])
                im.load()[x + 1, y] = C(P["wood"][3])
    else:
        for x in range(12, 22):
            for y in range(T):
                im.load()[x, y] = C(P["wood"][3])
        vline(im, 12, 0, T, C(P["wood"][4]))
        vline(im, 21, 0, T, C(P["wood"][0]))
    return im


def rail():
    im = canvas(T, T, "#00000000")
    for y in range(10, 20):
        for x in range(T):
            im.load()[x, y] = C("#4a463e")
    hline(im, 10, 0, T, C("#5e5a50"))
    hline(im, 19, 0, T, C("#2e2b26"))
    for x in (2, 28):
        for y in range(6, 30):
            im.load()[x, y] = C("#3d3931")
    return im


def stairs():
    im = canvas(T, T, "#00000000")
    for i in range(4):
        y = i * 8
        c = P["stone"][3 - i // 2]
        for yy in range(y, y + 8):
            for x in range(T):
                im.load()[x, yy] = C(c)
        hline(im, y, 0, T, C(P["stone"][0]))
        hline(im, y + 1, 0, T, C(P["stone_hi"]))
    return im


def main():
    save(wall_stone(), os.path.join(TD, "wall_stone.png"))
    save(wall_top(), os.path.join(TD, "wall_top.png"))
    save(wall_eave(), os.path.join(TD, "wall_eave.png"))
    save(roof_mid(0), os.path.join(TD, "roof_mid0.png"))
    save(roof_mid(1), os.path.join(TD, "roof_mid1.png"))
    save(roof_ridge(), os.path.join(TD, "roof_ridge.png"))
    save(roof_eave(), os.path.join(TD, "roof_eave.png"))
    save(roof_side(), os.path.join(TD, "roof_side.png"))
    save(window(), os.path.join(TD, "window.png"))
    save(door(), os.path.join(TD, "door.png"))
    save(wall_wood(), os.path.join(TD, "wall_wood.png"))
    save(wall_inner("l"), os.path.join(TD, "wall_left.png"))
    save(wall_inner("r"), os.path.join(TD, "wall_right.png"))
    save(wall_inner("f"), os.path.join(TD, "wall_front.png"))
    save(lamp(), os.path.join(TD, "lamp.png"))
    save(fence("h"), os.path.join(TD, "fence_h.png"))
    save(fence("v"), os.path.join(TD, "fence_v.png"))
    save(rail(), os.path.join(TD, "rail.png"))
    save(stairs(), os.path.join(TD, "stairs.png"))


if __name__ == "__main__":
    main()
