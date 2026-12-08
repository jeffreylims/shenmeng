"""生活小物 + 墙面挂饰：给每间房补可翻的东西，全部非碰撞。

窄图都按真实像素尺寸画，进游戏按原尺寸铺在格子里。
"""
import os
from PIL import Image, ImageDraw

from artkit import C, P

ROOT = os.path.join(os.path.dirname(__file__), "..")
PD = os.path.join(ROOT, "assets/px2/props")
W0, W1, W2, W3, W4 = P["wood"]
WH = P["wood_hi"]


def new(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def cup():
    im, d = new(22, 20)
    d.polygon([(4, 8), (18, 8), (16, 18), (6, 18)], fill=C("#8d8371"))
    d.polygon([(5, 9), (9, 9), (8, 17), (6, 17)], fill=C("#a89d88"))
    d.ellipse([4, 4, 18, 12], fill=C("#5e5748"), outline=C("#b5aa94"))
    d.ellipse([7, 7, 15, 10], fill=C("#3a352a"))
    # 缺口
    d.polygon([(17, 7), (20, 9), (17, 11)], fill=(0, 0, 0, 0))
    d.line([4, 18, 18, 18], fill=C("#4a4437"))
    return im


def paper(name, color, lines=4):
    im, d = new(24, 22)
    d.polygon([(2, 4), (21, 2), (22, 19), (4, 21)], fill=C(color), outline=C("#a8987c"))
    for i in range(lines):
        y = 7 + i * 3
        d.line([5, y, 18, y - 1], fill=C("#5a5040"))
    return im


def pickle_jar():
    im, d = new(20, 30)
    d.rectangle([4, 8, 16, 27], fill=C("#6c7a63"), outline=C("#8fa08a"))
    d.rectangle([4, 8, 16, 12], fill=C("#83937a"))
    d.rectangle([5, 3, 15, 8], fill=C("#4a4437"), outline=C("#7d7460"))
    for y in (14, 18, 22):
        d.ellipse([6, y, 12, y + 4], fill=C("#7f8a4c"))
    return im


def comb():
    im, d = new(26, 12)
    d.rectangle([2, 4, 24, 9], fill=C(W2), outline=C(W0))
    for x in range(4, 24, 2):
        d.line([x, 9, x, 12], fill=C(W3))
    d.line([3, 5, 23, 5], fill=C(WH))
    return im


def candle():
    im, d = new(16, 26)
    d.rectangle([5, 8, 11, 22], fill=C("#cbbfa2"), outline=C("#9a8f75"))
    d.line([6, 9, 6, 21], fill=C("#e3d8bb"))
    d.ellipse([4, 21, 12, 25], fill=C("#6a6150"))
    d.line([8, 8, 8, 4], fill=C("#2b2418"))
    d.ellipse([7, 2, 9, 5], fill=C("#e0a24a"))
    return im


def oilcan():
    im, d = new(24, 22)
    d.rectangle([3, 9, 17, 20], fill=C("#5b6a63"), outline=C("#7f9087"))
    d.polygon([(17, 10), (22, 4), (23, 6), (18, 12)], fill=C("#6d7d74"))
    d.rectangle([6, 6, 10, 9], fill=C("#4a564f"))
    d.line([4, 20, 16, 20], fill=C("#333b36"))
    return im


def rag():
    im, d = new(24, 16)
    d.polygon([(2, 6), (20, 4), (22, 12), (4, 14)], fill=C("#8a7c62"), outline=C("#6a5f4b"))
    d.line([5, 8, 15, 7], fill=C("#a89a7e"))
    d.line([6, 11, 18, 10], fill=C("#6d6149"))
    return im


def boots():
    im, d = new(26, 20)
    for x0 in (2, 14):
        d.rectangle([x0, 4, x0 + 8, 14], fill=C("#3f382c"), outline=C("#5e5442"))
        d.rectangle([x0, 13, x0 + 10, 18], fill=C("#332d23"), outline=C("#5a5140"))
        d.line([x0 + 1, 5, x0 + 1, 13], fill=C("#6b6049"))
    return im


def wall_antlers():
    im, d = new(36, 28)
    d.rectangle([10, 2, 26, 26], fill=C(W1), outline=C(W0))
    d.rectangle([12, 4, 24, 24], fill=C(W2))
    for i in range(3):
        d.line([12, 8 + i * 5, 24, 8 + i * 5], fill=C(W0))
    d.arc([13, 9, 23, 19], 200, 340, fill=C("#b9ac8e"))
    return im


def wall_board():
    im, d = new(36, 26)
    d.rectangle([2, 2, 34, 24], fill=C("#4e4132"), outline=C(W0))
    d.line([2, 2, 34, 2], fill=C(WH))
    for i in range(3):
        d.rectangle([6, 6 + i * 6, 14, 9 + i * 6], fill=C("#c9bfa5"))
        d.line([16, 7 + i * 6, 30, 7 + i * 6], fill=C("#7d7460"))
    return im


def wall_photo():
    im, d = new(26, 30)
    d.rectangle([2, 2, 24, 28], fill=C(W1), outline=C(W0))
    d.rectangle([5, 5, 21, 25], fill=C("#7c7a6c"), outline=C("#a8a596"))
    d.ellipse([10, 9, 16, 15], fill=C("#c0b7a0"))
    d.polygon([(8, 22), (19, 22), (17, 15), (10, 15)], fill=C("#55605c"))
    return im


def wall_shift():
    im, d = new(36, 26)
    d.rectangle([2, 2, 34, 24], fill=C("#3f3d33"), outline=C("#6d6a58"))
    d.rectangle([5, 5, 31, 21], fill=C("#cfc5a6"))
    for i in range(4):
        d.line([8, 8 + i * 3, 28, 8 + i * 3], fill=C("#5c5340"))
        d.rectangle([8, 8 + i * 3, 10, 9 + i * 3], fill=C("#8c3a30"))
    return im


def wall_map():
    im, d = new(36, 30)
    d.rectangle([2, 2, 34, 28], fill=C("#b7a988"), outline=C(W0))
    for i in range(4):
        d.line([4, 6 + i * 5, 32, 7 + i * 5], fill=C("#8c7c5e"))
    d.line([8, 8, 14, 20], fill=C("#4a6a72"))
    d.line([14, 20, 26, 14], fill=C("#4a6a72"))
    d.ellipse([22, 12, 26, 16], fill=C("#8a3a30"))
    return im


ITEMS = {
    "cup": cup, "order_slip": lambda: paper("order_slip", "#c6bb9d", 4),
    "receipt": lambda: paper("receipt", "#d2c8ab", 6),
    "pickle_jar": pickle_jar, "comb": comb, "candle": candle,
    "oilcan": oilcan, "rag": rag, "boots": boots,
    "wall_antlers": wall_antlers, "wall_board": wall_board, "wall_photo": wall_photo,
    "wall_shift": wall_shift, "wall_map": wall_map,
}


def main():
    for n, fn in ITEMS.items():
        im = fn()
        im.save(os.path.join(PD, n + ".png"))
        print(n, im.size)


if __name__ == "__main__":
    main()
