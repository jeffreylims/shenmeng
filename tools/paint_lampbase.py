#!/usr/bin/env python3
"""灯室中间的灯座：一块铸铁台座（192x96，6x3 格）。
结构：外圈铁边 → 内圈抬高的台面 → 中央凹槽（灯脚坐进去）。
"""
from PIL import Image, ImageDraw
import random, math

W, H = 192, 96
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
random.seed(7)
px = im.load()


def vgrad(y0, y1, c0, c1, x0=0, x1=W):
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0 - 1))
        c = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
        for x in range(x0, x1):
            px[x, y] = (c[0], c[1], c[2], 255)


# 底板：冷灰铁
vgrad(0, H, (74, 72, 70), (44, 43, 43))
for _ in range(300):
    x = random.randint(2, W - 3)
    y = random.randint(2, H - 3)
    ln = random.randint(8, 30)
    d.line([(x, y), (x, min(H - 3, y + ln))], fill=(150, 148, 144, random.choice([8, 12, 16])))

# 外框
d.rectangle([0, 0, W - 1, H - 1], outline=(16, 15, 15, 255), width=3)
d.line([(3, 3), (W - 4, 3)], fill=(138, 134, 128, 190))
d.line([(3, 3), (3, H - 4)], fill=(120, 116, 110, 150))
d.line([(3, H - 4), (W - 4, H - 4)], fill=(20, 19, 19, 230))
d.line([(W - 4, 3), (W - 4, H - 4)], fill=(20, 19, 19, 230))

# 内圈台面
ix0, iy0, ix1, iy1 = 13, 12, W - 14, H - 13
vgrad(iy0, iy1, (92, 89, 85), (58, 56, 54), ix0, ix1)
d.rectangle([ix0, iy0, ix1, iy1], outline=(24, 22, 21, 255), width=1)
d.line([(ix0 + 1, iy0 + 1), (ix1 - 1, iy0 + 1)], fill=(140, 136, 128, 150))
d.line([(ix0 - 2, iy0 - 1), (ix1 + 2, iy0 - 1)], fill=(0, 0, 0, 70))
d.rectangle([ix0 - 2, iy0 - 2, ix1 + 2, iy1 + 2], outline=(0, 0, 0, 55), width=1)

# 台面横向铁条
for gy in range(iy0 + 10, iy1 - 6, 10):
    d.line([(ix0 + 3, gy), (ix1 - 3, gy)], fill=(58, 56, 54, 120))
    d.line([(ix0 + 3, gy + 1), (ix1 - 3, gy + 1)], fill=(112, 108, 102, 60))

# 中央凹槽
cx, cy = W // 2, H // 2
d.ellipse([cx - 30, cy - 17, cx + 30, cy + 17], fill=(40, 38, 37, 255))
d.ellipse([cx - 30, cy - 17, cx + 30, cy + 17], outline=(22, 21, 20, 255), width=2)
d.arc([cx - 28, cy - 15, cx + 28, cy + 15], 200, 340, fill=(120, 114, 106, 130))
for _ in range(26):
    a = random.uniform(0, 6.283)
    r = random.uniform(2, 22)
    x = cx + r * math.cos(a)
    y = cy + r * 0.55 * math.sin(a)
    d.ellipse([x - 2, y - 1, x + 2, y + 1], fill=(18, 16, 15, random.randint(40, 80)))

# 地脚螺栓
for bx, by in [(7, 7), (W - 8, 7), (7, H - 8), (W - 8, H - 8),
               (cx, 7), (cx, H - 8), (7, cy), (W - 8, cy)]:
    d.rectangle([bx - 3, by - 3, bx + 3, by + 3], fill=(96, 92, 86, 255))
    d.rectangle([bx - 3, by - 3, bx + 3, by + 3], outline=(18, 17, 16, 255))
    d.line([(bx - 2, by - 2), (bx + 2, by - 2)], fill=(168, 162, 152, 200))
    d.point((bx, by), fill=(40, 38, 36, 255))

# 锈痕
for bx in (7, W - 8, cx):
    for k in range(random.randint(3, 6)):
        x = bx + random.randint(-2, 2)
        y = random.randint(H // 2 + 6, H - 10)
        d.line([(x, y), (x, y + random.randint(3, 9))], fill=(104, 66, 40, random.randint(26, 50)))

# 收色：像素画只允许 20 色以内，这里压到 14 档铁色
PAL = [(16,15,15),(30,28,27),(40,38,37),(52,49,46),(60,57,54),(70,67,63),
       (84,80,74),(96,92,86),(112,106,98),(126,120,110),(140,134,124),
       (156,148,136),(104,66,40),(18,16,15)]
src = im.copy()
out = Image.new("RGBA", (W, H), (0,0,0,0))
so, oo = src.load(), out.load()
for y in range(H):
    for x in range(W):
        r, g, b, a = so[x, y]
        if a == 0:
            continue
        best, bd = PAL[0], 1e9
        for c in PAL:
            dd = (r-c[0])**2 + (g-c[1])**2 + (b-c[2])**2
            if dd < bd:
                bd, best = dd, c
        oo[x, y] = (best[0], best[1], best[2], a)
im = out
im.save("assets/px2/tiles/lampbase.png")
print("wrote lampbase.png", im.size)
