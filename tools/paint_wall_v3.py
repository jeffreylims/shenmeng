"""室内墙三档：压条（亮）/ 板身（中）/ 踢脚（暗），墙面内部先分出三层明度，
再靠 DrawWorld 的冷色乘色和 3px 踢脚线与暖木地板拉开。

只覆盖 wall_wood / wall_left / wall_right / wall_front。
"""
import os
import random

from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")
TD = os.path.join(ROOT, "assets/px2/tiles")
T = 32


def C(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)


# ---- 墙：冷灰三档（顶亮、身中、脚暗） ----
W_CROWN = ["#848b93", "#8f959d", "#9aa0a8"]
W_BODY = ["#63696f", "#696f76", "#6f757c", "#5d636a"]
W_SEAM = "#464c53"
W_HI = "#8a9098"
W_LOW = "#565c63"
W_BASE = "#3c4046"
W_NAIL = "#33373c"


def wall(seed, side=None):
    r = random.Random(300 + seed)
    im = Image.new("RGBA", (T, T), C(W_BODY[1]))
    load = im.load()
    # 板身：竖板 8px
    for bx in range(0, T, 8):
        tone = C(r.choice(W_BODY))
        for y in range(3, T - 3):
            for x in range(bx, min(T, bx + 8)):
                load[x, y] = tone if r.random() > 0.12 else C(W_BODY[3])
        for y in range(3, T - 3):
            put(im, bx, y, C(W_SEAM))
            if bx + 1 < T:
                put(im, bx + 1, y, C(W_HI) if r.random() > 0.3 else tone)
            if bx + 7 < T:
                put(im, bx + 7, y, C(W_LOW))
        for _ in range(2):  # 钉眼
            x = bx + r.randint(2, 5)
            put(im, x, r.choice([8, T - 8]), C(W_NAIL))
    # 顶部压条 3px（最亮档）
    for y in range(0, 3):
        shade = C(W_CROWN[y])
        for x in range(T):
            put(im, x, y, shade)
    put_y = 3
    for x in range(T):
        put(im, x, put_y, C(W_SEAM))
    # 底部踢脚 3px（最暗档）
    for y in range(T - 3, T):
        shade = C(W_BASE if y == T - 1 else "#2b2f33")
        for x in range(T):
            put(im, x, y, shade)
    for x in range(T):
        put(im, x, T - 4, C(W_SEAM))
    # 侧墙/前墙：朝向一侧压深边，墙体转折读得出
    if side == "l":
        for y in range(T):
            for x in range(0, 2):
                put(im, x, y, C("#1c1f22"))
            put(im, 2, y, C(W_LOW))
    elif side == "r":
        for y in range(T):
            for x in range(T - 2, T):
                put(im, x, y, C("#1c1f22"))
            put(im, T - 3, y, C(W_LOW))
    elif side == "f":
        for x in range(T):
            for y in range(T - 2, T):
                put(im, x, y, C("#1b1e21"))
    return im



def colors(im):
    return len({p for p in im.convert("RGBA").getdata() if p[3] > 0})


def main():
    outs = {
        "wall_wood": wall(1),
        "wall_left": wall(2, "l"),
        "wall_right": wall(3, "r"),
        "wall_front": wall(4, "f"),
    }
    for name, im in outs.items():
        im.save(os.path.join(TD, name + ".png"))
        print(f"{name:<12} colors={colors(im)}")


if __name__ == "__main__":
    main()
