"""室内：木地板、石板、木墙。32×32，有限色板。"""
import os
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")
TD = os.path.join(ROOT, "assets/px2/tiles")


def C(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def save(im, n):
    im.save(os.path.join(TD, n + ".png"))
    print("wrote", n)


def wood_floor(seed):
    im = Image.new("RGBA", (32, 32), C("#6a4f36"))
    px = im.load()
    # 每 8px 一条木板，板缝暗，板面有两道细纹
    for band in range(4):
        y0 = band * 8
        for y in range(y0, y0 + 8):
            for x in range(32):
                px[x, y] = C("#6a4f36")
        for x in range(32):
            px[x, y0 + 7] = C("#463222")
        for x in range(32):
            px[x, y0] = C("#755841")
        # 交错竖缝
        cut = (band * 13 + seed * 7) % 32
        for y in range(y0, y0 + 7):
            px[cut, y] = C("#4e3826")
        # 木纹
        for x in range(0, 32, 3):
            yy = y0 + ((x + seed) % 6) + 1
            if yy < y0 + 7:
                px[x, yy] = C("#755841")
    return im


def stone_floor(seed):
    im = Image.new("RGBA", (32, 32), C("#565550"))
    px = im.load()
    for y in range(32):
        for x in range(32):
            px[x, y] = C("#565550")
    # 石块：16×16 错缝
    for gy in range(2):
        for gx in range(2):
            x0, y0 = gx * 16, gy * 16
            for y in range(y0, y0 + 16):
                for x in range(x0, x0 + 16):
                    px[x, y] = C("#5d5c56" if (x + y) % 7 else "#585750")
            for x in range(x0, x0 + 16):
                px[x, y0] = C("#3f3e39")
                px[x, y0 + 15] = C("#3f3e39")
            for y in range(y0, y0 + 16):
                px[x0, y] = C("#3f3e39")
    return im


def wood_wall(seed, ledge=False):
    im = Image.new("RGBA", (32, 32), C("#463424"))
    px = im.load()
    for y in range(32):
        for x in range(32):
            px[x, y] = C("#463424")
    # 竖向木板
    for x in range(0, 32, 8):
        for y in range(32):
            px[x, y] = C("#33251a")
            px[x + 1, y] = C("#524030")
    if ledge:
        for x in range(32):
            for y in range(0, 4):
                px[x, y] = C("#2a1d14")
        for x in range(32):
            px[x, 31] = C("#5c4835")
    return im


def main():
    for i in range(3):
        save(wood_floor(i), "floor_wood%d" % i)
    save(wood_floor(3), "floor_wood_dark")
    save(stone_floor(0), "floor_stone")
    save(wood_wall(1, True), "wall_front")
    save(wood_wall(2), "wall_left")
    save(wood_wall(3), "wall_right")
    save(wood_wall(4), "wall_wood")


if __name__ == "__main__":
    main()
