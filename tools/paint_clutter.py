"""室内生活感补件：墙上的挂物 + 地上的杂物。

v35 第 4 项要的是"别让人圈出一块空着的方形地面"，所以这里补十件小东西：
墙上——渔网、绳圈、油灯、告示、鱼骨、旧钟；地上——木桶、麻袋、酒瓶、木板。
画法跟已有家具一致：深棕描边 + 平涂色块，每张不超过 32 色（lint 限制）。
"""
import math
import os

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "assets/px2/props")

OUTL = (42, 26, 16, 255)
WOOD = (107, 74, 46, 255)
WOOD_HI = (138, 98, 60, 255)
WOOD_LO = (74, 48, 28, 255)
ROPE = (184, 154, 98, 255)
ROPE_LO = (140, 113, 68, 255)
ROPE_HI = (214, 190, 138, 255)
METAL = (122, 130, 140, 255)
METAL_LO = (86, 92, 102, 255)
METAL_HI = (168, 176, 186, 255)
PAPER = (216, 201, 160, 255)
PAPER_LO = (184, 166, 120, 255)
PAPER_HI = (236, 226, 196, 255)
INK = (88, 76, 56, 255)
GLASS = (74, 106, 82, 255)
GLASS_HI = (128, 168, 138, 255)
GLASS_LO = (44, 66, 52, 255)
FLAME = (242, 193, 78, 255)
FLAME_LO = (224, 138, 42, 255)
RED = (176, 58, 46, 255)
BONE = (226, 220, 204, 255)
BONE_LO = (176, 168, 148, 255)
SACK = (166, 138, 96, 255)
SACK_LO = (128, 102, 68, 255)
SACK_HI = (196, 172, 128, 255)


def new(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def box(d, x0, y0, x1, y1, fill, outline=OUTL):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def save(im, name):
    im.save(os.path.join(OUT, name + ".png"))
    print(name, im.size)


def net():
    """渔网：木钉挂着一片菱形网眼。"""
    im, d = new(48, 42)
    box(d, 21, 0, 26, 4, WOOD_HI)
    for y in range(5, 40):
        t = (y - 5) / 35.0
        half = int(20 - t * 7)
        for x in range(24 - half, 24 + half + 1):
            a = (x + y) % 6 == 0
            b = (x - y) % 6 == 0
            if a or b:
                im.putpixel((x, y), ROPE if (a and b) else ROPE_LO)
        if y % 6 == 5:
            for x in range(24 - half, 24 + half + 1):
                im.putpixel((x, y), ROPE_HI)
    for x in range(18, 31, 4):
        box(d, x, 38, x + 1, 40, METAL_LO)
    for y in range(5, 40):
        t = (y - 5) / 35.0
        half = int(20 - t * 7)
        im.putpixel((24 - half, y), OUTL)
        im.putpixel((24 + half, y), OUTL)
    save(im, "net")


def ropecoil():
    """绳圈：一圈套一圈。"""
    im, d = new(30, 30)
    for i, r in enumerate(range(13, 3, -3)):
        col = [ROPE_LO, ROPE, ROPE_HI][i % 3]
        d.ellipse([15 - r, 16 - r, 15 + r, 16 + r], outline=OUTL)
        d.ellipse([15 - r + 1, 17 - r, 15 + r - 1, 15 + r], outline=col)
    box(d, 13, 0, 16, 3, ROPE_HI)
    save(im, "ropecoil")


def oillamp():
    """油灯：铁支架托着一只玻璃罩。"""
    im, d = new(22, 32)
    box(d, 9, 0, 12, 3, METAL_LO)
    d.line([10, 3, 10, 12], fill=OUTL, width=3)
    d.line([11, 3, 11, 12], fill=METAL, width=1)
    box(d, 5, 12, 16, 15, METAL)
    d.line([5, 13, 16, 13], fill=METAL_HI)
    box(d, 7, 16, 14, 24, GLASS)
    d.line([8, 17, 8, 23], fill=GLASS_HI)
    d.line([14, 17, 14, 23], fill=GLASS_LO)
    box(d, 9, 18, 12, 23, FLAME)
    d.point([10, 20], fill=(255, 244, 200, 255))
    d.point([11, 19], fill=FLAME_LO)
    box(d, 6, 25, 15, 26, METAL_LO)
    save(im, "oillamp")


def notice():
    """告示：图钉钉着的一张纸。"""
    im, d = new(26, 32)
    box(d, 2, 2, 23, 29, PAPER)
    d.line([3, 3, 22, 3], fill=PAPER_HI)
    d.line([2, 28, 23, 28], fill=PAPER_LO)
    for i, y in enumerate(range(8, 26, 3)):
        w = [16, 18, 12, 17, 14, 10][i % 6]
        d.line([5, y, 5 + w, y], fill=INK)
    box(d, 11, 0, 14, 3, RED)
    save(im, "notice")


def fishbone():
    """鱼骨：晒干挂在墙上的。"""
    im, d = new(38, 22)
    box(d, 17, 0, 19, 2, ROPE_LO)
    d.line([4, 11, 30, 11], fill=BONE_LO, width=1)
    d.line([4, 10, 30, 10], fill=BONE, width=1)
    for x in range(8, 28, 3):
        d.line([x, 10, x - 2, 5], fill=BONE)
        d.line([x, 11, x - 2, 16], fill=BONE_LO)
    d.polygon([(30, 6), (36, 11), (30, 16)], fill=BONE, outline=OUTL)
    d.point([33, 10], fill=OUTL)
    d.polygon([(4, 11), (0, 6), (1, 11), (0, 16)], fill=BONE, outline=OUTL)
    save(im, "fishbone")


def clock():
    """旧钟：木框圆钟。"""
    im, d = new(28, 30)
    d.ellipse([1, 2, 26, 27], fill=WOOD, outline=OUTL)
    d.ellipse([3, 4, 24, 25], fill=PAPER, outline=WOOD_LO)
    d.ellipse([4, 5, 23, 24], outline=PAPER_HI)
    for a in range(12):
        x = 13.5 + math.cos(a * math.pi / 6) * 8
        y = 14.5 + math.sin(a * math.pi / 6) * 8
        im.putpixel((int(x), int(y)), INK)
    d.line([13, 14, 8, 14], fill=OUTL, width=1)
    d.line([13, 14, 10, 19], fill=OUTL, width=1)
    d.point([13, 14], fill=RED)
    box(d, 12, 0, 15, 2, WOOD_HI)
    save(im, "clock")


def bucket():
    """木桶：铁箍 + 提梁。"""
    im, d = new(30, 28)
    d.arc([4, 0, 25, 16], 180, 360, fill=METAL_LO, width=2)
    d.polygon([(4, 9), (25, 9), (23, 26), (6, 26)], fill=WOOD, outline=OUTL)
    for x in (9, 14, 19):
        d.line([x, 10, x, 25], fill=WOOD_LO)
    d.line([5, 12, 24, 12], fill=METAL, width=2)
    d.line([6, 22, 23, 22], fill=METAL, width=2)
    d.line([6, 10, 23, 10], fill=WOOD_HI)
    save(im, "bucket")


def sack():
    """麻袋：扎口鼓肚。"""
    im, d = new(30, 30)
    d.polygon([(9, 6), (20, 6), (26, 14), (25, 27), (5, 27), (4, 14)], fill=SACK, outline=OUTL)
    d.polygon([(10, 2), (19, 2), (20, 6), (9, 6)], fill=SACK_HI, outline=OUTL)
    d.line([9, 6, 20, 6], fill=ROPE_LO, width=2)
    d.line([7, 14, 8, 25], fill=SACK_HI)
    d.line([22, 15, 22, 25], fill=SACK_LO)
    d.line([11, 18, 17, 18], fill=SACK_LO)
    save(im, "sack")


def bottle():
    """酒瓶（画成 24 宽，PropRect 按格宽放大后才是正常瓶子大小）。"""
    im, d = new(24, 28)
    box(d, 10, 0, 13, 3, GLASS_LO)
    box(d, 9, 3, 14, 9, GLASS)
    box(d, 6, 9, 17, 27, GLASS)
    d.line([7, 10, 7, 26], fill=GLASS_HI)
    d.line([16, 10, 16, 26], fill=GLASS_LO)
    box(d, 8, 15, 15, 21, PAPER_LO)
    save(im, "bottle")


def plank():
    """木板：钉子还在上头。"""
    im, d = new(58, 14)
    box(d, 0, 2, 57, 11, WOOD_HI)
    d.line([1, 3, 56, 3], fill=(168, 126, 82, 255))
    d.line([1, 10, 56, 10], fill=WOOD)
    for x in (6, 50):
        box(d, x, 5, x + 1, 7, METAL_LO)
    d.line([20, 6, 38, 6], fill=WOOD)
    save(im, "plank")


if __name__ == "__main__":
    net()
    ropecoil()
    oillamp()
    notice()
    fishbone()
    clock()
    bucket()
    sack()
    bottle()
    plank()
