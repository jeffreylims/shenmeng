using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace 深梦物语;

public enum FgStyle
{
    Post,   // 门框立柱
    Beam,   // 横梁 / 门楣
    Plank,  // 桌角、柜台前沿、栈桥板条
    Rail,   // 栏杆
    Branch, // 低垂树枝
    Rock    // 近景礁石棱
}

public readonly record struct FgItem(string Scene, int X, int Y, int W, int H, FgStyle Style)
{
    public float BaseY(int t) => (Y + H) * t;
}

/// <summary>
/// 前景层：画在人物身前的东西。按底边 y 和人物一起排，底边更靠下就盖住人。
/// 和家具不混在一个排序里——家具是中景，能绕到后面；这里的东西是贴着镜头的前景。
/// </summary>
public static class Foreground
{
    public const int T = 32;

    static readonly FgItem[] All =
    {
        // 值班室：门口两侧立柱 + 门楣，右下桌角探进镜头
        new("room_office", 9, 12, 1, 2, FgStyle.Post),
        new("room_office", 10, 12, 1, 2, FgStyle.Post),
        new("room_office", 9, 11, 2, 1, FgStyle.Beam),
        new("room_office", 2, 12, 3, 1, FgStyle.Plank),
        new("room_office", 1, 2, 18, 1, FgStyle.Beam),

        // 酒馆：门口立柱 + 柜台前沿 + 靠墙板条
        new("room_tavern", 9, 12, 1, 2, FgStyle.Post),
        new("room_tavern", 10, 12, 1, 2, FgStyle.Post),
        new("room_tavern", 9, 11, 2, 1, FgStyle.Beam),
        new("room_tavern", 4, 6, 6, 1, FgStyle.Plank),
        new("room_tavern", 1, 2, 18, 1, FgStyle.Beam),
        new("room_tavern", 12, 11, 3, 1, FgStyle.Plank),

        // 机房：门框 + 近处铁板
        new("room_engine", 9, 12, 1, 2, FgStyle.Post),
        new("room_engine", 10, 12, 1, 2, FgStyle.Post),
        new("room_engine", 9, 11, 2, 1, FgStyle.Beam),

        // 村口：码头栏杆 + 低垂树枝 + 近处木箱角
        new("village", 37, 39, 1, 2, FgStyle.Post),
        new("village", 40, 39, 1, 2, FgStyle.Post),
        new("village", 37, 39, 4, 1, FgStyle.Rail),
        new("village", 26, 30, 5, 1, FgStyle.Branch),
        new("village", 44, 44, 3, 1, FgStyle.Plank),

        // 礁石滩：栈桥板条 + 近处礁石棱
        new("island", 4, 22, 4, 1, FgStyle.Rock),
        new("island", 27, 23, 4, 1, FgStyle.Rock),
        new("island", 26, 24, 5, 1, FgStyle.Branch)
    };

    public static List<FgItem> Items(string scene)
    {
        var list = new List<FgItem>();
        foreach (var it in All) if (it.Scene == scene) list.Add(it);
        return list;
    }

    /// <summary>按底边排序，底边越大越靠镜头。</summary>
    public static void SortByDepth(List<FgItem> list) =>
        list.Sort((a, b) => a.BaseY(T).CompareTo(b.BaseY(T)));

    public static void Draw(SpriteBatch sb, Texture2D px, FgItem it, int cx, int cy, Color tint)
    {
        int x = it.X * T - cx;
        int y = it.Y * T - cy;
        int w = it.W * T;
        int h = it.H * T;

        switch (it.Style)
        {
            case FgStyle.Post:
            {
                var dark = new Color(26, 19, 15) * tint;
                var mid = new Color(52, 38, 26) * tint;
                var lit = new Color(78, 58, 38) * tint;
                sb.Draw(px, new Rectangle(x + w / 2 - 6, y, 12, h), dark);
                sb.Draw(px, new Rectangle(x + w / 2 - 5, y, 9, h), mid);
                sb.Draw(px, new Rectangle(x + w / 2 - 4, y, 2, h), lit);
                sb.Draw(px, new Rectangle(x + w / 2 + 3, y, 1, h), new Color(20, 14, 10) * tint);
                sb.Draw(px, new Rectangle(x + w / 2 - 8, y + h - 4, 16, 4), new Color(0, 0, 0, 90));
                break;
            }
            case FgStyle.Beam:
            {
                // 门楣只是顶上一条木梁，不把整格刷黑
                int bh = Math.Min(h, 16);
                int by2 = y + h - bh;
                sb.Draw(px, new Rectangle(x, by2, w, bh), new Color(40, 29, 20) * tint);
                sb.Draw(px, new Rectangle(x, by2, w, 4), new Color(82, 60, 40) * tint);
                sb.Draw(px, new Rectangle(x, by2 + 3, w, 1), new Color(110, 82, 54) * tint);
                sb.Draw(px, new Rectangle(x, by2 + bh - 4, w, 4), new Color(0, 0, 0, 120));
                for (int i = 10; i < w; i += 28)
                    sb.Draw(px, new Rectangle(x + i, by2 + 5, 1, bh - 9), new Color(28, 20, 14) * tint);
                break;
            }
            case FgStyle.Plank:
            {
                // 桌角/板条：一条厚木板 + 底下的暗，不留整块黑
                int ph = Math.Min(h, 13);
                int py2 = y + h - ph;
                sb.Draw(px, new Rectangle(x, py2, w, ph), new Color(62, 45, 30) * tint);
                sb.Draw(px, new Rectangle(x, py2, w, 3), new Color(104, 78, 50) * tint);
                sb.Draw(px, new Rectangle(x, py2 + 3, w, 1), new Color(66, 48, 32) * tint);
                sb.Draw(px, new Rectangle(x, py2 + ph, w, 3), new Color(0, 0, 0, 96));
                sb.Draw(px, new Rectangle(x, py2 + ph + 3, w, 4), new Color(0, 0, 0, 52));
                for (int i = 6; i < w; i += 11)
                    sb.Draw(px, new Rectangle(x + i, py2 + 4, 1, ph - 5), new Color(44, 31, 21) * tint);
                break;
            }
            case FgStyle.Rail:
            {
                var dark = new Color(28, 22, 18) * tint;
                sb.Draw(px, new Rectangle(x, y + h - 10, w, 3), new Color(72, 54, 36) * tint);
                sb.Draw(px, new Rectangle(x, y + h - 4, w, 3), dark);
                for (int i = 4; i < w; i += 32)
                {
                    sb.Draw(px, new Rectangle(x + i, y, 3, h), dark);
                    sb.Draw(px, new Rectangle(x + i, y, 1, h), new Color(88, 66, 44) * tint);
                }
                break;
            }
            case FgStyle.Rock:
            {
                var r1 = new Color(44, 50, 58) * tint;
                var r2 = new Color(62, 70, 80) * tint;
                var r3 = new Color(84, 94, 104) * tint;
                int rh = Math.Min(h, 18);
                int ry = y + h - rh;
                for (int i = 0; i < w; i += 7)
                {
                    int tw = 5 + (i % 3) * 2;
                    int th = rh - (i % 4) * 3;
                    sb.Draw(px, new Rectangle(x + i, ry + (rh - th), tw, th), i % 2 == 0 ? r1 : r2);
                    sb.Draw(px, new Rectangle(x + i, ry + (rh - th), tw, 2), r3);
                }
                sb.Draw(px, new Rectangle(x, y + h, w, 4), new Color(0, 0, 0, 80));
                break;
            }
            case FgStyle.Branch:
            {
                var b1 = new Color(34, 46, 32) * tint;
                var b2 = new Color(48, 62, 40) * tint;
                for (int i = 0; i < w; i += 2)
                {
                    int yy = y + (int)(MathF.Sin(i * 0.14f) * 6f) + 8;
                    sb.Draw(px, new Rectangle(x + i, yy, 3, 4), i % 6 == 0 ? b2 : b1);
                    if (i % 14 == 0)
                        sb.Draw(px, new Rectangle(x + i, yy + 5, 9, 3), b1);
                }
                for (int i = 0; i < w; i += 12)
                    sb.Draw(px, new Rectangle(x + i, y + h - 3, 1, 3), new Color(20, 26, 20) * tint);
                break;
            }
        }
    }
}

/// <summary>地面纵深：越远越小、越淡，脚底对齐地面。</summary>
public static class Depth
{
    public static float Scale(float worldY, float camY, int viewH)
    {
        float t = (worldY - (camY + viewH * 0.55f)) / (viewH * 0.55f);
        t = Math.Clamp(t, -1f, 1f);
        return 1f + t * 0.16f;          // 0.84（远）→ 1.16（近）
    }

    public static float Alpha(float worldY, float camY, int viewH)
    {
        float t = (worldY - (camY + viewH * 0.55f)) / (viewH * 0.55f);
        t = Math.Clamp(t, -1f, 1f);
        return 0.86f + (t + 1f) * 0.07f; // 0.86 → 1.00
    }
}
