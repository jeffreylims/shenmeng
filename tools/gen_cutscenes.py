"""三张 640×360 过场：入梦海底仰视 / 灯灭瞬间 / 汤姆海边。像素风，低色数。"""
import random, math
from PIL import Image

W, H = 640, 360
random.seed(7)

def clamp(v): return max(0, min(255, int(v)))
def lerp(a, b, t): return a + (b - a) * t

def noise(px, x, y, amt):
    if 0 <= x < W and 0 <= y < H:
        r, g, b, a = px[x, y]
        if a:
            d = random.randint(-amt, amt)
            px[x, y] = (clamp(r + d), clamp(g + d), clamp(b + d), a)

# ---------- 1. 入梦：海底仰视 ----------
im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
px = im.load()
for y in range(H):
    t = y / H
    if t < 0.15:
        c = (lerp(96, 60, t / 0.15), lerp(150, 110, t / 0.15), lerp(170, 140, t / 0.15))
    elif t < 0.6:
        k = (t - 0.15) / 0.45
        c = (lerp(60, 14, k), lerp(110, 32, k), lerp(140, 44, k))
    else:
        k = (t - 0.6) / 0.4
        c = (lerp(14, 5, k), lerp(32, 10, k), lerp(44, 18, k))
    for x in range(W):
        px[x, y] = (clamp(c[0]), clamp(c[1]), clamp(c[2]), 255)

# 水面亮带 + 波纹
for x in range(W):
    hh = 12 + int(6 * math.sin(x * 0.045) + 3 * math.sin(x * 0.13 + 1))
    for y in range(hh):
        a = 190 - y * 8
        if a > 0:
            px[x, y] = (clamp(lerp(150, 210, y / hh)), clamp(lerp(210, 240, y / hh)), 236, 255)

# 光柱
for bx, bw in ((150, 54), (310, 70), (470, 46)):
    for y in range(0, 240):
        k = 1 - y / 240
        for x in range(bx, min(W, bx + bw)):
            edge = min(x - bx, bx + bw - x) / (bw / 2)
            if edge > 0.2 and random.random() < 0.45 * k:
                px[x, y] = (clamp(lerp(px[x, y][0], 150, 0.30 * k)),
                            clamp(lerp(px[x, y][1], 200, 0.30 * k)),
                            clamp(lerp(px[x, y][2], 220, 0.30 * k)), 255)

cx, cy = 300, 150
# 下沉的人影（斜着，无脸）：头 + 肩 + 张开的四肢
from PIL import ImageDraw
layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(layer)
col = (5, 9, 14, 255)
# 头
dr.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=col)
# 躯干
dr.polygon([(cx - 11, cy + 6), (cx + 11, cy + 6), (cx + 9, cy + 52), (cx - 9, cy + 52)], fill=col)
# 左臂（举着，随水漂）
dr.line([(cx - 8, cy + 12), (cx - 26, cy + 34), (cx - 34, cy + 56)], fill=col, width=6)
# 右臂
dr.line([(cx + 8, cy + 12), (cx + 26, cy + 30), (cx + 32, cy + 50)], fill=col, width=6)
# 腿（弯着）
dr.line([(cx - 5, cy + 50), (cx - 12, cy + 82), (cx - 6, cy + 104)], fill=col, width=7)
dr.line([(cx + 5, cy + 50), (cx + 14, cy + 80), (cx + 9, cy + 102)], fill=col, width=7)
# 轮廓光：水面上方打下来的一线
dr.line([(cx - 9, cy - 8), (cx + 9, cy - 8)], fill=(104, 152, 174, 255), width=2)
dr.line([(cx - 26, cy + 34), (cx - 33, cy + 54)], fill=(84, 128, 148, 255), width=1)
im.alpha_composite(layer)

# 气泡
for i in range(26):
    bx = cx + random.randint(-30, 60)
    by = cy - random.randint(10, 120)
    rr = random.choice((1, 1, 2, 2, 3))
    for dy in range(-rr, rr + 1):
        for dx in range(-rr, rr + 1):
            if dx * dx + dy * dy <= rr * rr and 0 <= bx + dx < W and 0 <= by + dy < H:
                px[bx + dx, by + dy] = (170, 205, 215, 210)

# 颗粒 + 暗角
for y in range(H):
    for x in range(W):
        noise(px, x, y, 3)
        d = math.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2))
        if d > 0.75:
            k = (d - 0.75) / 0.45
            r, g, b, a = px[x, y]
            px[x, y] = (clamp(r * (1 - 0.55 * k)), clamp(g * (1 - 0.55 * k)), clamp(b * (1 - 0.55 * k)), 255)
im.save("assets/px2/fx/cut_intro.png")

# ---------- 2. 灯灭瞬间 ----------
im = Image.new("RGBA", (W, H), (10, 9, 11, 255))
px = im.load()
for y in range(H):
    for x in range(W):
        px[x, y] = (10 + (y % 3), 9, 11, 255)
# 木墙板缝
for x in range(0, W, 74):
    for y in range(H):
        px[x, y] = (26, 22, 20, 255)
        px[min(W - 1, x + 1), y] = (16, 14, 13, 255)

# 暖光池（灯）
lx, ly = 300, 210
for y in range(H):
    for x in range(W):
        d = math.hypot(x - lx, (y - ly) * 1.15)
        if d < 200:
            k = max(0, 1 - d / 200) ** 2
            r, g, b, a = px[x, y]
            px[x, y] = (clamp(r + 150 * k), clamp(g + 96 * k), clamp(b + 38 * k), 255)

# 灯身：油灯，喇叭口
from PIL import ImageDraw
d2 = ImageDraw.Draw(im)
d2.polygon([(lx + 6, ly + 46), (lx + 24, ly + 46), (lx + 21, ly + 8), (lx + 9, ly + 8)],
           fill=(34, 25, 19, 255))
d2.polygon([(lx + 4, ly + 6), (lx + 26, ly + 6), (lx + 22, ly + 0), (lx + 8, ly + 0)],
           fill=(58, 44, 30, 255))
d2.rectangle((lx + 7, ly + 24, lx + 23, ly + 34), fill=(70, 52, 34, 255))   # 玻璃罩里的油
d2.rectangle((lx + 10, ly + 27, lx + 20, ly + 31), fill=(192, 132, 54, 255))

# 火苗：一个水滴，被剪断成两截
def flame(cxx, base, hgt, wid, top, bot):
    for yy in range(hgt):
        t = yy / hgt
        wdt = int(wid * (1 - t) ** 0.6 * (1 + 0.25 * math.sin(t * 3)))
        wdt = max(1, wdt)
        c = (clamp(lerp(top[0], bot[0], t)), clamp(lerp(top[1], bot[1], t)),
             clamp(lerp(top[2], bot[2], t)), 255)
        for x in range(-wdt, wdt + 1):
            d2.point((cxx + x, base - hgt + yy), fill=c)
flame(lx + 15, ly + 6, 34, 6, (255, 244, 214), (226, 150, 52))
flame(lx + 15, ly + 6, 6, 5, (255, 250, 226), (255, 214, 140))

# 剪刀：两片刀刃在火苗腰上交叉
for i in range(46):
    d2.line([(lx - 26 + i, ly - 18 + i // 2), (lx - 24 + i, ly - 20 + i // 2)],
            fill=(96, 102, 114, 255))
for i in range(46):
    d2.line([(lx + 56 - i, ly - 18 + i // 2), (lx + 58 - i, ly - 20 + i // 2)],
            fill=(70, 74, 86, 255))
for i in range(12):
    d2.line([(lx - 32 + i, ly + 4 + i // 3), (lx - 30 + i, ly + 6 + i // 3)], fill=(140, 132, 112, 255))
for i in range(12):
    d2.line([(lx + 50 - i, ly + 4 + i // 3), (lx + 48 - i, ly + 6 + i // 3)], fill=(140, 132, 112, 255))

# 冷色压边：右侧蓝
for y in range(H):
    for x in range(W - 190, W):
        k = (x - (W - 190)) / 190
        r, g, b, a = px[x, y]
        px[x, y] = (clamp(r * (1 - 0.55 * k) + 10 * k), clamp(g * (1 - 0.35 * k) + 24 * k), clamp(b * (1 - 0.15 * k) + 52 * k), 255)
# 火星
for i in range(40):
    sx, sy = lx + random.randint(-26, 26), ly - random.randint(0, 90)
    px[sx, sy] = (240, 180, 96, 255)
for y in range(H):
    for x in range(W):
        noise(px, x, y, 2)
        d = math.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2))
        if d > 0.7:
            k = (d - 0.7) / 0.5
            r, g, b, a = px[x, y]
            px[x, y] = (clamp(r * (1 - 0.6 * k)), clamp(g * (1 - 0.6 * k)), clamp(b * (1 - 0.6 * k)), 255)
im.save("assets/px2/fx/cut_light.png")

# ---------- 3. 汤姆海边 ----------
im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
px = im.load()
for y in range(H):
    t = y / H
    if y < 150:
        k = y / 150
        c = (lerp(24, 92, k), lerp(32, 104, k), lerp(48, 116, k))
    else:
        k = (y - 150) / (H - 150)
        c = (lerp(24, 14, k), lerp(40, 26, k), lerp(54, 40, k))
    for x in range(W):
        px[x, y] = (clamp(c[0]), clamp(c[1]), clamp(c[2]), 255)

# 海平线
for x in range(W):
    px[x, 150] = (150, 164, 178, 255)
    px[x, 151] = (96, 110, 124, 255)

# 浪线
for i in range(38):
    wy = random.randint(158, 330)
    wx = random.randint(0, W - 40)
    ln = random.randint(8, 26)
    for x in range(ln):
        px[min(W - 1, wx + x), wy] = (70, 86, 100, 255)

# 栈桥：近宽远窄，木板一行一行往海心收
from PIL import ImageDraw
d3 = ImageDraw.Draw(im)
for i in range(190):
    y = 356 - i
    half = 150 - i // 2
    cx2 = 500 + i // 5
    x0 = max(0, cx2 - half)
    x1 = min(W, cx2 + half)
    shade = 92 - (i // 90) * 12
    d3.line([(x0, y), (x1, y)], fill=(shade, shade - 34, shade - 62, 255))
    if i % 11 == 0:
        d3.line([(x0, y), (x1, y)], fill=(38, 27, 18, 255))
    if i % 11 == 2:
        d3.line([(x0, y), (x1, y)], fill=(122, 100, 68, 255))
for i in range(190):
    y = 356 - i
    half = 150 - i // 2
    x0 = max(0, 500 + i // 5 - half)
    d3.line([(x0, y), (x0 - 6, y + 3)], fill=(30, 21, 14, 255))

# 系缆桩
for yy in range(170, 210):
    for xx in range(432, 442):
        im.putpixel((xx, yy), (40, 29, 19, 255))
d3.rectangle((432, 170, 441, 178), fill=(62, 46, 30, 255))

# 汤姆：蹲在桥面上，戴帽的侧影
tx, ty = 520, 222
d3.ellipse((tx - 9, ty - 9, tx + 9, ty + 7), fill=(13, 14, 17, 255))              # 头
d3.ellipse((tx - 15, ty - 15, tx + 14, ty - 6), fill=(9, 10, 12, 255))           # 帽檐
d3.ellipse((tx - 8, ty - 22, tx + 8, ty - 9), fill=(9, 10, 12, 255))             # 帽顶
d3.polygon([(tx - 14, ty + 6), (tx + 13, ty + 6), (tx + 19, ty + 40), (tx - 20, ty + 40)],
           fill=(13, 14, 17, 255))                                               # 外套
d3.line([(tx - 14, ty + 12), (tx - 30, ty + 26), (tx - 34, ty + 36)], fill=(13, 14, 17, 255), width=7)
d3.line([(tx + 12, ty + 14), (tx + 26, ty + 26), (tx + 30, ty + 34)], fill=(13, 14, 17, 255), width=6)
d3.line([(tx - 7, ty + 38), (tx - 3, ty + 54)], fill=(13, 14, 17, 255), width=9)
d3.line([(tx + 8, ty + 38), (tx + 12, ty + 54)], fill=(13, 14, 17, 255), width=9)
d3.line([(tx - 15, ty - 14), (tx + 13, ty - 15)], fill=(128, 146, 166, 255), width=2)  # 帽檐反光
d3.line([(tx - 9, ty - 8), (tx + 8, ty - 9)], fill=(104, 122, 140, 255), width=1)
d3.line([(tx - 19, ty + 8), (tx - 22, ty + 38)], fill=(86, 100, 116, 255), width=1)

# 提灯
gx, gy = 478, 262
for y in range(9):
    for x in range(6):
        px[gx + x, gy + y] = (30, 24, 18, 255)
px[gx + 2, gy + 2] = (250, 208, 128, 255)
px[gx + 3, gy + 3] = (255, 232, 176, 255)
for rr in range(30):
    a = max(0, 1 - rr / 30)
    for ang in range(0, 360, 2):
        x = gx + 3 + int(math.cos(ang * math.pi / 180) * rr * 1.6)
        y = gy + 4 + int(math.sin(ang * math.pi / 180) * rr)
        if 0 <= x < W and 0 <= y < H:
            r, g, b, _ = px[x, y]
            k = a * 0.5
            px[x, y] = (clamp(r + 150 * k), clamp(g + 110 * k), clamp(b + 50 * k), 255)

# 灯火在海面的倒影
for i in range(50):
    y = 268 + i
    x = 468 + int(math.sin(i * 0.4) * 3)
    for dx in range(-3, 4):
        if 0 <= x + dx < W:
            px[x + dx, y] = (clamp(lerp(200, 60, i / 50)), clamp(lerp(160, 50, i / 50)), 60, 255)

# 雾带：贴着海平线的一条淡雾
for y in range(140, 168):
    k = 0.5 - abs(y - 154) / 28
    for x in range(W):
        r, g, b, _ = px[x, y]
        px[x, y] = (clamp(r + 40 * k), clamp(g + 46 * k), clamp(b + 54 * k), 255)

for y in range(H):
    for x in range(W):
        noise(px, x, y, 3)
im.save("assets/px2/fx/cut_pier.png")
print("ok")
