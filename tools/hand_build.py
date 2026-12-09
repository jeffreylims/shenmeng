"""v24 第三批：建筑立面 —— 瓦垄屋顶 + 灰泥木架墙 + 门窗/栏杆/楼梯。

原则：
- 屋顶不是横条木板，是「一垄压一垄」的瓦：每垄 8px，垄顶 1px 受光，垄下 2px 压暗，
  竖缝每垄错开半片，片与片之间有明度差。
- 墙面是灰泥底 + 木架（立柱、横梁、斜撑），灰泥上有雨痕/污渍，木架有木纹与钉。
- 门要门框厚度 + 木板竖缝 + 铁铰链 + 门把手 + 门下缝影。
- 窗要 4 格分扇 + 玻璃冷暖反光 + 窗棂厚度 + 窗台。
- 全部 32×32，可无缝拼。
"""
import math
import os
import random

from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")
TD = os.path.join(ROOT, "assets/px2/tiles")
T = 32


def C(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), C(c) if isinstance(c, str) else c)


def rect(im, x0, y0, x1, y1, col):
    for y in range(y0, y1):
        for x in range(x0, x1):
            put(im, x, y, col)


# ---- 瓦 ----
R = ["#707b88", "#5f6a77", "#4c5663", "#3b444f", "#2f3741"]
R_HI = "#8f99a6"
R_SH = "#1e242b"      # 瓦下阴影
R_JOINT = "#2b3138"   # 瓦缝


def roof_course(im, y0, r, phase=0, SW=11):
    """一垄瓦：扁瓦片（宽 11 高 8），每垄错开半片；瓦下 2px 压暗做叠压厚度。"""
    for i in range(-1, 4):
        x0 = i * SW + phase * 5
        tone = r.choice([R[1], R[2], R[2], R[3]])
        for dy in range(8):
            for dx in range(SW):
                x = (x0 + dx) % T
                y = y0 + dy
                if dy == 0:
                    col = R_HI
                elif dy == 1:
                    col = R[0]
                elif dy <= 4:
                    col = tone
                elif dy == 5:
                    col = R[3]
                elif dy == 6:
                    col = R_SH
                else:
                    col = R_SH
                if (dy == 0 and dx in (0, SW - 1)) or dy == 7:
                    col = R_SH
                put(im, x, y, col)
        for dy in range(1, 6):
            put(im, x0 % T, y0 + dy, R_JOINT)
            put(im, (x0 + SW - 1) % T, y0 + dy, R[0])
        if r.random() < 0.4:
            put(im, (x0 + r.randint(2, SW - 3)) % T, y0 + r.randint(2, 4), R[3])


def roof(seed):
    r = random.Random(500 + seed)
    im = Image.new("RGBA", (T, T), C(R[2]))
    for i in range(4):
        roof_course(im, i * 8, r, (i % 2) * 4)
    return im


def roof_eave():
    """最后一垄 + 檐口出挑：瓦口压暗，檐板下一条深影。"""
    r = random.Random(507)
    im = roof(3)
    rect(im, 0, 26, T, 29, R[4])
    rect(im, 0, 29, T, 31, "#20262c")
    rect(im, 0, 31, T, 32, "#14181c")
    for x in range(T):                      # 檐板高光一根
        put(im, x, 27, "#4e5762")
    for _ in range(6):                      # 檐下滴水痕
        x = r.randrange(T)
        put(im, x, 30, "#31383f")
    return im


def roof_ridge():
    """屋脊：两排压顶瓦，脊顶受光，两侧压暗。"""
    r = random.Random(511)
    im = Image.new("RGBA", (T, T), C(R[2]))
    for y in range(0, 10):
        put_a = R_HI if y == 0 else R[0] if y < 3 else R[1] if y < 7 else R[2]
        for x in range(T):
            put(im, x, y, put_a)
    for x in range(T):                      # 脊瓦竖缝
        if x % 6 == 0:
            for y in range(1, 8):
                put(im, x, y, R_JOINT)
    rect(im, 0, 9, T, 11, R[4])             # 脊背投影
    for i in range(2):
        roof_course(im, 11 + i * 8, r, (i + 1) % 2 * 4)
    rect(im, 0, 26, T, 29, R[4])
    rect(im, 0, 29, T, 32, R_SH)
    return im


def roof_side():
    """山墙边：瓦口收头 + 竖向封边板。"""
    r = random.Random(513)
    im = roof(4)
    rect(im, 0, 0, 5, 32, "#3a2b1e")
    rect(im, 4, 0, 5, 32, "#241a12")
    for y in range(0, 32, 4):               # 封边木板横缝
        rect(im, 0, y, 4, y + 1, "#4a3826")
    for y in range(0, 32, 8):               # 瓦口收边的钉
        put(im, 1, y, "#887264")
        put(im, 2, y, "#5a4a38")
    return im


# ---- 墙 ----
PL = ["#b3aa8f", "#bcb297", "#c8bd9f"]   # 灰泥（暗→亮）
PL_SH = "#948b73"
WOOD = ["#3a2a1c", "#4a3626", "#5b4430", "#6b5138"]
WOOD_HI = "#8a6a48"


def wall_stone():
    """灰泥墙 + 木架立柱/横梁 + 雨痕污渍。"""
    r = random.Random(520)
    im = Image.new("RGBA", (T, T), C(PL[1]))
    for y in range(T):                      # 灰泥纵向明暗（上亮下暗）
        t = y / 31.0
        col = PL[2] if t < 0.3 else PL[1] if t < 0.72 else PL[0]
        for x in range(T):
            put(im, x, y, col)
    for _ in range(26):                     # 泥面颗粒
        put(im, r.randrange(T), r.randrange(T), C(PL_SH))
    for _ in range(10):
        put(im, r.randrange(T), r.randrange(T), C(PL[2]))
    # 雨痕：从上方往下淡出
    for _ in range(3):
        x = r.randrange(2, 30)
        ln = r.randint(6, 16)
        for i in range(ln):
            put(im, x, 2 + i, C(PL_SH, 200) if i < ln * 0.5 else C(PL_SH, 140))
    # 木架：左右立柱 + 上横梁 + 中间斜撑
    for x0 in (0, 26):
        rect(im, x0, 0, x0 + 6, 32, WOOD[2])
        rect(im, x0, 0, x0 + 1, 32, WOOD[1])
        rect(im, x0 + 5, 0, x0 + 6, 32, WOOD[0])
        for y in range(0, 32, 5):
            put(im, x0 + 2, y, WOOD_HI)
    rect(im, 0, 0, T, 4, WOOD[2])
    rect(im, 0, 0, T, 1, WOOD_HI)
    rect(im, 0, 3, T, 4, WOOD[0])
    rect(im, 0, 27, T, 30, WOOD[2])         # 底梁
    rect(im, 0, 27, T, 28, WOOD[1])
    rect(im, 0, 29, T, 30, WOOD[0])
    for i in range(3):                      # 木架钉
        put(im, 3 + i * 9, 1, "#6b5442")
    return im


def wall_top():
    """二层墙：灰泥更亮 + 木架更窄（上面受光面）。"""
    r = random.Random(522)
    im = wall_stone()
    for y in range(4, 27):
        for x in range(6, 26):
            put(im, x, y, C("#c2b99c" if y < 12 else PL[2]))
    for _ in range(10):
        put(im, r.randrange(6, 26), r.randrange(4, 26), C(PL[1]))
    rect(im, 0, 26, T, 28, WOOD[1])
    rect(im, 0, 28, T, 32, "#2a1d14")       # 檐下暗影
    return im


def wall_eave():
    """檐下带：深木托梁 + 阴影，承接屋瓦。"""
    im = Image.new("RGBA", (T, T), C("#2a2019"))
    for y in range(T):
        for x in range(T):
            put(im, x, y, C("#221a13" if y > 20 else "#2f241b"))
    rect(im, 0, 0, T, 2, "#4a3826")
    for x in range(2, T, 7):                # 托梁
        rect(im, x, 2, x + 3, 18, WOOD[2])
        rect(im, x, 2, x + 1, 18, WOOD[3])
        rect(im, x + 2, 2, x + 3, 18, WOOD[0])
    rect(im, 0, 18, T, 22, "#1a130e")
    rect(im, 0, 22, T, 24, "#4a3826")
    rect(im, 0, 24, T, 32, "#2a2019")
    return im


# ---- 门窗 ----
def door():
    r = random.Random(530)
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    rect(im, 2, 0, 30, 32, WOOD[1])                 # 门框
    rect(im, 2, 0, 30, 2, WOOD[3])
    rect(im, 3, 3, 29, 32, WOOD[2])                 # 门扇
    for x in range(5, 29, 5):                        # 竖板缝
        rect(im, x, 4, x + 1, 31, WOOD[0])
        rect(im, x + 1, 4, x + 2, 31, WOOD[3])
    for _ in range(14):                              # 木纹
        put(im, r.randrange(4, 29), r.randrange(4, 31), C(WOOD[0]))
    rect(im, 4, 4, 28, 5, WOOD_HI)
    for x in range(4, 28, 4):                        # 上部小格窗
        rect(im, x, 7, x + 1, 14, WOOD[0])
    rect(im, 4, 7, 28, 8, WOOD[0])
    rect(im, 5, 8, 27, 13, "#4a5560")                # 门芯板
    for y in (18, 27):                               # 铁铰链
        rect(im, 3, y, 12, y + 3, "#3a3a34")
        rect(im, 3, y, 12, y + 1, "#6a675c")
        rect(im, 11, y, 12, y + 3, "#22221e")
    rect(im, 22, 22, 26, 25, "#59544a")              # 门把
    rect(im, 23, 22, 25, 23, "#807a6c")
    rect(im, 0, 31, T, 32, "#1b1410")                # 门下缝影
    return im


def window():
    r = random.Random(532)
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    rect(im, 3, 2, 29, 31, WOOD[2])                  # 窗框
    rect(im, 3, 2, 29, 3, WOOD_HI)
    rect(im, 3, 30, 29, 31, WOOD[0])
    rect(im, 6, 5, 26, 29, "#2e3a42")                # 玻璃底
    # 冷暖反光：左上冷白、右下暖
    for y in range(5, 29):
        for x in range(6, 26):
            t = ((x - 6) / 19.0 + (y - 5) / 23.0) / 2
            if t < 0.35:
                base = (58, 70, 82)          # 左上冷反光
            elif t < 0.62:
                base = (120, 92, 62)
            else:
                base = (196, 150, 96)        # 暖窗光
            put(im, x, y, base)
    for i in range(10):                              # 玻璃斜高光
        put(im, 7 + i, 26 - i, "#a8bcc4")
        put(im, 8 + i, 26 - i, "#7f949c")
    rect(im, 15, 5, 17, 29, WOOD[2])                 # 竖窗棂
    rect(im, 6, 16, 26, 18, WOOD[2])                 # 横窗棂
    rect(im, 15, 5, 16, 29, WOOD_HI)
    rect(im, 6, 16, 26, 17, WOOD_HI)
    rect(im, 1, 29, 31, 32, "#241a12")               # 窗台
    rect(im, 1, 29, 31, 30, WOOD[3])
    put(im, 4, 4, "#7d97a2")                          # 钉
    put(im, 27, 4, "#7d97a2")
    return im


def rail():
    r = random.Random(534)
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    rect(im, 0, 6, T, 11, WOOD[2])                    # 扶手
    rect(im, 0, 6, T, 7, WOOD_HI)
    rect(im, 0, 10, T, 11, WOOD[0])
    rect(im, 0, 22, T, 25, WOOD[1])                   # 下横档
    for x in (4, 15, 26):                              # 立柱
        rect(im, x, 8, x + 3, 31, WOOD[2])
        rect(im, x, 8, x + 1, 31, WOOD[3])
        rect(im, x + 2, 8, x + 3, 31, WOOD[0])
    for x in range(0, T, 4):                           # 竖条栏杆
        if x % 11 == 0:
            continue
        rect(im, x, 11, x + 1, 22, WOOD[1])
    rect(im, 0, 31, T, 32, "#1b1410")
    return im


def stairs():
    r = random.Random(536)
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    for i in range(4):                                 # 四级踏步
        y = 2 + i * 8
        rect(im, 0, y, T, y + 8, WOOD[2] if i % 2 else WOOD[1])
        rect(im, 0, y, T, y + 1, WOOD_HI)              # 踏面前缘受光
        rect(im, 0, y + 6, T, y + 8, WOOD[0])          # 踢面压暗
        for _ in range(3):
            put(im, r.randrange(T), r.randrange(y + 1, y + 6), C(WOOD[0]))
    rect(im, 0, 32 - 2, T, 32, "#1b1410")
    return im


def colors(im):
    return len({p for p in im.convert("RGBA").getdata() if p[3] > 0})


OUTS = {
    "roof": lambda: roof(1), "roof_mid0": lambda: roof(0), "roof_mid1": lambda: roof(1),
    "roof_eave": roof_eave, "roof_ridge": roof_ridge, "roof_side": roof_side,
    "wall_stone": wall_stone, "wall_top": wall_top, "wall_eave": wall_eave,
    "door": door, "window": window, "rail": rail, "stairs": stairs,
}


def main():
    for name, fn in OUTS.items():
        im = fn()
        im.save(os.path.join(TD, name + ".png"))
        print(f"{name:<12} colors={colors(im)}")


if __name__ == "__main__":
    main()
