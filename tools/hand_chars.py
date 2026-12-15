"""v24 第四批：七人帧表 + 14 张对话框立绘，手绘像素（不再用 LPC 拼层换色）。

帧表：256×256 = 4 向 ×4 帧，单帧 64×64，行序 0下 1上 2左 3右，脚底落在 y=62。
立绘：先在 128×160 画像素胸像，再 ×4 最近邻放大成 512×640（和帧表同一套笔触），
另存 64×64 缩略。

统一笔触：光从左上来 —— 左侧受光提亮一档、右侧压暗一档，物体内有第二层明暗；
轮廓不用纯黑，用各自色系的深色；礼帽/扁帽/低髻/披肩/围裙/灰须/呢大衣在剪影上能分辨。
"""
import math
import os
import random

from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")
CD = os.path.join(ROOT, "assets/px2/chars")
PR = os.path.join(ROOT, "assets/px2/portraits")
PRH = os.path.join(ROOT, "assets/px2/portraits/hi")

T = 64


def C(h, a=255):
    if isinstance(h, tuple):
        return h
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(a, b, t):
    ca, cb = C(a), C(b)
    return tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3)) + (255,)


def dark(c, t=0.35):
    return mix(c, "#1b1512", t)


def light(c, t=0.3):
    return mix(c, "#fff6dd", t)


def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), C(c) if isinstance(c, str) else c)


def rect(im, x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            put(im, x, y, c)


# ---------------------------------------------------------------- 角色设定
SPECS = {
    "player": dict(coat="#2c3a52", coat2="#1d2738", coat3="#43536e",
                   shirt="#cfc9ba", trousers="#31343a", boot="#261f1a",
                   skin="#c99a70", hair="#5a3a28", hair2="#42281a",
                   outer="wool", hat=None, beard=None, fw=1.0, jaw=0.42, brow=0.62, mouth=9),
    "holman": dict(coat="#2b3a2e", coat2="#1c271f", coat3="#42553f",
                   shirt="#b6ac93", trousers="#2a2723", boot="#1f1a15",
                   skin="#bf9270", hair="#1d1a18", hair2="#0f0d0c",
                   outer="tail", hat="top", beard="mustache", fw=0.95, jaw=0.40, brow=0.72, mouth=8),
    "cole": dict(coat="#6b5540", coat2="#4a3a2b", coat3="#8a7052",
                 shirt="#c2b79b", trousers="#4b4033", boot="#33281f",
                 skin="#c9a179", hair="#d8d2c2", hair2="#b3ac9c",
                 outer="apron", hat=None, beard="full", bald=True, fw=1.06, jaw=0.50, brow=0.5, mouth=10),
    "ned": dict(coat="#5a4f3c", coat2="#3e362a", coat3="#75684f",
                shirt="#8a7f68", trousers="#3c352a", boot="#2b241c",
                skin="#c09268", hair="#4a3b2a", hair2="#332818",
                outer="vest", hat="cap", beard="stubble", fw=1.0, jaw=0.34, brow=0.55, mouth=8),
    "betty": dict(coat="#5f5568", coat2="#413a4a", coat3="#7d7288",
                  shirt="#c8c2b0", trousers="#4a4450", boot="#2e2830",
                  skin="#d2a67e", hair="#6b4a2e", hair2="#4d3520",
                  outer="apron", hat="bun", beard=None, fw=0.92, jaw=0.38, brow=0.34, mouth=9),
    "kayla": dict(coat="#38414d", coat2="#252b34", coat3="#4f5b6a",
                  shirt="#b0a894", trousers="#33383f", boot="#241f1c",
                  skin="#cc9f76", hair="#1b1a1d", hair2="#0c0b0d",
                  outer="shawl", hat="long", beard=None, fw=0.9, jaw=0.38, brow=0.38, mouth=8),
    "mira": dict(coat="#4b5a4e", coat2="#33413a", coat3="#647466",
                 shirt="#d3cab4", trousers="#3d4038", boot="#26221d",
                 skin="#d8ac82", hair="#6d4a30", hair2="#4c311e",
                 outer="apron", hat="bun", beard=None, fw=0.93, jaw=0.34, brow=0.3, mouth=7),
    "tom": dict(coat="#5b4a35", coat2="#3f3222", coat3="#786449",
                shirt="#a89c82", trousers="#3a3126", boot="#2a2219",
                skin="#b98a5f", hair="#9a958a", hair2="#77726a",
                outer="oil", hat="cap", beard="full", fw=1.02, jaw=0.48, brow=0.5, mouth=10),
}

# 立绘：胸像尺寸
PW, PH = 128, 160


# ---------------------------------------------------------------- 帧表人物
def prof(im, y0, y1, wfun, base, hi=None, sh=None, cx=32):
    """按逐行宽度画剪影：肩/腰/下摆自然过渡，左亮右暗。"""
    hi = hi or light(base, .2)
    sh = sh or dark(base, .3)
    for y in range(y0, y1):
        hw = max(1, int(round(wfun(y))))
        for x in range(cx - hw, cx + hw):
            k = (x - (cx - hw)) / max(1, 2 * hw - 1)
            c = hi if k < 0.22 else sh if k > 0.82 else base
            put(im, x, y, c)


def sprite_frame(sp, dirn, frame):
    """dirn 0 下 / 1 上 / 2 左 / 3 右（右为左的镜像）。脚底 y=61。"""
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    coat, coat2, coat3 = sp["coat"], sp["coat2"], sp["coat3"]
    skin, hair, hair2 = sp["skin"], sp["hair"], sp["hair2"]
    shirt, tr, boot = sp["shirt"], sp["trousers"], sp["boot"]
    outer, hat, beard = sp["outer"], sp["hat"], sp["beard"]
    side = dirn in (2, 3)
    back = dirn == 1
    flip = dirn == 3
    step = [0, 1, 0, -1][frame]
    arm = [0, 1, 0, -1][frame]
    bob = 0 if frame in (0, 2) else -1
    B = 61 + bob
    cx = 32

    def P(x, y, c):
        put(im, (T - 1 - x) if flip else x, y, c)

    def R(x0, y0, x1, y1, c):
        if flip:
            rect(im, T - x1, y0, T - x0, y1, c)
        else:
            rect(im, x0, y0, x1, y1, c)

    # ---------------- 腿 + 靴 --------------
    ltop, lbot, btop = B - 19, B - 4, B - 4
    if side:
        R(cx - 4, ltop + step, cx, lbot, dark(tr, .3))
        R(cx, ltop - step, cx + 4, lbot, tr)
        R(cx - 5, btop + step, cx + 1, B, boot)
        R(cx, btop - step, cx + 6, B, boot)
        R(cx - 4, btop + step, cx + 1, btop + step + 1, boot)
        P(cx + 4, btop - step, light(boot, .3))
        P(cx + 5, btop - step, light(boot, .18))
    else:
        R(cx - 6, ltop + step, cx - 1, lbot, tr)
        R(cx + 1, ltop - step, cx + 6, lbot, dark(tr, .22))
        R(cx - 7, btop + step, cx - 1, B, boot)
        R(cx + 1, btop - step, cx + 7, B, boot)
        R(cx - 1, lbot, cx + 1, B, "#1d1510")
        P(cx - 7, btop + step, light(boot, .26))
        P(cx - 6, btop + step, light(boot, .16))
        P(cx + 1, btop - step, light(boot, .2))

    # ---------------- 躯干（肩圆、腰收、下摆微张）----------------
    t0, t1 = 23 + bob, B - 19
    def wid(y):
        if side:
            return 6.5
        u = (y - t0) / max(1, t1 - t0)
        if u < 0.18:
            return 6.4 + 2.2 * (u / 0.18)
        if u < 0.55:
            return 8.6 - 1.4 * ((u - 0.18) / 0.37)
        return 7.2 + 1.2 * ((u - 0.55) / 0.45)
    base = coat if outer != "shawl" else shirt
    for y in range(t0, t1):
        hw = int(round(wid(y)))
        for x in range(cx - hw, cx + hw):
            k = (x - (cx - hw)) / max(1, 2 * hw - 1)
            P(x, y, light(base, .16) if k < 0.2 else dark(base, .3) if k > 0.82 else base)
    # 下摆压暗 + 前襟
    for y in range(t1 - 2, t1):
        hw = int(round(wid(t1 - 1)))
        for x in range(cx - hw, cx + hw):
            P(x, y, dark(base, .34))
    if not side:
        for y in range(t0 + 2, t1 - 1):
            P(cx, y, dark(base, .18))
    R(cx - 1, t0 + 1, cx + 1, t0 + 4, shirt)          # 领口
    R(cx - 1, t0 + 4, cx + 1, t0 + 8, dark(base, .28) if not back else base)

    # ---------------- 外层服装细节 ----------------
    if outer in ("wool", "tail", "oil"):
        if not side:
            R(cx - 4, t0 + 2, cx - 3, t0 + 10, light(base, .14))     # 翻领左
            R(cx + 2, t0 + 2, cx + 3, t0 + 10, dark(base, .34))      # 翻领右
        if outer == "tail" and not back:
            R(cx - 9, t1, cx - 1, t1 + 5, base)                      # 后摆
            R(cx + 1, t1, cx + 9, t1 + 5, dark(base, .24))
    elif outer == "vest":
        if not side:
            R(cx - 9, t0 + 1, cx - 6, t1, coat)
            R(cx + 6, t0 + 1, cx + 9, t1, coat2)
            R(cx - 6, t0 + 1, cx + 6, t1, shirt)
            R(cx - 6, t0 + 1, cx - 5, t1, dark(shirt, .3))
            R(cx + 5, t0 + 1, cx + 6, t1, dark(shirt, .34))
            R(cx - 1, t0 + 1, cx + 1, t1, dark(shirt, .18))
    elif outer == "apron":
        if not side and not back:
            R(cx - 5, t0 + 5, cx + 5, t1 + 1, "#c9bfa4")
            R(cx - 5, t0 + 5, cx - 3, t1 + 1, "#ded5b8")
            R(cx + 3, t0 + 5, cx + 5, t1 + 1, "#a49a80")
            R(cx - 3, t0 + 11, cx + 3, t0 + 12, "#ada38a")
            R(cx - 5, t0 + 1, cx - 4, t0 + 5, "#c9bfa4")             # 肩带
            R(cx + 4, t0 + 1, cx + 5, t0 + 5, "#a49a80")
        else:
            R(cx - 4, t0 + 5, cx + 4, t1 + 1, "#c9bfa4")
    elif outer == "shawl":
        for y in range(t0 - 1, t0 + 9):
            hw = int(round(wid(y))) + (2 if y < t0 + 4 else 0)
            for x in range(cx - hw, cx + hw):
                k = (x - (cx - hw)) / max(1, 2 * hw - 1)
                P(x, y, dark(coat3, .18) if k < 0.2 else dark(coat, .3) if k > 0.8 else coat)
        R(cx - 7, t0 + 7, cx + 7, t0 + 9, dark(coat, .34))

    # ---------------- 手臂（与躯干留 1px 暗缝，手腕手臂可见）----------------
    a0, a1 = t0 + 2, t1 - 1
    ac = coat if outer != "shawl" else shirt
    if side:
        elbow_s = (a0 + a1) // 2
        R(cx - 8, a0 + arm, cx - 4, elbow_s + 1, ac)                # 上臂
        R(cx - 9, elbow_s, cx - 4, a1, dark(ac, .12))               # 前臂前探
        R(cx - 8, a0 + arm, cx - 7, a1, light(ac, .18))
        P(cx - 5, elbow_s, dark(ac, .4))                            # 肘褶
        R(cx - 9, a1 - 1, cx - 4, a1, dark(ac, .34))
        R(cx - 9, a1, cx - 5, a1 + 3, skin)
    else:
        elbow = (a0 + a1) // 2
        R(cx - 11, a0 - arm, cx - 8, elbow + 1, light(ac, .1))       # 上臂
        R(cx - 12, elbow, cx - 8, a1, light(ac, .07))                # 前臂外折 1px
        R(cx + 8, a0 + arm, cx + 12, elbow + 1, dark(ac, .16))
        R(cx + 9, elbow, cx + 12, a1, dark(ac, .2))
        R(cx - 9, a0 - arm, cx - 8, a1, dark(ac, .5))               # 臂缝
        R(cx + 8, a0 + arm, cx + 9, a1, dark(ac, .52))
        R(cx - 12, elbow, cx - 11, a1, light(ac, .24))              # 前臂受光边
        P(cx - 9, elbow, dark(ac, .4)); P(cx - 9, elbow + 1, dark(ac, .3))   # 肘褶
        P(cx + 9, elbow, dark(ac, .45))
        R(cx - 12, a1 - 1, cx - 8, a1, dark(ac, .3))                # 袖口
        R(cx + 9, a1 - 1, cx + 12, a1, dark(ac, .34))
        R(cx - 12, a1, cx - 9, a1 + 3, skin)                        # 手
        R(cx + 9, a1, cx + 12, a1 + 3, dark(skin, .22))
        P(cx - 11, a1, light(skin, .26))

    # ---------------- 头 ----------------
    h0 = 9 + bob
    HW = [4, 5, 6, 6, 6, 6, 6, 6, 5, 5, 4, 3]
    for i, hw in enumerate(HW):
        y = h0 + i
        for x in range(cx - hw, cx + hw):
            if side and x > cx + 3:
                continue
            k = (x - (cx - hw)) / max(1, 2 * hw - 1)
            P(x, y, light(skin, .16) if k < 0.22 else dark(skin, .24) if k > 0.82 else skin)
    R(cx - 2, h0 + 10, cx + 2, t0, dark(skin, .2))                  # 颈
    R(cx - 2, h0 + 10, cx - 1, t0, dark(skin, .12))
    if not back:
        if side:
            P(cx + 1, h0 + 6, "#241a14")
            P(cx + 2, h0 + 9, dark(skin, .44))
            P(cx + 1, h0 + 5, dark(skin, .18))
        else:
            P(cx - 4, h0 + 6, "#241a14"); P(cx + 3, h0 + 6, "#241a14")
            P(cx - 3, h0 + 6, light(skin, .4)); P(cx + 4, h0 + 6, light(skin, .3))
            P(cx - 4, h0 + 7, dark(skin, .22)); P(cx + 3, h0 + 7, dark(skin, .2))
            P(cx, h0 + 7, dark(skin, .3))
            P(cx - 2, h0 + 9, dark(skin, .46)); P(cx - 1, h0 + 9, dark(skin, .46))
            P(cx, h0 + 9, dark(skin, .34)); P(cx + 1, h0 + 9, dark(skin, .3))
            P(cx - 5, h0 + 8, mix(skin, "#b4593f", .26))
            P(cx + 4, h0 + 8, mix(skin, "#b4593f", .22))
    # ---------------- 头发 / 帽子 / 胡子 ----------------
    if hat == "top":
        R(cx - 4, h0 - 7, cx + 4, h0 - 1, "#221e1c")
        R(cx - 4, h0 - 7, cx - 2, h0 - 1, "#38322d")
        R(cx - 7, h0 - 1, cx + 7, h0 + 1, "#171413")
        R(cx - 7, h0 - 1, cx + 7, h0, "#2e2925")
        R(cx - 6, h0 + 1, cx - 4, h0 + 7, hair)
        R(cx + 4, h0 + 1, cx + 6, h0 + 7, hair2)
    elif hat == "cap":
        R(cx - 6, h0 - 3, cx + 6, h0 + 1, coat2)
        R(cx - 6, h0 - 3, cx + 6, h0 - 2, light(coat2, .28))
        R(cx - 7, h0 + 1, cx + 3, h0 + 2, dark(coat2, .4))
        R(cx - 6, h0 + 2, cx - 5, h0 + 6, hair2)
        R(cx + 5, h0 + 2, cx + 6, h0 + 6, hair2)
    elif hat == "bun":
        R(cx - 6, h0, cx + 6, h0 + 3, hair)
        R(cx - 6, h0, cx - 1, h0 + 1, light(hair, .16))
        R(cx - 7, h0 + 3, cx - 4, h0 + 9, hair2)
        R(cx + 4, h0 + 3, cx + 7, h0 + 9, hair2)
        R(cx - 10, h0 + 3, cx - 4, h0 + 11, hair2)     # 低髻（提到肩线上方才看得见）
        R(cx - 10, h0 + 3, cx - 9, h0 + 8, hair)
        R(cx - 8, h0 + 4, cx - 7, h0 + 6, light(hair, .22))
        P(cx - 5, h0 + 9, light(hair, .12))
    elif hat == "long":
        R(cx - 6, h0 - 1, cx + 6, h0 + 3, hair)
        R(cx - 3, h0 - 1, cx + 2, h0, light(hair, .12))
        R(cx - 8, h0 + 3, cx - 4, h0 + 14, hair)
        R(cx + 4, h0 + 3, cx + 8, h0 + 14, hair2)
        R(cx - 8, h0 + 10, cx - 4, h0 + 14, hair2)
        R(cx - 6, h0 + 1, cx - 5, h0 + 8, hair2)
        R(cx + 5, h0 + 1, cx + 6, h0 + 8, hair2)
    elif sp.get("bald", False):
        # 秃顶：只留两侧白发
        R(cx - 7, h0 + 1, cx - 4, h0 + 7, hair2)
        R(cx + 4, h0 + 1, cx + 7, h0 + 7, hair2)
        P(cx - 5, h0 + 1, hair); P(cx + 5, h0 + 1, hair)
        P(cx - 3, h0, light(skin, .3))
        if back:
            R(cx - 6, h0 + 3, cx - 4, h0 + 9, hair2)
            R(cx + 4, h0 + 3, cx + 6, h0 + 9, hair2)
    else:
        R(cx - 6, h0 - 1, cx + 6, h0 + 2, hair)
        R(cx - 4, h0 - 1, cx + 1, h0, light(hair, .14))
        R(cx - 6, h0 + 2, cx - 5, h0 + 7, hair2)
        R(cx + 5, h0 + 2, cx + 6, h0 + 7, hair2)
        if back:
            R(cx - 6, h0 + 1, cx + 6, h0 + 8, hair)
            R(cx - 4, h0 + 1, cx + 2, h0 + 2, light(hair, .12))

    if beard and not back:
        if beard == "full":
            for y in range(h0 + 8, h0 + 13):
                hw = 4 - max(0, y - (h0 + 10))
                for x in range(cx - hw, cx + hw):
                    k = (x - (cx - hw)) / max(1, 2 * hw - 1)
                    P(x, y, light(sp["hair"], .14) if k < 0.2 else dark(sp["hair"], .14) if k > 0.8 else sp["hair"])
            R(cx - 3, h0 + 8, cx - 1, h0 + 10, dark(sp["hair"], .3))
            R(cx + 1, h0 + 8, cx + 3, h0 + 10, dark(sp["hair"], .26))
            P(cx - 2, h0 + 9, "#8a4b40"); P(cx - 1, h0 + 9, "#8a4b40")
            P(cx, h0 + 9, "#8a4b40"); P(cx + 1, h0 + 9, "#8a4b40")
            # 须丝：竖一缕一缕，底下收尖，不再是整块白板
            for x, sh in ((cx - 3, .34), (cx, 0.0), (cx + 3, .3)):
                ly = h0 + 8 if x != cx else h0 + 9
                P(x, ly, dark(sp["hair"], sh)); P(x, ly + 1, dark(sp["hair"], sh + .1))
                P(x, ly + 2, dark(sp["hair"], sh + .18))
            P(cx - 1, h0 + 13, dark(sp["hair"], .2)); P(cx + 1, h0 + 13, dark(sp["hair"], .24))
            P(cx, h0 + 14, dark(sp["hair"], .3))
        elif beard == "mustache":
            R(cx - 4, h0 + 9, cx - 1, h0 + 10, sp["hair"])
            R(cx + 1, h0 + 10, cx + 4, h0 + 9, sp["hair"])
            R(cx - 1, h0 + 16, cx + 1, h0 + 17, dark(sp["hair"], .3))   # 下巴一小撮，跟脸拉开
            P(cx - 4, h0 + 9, light(sp["hair"], .2))
            P(cx + 3, h0 + 9, dark(sp["hair"], .22))
        elif beard == "stubble":
            for i in range(4):
                P(cx - 4 + i * 3, h0 + 11, dark(skin, .5))
            P(cx - 5, h0 + 10, dark(skin, .42)); P(cx + 4, h0 + 10, dark(skin, .4))

    outline(im)
    return im


def outline(im, col="#241b15"):
    px = im.load(); w, h = im.size
    m = [[px[x, y][3] > 40 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if m[y][x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and m[ny][nx]:
                    px[x, y] = (0x24, 0x1b, 0x15, 255); break
    return im


def compose_sheet(sp):
    sheet = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    for d in range(4):
        for f in range(4):
            fr = sprite_frame(sp, d, f)
            sheet.paste(fr, (f * T, d * T), fr)
    return sheet


# ---------------------------------------------------------------- 立绘（128×160 → 512×640）
def portrait(sp, tense=False):
    """V25 立绘：端正比例 + 弧线发际 + 有瞳孔的眼睛 + 短鼻梁 + 有唇形的嘴。"""
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    coat, coat2, coat3 = sp["coat"], sp["coat2"], sp["coat3"]
    skin, hair, hair2 = sp["skin"], sp["hair"], sp["hair2"]
    shirt = sp["shirt"]
    hat, outer, beard = sp["hat"], sp["outer"], sp["beard"]
    bald = sp.get("bald", False)
    fw = sp.get("fw", 1.0)
    jaw = sp.get("jaw", 0.42)
    brow = sp.get("brow", 0.6)
    mouthw = int(sp.get("mouth", 9))
    cx = 64

    # ---------------- 背景 ----------------
    bg0, bg1 = ("#211e1a", "#332f29") if not tense else ("#1b1d23", "#272a31")
    for y in range(PH):
        for x in range(PW):
            u = ((x - cx) / 80.0) ** 2 + ((y - 56) / 108.0) ** 2
            put(im, x, y, mix(bg1, bg0, min(1.0, u * 0.95)))

    # 头/身关键坐标
    HT, HC = 18, 90                  # 头顶、下巴
    RX, RY = 23.2, 36.0              # 颅骨半宽/半高
    CY = HT + RY                     # 颅骨中心 y = 54
    EYE, NOSE, MOUTH = 56, 68, 78

    def head_hw(y):
        if y < HT or y >= HC:
            return 0.0
        u = (y - CY) / RY
        hw = RX * fw * math.sqrt(max(0.0, 1 - u * u))
        if y > 62:                    # 下颌收窄
            hw *= 1 - jaw * ((y - 62) / 28.0) ** 1.45
        return hw

    # ---------------- 肩与胸 ----------------
    for y in range(104, PH):
        t = (y - 104) / (PH - 104)
        hw = int(24 + 44 * min(1.0, t * 1.7))
        base = shirt if outer == "apron" else coat
        for x in range(cx - hw, cx + hw):
            k = (x - (cx - hw)) / max(1, 2 * hw - 1)
            c = light(base, .17) if k < 0.15 else dark(base, .3) if k > 0.84 else base
            put(im, x, y, c)
        put(im, cx - hw + 1, y, light(base, .26))
        put(im, cx + hw - 2, y, dark(base, .42))

    # ---------------- 脖子 ----------------
    for y in range(84, 112):
        t = (y - 84) / 28.0
        hw = int(12 + 5 * t)
        for x in range(cx - hw, cx + hw):
            k = (x - (cx - hw)) / max(1, 2 * hw - 1)
            c = light(skin, .12) if k < 0.25 else dark(skin, .4) if k > 0.72 else skin
            put(im, x, y, c)
    for x in range(cx - 14, cx + 14):                 # 下颌投影
        put(im, x, 86, dark(skin, .5))
        put(im, x, 87, dark(skin, .38))
        put(im, x, 88, dark(skin, .26))

    # ---------------- 脸 ----------------
    for y in range(HT, HC):
        hw = head_hw(y)
        if hw < 0.5:
            continue
        hw = int(round(hw))
        for x in range(cx - hw, cx + hw):
            k = (x - (cx - hw)) / max(1, 2 * hw - 1)
            if k < 0.17:
                c = light(skin, .13)
            elif k > 0.85:
                c = dark(skin, .24)
            elif k > 0.62:
                c = mix(skin, "#8a5a3a", .1)
            else:
                c = skin
            put(im, x, y, c)
    # 颧骨受光 / 脸颊阴影 / 下巴亮
    for y in range(64, 76):
        hw = int(head_hw(y))
        for x in range(cx - hw + 2, cx - hw + 8):
            if (x * 3 + y) % 5 < 2:
                put(im, x, y, light(skin, .17))
    for y in range(76, 88):
        hw = int(head_hw(y))
        for x in range(cx + hw - 4, cx + hw):
            put(im, x, y, dark(skin, .2))
    for x in range(cx - 4, cx + 5):
        put(im, x, 87, light(skin, .2))

    # 耳
    for ex, s in ((cx - 24, -1), (cx + 22, 1)):
        for y in range(56, 70):
            put(im, ex, y, dark(skin, .16))
            put(im, ex + s, y, skin)
        put(im, ex + s, 60, dark(skin, .42))
        put(im, ex + s, 65, dark(skin, .34))

    # ---------------- 眼 ----------------
    for sd in (-1, 1):
        ex = cx + sd * int(12 * fw)
        x0, x1 = ex - 6, ex + 6
        for x in range(x0 - 1, x1 + 1):
            put(im, x, EYE - 2, dark(skin, .26))
        for y in range(EYE, EYE + 5):
            for x in range(x0, x1):
                put(im, x, y, "#efe6d4")
        for x in range(x0, x1):
            put(im, x, EYE, dark(skin, .6))
        put(im, x0 - 1, EYE, dark(skin, .35)); put(im, x1, EYE, dark(skin, .3))
        for y in range(EYE + 1, EYE + 5):
            for x in range(ex - 3, ex + 3):
                put(im, x, y, "#4a3623" if y < EYE + 4 else "#3b2c1b")
        for y in range(EYE + 2, EYE + 5):
            for x in range(ex - 1, ex + 1):
                put(im, x, y, "#151110")
        put(im, ex - 2, EYE + 1, "#fffaf0")
        put(im, ex + 2, EYE + 2, "#8a6c46")
        for x in range(x0, x1):
            put(im, x, EYE + 5, dark(skin, .32))
        if tense:
            for x in range(x0, x1):
                put(im, x, EYE + 6, mix(skin, "#2b3141", .3))
        for i in range(13):
            xx = ex - 6 + i
            arch = int(2.4 * math.sin((i / 12.0) * math.pi))
            yy = EYE - 7 - arch
            put(im, xx, yy, mix(dark(skin, .2), hair, .72 * brow + .18))
            put(im, xx, yy + 1, mix(dark(skin, .2), hair, .5 * brow + .15))
            if i > 8 or brow > 0.6:
                put(im, xx, yy + 2, mix(dark(skin, .2), hair, .3 * brow))

    # ---------------- 鼻 ----------------
    for y in range(EYE + 5, NOSE + 3):                 # 鼻梁侧影（短，不拉一条长线）
        put(im, cx + 2, y, dark(skin, .16))
    put(im, cx - 1, NOSE + 1, light(skin, .24))
    for x in range(cx - 3, cx + 4):
        put(im, x, NOSE + 4, dark(skin, .22))
    put(im, cx - 4, NOSE + 5, dark(skin, .4))
    put(im, cx + 4, NOSE + 5, dark(skin, .34))
    put(im, cx - 1, NOSE + 5, light(skin, .22))

    # ---------------- 嘴 ----------------
    for x in range(cx - mouthw, cx + mouthw + 1):
        put(im, x, MOUTH, dark(skin, .46))
    for x in range(cx - mouthw, cx + mouthw + 1):
        put(im, x, MOUTH + 1, mix(skin, "#9d5848", .5))
    for x in range(cx - mouthw + 1, cx + mouthw):
        put(im, x, MOUTH + 2, mix(mix(skin, "#b06a56", .3), "#fff6dd", .16))
    put(im, cx - mouthw - 1, MOUTH, dark(skin, .5)); put(im, cx + mouthw + 1, MOUTH, dark(skin, .46))
    put(im, cx - mouthw, MOUTH + 1, dark(skin, .55)); put(im, cx + mouthw, MOUTH + 1, dark(skin, .5))
    put(im, cx - mouthw, MOUTH + 2, dark(skin, .4)); put(im, cx + mouthw, MOUTH + 2, dark(skin, .36))
    for x in range(cx - 4, cx + 5):
        put(im, x, MOUTH + 4, dark(skin, .18))

    # ---------------- 头发 ----------------
    hairline = 34
    if hat in (None, "bun", "long") and not bald:
        FR = [(-28, 38), (-20, 40), (-12, 42), (-8, 43), (-2, 42),
              (4, 39), (10, 37), (16, 36), (22, 36), (28, 35)]
        def fringe(xx):
            u = xx - cx
            for i in range(len(FR) - 1):
                xa, ya = FR[i]; xb, yb = FR[i + 1]
                if xa <= u <= xb:
                    t = (u - xa) / (xb - xa)
                    return int(round(ya + (yb - ya) * t))
            return FR[0][1] if u < FR[0][0] else FR[-1][1]
        for y in range(12, 64):
            ehw = int(27 * fw * math.sqrt(max(0.0, 1 - ((y - 56) / 43.0) ** 2)))
            if ehw <= 0:
                continue
            for x in range(cx - ehw, cx + ehw):
                if y >= fringe(x):
                    continue
                k = (x - (cx - ehw)) / max(1, 2 * ehw - 1)
                c = light(hair, .13) if (k < 0.16 and y > 30) else dark(hair, .38) if k > 0.86 else hair
                put(im, x, y, c)
        for y in range(22, 32):
            for x in range(cx - 14, cx - 3):
                if (x + y) % 7 == 0:
                    put(im, x, y, light(hair, .1))
        for xx in (cx - 5, cx + 7):
            for y in range(14, fringe(xx) - 4):
                put(im, xx, y, hair2)
        for s2 in (-1, 1):
            for i in range(12):
                y = 38 + i
                x = int(cx + s2 * (head_hw(min(y, 89)) + 1))
                put(im, x, y, hair2)
                put(im, x + s2, y, dark(hair, .22))

    if bald:
        for y in range(HT + 2, 40):
            ehw = int(head_hw(min(y, HC - 1)))
            for x in range(cx - ehw + 2, cx + ehw - 2):
                if (x + y) % 9 == 0:
                    put(im, x, y, light(skin, .26))
        for s3 in (-1, 1):
            for i in range(14):
                y = 30 + i
                x = int(cx + s3 * (head_hw(min(y, HC - 1)) - 1))
                put(im, x, y, hair if i % 3 else hair2)
                put(im, int(cx + s3 * (head_hw(min(y, HC - 1)) - 2)), y, hair2)

    if hat == "top":
        for y in range(0, 12):
            for x in range(cx - 15, cx + 15):
                k = (x - (cx - 15)) / 29
                put(im, x, y, "#3b352f" if k < 0.22 else "#191514" if k > 0.72 else "#25201d")
        for x in range(cx - 15, cx + 15):
            put(im, x, 10, "#4d4539"); put(im, x, 11, "#100e0d")
        for y in range(12, 18):
            for x in range(cx - 30, cx + 30):
                put(im, x, y, "#2e2924" if y == 12 else "#151211")
        for y in range(18, 48):                                # 帽下鬓发
            put(im, cx - 21, y, hair2); put(im, cx - 20, y, hair)
            put(im, cx + 20, y, hair2); put(im, cx + 21, y, hair2)
    elif hat == "cap":
        for y in range(14, 30):
            u = (y - 14) / 16
            hw = int(17 + 6 * math.sin(u * math.pi))
            for x in range(cx - hw, cx + hw):
                k = (x - (cx - hw)) / max(1, 2 * hw - 1)
                put(im, x, y, light(coat3, .12) if k < 0.2 else dark(coat2, .22) if k > 0.8 else coat)
        for x in range(cx - 26, cx + 10):
            put(im, x, 30, dark(coat2, .55)); put(im, x, 31, dark(coat2, .3))
        for y in range(32, 42):
            put(im, cx - 21, y, hair2); put(im, cx + 20, y, hair2)
    elif hat == "bun":
        for y in range(34, 124):                               # 压肩发（有厚度，收在下巴两侧）
            w = 3 + int(3.0 * math.sin((y - 34) / 90 * math.pi))
            for x in range(cx - 22 - w, cx - 19):
                put(im, x, y, hair2)
                if (x + y) % 5 == 0:
                    put(im, x, y, dark(hair, .18))
            for x in range(cx + 19, cx + 22 + w):
                put(im, x, y, hair2)
        for by in range(32, 54):                               # 圆髻（左侧探出半个，压到耳上方）
            for bx in range(cx - 33, cx - 14):
                u = ((bx - (cx - 24)) / 8.5) ** 2 + ((by - 42) / 10.0) ** 2
                if u <= 1:
                    c = hair if u < 0.6 else dark(hair, .3)
                    if (bx + by) % 6 == 0:
                        c = dark(hair, .42)
                    put(im, bx, by, c)
        put(im, cx - 25, 27, light(hair, .3)); put(im, cx - 26, 28, light(hair, .22))
        put(im, cx - 20, 41, dark(hair, .4)); put(im, cx - 19, 42, dark(hair, .3))
    elif hat == "long":
        for y in range(24, 132):                               # 两束长发：有厚度、发梢收窄
            t = (y - 24) / 108
            w = int(4 + 4 * math.sin(min(1.0, t * 1.2) * math.pi) - 3 * max(0, t - 0.75) / 0.25)
            for x in range(cx - 20 - w, cx - 16):
                c = hair if (x + y) % 5 else hair2
                if x < cx - 21 - w + 2:
                    c = dark(hair, .3)
                put(im, x, y, c)
            for x in range(cx + 16, cx + 20 + w):
                put(im, x, y, hair2 if (x + y) % 4 else dark(hair2, .2))
        for y in range(26, 60):                                # 额角接发，藏住发际断口
            for x in range(cx - 22, cx - 18):
                put(im, x, y, hair2)
            for x in range(cx + 18, cx + 22):
                put(im, x, y, hair2)

    # ---------------- 胡子 ----------------
    if beard:
        if beard == "full":
            for y in range(70, 114):
                if y < HC:
                    hw = int(head_hw(y)) + 5
                else:
                    hw = max(5, 13 - int((y - HC) * 0.55))
                if hw <= 0:
                    continue
                for x in range(cx - hw, cx + hw):
                    if y < 82 and abs(x - cx) < 8:
                        continue
                    k = (x - (cx - hw)) / max(1, 2 * hw - 1)
                    c = light(hair, .14) if k < 0.2 else dark(hair, .32) if k > 0.82 else hair
                    if (x * 5 + y * 3) % 9 == 0:
                        c = dark(hair, .4)
                    if abs(x - cx) > hw - 2:                   # 外缘一圈深色，胡子从皮肤里分出来
                        c = dark(hair, .46)
                    put(im, x, y, c)
            for x in range(cx - 11, cx + 12):
                put(im, x, 74, hair); put(im, x, 75, dark(hair, .26))
                put(im, x, 76, dark(hair, .1))
            for x in (cx - 7, cx, cx + 7):
                for y in range(82, 100):
                    if (x + y) % 3 == 0:
                        put(im, x, y, dark(hair, .5))
        elif beard == "mustache":
            for x in range(cx - 10, cx + 11):
                yy = 74 if abs(x - cx) > 3 else 76
                put(im, x, yy, hair); put(im, x, yy + 1, dark(hair, .3))
            for x in range(cx - 7, cx + 8):
                put(im, x, 100, hair2); put(im, x, 101, dark(hair2, .2))
        elif beard == "stubble":
            for y in range(78, 98):
                for x in range(cx - 18, cx + 19):
                    if (x * 7 + y * 5) % 11 < 2:
                        put(im, x, y, dark(skin, .48))

    if beard == "full":                                    # 胡子里的嘴要露出来，不然像没嘴
        for x in range(cx - mouthw + 1, cx + mouthw):
            put(im, x, MOUTH, dark(skin, .55))
            put(im, x, MOUTH + 1, mix(skin, "#9a5446", .55))
        put(im, cx - mouthw, MOUTH, dark(skin, .6))
        put(im, cx + mouthw, MOUTH, dark(skin, .55))

    # ---------------- 衣领 / 外层 ----------------
    if outer == "tail":
        for i in range(18):
            for x in range(cx - 23 + i, cx - 7 + i):
                put(im, x, 108 + i, coat3)
            for x in range(cx + 6 - i, cx + 22 - i):
                put(im, x, 108 + i, coat2)
        for y in range(108, 150):
            put(im, cx - 7, y, dark(coat3, .42)); put(im, cx + 6, y, dark(coat2, .48))
    elif outer == "apron":
        for y in range(112, PH):
            for x in range(cx - 24, cx + 25):
                k = (x - (cx - 24)) / 48
                put(im, x, y, "#e4dbbf" if k < 0.16 else "#b2a88e" if k > 0.84 else "#d0c6aa")
        for y in range(124, PH, 14):
            for x in range(cx - 20, cx + 20):
                put(im, x, y, "#aca285")
        for y in range(104, 120):                              # 围裙肩带
            put(im, cx - 18 + (y - 104) // 3, y, "#d0c6aa")
            put(im, cx + 17 - (y - 104) // 3, y, "#b2a88e")
    elif outer == "shawl":
        for y in range(104, 152):
            hw = int(19 + (y - 104) * 1.5)
            for x in range(cx - hw, cx + hw):
                k = (x - (cx - hw)) / max(1, 2 * hw - 1)
                put(im, x, y, coat3 if k < 0.2 else coat2 if k > 0.8 else coat)
        for x in range(cx - 13, cx + 13):
            for y in range(102, 110):
                put(im, x, y, dark(shirt, .18))
        for y in range(112, PH, 6):
            put(im, cx - 30 + (y % 12), y, light(coat, .12))    # 披肩褶
    elif outer == "vest":
        for y in range(110, PH):
            for x in range(cx - 26, cx + 26):
                k = (x - (cx - 26)) / 51
                put(im, x, y, coat3 if k < 0.14 else coat2 if k > 0.86 else coat)
        for y in range(110, PH):
            for x in range(cx - 7, cx + 7):
                put(im, x, y, shirt if (x + y) % 9 else dark(shirt, .16))
        for y in range(110, 150):
            put(im, cx - 7, y, dark(coat, .4)); put(im, cx + 6, y, dark(coat, .34))
        for y in range(116, 144, 8):
            put(im, cx - 2, y, "#d8c38a"); put(im, cx - 1, y, "#b99a5c")
    else:
        for i in range(18):
            for x in range(cx - 22 + i, cx - 6 + i):
                put(im, x, 108 + i, coat3)
            for x in range(cx + 5 - i, cx + 21 - i):
                put(im, x, 108 + i, coat2)
        for y in range(108, 154):
            put(im, cx - 6, y, dark(coat3, .38)); put(im, cx + 5, y, dark(coat2, .42))
        for y in range(114, 150, 9):
            put(im, cx, y, "#c9a963")
        for i in range(10):
            for x in range(cx - 5 + i // 2, cx + 5 - i // 2):
                put(im, x, 104 + i, shirt)
        for y in range(104, 112):
            put(im, cx - 8, y, dark(coat3, .3)); put(im, cx + 7, y, dark(coat2, .34))

    # 紧张：整体压冷一档
    if tense:
        for y in range(HT - 2, 118):
            for x in range(cx - 30, cx + 31):
                p = im.getpixel((x, y))
                if p[3] > 0 and (x + y) % 3 == 0:
                    put(im, x, y, (max(0, p[0] - 9), max(0, p[1] - 5), min(255, p[2] + 9), p[3]))
    return im


def main():
    for name, sp in SPECS.items():
        sheet = compose_sheet(sp)
        sheet.save(os.path.join(CD, name + ".png"))
        for tense in (False, True):
            p = portrait(sp, tense)
            big = p.resize((PW * 4, PH * 4), Image.NEAREST)
            thumb = p.crop((0, 0, PW, PW)).resize((64, 64), Image.NEAREST)
            suffix = "_tense" if tense else ""
            big.save(os.path.join(PRH, name + suffix + ".png"))
            thumb.save(os.path.join(PR, name + suffix + ".png"))
        print("chars:", name, "sheet + 2 portraits")


if __name__ == "__main__":
    main()
