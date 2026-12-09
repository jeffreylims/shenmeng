"""手绘草簇装饰：3 种 32×32 透明底草簇，撒在草格上打破瓦片重复。"""
import os, random
from PIL import Image
TD = os.path.join(os.path.dirname(__file__), "..", "assets/px2/decor")
PAL = ["#2b3722", "#3a4a2d", "#475a34", "#54693c", "#637946", "#728a50", "#82995b"]

def C(h):
    h = h.lstrip("#")
    return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), 255)

def tuft(n):
    r = random.Random(700 + n)
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cx = 16 + r.randint(-3, 3)
    base = 26
    for b in range(r.randint(5, 8)):
        bx = cx + r.randint(-7, 7)
        hgt = r.randint(7, 13)
        lean = 1 if bx > cx else -1
        l2 = lean if b % 3 != 0 else 0
        for i in range(hgt):
            xx = bx + (l2 * i) // 4
            if i >= hgt - 2: col = PAL[6]
            elif i >= hgt - 5: col = PAL[5]
            elif i >= 2: col = PAL[3]
            else: col = PAL[1]
            for w in range(1 if r.random() < 0.35 else 2):
                im.putpixel((max(0, min(31, xx + w)), max(0, min(31, base - i))), C(col))
    for w in range(-4, 5):
        im.putpixel((max(0, min(31, cx + w)), base + 1), C(PAL[0]))
    return im

def main():
    os.makedirs(TD, exist_ok=True)
    for n in range(3):
        tuft(n).save(os.path.join(TD, f"tuft{n}.png"))
    print("tuft0..2 done")

if __name__ == "__main__":
    main()
