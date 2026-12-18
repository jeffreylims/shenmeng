"""把世界小人身上那件衣服换成和对话立绘同一个色系。

只动指定的几组颜色（衣服），按亮度排进目标色阶：暗的还暗、亮的还亮，
阴影关系不变，所以不会糊成一团。原图先备份到 chars/_src/。

用法：python3 tools/recolor_chars.py            # 出图到 assets/px2/chars/<id>.png
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CH = ROOT / "assets/px2/chars"
SRC = CH / "_src"

# 每个人：源色（这件衣服上出现的颜色）→ 目标色阶（暗→亮）
JOBS = {
    # 贝蒂：立绘是酒红上衣，小人原来是灰紫
    "betty": ([(74, 68, 80), (95, 85, 104), (74, 65, 78), (46, 40, 48), (63, 57, 66),
               (59, 53, 61), (120, 110, 122), (84, 74, 90)],
              [(52, 26, 30), (86, 34, 40), (118, 44, 48), (146, 66, 64)]),
    # 汤姆：立绘是深蓝外套，小人原来是土棕
    "tom": ([(91, 74, 53), (58, 49, 38), (71, 58, 42), (63, 50, 34), (117, 101, 79),
             (69, 55, 41), (80, 65, 47), (51, 42, 33)],
            [(30, 36, 50), (44, 54, 76), (58, 70, 96), (80, 94, 122)]),
    # 内德：立绘是灰蓝工装，小人原来是米黄
    "ned": ([(90, 79, 60), (138, 127, 104), (118, 107, 88), (100, 90, 74)],
            [(56, 62, 68), (84, 92, 100), (108, 118, 126)]),
}


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def ramp(t, target):
    x = max(0.0, min(1.0, t)) * (len(target) - 1)
    i = min(int(x), len(target) - 2)
    f = x - i
    a, b = target[i], target[i + 1]
    return tuple(int(round(a[k] + (b[k] - a[k]) * f)) for k in range(3))


def job(name, sources, target):
    src = SRC / f"{name}.png"
    if not src.exists():
        src = CH / f"{name}.png"
        SRC.mkdir(exist_ok=True)
        Image.open(src).save(SRC / f"{name}.png")
    im = Image.open(SRC / f"{name}.png").convert("RGBA")
    px = im.load()
    ls = [lum(c) for c in sources]
    lo, hi = min(ls), max(ls)
    table = {}
    for c in sources:
        t = (lum(c) - lo) / max(1.0, hi - lo)
        table[c] = ramp(t, target)
    out = 0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            hit = table.get((r, g, b))
            if hit is None:
                # 抗锯齿边缘：找最近的源色，只在很近时才换
                best, bd = None, 1e9
                for c in sources:
                    d = (c[0] - r) ** 2 + (c[1] - g) ** 2 + (c[2] - b) ** 2
                    if d < bd:
                        bd, best = d, c
                if bd <= 90:
                    hit = table[best]
            if hit is not None:
                px[x, y] = (hit[0], hit[1], hit[2], a)
                out += 1
    im.save(CH / f"{name}.png")
    print(f"{name}: {out} px 换色")


if __name__ == "__main__":
    for n, (s, t) in JOBS.items():
        job(n, s, t)
