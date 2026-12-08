"""为梦图面板生成各地点的像素小图：取地图中心 8×6 格，按瓦片配色缩小成 64×48。"""
import os, json
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), "..")
TILE = os.path.join(ROOT, "assets/px2/tiles")
OUT = os.path.join(ROOT, "assets/px2/mapthumbs")
SCENES = ["village", "island", "room_office", "room_tavern", "room_store", "room_engine", "room_kayla"]
TW, TH = 8, 8   # 每格在缩略图里 8px

def pick(c, room):
    if room:
        return {".": "floor_wood0", "_": "floor_wood1", "F": "floor_wood_dark", "#": "wall_wood"}.get(c)
    return {
        ".": "grass0", ",": "dirt0", "s": "sand0", "~": "water0", "r": "rock0", "k": "rock1",
        "=": "deck0", "o": "deck1", "#": "wall_stone", "%": "wall_stone", "^": "roof_mid0",
        "w": "wall_stone", "T": "tree0", "b": "tree1", "R": "rail", "1": "wall_stone",
        "2": "wall_stone", "3": "wall_stone", "4": "wall_stone",
    }.get(c, "grass1" if not room else "floor_wood2")

def main():
    os.makedirs(OUT, exist_ok=True)
    for sc in SCENES:
        lines = open(os.path.join(ROOT, "assets/maps", sc + ".txt"), encoding="utf-8").read().split("\n")
        lines = [l for l in lines if l.strip()]
        room = sc.startswith("room_")
        w, h = len(lines[0]), len(lines)
        x0 = max(0, w // 2 - 4); y0 = max(0, h // 2 - 3)
        img = Image.new("RGBA", (TW * 8, TH * 6), (0, 0, 0, 255))
        dr = ImageDraw.Draw(img)
        for ty in range(6):
            for tx in range(8):
                x, y = x0 + tx, y0 + ty
                if y >= h or x >= len(lines[y]) if y < h else True:
                    continue
                c = lines[y][x] if x < len(lines[y]) else "."
                name = pick(c, room)
                p = os.path.join(TILE, name + ".png")
                if not os.path.exists(p):
                    p = os.path.join(TILE, "grass1.png" if not room else "floor_wood0.png")
                t = Image.open(p).convert("RGBA")
                t = t.resize((TW, TH), Image.BOX)
                img.paste(t, (tx * TW, ty * TH))
        # 家具轮廓：让缩略图能认出房间布局
        try:
            props = json.load(open(os.path.join(ROOT, "assets/props.json"), encoding="utf-8"))
        except Exception:
            props = []
        for pr in props:
            if pr.get("room") != sc:
                continue
            rx = (pr["x"] - x0) * TW; ry = (pr["y"] - y0) * TH
            rw = max(2, pr["w"] * TW - 1); rh = max(2, pr["h"] * TH - 1)
            dr.rectangle([rx, ry, rx + rw, ry + rh], fill=(52, 36, 24, 230), outline=(96, 74, 48, 255))
        # 一个朝向提示：门口/栈道用冷色短线

        img.save(os.path.join(OUT, sc + ".png"))
        print("thumb", sc)

if __name__ == "__main__":
    main()
