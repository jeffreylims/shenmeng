"""北湾礁石滩：沙地、海水、栈桥、礁石四件套。

输出 assets/px2/tiles/{sand0,sand1,sand2,water0,water1,water2,deck0,deck1,deck2,
cliff0..cliff3,rock0..rock5}.png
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


def sand(n):
    r = random.Random(50 + n)
    im = Image.new("RGBA", (T, T), C("#b9a684"))
    for y in range(T):
        for x in range(T):
            v = r.randrange(-5, 6)
            im.putpixel((x, y), (185 + v, 166 + v, 132 + v, 255))
    # 干沙纹：两三道横弧
    for _ in range(2 + n % 2):
        cy = r.randrange(4, 28)
        cx = r.randrange(6, 26)
        for i in range(-7, 8):
            put(im, cx + i, cy + abs(i) // 3, C("#d6c8a6"))
            put(im, cx + i, cy + abs(i) // 3 + 1, C("#8f7a55"))
    # 小石粒 / 贝壳
    for _ in range(5):
        x, y = r.randrange(T), r.randrange(T)
        put(im, x, y, C(r.choice(["#8f7d5e", "#d2c2a2", "#a89madd"] if False else ["#8f7d5e", "#d2c2a2", "#9c8a6a"])))
    return im


def water(n):
    r = random.Random(60 + n)
    base = ["#2c4258", "#31495f", "#365066"][n % 3]
    im = Image.new("RGBA", (T, T), C(base))
    for y in range(T):
        for x in range(T):
            v = r.randrange(-4, 5)
            put(im, x, y, (44 + v + n * 3, 65 + v + n * 3, 84 + v + n * 3, 255))
    # 两道浪线：上亮下暗，线随 x 轻微起伏
    for k, (yy, w, col, sh) in enumerate([(9 + n * 3, 5, "#5d7f96", "#25384a"), (23 - n * 2, 7, "#6d8fa4", "#233546")]):
        for x in range(T):
            y = yy + ((x * 37 + n * 11) % 9) // 4
            put(im, x, y, C(col))
            put(im, x, y + 1, C(col))
            put(im, x, y + 2, C(sh))
    # 浪尖碎沫
    for _ in range(10):
        x, y = r.randrange(T), r.randrange(T)
        if r.random() < 0.5:
            put(im, x, y, C("#8fa9b8"))
    return im


def deck(n):
    r = random.Random(70 + n)
    im = Image.new("RGBA", (T, T), C("#6a4c30"))
    for row, y0 in enumerate(range(0, T, 8)):
        tone = ["#6f5134", "#654829", "#755838"][(row + n) % 3]
        for y in range(y0, min(T, y0 + 8)):
            for x in range(T):
                v = r.randrange(-4, 5)
                put(im, x, y, (int(tone[1:3], 16) + v, int(tone[3:5], 16) + v, int(tone[5:7], 16) + v, 255))
        # 板缝 + 受潮暗边
        for x in range(T):
            put(im, x, y0, C("#33220f"))
            put(im, x, min(T - 1, y0 + 7), C("#4e3a22"))
        # 木板接缝（错行）
        if (row + n) % 2 == 0:
            xx = (row * 12 + n * 5) % T
            for y in range(y0 + 1, min(T, y0 + 7)):
                put(im, xx, y, C("#3a2814"))
        # 铁钉
        for xx in (3 + n, 27 - n):
            put(im, xx, y0 + 3, C("#2b2b2f"))
    # 湿斑
    for _ in range(3):
        x, y = r.randrange(T), r.randrange(T)
        for dx in range(-2, 3):
            for dy in range(-1, 2):
                put(im, x + dx, y + dy, C("#4a3520"))
    return im


def rock(n):
    r = random.Random(80 + n)
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    w = 26 + (n % 3) * 2
    h = 18 + (n % 4) * 2
    x0, y0 = (T - w) // 2, T - h - 2
    # 侧面（暗）
    for y in range(y0 + 3, y0 + h):
        for x in range(x0 + 2, x0 + w - 1):
            im.putpixel((x, y), C("#4d5054"))
    # 顶面（受光）
    for y in range(y0, y0 + h - 6):
        span = (w // 2) - abs((y - y0) - (h - 6) // 2) * 1
        for x in range(x0 + 2 + (h - 6) // 2 - span, x0 + 2 + (h - 6) // 2 + span):
            if 0 <= x < T:
                im.putpixel((x, y), C("#7c8085"))
    # 高光边
    for x in range(x0 + 6, x0 + w - 6):
        put(im, x, y0 + 1, C("#9aa0a4"))
    # 苔与裂纹
    for _ in range(7):
        x, y = r.randrange(x0 + 2, x0 + w - 2), r.randrange(y0 + 2, y0 + h)
        put(im, x, y, C(r.choice(["#5c6158", "#3e4247", "#6b6f5f"])))
    for i in range(4):
        put(im, x0 + 8 + i, y0 + 6 + i, C("#3a3d42"))
    return im


def limit_colors(im, n=20):
    import numpy as np
    a = np.array(im.convert("RGBA"))
    mask = a[:, :, 3] > 0
    if not mask.any():
        return im
    cols, counts = np.unique(a[mask][:, :3], axis=0, return_counts=True)
    keep = cols[np.argsort(-counts)][:n]
    body = a[mask][:, :3].astype(int)
    d = ((body[:, None, :] - keep[None, :, :]) ** 2).sum(2)
    a[mask, :3] = keep[d.argmin(1)]
    return Image.fromarray(a)


if __name__ == "__main__":
    for n in range(3):
        limit_colors(sand(n)).save(os.path.join(TD, f"sand{n}.png"))
        limit_colors(water(n)).save(os.path.join(TD, f"water{n}.png"))
        limit_colors(deck(n)).save(os.path.join(TD, f"deck{n}.png"))
    for n in range(6):
        limit_colors(rock(n)).save(os.path.join(TD, f"rock{n}.png"))
    for n in range(4):
        limit_colors(rock(n)).save(os.path.join(TD, f"cliff{n}.png"))
    print("shore tiles written")
