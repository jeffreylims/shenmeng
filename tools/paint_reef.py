"""礁石重画：单块孤石 rock0..5 改为不规则轮廓 + 浪沫；新增成群礁 reef_a..c（方群 72×72）
与 reef_d（扁群 72×44），整群一张，不再 2×2 拼方块。

输出 assets/px2/tiles/{rock0..rock5,reef_a,reef_b,reef_c,reef_d}.png
"""
import math
import os
import random
from PIL import Image

TD = os.path.join(os.path.dirname(__file__), "..", "assets/px2/tiles")

# 冷灰玄武岩 6 阶 + 浪沫 4 阶 + 水影 1 = 11 色
PAL = [
    "#1e252a",  # 水影
    "#333a40", "#454d54", "#5a636b", "#737d85", "#98a2a9", "#c3ccd1",  # 岩面 7 阶
    "#2a3136",  # 岩缝
    "#8fa7b2", "#c6d6dc", "#e6eef1", "#4f6b78",  # 浪沫/湿边
]


def C(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def poly(cx, cy, rx, ry, r, n=9, jitter=0.22):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + r.uniform(-jitter, jitter)
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    return pts


def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)


def inside(pts, x, y):
    c = False
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1:
            c = not c
    return c


def shade(im, pts, r, spray=True):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    top, bot = min(ys), max(ys)
    # 从轮廓上缘往下数几像素 → 明暗分档，不再逐像素抖动
    for y in range(int(top) - 1, int(bot) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            if not inside(pts, x, y):
                continue
            up = y
            while up > top - 2 and inside(pts, x, up - 1):
                up -= 1
            d = y - up
            frac = (y - top) / max(1e-6, bot - top)
            if d <= 0:
                col = PAL[6]
            elif d <= 2:
                col = PAL[5]
            elif d <= 4:
                col = PAL[4] if frac < 0.55 else PAL[3]
            elif d <= 7:
                col = PAL[3]
            elif frac < 0.9:
                col = PAL[2]
            else:
                col = PAL[1]
            put(im, x, y, C(col))
    # 边缘压暗一圈
    for y in range(int(top), int(bot) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            if inside(pts, x, y) and not (inside(pts, x - 1, y) and inside(pts, x + 1, y)
                                          and inside(pts, x, y - 1) and inside(pts, x, y + 1)):
                put(im, x, y, C("#2a3136"))
    # 两三条竖直裂缝，把大面切碎
    for _ in range(3):
        x = int(r.uniform(min(xs) + 3, max(xs) - 3))
        y0 = int(top + 2)
        ln = r.randint(3, 6)
        for i in range(ln):
            put(im, x, y0 + i, C("#2a3136"))
            if i == ln - 1:
                put(im, x + 1, y0 + i, C("#2a3136"))
    # 苔点
    for _ in range(3):
        x = int(r.uniform(min(xs) + 2, max(xs) - 2))
        y = int(r.uniform(top + 2, top + (bot - top) * 0.5))
        if inside(pts, x, y):
            put(im, x, y, C("#5c6158"))


def foam(im, cx, y, half, r):
    # 湿脚：石根一圈暗湿，边缘撒几点碎沫（沙滩/水里都成立，不做整圈白边）
    for i in range(-half, half + 1):
        if r.random() < 0.18:
            continue
        put(im, cx + i, y, C(PAL[0]))
        if r.random() < 0.45:
            put(im, cx + i, y + 1, C(PAL[0]))
    for i in range(-half, half + 1):
        if r.random() < 0.30:
            continue
        put(im, cx + i, y - 1, C(PAL[8]))
    for _ in range(5):
        put(im, cx + r.randint(-half, half), y - r.randint(2, 4), C(PAL[9]))


def rock(n):
    """孤石：一格内偏小，底部浪沫，轮廓不规则。"""
    r = random.Random(90 + n)
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cx = 16 + r.randint(-1, 1)
    rx = 11 + (n % 3)
    ry = 8 + (n % 3)
    by = 26
    pts = poly(cx, by - ry, rx, ry, r, 9, 0.26)
    shade(im, pts, r)
    foam(im, cx, by + 1, rx + 3, r)
    for _ in range(4):  # 溅沫
        x = cx + r.randint(-rx - 5, rx + 5)
        y = by - r.randint(0, 4)
        if 0 <= x < 32 and 0 <= y < 32 and im.getpixel((x, y))[3] == 0:
            put(im, x, y, C(PAL[9]))
    return im


def pile(w, h, n, seed):
    """礁群：3～4 块高低错落的岩体，一张铺满整群。"""
    r = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base_y = h - 5
    # 水影
    for x in range(4, w - 4):
        put(im, x, base_y + 2, C("#1e252a"))
        if r.random() < 0.5:
            put(im, x, base_y + 3, C("#1e252a"))
    blocks = [(w // 4, 0.62), (w // 2, 0.86), (3 * w // 4, 0.68)]
    if w > 60:
        blocks.append((5 * w // 8, 0.5))
    for i, (cx, hf) in enumerate(blocks):
        rx = int(w * (0.24 + 0.05 * ((n + i) % 2)))
        ry = int((h - 8) * hf * 0.5)
        ry = max(6, ry)
        cy = base_y - ry
        pts = poly(cx + r.randint(-2, 2), cy, rx, ry, r, 9, 0.24)
        shade(im, pts, r)
        foam(im, cx, base_y + 1, rx + 2, r)
    # 群中湿痕与溅沫
    for _ in range(10):
        x, y = r.randrange(w), r.randrange(base_y - 6, h)
        if im.getpixel((x, y))[3] == 0:
            put(im, x, y, C(PAL[9]))
    return im


def main():
    os.makedirs(TD, exist_ok=True)
    for n in range(6):
        rock(n).save(os.path.join(TD, f"rock{n}.png"))
    pile(72, 72, 0, 11).save(os.path.join(TD, "reef_a.png"))
    pile(72, 72, 1, 22).save(os.path.join(TD, "reef_b.png"))
    pile(72, 72, 2, 33).save(os.path.join(TD, "reef_c.png"))
    pile(72, 44, 3, 44).save(os.path.join(TD, "reef_d.png"))
    print("reef: rock0..5 + reef_a..d done")


if __name__ == "__main__":
    main()
