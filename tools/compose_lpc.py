"""从 LPC（CC0 分层素材）合成 7 个角色的 4 向行走帧表。

输出：assets/px2/chars/<id>.png，256×256，4 列 × 4 行，单帧 64×64。
行序与游戏一致：0 下 / 1 上 / 2 左 / 3 右。
源：Universal LPC Spritesheet Character Generator 的 spritesheets 分层，
CC0 层来源见 assets/px2/chars/LICENSE-lpc.txt。
"""
import os
import sys
from PIL import Image

SRC = os.environ.get("LPC_SRC", "/tmp/packs/lpc/spritesheets")
ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "assets/px2/chars")

# 行：LPC walk 区在 8..11 行。0下 1上 2左 3右
ROW = {"down": 10, "up": 8, "left": 11, "right": 9}
COLS = [1, 3, 5, 7]

CHARS = {
    # id: 层列表（相对 spritesheets），从下往上叠
    "player": [
        "body/bodies/male.png",
        "head/heads/human/male/light.png",
        "hair/bangs/male/dark_brown.png",
        "torso/clothes/longsleeve/longsleeve/male/white.png",
        "torso/jacket/frock/male/navy.png",
        "legs/pants/male/charcoal.png",
        "feet/boots/male/black.png",
    ],
    "holman": [
        "body/bodies/muscular.png",
        "head/heads/human/male_gaunt/light.png",
        "hair/buzzcut/adult/dark_gray.png",
        "beards/mustache/basic/black.png",
        "torso/clothes/longsleeve/longsleeve/male/white.png",
        "torso/jacket/frock/male/forest.png",
        "legs/pants/male/charcoal.png",
        "feet/boots/male/brown.png",
        "hat/formal/bowler/adult/black.png",
    ],
    "cole": [
        "body/bodies/male.png",
        "head/heads/human/male_elderly/light.png",
        "hair/bangs/male/white.png",
        "beards/beard/basic/white.png",
        "torso/clothes/longsleeve/longsleeve/male/white.png",
        "torso/aprons/apron/male/brown.png",
        "legs/pants/male/brown.png",
        "feet/shoes/male/black.png",
    ],
    "ned": [
        "body/bodies/male.png",
        "head/heads/human/male/light.png",
        "hair/bangslong/male/black.png",
        "torso/clothes/longsleeve/longsleeve/male/bluegray.png",
        "torso/clothes/vest/male/charcoal.png",
        "legs/pants/male/bluegray.png",
        "feet/boots/male/black.png",
        "hat/cloth/bandana2/adult/black.png",
    ],
    "betty": [
        "body/bodies/female.png",
        "head/heads/human/female/light.png",
        "hair/bangs_bun/adult/chestnut.png",
        "torso/clothes/longsleeve/longsleeve/female/brown.png",
        "torso/aprons/apron/female/white.png",
        "legs/skirts/plain/female/brown.png",
        "feet/shoes/female/black.png",
    ],
    "kayla": [
        "body/bodies/female.png",
        "head/heads/human/female/light.png",
        "hair/bangslong/female/black.png",
        "torso/clothes/longsleeve/longsleeve/female/bluegray.png",
        "legs/skirts/plain/female/charcoal.png",
        "feet/shoes/female/brown.png",
        "cape/solid/female/bluegray.png",
    ],
    "tom": [
        "body/bodies/muscular.png",
        "head/heads/human/male_plump/light.png",
        "hair/bangs/male/gray.png",
        "beards/beard/basic/white.png",
        "torso/jacket/frock/male/walnut.png",
        "legs/pants/male/brown.png",
        "feet/boots/male/brown.png",
    ],
}


def compose(layers):
    # LPC 原序：身体 → 头 → 眼 → 头发 → 衣帽
    eyes = []
    rest = [l for l in layers if not l.startswith("eyes/")]
    if eyes:
        cut = 0
        for i, l in enumerate(rest):
            if l.startswith("hair/"):
                cut = i + 1
        rest[cut:cut] = eyes
    layers = rest
    base = None
    for rel in layers:
        p = os.path.join(SRC, rel)
        if not os.path.exists(p):
            raise SystemExit("missing layer: " + rel)
        im = Image.open(p).convert("RGBA")
        if base is None:
            base = Image.new("RGBA", im.size, (0, 0, 0, 0))
        base.alpha_composite(im, (0, 0))
    return base


def grade(im, sat=0.88, val=1.0):
    """压饱和、微降亮度，贴近灰角灯的冷灰调。"""
    import colorsys
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            r2, g2, b2 = colorsys.hsv_to_rgb(hh, ss * sat, vv * val)
            px[x, y] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
    return im


def frame(sheet, row, col):
    return sheet.crop((col * 64, row * 64, col * 64 + 64, row * 64 + 64))


def main():
    os.makedirs(OUT, exist_ok=True)
    for cid, layers in CHARS.items():
        sheet = grade(compose(layers))
        if cid == "ned":
            # 鸭舌帽底座带一根红羽毛，抹掉，改成炭灰帽
            px = sheet.load()
            for y in range(sheet.height):
                for x in range(sheet.width):
                    r, g, b, a = px[x, y]
                    if a and r > 100 and g < 90 and b < 90:
                        px[x, y] = (52, 52, 58, a)
        out = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        for r, name in enumerate(["down", "up", "left", "right"]):
            for c, col in enumerate(COLS):
                out.alpha_composite(frame(sheet, ROW[name], col), (c * 64, r * 64))
        out.save(os.path.join(OUT, cid + ".png"))
        print("wrote", cid)
    # 预览图（4 人 × 4 帧）
    prev = Image.new("RGBA", (7 * 4 * 64, 4 * 64), (28, 30, 34, 255))
    for i, cid in enumerate(CHARS):
        im = Image.open(os.path.join(OUT, cid + ".png"))
        for r in range(4):
            prev.alpha_composite(im.crop((0, r * 64, 4 * 64, r * 64 + 64)), (i * 256, r * 64))
    prev.save("/tmp/lpc_all.png")


if __name__ == "__main__":
    main()
