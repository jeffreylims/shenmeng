"""v24 第二批：家具 39 件 + 现场证物 23 件 手绘像素重制。

语言：
- 光从左上；家具一定画出「台面/顶面」的厚度与高光，立面压暗，侧边再暗一档；
- 木料有顺纹长线 + 节疤 + 风化色差；金属有高光带 + 暗部 + 少量锈；
- 每件底部贴脚投影（中心实、外缘散），家具不浮空；
- 柜类必须有门/抽屉分缝、把手、铰链；椅子/凳子有腿与横撑。
尺寸沿用既有 PNG，避免改动房间摆位。
"""
import math
import os
import random

from PIL import Image

from artkit import C, P, soft_shadow


def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.load()[x, y] = C(c) if isinstance(c, str) else (tuple(c) if len(c) == 4 else tuple(c[:3]) + (255,))


def vline(im, x, y0, y1, c):
    for y in range(y0, y1):
        put(im, x, y, c)


def hline(im, y, x0, x1, c):
    for x in range(x0, x1):
        put(im, x, y, c)


def blob(im, cx, cy, r, c):
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r + 1:
                put(im, cx + x, cy + y, c)


def mix(a, b, t):
    ca, cb = C(a), C(b)
    return tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3)) + (255,)


def shade(h, amt):
    c = C(h)
    return mix(c, (0, 0, 0, 255) if amt < 0 else (255, 250, 235, 255), abs(amt))

ROOT = os.path.join(os.path.dirname(__file__), "..")
PD = os.path.join(ROOT, "assets/px2/props")
OD = os.path.join(ROOT, "assets/px2/obj")

# 木（室内暖木，低饱和）
W = ["#3a2617", "#4a3220", "#5a3d27", "#6b4a2e", "#7d5a38", "#8d6843"]
W_HI = "#9c7a52"
W_TOP = "#9d7649"
W_DARK = "#33220f"
W_LINE = "#42301d"

# 金属
M = ["#262520", "#33322c", "#42403a", "#53504a"]
M_HI = "#7d7a6d"
M_DARK = "#1b1a16"
RUST = ["#7a4a2c", "#8c5734", "#5e3820"]

ST = ["#3e3d38", "#494841", "#55534b", "#615f56", "#6d6b60"]
ST_HI = "#7c7a6e"

CLOTH = ["#4b4038", "#584c42", "#665848", "#736453"]
CLOTH_HI = "#84735e"
SHEET = ["#8a8578", "#969080", "#a29b8b", "#ae a79"[:7]] if False else ["#8a8578", "#969080", "#a29b8b"]

GLASS = "#6e8b96"
GLASS_HI = "#b9d4dc"
WARM = "#e8b878"
WARM_HI = "#ffd9a0"


def canvas(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def rect(im, x0, y0, x1, y1, col):
    px = im.load()
    c = C(col) if isinstance(col, str) else col
    for y in range(max(0, y0), min(im.height, y1)):
        for x in range(max(0, x0), min(im.width, x1)):
            px[x, y] = c


def box(im, x0, y0, x1, y1, base, top=None, left=None, right=None, bottom=None):
    rect(im, x0, y0, x1, y1, base)
    if top: hline(im, y0, x0, x1, C(top))
    if left: vline(im, x0, y0, y1, C(left))
    if right: vline(im, x1 - 1, y0, y1, C(right))
    if bottom: hline(im, y1 - 1, x0, x1, C(bottom))


def grain(im, x0, y0, x1, y1, r, n=6, along="x"):
    """顺纹长线：沿板长方向走，颜色在 wood 中段抖，避免机械横条。"""
    for _ in range(n):
        if along == "x":
            y = r.randint(y0, max(y0, y1 - 1))
            x = r.randint(x0, max(x0, x1 - 4))
            ln = r.randint(4, max(5, (x1 - x0) // 2))
            hline(im, y, x, min(x1, x + ln), C(r.choice([W[2], W[3], W[4] if r.random() < 0.25 else W_LINE])))
        else:
            x = r.randint(x0, max(x0, x1 - 1))
            y = r.randint(y0, max(y0, y1 - 4))
            ln = r.randint(4, max(5, (y1 - y0) // 2))
            vline(im, x, y, min(y1, y + ln), C(r.choice([W[2], W[3], W_LINE])))


def knot(im, x, y, r):
    blob(im, x, y, 2, C(W_DARK))
    put(im, x, y, C(W[1]))
    put(im, x + 1, y, C(W[2]))
    if r.random() < 0.5:
        put(im, x, y + 1, C(W[3]))


def feet_shadow(im, x0, x1, y, alpha=95):
    """贴脚投影：只落在物体外侧的透明区，带 alpha，不做成黑块。"""
    px = im.load()
    cx, rx, ry = (x0 + x1) // 2, max(5, (x1 - x0) // 2), 3
    for yy in range(-ry, ry + 1):
        for xx in range(-rx, rx + 1):
            d = (xx * xx) / (rx * rx + 0.01) + (yy * yy) / (ry * ry + 0.01)
            if d > 1.0:
                continue
            X, Y = cx + xx, y + yy
            if not (0 <= X < im.width and 0 <= Y < im.height):
                continue
            if px[X, Y][3] != 0:
                continue
            a = int(alpha * (1 - d) ** 0.6)
            px[X, Y] = (16, 12, 9, a)


def leg(im, x, y, w, h, col=None):
    """短粗腿：左亮右暗，底部压一档。"""
    col = col or W[3]
    box(im, x, y, x + w, y + h, col, left=W[5], right=W[1], bottom=W_DARK)


def metal_band(im, x0, x1, y0, y1, col=M[2]):
    rect(im, x0, y0, x1, y1, col)
    hline(im, y0, x0, x1, C(M_HI))
    hline(im, y1 - 1, x0, x1, C(M_DARK))


def handle(im, x, y, w=6):
    """把手：亮边 + 暗影一根。"""
    box(im, x, y, x + w, y + 3, M[3], top=M_HI, bottom=M_DARK)
    hline(im, y + 4, x + 1, x + w - 1, C(M_DARK))


def hinge(im, x, y, h=4):
    rect(im, x, y, x + 3, y + h, M[2])
    vline(im, x, y, y + h, C(M_HI))
    vline(im, x + 2, y, y + h, C(M_DARK))


# ================= 家具 =================

def table():
    im = canvas(64, 48)
    r = random.Random(3)
    feet_shadow(im, 6, 58, 45)
    # 台面：顶面受光，前沿一片深色厚度
    box(im, 2, 2, 62, 13, W_TOP, top=W_HI, left=W[5], right=W[1], bottom=W[2])
    grain(im, 4, 4, 60, 12, r, 3)
    box(im, 4, 13, 60, 17, W[3], top=W[4], bottom=W[1])      # 台面厚度
    box(im, 6, 17, 58, 22, W[2], top=W[3], bottom=W_DARK)     # 围板
    grain(im, 8, 18, 56, 21, r, 2)
    knot(im, 48, 19, r)
    leg(im, 6, 22, 7, 24)     # 四条短粗腿
    leg(im, 51, 22, 7, 24)
    box(im, 13, 34, 51, 37, W[2], top=W[3], bottom=W_DARK)    # 横撑
    return im


def desk():
    im = canvas(96, 52)
    r = random.Random(9)
    feet_shadow(im, 6, 90, 49)
    box(im, 2, 3, 94, 15, W_TOP, top=W_HI, left=W[5], bottom=W[2])
    grain(im, 5, 5, 92, 14, r, 4)
    box(im, 4, 15, 92, 20, W[3], top=W[4], bottom=W[1])
    # 左侧三抽，右侧单门（膝盖位）
    box(im, 6, 20, 46, 48, W[2], left=W[3], right=W[1], bottom=W_DARK)
    for i in range(3):
        y = 22 + i * 9
        box(im, 8, y, 44, y + 8, W[3], top=W[5], bottom=W_DARK)
        hline(im, y + 1, 10, 42, C(W[4]))
        handle(im, 22, y + 3, 8)
    box(im, 52, 20, 88, 48, W[2], left=W[3], right=W[1], bottom=W_DARK)
    hinge(im, 53, 24)
    hinge(im, 53, 40)
    leg(im, 88, 22, 6, 26)
    leg(im, 2, 22, 5, 26)
    return im


def counter():
    im = canvas(160, 56)
    r = random.Random(11)
    feet_shadow(im, 6, 154, 52)
    box(im, 0, 2, 160, 15, W_TOP, top=W_HI, left=W[5], bottom=W[2])
    grain(im, 3, 4, 158, 14, r, 6)
    box(im, 2, 15, 158, 21, W[3], top=W[4], bottom=W[1])     # 台面厚板
    # 立面分三段板
    for i, x in enumerate((2, 55, 108)):
        box(im, x, 21, x + 51, 50, W[2], top=W[3], right=W[1])
        box(im, x + 4, 25, x + 47, 46, W[3], top=W[5], left=W[4], right=W[1], bottom=W_DARK)
        grain(im, x + 6, 27, x + 45, 45, r, 2)
        hinge(im, x + 6, 28)
    box(im, 2, 50, 158, 53, W_DARK)                          # 踢脚
    knot(im, 120, 30, r)
    return im


def cabinet():
    im = canvas(64, 92)
    r = random.Random(21)
    feet_shadow(im, 5, 59, 90)
    box(im, 3, 2, 61, 87, W[3], top=W_HI, left=W[5], right=W[1], bottom=W_DARK)
    grain(im, 6, 4, 58, 12, r, 3)
    # 顶冠线
    box(im, 1, 2, 63, 7, W_TOP, top=W_HI, bottom=W[2])
    # 两扇门
    for x in (6, 33):
        box(im, x, 10, x + 25, 84, W[2], top=W[4], left=W[3], right=W[1])
        box(im, x + 3, 14, x + 22, 80, W[4], top=W_HI, left=W[5], right=W[1], bottom=W[2])
        box(im, x + 6, 18, x + 19, 76, W[3], top=W[4], bottom=W_DARK)   # 门板内凹
        grain(im, x + 7, 20, x + 18, 74, r, 3, "y")
    hinge(im, 7, 12); hinge(im, 7, 74)
    hinge(im, 34, 12); hinge(im, 34, 74)
    handle(im, 24, 44, 5); handle(im, 34, 44, 5)
    box(im, 5, 85, 59, 88, W_DARK)
    leg(im, 6, 87, 7, 5); leg(im, 51, 87, 7, 5)
    return im


def wardrobe():
    im = canvas(64, 96)
    r = random.Random(23)
    feet_shadow(im, 4, 60, 94)
    box(im, 3, 1, 61, 92, W[3], top=W_HI, left=W[5], right=W[1], bottom=W_DARK)
    box(im, 0, 1, 64, 8, W_TOP, top=W_HI, bottom=W[2])        # 檐口
    box(im, 2, 8, 62, 12, W[2], top=W[3], bottom=W[1])
    for x in (6, 33):
        box(im, x, 12, x + 25, 88, W[2], top=W[4], left=W[3], right=W[1])
        box(im, x + 3, 16, x + 22, 84, W[4], top=W_HI, left=W[5], right=W[1], bottom=W[2])
        box(im, x + 7, 20, x + 18, 56, W[3], top=W[4], bottom=W_DARK)    # 上半镜位
        box(im, x + 7, 60, x + 18, 80, W[3], top=W[4], bottom=W_DARK)
        grain(im, x + 8, 22, x + 17, 79, r, 2, "y")
    hinge(im, 7, 16); hinge(im, 7, 78)
    hinge(im, 34, 16); hinge(im, 34, 78)
    handle(im, 24, 48, 5); handle(im, 34, 48, 5)
    box(im, 5, 88, 59, 92, W_DARK)
    return im


def shelf():
    im = canvas(96, 76)
    r = random.Random(25)
    feet_shadow(im, 6, 90, 73)
    box(im, 3, 2, 93, 73, W[2], top=W_HI, left=W[4], right=W[1], bottom=W_DARK)
    # 背板木纹
    box(im, 6, 6, 90, 70, W[3], top=W[4], bottom=W_DARK)
    for y in (6, 70):
        pass
    grain(im, 8, 8, 88, 68, r, 4, "y")
    for y in (28, 50, 70):
        box(im, 5, y, 91, y + 4, W_TOP, top=W_HI, bottom=W_DARK)
        hline(im, y + 5, 6, 90, C("#1c1209"))     # 层板下阴影
    # 摆件：书、罐、卷轴
    box(im, 10, 15, 18, 28, "#5a3038", top="#7a4448", right="#41222a")
    box(im, 19, 18, 25, 28, "#3b4a52", top="#54646c", right="#2b363d")
    box(im, 26, 16, 30, 28, "#6b5a3c", top="#8a7350", right="#4d4029")
    blob(im, 40, 22, 5, C("#8c7a58")); hline(im, 18, 36, 44, C("#a08c62")); blob(im, 40, 18, 3, C("#a08c62"))
    box(im, 52, 20, 84, 28, "#4a4238", top="#5f5546", bottom="#332c24")
    box(im, 10, 40, 16, 50, "#3b4a52", top="#54646c"); box(im, 17, 42, 22, 50, "#5a3038", top="#7a4448")
    box(im, 30, 36, 60, 50, "#6b5a3c", top="#8a7350", left="#7d6844", right="#4d4029")  # 木箱
    grain(im, 32, 40, 58, 48, r, 2)
    box(im, 66, 40, 88, 50, "#5f5546", top="#736655", bottom="#41372c")
    return im


def bed():
    im = canvas(64, 92)
    r = random.Random(31)
    feet_shadow(im, 2, 62, 90)
    for x in (3, 57):                                        # 两根床柱
        box(im, x, 6, x + 4, 90, W[2], left=W[4], right=W[1], bottom=W_DARK)
        box(im, x - 1, 5, x + 5, 8, W_TOP, top=W_HI, bottom=W[2])
    box(im, 5, 2, 59, 15, W_TOP, top=W_HI, left=W[5], right=W[1], bottom=W[2])   # 床头板
    grain(im, 8, 4, 56, 13, r, 3)
    hline(im, 10, 8, 56, C(W[2]))
    box(im, 7, 15, 57, 76, "#4a4238", top="#5a5142")         # 褥底
    box(im, 9, 17, 55, 74, SHEET[1], top=SHEET[2], left=SHEET[0], right="#78725f", bottom="#6a6455")
    # 枕头：上面亮，侧边压暗，一道压痕
    box(im, 11, 18, 53, 30, "#bdb6a3", top="#d2cbb8", left="#aaa390", right="#8a8376", bottom="#7c7567")
    hline(im, 29, 13, 51, C("#8f8879"))
    vline(im, 32, 19, 29, C("#cfc8b5"))
    # 被子：盖住下三分之二，三道褶 + 折回的被头
    box(im, 9, 32, 55, 74, "#6f4a44", top="#8a5f55", left="#7d554d", right="#552f2c", bottom="#482726")
    box(im, 9, 32, 55, 38, "#a07164", top="#b58577")          # 被头折回
    for y in (46, 58, 70):
        hline(im, y, 10, 54, C("#482726"))
        hline(im, y + 1, 12, 52, C("#8f6357"))
    for x in (18, 30, 42):
        vline(im, x, 39, 73, C("#5c3733"))
        vline(im, x + 1, 41, 72, C("#8a5f55"))
    vline(im, 31, 40, 73, C("#5c3733"))
    box(im, 7, 76, 57, 88, W[3], top=W_HI, left=W[4], right=W[1], bottom=W_DARK)   # 床尾板
    grain(im, 10, 78, 54, 87, r, 2)
    return im


def chair():
    im = canvas(32, 46)
    r = random.Random(35)
    feet_shadow(im, 4, 28, 43)
    box(im, 6, 2, 26, 6, W_TOP, top=W_HI, bottom=W[2])      # 靠背顶
    for x in (7, 13, 19, 23):
        box(im, x, 4, x + 4, 26, W[3], left=W[5], right=W[1])   # 背板竖条
    box(im, 5, 24, 27, 28, W_TOP, top=W_HI, bottom=W[2])     # 座面
    box(im, 6, 28, 26, 31, W[2], top=W[3], bottom=W_DARK)
    leg(im, 5, 31, 5, 13); leg(im, 22, 31, 5, 13)
    box(im, 9, 36, 23, 38, W[2], top=W[3], bottom=W_DARK)   # 横撑
    return im


def stool():
    im = canvas(32, 32)
    feet_shadow(im, 5, 27, 30)
    box(im, 5, 6, 27, 12, W_TOP, top=W_HI, bottom=W[2])
    box(im, 6, 12, 26, 15, W[2], top=W[3], bottom=W_DARK)
    leg(im, 6, 15, 5, 15); leg(im, 21, 15, 5, 15)
    box(im, 9, 24, 23, 26, W[2], top=W[3], bottom=W_DARK)
    return im


def crate():
    im = canvas(32, 32)
    r = random.Random(41)
    feet_shadow(im, 3, 29, 30)
    box(im, 2, 3, 30, 29, W[3], top=W_HI, left=W[4], right=W[1], bottom=W_DARK)
    for y in (5, 11, 17, 23, 28):
        hline(im, y, 3, 29, C(W[1]))
        hline(im, y + 1, 4, 28, C(W_LINE))
    grain(im, 4, 6, 28, 27, r, 3)
    hline(im, 3, 10, 22, C("#6a563a"))     # 印字板
    return im


def cratebig():
    im = canvas(64, 58)
    r = random.Random(43)
    feet_shadow(im, 3, 61, 56)
    box(im, 1, 2, 63, 55, W[3], top=W_HI, left=W[4], right=W[1], bottom=W_DARK)
    for y in (4, 12, 20, 28, 36, 44, 53):
        hline(im, y, 2, 62, C(W[1]))
        hline(im, y + 1, 3, 61, C(W_LINE))
    grain(im, 4, 5, 60, 52, r, 5)
    metal_band(im, 1, 63, 16, 19, M[1])    # 铁箍
    metal_band(im, 1, 63, 38, 41, M[1])
    box(im, 20, 22, 44, 34, "#7d5f3c", top="#9a7750", bottom="#5b432a")
    return im


def barrel():
    im = canvas(32, 40)
    r = random.Random(51)
    feet_shadow(im, 3, 29, 38)
    px = im.load()
    half_of = lambda y: 13 - int(1.5 * ((y - 21) / 17.0) ** 2)
    for y in range(4, 37):
        half = half_of(y)
        x0, x1 = 16 - half, 16 + half
        for x in range(x0, x1):
            k = (x - x0) / max(1, (2 * half))
            col = C(W[2] if k < 0.15 else W[4] if k > 0.86 else W[3])
            px[x, y] = col
    for x in range(-12, 12, 5):                               # 桶条竖缝，跟着弧走
        for y in range(4, 37):
            half = half_of(y)
            if abs(x) < half - 1:
                px[16 + x, y] = C(W[1])
                if abs(x) < half - 2:
                    px[16 + x + 1, y] = C(W[4])
    for y in (9, 30):                                         # 两道铁箍
        half = half_of(y)
        for x in range(16 - half, 16 + half):
            px[x, y] = C(M[2]); px[x, y + 1] = C(M_HI); px[x, y + 2] = C(M_DARK)
    # 桶盖：椭圆面，上沿受光、下沿压暗
    for y in range(1, 8):
        for x in range(2, 30):
            if ((x - 16) / 13.5) ** 2 + ((y - 4) / 3.2) ** 2 <= 1:
                px[x, y] = C(W[5] if y < 4 else W[4])
    for x in range(3, 29):
        if ((x - 16) / 13.5) ** 2 <= 1:
            px[x, 1] = C(W_HI)
    for x in range(6, 27, 4):
        px[x, 3] = C(W[5])
    return im


def drum():
    im = canvas(32, 40)
    r = random.Random(55)
    feet_shadow(im, 4, 28, 38)
    box(im, 4, 3, 28, 36, M[2], top=M_HI, left=M[3], right=M[1], bottom=M_DARK)
    for y in (10, 16, 30):
        metal_band(im, 4, 28, y, y + 3, M[3])
    vline(im, 8, 4, 35, C(M_HI))            # 金属竖高光
    vline(im, 24, 4, 35, C(M_DARK))
    for _ in range(5):                     # 锈斑
        x, y = r.randrange(8, 24), r.randrange(8, 32)
        put(im, x, y, C(r.choice(RUST)))
        put(im, x + 1, y, C(RUST[2]))
    blob(im, 22, 14, 2, C(M[3]))            # 桶口
    put(im, 22, 13, C(M_HI))
    return im


def machine():
    im = canvas(128, 96)
    r = random.Random(61)
    feet_shadow(im, 8, 120, 93)
    box(im, 6, 10, 122, 90, M[2], top=M[3], left=M[3], right=M[1], bottom=M_DARK)
    box(im, 8, 12, 120, 86, "#3b3a34", top=M_HI)
    # 锅炉圆柱
    box(im, 14, 20, 72, 84, M[2], top=M_HI, left=M[3], right=M[1], bottom=M_DARK)
    vline(im, 18, 22, 83, C(M_HI))
    for y in range(24, 84, 6):                        # 铆钉
        put(im, 16, y, C(M_HI)); put(im, 70, y, C(M_DARK))
    for y in (32, 56):                                # 焊缝
        hline(im, y, 15, 71, C(M[1])); hline(im, y + 1, 16, 70, C(M[3]))
    # 压力表
    blob(im, 44, 46, 9, C("#1d2320"))
    blob(im, 44, 46, 8, C("#8d8a7a"))
    blob(im, 44, 46, 6, C("#c9c4ac"))
    vline(im, 44, 41, 47, C("#4a2f26"))
    hline(im, 44, 40, 49, C("#4a2f26"))
    # 管路
    box(im, 76, 34, 100, 42, M[3], top=M_HI, bottom=M_DARK)
    box(im, 96, 18, 104, 66, M[2], top=M_HI, right=M_DARK)
    metal_band(im, 94, 106, 30, 34, M[1])
    metal_band(im, 94, 106, 52, 56, M[1])
    # 阀轮
    for a in range(0, 360, 30):
        x = 100 + int(7 * math.cos(math.radians(a)))
        y = 26 + int(7 * math.sin(math.radians(a)))
        put(im, x, y, C(M[3]))
    blob(im, 100, 26, 2, C(RUST[1]))
    # 炉口暖光
    box(im, 20, 66, 40, 82, "#2a1a12", top="#3a2418")
    box(im, 22, 68, 38, 80, WARM, top=WARM_HI)
    box(im, 24, 70, 36, 78, "#fff0c8")
    # 底座
    box(im, 8, 86, 120, 92, M[1], top=M[2], bottom=M_DARK)
    return im


def fireplace():
    im = canvas(96, 64)
    r = random.Random(65)
    feet_shadow(im, 4, 92, 61)
    box(im, 4, 4, 92, 58, ST[2], top=ST_HI, left=ST[3], right=ST[0], bottom="#2b2a26")
    for y in range(6, 58, 8):                     # 石块错缝
        off = 0 if (y // 8) % 2 == 0 else 9
        for x in range(6 + off, 90, 18):
            box(im, x, y, min(90, x + 17), min(57, y + 7), ST[r.randint(1, 3)], top=ST[r.randint(3, 4)], bottom="#302f2b")
    box(im, 2, 2, 94, 9, ST[3], top=ST_HI, bottom=ST[1])   # 壁炉台
    box(im, 30, 22, 66, 58, "#1a1512", top="#241c16")       # 炉膛
    box(im, 34, 34, 62, 58, "#2a1a12")
    for i in range(9):                                     # 火苗
        x = 36 + i * 3
        h2 = 6 + int(5 * math.sin(i * 1.3 + 1)) + r.randint(0, 3)
        vline(im, x, 54 - h2, 58, C(WARM if i % 2 else WARM_HI))
        vline(im, x, 56, 58, C("#f6d49a"))
    blob(im, 48, 56, 12, C("#c98a4a"))                     # 地面反光
    return im


def rug():
    """地毯：外框米色织边 + 内场暗红格纹 + 中心徽记 + 两端穗。"""
    im = canvas(160, 96)
    r = random.Random(71)
    box(im, 6, 6, 154, 90, "#3a271a", top="#4a3223", left="#4a3223", right="#281a12", bottom="#281a12")
    box(im, 10, 10, 150, 86, "#8d7250", top="#a3865f", left="#9a7d57", right="#6b5540", bottom="#6b5540")  # 米色织边
    box(im, 14, 14, 146, 82, "#33231a")
    # 织边上的菱形穿花
    for i in range(16, 146, 10):
        for yy, col in ((16, "#5c4330"), (80, "#5c4330")):
            put(im, i, yy, C(col)); put(im, i + 1, yy + 1, C(col))
    for j in range(18, 82, 10):
        for xx in (16, 144):
            put(im, xx, j, C("#5c4330"))
    # 内场格纹
    box(im, 18, 18, 142, 78, "#5e2f2c", top="#744039", left="#6d3934", right="#42201d", bottom="#3a1b19")
    for y in range(20, 78, 6):
        for x in range(20, 140, 12):
            for i in range(6):
                put(im, x + i, y + (1 if i % 2 else 0), C("#8a4f42"))
                put(im, x + i, y + 1 + (1 if i % 2 else 0), C("#3f1e1c"))
    # 中心徽记
    for rad, col in ((18, "#a8805a"), (14, "#7a4a3c"), (9, "#b08a60"), (4, "#7a4a3c")):
        for y in range(48 - rad, 48 + rad + 1):
            for x in range(80 - int(rad * 1.6), 80 + int(rad * 1.6) + 1):
                if ((x - 80) / (rad * 1.6)) ** 2 + ((y - 48) / rad) ** 2 <= 1:
                    put(im, x, y, C(col))
    for x in range(66, 95):
        hline(im, 48, x, x + 1, C("#c9a274"))
    # 两端穗
    for x in range(12, 148, 3):
        vline(im, x, 3, 6, C("#a08a62"))
        vline(im, x, 90, 93, C("#4a3a28"))
    return im


def ladder():
    im = canvas(32, 96)
    r = random.Random(75)
    feet_shadow(im, 6, 26, 94)
    for x in (6, 22):
        box(im, x, 2, x + 5, 94, W[3], top=W_HI, left=W[5], right=W[1], bottom=W_DARK)
        grain(im, x + 1, 4, x + 4, 92, r, 3, "y")
    for y in range(10, 90, 15):
        box(im, 6, y, 27, y + 4, W[4], top=W_HI, bottom=W[1])
        hline(im, y + 5, 7, 26, C("#20160d"))
    return im


def lamp():
    im = canvas(32, 64)
    r = random.Random(79)
    feet_shadow(im, 6, 26, 62)
    box(im, 10, 54, 22, 62, M[1], top=M[2], bottom=M_DARK)   # 底座
    vline(im, 15, 26, 55, C(M[2])); vline(im, 16, 26, 55, C(M_HI))  # 灯柱
    box(im, 8, 22, 24, 27, M[1], top=M[2], bottom=M_DARK)    # 灯座
    box(im, 7, 8, 25, 22, "#6e6152", top="#7e7060", left="#8a7c6a", right="#4d4236")  # 灯罩玻璃
    box(im, 9, 11, 23, 20, WARM, top=WARM_HI)
    box(im, 12, 13, 20, 18, "#fff0c8")
    hline(im, 8, 7, 25, C("#a08c62"))
    hline(im, 21, 8, 24, C("#3a3226"))
    return im


def boat():
    """俯视：椭圆船壳 + 内舱 + 两道横座板，符合地图视角。"""
    im = canvas(96, 72)
    r = random.Random(83)
    feet_shadow(im, 8, 88, 68)
    px = im.load()
    cx, cy, rx, ry = 48, 32, 40, 22
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 1:
                continue
            k = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            col = W[3] if k > 0.55 else W[4]
            px[x, y] = C(col)
    for y in range(cy - ry, cy + ry + 1):                     # 舷缘暗边
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 0.82:
                px[x, y] = C(W[1] if y > cy else W[5])
    # 内舱（深色空腔，靠上受光）
    for y in range(cy - ry + 6, cy + ry - 3):
        for x in range(cx - rx + 8, cx + rx - 7):
            if ((x - cx) / (rx - 8)) ** 2 + ((y - cy) / (ry - 6)) ** 2 < 1:
                px[x, y] = C("#2a1d10" if y > cy else "#3a2a19")
    for y in (26, 40):                                        # 两道横座板
        for x in range(cx - 30, cx + 30):
            if ((x - cx) / (rx - 8)) ** 2 + ((y - cy) / (ry - 6)) ** 2 < 0.86:
                px[x, y] = C(W[4]); px[x, y + 1] = C(W[5]); px[x, y + 2] = C(W[1])
    for x in (20, 34, 62, 76):                                # 肋骨
        for y in range(cy - 20, cy + 18):
            if ((x - cx) / (rx - 8)) ** 2 + ((y - cy) / (ry - 6)) ** 2 < 0.88:
                px[x, y] = C(W[3])
    for x in range(cx - 34, cx + 34):                         # 上舷高光
        y = cy - ry + 3
        if ((x - cx) / rx) ** 2 < 0.75:
            px[x, y] = C(W_HI)
    return im


def coat():
    im = canvas(32, 32)
    r = random.Random(87)
    feet_shadow(im, 8, 24, 30)
    box(im, 9, 2, 23, 28, CLOTH[1], top=CLOTH_HI, left=CLOTH[2], right=CLOTH[0], bottom=CLOTH[0])
    vline(im, 16, 4, 26, C(CLOTH[0]))
    vline(im, 17, 4, 26, C(CLOTH[2]))
    for y in (10, 18, 24):
        hline(im, y, 11, 15, C(CLOTH[0])); hline(im, y, 18, 21, C(CLOTH_HI))
    blob(im, 12, 22, 2, C(CLOTH[0]))
    return im


def corpse():
    im = canvas(32, 48)
    r = random.Random(91)
    feet_shadow(im, 4, 28, 45)
    box(im, 5, 8, 27, 44, SHEET[1], top=SHEET[2], left=SHEET[0], right="#6f695c", bottom="#5f5a4f")
    for y in (18, 26, 34):
        hline(im, y, 6, 26, C(SHEET[0]))
        hline(im, y + 1, 8, 24, C("#aaa393"))
    blob(im, 16, 8, 7, C(SHEET[2]))           # 头部隆起
    hline(im, 3, 11, 22, C(SHEET_HI if False else "#bdb6a4"))
    box(im, 24, 30, 29, 34, "#9a8f7c", top="#b3a891")   # 露出的手
    blob(im, 8, 40, 3, C("#4a3626"))                   # 血渍
    return im


def sign(kind):
    im = canvas(64, 32)
    r = random.Random(95 if kind == "tavern" else 97)
    box(im, 2, 3, 62, 29, W[3], top=W_HI, left=W[5], right=W[1], bottom=W_DARK)
    grain(im, 4, 5, 60, 27, r, 4)
    box(im, 6, 7, 58, 25, "#4a3220", top="#5a3d27")     # 深底，图形提亮
    if kind == "tavern":                                # 酒杯
        box(im, 22, 12, 34, 22, "#d8cbaa", left="#f0e6c8", bottom="#a99a78")
        box(im, 34, 14, 39, 19, "#c9bb98", top="#e0d5b4")
        box(im, 28, 22, 32, 24, "#b9ab88")
        hline(im, 10, 20, 36, "#efe4c4")                 # 泡沫
    elif kind == "store":                               # 罐子
        box(im, 24, 11, 38, 24, "#9fbcc4", top="#c9e2e8", left="#bfdbe2", right="#6d8890")
        box(im, 26, 8, 36, 11, "#7b6a52", top="#9a8464")
        hline(im, 15, 26, 36, "#6f8a92")
    else:                                               # 钥匙
        box(im, 18, 16, 26, 20, "#d8cbaa", top="#efe4c4")
        box(im, 22, 11, 34, 16, "#efe4c4", top="#fff6dc")
        box(im, 34, 13, 30 + 12, 15, "#efe4c4")
        box(im, 40, 15, 44, 18, "#efe4c4")
    hline(im, 3, 10, 54, C("#9a7350"))                   # 铁挂件
    return im


def wall_piece(kind):
    sizes = {"wall_antlers": (36, 28), "wall_board": (36, 26), "wall_map": (36, 30),
             "wall_photo": (26, 30), "wall_shift": (36, 26)}
    w, h = sizes[kind]
    im = canvas(w, h)
    r = random.Random(hash(kind) % 999)
    if kind in ("wall_board", "wall_shift"):
        box(im, 2, 2, w - 2, h - 2, W[3], top=W[5], left=W[4], right=W[1], bottom=W[2])
        box(im, 5, 5, w - 5, h - 5, "#3a2a1c")
        for i in range(3):
            hline(im, 8 + i * 5, 7, w - 7, C("#bfb59a"))
    elif kind == "wall_map":
        box(im, 2, 2, w - 2, h - 2, "#5c4a32", top="#75603f")
        box(im, 5, 5, w - 5, h - 5, "#8d8668")
        for i in range(4):
            hline(im, 9 + i * 5, 7, w - 8, C("#7c7559"))
        blob(im, w // 2, h // 2, 3, C("#b04a38"))
    elif kind == "wall_photo":
        box(im, 3, 2, w - 3, h - 2, "#2a221c", top="#3a3028")
        box(im, 5, 5, w - 5, h - 5, "#6f6a58")
        blob(im, w // 2, h // 2 - 2, 4, C("#8f8a72"))
    else:  # 鹿角
        for s in (-1, 1):
            for i in range(3):
                x = w // 2 + s * (6 + i * 5)
                vline(im, x, 8 + i, 22 - i * 2, C("#c9bfa4"))
                put(im, x + s, 8 + i, C("#e0d6b6"))
        blob(im, w // 2, 20, 4, C("#b3a88c"))
    return im


# ================= 小物 =================

def cup():
    im = canvas(22, 20)
    box(im, 4, 6, 14, 16, "#9c9488", top="#c2b9a8", left="#b4ab98", right="#6b645a", bottom="#585148")
    box(im, 5, 6, 13, 8, "#5a4230")             # 咖啡液
    box(im, 14, 8, 19, 13, "#8d8578", top="#b4ab98", right="#5f584e")
    hline(im, 16, 7, 12, C("#585148"))
    return im


def rag():
    im = canvas(24, 16)
    box(im, 2, 4, 22, 14, "#8d8578", top="#a89f90")
    for y in (6, 9, 12):
        hline(im, y, 3, 21, C("#6f685c"))
    vline(im, 12, 5, 14, C("#9c9488"))
    return im


def paper_slip(name):
    im = canvas(24, 22)
    box(im, 4, 3, 22, 21, "#c9c2ac", top="#ded7bd", left="#d8d1b6", right="#9a9482", bottom="#8b8574")
    for i in range(4):
        hline(im, 6 + i * 4, 6, 20, C("#7b7566"))
    if name == "receipt":
        hline(im, 8, 14, 20, C("#a9452f"))
    return im


def pickle_jar():
    im = canvas(20, 30)
    box(im, 4, 8, 16, 28, "#7d9aa2", top="#a9c6cd", left="#bcd7dd", right="#4f6a72", bottom="#3f565c")
    box(im, 6, 12, 14, 26, "#6f8a5a")               # 腌菜
    for y in range(13, 26, 3):
        blob(im, 8 + (y % 4), y, 2, C("#8aa26c"))
    box(im, 5, 4, 15, 9, "#8a7350", top="#a08c62", bottom="#5f4c33")   # 盖
    return im


def boots():
    im = canvas(26, 20)
    for x in (4, 15):
        box(im, x, 4, x + 7, 16, "#5a3d27", top="#7d5a38", left="#8a6440", right="#3a2617")
        box(im, x, 15, x + 10, 19, "#3a2617", top="#4a3220")
    return im


def comb():
    im = canvas(26, 12)
    box(im, 2, 2, 24, 6, "#8a6440", top="#a07c51", bottom="#4a3220")
    for x in range(4, 23, 2):
        vline(im, x, 6, 10, C("#6b4a2e"))
    return im


def candle():
    im = canvas(16, 26)
    box(im, 5, 10, 11, 24, "#b6ad96", top="#d0c7ae", left="#cdc4ab", right="#7d7768", bottom="#6a6458")
    box(im, 4, 7, 12, 10, "#8a8268", top="#a49b80")
    vline(im, 8, 4, 8, C("#3a3026"))
    blob(im, 8, 3, 2, C(WARM)); put(im, 8, 1, C("#fff0c8"))
    return im


def oilcan():
    im = canvas(24, 22)
    box(im, 5, 8, 16, 20, "#5a5348", top="#736a5a", left="#7d7462", right="#3a352c")
    box(im, 6, 10, 14, 18, RUST[1])
    box(im, 16, 6, 21, 20, "#4a443a", top="#6f6558")
    box(im, 2, 4, 7, 10, "#736a5a", top="#8d8371")
    return im


# ================= 现场证物 obj 24×24 =================

def o(im_w=24, im_h=24):
    return canvas(im_w, im_h)


def bot(*a, **k):
    """证物统一：底部轻投影（半透明，不做成黑块）。"""
    im = k.pop("im")
    px = im.load()
    for y in (21, 22):
        for x in range(4, 20):
            if px[x, y][3] != 0:
                continue
            t = 1 - abs(x - 12) / 8.0
            px[x, y] = (18, 14, 10, int(60 * t))
    return im


def obj_bottle():
    im = o()
    box(im, 8, 6, 16, 21, "#7f9aa2", top="#b6d2d8", left="#c2dde3", right="#4c6a72", bottom="#3a5158")
    box(im, 10, 2, 14, 7, "#5a7078", top="#8fa8ae")          # 瓶口
    box(im, 10, 4, 14, 6, "#3a4a4a")
    for y in range(16, 21):                                  # 瓶底残粉
        for x in range(9, 16):
            if (y == 16 and x in (9, 15)) or (y == 20 and x in (9, 15)):
                continue
            put(im, x, y, C("#e8e2cb" if (x + y) % 3 else "#f6f0d6"))
    vline(im, 10, 8, 19, C("#daeeef"))                       # 玻璃高光
    return bot(im=im)


def obj_tool():
    im = o()
    # 两片剪刃（左亮右暗）+ 交叉枢轴 + 两条长柄
    for i in range(9):
        x = 5 + i
        put(im, x, 15 - i // 3 + (0 if i > 4 else i // 2), C("#b3aa96"))
        put(im, x, 16 - i // 3 + (0 if i > 4 else i // 2), C("#7d7566"))
    for i in range(9):
        x = 13 + i
        put(im, x, 10 + i // 3 - (0 if i > 4 else i // 2), C("#c9bfa4"))
        put(im, x, 11 + i // 3 - (0 if i > 4 else i // 2), C("#6f685c"))
    blob(im, 11, 13, 2, C(M[2]))                             # 枢轴
    put(im, 11, 12, C(M_HI))
    for i in range(10):                                      # 两条柄（向右下收）
        put(im, 17 + i, 13 + i // 2, C(W[3]))
        put(im, 17 + i, 14 + i // 2, C(W[1]))
    blob(im, 26, 18, 3, C(W[2]))                             # 柄环
    blob(im, 26, 18, 1, C("#2a1d10"))
    for i in range(4):                                       # 另一侧柄
        put(im, 4 - i, 14 + i, C(W[1]))
    return bot(im=im)


def obj_windowbar():
    im = o()
    box(im, 2, 10, 22, 14, "#6b5a44", top="#8a7458", bottom="#3f3324")
    for x in (4, 9, 14, 19):
        box(im, x, 8, x + 3, 16, M[2], top=M_HI)
    box(im, 2, 6, 6, 18, "#4a3e2e")
    box(im, 18, 6, 22, 18, "#4a3e2e")
    return bot(im=im)


def obj_watch():
    im = o()
    blob(im, 12, 12, 8, C("#8a7c4a"))
    blob(im, 12, 12, 7, C("#c9bd86"))
    blob(im, 12, 12, 5, C("#efe7c4"))
    vline(im, 12, 8, 12, C("#4a3f2a"))
    hline(im, 12, 12, 16, C("#4a3f2a"))
    box(im, 10, 1, 14, 5, "#7a6a3c")                       # 表链
    put(im, 6, 6, C("#fff8dc"))
    return bot(im=im)


def obj_chair():
    im = o()
    box(im, 5, 3, 19, 6, "#7d5a38", top="#a07c51")
    box(im, 4, 12, 20, 16, "#7d5a38", top="#a07c51", bottom="#3a2617")
    for x in (5, 15):
        box(im, x, 6, x + 3, 12, "#5a3d27")
        box(im, x, 16, x + 3, 21, "#5a3d27", right="#3a2617")
    return bot(im=im)


def obj_corpse():
    im = o()
    box(im, 3, 8, 21, 20, "#a8a290", top="#c2bbaa", left="#b6af9c", right="#8a8474", bottom="#736d5f")
    for y in (11, 15, 18):                                   # 布褶
        hline(im, y, 5, 20, C("#8a8474"))
        hline(im, y + 1, 7, 18, C("#c9c2b0"))
    blob(im, 10, 7, 6, C("#c2bbaa"))                          # 头
    box(im, 6, 5, 15, 10, "#bdb6a4", top="#d0c9b7")
    put(im, 9, 8, C("#5c5346")); put(im, 12, 7, C("#5c5346")) # 侧脸眼线
    box(im, 14, 9, 18, 12, "#a89e88")                         # 露出的鼻口
    box(im, 18, 13, 23, 16, "#b6a992", top="#cbbda2")         # 一只伸出的手
    for x in range(19, 23, 1):
        vline(im, x, 14, 15, C("#8a7d68"))
    blob(im, 8, 19, 3, C("#4a2f22"))                          # 血渍
    put(im, 6, 20, C("#3a2419"))
    return bot(im=im)


def obj_hairpin():
    im = o()
    for i in range(11):                                      # 弯成一个弧的发绳
        x = 5 + i
        y = 16 - int(3.4 * math.sin(i / 10 * math.pi))
        put(im, x, y, C("#8a6440")); put(im, x, y + 1, C("#a07c51"))
    for i in range(3):                                       # 束口
        vline(im, 10 + i, 12, 18, C("#4a3220"))
    blob(im, 12, 11, 2, C("#b0a184"))                        # 缠线团
    blob(im, 12, 11, 1, C("#d4c8a8"))
    vline(im, 17, 14, 20, C("#7d5a38"))                      # 断口一截
    return bot(im=im)


def obj_coat():
    im = o()
    box(im, 6, 3, 18, 21, "#584c42", top="#84735e", left="#665848", right="#3c332c", bottom="#2f2823")
    vline(im, 12, 5, 20, C("#3c332c"))
    hline(im, 9, 8, 12, C("#84735e"))
    return bot(im=im)


def obj_boat():
    im = o()
    for y in range(8, 18):
        half = 9 - (y - 8) // 3
        hline(im, y, 12 - half, 12 + half, C("#6b4a2e" if y % 3 else "#4a3220"))
    hline(im, 8, 4, 20, C("#a07c51"))
    box(im, 9, 9, 15, 12, "#8d6843")
    return bot(im=im)


def obj_drum():
    im = o()
    box(im, 6, 4, 18, 20, M[2], top=M_HI, left=M[3], right=M[1])
    metal_band(im, 6, 18, 9, 11, M[3]); metal_band(im, 6, 18, 15, 17, M[3])
    blob(im, 10, 13, 2, C(RUST[0]))
    return bot(im=im)


def obj_paper():
    im = o()
    box(im, 5, 4, 19, 20, "#c9c2ac", top="#ded7bd", bottom="#8b8574")
    for i in range(4):
        hline(im, 8 + i * 3, 7, 17, C("#7b7566"))
    hline(im, 15, 7, 12, C("#a9452f"))
    return bot(im=im)


def obj_book():
    im = o()
    box(im, 5, 4, 19, 20, "#5a3038", top="#7a4448", left="#6b3a42", right="#3f2129")
    box(im, 7, 6, 18, 18, "#c9c2ac", top="#ded7bd")
    vline(im, 12, 6, 18, C("#a89f88"))
    return bot(im=im)


def obj_rope():
    im = o()
    for r_off in range(4):
        blob(im, 12, 13, 8 - r_off, C(["#6b5a3c", "#7d6a48", "#8d7a55", "#a08c62"][r_off]))
    blob(im, 12, 13, 4, C("#2a2016"))
    for a in range(0, 360, 40):
        x = 12 + int(8 * math.cos(math.radians(a)))
        y = 13 + int(8 * math.sin(math.radians(a)))
        put(im, x, y, C("#a08c62"))
    return bot(im=im)


def obj_bones():
    im = o()
    for i in range(5):                                        # 五道肋骨，从左往右收
        y = 7 + i * 3
        for x in range(5 + i, 20 - i):
            put(im, x, y, C("#cdc7b5"))
            put(im, x, y + 1, C("#a49e8c"))
    vline(im, 10, 6, 21, C("#b8b2a0"))                        # 脊柱
    vline(im, 11, 6, 21, C("#ded8c6"))
    blob(im, 10, 21, 3, C("#c9c3b1"))                          # 尾椎
    box(im, 16, 16, 21, 20, "#b8b2a0", top="#d4cebc")          # 一段股骨
    blob(im, 20, 18, 2, C("#d4cebc"))
    return bot(im=im)


def obj_basin():
    im = o()
    box(im, 4, 10, 20, 18, "#7d7462", top="#a89c84", left="#938974", right="#4e483c", bottom="#3a352c")
    box(im, 6, 11, 18, 16, "#5f574a", top="#7d7462")
    box(im, 7, 12, 17, 15, "#3a4a52")                     # 水
    return bot(im=im)


def obj_board():
    im = o()
    box(im, 3, 8, 21, 14, "#7d5a38", top="#a07c51", bottom="#4a3220")
    for x in (6, 12, 18):
        vline(im, x, 8, 14, C("#4a3220"))
    return bot(im=im)


def obj_dust():
    """尘堆：只用四档固定色，保证色数达标。"""
    im = o()
    tiers = ["#5c564a", "#8a8478", "#b5ae9c", "#d8ceb2"]
    for cy, rx, ry, t in ((18, 8, 3, 0), (17, 7, 3, 1), (15, 5, 2, 2), (13, 3, 2, 3)):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(12 - rx, 12 + rx + 1):
                d = ((x - 12) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d > 1.0:
                    continue
                lvl = min(3, t + (0 if d < 0.45 else 1))
                put(im, x, y, C(tiers[lvl]))
    for _ in range(8):
        r2 = random.Random(_ + 21)
        put(im, r2.randrange(4, 20), r2.randrange(4, 15), C(tiers[3]))
    for _ in range(3):
        r2 = random.Random(_ + 44)
        put(im, r2.randrange(4, 18), r2.randrange(6, 14), C(tiers[0]))
    return im


def obj_ghost():
    """冷调半透明分层：只出手/头/肩的轮廓，不指认答案。"""
    im = o()
    layers = [("#3a5a6a", 70), ("#4f7182", 90), ("#6a8f9e", 120)]
    for i, (col, al) in enumerate(layers):
        off = 1
        blob(im, 12 + off, 8 + i, 6, C(col, al))
        for y in range(10, 20):
            half = 6 - i
            hline(im, y + off, 12 - half, 12 + half, C(col, al))
    put(im, 8, 8, C("#a8c8d4", 200))
    put(im, 16, 8, C("#a8c8d4", 200))
    return im


def obj_ladder():
    im = o()
    for x in (6, 16):
        box(im, x, 2, x + 3, 22, "#7d5a38", top="#a07c51")
    for y in (6, 12, 18):
        box(im, 6, y, 19, y + 2, "#8d6843", top="#a07c51")
    return bot(im=im)


def obj_lamp():
    im = o()
    box(im, 9, 18, 15, 22, M[1], top=M[2])
    vline(im, 11, 10, 19, C(M[2])); vline(im, 12, 10, 19, C(M_HI))
    box(im, 7, 4, 17, 12, "#6e6152", top="#8a7c6a", right="#3a3226")
    box(im, 9, 5, 15, 11, WARM, top=WARM_HI)
    box(im, 10, 6, 14, 9, "#fff0c8")
    return bot(im=im)


def obj_reef():
    im = o()
    r = random.Random(13)
    pts = []
    for a in range(0, 360, 24):                               # 不规则轮廓
        rad = 7.5 + r.uniform(-2.2, 2.2)
        pts.append((12 + rad * math.cos(math.radians(a)) * 1.1, 14 + rad * math.sin(math.radians(a)) * 0.9))
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.polygon([(x, y) for x, y in pts], fill=C("#4a4840"))
    for i, p in enumerate(pts):
        d.line([p, pts[(i + 1) % len(pts)]], fill=C("#5f5c52"))
    d.polygon([(x, y - 2) for x, y in pts], fill=C("#66634f"))
    # 顶面受光带
    for x in range(6, 19):
        for y in range(6, 13):
            if im.load()[x, y][3]:
                put(im, x, y, C("#736f63" if y > 8 else "#847f72"))
    for _ in range(6):                                        # 苔 + 裂纹
        put(im, r.randrange(6, 19), r.randrange(9, 20), C("#5a6a44"))
    for y in (11, 15):
        hline(im, y, 8, 16, C("#3a3832"))
    return bot(im=im)


def obj_foot():
    im = o()
    box(im, 6, 4, 14, 18, "#5a3d27", top="#7d5a38", left="#8a6440", right="#3a2617")
    box(im, 6, 17, 19, 21, "#3a2617", top="#4a3220")
    return bot(im=im)


def obj_bag():
    im = o()
    box(im, 6, 8, 18, 21, "#7d6a48", top="#9a845c", left="#8d7850", right="#5a4c33")
    blob(im, 12, 7, 4, C("#8d7850"))
    hline(im, 12, 7, 17, C("#5a4c33"))
    return bot(im=im)


OBJS = {
    "bottle": obj_bottle, "tool": obj_tool, "windowbar": obj_windowbar, "watch": obj_watch,
    "chair": obj_chair, "corpse": obj_corpse, "hairpin": obj_hairpin, "coat": obj_coat,
    "boat": obj_boat, "drum": obj_drum, "paper": obj_paper, "book": obj_book,
    "rope": obj_rope, "bones": obj_bones, "basin": obj_basin, "board": obj_board,
    "dust": obj_dust, "ghost": obj_ghost, "ladder": obj_ladder, "lamp": obj_lamp,
    "reef": obj_reef, "foot": obj_foot, "bag": obj_bag,
}


def rim(im, col=(30, 21, 14, 255)):
    """只在实体边缘（邻格接近透明）压 1px 深棕，让家具从地面立起来；不描投影。"""
    src = im.load()
    w, h = im.size
    edge = []
    for y in range(h):
        for x in range(w):
            if src[x, y][3] < 200:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h):
                    continue
                if src[nx, ny][3] < 100:
                    edge.append((x, y))
                    break
    for x, y in edge:
        src[x, y] = col
    return im


def main():
    items = {
        "table": table, "desk": desk, "counter": counter, "cabinet": cabinet,
        "wardrobe": wardrobe, "shelf": shelf, "bed": bed, "chair": chair, "stool": stool,
        "crate": crate, "cratebig": cratebig, "barrel": barrel, "drum": drum,
        "machine": machine, "fireplace": fireplace, "rug": rug, "ladder": ladder,
        "lamp": lamp, "boat": boat, "corpse": corpse, "coat": coat,
        "sign_tavern": lambda: sign("tavern"), "sign_store": lambda: sign("store"),
        "sign_kayla": lambda: sign("key"),
        "wall_antlers": lambda: wall_piece("wall_antlers"),
        "wall_board": lambda: wall_piece("wall_board"),
        "wall_map": lambda: wall_piece("wall_map"),
        "wall_photo": lambda: wall_piece("wall_photo"),
        "wall_shift": lambda: wall_piece("wall_shift"),
        "cup": cup, "rag": rag, "receipt": lambda: paper_slip("receipt"),
        "order_slip": lambda: paper_slip("order"), "pickle_jar": pickle_jar,
        "boots": boots, "comb": comb, "candle": candle, "oilcan": oilcan,
    }
    for name, fn in items.items():
        im = rim(fn())
        im.save(os.path.join(PD, name + ".png"))
    for name, fn in OBJS.items():
        rim(fn(), (26, 18, 12, 255)).save(os.path.join(OD, name + ".png"))
    print("hand props:", len(items), "props,", len(OBJS), "objs")


if __name__ == "__main__":
    main()
