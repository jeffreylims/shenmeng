"""生成中英点阵字体图集：12px 中文 + 6px 半角，二值化后打包成 PNG + json。"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "assets/px2/font")
FONT_PATHS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]
FACE_INDEX = 2  # 0=JP 1=KR 2=SC
SIZE = 12
CELL_W, CELL_H = 14, 16
COLS = 48


def pick_font():
    for p in FONT_PATHS:
        if os.path.exists(p):
            return ImageFont.truetype(p, SIZE, index=FACE_INDEX)
    raise SystemExit("no cjk font")


def charset():
    chars = []
    # ASCII 可打印
    for c in range(0x20, 0x7F):
        chars.append(chr(c))
    # 常用标点
    chars += list("　、。，．·；：？！…—～《》〈〉「」『』（）【】〔〕“”‘’％＋－×÷＝")
    # GB2312 一级+二级常用字：用编码范围枚举
    seen = set(chars)
    for hi in range(0xB0, 0xF8):
        for lo in range(0xA1, 0xFF):
            try:
                ch = bytes([hi, lo]).decode("gb2312")
            except Exception:
                continue
            if ch not in seen:
                seen.add(ch)
                chars.append(ch)
    return chars


def main():
    os.makedirs(OUT, exist_ok=True)
    font = pick_font()
    chars = charset()
    n = len(chars)
    rows = (n + COLS - 1) // COLS
    atlas = Image.new("RGBA", (COLS * CELL_W, rows * CELL_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(atlas)
    index = {}
    for i, ch in enumerate(chars):
        cx = (i % COLS) * CELL_W
        cy = (i // COLS) * CELL_H
        # 画在临时图上再二值化，保证像素干净
        tmp = Image.new("L", (CELL_W, CELL_H), 0)
        td = ImageDraw.Draw(tmp)
        w = 12 if ord(ch) > 0x2000 else 6
        bbox = td.textbbox((0, 0), ch, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        ox = (CELL_W - tw) // 2 - bbox[0]
        oy = (CELL_H - th) // 2 - bbox[1]
        td.text((ox, oy), ch, font=font, fill=255)
        px = tmp.load()
        for y in range(CELL_H):
            for x in range(CELL_W):
                if px[x, y] > 72:
                    atlas.putpixel((cx + x, cy + y), (255, 255, 255, 255))
        index[ch] = {"i": i, "w": w}
    atlas.save(os.path.join(OUT, "font12.png"))
    meta = {"cell": [CELL_W, CELL_H], "cols": COLS, "size": SIZE, "glyphs": index}
    with open(os.path.join(OUT, "font12.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False)
    print("glyphs", n, "atlas", atlas.size)


if __name__ == "__main__":
    main()
