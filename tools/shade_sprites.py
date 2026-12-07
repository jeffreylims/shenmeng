"""给现有小图补一层光：上缘冷白、下缘压暗、左右收边，不改轮廓。
用法: python3 tools/shade_sprites.py obj props/boat.png ...
"""
import sys, os
from collections import Counter
from PIL import Image

def shade(path, rim=(255, 246, 222), rim_k=0.30,
                    top_k=0.12, bot=(12, 9, 7), bot_k=0.38,
                    left_k=0.14, right_k=0.22, max_colors=22):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    src = im.copy()
    px = src.load()
    out = im.copy()
    op = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            def tr(nx, ny):
                return 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 0
            def blend(c, k):
                return (int(r * (1 - k) + c[0] * k), int(g * (1 - k) + c[1] * k),
                        int(b * (1 - k) + c[2] * k), a)
            nc = (r, g, b, a)
            if tr(x, y - 1):
                nc = blend(rim, rim_k)
            elif tr(x - 1, y):
                nc = blend(rim, left_k)
            elif tr(x, y + 1):
                nc = blend(bot, bot_k)
            elif tr(x + 1, y):
                nc = blend(bot, right_k)
            elif tr(x, y - 2):
                nc = blend(rim, top_k)
            op[x, y] = nc
    # 色数超限就按出现频次收一档
    cnt = Counter(p for p in out.getdata() if p[3] > 0)
    if len(cnt) > max_colors:
        keep = set(c for c, _ in cnt.most_common(max_colors))
        data = []
        for p in out.getdata():
            if p[3] == 0 or p in keep:
                data.append(p)
            else:
                nearest = min(keep, key=lambda k: (k[0]-p[0])**2 + (k[1]-p[1])**2 + (k[2]-p[2])**2)
                data.append((nearest[0], nearest[1], nearest[2], p[3]))
        out.putdata(data)
    out.save(path)
    return len(Counter(p for p in out.getdata() if p[3] > 0))

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p, shade(p))
