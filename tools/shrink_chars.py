"""把 256×256（4 行 × 4 列、单帧 64、内部其实是 2× 放大）的帧表压成 128×128 的 1:1 真像素。
游戏里按 32px 画，屏幕上一个像素就是一个像素，不再出现 2×2 色块。
"""
import sys, glob, os
from PIL import Image

for f in sorted(glob.glob("assets/px2/chars/*.png")):
    im = Image.open(f).convert("RGBA")
    if im.size != (256, 256):
        print("skip", f, im.size); continue
    small = im.resize((128, 128), Image.NEAREST)
    # 检查：源图每个 2×2 块是否同色，同色才敢直接抽一格
    px = im.load()
    bad = 0
    for y in range(0, 256, 2):
        for x in range(0, 256, 2):
            a = px[x, y]
            if a[3] == 0:
                continue
            if px[x + 1, y] != a or px[x, y + 1] != a or px[x + 1, y + 1] != a:
                bad += 1
    small.save(f)
    print(f"{os.path.basename(f)} -> 128x128  非2x2块:{bad}")
