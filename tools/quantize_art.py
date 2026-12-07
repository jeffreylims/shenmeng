"""把超色数的图合并到限额内（median-cut），保留 alpha 边界。"""
import os
import sys
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")


def quant(path, limit):
    im = Image.open(path).convert("RGBA")
    alpha = im.getchannel("A")
    rgb = im.convert("RGB")
    q = rgb.quantize(colors=limit, method=Image.MEDIANCUT).convert("RGB")
    out = q.convert("RGBA")
    out.putalpha(alpha)
    # 完全透明的像素统一回 (0,0,0,0)
    out.save(path)
    n = len(set(p[:3] for p in out.getdata() if p[3] > 0))
    return n


def main():
    targets = []
    for rel, lim in [("assets/px2/tiles", 20), ("assets/px2/chars", 20),
                     ("assets/px2/props", 26), ("assets/px2/obj", 26)]:
        d = os.path.join(ROOT, rel)
        for f in sorted(os.listdir(d)):
            if not f.endswith(".png"):
                continue
            p = os.path.join(d, f)
            im = Image.open(p).convert("RGBA")
            n = len(set(px[:3] for px in im.getdata() if px[3] > 0))
            if n > lim:
                targets.append((p, lim))
    for p, lim in targets:
        n = quant(p, lim)
        print(f"{os.path.basename(p)} -> {n} colors (limit {lim})")


if __name__ == "__main__":
    main()
