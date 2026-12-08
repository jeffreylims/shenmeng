"""村口三块店招：木板 + 铁艺吊架 + 刻字（酒馆 / 杂货 / 凯拉）。

字用 Noto Sans CJK Bold 在 16px 上二值化，再压进像素板里，保证 64×32 上能读。
输出：assets/px2/props/sign_tavern.png / sign_store.png / sign_kayla.png（64×32）
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 64, 32
OUT = os.path.join(os.path.dirname(__file__), "..", "assets/px2/props")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

BOARD = (74, 52, 34, 255)
FRAME = (38, 26, 17, 255)
CREAM = (232, 210, 168, 255)
SHADOW = (26, 18, 11, 255)
IRON = (44, 40, 38, 255)


def font(px):
    return ImageFont.truetype(FONT, px, index=2)  # index 2 = SC


def text_mask(s):
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    f = font(19)
    bb = d.textbbox((0, 0), s, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - tw) // 2 - bb[0], (H - th) // 2 - bb[1] + 1), s, font=f, fill=255)
    return im.point(lambda v: 255 if v > 110 else 0)


def sign(s):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 吊架：立杆 + 横臂 + 两个环
    d.rectangle([3, 0, 5, H - 1], fill=IRON)
    d.rectangle([3, 5, 12, 7], fill=IRON)
    d.rectangle([9, 8, 10, 10], fill=IRON)
    # 板
    d.rectangle([12, 6, W - 1, H - 1], fill=FRAME)
    d.rectangle([13, 7, W - 2, H - 2], fill=BOARD)
    for y in range(9, H - 3, 4):
        d.rectangle([14, y, W - 3, y], fill=(88, 62, 40, 255))
    # 刻字：先阴影后亮字，做出凹刻感
    m = text_mask(s)
    im.paste(SHADOW, (0, 1), m)
    im.paste(CREAM, (0, 0), m)
    # 板角钉
    for (x, y) in [(14, 9), (W - 4, 9), (14, H - 4), (W - 4, H - 4)]:
        d.point((x, y), fill=(150, 122, 84, 255))
    return im


if __name__ == "__main__":
    for name, s in [("sign_tavern", "酒馆"), ("sign_store", "杂货"), ("sign_kayla", "凯拉")]:
        sign(s).save(os.path.join(OUT, name + ".png"))
        print("sign", name)
