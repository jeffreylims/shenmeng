"""重画地面/水面/地板瓦片：手绘笔触、错缝可平铺、同源光（左上受光）。"""
import math
import os
import random
from PIL import Image

from artkit import P, C, mix, canvas, put, speckle, vline, hline, blob, save

ROOT = os.path.join(os.path.dirname(__file__), "..")
TD = os.path.join(ROOT, "assets/px2/tiles")
T = 32


def grass(seed):
    r = random.Random(seed)
    im = canvas(T, T, P["grass"][2])
    px = im.load()
    # 大块明暗斑：低频，手绘感靠不规则边界
    for _ in range(9):
        cx, cy = r.randrange(-4, 36), r.randrange(-4, 36)
        rad = r.randint(4, 9)
        col = r.choice([P["grass"][0], P["grass"][1], P["grass"][3], P["grass"][4]])
        for y in range(max(0, cy - rad), min(T, cy + rad)):
            for x in range(max(0, cx - rad), min(T, cx + rad)):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                edge = rad + (r.random() - 0.5) * 2.2
                if d < edge:
                    px[x, y] = C(col)
    # 草叶：2–4px 短弯，深底 + 亮尖
    for _ in range(26):
        x, y = r.randrange(2, 30), r.randrange(3, 30)
        h = r.randint(2, 4)
        lean = r.choice([-1, 0, 1])
        dark = C(P["grass"][0])
        lite = C(P["grass_hi"])
        for i in range(h):
            put(im, x + (lean * i) // 2, y - i, dark)
        put(im, x + (lean * h) // 2, y - h, lite)
    # 苔点
    speckle(im, P["grass"][5], 6, r, size=1)
    speckle(im, "#1b2718", 5, r, size=1)
    return im


def dirt(seed):
    r = random.Random(seed)
    im = canvas(T, T, P["dirt"][2])
    px = im.load()
    # 层次：上浅下深（外侧来的光）
    for y in range(T):
        t = y / T
        c = P["dirt"][3] if t < 0.45 else (P["dirt"][2] if t < 0.8 else P["dirt"][1])
        for x in range(T):
            if ((x * 5 + y * 3) % 11) / 11.0 < 0.18:
                c = P["dirt"][1] if c == P["dirt"][3] else P["dirt"][3]
            px[x, y] = C(c)
    # 车辙：断续的浅坑，不画成两条直线
    for yc in (10, 22):
        x = 0
        while x < T:
            ln = r.randint(3, 8)
            gap = r.randint(2, 5)
            yy = yc + r.randint(-1, 1)
            for i in range(ln):
                if x + i < T:
                    put(im, x + i, yy, C(P["dirt"][0]))
                    put(im, x + i, yy + 1, C(P["dirt"][1]))
            x += ln + gap
    # 石子：亮面 + 暗底
    for _ in range(7):
        x, y = r.randrange(1, 30), r.randrange(1, 30)
        put(im, x, y, C(P["pebble"][1]))
        put(im, x + 1, y, C(P["pebble"][1]))
        put(im, x, y + 1, C(P["pebble"][2]))
    speckle(im, P["dirt_hi"], 5, r)
    speckle(im, "#2c2219", 8, r)
    return im


def sand(seed, wet=False):
    r = random.Random(seed)
    base = P["sand_wet"] if wet else P["sand"][2 + (seed % 2)]
    im = canvas(T, T, base)
    px = im.load()
    # 沙纹：稀疏短横线，不铺满
    for _ in range(2):
        x, y = r.randrange(0, 24), r.randrange(2, 30)
        ln = r.randint(4, 9)
        for i in range(ln):
            put(im, x + i, y, C(P["sand"][1] if not wet else "#4a453e"))
            put(im, x + i, y + 1, C(P["sand_hi"]))
    # 贝壳/亮点
    for _ in range(2):
        x, y = r.randrange(2, 30), r.randrange(2, 30)
        put(im, x, y, C("#c9bfa6"))
        put(im, x + 1, y, C(P["sand_hi"]))
    speckle(im, P["sand_hi"], 2, r)
    speckle(im, "#4a453d", 2, r)
    return im


def sand_water(side, seed=0):
    """沙/水过渡：一半沙一半水，交界处一条湿沙带 + 浪花点。"""
    r = random.Random(300 + seed)
    im = sand(seed).copy()
    px = im.load()
    for y in range(T):
        for x in range(T):
            inn = (side == "n" and y < T // 2) or (side == "s" and y >= T // 2) \
                or (side == "w" and x < T // 2) or (side == "e" and x >= T // 2)
            if inn:
                w = math.sin((x * 0.6 + y * 0.9) + seed) * 0.5
                px[x, y] = C(P["sea"][2] if w > 0 else P["sea"][1])
    # 交界湿沙 + 泡沫
    for i in range(T):
        if side in ("n", "s"):
            y = T // 2 if side == "s" else T // 2 - 1
            put(im, i, y, C(P["sand_wet"]))
            if r.random() < 0.45:
                put(im, i, y + (1 if side == "s" else -1), C("#9fb2b8"))
        else:
            x = T // 2 if side == "e" else T // 2 - 1
            put(im, x, i, C(P["sand_wet"]))
            if r.random() < 0.45:
                put(im, x + (1 if side == "e" else -1), i, C("#9fb2b8"))
    return im


def water(phase):
    r = random.Random(100 + phase)
    im = canvas(T, T, P["sea"][2])
    px = im.load()
    for y in range(T):
        for x in range(T):
            w = math.sin((x * 0.28 + y * 0.55) + phase * 1.7) + 0.5 * math.sin(x * 0.12 - y * 0.2)
            if w > 0.85:
                px[x, y] = C(P["sea"][3])
            elif w < -0.8:
                px[x, y] = C(P["sea"][1])
    # 浪线：短横笔触 + 高光尖
    for _ in range(4):
        x, y = r.randrange(0, 26), r.randrange(2, 30)
        ln = r.randint(3, 6)
        for i in range(ln):
            put(im, x + i, y, C(P["sea"][4]))
        put(im, x + ln, y, C(P["sea_hi"]))
        put(im, x + ln - 1, y - 1, C(P["sea_hi"]))
    speckle(im, P["sea"][0], 6, r)
    return im


def deck(seed):
    r = random.Random(seed)
    im = canvas(T, T, P["wood"][3])
    px = im.load()
    # 横板（栈道横向铺）
    for row in range(4):
        y0 = row * 8
        c = [P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][3]][row]
        for y in range(y0, y0 + 8):
            for x in range(T):
                px[x, y] = C(c)
        hline(im, y0, 0, T, C(P["wood"][0]))          # 板缝
        hline(im, y0 + 1, 0, T, C(P["wood"][4]))
        hline(im, y0 + 7, 0, T, C(P["wood"][1]))
        # 木纹
        for _ in range(3):
            gx = r.randrange(0, 26)
            gy = y0 + r.randrange(2, 6)
            for i in range(r.randint(4, 9)):
                put(im, gx + i, gy, C(P["wood"][2]))
        # 钉
        put(im, 3, y0 + 4, C("#8a8172"))
        put(im, 28, y0 + 4, C("#8a8172"))
    return im


def rock(seed):
    r = random.Random(500 + seed)
    im = canvas(T, T, "#00000000")
    # 不规则石块：外轮廓手绘抖动
    cx, cy, rx, ry = 16, 18, r.randint(9, 12), r.randint(7, 9)
    pts = []
    for a in range(0, 360, 12):
        rad = math.radians(a)
        rr = 1 + (r.random() - 0.5) * 0.22
        pts.append((cx + math.cos(rad) * rx * rr, cy + math.sin(rad) * ry * rr))
    for y in range(T):
        for x in range(T):
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
                    inside = not inside
                j = i
            if not inside:
                continue
            # 同源光：左上亮
            d = math.hypot(x - (cx - rx * 0.35), y - (cy - ry * 0.45)) / (rx * 1.1)
            idx = max(0, min(4, int((1 - d) * 4.4)))
            im.load()[x, y] = C(P["stone"][idx])
    # 描边
    for i in range(len(pts)):
        x, y = int(pts[i][0]), int(pts[i][1])
        put(im, x, y, C(P["stone"][0]))
    # 裂纹 + 苔
    for _ in range(2):
        x, y = r.randrange(8, 24), r.randrange(8, 22)
        for i in range(r.randint(3, 6)):
            put(im, x + i, y + (i // 3), C(P["stone"][0]))
    speckle(im, P["grass"][1], 4, r, 8, 12, 26, 26)
    speckle(im, P["stone_hi"], 3, r, 8, 8, 24, 20)
    return im


def cliff(seed):
    r = random.Random(700 + seed)
    im = canvas(T, T, P["stone"][1])
    px = im.load()
    for y in range(T):
        for x in range(T):
            band = (y // 5 + seed) % 3
            px[x, y] = C([P["stone"][1], P["stone"][2], P["stone"][3]][band])
    for y in range(0, T, 5):
        hline(im, y, 0, T, C(P["stone"][0]))
        hline(im, y + 1, 0, T, C(P["stone"][4]) if y < 16 else C(P["stone"][2]))
    speckle(im, P["stone"][0], 10, r)
    speckle(im, P["stone_hi"], 5, r)
    return im


def floor_wood(seed):
    """室内木地板：2 列宽板，木纹稀疏随机，缝细不抢。"""
    r = random.Random(900 + seed)
    im = canvas(T, T, P["floor"][4])
    px = im.load()
    for col in range(2):
        x0 = col * 16
        c = [P["floor"][4], P["floor"][3]][(col + seed) % 2]
        for x in range(x0, x0 + 16):
            for y in range(T):
                px[x, y] = C(c)
        vline(im, x0, 0, T, C(P["floor"][1]))
        vline(im, x0 + 1, 0, T, C(P["floor"][4]))
        for _ in range(2):
            gx = x0 + r.randrange(3, 12)
            gy = r.randrange(0, 24)
            ln = r.randint(4, 9)
            for i in range(ln):
                put(im, gx + (i // 5), gy + i, C(P["floor"][3]))
        if r.random() < 0.5:
            bx, by = x0 + r.randrange(2, 12), r.randrange(0, 28)
            for dy in range(0, 3):
                for dx in range(0, 3):
                    put(im, bx + dx, by + dy, C(P["floor"][2]))
        put(im, x0 + r.randrange(3, 13), r.randrange(2, 30), C("#b09368"))
    return im


def floor_stone(seed):
    r = random.Random(1100 + seed)
    im = canvas(T, T, P["flag"][2])
    px = im.load()
    for y in range(T):
        for x in range(T):
            if ((x // 16 + y // 16) % 2) == 0:
                px[x, y] = C(P["flag"][2])
            else:
                px[x, y] = C(P["flag"][3])
    # 砖缝
    hline(im, 15, 0, T, C(P["flag"][0]))
    hline(im, 16, 0, T, C(P["flag"][1]))
    vline(im, 15, 0, 16, C(P["flag"][0]))
    vline(im, 31, 16, T, C(P["flag"][0]))
    speckle(im, P["flag"][4], 8, r)
    speckle(im, P["flag"][0], 8, r)
    return im


def main():
    os.makedirs(TD, exist_ok=True)
    for i in range(3):
        save(grass(i), os.path.join(TD, f"grass{i}.png"))
    for i in range(3):
        save(dirt(i), os.path.join(TD, f"dirt{i}.png"))
    for i in range(3):
        save(sand(i), os.path.join(TD, f"sand{i}.png"))
    for i in range(3):
        save(water(i), os.path.join(TD, f"water{i}.png"))
    for i in range(3):
        save(deck(i), os.path.join(TD, f"deck{i}.png"))
    for i in range(6):
        save(rock(i), os.path.join(TD, f"rock{i}.png"))
    for i in range(4):
        save(cliff(i), os.path.join(TD, f"cliff{i}.png"))
    for i in range(3):
        save(floor_wood(i), os.path.join(TD, f"floor_wood{i}.png"))
    save(floor_stone(0), os.path.join(TD, "floor_stone.png"))
    for side in ("n", "s", "w", "e"):
        save(sand_water(side), os.path.join(TD, f"sand_water_{side}.png"))


if __name__ == "__main__":
    main()
