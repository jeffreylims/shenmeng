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
                   outer="wool", hat=None, beard=None),
    "holman": dict(coat="#2b3a2e", coat2="#1c271f", coat3="#42553f",
                   shirt="#b6ac93", trousers="#2a2723", boot="#1f1a15",
                   skin="#bf9270", hair="#1d1a18", hair2="#0f0d0c",
                   outer="tail", hat="top", beard="mustache"),
    "cole": dict(coat="#6b5540", coat2="#4a3a2b", coat3="#8a7052",
                 shirt="#c2b79b", trousers="#4b4033", boot="#33281f",
                 skin="#c9a179", hair="#d8d2c2", hair2="#b3ac9c",
                 outer="apron", hat=None, beard="full"),
    "ned": dict(coat="#5a4f3c", coat2="#3e362a", coat3="#75684f",
                shirt="#8a7f68", trousers="#3c352a", boot="#2b241c",
                skin="#c09268", hair="#4a3b2a", hair2="#332818",
                outer="vest", hat="cap", beard="stubble"),
    "betty": dict(coat="#5f5568", coat2="#413a4a", coat3="#7d7288",
                  shirt="#c8c2b0", trousers="#4a4450", boot="#2e2830",
                  skin="#d2a67e", hair="#6b4a2e", hair2="#4d3520",
                  outer="apron", hat="bun", beard=None),
    "kayla": dict(coat="#38414d", coat2="#252b34", coat3="#4f5b6a",
                  shirt="#b0a894", trousers="#33383f", boot="#241f1c",
                  skin="#cc9f76", hair="#1b1a1d", hair2="#0c0b0d",
                  outer="shawl", hat="long", beard=None),
    "tom": dict(coat="#5b4a35", coat2="#3f3222", coat3="#786449",
                shirt="#a89c82", trousers="#3a3126", boot="#2a2219",
                skin="#b98a5f", hair="#9a958a", hair2="#77726a",
                outer="oil", hat="cap", beard="full"),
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
    """128×160 像素胸像：椭圆头型 + 五官分层 + 受光/背光 + 衣领细节。"""
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    coat, coat2, coat3 = sp["coat"], sp["coat2"], sp["coat3"]
    skin, hair, hair2 = sp["skin"], sp["hair"], sp["hair2"]
    shirt = sp["shirt"]
    cx = 64

    bg0, bg1 = ("#24211d", "#35312a") if not tense else ("#1e2026", "#2a2d34")
    for y in range(PH):
        for x in range(PW):
            d = ((x - cx) / (PW / 2)) ** 2 + ((y - 52) / (PH / 2)) ** 2
            put(im, x, y, mix(bg0, bg1, max(0.0, 1 - d * 0.85)))

    # ---- 肩与胸：斜坡肩线 ----
    for y in range(104, PH):
        t = (y - 104) / (PH - 104)
        hw = int(34 + 34 * min(1, t * 2.2))
        for x in range(cx - hw, cx + hw):
            k = (x - (cx - hw)) / max(1, 2 * hw - 1)
            base = shirt if sp["outer"] == "apron" else coat
            c = coat3 if sp["outer"] != "apron" and k < 0.16 else coat2 if k > 0.86 else base
            if sp["outer"] == "apron":
                c = light(shirt, .12) if k < 0.2 else dark(shirt, .22) if k > 0.82 else shirt
            put(im, x, y, c)
    # 衣褶
    for i in range(4):
        y = 116 + i * 9
        for x in range(cx - 24 + i * 4, cx + 22 - i * 3):
            if (x + y) % 7 < 2:
                put(im, x, y, dark(coat, .18) if sp["outer"] != "apron" else dark(shirt, .16))

    # ---- 外层服装细节 ----
    if sp["outer"] == "tail":
        for y in range(104, 150):
            for x in range(cx - 30, cx - 12):
                put(im, x, y, coat3)
            for x in range(cx + 12, cx + 30):
                put(im, x, y, coat2)
        for y in range(104, 152):
            for x in range(cx - 8, cx + 8):
                put(im, x, y, shirt)
        for y in range(104, 150):
            put(im, cx - 8, y, dark(coat3, .4)); put(im, cx + 7, y, dark(coat2, .4))
    elif sp["outer"] == "apron":
        for y in range(116, PH):
            for x in range(cx - 26, cx + 26):
                k = (x - (cx - 26)) / 51
                put(im, x, y, "#ded5b8" if k < 0.18 else "#a49a80" if k > 0.86 else "#c6bca0")
        for y in range(124, PH, 12):
            for x in range(cx - 22, cx + 22):
                put(im, x, y, "#b3a98d")
        # 围裙带在肩上
        for y in range(104, 124):
            put(im, cx - 20 + (y - 104), y, "#c6bca0")
            put(im, cx + 19 - (y - 104), y, "#a49a80")
    elif sp["outer"] == "shawl":
        for i in range(6):
            for y in range(102 + i * 6, 110 + i * 6):
                for x in range(cx - 34 + i * 2, cx + 34 - i * 2):
                    k = (x - (cx - 34 + i * 2)) / max(1, 68 - i * 4)
                    put(im, x, y, coat3 if k < 0.25 else coat2 if k > 0.78 else coat)
        for x in range(cx - 20, cx + 20):     # 披肩领口
            for y in range(104, 112):
                put(im, x, y, dark(coat, .3))
    elif sp["outer"] == "vest":
        for y in range(106, PH):
            for x in range(cx - 28, cx + 28):
                k = (x - (cx - 28)) / 55
                put(im, x, y, coat3 if k < 0.16 else coat2 if k > 0.84 else coat)
        for y in range(106, PH):
            for x in range(cx - 6, cx + 6):
                put(im, x, y, shirt)
        for y in range(106, 150):
            put(im, cx - 6, y, dark(coat, .4)); put(im, cx + 5, y, dark(coat, .35))
    else:
        for y in range(104, PH):
            for x in range(cx - 4, cx + 4):
                put(im, x, y, coat2)
        # 翻领
        for i in range(20):
            for x in range(cx - 20 + i, cx - 6 + i):
                put(im, x, 104 + i, coat3)
            for x in range(cx + 5 - i, cx + 19 - i):
                put(im, x, 104 + i, coat2)

    # ---- 脖子 ----
    for y in range(88, 110):
        hw = 11 if y < 100 else 13
        for x in range(cx - hw, cx + hw):
            k = (x - (cx - hw)) / max(1, 2 * hw - 1)
            put(im, x, y, light(skin, .14) if k < 0.2 else dark(skin, .3) if k > 0.8 else skin)
    for x in range(cx - 9, cx + 9):           # 下颌投影
        put(im, x, 88, dark(skin, .3))
        put(im, x, 89, dark(skin, .22))

    # ---- 头型：椭圆 + 收下颌 ----
    hy0, hy1 = 22, 92
    for y in range(hy0, hy1):
        t = (y - hy0) / (hy1 - hy0)
        hw = 20 - 4 * max(0, (t - 0.55) / 0.45) ** 1.6 - (3 if t < 0.1 else 0)
        for x in range(int(cx - hw), int(cx + hw)):
            k = (x - (cx - hw)) / max(1, 2 * hw - 1)
            c = light(skin, .14) if k < 0.2 else dark(skin, .26) if k > 0.84 else skin
            put(im, x, y, c)
    # 耳朵
    for ex in (cx - 22, cx + 20):
        for y in range(54, 70):
            put(im, ex, y, dark(skin, .2))
            put(im, ex + 1, y, skin)
    # 颧骨与下颌受光
    for x in range(cx - 16, cx - 8):
        for y in range(66, 74):
            if (x + y) % 3 == 0:
                put(im, x, y, light(skin, .16))
    for x in range(cx - 4, cx + 6):
        put(im, x, 90, dark(skin, .3))

    # ---- 五官 ----
    eye_y = 56
    for sign in (-1, 1):
        ex = cx + sign * 10
        for x in range(ex - 6, ex + 6):                 # 眼窝阴影
            put(im, x, eye_y - 2, dark(skin, .18))
        for y in range(eye_y, eye_y + 5):
            for x in range(ex - 6, ex + 6):
                put(im, x, y, "#efe8d8")
        for y in range(eye_y, eye_y + 2):               # 上眼睑
            for x in range(ex - 6, ex + 6):
                put(im, x, y, dark(skin, .38))
        for y in range(eye_y + 1, eye_y + 5):           # 虹膜
            for x in range(ex - 2 + (1 if sign < 0 else -1), ex + 3):
                if 0 <= x < PW:
                    put(im, x, y, "#5a4326")
        for y in range(eye_y + 1, eye_y + 4):
            for x in range(ex - 1, ex + 2):
                put(im, x, y, "#171310")
        put(im, ex - 2, eye_y + 1, "#fffaf0")           # 高光
        for x in range(ex - 6, ex + 6):                 # 下眼睑影
            put(im, x, eye_y + 5, dark(skin, .26))
        # 眉
        bx = ex - 8
        for i in range(14):
            yy = eye_y - 6 - int(1.6 * math.sin(i / 13 * math.pi))
            put(im, bx + i, yy, dark(hair, .1) if not tense else dark(hair, .55))
            put(im, bx + i, yy + 1, dark(hair, .35) if not tense else dark(hair, .7))
    # 鼻
    for y in range(62, 76):
        put(im, cx + 2, y, dark(skin, .26))
    for y in range(66, 74):
        put(im, cx - 1, y, light(skin, .22))
    for x in range(cx - 4, cx + 5):
        put(im, x, 78, dark(skin, .22))
    put(im, cx - 3, 79, dark(skin, .45))
    put(im, cx + 3, 79, dark(skin, .4))
    put(im, cx - 2, 76, light(skin, .3))
    # 嘴
    for x in range(cx - 7, cx + 7):
        put(im, x, 82, dark(skin, .5))
    for x in range(cx - 5, cx + 5):
        put(im, x, 83, "#9a5a4c")
    for x in range(cx - 3, cx + 3):
        put(im, x, 84, dark(skin, .35))
    # 颊
    for i in range(4):
        put(im, cx - 16 + i, 72 + i % 2, mix(skin, "#b4593f", .28))
        put(im, cx + 14 - i, 72 + i % 2, mix(skin, "#b4593f", .24))

    # ---- 头发 / 帽子 / 胡子 ----
    hat = sp["hat"]
    if hat == "top":
        for y in range(0, 14):                            # 筒
            for x in range(cx - 16, cx + 16):
                put(im, x, y, "#211d1b" if x < cx + 8 else "#181513")
        for x in range(cx - 16, cx - 8):
            for y in range(0, 14):
                put(im, x, y, "#38322d")
        for y in range(14, 20):                           # 檐
            for x in range(cx - 30, cx + 30):
                put(im, x, y, "#171413" if y > 15 else "#2e2925")
        for x in range(cx - 18, cx + 18):                 # 帽下鬓发
            for y in range(20, 30):
                put(im, x, y, hair)
        for x in range(cx - 20, cx - 14):
            for y in range(26, 46):
                put(im, x, y, hair2)
        for x in range(cx + 14, cx + 20):
            for y in range(26, 46):
                put(im, x, y, hair2)
    elif hat == "cap":
        for y in range(14, 28):
            hw = 22 - abs(y - 20) // 3
            for x in range(cx - hw, cx + hw):
                k = (x - (cx - hw)) / max(1, 2 * hw - 1)
                put(im, x, y, coat3 if k < 0.25 else coat2 if k > 0.75 else coat)
        for x in range(cx - 24, cx + 16):
            for y in range(26, 30):
                put(im, x, y, dark(coat2, .3))
        for x in range(cx - 20, cx + 20):
            for y in range(28, 36):
                put(im, x, y, hair)
    elif hat == "bun":
        for x in range(cx - 22, cx + 22):                 # 刘海
            for y in range(18, 34):
                hit = (y - 18) < 14 - abs(x - cx) // 3
                if hit:
                    put(im, x, y, hair if x < cx + 10 else hair2)
        for y in range(30, 78):                            # 两侧鬓发
            for x in range(cx - 24, cx - 16):
                put(im, x, y, hair2 if y > 46 else hair)
            for x in range(cx + 16, cx + 24):
                put(im, x, y, hair2)
        for y in range(14, 42):                            # 低髻（露在头外）
            for x in range(cx - 34, cx - 20):
                if (x - (cx - 27)) ** 2 / 1.0 + (y - 27) ** 2 < 66:
                    put(im, x, y, hair if x > cx - 27 else hair2)
        for i in range(5):                                  # 髻上发丝
            put(im, cx - 30 + i, 22 + (i % 2), light(hair, .12))
    elif hat == "long":
        for x in range(cx - 24, cx + 24):
            for y in range(16, 36):
                if (y - 16) < 18 - abs(x - cx) // 3:
                    put(im, x, y, hair if x < cx + 8 else hair2)
        for y in range(26, 118):                           # 垂发到肩（贴住刘海）
            for x in range(cx - 28, cx - 17):
                put(im, x, y, hair if x < cx - 22 else hair2)
            for x in range(cx + 17, cx + 28):
                put(im, x, y, hair2)
        for y in range(96, 118):
            for x in range(cx - 30, cx - 16):
                put(im, x, y, hair2)
        for x in range(cx - 14, cx - 6):                   # 发丝高光（竖向两道）
            for y in range(22, 34):
                if x % 4 == 0:
                    put(im, x, y, light(hair, .12))
        for x in range(cx + 4, cx + 12):
            for y in range(22, 30):
                if x % 4 == 2:
                    put(im, x, y, light(hair, .08))
    else:
        for x in range(cx - 22, cx + 22):                  # 短发
            for y in range(18, 32):
                if (y - 18) < 14 - abs(x - cx) // 4:
                    put(im, x, y, hair if x < cx + 6 else hair2)
        for x in range(cx - 22, cx - 16):
            for y in range(30, 48):
                put(im, x, y, hair2)
        for x in range(cx + 16, cx + 22):
            for y in range(30, 48):
                put(im, x, y, hair2)
        if sp["beard"]:
            pass

    if sp["beard"] == "full":
        for y in range(74, 100):                           # 白须盖住下颌
            hw = 18 - max(0, (y - 74)) // 5
            for x in range(cx - hw, cx + hw):
                k = (x - (cx - hw)) / max(1, 2 * hw - 1)
                put(im, x, y, light(sp["hair"], .14) if k < 0.2 else dark(sp["hair"], .16) if k > 0.8 else sp["hair"])
        for x in range(cx - 7, cx - 1):                     # 髭（断开）
            for y in range(78, 81):
                put(im, x, y, sp["hair"])
        for x in range(cx + 1, cx + 7):
            for y in range(78, 81):
                put(im, x, y, sp["hair"])
        for x in range(cx - 5, cx + 5):                     # 露出的嘴
            put(im, x, 83, "#7d4038")
            put(im, x, 84, dark(skin, .42))
        for x in range(cx - 12, cx + 12):                   # 须下暗影
            put(im, x, 92, dark(sp["hair"], .35))
    elif sp["beard"] == "mustache":
        for x in range(cx - 9, cx - 1):
            for y in range(77, 80):
                put(im, x, y, sp["hair"])
        for x in range(cx + 1, cx + 9):
            for y in range(77, 80):
                put(im, x, y, sp["hair"])
        for x in range(cx - 9, cx - 4):
            put(im, x, 77, light(sp["hair"], .2))
        for x in range(cx - 8, cx - 1):
            put(im, x, 80, dark(sp["hair"], .3))
        for x in range(cx + 1, cx + 8):
            put(im, x, 80, dark(sp["hair"], .3))
    elif sp["beard"] == "stubble":
        for i in range(22):
            x = cx - 14 + (i * 7) % 28
            y = 76 + (i * 5) % 16
            put(im, x, y, dark(skin, .5))

    # ---- tense：整体压冷 + 眼下阴影 + 重眉 ----
    if tense:
        px = im.load()
        for y in range(PH):
            for x in range(PW):
                r_, g_, b_, a_ = px[x, y]
                px[x, y] = (int(r_ * .85), int(g_ * .92), int(b_ * 1.06), a_)
        for sign in (-1, 1):
            ex = cx + sign * 10
            for x in range(ex - 6, ex + 6):
                put(im, x, eye_y + 6, dark(skin, .5))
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
