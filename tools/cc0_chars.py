"""v27 第十二批：CC0 角色包替换七人帧表（小人）。

源包：2D RPG Character Walk Spritesheet（OpenGameArt，CC0 1.0）
  https://opengameart.org/content/2d-rpg-character-walk-spritesheet
  原图 192×128：4 行 × 8 帧，单格 24×32（有效 22×32），行序 下/上/左/右（右为左的镜像）。
  仓库内留档：assets/px2/_src/cc0_rpg_walk.png

做法：先按 16 色索引表把衣服/皮肤/头发换成项目冷灰色板（保留原图明暗分层），
再在 22×32 格内叠帽子/发髻/长发/胡须/围裙/披肩/提灯，最后 ×2 最近邻放大到
64×64 单帧，拼成 256×256（4 向 ×4 帧，行序 0下 1上 2左 3右，脚底 y=61）。
对话框立绘不动（仍用 v26 脚本）。
"""
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")
SRC = os.path.join(ROOT, "assets/px2/_src/cc0_rpg_walk.png")
CD = os.path.join(ROOT, "assets/px2/chars")

CW, CH = 22, 32          # 有效单元（源图每格 24×32，左右各留 1px 空隙，右列丢弃）
FRAMES = [1, 3, 5, 7]    # 8 帧里取 4 帧做循环（0/4 为站立帧，跳过）
T = 64


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(a, b, t):
    ca, cb = hexc(a) if isinstance(a, str) else a, hexc(b) if isinstance(b, str) else b
    return tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3)) + (255,)


def dark(c, t=0.32):
    return mix(c, "#171310", t)


def light(c, t=0.28):
    return mix(c, "#fff3d8", t)


# ---------------------------------------------------------------- 源包索引色
SRC_HAIR_SH, SRC_HAIR, SRC_HAIR_HI = (73, 37, 21, 255), (161, 110, 72, 255), (205, 130, 0, 255)
SRC_SKIN_SH, SRC_SKIN, SRC_SKIN_HI = (208, 120, 80, 255), (240, 184, 120, 255), (255, 218, 181, 255)
SRC_COAT_SH, SRC_COAT, SRC_COAT_HI = (106, 14, 145, 255), (157, 121, 207, 255), (200, 185, 220, 255)
SRC_TR_SH, SRC_TR, SRC_TR_HI = (124, 18, 0, 255), (191, 27, 0, 255), (255, 127, 92, 255)
SRC_WHITE = [(255, 255, 255, 255), (254, 255, 255, 255)]
SRC_OUT = (0, 0, 0, 255)


# ---------------------------------------------------------------- 七人设定
# 色值沿用 tools/hand_chars.py 的 SPECS，保证小人 / 立绘 / 场景同一套冷灰低饱和。
SPECS = {
    "player": dict(coat="#2c3a52", coat2="#1d2738", coat3="#43536e",
                   shirt="#cfc9ba", trousers="#31343a", boot="#261f1a",
                   skin="#c99a70", hair="#5a3a28", hair2="#42281a",
                   hat=None, beard=None, outer="long", lantern=True),
    "holman": dict(coat="#2b3a2e", coat2="#1c271f", coat3="#42553f",
                   shirt="#b6ac93", trousers="#2a2723", boot="#1f1a15",
                   skin="#bf9270", hair="#1d1a18", hair2="#0f0d0c",
                   hat="top", beard="mustache", outer="long", lantern=False),
    "cole": dict(coat="#6b5540", coat2="#4a3a2b", coat3="#8a7052",
                 shirt="#c2b79b", trousers="#4b4033", boot="#33281f",
                 skin="#c9a179", hair="#d8d2c2", hair2="#b3ac9c",
                 hat=None, beard="full", bald=True, outer="apron", lantern=False),
    "ned": dict(coat="#5a4f3c", coat2="#3e362a", coat3="#75684f",
                shirt="#8a7f68", trousers="#3c352a", boot="#2b241c",
                skin="#c09268", hair="#4a3b2a", hair2="#332818",
                hat="cap", beard="stubble", outer="vest", lantern=False),
    "betty": dict(coat="#5f5568", coat2="#413a4a", coat3="#7d7288",
                  shirt="#c8c2b0", trousers="#4a4450", boot="#2e2830",
                  skin="#d2a67e", hair="#6b4a2e", hair2="#4d3520",
                  hat="bun", beard=None, outer="apron", lantern=False),
    "kayla": dict(coat="#38414d", coat2="#252b34", coat3="#4f5b6a",
                  shirt="#b0a894", trousers="#33383f", boot="#241f1c",
                  skin="#cc9f76", hair="#1b1a1d", hair2="#0c0b0d",
                  hat="long", beard=None, outer="shawl", lantern=False),
    "tom": dict(coat="#5b4a35", coat2="#3f3222", coat3="#786449",
                shirt="#a89c82", trousers="#3a3126", boot="#2a2219",
                skin="#b98a5f", hair="#9a958a", hair2="#77726a",
                hat="souw", beard="full", outer="oil", lantern=False),
}


def recolor_map(sp):
    hair = sp["hair"]
    hm = {SRC_HAIR_SH: hexc(sp["hair2"]), SRC_HAIR: hexc(hair),
          SRC_HAIR_HI: light(hair, .30)}
    m = dict(hm)
    m.update({
        SRC_SKIN_SH: dark(sp["skin"], .24), SRC_SKIN: hexc(sp["skin"]),
        SRC_SKIN_HI: light(sp["skin"], .18),
        SRC_COAT_SH: hexc(sp["coat2"]), SRC_COAT: hexc(sp["coat"]),
        SRC_COAT_HI: hexc(sp["coat3"]),
        SRC_TR_SH: dark(sp["trousers"], .36), SRC_TR: hexc(sp["trousers"]),
        SRC_TR_HI: light(sp["trousers"], .26),
        SRC_OUT: "#191410",
    })
    for w in SRC_WHITE:
        m[w] = hexc(sp["shirt"])
    return m


# ---------------------------------------------------------------- 叠层绘制
def px(im, x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        im.putpixel((x, y), hexc(c) if isinstance(c, str) else c)


def box(im, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(im, x, y, c)


def hat_top(im, sp, d):
    crown, band, hi = "#26221d", "#3f392d", "#454035"
    if d == "left":
        box(im, 0, 5, 19, 5, crown)          # 宽檐，前檐更低
        px(im, 0, 4, crown)
        box(im, 5, 0, 15, 4, crown)
        box(im, 5, 4, 15, 4, band)
        box(im, 6, 0, 7, 3, hi)
    else:
        box(im, 2, 5, 19, 5, crown)
        box(im, 6, 0, 16, 4, crown)
        box(im, 6, 4, 16, 4, band)
        box(im, 7, 0, 8, 3, hi)
        px(im, 5, 5, dark(crown, .5)); px(im, 19, 5, dark(crown, .5))


def hat_cap(im, sp, d, c=None, c2=None):
    c = c or "#3b342a"
    c2 = c2 or "#2a251e"
    if d == "left":
        box(im, 4, 2, 14, 3, c)
        box(im, 3, 3, 15, 4, c)
        box(im, 0, 4, 16, 4, c2)             # 帽檐向前
        px(im, 1, 5, c2)
    else:
        box(im, 7, 1, 14, 1, c)
        box(im, 6, 2, 15, 2, c)
        box(im, 5, 3, 16, 3, c)
        box(im, 4, 4, 17, 4, c2)             # 檐
        px(im, 4, 5, c2); px(im, 17, 5, c2)


def hat_souw(im, sp, d):
    c, c2 = "#4a4133", "#332d23"
    if d == "left":
        box(im, 3, 1, 13, 2, c)
        box(im, 0, 3, 16, 4, c)              # 渔夫宽檐
        px(im, 1, 5, c2)
    else:
        box(im, 7, 0, 14, 0, c)
        box(im, 5, 1, 16, 2, c)
        box(im, 3, 3, 18, 4, c)
        px(im, 4, 5, c2); px(im, 17, 5, c2)


def hair_bun(im, sp, d):
    c, c2 = sp["hair"], sp["hair2"]
    if d == "down":
        box(im, 1, 5, 4, 9, c)
        px(im, 1, 10, c2); px(im, 4, 10, c2)
    elif d == "up":
        box(im, 17, 5, 20, 9, c)
        px(im, 17, 10, c2); px(im, 20, 10, c2)
    else:
        box(im, 16, 5, 20, 10, c)
        px(im, 20, 11, c2)


def hair_long(im, sp, d):
    c, c2 = sp["hair"], sp["hair2"]
    if d == "down":
        box(im, 2, 8, 4, 17, c)
        box(im, 17, 8, 19, 17, c)
        box(im, 2, 18, 3, 19, c2)
        box(im, 18, 18, 19, 19, c2)
        px(im, 4, 10, c2); px(im, 17, 10, c2)
    elif d == "up":
        box(im, 4, 5, 17, 15, c)
        for y in range(9, 16, 3):
            px(im, 7, y, c2); px(im, 14, y, c2)
    else:
        box(im, 13, 6, 18, 17, c)
        for y in range(9, 17, 3):
            px(im, 17, y, c2)


def beard_full(im, sp, d, c="#d8d2c2"):
    c2 = mix(c, "#4a4034", .5)
    if d == "down":
        box(im, 8, 11, 14, 11, c)            # 上唇/两撇
        box(im, 7, 12, 8, 13, c)             # 露嘴：只包两侧
        box(im, 14, 12, 15, 13, c)
        box(im, 7, 14, 15, 14, c)
        box(im, 8, 15, 14, 15, c)
        px(im, 7, 15, c2); px(im, 15, 15, c2)
    elif d == "left":
        box(im, 4, 12, 6, 15, c)
        box(im, 8, 14, 11, 15, c)
        px(im, 4, 16, c2)
        box(im, 7, 13, 7, 14, mix(c, "#6b5540", .55))


def beard_mustache(im, sp, d):
    c = "#241f1a"
    if d == "down":
        box(im, 8, 11, 13, 11, c)
        px(im, 7, 12, c); px(im, 14, 12, c)
    elif d == "left":
        box(im, 4, 11, 8, 11, c)


def beard_stubble(im, sp, d):
    c = "#2b241c"
    if d == "down":
        for x, y in [(7, 13), (9, 14), (12, 14), (14, 13), (8, 15), (11, 15), (13, 15)]:
            px(im, x, y, c)
    elif d == "left":
        for x, y in [(4, 13), (6, 14), (8, 14), (10, 13)]:
            px(im, x, y, c)


def bald_crown(im, sp, d):
    """秃顶：只把头顶（颅骨）画成头皮，两侧留白发。"""
    skin, skin_hi, skin_sh = sp["skin"], light(sp["skin"], .2), dark(sp["skin"], .22)
    if d == "down":
        box(im, 7, 1, 14, 6, skin)
        box(im, 8, 1, 13, 2, skin_hi)
        px(im, 7, 7, skin_sh); px(im, 14, 7, skin_sh)
        px(im, 9, 3, skin_hi); px(im, 12, 3, skin_hi)
    elif d == "up":
        box(im, 6, 2, 15, 8, skin)
        box(im, 7, 2, 12, 3, skin_hi)
        px(im, 6, 9, skin_sh); px(im, 15, 9, skin_sh)
    else:
        box(im, 5, 2, 13, 7, skin)
        box(im, 6, 2, 10, 3, skin_hi)
        px(im, 5, 8, skin_sh)


def apron(im, sp, d):
    c, c2, belt = "#cbc3ae", "#9c9481", "#3a332b"
    if d == "down":
        box(im, 9, 16, 13, 23, c)
        box(im, 9, 16, 13, 16, c2)
        box(im, 8, 20, 14, 20, belt)
        box(im, 8, 21, 14, 23, c)
        box(im, 8, 23, 14, 23, c2)
        px(im, 9, 15, belt); px(im, 13, 15, belt)
        px(im, 11, 19, c2); px(im, 10, 22, c2)
    elif d == "left":
        box(im, 6, 16, 11, 24, c)
        box(im, 6, 24, 11, 24, c2)
        px(im, 12, 16, belt)
    else:
        box(im, 5, 14, 16, 15, belt)      # 背后系带


def keys(im, sp, d):
    g, g2 = "#b08a4a", "#7a5c2e"
    if d == "down":
        px(im, 16, 22, g); px(im, 16, 23, g2); px(im, 17, 24, g2)
    elif d == "left":
        px(im, 13, 22, g); px(im, 13, 23, g2); px(im, 14, 24, g2)


def shawl(im, sp, d):
    c, c2 = "#4a5563", "#333c47"
    if d == "down":
        box(im, 5, 13, 7, 13, c)
        box(im, 4, 14, 8, 15, c)
        box(im, 13, 13, 15, 13, c)
        box(im, 12, 14, 16, 15, c)
        box(im, 4, 16, 9, 16, c)
        box(im, 11, 16, 16, 16, c)
        for x in (5, 7, 13, 15):
            px(im, x, 17, c2)
    elif d == "up":
        box(im, 4, 13, 17, 18, c)
        for x in range(6, 16, 3):
            px(im, x, 19, c2)
    else:
        box(im, 4, 13, 12, 17, c)
        for x in (6, 9, 12):
            px(im, x, 18, c2)


def lantern(im, sp, d):
    wood, warm, warm2 = "#2f2a22", "#e8b46a", "#a9763c"
    if d == "down":
        box(im, 18, 20, 18, 21, wood)
        box(im, 17, 22, 19, 25, wood)
        box(im, 18, 23, 18, 24, warm)
        px(im, 17, 24, warm2)
    elif d == "left":
        box(im, 3, 19, 4, 19, wood)
        box(im, 2, 20, 4, 24, wood)
        box(im, 3, 21, 4, 23, warm)


def coat_skirt(im, sp, d):
    """长呢大衣：把裤子 22–26 行改成大衣下摆，只留靴子。"""
    c, c2 = sp["coat"], sp["coat2"]
    if d == "down":
        box(im, 6, 22, 15, 26, c)
        box(im, 6, 26, 15, 26, c2)
        px(im, 10, 22, c2)
    elif d == "up":
        box(im, 5, 22, 16, 26, c)
        box(im, 5, 26, 16, 26, c2)
    else:
        box(im, 5, 22, 13, 26, c)
        box(im, 5, 26, 13, 26, c2)


def face_eyes(im, sp, d):
    c = "#201812"
    if d == "down":
        px(im, 7, 11, c); px(im, 13, 11, c)
    elif d == "left":
        px(im, 9, 11, c)


# ---------------------------------------------------------------- 组装
def frame_cell(sheet, row, idx):
    return sheet.crop((idx * 24 + 1, row * 32, idx * 24 + 23, row * 32 + 32))


def build_cell(sheet, sp, row, idx):
    d = {0: "down", 1: "up", 2: "left"}[row]
    im = frame_cell(sheet, row, idx).convert("RGBA")
    m = recolor_map(sp)
    src = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = src[x, y]
            if p[3] == 0:
                continue
            t = m.get(p)
            if t is not None:
                src[x, y] = hexc(t) if isinstance(t, str) else t

    if sp.get("outer") == "long":
        coat_skirt(im, sp, d)
    if sp.get("hat") == "top":
        hat_top(im, sp, d)
    elif sp.get("hat") == "cap":
        hat_cap(im, sp, d, "#4a4034", "#332c22") if sp["hair"] == "#9a958a" else hat_cap(im, sp, d)
    elif sp.get("hat") == "souw":
        hat_souw(im, sp, d)
    elif sp.get("hat") == "bun":
        hair_bun(im, sp, d)
    elif sp.get("hat") == "long":
        hair_long(im, sp, d)
    if sp.get("bald"):
        bald_crown(im, sp, d)
    if sp.get("beard") == "full":
        beard_full(im, sp, d, "#ddd6c4" if sp["hair"].startswith("#d8") else "#9d9789")
    elif sp.get("beard") == "mustache":
        beard_mustache(im, sp, d)
    elif sp.get("beard") == "stubble":
        beard_stubble(im, sp, d)
    if sp.get("outer") == "apron":
        apron(im, sp, d)
        if sp["name"] == "betty":
            keys(im, sp, d)
    if sp.get("outer") == "shawl":
        shawl(im, sp, d)
    if sp.get("lantern"):
        lantern(im, sp, d)
    face_eyes(im, sp, d)
    return im


def build_sheet(name, sp):
    sheet = Image.open(SRC).convert("RGBA")
    sp = dict(sp, name=name)
    out = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    for row in range(4):
        for col in range(4):
            srcrow = 2 if row in (2, 3) else row
            im = build_cell(sheet, sp, srcrow, FRAMES[col])
            if row == 3:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            big = im.resize((CW * 2, CH * 2), Image.NEAREST)
            # 逐帧把内容底行对齐到脚底 y=62，避免走路时脚陷进地面
            alpha = im.getchannel("A")
            bottom = max(y for y in range(CH) if alpha.crop((0, y, CW, y + 1)).getbbox())
            off_y = 63 - (bottom * 2 + 1)     # 统一脚底线 63，帽子不受裁切
            out.alpha_composite(big, (col * 64 + 10, row * 64 + off_y))
    return out


def main():
    os.makedirs(CD, exist_ok=True)
    names = ["player", "holman", "cole", "ned", "betty", "kayla", "tom"]
    for n in names:
        im = build_sheet(n, SPECS[n])
        im.save(os.path.join(CD, n + ".png"))
        print("wrote", n)


if __name__ == "__main__":
    main()
