"""重画七人角色帧表：32×48 三头身，4 向 × 4 帧走路 + 站立呼吸。
辨识靠剪影（帽子/围裙/驼背/缆绳/发绳/肩宽），不靠颜色。
输出 128×192（4 列 × 4 行），行序 下/上/左/右。
"""
import math
import os
from PIL import Image

from artkit import C, mix, canvas, put, save, OUTLINE

ROOT = os.path.join(os.path.dirname(__file__), "..")
CD = os.path.join(ROOT, "assets/px2/chars")

FW, FH = 32, 48


def P(cfg, k, d=0.0):
    """cfg 里的颜色，d>0 提亮，d<0 压暗。"""
    base = C(cfg[k])
    tgt = (255, 250, 236, 255) if d > 0 else (18, 14, 12, 255)
    return tuple(int(base[i] + (tgt[i] - base[i]) * abs(d)) for i in range(3)) + (255,)


def rect(im, x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            put(im, x, y, c)


def outline(im, c=OUTLINE):
    """1px 外描边：只描最外圈，不描内部。"""
    src = im.load()
    w, h = im.size
    edge = []
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] == 0:
                    edge.append((x, y))
                    break
    for x, y in edge:
        src[x, y] = c


def body_shape(im, cfg, cx, top, w, h, col_key, hi=True, dark_bottom=True):
    x0, x1 = cx - w // 2, cx + w // 2
    for y in range(top, top + h):
        for x in range(x0, x1):
            im.load()[x, y] = P(cfg, col_key)
    if hi:
        for x in range(x0 + 1, x1 - 1):
            put(im, x, top, P(cfg, col_key, 0.16))
        for y in range(top + 1, min(top + h, top + 4)):
            put(im, x0, y, P(cfg, col_key, 0.10))
    if dark_bottom:
        for x in range(x0, x1):
            put(im, x, top + h - 1, P(cfg, col_key, -0.28))
        for y in range(top + 1, top + h):
            put(im, x1 - 1, y, P(cfg, col_key, -0.20))


def draw_head(im, cfg, cx, top, face, phase=0):
    """头 11×13，含发/帽，face: 0下 1上 2左 3右"""
    hw, hh = 11, 13
    x0 = cx - hw // 2
    skin = C(cfg["skin"])
    hair = C(cfg["hair"])
    # 颈
    rect(im, cx - 2, top + hh - 1, cx + 3, top + hh + 2, P(cfg, "skin", -0.18))
    # 脸/后脑
    for y in range(top, top + hh):
        for x in range(x0, x0 + hw):
            # 圆角
            if (y == top and x in (x0, x0 + hw - 1)) or (y == top + hh - 1 and x in (x0, x0 + hw - 1)):
                continue
            im.load()[x, y] = skin
    # 头发/帽子
    if cfg.get("hat"):
        for y in range(top - 2, top + 5):
            for x in range(x0 - 1, x0 + hw + 1):
                if y == top - 2 and (x == x0 - 1 or x == x0 + hw):
                    continue
                im.load()[x, y] = hair
        for x in range(x0 - 2, x0 + hw + 2):
            put(im, x, top + 4, C(cfg["hat"]))
        for y in range(top - 2, top + 5):
            put(im, x0 - 1, y, P(cfg, "hair", 0.12))
    else:
        # 发际线 + 鬓角
        for y in range(top - 1, top + 4):
            for x in range(x0, x0 + hw):
                im.load()[x, y] = hair
        for y in range(top + 3, top + 8):
            put(im, x0, y, hair)
            put(im, x0 + hw - 1, y, hair)
        # 发丝高光
        for x in range(x0 + 2, x0 + 6):
            put(im, x, top - 1, P(cfg, "hair", 0.22))
    # 背面：整颗头都是头发
    if face == 1:
        for y in range(top, top + hh - 1):
            for x in range(x0 + 1, x0 + hw - 1):
                im.load()[x, y] = hair
        for x in range(x0 + 2, x0 + hw - 2):
            put(im, x, top + 1, P(cfg, "hair", 0.18))
        put(im, cx, top + hh - 3, P(cfg, "hair", -0.18))
        return
    # 脸
    if face == 0:
        for ex in (cx - 4, cx + 2):
            put(im, ex, top + 7, C("#efe6d6"))
            put(im, ex + 1, top + 7, C("#efe6d6"))
            put(im, ex, top + 8, C("#3a2c24"))
            put(im, ex + 1, top + 8, C("#efe6d6"))
        put(im, cx - 2, top + 10, P(cfg, "skin", -0.22))
        put(im, cx + 1, top + 10, P(cfg, "skin", -0.22))
    elif face in (2, 3):
        ex = cx + (2 if face == 3 else -3)
        put(im, ex, top + 7, C("#efe6d6"))
        put(im, ex, top + 8, C("#3a2c24"))
        # 鼻子凸出
        nx = cx + hw // 2 if face == 3 else cx - hw // 2
        put(im, nx, top + 8, P(cfg, "skin", -0.10))
        put(im, nx, top + 9, P(cfg, "skin", -0.16))
    # 腮红/阴影
    put(im, cx - 5, top + 9, P(cfg, "skin", -0.10))
    put(im, cx + 4, top + 9, P(cfg, "skin", -0.10))


def draw_frame(cfg, face, step):
    """step 0..3：0 站立，1/3 过渡，2 另一脚。"""
    im = canvas(FW, FH, "#00000000")
    cx = 16
    bob = 0
    if step == 1:
        bob = -1
    elif step == 3:
        bob = 1
    # 腿
    leg_y = 34 + bob
    lx, rx = cx - 5, cx + 1
    lof = {0: 0, 1: -2, 2: 2, 3: 1}  # 前后错位
    rof = {0: 0, 1: 2, 2: -2, 3: -1}
    if face in (2, 3):
        lof = {0: 0, 1: -2, 2: 3, 3: 1}
        rof = {0: 0, 1: 3, 2: -2, 3: -1}
    rect(im, lx, leg_y + lof[step], lx + 5, leg_y + 12, P(cfg, "pants"))
    rect(im, rx, leg_y + rof[step], rx + 5, leg_y + 12, P(cfg, "pants"))
    # 鞋
    rect(im, lx - 1, leg_y + 11 + lof[step], lx + 6, leg_y + 14 + lof[step], P(cfg, "shoe"))
    rect(im, rx - 1, leg_y + 11 + rof[step], rx + 6, leg_y + 14 + rof[step], P(cfg, "shoe"))
    # 裤缝阴影
    for y in range(leg_y, leg_y + 12):
        put(im, lx + 4, y, P(cfg, "pants", -0.22))
        put(im, rx + 4, y, P(cfg, "pants", -0.22))

    # 躯干
    tw = cfg.get("width", 14) - (2 if face in (2, 3) else 0)
    top = 18 + bob
    body_shape(im, cfg, cx, top, tw, 17, "coat")
    # 内衬/领口
    if face == 0:
        rect(im, cx - 2, top, cx + 2, top + 6, P(cfg, "shirt"))
        rect(im, cx - 1, top, cx + 1, top + 3, P(cfg, "skin", -0.05))
    # 围裙
    if cfg.get("apron"):
        rect(im, cx - tw // 2 + 2, top + 4, cx + tw // 2 - 2, top + 16, P(cfg, "apron"))
        for x in range(cx - tw // 2 + 2, cx + tw // 2 - 2):
            put(im, x, top + 4, P(cfg, "apron", 0.12))
    # 吊带（汤姆/内德）
    if cfg.get("strap"):
        for y in range(top + 1, top + 6):
            put(im, cx - tw // 2 + 3, y, P(cfg, "strap"))
            put(im, cx + tw // 2 - 4, y, P(cfg, "strap"))

    # 手臂
    ay = top + 3
    swing = [0, -2, 0, 2][step]
    if face in (2, 3):
        swing = [0, 2, 0, -2][step]
    lx2 = cx - tw // 2 - 3
    rx2 = cx + tw // 2
    rect(im, lx2, ay + swing, lx2 + 3, ay + 12 + swing, P(cfg, "coat", -0.16))
    rect(im, rx2, ay - swing, rx2 + 3, ay + 12 - swing, P(cfg, "coat", -0.16))
    # 手臂外缘暗线，和躯干分开
    for y in range(ay + swing, ay + 12 + swing):
        put(im, lx2 + 2, y, P(cfg, "coat", -0.34))
    for y in range(ay - swing, ay + 12 - swing):
        put(im, rx2 + 2, y, P(cfg, "coat", -0.34))
    # 手
    rect(im, lx2, ay + 11 + swing, lx2 + 3, ay + 14 + swing, P(cfg, "skin", -0.10))
    rect(im, rx2, ay + 11 - swing, rx2 + 3, ay + 14 - swing, P(cfg, "skin", -0.10))
    # 挽袖
    if cfg.get("rolled"):
        for x in range(lx2, lx2 + 3):
            put(im, x, ay + 9 + swing, P(cfg, "coat", 0.18))
            put(im, x, ay + 10 + swing, P(cfg, "coat", 0.10))
        for x in range(rx2, rx2 + 3):
            put(im, x, ay + 9 - swing, P(cfg, "coat", 0.18))
            put(im, x, ay + 10 - swing, P(cfg, "coat", 0.10))

    # 道具：科尔端杯 / 汤姆抱缆绳 / 霍尔曼背手
    if cfg.get("prop") == "cup" and face == 0:
        rect(im, rx2 + 2, ay + 12, rx2 + 6, ay + 16, C("#d9cfa8"))
        put(im, rx2 + 6, ay + 13, C("#d9cfa8"))
    if cfg.get("prop") == "rope":
        for y in range(top + 6, top + 16):
            for x in range(cx - tw // 2 + 1, cx + tw // 2 - 1):
                im.load()[x, y] = mix(C("#8a6f4a"), C("#5d4a30"), ((x + y) % 3) / 3)

    draw_head(im, cfg, cx, 5 + bob, face, step)
    outline(im)
    return im


CHARS = {
    "player": dict(skin="#dfb28a", hair="#4a3628", coat="#5d7893", shirt="#d8d2c2",
                   pants="#414652", shoe="#2f2823", width=13),
    "holman": dict(skin="#d8a97f", hair="#3a342e", coat="#79808a", shirt="#e0dacb",
                   pants="#464a53", shoe="#2a2521", width=15, hat="#4a463d"),
    "ned": dict(skin="#d3a077", hair="#5a4029", coat="#7d5e3e", shirt="#c6bba3",
                pants="#4a4038", shoe="#2a2420", width=14, rolled=True, strap="#3a2c20"),
    "betty": dict(skin="#dcae8b", hair="#6a5340", coat="#6b7a5e", shirt="#d8cfb7",
                  pants="#4a4438", shoe="#2a2420", width=16, apron="#c8bda0"),
    "kayla": dict(skin="#e6b492", hair="#8a5540", coat="#98747d", shirt="#e8ddcb",
                  pants="#5a4a52", shoe="#3a2c28", width=12),
    "cole": dict(skin="#d8a680", hair="#8f8577", coat="#6a5844", shirt="#cfc4ac",
                 pants="#3e342a", shoe="#241f1c", width=14, apron="#6a5a46", prop="cup"),
    "tom": dict(skin="#c99a76", hair="#443e37", coat="#4d6673", shirt="#9aa5a0",
                pants="#33403e", shoe="#241f1c", width=15, hat="#2e2a26", strap="#2a2a28",
                prop="rope"),
}


def main():
    os.makedirs(CD, exist_ok=True)
    for name, cfg in CHARS.items():
        sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
        for face in range(4):
            for step in range(4):
                f = draw_frame(cfg, face, step)
                sheet.paste(f, (step * FW, face * FH))
        save(sheet, os.path.join(CD, f"{name}.png"))


if __name__ == "__main__":
    main()
