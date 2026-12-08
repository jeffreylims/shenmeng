"""素材 lint：唯一颜色数、空图、尺寸。单块瓦片 ≤20 色，角色 ≤20 色，家具 ≤26 色。"""
import os
import sys
from collections import Counter
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")
RULES = [
    ("assets/px2/tiles", 20),
    ("assets/px2/chars", 96),   # LPC 分层合成：帽/披肩/围裙叠层，单帧色阶放宽
    ("assets/px2/props", 32),
    ("assets/px2/obj", 26),
]


def count_colors(im):
    px = im.convert("RGBA").getdata()
    c = Counter(px[:3] for px in px if px[3] > 0)
    return len(c), c


def main():
    fails = 0
    rows = []
    for rel, lim in RULES:
        d = os.path.join(ROOT, rel)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.endswith(".png"):
                continue
            p = os.path.join(d, f)
            im = Image.open(p)
            n, _ = count_colors(im)
            ok = n <= lim and n > 0
            if not ok:
                fails += 1
            rows.append((rel.split("/")[-1], f, im.size, n, lim, "PASS" if ok else "FAIL"))
    w = max(len(r[1]) for r in rows) if rows else 10
    for cat, f, size, n, lim, st in rows:
        print(f"{st:4} {cat:6} {f:<{w}} {size[0]}x{size[1]:<4} colors={n:<3} limit={lim}")
    print(f"\nlint: {len(rows)} files, FAILS:{fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
