"""重画家具：厚桌面 + 短粗腿 + 贴地影 + 左上来光。
尺寸与原贴图一致（PropRect 按宽度等比缩放）。
"""
import math
import os
import random
from PIL import Image

from artkit import C, mix, canvas, put, speckle, vline, hline, save, outline_alpha

ROOT = os.path.join(os.path.dirname(__file__), "..")
PD = os.path.join(ROOT, "assets/px2/props")

WOOD = ["#2c1e12", "#3a2819", "#483420", "#563f27", "#674b2f", "#7d5b39"]
DARK = "#241a12"


def grain(im, r, x0, y0, x1, y1, col, n=6):
    for _ in range(n):
        gy = r.randrange(y0, max(y0 + 1, y1 - 1))
        gx = r.randrange(x0, max(x0 + 1, x1 - 8))
        for i in range(r.randint(3, 8)):
            put(im, gx + i, gy, C(col))


def plate(im, x0, y0, x1, y1, r, top_hi=True, side_dark=True):
    """一块厚木板：顶面受光、前面略暗、四周描边。"""
    for y in range(y0, y1):
        for x in range(x0, x1):
            im.load()[x, y] = C(WOOD[3])
    grain(im, r, x0 + 1, y0 + 1, x1 - 1, y1 - 1, WOOD[2], 5)
    if top_hi:
        hline(im, y0, x0, x1, C(WOOD[5]))
        hline(im, y0 + 1, x0, x1, C(WOOD[4]))
    if side_dark:
        hline(im, y1 - 1, x0, x1, C(DARK))
        vline(im, x1 - 1, y0, y1, C(WOOD[1]))
    vline(im, x0, y0, y1, C(WOOD[1]))


def table():
    r = random.Random(11)
    im = canvas(64, 64, "#00000000")
    # 腿：短粗，四角
    for lx in (6, 50):
        for y in range(34, 60):
            for x in range(lx, lx + 8):
                im.load()[x, y] = C(WOOD[2])
            vline(im, lx, 34, 60, C(WOOD[1]))
            vline(im, lx + 7, 34, 60, C(WOOD[0]))
        hline(im, 34, lx, lx + 8, C(WOOD[3]))
    # 横撑
    for y in range(48, 52):
        for x in range(10, 54):
            im.load()[x, y] = C(WOOD[2])
    # 桌面
    plate(im, 2, 20, 62, 38, r)
    # 桌面高光（左上斜）
    for i in range(10):
        put(im, 6 + i, 22, C(WOOD[5]))
        put(im, 6 + i, 23, C(WOOD[5]))
    # 桌边阴影落到腿
    hline(im, 38, 2, 62, C(DARK))
    return im


def desk():
    r = random.Random(12)
    im = canvas(96, 64, "#00000000")
    for lx in (6, 82):
        for y in range(32, 60):
            for x in range(lx, lx + 9):
                im.load()[x, y] = C(WOOD[2])
            vline(im, lx + 8, 32, 60, C(WOOD[0]))
    # 抽屉柜体
    for y in range(24, 46):
        for x in range(10, 86):
            im.load()[x, y] = C(WOOD[2])
    for dyy in (26, 34):
        hline(im, dyy, 14, 82, C(WOOD[4]))
        hline(im, dyy + 1, 14, 82, C(WOOD[1]))
        for x in (46, 50):
            put(im, x, dyy + 4, C("#9a8a5e"))
    plate(im, 2, 16, 94, 30, r)
    hline(im, 30, 2, 94, C(DARK))
    return im


def stool():
    r = random.Random(13)
    im = canvas(32, 32, "#00000000")
    for lx in (6, 22):
        for y in range(16, 30):
            for x in range(lx, lx + 4):
                im.load()[x, y] = C(WOOD[2])
    plate(im, 3, 11, 29, 19, r)
    hline(im, 19, 3, 29, C(DARK))
    return im


def chair():
    r = random.Random(14)
    im = canvas(32, 48, "#00000000")
    # 靠背
    for y in range(4, 24):
        for x in range(7, 25):
            im.load()[x, y] = C(WOOD[3])
    hline(im, 4, 7, 25, C(WOOD[5]))
    for x in (11, 16, 21):
        vline(im, x, 6, 22, C(WOOD[1]))
    vline(im, 7, 4, 24, C(WOOD[1]))
    vline(im, 24, 4, 24, C(WOOD[1]))
    # 后腿
    for lx in (8, 21):
        for y in range(24, 44):
            for x in range(lx, lx + 3):
                im.load()[x, y] = C(WOOD[2])
    plate(im, 5, 22, 27, 31, r)
    hline(im, 31, 5, 27, C(DARK))
    return im


def counter():
    """吧台：厚台面 + 前板 + 铁包角。"""
    r = random.Random(15)
    im = canvas(160, 72, "#00000000")
    # 前板
    for y in range(30, 70):
        for x in range(2, 158):
            im.load()[x, y] = C(WOOD[2])
    for col in range(4, 156, 12):
        vline(im, col, 30, 70, C(WOOD[1]))
        vline(im, col + 1, 30, 70, C(WOOD[3]))
    grain(im, r, 6, 34, 152, 66, WOOD[1], 14)
    # 台面
    plate(im, 0, 20, 160, 34, r)
    hline(im, 34, 0, 160, C(DARK))
    # 台面高光
    for i in range(40):
        put(im, 4 + i * 3, 21, C(WOOD[5]))
    # 铁包角
    for cx0 in (0, 152):
        for y in range(30, 44):
            for x in range(cx0, cx0 + 8):
                im.load()[x, y] = C("#4a463e")
        hline(im, 30, cx0, cx0 + 8, C("#6a655a"))
    return im


def cabinet():
    r = random.Random(16)
    im = canvas(64, 96, "#00000000")
    for y in range(6, 92):
        for x in range(2, 62):
            im.load()[x, y] = C(WOOD[2])
    # 顶部线脚
    for y in range(2, 8):
        for x in range(0, 64):
            im.load()[x, y] = C(WOOD[4] if y < 6 else WOOD[1])
    # 双门
    for y in range(10, 88):
        vline(im, 32, y, y + 1, C(WOOD[0]))
    for dx in (8, 40):
        for y in range(12, 86):
            vline(im, dx, y, y + 1, C(WOOD[3]))
    # 门板凹框
    for (a, b) in ((10, 28), (36, 54)):
        hline(im, 18, a, b, C(WOOD[5]))
        hline(im, 62, a, b, C(WOOD[1]))
        vline(im, a, 18, 62, C(WOOD[4]))
        vline(im, b, 18, 62, C(WOOD[1]))
    # 拉手
    put(im, 28, 48, C("#a08f5c"))
    put(im, 35, 48, C("#a08f5c"))
    # 踢脚
    hline(im, 90, 2, 62, C(DARK))
    return im


def wardrobe():
    im = cabinet()
    return im


def shelf():
    r = random.Random(17)
    im = canvas(96, 96, "#00000000")
    for y in range(4, 94):
        for x in range(2, 94):
            im.load()[x, y] = C(WOOD[1])
    # 三层
    for sy in (26, 52, 78):
        for y in range(sy, sy + 5):
            for x in range(2, 94):
                im.load()[x, y] = C(WOOD[4])
        hline(im, sy + 5, 2, 94, C(DARK))
        # 层上货物
        xx = 6
        while xx < 88:
            w = r.randint(5, 9)
            h = r.randint(8, 14)
            col = r.choice(["#7d5a39", "#5f7a62", "#8a6a52", "#6a7a8a", "#9a7a4e"])
            for y in range(sy - h, sy):
                for x in range(xx, min(88, xx + w)):
                    im.load()[x, y] = C(col)
            for x in range(xx, min(88, xx + w)):
                put(im, x, sy - h, mix(C(col), C("#ffffff"), 0.18))
            put(im, xx, sy - h, C(DARK))
            xx += w + r.randint(1, 3)
    # 侧柱
    for x in range(0, 4):
        for y in range(2, 96):
            im.load()[x, y] = C(WOOD[2])
    return im


def bed():
    r = random.Random(18)
    im = canvas(64, 96, "#00000000")
    # 床架
    for y in range(8, 92):
        for x in range(2, 62):
            im.load()[x, y] = C(WOOD[2])
    # 被褥
    for y in range(24, 88):
        for x in range(5, 59):
            base = "#8a7a86" if (x // 8 + y // 10) % 2 == 0 else "#7d6e7a"
            im.load()[x, y] = C(base)
    # 碎花
    for _ in range(26):
        x, y = r.randrange(7, 56), r.randrange(28, 86)
        put(im, x, y, C("#b08a86"))
        put(im, x + 1, y, C("#9a7672"))
    # 枕
    for y in range(14, 26):
        for x in range(8, 56):
            im.load()[x, y] = C("#d8cfc0")
    hline(im, 14, 8, 56, C("#efe7d8"))
    hline(im, 25, 8, 56, C("#a89c8a"))
    # 折痕
    for x in (18, 30, 44):
        vline(im, x, 26, 56, C("#6d5f6a"))
    # 床尾板
    for y in range(86, 94):
        for x in range(2, 62):
            im.load()[x, y] = C(WOOD[4])
    hline(im, 86, 2, 62, C(WOOD[5]))
    return im


def barrel():
    r = random.Random(19)
    im = canvas(32, 40, "#00000000")
    for y in range(6, 38):
        t = (y - 6) / 32
        w = int(6 + 9 * math.sin(math.pi * t))
        for x in range(16 - w, 16 + w):
            im.load()[x, y] = C(WOOD[3])
    # 桶板竖纹
    for x in range(5, 28, 3):
        for y in range(8, 36):
            put(im, x, y, C(WOOD[2]))
    # 铁箍
    for y in (11, 22, 32):
        for x in range(0, 32):
            if im.load()[x, y][3] > 0:
                im.load()[x, y] = C("#4e4a42")
                if im.load()[x, y + 1][3] > 0:
                    im.load()[x, y + 1] = C("#3a3730")
    # 顶盖
    for y in range(4, 8):
        w = 8 - (y - 4)
        for x in range(16 - w, 16 + w):
            im.load()[x, y] = C(WOOD[4])
    hline(im, 4, 8, 24, C(WOOD[5]))
    return im


def drum():
    im = barrel()
    return im


def cratebig():
    r = random.Random(20)
    im = canvas(64, 64, "#00000000")
    for y in range(6, 60):
        for x in range(2, 62):
            im.load()[x, y] = C(WOOD[3])
    grain(im, r, 6, 10, 58, 56, WOOD[2], 10)
    # 加固条
    for y in range(6, 60):
        for x in range(4, 9):
            im.load()[x, y] = C(WOOD[1])
        for x in range(55, 60):
            im.load()[x, y] = C(WOOD[1])
    for x in range(2, 62):
        for y in range(8, 13):
            im.load()[x, y] = C(WOOD[1])
        for y in range(53, 58):
            im.load()[x, y] = C(WOOD[1])
    # 斜撑
    for i in range(46):
        put(im, 10 + i, 14 + i, C(WOOD[1]))
        put(im, 10 + i, 15 + i, C(WOOD[2]))
    # 钉
    for (x, y) in ((11, 10), (52, 10), (11, 55), (52, 55)):
        put(im, x, y, C("#8a8172"))
    hline(im, 6, 2, 62, C(WOOD[5]))
    return im


def crate():
    im = cratebig().resize((32, 32), Image.NEAREST)
    return im


def rug():
    r = random.Random(21)
    im = canvas(160, 96, "#00000000")
    for y in range(2, 94):
        for x in range(2, 158):
            im.load()[x, y] = C("#4a3a44")
    # 边饰
    for i in range(6):
        hline(im, 6 + i, 6 + i, 154 - i, C("#7a5a3e" if i % 2 == 0 else "#6a4a34"))
        hline(im, 89 - i, 6 + i, 154 - i, C("#7a5a3e" if i % 2 == 0 else "#6a4a34"))
    # 菱形
    for k in range(-4, 5):
        for t in range(0, 22):
            x = 80 + k * 16 + t
            y = 48 + t
            if 0 <= x < 160 and 0 <= y < 96:
                put(im, x, y, C("#8a6a4a"))
            y2 = 48 - t
            if 0 <= x < 160 and 0 <= y2 < 96:
                put(im, x, y2, C("#8a6a4a"))
    # 磨旧
    for _ in range(40):
        x, y = r.randrange(4, 156), r.randrange(4, 92)
        put(im, x, y, C("#3e3038"))
    return im


def machine():
    """灯塔灯机：铁架 + 深绿玻璃罩 + 中央灯芯 + 齿轮。"""
    r = random.Random(22)
    im = canvas(96, 96, "#00000000")
    # 铁底座
    for y in range(74, 94):
        for x in range(6, 90):
            im.load()[x, y] = C("#3a3730")
    hline(im, 74, 6, 90, C("#5c584f"))
    hline(im, 93, 6, 90, C("#1e1c18"))
    # 齿轮
    for cx, cy, rr in ((18, 82, 8), (78, 82, 8)):
        for y in range(cy - rr, cy + rr):
            for x in range(cx - rr, cx + rr):
                d = math.hypot(x - cx, y - cy)
                if d < rr:
                    im.load()[x, y] = C("#6a665a" if int(d / 2) % 2 else "#4a463e")
        for y in range(cy - rr, cy + rr):
            for x in range(cx - rr, cx + rr):
                if abs(math.hypot(x - cx, y - cy) - rr + 1) < 0.9:
                    im.load()[x, y] = C("#2a2822")
    # 立柱
    for x0 in (10, 78):
        for x in range(x0, x0 + 8):
            for y in range(16, 78):
                im.load()[x, y] = C("#4e4a42")
        vline(im, x0, 16, 78, C("#6a665a"))
        vline(im, x0 + 7, 16, 78, C("#2a2822"))
    # 顶盖
    for y in range(10, 18):
        for x in range(8, 88):
            im.load()[x, y] = C("#5c584f" if y < 14 else "#3a3730")
    hline(im, 10, 8, 88, C("#7a7568"))
    # 玻璃罩（深绿，别画成米白板）
    for y in range(20, 74):
        for x in range(18, 78):
            t = (x - 18) / 60
            im.load()[x, y] = mix(C("#2c3a34"), C("#40564a"), abs(t - 0.35))
    # 竖框
    for x in (18, 30, 47, 48, 65, 77):
        vline(im, x, 20, 74, C("#3a3730"))
    hline(im, 20, 18, 78, C("#3a3730"))
    hline(im, 73, 18, 78, C("#3a3730"))
    # 玻璃反光
    for i in range(10):
        put(im, 22 + i, 26 + i, C("#7d968c", 150))
    # 灯芯：中央亮点 + 光晕
    for y in range(38, 56):
        for x in range(42, 55):
            d = math.hypot((x - 48) / 7, (y - 47) / 9)
            if d < 1:
                put(im, x, y, C("#f6d894", int(200 * (1 - d) ** 0.8)))
    for y in range(44, 51):
        for x in range(45, 51):
            im.load()[x, y] = C("#fff1c6")
    return im


def fireplace():
    r = random.Random(23)
    im = canvas(96, 96, "#00000000")
    # 石砌
    for y in range(10, 94):
        for x in range(2, 94):
            im.load()[x, y] = C("#524f47")
    for row in range(4, 12):
        yy = row * 7
        off = 0 if row % 2 == 0 else -8
        for x in range(off, 96, 16):
            vline(im, max(0, min(95, x)), yy, min(96, yy + 7), C("#3a3830"))
        hline(im, yy, 0, 96, C("#3a3830"))
        hline(im, yy + 1, 0, 96, C("#625f55"))
    # 拱口
    for y in range(40, 94):
        for x in range(26, 70):
            im.load()[x, y] = C("#1a1210")
    for y in range(40, 94):
        for x in range(26, 70):
            if y < 46 - abs(x - 48):
                im.load()[x, y] = C("#6a665a")
    # 火
    for y in range(72, 90):
        for x in range(32, 64):
            d = math.hypot((x - 48) / 16, (y - 84) / 12)
            if d < 1:
                im.load()[x, y] = C("#e8a24a" if d > 0.5 else "#f6d68a")
    hline(im, 24, 0, 96, C("#6a665a"))
    hline(im, 8, 0, 96, C("#2a2822"))
    return im


def ladder():
    im = canvas(32, 96, "#00000000")
    for x in (6, 24):
        for y in range(2, 94):
            for xx in range(x, x + 4):
                im.load()[xx, y] = C(WOOD[3])
        vline(im, x, 2, 94, C(WOOD[1]))
        vline(im, x + 3, 2, 94, C(WOOD[4]))
    for y in range(8, 92, 12):
        for x in range(6, 28):
            for yy in range(y, y + 4):
                im.load()[x, yy] = C(WOOD[2])
        hline(im, y, 6, 28, C(WOOD[4]))
    return im


def lamp():
    im = canvas(32, 64, "#00000000")
    for y in range(10, 62):
        put(im, 15, y, C("#33302a"))
        put(im, 16, y, C("#454138"))
    # 灯箱
    for y in range(4, 14):
        for x in range(11, 21):
            im.load()[x, y] = C("#3a362f")
    for y in range(6, 12):
        for x in range(13, 19):
            im.load()[x, y] = C("#f2d493")
    hline(im, 3, 10, 22, C("#4a463e"))
    hline(im, 14, 9, 23, C("#2e2b26"))
    return im


def main():
    for name, fn in [("table", table), ("desk", desk), ("stool", stool), ("chair", chair),
                     ("counter", counter), ("cabinet", cabinet), ("wardrobe", wardrobe),
                     ("shelf", shelf), ("bed", bed), ("barrel", barrel), ("drum", drum),
                     ("cratebig", cratebig), ("crate", crate), ("rug", rug),
                     ("machine", machine), ("fireplace", fireplace), ("ladder", ladder),
                     ("lamp", lamp)]:
        im = fn()
        if name not in ("rug", "fireplace"):
            outline_alpha(im)
        save(im, os.path.join(PD, name + ".png"))


if __name__ == "__main__":
    main()
