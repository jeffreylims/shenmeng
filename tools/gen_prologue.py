"""序章五张插画 640×360：灯灭与沉船 / 值班室的死者 / 你与凯拉 / 梦的层次 / 村口地图。
纯代码画，低色数，冷灰打底，只有灯与窗带暖。

PIL 的两个坑（本文件已绕开）：
1) ImageDraw 不认 alpha —— 透明一律走 mask + Image.composite（blend）或加法（glow）。
2) vgrad 只能整幅横向渐变，画局部要 vgrad_rect。
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 640, 360
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
random.seed(1212)


def C(r, g, b, a=255):
    return (max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b))), a)


def vgrad_rect(dr, x0, x1, y0, y1, top, bot):
    for y in range(int(y0), int(y1)):
        t = (y - y0) / max(1, y1 - y0 - 1)
        dr.line([(x0, y), (x1, y)], fill=C(top[0] + (bot[0] - top[0]) * t,
                                          top[1] + (bot[1] - top[1]) * t,
                                          top[2] + (bot[2] - top[2]) * t))


def vgrad(dr, y0, y1, top, bot):
    vgrad_rect(dr, 0, W, y0, y1, top, bot)


def mask():
    return Image.new("L", (W, H), 0)


def blend(im, mk, color, scale=1.0):
    if scale != 1.0:
        mk = mk.point(lambda v: int(v * scale))
    solid = Image.new("RGBA", (W, H), (color[0], color[1], color[2], 255))
    im.paste(Image.composite(solid, im, mk), (0, 0))


def glow(im, cx, cy, rad, color, strength):
    px = im.load()
    for y in range(max(0, int(cy - rad)), min(H, int(cy + rad) + 1)):
        for x in range(max(0, int(cx - rad)), min(W, int(cx + rad) + 1)):
            d = math.hypot(x - cx, y - cy)
            if d > rad:
                continue
            k = (1 - d / rad) ** 3 * strength
            r, g, b, _ = px[x, y]
            px[x, y] = (min(255, int(r + color[0] * k)), min(255, int(g + color[1] * k)),
                        min(255, int(b + color[2] * k)), 255)


def grain(im, amt=4, seed=1):
    rnd = random.Random(seed)
    px = im.load()
    for y in range(H):
        for x in range(W):
            r, g, b, _ = px[x, y]
            d = rnd.randint(-amt, amt)
            px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)), 255)


def vignette(im, strength=110):
    px = im.load()
    for y in range(H):
        for x in range(W):
            dx = (x - W / 2) / (W / 2)
            dy = (y - H / 2) / (H / 2)
            d = min(1.0, math.hypot(dx, dy * 0.92) ** 3)
            k = strength * d / 255
            r, g, b, _ = px[x, y]
            px[x, y] = (int(r * (1 - k)), int(g * (1 - k)), int(b * (1 - k)), 255)


def fog(im, y0, y1, peak, color=(150, 164, 176), seed=1):
    mk = mask()
    md = ImageDraw.Draw(mk)
    rnd = random.Random(seed)
    n = max(6, int((y1 - y0) / 3))
    for i in range(n):
        yy = y0 + (y1 - y0) * i / n
        a = int(peak * math.sin(math.pi * i / n) ** 0.7)
        md.rectangle((0, yy, W, yy + (y1 - y0) / n + 1.5), fill=a)
    for _ in range(9):      # 只加几片很淡的雾絮，别糊成云
        xx = rnd.randint(-20, W)
        yy = rnd.randint(y0, y1)
        md.ellipse((xx, yy, xx + rnd.randint(40, 110), yy + rnd.randint(3, 8)), fill=int(peak * 0.28))
    blend(im, mk, color)


# ---------------- 1. 灯塔熄了，船撞在礁上 ----------------
def scene1():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    dr = ImageDraw.Draw(im)
    vgrad(dr, 0, 150, (7, 11, 18), (24, 36, 47))

    mk = mask()     # 云
    md = ImageDraw.Draw(mk)
    for i, (yy, hh) in enumerate([(22, 14), (46, 11), (68, 16), (94, 9)]):
        pts = [(x, yy + math.sin(x * 0.011 + i * 2.4) * 5) for x in range(-8, W + 8, 8)]
        pts += [(x, yy + hh + math.sin(x * 0.011 + i * 2.4) * 5) for x in range(W + 8, -8, -8)]
        md.polygon(pts, fill=140)
    blend(im, mk, (9, 14, 22))

    dr.ellipse((100, 24, 130, 54), fill=C(150, 168, 182))
    dr.ellipse((104, 28, 126, 50), fill=C(196, 210, 220))
    glow(im, 115, 39, 100, (58, 78, 96), 0.5)

    # 海（远）
    vgrad(dr, 150, 216, (26, 40, 52), (16, 24, 32))
    dr.line([(0, 150), (W, 150)], fill=C(96, 118, 132))
    mk = mask()                      # 月光的反射：一根会散开的软柱，不要两根虚线
    md = ImageDraw.Draw(mk)
    for y in range(152, 210):
        k = 1 - (y - 152) / 58
        w = 3 + (1 - k) * 7
        md.rectangle((115 - w, y, 115 + w, y), fill=int(120 * k ** 1.5))
    blend(im, mk, (104, 124, 138), 0.5)
    for i in range(9):               # 稀疏浪线：只画横向短段，不要网格
        yy = 158 + i * 6
        x = (i * 83) % (W - 80)
        dr.line([(x, yy), (x + 22 + (i % 4) * 9, yy)], fill=C(84, 104, 118))

    # 灯塔底座所在的岬角
    dr.polygon([(452, 150), (600, 150), (620, 162), (440, 162)], fill=C(20, 26, 32))
    # 灯塔
    lx = 516
    dr.polygon([(lx - 38, 152), (lx + 38, 152), (lx + 18, 44), (lx - 18, 44)], fill=C(34, 40, 47))
    dr.polygon([(lx + 12, 152), (lx + 38, 152), (lx + 18, 44), (lx + 7, 44)], fill=C(24, 29, 35))
    for yy in (120, 92, 66):     # 两道漆带（暗一点，不抢剪影）
        w = 32 - (152 - yy) * 0.18
        dr.rectangle((lx - w - 4, yy, lx + w + 4, yy + 11), fill=C(58, 60, 62))
        dr.rectangle((lx + 8, yy, lx + w + 4, yy + 11), fill=C(42, 45, 49))
    dr.rectangle((lx - 26, 38, lx + 26, 47), fill=C(44, 50, 57))
    for gx in range(lx - 22, lx + 22, 7):     # 栏杆
        dr.line([(gx, 38), (gx, 30)], fill=C(40, 46, 52))
    dr.line([(lx - 24, 30), (lx + 24, 30)], fill=C(46, 52, 58))
    dr.rectangle((lx - 15, 16, lx + 15, 38), fill=C(12, 17, 22))     # 灯室：空的
    for gx in (-10, -4, 2, 8):        # 玻璃冷反光，证明里面没火
        dr.line([(lx + gx, 19), (lx + gx, 35)], fill=C(54, 72, 86))
    dr.polygon([(lx - 18, 16), (lx + 18, 16), (lx + 10, 8), (lx - 10, 8)], fill=C(50, 56, 62))
    dr.line([(lx, 8), (lx, -2)], fill=C(56, 62, 68), width=2)

    # 近处礁
    dr.polygon([(-10, 214), (-10, 146), (30, 136), (66, 150), (88, 176), (60, 196), (18, 200)],
               fill=C(13, 17, 21))
    dr.polygon([(22, 140), (44, 136), (60, 148), (46, 158), (26, 154)], fill=C(27, 33, 38))
    for i in range(4):               # 撞上礁的浪花
        dr.line([(34 + i * 11, 172 + i * 5), (86 - i * 5, 188 + i * 3)], fill=C(146, 166, 178), width=2)
    for (rx, ry, rw) in ((286, 150, 22), (392, 152, 13), (438, 149, 15)):
        dr.polygon([(rx - rw, 154), (rx, 152 - rw * 0.7), (rx + rw, 154), (rx, 157)], fill=C(17, 21, 27))

    # 断船
    bx, by = 214, 172
    dr.polygon([(bx - 78, by + 22), (bx + 66, by + 4), (bx + 46, by + 34), (bx - 62, by + 46)],
               fill=C(9, 11, 14))
    dr.line([(bx - 76, by + 23), (bx + 64, by + 5)], fill=C(92, 100, 104), width=2)   # 甲板边光
    dr.polygon([(bx - 62, by + 46), (bx + 46, by + 34), (bx + 40, by + 42), (bx - 56, by + 54)],
               fill=C(9, 12, 15))
    dr.polygon([(bx + 46, by + 34), (bx + 66, by + 4), (bx + 58, by + 2), (bx + 40, by + 30)],
               fill=C(22, 26, 30))                     # 翘起的船艏
    dr.line([(bx + 44, by + 32), (bx + 64, by + 5)], fill=C(84, 92, 96), width=1)
    dr.line([(bx - 28, by + 16), (bx - 46, by - 58)], fill=C(46, 52, 60), width=3)   # 主桅
    dr.line([(bx + 26, by + 10), (bx + 52, by - 36)], fill=C(46, 52, 60), width=3)   # 前桅
    dr.line([(bx - 46, by - 58), (bx - 2, by - 44)], fill=C(40, 46, 54), width=2)    # 断掉的横桁
    dr.line([(bx - 40, by - 50), (bx + 44, by + 6)], fill=C(34, 40, 48), width=1)   # 一根还挂着的缆
    dr.line([(bx + 48, by - 30), (bx + 60, by + 6)], fill=C(34, 40, 48), width=1)
    dr.polygon([(bx - 44, by - 56), (bx - 10, by - 24), (bx - 36, by - 12)], fill=C(74, 80, 84))
    dr.polygon([(bx - 30, by - 40), (bx - 16, by - 28), (bx - 28, by - 20)], fill=C(46, 52, 58))
    dr.polygon([(bx + 52, by - 36), (bx + 28, by - 12), (bx + 48, by - 2)], fill=C(58, 64, 68))
    dr.polygon([(bx - 4, by + 20), (bx + 34, by + 12), (bx + 24, by + 32), (bx - 10, by + 40)],
               fill=C(6, 8, 11))                        # 破口
    dr.polygon([(bx - 132, by + 42), (bx - 86, by + 32), (bx - 76, by + 50), (bx - 124, by + 60)],
               fill=C(14, 18, 22))                      # 断掉的那半截
    dr.line([(bx - 128, by + 43), (bx - 78, by + 34)], fill=C(70, 76, 80), width=1)
    for (hx, hy, r) in ((150, 202, 3), (168, 210, 4), (188, 218, 3)):   # 水里的人
        dr.ellipse((hx - r, hy - r, hx + r, hy + r), fill=C(9, 12, 16))
        dr.line([(hx - r - 2, hy + r), (hx + r + 2, hy + r)], fill=C(96, 116, 128))

    # 前景海：近乎全黑，只有两道浪
    vgrad(dr, 216, H, (14, 20, 27), (5, 8, 11))
    for i in range(16):              # 前景的水波：低对比，横向
        yy = 220 + i * 9
        x = (i * 151) % (W - 120)
        dr.line([(x, yy), (x + 40 + (i % 5) * 16, yy)], fill=C(30, 41, 51))
        dr.line([(x + 8, yy + 2), (x + 34 + (i % 4) * 14, yy + 2)], fill=C(24, 33, 41))
    for (yy, w0) in ((262, 40), (306, 52)):     # 两道翻白的浪
        for x in range(0, W, 6):
            if (x * 3 + yy) % 57 < 12:
                dr.line([(x, yy), (x + w0 // 8, yy + 1)], fill=C(52, 66, 78))
    fog(im, 156, 206, 46, (138, 152, 164), 5)

    vignette(im, 118)
    grain(im, 3, 3)
    return im


# ---------------- 2. 值班室：奥斯半躺在椅子上 ----------------
def scene2():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    dr = ImageDraw.Draw(im)

    # 木墙：竖板
    dr.rectangle((0, 0, W, 226), fill=C(52, 48, 41))
    for x in range(-6, W, 30):
        dr.rectangle((x, 0, x + 27, 226), fill=C(56, 52, 44))
        dr.line([(x + 27, 0), (x + 27, 226)], fill=C(34, 32, 28))
        dr.line([(x + 28, 0), (x + 28, 226)], fill=C(66, 60, 50))
        for k in range(10, 220, 54):
            dr.line([(x + 4, k), (x + 22, k + 3)], fill=C(62, 57, 47))
    dr.rectangle((0, 0, W, 16), fill=C(44, 40, 34))       # 檐板
    dr.line([(0, 16), (W, 16)], fill=C(70, 64, 53))
    # 地板
    vgrad(dr, 226, H, (54, 47, 38), (26, 23, 19))
    dr.line([(0, 226), (W, 226)], fill=C(78, 70, 56))
    yy, step = 226, 5
    while yy < H:
        dr.line([(0, yy), (W, yy)], fill=C(38, 33, 27))
        yy += step
        step += 1.6

    # 窗
    wx, wy, ww, wh = 470, 44, 118, 108
    dr.rectangle((wx - 8, wy - 8, wx + ww + 8, wy + wh + 8), fill=C(30, 28, 24))
    vgrad_rect(dr, wx, wx + ww, wy, wy + wh, (56, 78, 94), (26, 40, 52))
    dr.rectangle((wx, wy + wh - 26, wx + ww, wy + wh), fill=C(24, 37, 48))
    for i in range(5):
        dr.line([(wx + 4, wy + wh - 22 + i * 5), (wx + ww - 4, wy + wh - 22 + i * 5)], fill=C(46, 64, 78))
    # 窗外的灯塔（没灯）
    dr.polygon([(wx + 70, wy + wh - 26), (wx + 88, wy + wh - 26), (wx + 84, wy + 18), (wx + 74, wy + 18)],
               fill=C(20, 30, 40))
    dr.rectangle((wx + 74, wy + 10, wx + 84, wy + 18), fill=C(14, 21, 29))
    dr.line([(wx + ww // 2, wy), (wx + ww // 2, wy + wh)], fill=C(30, 28, 24), width=4)
    dr.line([(wx, wy + 52), (wx + ww, wy + 52)], fill=C(30, 28, 24), width=4)
    dr.rectangle((wx - 4, wy + wh + 4, wx + ww + 4, wy + wh + 12), fill=C(40, 36, 30))

    # 桌子 + 煤油灯
    dr.rectangle((70, 170, 262, 182), fill=C(66, 52, 36))
    dr.line([(68, 170), (264, 170)], fill=C(96, 78, 56))
    dr.rectangle((80, 182, 252, 262), fill=C(38, 30, 23))
    for dx in (92, 230):
        dr.rectangle((dx, 182, dx + 9, 262), fill=C(28, 22, 17))
    dr.rectangle((146, 152, 168, 170), fill=C(96, 84, 62))       # 灯座
    dr.polygon([(150, 152), (164, 152), (161, 132), (153, 132)], fill=C(118, 102, 74))
    dr.ellipse((152, 134, 162, 150), fill=C(252, 222, 158))
    dr.line([(157, 128), (157, 124)], fill=C(80, 68, 48))
    glow(im, 157, 141, 150, (198, 146, 78), 0.40)
    glow(im, 157, 141, 30, (252, 224, 162), 0.62)
    # 桌上的纸和杯子
    dr.polygon([(186, 168), (232, 164), (236, 170), (190, 174)], fill=C(196, 186, 162))
    dr.line([(190, 170), (230, 167)], fill=C(120, 112, 96))
    dr.rectangle((244, 156, 256, 170), fill=C(88, 76, 58))

    # 椅子
    cx, cy = 322, 150
    for dx in (-44, 34):        # 后腿
        dr.line([(cx + dx, cy + 60), (cx + dx, cy + 128)], fill=C(26, 22, 18), width=6)
    dr.rectangle((cx - 48, cy + 46, cx + 44, cy + 60), fill=C(64, 50, 34))
    dr.rectangle((cx - 48, cy - 56, cx + 38, cy + 48), fill=C(58, 44, 30))
    for yy in range(cy - 52, cy + 44, 13):
        dr.line([(cx - 44, yy), (cx + 34, yy)], fill=C(46, 35, 24))
    for dx in (-44, 34):        # 前腿
        dr.line([(cx + dx, cy + 60), (cx + dx, cy + 132)], fill=C(34, 28, 22), width=7)

    # 身体：肩塌、头后仰
    dr.polygon([(cx - 34, cy - 30), (cx - 8, cy - 44), (cx + 26, cy - 36), (cx + 30, cy + 16),
                (cx - 30, cy + 20)], fill=C(34, 36, 41))
    dr.polygon([(cx - 30, cy + 6), (cx + 12, cy + 2), (cx + 16, cy + 46), (cx - 32, cy + 50)],
               fill=C(27, 29, 34))       # 外套下摆
    dr.line([(cx - 4, cy - 24), (cx - 2, cy + 34)], fill=C(21, 23, 28), width=3)   # 门襟
    for yy in (cy - 12, cy + 2, cy + 16):       # 扣子
        dr.ellipse((cx - 4, yy, cx, yy + 4), fill=C(62, 64, 66))
    # 手臂垂着
    dr.line([(cx - 30, cy - 18), (cx - 50, cy + 20), (cx - 46, cy + 56)], fill=C(32, 34, 38), width=10)
    dr.line([(cx + 24, cy - 22), (cx + 48, cy + 12), (cx + 42, cy + 50)], fill=C(32, 34, 38), width=10)
    dr.ellipse((cx - 52, cy + 52, cx - 40, cy + 64), fill=C(126, 118, 106))
    dr.ellipse((cx + 38, cy + 46, cx + 50, cy + 58), fill=C(126, 118, 106))
    # 腿伸出去
    dr.line([(cx - 14, cy + 44), (cx - 6, cy + 98), (cx + 4, cy + 130)], fill=C(30, 32, 37), width=14)
    dr.line([(cx + 14, cy + 44), (cx + 34, cy + 92), (cx + 50, cy + 126)], fill=C(28, 30, 35), width=14)
    dr.polygon([(cx - 6, cy + 128), (cx + 8, cy + 126), (cx + 10, cy + 138), (cx - 10, cy + 140)],
               fill=C(15, 17, 20))
    dr.polygon([(cx + 44, cy + 124), (cx + 58, cy + 120), (cx + 62, cy + 132), (cx + 44, cy + 136)],
               fill=C(15, 17, 20))
    # 头
    hx, hy = cx + 2, cy - 62
    dr.ellipse((hx - 17, hy - 16, hx + 17, hy + 20), fill=C(176, 164, 146))
    dr.ellipse((hx - 17, hy - 16, hx + 17, hy - 2), fill=C(122, 114, 102))     # 帽檐阴影
    dr.polygon([(hx - 17, hy - 12), (hx + 17, hy - 13), (hx + 12, hy - 22), (hx - 11, hy - 21)],
               fill=C(84, 80, 76))
    dr.line([(hx - 13, hy + 1), (hx - 3, hy + 2)], fill=C(70, 60, 52), width=2)
    dr.line([(hx + 3, hy + 2), (hx + 13, hy + 1)], fill=C(70, 60, 52), width=2)
    dr.line([(hx - 1, hy + 8), (hx + 2, hy + 12)], fill=C(150, 136, 120))
    dr.line([(hx - 5, hy + 14), (hx + 11, hy + 14)], fill=C(110, 86, 76), width=2)
    # 嘴上的白沫
    dr.polygon([(hx - 5, hy + 14), (hx + 12, hy + 13), (hx + 13, hy + 20), (hx + 2, hy + 24),
                (hx - 7, hy + 18)], fill=C(230, 230, 224))
    dr.polygon([(hx + 2, hy + 22), (hx + 12, hy + 20), (hx + 9, hy + 29), (hx + 1, hy + 27)],
               fill=C(206, 206, 198))
    # 椅子被拖过的痕
    mk = mask()
    ImageDraw.Draw(mk).polygon([(cx - 56, 300), (cx + 54, 296), (cx + 58, 306), (cx - 60, 310)], fill=120)
    blend(im, mk, (16, 14, 12))
    # 地上翻倒的圆凳
    dr.ellipse((410, 286, 466, 306), fill=C(58, 46, 32))
    dr.ellipse((414, 289, 462, 302), fill=C(36, 29, 21))
    dr.line([(422, 306), (412, 320)], fill=C(44, 35, 25), width=4)
    dr.line([(452, 306), (462, 320)], fill=C(44, 35, 25), width=4)
    # 怀表
    dr.ellipse((486, 306, 508, 328), fill=C(158, 134, 82))
    dr.ellipse((491, 311, 503, 323), fill=C(54, 46, 32))
    dr.line([(497, 317), (497, 312)], fill=C(30, 26, 18))
    glow(im, 497, 317, 20, (140, 116, 70), 0.22)

    mk = mask()
    ImageDraw.Draw(mk).rectangle((0, 0, W, H), fill=70)       # 整体压暗
    blend(im, mk, (8, 10, 15))
    glow(im, 157, 141, 110, (146, 104, 56), 0.20)
    vignette(im, 132)
    grain(im, 3, 5)
    return im


# ---------------- 3. 码头：你和凯拉 ----------------
def person(dr, x, feet, h, coat, dark, rim=(150, 176, 196), hat=True, lamp=None):
    """站着的剪影：肩、衣摆、腿分开，单侧冷边光。"""
    hr = h * 0.072
    hy = feet - h + hr
    sh = feet - h + h * 0.15
    hip = feet - h * 0.46
    sw = h * 0.115
    hw = h * 0.085
    dr.polygon([(x - sw, sh), (x - sw * 0.35, sh - h * 0.03), (x + sw * 0.35, sh - h * 0.03),
                (x + sw, sh), (x + hw, hip), (x - hw, hip)], fill=coat)
    dr.polygon([(x - hw - 3, hip - 2), (x + hw + 3, hip - 2), (x + hw + 6, feet - h * 0.22),
                (x - hw - 6, feet - h * 0.22)], fill=dark)
    lw = h * 0.045
    dr.line([(x - hw * 0.55, feet - h * 0.24), (x - hw * 0.7, feet)], fill=dark, width=int(lw * 2))
    dr.line([(x + hw * 0.55, feet - h * 0.24), (x + hw * 0.75, feet)], fill=dark, width=int(lw * 2))
    dr.line([(x - hw * 0.7, feet), (x - hw * 0.7 + lw * 2.4, feet)], fill=dark, width=int(lw * 1.6))
    dr.line([(x + hw * 0.75, feet), (x + hw * 0.75 + lw * 2.4, feet)], fill=dark, width=int(lw * 1.6))
    dr.line([(x - sw * 0.9, sh + 2), (x - sw * 1.25, sh + h * 0.28)], fill=coat, width=int(lw * 2))
    dr.line([(x + sw * 0.9, sh + 2), (x + sw * 1.2, sh + h * 0.26),
             (x + sw * 1.05, sh + h * 0.44)], fill=coat, width=int(lw * 2))
    dr.ellipse((x - hr, hy - hr, x + hr, hy + hr * 1.12), fill=dark)
    if hat:
        dr.polygon([(x - hr * 1.05, hy - hr * 0.5), (x + hr * 1.05, hy - hr * 0.55),
                    (x + hr * 0.8, hy - hr * 1.5), (x - hr * 0.8, hy - hr * 1.5)], fill=dark)
        dr.rectangle((x - hr * 1.4, hy - hr * 0.62, x + hr * 1.4, hy - hr * 0.4), fill=dark)
    dr.line([(x - sw * 0.95, sh + 1), (x + sw * 0.95, sh + 1)], fill=rim, width=2)
    dr.line([(x - hr * 0.85, hy - hr * 0.1), (x - hr * 0.85, hy + hr * 0.7)], fill=rim, width=1)
    if lamp:
        lx, ly = lamp
        dr.line([(x + sw * 1.1, sh + h * 0.34), (lx, ly)], fill=dark, width=2)
        dr.rectangle((lx - 8, ly, lx + 8, ly + 22), fill=C(56, 46, 30))
        dr.rectangle((lx - 6, ly + 3, lx + 6, ly + 19), fill=C(252, 222, 156))
        dr.line([(lx - 9, ly), (lx, ly - 5), (lx + 9, ly)], fill=C(56, 46, 30), width=2)
        glow(im_g[0], lx, ly + 11, 118, (210, 154, 84), 0.40)


im_g = [None]


def scene3():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    im_g[0] = im
    dr = ImageDraw.Draw(im)
    vgrad(dr, 0, 150, (12, 18, 26), (40, 50, 58))
    glow(im, 320, 150, 220, (22, 38, 52), 0.5)

    # 对岸：几幢矮屋，窗里有灯
    dr.rectangle((0, 150, W, 164), fill=C(22, 29, 37))
    for i, (hx, hw, hh) in enumerate(((18, 74, 22), (104, 58, 16), (176, 66, 26), (256, 48, 14),
                                      (330, 80, 24), (424, 54, 17), (492, 46, 13))):
        dr.rectangle((hx, 150 - hh, hx + hw, 152), fill=C(20, 26, 34))
        dr.polygon([(hx - 5, 150 - hh), (hx + hw + 5, 150 - hh), (hx + hw // 2, 150 - hh - 9)],
                   fill=C(17, 22, 29))
        for k in range(2):
            wx = hx + 12 + k * 26
            if wx + 8 < hx + hw - 6:
                dr.rectangle((wx, 150 - hh + 7, wx + 8, 150 - hh + 14), fill=C(134, 106, 62))
    dr.line([(0, 150), (W, 150)], fill=C(34, 42, 50))
    dr.polygon([(556, 162), (584, 162), (576, 78), (562, 78)], fill=C(26, 32, 39))
    dr.rectangle((560, 70, 578, 78), fill=C(15, 20, 26))
    dr.rectangle((562, 58, 576, 66), fill=C(20, 26, 32))

    # 水面
    vgrad(dr, 162, 258, (34, 46, 56), (16, 22, 30))
    for i in range(20):
        dr.line([(0, 164 + i * 5), (W, 164 + i * 5)], fill=C(46, 62, 74))
    for i in range(26):
        x = (i * 157) % W
        yy = 168 + (i * 41) % 88
        dr.line([(x, yy), (x + 5 + i % 6, yy)], fill=C(84, 104, 118))


    # 岸（前景）
    dr.rectangle((0, 258, W, H), fill=C(34, 30, 24))
    vgrad_rect(dr, 0, W, 258, H, (44, 39, 31), (20, 18, 14))
    dr.rectangle((0, 256, W, 262), fill=C(52, 46, 36))
    dr.line([(0, 256), (W, 256)], fill=C(96, 92, 76))
    for i in range(9):
        x = i * 78 + 10
        dr.line([(x, 262), (x - 8, H)], fill=C(28, 25, 20))
    for i in range(5):
        yy = 274 + i * 20
        dr.line([(0, yy), (W, yy)], fill=C(38, 34, 27))

    # 你（提灯，靠左）
    person(dr, 246, 322, 150, C(24, 29, 37), C(19, 23, 30), (150, 176, 196), True, (198, 268))
    # 凯拉（靠右，披肩，稍矮）
    person(dr, 486, 314, 140, C(30, 35, 44), C(22, 26, 33), (108, 132, 152), True)
    dr.line([(478, 216), (494, 216)], fill=C(96, 116, 130), width=1)
    dr.rectangle((462, 246, 474, 258), fill=C(108, 112, 106))
    dr.line([(468, 258), (468, 264)], fill=C(140, 138, 124), width=2)
    dr.ellipse((464, 262, 472, 270), outline=C(150, 146, 130))

    # 系缆桩 + 绳
    dr.rectangle((574, 286, 592, 322), fill=C(26, 23, 18))
    dr.ellipse((570, 280, 596, 292), fill=C(30, 26, 20))
    dr.arc((540, 300, 620, 340), 190, 330, fill=C(58, 50, 38), width=2)
    # 木箱
    dr.rectangle((80, 300, 140, 348), fill=C(30, 26, 20))
    dr.rectangle((80, 300, 140, 306), fill=C(38, 32, 25))
    dr.line([(80, 324), (140, 324)], fill=C(24, 21, 17))
    dr.line([(108, 306), (108, 348)], fill=C(24, 21, 17))

    fog(im, 172, 236, 40, (146, 160, 172), 7)
    mk = mask()
    md = ImageDraw.Draw(mk)
    for i in range(40):
        md.rectangle((0, H - 40 + i, W, H), fill=int(60 * i / 40))
    blend(im, mk, (7, 9, 13))
    vignette(im, 112)
    grain(im, 3, 9)
    return im


# ---------------- 4. 梦的层次 ----------------
def scene4():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    im_g[0] = im
    dr = ImageDraw.Draw(im)
    vgrad(dr, 0, 250, (8, 12, 19), (20, 30, 42))
    glow(im, 300, 250, 240, (22, 40, 56), 0.5)
    dr.line([(0, 250), (W, 250)], fill=C(84, 110, 128))
    vgrad(dr, 251, H, (14, 21, 30), (6, 9, 14))
    for i in range(24):
        x = (i * 167) % W
        yy = 254 + (i * 37) % 96
        dr.line([(x, yy), (x + 5 + i % 7, yy)], fill=C(38, 52, 64))

    # 停住的钟
    cx, cy, r = 302, 158, 86
    dr.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), fill=C(11, 16, 23))
    dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=C(23, 32, 43))
    dr.ellipse((cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3), outline=C(96, 122, 140), width=2)
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        w = 2 if i % 3 else 3
        dr.line([(cx + math.cos(a) * (r - 12), cy + math.sin(a) * (r - 12)),
                 (cx + math.cos(a) * (r - 5), cy + math.sin(a) * (r - 5))],
                fill=C(146, 170, 184), width=w)
    ah = math.radians((10 + 40 / 60) * 30 - 90)     # 22:40，正好是进梦那一刻
    am = math.radians(40 * 6 - 90)
    dr.line([(cx, cy), (cx + math.cos(ah) * 34, cy + math.sin(ah) * 34)], fill=C(208, 174, 112), width=4)
    dr.line([(cx, cy), (cx + math.cos(am) * 62, cy + math.sin(am) * 62)], fill=C(226, 196, 140), width=3)
    dr.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=C(230, 202, 150))
    glow(im, cx, cy, 108, (104, 122, 136), 0.10)

    # 一、二、三层梦的边：起伏的细线
    for idx, (yy, amp, bright) in enumerate(((250, 0, 0), (292, 3, 130), (330, 4, 96))):
        if idx == 0:
            continue
        pts = [(x, yy + math.sin(x * 0.018 + idx) * amp) for x in range(0, W, 4)]
        for i in range(len(pts) - 1):
            dr.line([pts[i], pts[i + 1]], fill=C(bright, int(bright * 1.18), int(bright * 1.32)))
        for x in range(0, W, 26):     # 线上挂着的碎光
            yy2 = yy + math.sin(x * 0.018 + idx) * amp
            dr.line([(x, yy2 + 2), (x, yy2 + 5)], fill=C(bright * 0.7, bright * 0.85, bright))

    # 你站在第一层上
    person(dr, 512, 250, 132, C(15, 20, 26), C(12, 16, 22), (176, 204, 222), True)
    mk = mask()
    md = ImageDraw.Draw(mk)
    md.polygon([(498, 252), (528, 252), (524, 300), (502, 300)], fill=64)
    blend(im, mk, (22, 32, 44))

    for (mx, my, mr) in ((150, 116, 2), (196, 154, 1), (238, 94, 1), (112, 190, 1),
                         (420, 128, 2), (566, 168, 1), (392, 210, 1)):
        dr.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=C(172, 196, 212))

    vignette(im, 126)
    grain(im, 3, 11)
    return im


# ---------------- 5. 村口地图（画成 640×236 的横条，给序章字幕卡让位） ----------------
def scene5():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, W, H), fill=C(38, 33, 26))
    rnd = random.Random(5)
    for _ in range(320):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        dr.line([(x, y), (x + rnd.randint(3, 22), y)], fill=C(46, 41, 32))
    for x in range(0, W, 32):
        dr.line([(x, 0), (x, H)], fill=C(50, 45, 35))
    for y in range(0, H, 32):
        dr.line([(0, y), (W, y)], fill=C(50, 45, 35))

    # 海
    dr.polygon([(0, 0), (150, 0), (172, H), (0, H)], fill=C(30, 39, 46))
    for i in range(16):
        yy = 2 + i * 15
        dr.line([(6 + (i % 4) * 4, yy), (126 + (i % 3) * 12, yy + 1)], fill=C(60, 82, 94))
        for k in range(20 + (i % 4) * 4, 120, 46):
            dr.arc((k, yy - 5, k + 12, yy + 5), 200, 340, fill=C(68, 90, 102))

    # 岬角 + 灯塔
    dr.polygon([(74, 150), (156, 130), (170, 178), (92, 194)], fill=C(56, 50, 39))
    dr.line([(74, 150), (156, 130)], fill=C(122, 110, 84), width=2)
    RED = C(178, 76, 58)
    lx, ly = 112, 132
    dr.ellipse((lx - 3, ly - 3, lx + 3, ly + 3), fill=RED)
    for i in range(8):
        a = math.pi * 2 * i / 8
        dr.line([(lx + math.cos(a) * 8, ly + math.sin(a) * 8),
                 (lx + math.cos(a) * 26, ly + math.sin(a) * 26)], fill=RED, width=2)
    dr.line([(150, 0), (172, H)], fill=C(96, 88, 68), width=2)

    # 路
    RW = C(78, 67, 49)
    dr.rectangle((172, 96, W, 134), fill=RW)
    dr.rectangle((292, 0, 332, H), fill=RW)
    for cx0, cy0, cx1, cy1 in ((172, 96, W, 96), (172, 134, W, 134), (292, 0, 292, H), (332, 0, 332, H)):
        dr.line([(cx0, cy0), (cx1, cy1)], fill=C(52, 45, 34), width=2)
    for xx in range(176, W, 14):
        dr.line([(xx, 106), (xx + 7, 106)], fill=C(64, 55, 40))
        dr.line([(xx, 124), (xx + 7, 124)], fill=C(64, 55, 40))

    INK = C(38, 31, 24)
    font = ImageFont.truetype(FONT, 13)
    font_s = ImageFont.truetype(FONT, 11)

    def house(x, y, w, h, label, mark=False):
        dr.rectangle((x + 3, y + 4, x + w + 3, y + h + 4), fill=C(30, 26, 20))
        dr.rectangle((x, y, x + w, y + h), fill=C(86, 74, 56))
        dr.polygon([(x - 6, y), (x + w + 6, y), (x + w // 2, y - 15)], fill=C(70, 60, 44))
        dr.polygon([(x - 6, y), (x + w + 6, y), (x + w // 2, y - 15)], outline=INK)
        dr.rectangle((x, y, x + w, y + h), outline=INK, width=2)
        dr.line([(x, y), (x + w, y)], fill=INK)
        for xx in range(x + 6, x + w - 4, 12):
            dr.line([(xx, y + 2), (xx, y + h - 4)], fill=C(70, 60, 46))
        dr.rectangle((x + w // 2 - 7, y + h - 13, x + w // 2 + 7, y + h), fill=INK)
        dr.rectangle((x + 8, y + 8, x + 16, y + 15), fill=C(118, 96, 60))
        dr.rectangle((x + 8, y + 8, x + 16, y + 15), outline=INK)
        dr.rectangle((x + w - 18, y - 20, x + w - 12, y - 14), fill=C(60, 52, 40))
        if label:
            dr.text((x + w // 2, y + h + 5), label, font=font, fill=C(224, 206, 168), anchor="ma")
        if mark:
            dr.ellipse((x + w - 10, y - 10, x + w + 6, y + 6), outline=RED, width=2)

    house(184, 26, 86, 48, "酒馆", True)
    house(342, 26, 94, 48, "杂货铺")
    house(184, 150, 88, 48, "值班室", True)
    house(342, 150, 86, 48, "凯拉家")

    dr.text((112, 96), "灯塔", font=font_s, fill=C(210, 176, 136), anchor="ma")

    # 栈桥
    dr.line([(34, 214), (128, 198)], fill=C(82, 70, 50), width=7)
    for x in range(40, 128, 12):
        dr.line([(x, 206 + (128 - x) * 0.06), (x, 222 + (128 - x) * 0.06)], fill=C(54, 46, 33), width=2)
    dr.text((34, 222), "栈桥", font=font_s, fill=C(192, 176, 142))

    # 指路
    dr.line([(272, 132), (258, 110)], fill=C(214, 174, 120), width=2)
    dr.polygon([(254, 104), (264, 108), (257, 115)], fill=C(214, 174, 120))
    dr.text((276, 128), "先看遗体", font=font_s, fill=C(234, 200, 148))

    # 罗盘
    cp = (586, 30)
    dr.ellipse((cp[0] - 20, cp[1] - 20, cp[0] + 20, cp[1] + 20), outline=C(126, 110, 82), width=2)
    dr.polygon([(cp[0], cp[1] - 15), (cp[0] + 5, cp[1] + 5), (cp[0], cp[1] + 1), (cp[0] - 5, cp[1] + 5)],
               fill=C(176, 156, 116))

    mk = mask()
    md = ImageDraw.Draw(mk)
    for i in range(40):
        md.rectangle((i, i, W - i, H - i), outline=int(76 * (1 - i / 40)))
    blend(im, mk, (18, 15, 11))
    grain(im, 4, 13)
    return im.crop((0, 0, W, 236))


if __name__ == "__main__":
    out = "assets/px2/fx"
    for name, fn in (("pro_1", scene1), ("pro_2", scene2), ("pro_3", scene3),
                     ("pro_4", scene4), ("pro_5", scene5)):
        fn().convert("RGB").save(f"{out}/{name}.png")
        print("wrote", name)
