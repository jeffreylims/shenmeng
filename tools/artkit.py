"""像素美术笔触库：有限调色板、抖动过渡、笔触噪声、描边、投影。
所有绘制都是 32×32 对齐、无抗锯齿、有限色数（单块 12–20 色）。
"""
import math
import random
from PIL import Image

# ---------- 调色板（夜冷 / 室内暖 两套主调，同源光：左上受光） ----------
P = {
    # 夜草地（青绿压冷）
    "grass": ["#22301f", "#2a3a25", "#33442b", "#3d4f31", "#485c37", "#54683d"],
    "grass_hi": "#617743",
    # 土路
    "dirt": ["#453625", "#53422d", "#614e36", "#6f5a3f", "#7d6749"],
    "dirt_hi": "#8f7855",
    "pebble": ["#6d6353", "#7d7261", "#544b3d"],
    # 沙（夜色偏灰蓝）
    "sand": ["#6a6459", "#787264", "#867f6f", "#938c7a"],
    "sand_hi": "#a29a86",
    "sand_wet": "#5b564d",
    # 海
    "sea": ["#16283a", "#1b3146", "#223a52", "#2a455f", "#33506c"],
    "sea_hi": "#5b7b95",
    # 石
    "stone": ["#403f39", "#4b4a43", "#56544c", "#615f56", "#6c6a60"],
    "stone_hi": "#7b7970",
    # 木
    "wood": ["#3a2818", "#4a3320", "#5b4028", "#6b4c30", "#7d5a39"],
    "wood_hi": "#93704a",
    # 瓦（暗红，月光下压灰）
    "tile": ["#452520", "#552e27", "#66372f", "#764137", "#864b3f"],
    "tile_hi": "#9a5c4c",
    # 室内木地板（暖）
    "floor": ["#6b4a2e", "#765334", "#815c3a", "#8d6741", "#9a744a"],
    "floor_hi": "#ab8458",
    # 室内石地（机房）
    "flag": ["#4a4740", "#54514a", "#5e5b53", "#68655c", "#736f65"],
    "flag_hi": "#847f74",
}

OUTLINE = (26, 22, 19, 255)


def C(h, a=255):
    h = h.lstrip("#")
    if len(h) == 8:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16))
    if len(h) == 6:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
    return (0, 0, 0, a)


def mix(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,)


def shade(h, amt):
    c = C(h)
    return mix(c, (0, 0, 0, 255) if amt < 0 else (255, 250, 235, 255), abs(amt))


def canvas(w=32, h=32, col="#00000000"):
    return Image.new("RGBA", (w, h), C(col))


def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.load()[x, y] = c if len(c) == 4 else c + (255,)


def dither_band(im, y0, y1, ca, cb, rnd=None, seed=1):
    """两色棋盘抖动带，t 从 0→1。"""
    px = im.load()
    r = random.Random(seed)
    n = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / n
        for x in range(im.width):
            # 4×4 有序抖动 + 少量随机，避免机械感
            th = ((x * 3 + y * 5) % 16) / 16.0
            v = t + (r.random() - 0.5) * 0.10
            px[x, y] = C(ca) if v < th else C(cb)


def speckle(im, color, count, rnd, x0=0, y0=0, x1=None, y1=None, size=1):
    x1 = x1 or im.width
    y1 = y1 or im.height
    px = im.load()
    for _ in range(count):
        x = rnd.randrange(x0, max(x0 + 1, x1))
        y = rnd.randrange(y0, max(y0 + 1, y1))
        for dx in range(size):
            for dy in range(size):
                if x + dx < x1 and y + dy < y1:
                    px[x + dx, y + dy] = C(color)


def vline(im, x, y0, y1, c):
    for y in range(y0, y1):
        put(im, x, y, c)


def hline(im, y, x0, x1, c):
    for x in range(x0, x1):
        put(im, x, y, c)


def blob(im, cx, cy, r, c):
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r:
                put(im, cx + x, cy + y, c)


def outline_rect(im, x0, y0, x1, y1, c=OUTLINE):
    hline(im, y0, x0, x1, c)
    hline(im, y1 - 1, x0, x1, c)
    vline(im, x0, y0, y1, c)
    vline(im, x1 - 1, y0, y1, c)


def soft_shadow(im, cx, cy, rx, ry, base="#000000", alpha=90):
    """接触影：中心实、外缘散（多圈递减），不是一块纯黑椭圆。"""
    px = im.load()
    for y in range(-ry, ry + 1):
        for x in range(-rx, rx + 1):
            d = (x * x) / (rx * rx + 0.001) + (y * y) / (ry * ry + 0.001)
            if d > 1.0:
                continue
            a = int(alpha * (1.0 - d) ** 0.55)
            X, Y = cx + x, cy + y
            if 0 <= X < im.width and 0 <= Y < im.height:
                old = px[X, Y]
                nc = C(base, 255)
                # alpha blend over existing
                bl = a / 255.0
                px[X, Y] = (
                    int(nc[0] * bl + old[0] * (1 - bl)),
                    int(nc[1] * bl + old[1] * (1 - bl)),
                    int(nc[2] * bl + old[2] * (1 - bl)),
                    255,
                )


def outline_alpha(im, c=(28, 20, 14, 255)):
    """给不透明像素外缘描 1px 深棕，让家具从地板里立起来。"""
    src = im.load()
    w, h = im.size
    edge = []
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] == 0:
                    edge.append((x, y))
                    break
    for x, y in edge:
        src[x, y] = c


def save(im, path):
    im.save(path)
    print("wrote", path)
