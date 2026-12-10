"""v27 验收图：七人剪影 / 村口实机（外部传入）/ 霍尔曼·凯拉 立绘与小人同框。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
PX = os.path.join(ROOT, "docs/px")
CD = os.path.join(ROOT, "assets/px2/chars")
PRH = os.path.join(ROOT, "assets/px2/portraits/hi")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

NAMES = [("player", "来客"), ("holman", "霍尔曼"), ("cole", "老科尔"),
         ("ned", "内德"), ("betty", "贝蒂"), ("kayla", "凯拉"), ("tom", "汤姆")]


def font(sz):
    return ImageFont.truetype(FONT, sz, index=2)


def shadow(d, cx, by, w):
    for i, a in ((w, 40), (w * 2 // 3, 70), (w // 3, 110)):
        d.ellipse([cx - i, by - i * 0.22, cx + i, by + i * 0.22], fill=(20, 18, 14, a))


def sprite(id, col=0, row=0):
    im = Image.open(os.path.join(CD, id + ".png")).convert("RGBA")
    return im.crop((col * 64, row * 64, col * 64 + 64, row * 64 + 64))


def silhouette():
    S = 3
    cell, pad = 130, 20
    W = pad * 2 + cell * 7
    H = 275
    canvas = Image.new("RGBA", (W, H), (46, 50, 46, 255))
    d = ImageDraw.Draw(canvas, "RGBA")
    for i, (id, name) in enumerate(NAMES):
        sp = sprite(id).resize((64 * S, 64 * S), Image.NEAREST)
        x = pad + i * cell + (cell - 64 * S) // 2
        shadow(d, x + 32 * S, 215, 20 * S)
        canvas.alpha_composite(sp, (x, 215 - 61 * S))
        d.text((x + 30 * S - 16, 222), name, font=font(15), fill=(226, 220, 205))
    canvas.save(os.path.join(PX, "v27_silhouette.png"))


def compare(id, name):
    sp = sprite(id).resize((64 * 6, 64 * 6), Image.NEAREST)
    por = Image.open(os.path.join(PRH, id + ".png")).convert("RGBA")
    por = por.resize((por.width // 2, por.height // 2), Image.LANCZOS)  # 256×320
    W = 40 + sp.width + 30 + por.width + 40
    H = 30 + max(sp.height, por.height) + 50
    cv = Image.new("RGBA", (W, H), (40, 44, 42, 255))
    d = ImageDraw.Draw(cv, "RGBA")
    d.text((20, 12), f"{name} · 小人（v27 CC0 帧表）", font=font(18), fill=(228, 222, 206))
    shadow(d, 20 + sp.width // 2, 30 + sp.height - 8, 80)
    cv.alpha_composite(sp, (20, 32))
    d.text((20 + sp.width + 30, 12), "立绘（v26，未改）", font=font(18), fill=(228, 222, 206))
    cv.alpha_composite(por, (20 + sp.width + 30, 32))
    cv.save(os.path.join(PX, f"v27_cmp_{id}.png"))


def main():
    os.makedirs(PX, exist_ok=True)
    silhouette()
    compare("holman", "霍尔曼")
    compare("kayla", "凯拉")
    print("ok")


if __name__ == "__main__":
    main()
