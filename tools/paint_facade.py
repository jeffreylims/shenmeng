"""村口建筑立面：石墙 / 檐口 / 窗 / 门 / 瓦顶，统一到暖灰石 + 深木的调子。

输出：assets/px2/tiles/{wall_stone,wall_top,wall_eave,window,door,roof,roof_ridge,roof_eave}.png
"""
import os
import random
from PIL import Image

T = 32
TD = os.path.join(os.path.dirname(__file__), "..", "assets/px2/tiles")


def C(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)


def box(im, x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(im, xx, yy, c)


def wall_stone():
    r = random.Random(11)
    im = Image.new("RGBA", (T, T), C("#8d8271"))
    load = im.load()
    stone = ["#988c78", "#8f8370", "#a09480", "#877b69"]
    # 石缝底
    for y in range(T):
        for x in range(T):
            load[x, y] = C("#6f6455")
    bh, bw = 10, 16
    for row, y in enumerate(range(0, T, bh)):
        off = 0 if row % 2 == 0 else bw // 2
        for x in range(-bw, T, bw):
            tone = stone[r.randrange(len(stone))]
            for yy in range(y + 1, min(T, y + bh)):
                for xx in range(x + off + 1, min(T, x + off + bw)):
                    load[xx, yy] = C(tone)
            # 石面上缘受光、下缘压暗
            for xx in range(x + off + 1, min(T, x + off + bw)):
                put(im, xx, y + 1, C("#ad9f8a"))
                put(im, xx, min(T - 1, y + bh - 1), C("#756a5a"))
    # 风化：苔点、裂纹、雨痕
    for _ in range(26):
        put(im, r.randrange(T), r.randrange(T), C(r.choice(["#7d7a58", "#6a6b4a", "#5f5a4a"])))
    for _ in range(3):
        x = r.randrange(T)
        for y in range(r.randrange(4, 20), min(T, r.randrange(24, 32))):
            put(im, x, y, C("#6b6252"))
    for y in range(T):
        if r.random() < 0.06:
            put(im, r.randrange(T), y, C("#776d5c"))
    return im


def wall_top():
    """墙顶：一条深木梁 + 上沿受光。"""
    im = Image.new("RGBA", (T, T), C("#8f8371"))
    load = im.load()
    for y in range(T):
        for x in range(T):
            load[x, y] = C("#8f8371" if y > 8 else "#7a7060")
    for x in range(T):
        for y in range(9, 21):
            load[x, y] = C("#4a3626" if y < 19 else "#3a2a1d")
        put(im, x, 10, C("#6b503a"))
        put(im, x, 20, C("#2b1e14"))
    # 木梁竖纹
    for _ in range(6):
        x = random.Random(3).randrange(T)
        put(im, x, random.Random(4).randrange(11, 19), C("#59422f"))
    return im


def wall_eave():
    """檐下：一段阴影，让屋顶压住墙面。"""
    im = Image.new("RGBA", (T, T), C("#8f8371"))
    for y in range(T):
        tone = "#8f8371"
        if y < 4:
            tone = "#4d4437"
        elif y < 8:
            tone = "#655a4b"
        for x in range(T):
            im.putpixel((x, y), C(tone))
    return im


def window():
    r = random.Random(21)
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    # 框
    box(im, 3, 4, 26, 24, C("#4a3323"))
    box(im, 4, 5, 24, 22, C("#6a4a30"))
    # 玻璃：上暖下暗，像屋里点着灯
    for y in range(6, 25):
        k = (y - 6) / 18.0
        for x in range(6, 26):
            rr = int(255 - 26 * k)
            gg = int(214 - 62 * k)
            bb = int(150 - 66 * k)
            im.putpixel((x, y), (rr, gg, bb, 255))
    # 窗棂十字 + 竖档
    for x in range(6, 26):
        put(im, x, 15, C("#573c28"))
        put(im, x, 16, C("#3e2a1b"))
    for y in range(6, 26):
        put(im, 15, y, C("#573c28"))
        put(im, 16, y, C("#3e2a1b"))
    # 高光：玻璃左上斜角
    for i in range(6):
        put(im, 8 + i, 8 + i, (255, 240, 205, 255))
    # 窗台
    box(im, 2, 26, 28, 3, C("#7a5c3e"))
    box(im, 2, 29, 28, 1, C("#3a281a"))
    for _ in range(5):
        put(im, r.randrange(4, 28), 27, C("#8f6f4a"))
    return im


def door():
    r = random.Random(31)
    im = Image.new("RGBA", (T, T), C("#4a3323"))
    # 门板竖纹
    planks = ["#63452c", "#5c4029", "#6b4c31", "#57402a"]
    for i, x in enumerate(range(1, T - 1)):
        tone = planks[i % len(planks)]
        for y in range(1, T - 1):
            put(im, x, y, C(tone))
    for x in range(1, T - 1, 7):
        for y in range(1, T - 1):
            put(im, x, y, C("#3a281a"))
    # 上下横撑 + 铁钉
    for y in (5, 6, 24, 25):
        for x in range(2, T - 2):
            put(im, x, y, C("#5a4229" if y % 2 == 0 else "#3c2c1c"))
    for x in (6, 12, 18, 24):
        put(im, x, 5, C("#2a2a2e"))
        put(im, x, 25, C("#2a2a2e"))
    # 门环
    for dx, dy in [(22, 15), (23, 15), (21, 16), (24, 16), (22, 16), (23, 16), (22, 17), (23, 17)]:
        put(im, dx, dy, C("#a07a3e"))
    for _ in range(8):
        put(im, r.randrange(2, 30), r.randrange(2, 30), C("#4c3624"))
    return im


def roof(kind="mid"):
    r = random.Random(41 + (1 if kind == "mid" else 0))
    im = Image.new("RGBA", (T, T), C("#3b3230"))
    tiles = ["#5b4e49", "#534742", "#665751", "#4d423d"]
    bw, bh = 8, 7
    for row, y in enumerate(range(0, T, bh)):
        off = 0 if row % 2 == 0 else bw // 2
        for x in range(-bw, T, bw):
            tone = tiles[r.randrange(len(tiles))]
            for yy in range(y, min(T, y + bh - 1)):
                for xx in range(x + off, min(T, x + off + bw - 1)):
                    im.putpixel((xx, yy), C(tone))
            for xx in range(x + off, min(T, x + off + bw - 1)):
                put(im, xx, y, C("#7d6c62"))
    for y in range(0, T):
        put(im, 0, y, C("#2b2422"))
    return im


def roof_ridge():
    im = Image.new("RGBA", (T, T), C("#4a3f3a"))
    for y in range(T):
        for x in range(T):
            if y < 4:
                im.putpixel((x, y), C("#7a6760"))
            elif y < 18:
                im.putpixel((x, y), C("#554845"))
            else:
                im.putpixel((x, y), C("#3b3230"))
    for x in range(0, T, 6):
        for y in range(4, 18):
            put(im, x, y, C("#332b29"))
    return im


def roof_eave():
    im = Image.new("RGBA", (T, T), C("#3b3230"))
    for y in range(T):
        tone = "#6b5b54" if y < 5 else ("#4d423d" if y < 12 else "#2a2322")
        for x in range(T):
            im.putpixel((x, y), C(tone))
    for x in range(0, T, 5):
        for y in range(4, 12):
            put(im, x, y, C("#3a322f"))
    return im


def save(im, name):
    im.save(os.path.join(TD, name + ".png"))


if __name__ == "__main__":
    save(wall_stone(), "wall_stone")
    save(wall_top(), "wall_top")
    save(wall_eave(), "wall_eave")
    save(window(), "window")
    save(door(), "door")
    save(roof("mid"), "roof")
    save(roof("mid"), "roof_mid0")
    save(roof("mid"), "roof_mid1")
    save(roof_ridge(), "roof_ridge")
    save(roof_eave(), "roof_eave")
    save(roof("mid"), "roof_side")
    print("facade tiles written")
