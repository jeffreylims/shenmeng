"""v32 立绘重画：128×160 胸像，手调行宽表（不再用椭圆公式），光始终从左上。

和 v25 的差别，全在“人长什么样”：
- 头骨是行宽表，不是椭圆：颅顶压平、太阳穴内收、颧骨外扩、下颌有角、下巴有面。
- 五官按 3/4 微侧：视线中心偏左 2px，远侧（右）脸颊更宽更暗，耳朵一近一远。
- 头发是有体积的块，带发际线、鬓角、分缝；帽子压在头发上并给额头一道影。
- 脖子有斜方肌、喉结、下颌投影；肩膀到画框边缘，有领子、翻领、扣子、褶。
- 明暗固定三档（受光 / 本色 / 阴影）+ 右缘一道轮廓光，不用纯黑描边。
"""
import math
import os

from PIL import Image, ImageChops, ImageDraw

from hand_chars import SPECS, C, mix, dark, light

ROOT = os.path.join(os.path.dirname(__file__), "..")
PRH = os.path.join(ROOT, "assets/px2/portraits/hi")
PR = os.path.join(ROOT, "assets/px2/portraits")
PW, PH = 128, 160


def put(im, x, y, c):
    if 0 <= x < PW and 0 <= y < PH:
        im.putpixel((x, y), C(c) if isinstance(c, str) else c)


def rect(im, x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            put(im, x, y, c)


def span(table, y):
    """行宽表插值：table = [(y, half_width), ...] 递增。"""
    if y < table[0][0] or y > table[-1][0]:
        return 0.0
    for i in range(len(table) - 1):
        ya, wa = table[i]
        yb, wb = table[i + 1]
        if ya <= y <= yb:
            t = (y - ya) / max(1e-6, (yb - ya))
            return wa + (wb - wa) * t
    return 0.0


# 颅骨：顶平、太阳穴收、颧骨外、下颌角、下巴有面
HEAD_M = [(25, 11), (28, 20), (31, 25), (35, 27.5), (39, 28.8), (44, 29.2),
          (49, 29.2), (54, 28.8), (59, 28.2), (64, 27.4), (69, 26.4),
          (74, 25.2), (79, 23.6), (84, 21.6), (89, 19.0), (94, 15.6),
          (98, 13.0), (102, 7.0)]
HEAD_F = [(27, 10), (30, 17), (33, 22), (37, 24.5), (41, 25.8), (46, 26.2),
          (51, 26.2), (56, 25.6), (61, 24.8), (66, 23.8), (71, 22.6),
          (76, 21.2), (81, 19.4), (86, 17.0), (91, 13.4), (96, 8.4), (100, 3.2)]

# 肩：从脖子到画框，带斜方肌的弧度
SHOULDER = [(94, 24), (98, 34), (102, 41), (106, 46), (110, 50),
            (116, 54), (122, 57), (130, 60), (140, 63), (152, 65), (160, 67)]


def head_hw(sp, y):
    table = HEAD_F if sp.get("fw", 1.0) < 0.97 else HEAD_M
    w = span(table, y)
    if y > 70:                       # 下颌按 jaw 参数收一点
        w *= 1 - (sp.get("jaw", 0.42) - 0.4) * 0.35 * ((y - 70) / 30.0)
    return w


def poly(dr, pts, color):
    dr.polygon(pts, fill=C(color) if isinstance(color, str) else color)


def paint(sp, tense=False):
    """平涂三档 + 硬边阴影（不做逐行渐变）：脸是切出来的，不是渲染出来的。"""
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    coat, coat3 = sp["coat"], sp["coat3"]
    skin, hair, hair2 = sp["skin"], sp["hair"], sp["hair2"]
    shirt = sp["shirt"]
    hat, outer, beard = sp["hat"], sp["outer"], sp["beard"]
    bald = sp.get("bald", False)
    cx = 62
    fw = sp.get("fw", 1.0)
    EYE, NOSE, MOUTH = 61, 79, 91
    CHIN = 106

    def mask(pts):
        m = Image.new("L", (PW, PH), 0)
        ImageDraw.Draw(m).polygon(pts, fill=255)
        return m

    def shade(m, color, dx=0, dy=0):
        """只在 mask 与偏移 mask 的交集里上色 —— 硬边阴影带。"""
        mm = ImageChops.offset(m, dx, dy)
        inter = ImageChops.darker(m, mm) if (dx or dy) else m
        layer = Image.new("RGBA", (PW, PH), C(color) if isinstance(color, str) else color)
        im.paste(layer, (0, 0), inter)

    # ---------------- 背景 ----------------
    bg0, bg1 = ("#201d19", "#332e27") if not tense else ("#191b21", "#262931")
    for y in range(PH):
        for x in range(PW):
            u = ((x - 64) / 84.0) ** 2 + ((y - 56) / 112.0) ** 2
            put(im, x, y, mix(bg1, bg0, min(1.0, u * 0.9)))

    # ---------------- 长发（背后） ----------------
    if hat == "long":
        hp = [(cx - 34, 30), (cx + 34, 30), (cx + 32, 120), (cx + 26, 150),
              (cx - 26, 150), (cx - 32, 120)]
        poly(dr, hp, hair)
        m = mask(hp)
        shade(m, dark(hair, .22), 8)
        shade(m, light(hair, .10), -22)

    # ---------------- 肩 / 胸 ----------------
    SH = [(cx - 16, 96), (cx + 16, 96), (cx + 38, 101), (cx + 52, 110),
          (cx + 60, 122), (cx + 66, 160), (cx - 66, 160), (cx - 60, 122),
          (cx - 52, 110), (cx - 38, 101)]
    poly(dr, SH, coat)
    mS = mask(SH)
    shade(mS, light(coat, .16), 14)          # 左上受光
    shade(mS, dark(coat, .30), -26)          # 右侧压暗
    shade(mS, dark(coat, .16), -6)

    # 立领 + 肩缝
    poly(dr, [(cx - 17, 94), (cx + 17, 94), (cx + 15, 102), (cx - 15, 102)], coat3)
    mCl = mask([(cx - 17, 94), (cx + 17, 94), (cx + 15, 102), (cx - 15, 102)])
    shade(mCl, light(coat3, .18), 6)
    shade(mCl, dark(coat3, .28), -8)
    for sd in (-1, 1):
        for i in range(14):
            x = int(cx + sd * (18 + i * 1.2))
            y = int(100 + i * 0.3)
            put(im, x, y, dark(coat, .3))

    # 袖褶：两条硬线
    for sd in (-1, 1):
        for y in range(116, PH):
            t = (y - 116) / 44.0
            x = int(cx + sd * (42 + 18 * t))
            put(im, x, y, dark(coat, .34))
            put(im, x + sd, y, light(coat, .12))

    # ---------------- 脖子 ----------------
    NK = [(cx - 11, 96), (cx + 11, 96), (cx + 14, 122), (cx - 14, 122)]
    poly(dr, NK, skin)
    mN = mask(NK)
    shade(mN, dark(skin, .34), -7)
    shade(mN, light(skin, .08), 9)

    # ---------------- 衣服 ----------------
    if outer in ("tail", "wool", "vest", "oil"):
        poly(dr, [(cx - 19, 96), (cx - 6, 96), (cx - 24, 160), (cx - 54, 160)], coat3)
        poly(dr, [(cx + 19, 96), (cx + 6, 96), (cx + 24, 160), (cx + 54, 160)], coat3)
        mC = mask([(cx - 19, 96), (cx - 6, 96), (cx - 24, 160), (cx - 54, 160)])
        shade(mC, light(coat3, .12), 5)
        mC2 = mask([(cx + 19, 96), (cx + 6, 96), (cx + 24, 160), (cx + 54, 160)])
        shade(mC2, dark(coat3, .26), -5)
        V = [(cx - 8, 94), (cx + 8, 94), (cx + 7, 102), (cx, 118), (cx - 7, 102)]
        poly(dr, V, shirt)
        mV = mask(V)
        shade(mV, dark(shirt, .22), -6)
        poly(dr, [(cx - 8, 94), (cx + 8, 94), (cx + 8, 98), (cx - 8, 98)], dark(shirt, .32))
        if outer == "tail":
            poly(dr, [(cx - 7, 118), (cx - 1, 121), (cx - 7, 126)], "#93805c")
            poly(dr, [(cx + 7, 118), (cx + 1, 121), (cx + 7, 126)], "#93805c")
            put(im, cx, 121, dark("#4a3f2c", .3))
        if outer == "vest":
            for y in range(130, PH, 14):
                put(im, cx, y, dark("#2f2a20", .3))
                put(im, cx + 1, y, light(coat3, .3))
        if outer == "oil":
            poly(dr, [(cx - 19, 96), (cx + 19, 96), (cx + 21, 106), (cx - 21, 106)], dark(coat, .2))
            for x in range(cx - 21, cx + 22):
                put(im, x, 106, light(coat, .16))
    else:
        for sd in (-1, 1):
            poly(dr, [(cx + sd * 8, 96), (cx + sd * 14, 96), (cx + sd * 20, 160), (cx + sd * 12, 160)], shirt)
        poly(dr, [(cx - 17, 122), (cx + 17, 122), (cx + 22, 160), (cx - 22, 160)], mix(shirt, "#c3b696", .45))
        mB = mask([(cx - 17, 122), (cx + 17, 122), (cx + 22, 160), (cx - 22, 160)])
        shade(mB, light(shirt, .12), 8)
        shade(mB, dark(shirt, .18), -12)
        if outer == "shawl":
            for sd in (-1, 1):
                poly(dr, [(cx + sd * 19, 98), (cx + sd * 28, 100), (cx + sd * 46, 160), (cx + sd * 27, 160)], mix(coat3, coat, .5))

    # ---------------- 脸 ----------------
    def S(pts):
        return [(cx + (x - cx) * fw, y) for x, y in pts]

    FACE = S([(cx, 26), (cx + 14, 27), (cx + 23, 33), (cx + 28, 44), (cx + 30, 56),
              (cx + 29, 68), (cx + 26, 78), (cx + 22, 86), (cx + 15, 96),
              (cx + 8, 103), (cx + 4, 106), (cx - 4, 106), (cx - 8, 103),
              (cx - 15, 96), (cx - 22, 86), (cx - 26, 78), (cx - 29, 68),
              (cx - 30, 56), (cx - 28, 44), (cx - 23, 33), (cx - 14, 27)])
    poly(dr, FACE, skin)
    mF = mask(FACE)
    shade(mF, light(skin, .10), 22)          # 左侧受光带
    shade(mF, dark(skin, .13), -17)          # 右侧暗带（贴边，不切脸）
    shade(mF, dark(skin, .07), -8)
    # 下颌底再压一层
    mJ = mask([(cx - 22, 86), (cx + 22, 86), (cx + 14, 97), (cx + 6, 105), (cx - 6, 105), (cx - 14, 97)])
    shade(mJ, mix(skin, "#7a4a2e", .26))
    mNk = mask([(cx - 18, 100), (cx + 18, 100), (cx + 16, 112), (cx - 16, 112)])
    shade(mNk, dark(skin, .30))
    # 太阳穴暗
    for sd in (-1, 1):
        poly(dr, [(cx + sd * 24, 36), (cx + sd * 30, 50), (cx + sd * 27, 62), (cx + sd * 21, 50)], mix(skin, "#8a5636", .18))

    # ---------------- 耳 ----------------
    for sd in (-1, 1):
        ex = cx + sd * 27
        poly(dr, [(ex - 3, 56), (ex + sd * 3, 58), (ex + sd * 3, 76), (ex - 3, 79)], skin)
        for y in range(58, 79):
            for x in range(ex - 4, ex + 5):
                if im.getpixel((x, y))[:3] == C(skin)[:3]:
                    put(im, x, y, dark(skin, .18))
        put(im, ex + sd, 66, dark(skin, .48))
        put(im, ex + sd, 72, dark(skin, .42))

    # ---------------- 眼 ----------------
    for sd in (-1, 1):
        ex = cx + sd * 12 + 1
        x0, x1 = ex - 5, ex + 5
        # 眼窝
        poly(dr, [(x0 - 1, EYE - 4), (x1 + 1, EYE - 4), (x1, EYE + 4), (x0, EYE + 4)], mix(skin, "#8a5636", .14))
        for y in range(EYE - 2, EYE + 3):                 # 眼白
            for x in range(x0, x1 + 1):
                put(im, x, y, "#f6efdd" if y < EYE + 2 else "#e2d6bf")
        for x in range(x0, x1 + 1):                       # 上睫一行
            put(im, x, EYE - 3, "#1d1510")
        for y in (EYE - 1, EYE):                          # 虹膜两行
            for x in range(ex - 2, ex + 2):
                put(im, x, y, "#6a4d30")
        put(im, ex - 1, EYE - 1, "#141010")
        put(im, ex - 1, EYE, "#141010")
        put(im, ex + 1, EYE, "#3c2c1c")
        put(im, ex - 2, EYE - 1, "#fffbe9")               # 高光
        for x in range(x0, x1 + 1):                       # 下睑
            put(im, x, EYE + 3, dark(skin, .26))
        put(im, x0 - 1, EYE - 2, dark(skin, .48))
        put(im, x1 + 1, EYE - 2, dark(skin, .44))
        # 眉
        for i in range(14):
            t = i / 13.0
            xx = ex - 7 + i
            yy = EYE - 8 - int(2.0 * math.sin(t * math.pi))
            put(im, xx, yy, hair)
            if 0.12 < t < 0.9:
                put(im, xx, yy + 1, mix(hair, skin, .35))

    # ---------------- 鼻 ----------------
    for y in range(EYE + 3, NOSE - 1):
        put(im, cx + 3, y, mix(skin, "#7a4527", .42))
        put(im, cx + 4, y, mix(skin, "#8a5636", .26))
    for y in range(EYE + 4, NOSE - 2):
        put(im, cx - 2, y, light(skin, .16))     # 鼻梁受光
    for x in range(cx - 3, cx + 5):
        put(im, x, NOSE, mix(skin, "#5d3320", .62))
    put(im, cx - 4, NOSE, mix(skin, "#4a2716", .6))
    put(im, cx + 5, NOSE, mix(skin, "#4a2716", .6))
    put(im, cx - 3, NOSE + 1, mix(skin, "#4a2716", .45))
    put(im, cx + 4, NOSE + 1, mix(skin, "#4a2716", .45))
    for x in range(cx - 1, cx + 3):
        put(im, x, NOSE - 1, light(skin, .24))

    # ---------------- 嘴 ----------------
    mw = int(sp.get("mouth", 9)) // 2
    for i in range(mw * 2 + 1):
        x = cx - mw + i
        t = abs(i - mw) / max(1, mw)
        y = MOUTH - (1 if t > 0.85 else 0)
        put(im, x, y, mix(skin, "#6b3527", .72))
    for x in range(cx - mw + 1, cx + mw):
        put(im, x, MOUTH - 1, mix(skin, "#8f4a3a", .42))
    for x in range(cx - mw + 1, cx + mw):
        put(im, x, MOUTH + 1, mix(skin, "#d59d80", .5))
    put(im, cx - 1, MOUTH + 1, mix(skin, "#e8b79c", .4))
    put(im, cx - mw - 1, MOUTH - 1, dark(skin, .46))
    put(im, cx + mw + 1, MOUTH - 1, dark(skin, .44))

    # ---------------- 胡须 ----------------
    if beard == "mustache":
        for y in range(MOUTH - 3, MOUTH - 1):
            hw = 9 if y == MOUTH - 3 else 7
            for x in range(cx - hw, cx + hw + 1):
                put(im, x, y, mix(hair, skin, .25) if (x * 3 + y) % 5 else hair)
    elif beard == "full":
        BP = [(cx - 23, 76), (cx - 26, 84), (cx - 23, 94), (cx - 16, 102),
              (cx - 8, 106), (cx, 108), (cx + 8, 106), (cx + 16, 102),
              (cx + 23, 94), (cx + 26, 84), (cx + 23, 76),
              (cx + 13, 84), (cx, 87), (cx - 13, 84)]
        poly(dr, BP, hair)
        mBe = mask(BP)
        shade(mBe, light(hair, .16), 10)
        shade(mBe, dark(hair, .3), -12)
        for x in range(cx - 9, cx + 10):        # 髭
            for y in range(MOUTH - 4, MOUTH - 1):
                put(im, x, y, hair)
        for x in range(cx - 4, cx + 5):         # 嘴留出来
            put(im, x, MOUTH, mix(skin, "#6b3527", .72))
    elif beard == "stubble":
        for y in range(MOUTH - 4, CHIN - 2):
            for x in range(cx - 21, cx + 22):
                px = im.getpixel((x, y))[:3]
                if px in (C(skin)[:3], C(light(skin, .13))[:3], C(dark(skin, .22))[:3], C(dark(skin, .12))[:3]):
                    if (x * 5 + y * 3) % 4 == 0:
                        put(im, x, y, mix(skin, hair, .35))

    # ---------------- 头发 ----------------
    def fringe_y(x):
        u = min(1.0, abs(x - cx) / 32.0)
        base = 40 + 22 * (u ** 1.6)
        jag = ((x * 7) % 5 - 2) * 0.9           # 一像素级碎发
        return int(base + jag)

    if not bald and hat not in ("bun",):
        top = 23
        for x in range(cx - 33, cx + 34):
            y0 = top + int(8 * (abs(x - cx) / 33.0) ** 2)
            for y in range(y0, fringe_y(x)):
                put(im, x, y, hair)
        HP = [(cx - 33, 60), (cx - 32, 40), (cx - 26, 28), (cx - 14, 22),
              (cx, 21), (cx + 14, 22), (cx + 26, 28), (cx + 32, 40), (cx + 33, 60),
              (cx + 30, 64), (cx - 30, 64)]
        mH = mask(HP)
        # 只保留发际线以上
        fr = Image.new("L", (PW, PH), 0)
        frd = ImageDraw.Draw(fr)
        frd.polygon([(cx - 34, 10), (cx + 34, 10)] + [(x, fringe_y(x)) for x in range(cx + 34, cx - 35, -2)], fill=255)
        mH = ImageChops.darker(mH, fr)
        layer = Image.new("RGBA", (PW, PH), C(hair))
        im.paste(layer, (0, 0), mH)
        shade(mH, light(hair, .22), 10)
        shade(mH, dark(hair, .34), -12)
        for sd in (-1, 1):
            for y in range(50, 80):
                for i in range(2):
                    put(im, cx + sd * (31 - i), y, dark(hair, .18 + i * .1))
    else:
        for sd in (-1, 1):
            for y in range(42, 80):
                for i in range(4):
                    put(im, cx + sd * (31 - i), y, dark(hair, .12 + i * .09))
        for y in range(28, 44):
            for x in range(cx - 16, cx + 2):
                if (x + y) % 5 == 0:
                    put(im, x, y, light(skin, .16))

    # ---------------- 帽子 ----------------
    if hat == "top":
        BR = [(cx - 37, 33), (cx + 37, 33), (cx + 36, 40), (cx - 36, 40)]
        poly(dr, BR, "#191715")
        mBr = mask(BR)
        shade(mBr, light("#191715", .22), 8)
        CR = [(cx - 22, 2), (cx + 22, 2), (cx + 25, 32), (cx - 25, 32)]
        poly(dr, CR, "#1e1b19")
        mCr = mask(CR)
        shade(mCr, light("#1e1b19", .24), 8)
        shade(mCr, dark("#1e1b19", .3), -10)
        poly(dr, [(cx - 25, 27), (cx + 25, 27), (cx + 25, 32), (cx - 25, 32)], "#3a352f")
        mSh1 = ImageChops.darker(mF, mask([(cx - 40, 30), (cx + 40, 30), (cx + 30, 46), (cx - 30, 46)]))
        shade(mSh1, mix(dark(skin, .58), "#17140f", .55))
        mSh2 = ImageChops.darker(mF, mask([(cx - 36, 30), (cx + 36, 30), (cx + 28, 52), (cx - 28, 52)]))
        shade(mSh2, mix(dark(skin, .34), "#17140f", .22))
    elif hat == "cap":
        CP = [(cx - 21, 26), (cx + 21, 26), (cx + 26, 40), (cx - 26, 40)]
        poly(dr, CP, coat3)
        mCp = mask(CP)
        shade(mCp, light(coat3, .2), 8)
        shade(mCp, dark(coat3, .32), -10)
        poly(dr, [(cx - 30, 40), (cx + 22, 40), (cx + 24, 46), (cx - 32, 46)], dark(coat3, .2))
        poly(dr, [(cx - 26, 46), (cx + 21, 46), (cx + 19, 49), (cx - 24, 49)], mix(dark(skin, .36), coat3, .35))
    elif hat == "bun":
        for x in range(cx - 33, cx + 34):
            y0 = 22 + int(8 * (abs(x - cx) / 33.0) ** 2)
            y1 = int(38 + 12 * (min(1.0, abs(x - cx) / 32.0) ** 1.5))
            for y in range(y0, y1):
                put(im, x, y, hair)
        HP2 = [(cx - 33, 52), (cx - 32, 38), (cx - 26, 27), (cx - 13, 22),
               (cx, 21), (cx + 13, 22), (cx + 26, 27), (cx + 32, 38), (cx + 33, 52),
               (cx + 28, 56), (cx - 28, 56)]
        mB2 = mask(HP2)
        shade(mB2, light(hair, .18), 10)
        shade(mB2, dark(hair, .32), -12)
        for x in range(cx - 28, cx + 29):
            put(im, x, 21, light(hair, .16))
        poly(dr, [(cx + 23, 30), (cx + 37, 31), (cx + 39, 46), (cx + 23, 49)], hair)
        for x in range(cx + 24, cx + 39):
            for y in range(31, 49):
                if im.getpixel((x, y))[:3] == C(hair)[:3]:
                    put(im, x, y, light(hair, .12) if x < cx + 30 else dark(hair, .3))
        for x in range(cx - 18, cx + 14):
            put(im, x, 30, dark(hair, .26))

    # ---------------- 打光：左下角一盏灯，右上半张脸沉下去 ----------------
    lx, ly = 30.0, 132.0
    for y in range(PH):
        for x in range(PW):
            px = im.getpixel((x, y))
            if px[3] == 0:
                continue
            d = math.hypot((x - lx) / 96.0, (y - ly) / 108.0)
            lit = max(0.0, 1.0 - d * 0.92)
            f = 0.46 + 0.92 * lit
            r, g, b = px[0], px[1], px[2]
            r = int(min(255, r * f * 1.06 + 16 * lit))
            g = int(min(255, g * f * 0.99 + 10 * lit))
            b = int(min(255, b * f * 0.90 + 2 * lit))
            if px[3] < 255:      # 边缘像素保持原来的柔和过渡
                im.putpixel((x, y), (r, g, b, px[3]))
            else:
                im.putpixel((x, y), (r, g, b, 255))

    return im


def main():
    for name, sp in SPECS.items():
        for tense in (False, True):
            p = paint(sp, tense)
            big = p.resize((PW * 4, PH * 4), Image.NEAREST)
            thumb = p.crop((0, 0, PW, PW)).resize((64, 64), Image.NEAREST)
            suffix = "_tense" if tense else ""
            big.save(os.path.join(PRH, name + suffix + ".png"))
            thumb.save(os.path.join(PR + name + suffix + ".png"))
        print("portrait:", name)


if __name__ == "__main__":
    main()
