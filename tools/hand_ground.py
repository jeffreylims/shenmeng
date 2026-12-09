"""手绘笔触地表 v24：草地 / 泥土 / 沙 / 海 / 栈桥。

思路：不做「整片噪点铺满」，改成
1) 底色做上下微渐变（月光从上方来）；
2) 主体细节成簇——草叶成簇、土块成团、沙纹成带；
3) 每簇自带受光尖与根部阴影，色阶 5–7 档柔和过渡，过渡处才用抖动；
4) 低饱和暖灰打底，绿色压冷压灰，避免荧光绿。

输出：assets/px2/tiles/{grass0..2,dirt0..2,sand0,water0..2,deck0..2}
"""
import math
import os
import random

from PIL import Image

TD = os.path.join(os.path.dirname(__file__), "..", "assets/px2/tiles")
T = 32

# 夜草地：灰橄榄，5 阶
G = ["#242d21", "#2c3727", "#34412d", "#3d4b33", "#48573a", "#556440"]
G_HI = "#65734a"
# 土路：暖灰褐
D = ["#3c3227", "#463a2d", "#514334", "#5c4d3b", "#685742", "#746348"]
# 湿沙 / 干沙
S = ["#4b473e", "#575349", "#655f52", "#6f6858", "#7d7563", "#8d8471"]
# 海
W = ["#152433", "#1a2c3d", "#203448", "#263d53", "#2d465e"]
W_HI = "#4d6b84"
W_FOAM = "#8aa4b4"
# 栈桥木
K = ["#33241a", "#3e2c1f", "#4a3526", "#563f2c", "#634a34", "#70563c"]
K_HI = "#82684a"


def C(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def quant(im, hexes):
    """把笔触结果压回有限色板：逐像素取最近色，保住手绘笔触的形，不保无限色。"""
    pal = [C(h) for h in hexes]
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c[3] == 0:
                continue
            best, bd = pal[0], 10 ** 9
            for q in pal:
                d = (c[0] - q[0]) ** 2 + (c[1] - q[1]) ** 2 + (c[2] - q[2]) ** 2
                if d < bd:
                    bd, best = d, q
            px[x, y] = (best[0], best[1], best[2], c[3])
    return im


def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)


def vgrad(im, top, bottom):
    """底色做一条极缓的上下渐变，相邻阶只在交界处抖一格。"""
    for y in range(im.height):
        t = y / (im.height - 1)
        c = [int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)]
        for x in range(im.width):
            n = 1 if random.random() < 0.06 else 0
            im.putpixel((x, y), (min(255, c[0] + n), min(255, c[1] + n), min(255, c[2] + n), 255))


def grass(n):
    """草地：底色偏亮灰绿，草簇少而粗（2px 叶宽、6–11px 高），簇根压暗、叶尖提亮。"""
    r = random.Random(1000 + n)
    im = Image.new("RGBA", (T, T), C("#4a5a3c"))
    # 大块斑：远处受光的亮草皮 / 踩秃的暗块
    for _ in range(6):
        cx, cy = r.randrange(0, 31), r.randrange(0, 31)
        rx, ry = r.randint(4, 9), r.randint(3, 6)
        col = r.choice(["#526443", "#465538", "#3e4c32", "#566847"])
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / max(1, rx)) ** 2 + ((y - cy) / max(1, ry)) ** 2 <= 1 and r.random() > 0.3:
                    put(im, x, y, C(col))
    # 草簇
    for _ in range(12):
        cx = r.randrange(2, 31)
        cy = r.randrange(7, 32)
        lean = r.choice([-1, -1, 0, 1])
        for b in range(r.randint(4, 7)):
            bx = cx + r.randint(-4, 4)
            hgt = r.randint(6, 11)
            l2 = lean if b % 2 == 0 else 0
            for i in range(hgt):
                xx = bx + (l2 * i) // 4
                if i >= hgt - 2:
                    col = "#81965c"
                elif i >= hgt - 5:
                    col = "#6d8250"
                elif i >= 2:
                    col = "#5c7045"
                else:
                    col = "#425034"
                put(im, xx, cy - i, C(col))
                put(im, xx + 1, cy - i, C("#425034") if i < hgt - 3 else C(col))
            for w in range(3):
                put(im, bx + w, cy + 1, C("#2f3a24"))
    # 零星小叶 / 枯草
    for _ in range(5):
        x, y = r.randrange(1, 31), r.randrange(1, 31)
        c = r.choice(["#7a7353", "#948c69", "#39462e"])
        put(im, x, y, C(c))
        if r.random() < 0.5:
            put(im, x + 1, y, C(c))
    return quant(im, ["#4a5a3c", "#526443", "#465538", "#3e4c32", "#566847", "#39462e",
                      "#425034", "#5c7045", "#6d8250", "#81965c", "#2f3a24", "#7a7353", "#948c69"])


def dirt(n):
    r = random.Random(1100 + n)
    im = Image.new("RGBA", (T, T), C(D[3]))
    # 土块团
    for _ in range(9):
        cx, cy = r.randrange(1, 31), r.randrange(1, 31)
        rx, ry = r.randint(2, 5), r.randint(1, 3)
        col = C(D[3] if r.random() < 0.6 else D[5])
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / max(1, rx)) ** 2 + ((y - cy) / max(1, ry)) ** 2 <= 1:
                    put(im, x, y, col)
                    if y == cy - ry:
                        put(im, x, y, C(D[5]))  # 顶面受光
    # 碎石
    for _ in range(7):
        x, y = r.randrange(1, 30), r.randrange(1, 30)
        put(im, x, y, C("#847a68"))
        put(im, x + 1, y, C("#6b6252"))
        put(im, x, y + 1, C("#3d362b"))
    # 脚印：两道浅坑
    for _ in range(2):
        x, y = r.randrange(3, 26), r.randrange(4, 27)
        for i in range(3):
            put(im, x + i, y, C(D[2]))
            put(im, x + i, y + 1, C(D[1]))
        put(im, x - 1, y, C(D[4]))
        put(im, x + 3, y, C(D[4]))
    # 深色湿痕
    for _ in range(2):
        x, y = r.randrange(2, 28), r.randrange(2, 28)
        for i in range(r.randint(3, 6)):
            put(im, x + i, y + (i // 3), C(D[1]))
    return quant(im, D + ["#847a68", "#6b6252", "#3d362b", "#2c251d"])


def sand(n):
    r = random.Random(1200 + n)
    im = Image.new("RGBA", (T, T), C(S[3]))
    # 风纹：三道浅弧
    for k in range(3):
        yy = 7 + k * 9 + r.randint(-1, 1)
        for x in range(T):
            y = yy + int(1.6 * math.sin((x + k * 7) * 0.55))
            put(im, x, y, C(S[5]))
            put(im, x, y + 1, C(S[2]))
    # 沙粒：稀疏点，不铺满
    for _ in range(84):
        x, y = r.randrange(T), r.randrange(T)
        put(im, x, y, C(r.choice([S[5], S[4], S[2], S[1]])))
    # 受潮深斑（近水一侧更暗）
    for _ in range(3):
        cx, cy = r.randrange(3, 29), r.randrange(10, 31)
        rx, ry = r.randint(3, 6), r.randint(2, 4)
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and r.random() > 0.4:
                    put(im, x, y, C(S[1] if r.random() < 0.5 else S[2]))
    # 小石子与贝壳
    for _ in range(4):
        x, y = r.randrange(1, 30), r.randrange(1, 30)
        put(im, x, y, C("#9a9384"))
        put(im, x + 1, y, C("#7c7567"))
        put(im, x, y + 1, C("#5c564b"))
    return quant(im, S + ["#9a9384", "#7c7567", "#5c564b", "#4c473f"])


def water(n):
    r = random.Random(1300 + n)
    im = Image.new("RGBA", (T, T), C(W[2]))   # 所有水面变体同一底色，拼接不出现块状明暗
    # 远处水平色带：深浅两条，宽度不同
    for y0, h, col in ((4, 3, W[3]), (13, 4, W[2]), (24, 5, W[1])):
        for y in range(y0, y0 + h):
            for x in range(T):
                if r.random() > 0.15:
                    put(im, x, y, C(col))
    # 两道浪脊：粗细不一、断口多，避免像扫描线
    for k, (yy, amp, ph) in enumerate(((9, 1.4, 0), (21, 1.8, 3.0))):
        x = 0
        while x < T:
            seg = r.randint(4, 11)
            thick = 1 if r.random() < 0.55 else 2
            for i in range(seg):
                xx = x + i
                if xx >= T: break
                y = yy + int(amp * math.sin((xx + ph * 8 + n * 5) * 0.42)) + (1 if i == seg - 1 else 0)
                for t in range(thick):
                    put(im, xx, y + t, C(W[4] if t == 0 and r.random() < 0.35 else W[3]))
                put(im, xx, y + thick, C(W[0]))
            if r.random() < 0.30:  # 浪尖只在少数浪段压一点亮
                fx = x + seg // 2
                y = yy + int(amp * math.sin((fx + ph * 8 + n * 5) * 0.42))
                put(im, fx, y - 1, C(W[4]))
            x += seg + r.randint(3, 8)
    # 水面反光碎点
    for _ in range(12):
        x, y = r.randrange(T), r.randrange(T)
        if r.random() < 0.5:
            put(im, x, y, C(W[4]))
    return quant(im, W + [W_HI, W_FOAM, "#0f1c28"])


def deck(n):
    r = random.Random(1400 + n)
    im = Image.new("RGBA", (T, T))
    vgrad(im, C(K[4]), C(K[2]))
    # 四块板，每块 8px，板缝错行
    for row in range(4):
        y0 = row * 8
        tone = C(r.choice([K[3], K[4], K[3], K[5]]))
        for y in range(y0 + 1, y0 + 8):
            for x in range(T):
                put(im, x, y, tone if r.random() > 0.08 else C(K[5]))
        # 顺纹长线
        for _ in range(4):
            gy = y0 + r.randint(2, 6)
            x = 0
            while x < T:
                ln = r.randint(3, 10)
                for i in range(ln):
                    if r.random() < 0.7:
                        put(im, x + i, gy, C(K[2] if r.random() < 0.5 else K[5]))
                x += ln + r.randint(2, 7)
        # 板缝：上暗下亮
        for x in range(T):
            put(im, x, y0, C(K[0]))
            put(im, x, y0 + 1, C(K[1]))
        # 板头接缝（错行）
        xx = (row * 11 + n * 7) % T
        for y in range(y0 + 1, y0 + 8):
            put(im, xx, y, C(K[0]))
        # 铁钉
        for nx in (3 + n % 3, 27 - n % 3):
            put(im, nx, y0 + 3, C("#2b2724"))
            put(im, nx + 1, y0 + 3, C("#4a453f"))
    # 受潮暗斑与磨损
    for _ in range(3):
        cx, cy = r.randrange(4, 28), r.randrange(4, 28)
        for y in range(cy - 2, cy + 3):
            for x in range(cx - 3, cx + 4):
                if r.random() > 0.55:
                    put(im, x, y, C(K[1]))
    return quant(im, K + [K_HI, "#2b2724", "#4a453f", "#241a12"])


def main():
    for n in range(6):
        grass(n).save(os.path.join(TD, f"grass{n}.png"))
    for n in range(4):
        water(n).save(os.path.join(TD, f"water{n}.png"))
    for n in range(3):
        dirt(n).save(os.path.join(TD, f"dirt{n}.png"))
        deck(n).save(os.path.join(TD, f"deck{n}.png"))
    for n in range(4):
        sand(n).save(os.path.join(TD, f"sand{n}.png"))
    sand(0).save(os.path.join(TD, "sand.png"))     # 旧单图回填，避免出现平涂沙地
    # 水陆过渡：沙底 + 靠水一侧压暗湿脚 + 一道断浪
    for d, (dx, dy) in {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}.items():
        base = sand(5).copy()
        wet = C(S[1]); foam = C("#9fb6c4")
        for i in range(T):
            for j in range(1, 4):
                x, y = (i, j - 1) if dy == -1 else (i, T - j) if dy == 1 else (j - 1, i) if dx == 1 else (T - j, i)
                if 0 <= x < T and 0 <= y < T:
                    put(base, x, y, wet) if j == 3 else put(base, x, y, C(S[2]))
            x, y = (i, 0) if dy == -1 else (i, T - 1) if dy == 1 else (0, i) if dx == 1 else (T - 1, i)
            if random.Random(i + ord(d)).random() < 0.45:
                put(base, x, y, foam)
        base.save(os.path.join(TD, f"sand_water_{d}.png"))
    print("hand ground: grass/dirt/sand/water/deck v24")


if __name__ == "__main__":
    main()
