"""重画值班室里那具遗体：半躺在椅子上，头歪着，一只手垂下来。

原来那张 24×24 是一团米色（远看像面包），认不出是人。
现在 40×32：椅子、歪头、垂手、嘴角的白末分开画，缩在场景里也读得出来。

用法：python3 tools/paint_corpse.py   → assets/px2/obj/body.png
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
W, H = 40, 32

CLEAR = (0, 0, 0, 0)
EDGE = (18, 15, 14, 255)
WOOD_D = (46, 34, 26, 255)
WOOD = (70, 52, 38, 255)
WOOD_L = (92, 70, 50, 255)

COAT_D = (32, 36, 46, 255)
COAT = (52, 58, 72, 255)
COAT_L = (72, 80, 96, 255)
SKIN_D = (150, 128, 100, 255)
SKIN = (186, 164, 130, 255)
SKIN_L = (206, 186, 152, 255)
HAIR = (58, 46, 38, 255)
BLOOD = (120, 96, 78, 255)   # 嘴角的白末，偏灰
FOAM = (206, 200, 186, 255)
SHOE = (34, 30, 28, 255)


def px(im, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        im.putpixel((x, y), c)


def rect(im, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(im, x, y, c)


def ellipse(im, cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            u = (x - cx) / max(0.1, rx)
            v = (y - cy) / max(0.1, ry)
            if u * u + v * v <= 1.0:
                px(im, x, y, c)


im = Image.new("RGBA", (W, H), CLEAR)

# ---- 椅子：靠背在左，人往后仰 ----
rect(im, 3, 6, 6, 25, WOOD)          # 靠背板
rect(im, 3, 6, 3, 25, WOOD_D)        # 背板左缘暗
rect(im, 6, 6, 6, 25, WOOD_L)        # 背板右缘受光
rect(im, 2, 4, 7, 5, WOOD_L)         # 靠背顶横档
rect(im, 2, 23, 26, 26, WOOD)        # 座面
rect(im, 2, 23, 26, 23, WOOD_L)      # 座面前沿受光
rect(im, 3, 27, 5, 30, WOOD_D)       # 前腿
rect(im, 22, 27, 24, 30, WOOD_D)     # 后腿
rect(im, 2, 30, 6, 31, EDGE)
rect(im, 21, 30, 25, 31, EDGE)

# ---- 身子：深色外套，背贴靠背，往前瘫 ----
ellipse(im, 15, 19, 7.4, 6.2, COAT)      # 躯干
rect(im, 9, 14, 20, 22, COAT)
rect(im, 9, 14, 9, 22, COAT_D)           # 后背暗
rect(im, 20, 15, 20, 22, COAT_L)         # 前襟受光
rect(im, 12, 17, 17, 21, COAT_D)         # 前襟的暗缝
rect(im, 13, 8, 19, 14, COAT)            # 肩颈
rect(im, 13, 8, 13, 14, COAT_D)

# 垂下来的那只手
rect(im, 20, 20, 22, 26, COAT_L)
rect(im, 21, 26, 23, 28, SKIN_D)
rect(im, 22, 28, 24, 29, SKIN)
px(im, 24, 29, EDGE)

# 搭在腿上的一只手
ellipse(im, 17, 22, 2.2, 1.4, SKIN)
ellipse(im, 18, 22, 1.4, 1.0, SKIN_L)

# ---- 头：往右后歪，脸朝上 ----
ellipse(im, 16, 9, 4.6, 4.4, SKIN)
ellipse(im, 15, 8, 4.0, 3.8, SKIN_L)
ellipse(im, 18, 9, 3.0, 3.4, SKIN_D)     # 背光那半
rect(im, 12, 5, 17, 6, HAIR)             # 头发压在上缘
ellipse(im, 13, 6, 3.2, 2.2, HAIR)
px(im, 15, 8, (40, 34, 30, 255))         # 眼（半闭）
px(im, 18, 8, (40, 34, 30, 255))
px(im, 15, 10, SKIN_D)                   # 鼻
rect(im, 16, 12, 19, 13, BLOOD)          # 嘴角的白末
px(im, 17, 13, FOAM)
px(im, 18, 13, FOAM)
px(im, 19, 12, FOAM)

# ---- 腿：膝盖弯着，脚搭在座面前沿 ----
rect(im, 24, 21, 30, 23, COAT_D)
rect(im, 29, 22, 33, 25, COAT)
rect(im, 32, 24, 35, 27, SHOE)
rect(im, 33, 26, 36, 27, EDGE)

# ---- 统一描一圈边：跟场景里其他物件一个厚度 ----
out = im.copy()
for y in range(H):
    for x in range(W):
        if im.getpixel((x, y))[3] != 0:
            continue
        near = False
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and im.getpixel((nx, ny))[3] > 0:
                if im.getpixel((nx, ny)) != EDGE:
                    near = True
        if near:
            out.putpixel((x, y), EDGE)

out.save(ROOT / "assets/px2/obj/body.png")
print("body.png", out.size)
