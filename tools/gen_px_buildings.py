"""建筑与道具类 tile：石块墙、屋檐、瓦顶、门、窗、路灯。
统一 32×32、有限色板、无抗锯齿。
"""
import os
import random
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")
TD = os.path.join(ROOT, "assets/px2/tiles")


def C(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def base(c):
    return Image.new("RGBA", (32, 32), C(c))


def save(im, name):
    im.save(os.path.join(TD, name + ".png"))
    print("wrote", name)


def wall_stone():
    im = base("#5c5a52")
    px = im.load()
    mortar = C("#3c3b35")
    hi = C("#6d6b62")
    lo = C("#514f48")
    # 砖：每行 8px，错缝，砖宽 16
    for row in range(4):
        y0 = row * 8
        off = 0 if row % 2 == 0 else 8
        for bx in range(-1, 3):
            x0 = bx * 16 + off
            col = random.Random(row * 31 + bx * 7).choice(["#5c5a52", "#615f57", "#57554e"])
            for y in range(y0, y0 + 8):
                for x in range(x0, x0 + 16):
                    if 0 <= x < 32 and 0 <= y < 32:
                        px[x, y] = C(col)
            for x in range(x0, x0 + 16):
                if 0 <= x < 32:
                    px[x, y0] = hi
                    px[x, y0 + 7] = mortar
            for y in range(y0, y0 + 8):
                xx = x0
                if 0 <= xx < 32:
                    px[xx, y] = mortar
    for _ in range(20):
        x, y = random.randrange(32), random.randrange(32)
        px[x, y] = lo
    return im


def wall_top():
    im = wall_stone()
    px = im.load()
    # 屋檐投影：上 8px 由深到浅（4 段色阶，不用渐变）
    for y in range(8):
        c = ["#26251f", "#33322b", "#3f3e36", "#4b4a41"][min(3, y // 2)]
        for x in range(32):
            px[x, y] = C(c)
    return im


def wall_eave():
    im = base("#3a2a1c")
    px = im.load()
    # 横向木梁
    for y in range(0, 32):
        c = "#4a3524" if (y // 6) % 2 == 0 else "#3a2a1c"
        for x in range(32):
            px[x, y] = C(c)
    for y in range(0, 32, 6):
        for x in range(32):
            px[x, y] = C("#5c4530")
    # 底边阴影
    for x in range(32):
        px[x, 30] = C("#1d150e")
        px[x, 31] = C("#1d150e")
    return im


def roof_tile(seed, ridge=False, eave=False):
    """瓦顶：6px 一行、8px 一列，错缝，行顶亮一条、行底压暗。"""
    rnd = random.Random(seed)
    im = base("#4b2a1d")
    px = im.load()
    for row in range(6):
        y0 = row * 6 - 2
        off = 0 if row % 2 == 0 else 4
        for bx in range(-1, 6):
            x0 = bx * 8 + off
            col = rnd.choice(["#4b2a1d", "#53301f", "#452619"])
            for y in range(y0, y0 + 6):
                for x in range(x0, x0 + 8):
                    if 0 <= x < 32 and 0 <= y < 32:
                        px[x, y] = C(col)
            for x in range(x0, x0 + 8):
                if 0 <= x < 32 and 0 <= y0 < 32:
                    px[x, y0] = C("#6b3c28")
                if 0 <= x < 32 and 0 <= y0 + 5 < 32:
                    px[x, y0 + 5] = C("#2a150e")
            if 0 <= x0 < 32:
                for y in range(y0, y0 + 6):
                    if 0 <= y < 32:
                        px[x0, y] = C("#3a1f15")
    if ridge:
        for y in range(0, 7):
            for x in range(32):
                px[x, y] = C("#6b3c28" if y < 2 else "#33190f")
        for x in range(32):
            px[x, 7] = C("#20100a")
    if eave:
        for y in range(26, 32):
            for x in range(32):
                px[x, y] = C("#2a150e")
        for x in range(32):
            px[x, 25] = C("#120a06")
    return im


def door():
    im = base("#3b2718")
    px = im.load()
    for y in range(32):
        for x in range(32):
            px[x, y] = C("#3b2718")
    # 门框
    for y in range(2, 32):
        for x in range(3, 29):
            px[x, y] = C("#6b4726")
    # 门板竖纹
    for x in range(6, 27, 5):
        for y in range(5, 31):
            px[x, y] = C("#583a1f")
    # 横撑
    for y in (10, 21):
        for x in range(3, 29):
            px[x, y] = C("#4a2f18")
    # 把手
    for y in range(18, 21):
        for x in range(23, 26):
            px[x, y] = C("#c9a24a")
    # 门顶阴影
    for x in range(3, 29):
        px[x, 2] = C("#241608")
    return im


def window():
    im = base("#5c5a52")
    px = im.load()
    for y in range(32):
        for x in range(32):
            px[x, y] = C("#6a6860")
    # 木框
    for y in range(3, 29):
        for x in range(5, 27):
            px[x, y] = C("#3d2a18")
    # 玻璃：冷色 + 亮角
    for y in range(5, 27):
        for x in range(7, 25):
            px[x, y] = C("#2a3b4e")
    for y in range(7, 14):
        for x in range(9, 16):
            px[x, y] = C("#3b5468")
    # 十字格
    for x in range(7, 25):
        px[x, 15] = C("#3d2a18")
    for y in range(5, 27):
        px[15, y] = C("#3d2a18")
    # 窗台
    for x in range(4, 28):
        px[x, 28] = C("#8a7a62")
    return im


def lamp():
    """32×64 的路灯：铁杆 + 灯头。"""
    im = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
    px = im.load()
    iron = C("#2e2a26")
    iron_hi = C("#4a443c")
    # 杆
    for y in range(20, 64):
        for x in range(14, 18):
            px[x, y] = iron
        px[14, y] = iron_hi
    # 底座
    for y in range(54, 64):
        for x in range(10, 22):
            px[x, y] = iron
    for x in range(10, 22):
        px[x, 54] = iron_hi
    # 灯罩
    for y in range(8, 22):
        for x in range(8, 24):
            px[x, y] = iron
    for y in range(10, 20):
        for x in range(10, 22):
            px[x, y] = C("#f2d27a")
    for y in range(12, 18):
        for x in range(12, 20):
            px[x, y] = C("#fff0b8")
    # 顶盖
    for x in range(6, 26):
        px[x, 7] = iron
        px[x, 6] = iron_hi
    return im


def main():
    save(wall_stone(), "wall_stone")
    save(wall_top(), "wall_top")
    save(wall_eave(), "wall_eave")
    save(roof_tile(1), "roof_mid0")
    save(roof_tile(2), "roof_mid1")
    save(roof_tile(3, ridge=True), "roof_ridge")
    save(roof_tile(4, eave=True), "roof_eave")
    save(door(), "door")
    save(window(), "window")
    save(lamp(), "lamp")


if __name__ == "__main__":
    main()
