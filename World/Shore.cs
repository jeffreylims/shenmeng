using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace 深梦物语;

/// <summary>
/// 礁石滩地表：一次烘一张不规则地表贴图盖在平铺地砖上——大块沙色起伏、3~4 种大小的不规则礁石、
/// 靠水的湿沙带、水洼、海藻、沿水边的白泡沫。目的只有一个：看不出"一格一格"。
/// </summary>
public static class Shore
{
    static readonly Color SandA = new(206, 186, 150);
    static readonly Color SandB = new(196, 174, 136);
    static readonly Color SandC = new(184, 162, 124);
    static readonly Color SandD = new(214, 196, 162);
    static readonly Color WetSand = new(112, 110, 108);
    static readonly Color RockDark = new(70, 74, 86);
    static readonly Color RockMid = new(104, 110, 122);
    static readonly Color RockLight = new(146, 152, 164);
    static readonly Color RockEdge = new(34, 36, 44);
    static readonly Color Puddle = new(52, 82, 112);
    static readonly Color PuddleHi = new(170, 196, 216);
    static readonly Color WeedA = new(52, 92, 60);
    static readonly Color WeedB = new(92, 132, 80);
    static readonly Color Foam = new(238, 246, 252);

    static float Hash(int x, int y)
    {
        int h = x * 374761393 + y * 668265263;
        h = (h ^ (h >> 13)) * 1274126177;
        return ((h ^ (h >> 16)) & 0xFFFF) / 65535f;
    }

    static float Noise(float x, float y)
    {
        int xi = (int)MathF.Floor(x), yi = (int)MathF.Floor(y);
        float fx = x - xi, fy = y - yi;
        fx = fx * fx * (3 - 2 * fx);
        fy = fy * fy * (3 - 2 * fy);
        float a = Hash(xi, yi), b = Hash(xi + 1, yi), c = Hash(xi, yi + 1), d = Hash(xi + 1, yi + 1);
        return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
    }

    static Color Lerp(Color a, Color b, float t)
        => new((int)(a.R + (b.R - a.R) * t), (int)(a.G + (b.G - a.G) * t), (int)(a.B + (b.B - a.B) * t), 255);

    public static Texture2D Build(GraphicsDevice gd, MapData m)
    {
        const int T = 32;
        int W = m.W * T, H = m.H * T;
        var buf = new Color[W * H];
        var rnd = new Random(9173 + m.W * 31 + m.H);

        bool Ground(int x, int y)
        {
            char c = m.At(x / T, y / T);
            return c == 's' || c == 'r';
        }

        float Dist(int x, int y, char want)
        {
            int tx = x / T, ty = y / T;
            float best = 999f;
            for (int j = ty - 1; j <= ty + 1; j++)
                for (int i = tx - 1; i <= tx + 1; i++)
                {
                    if (m.At(i, j) != want) continue;
                    int rx0 = i * T, ry0 = j * T;
                    int dx = Math.Max(Math.Max(rx0 - x, 0), x - (rx0 + T - 1));
                    int dy = Math.Max(Math.Max(ry0 - y, 0), y - (ry0 + T - 1));
                    float d = MathF.Sqrt(dx * dx + dy * dy);
                    if (d < best) best = d;
                }
            return best;
        }

        // 1) 底：大块沙色起伏 + 靠水一侧的湿沙带
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++)
            {
                if (!Ground(x, y)) continue;
                float n = Noise(x * 0.035f, y * 0.035f) * 0.62f + Noise(x * 0.12f, y * 0.12f) * 0.38f;
                Color c = n < 0.36f ? SandA : n < 0.58f ? SandB : n < 0.80f ? SandC : SandD;
                float wd = Dist(x, y, '~');
                if (wd < 34f) c = Lerp(c, WetSand, (1f - wd / 34f) * 0.74f);
                buf[y * W + x] = c;
            }

        // 2) 水洼：半透蓝 + 左上一道反光
        int puddles = 0;
        var placed2 = new List<(int x, int y)>();
        for (int i = 0; i < 1200 && puddles < 8; i++)
        {
            int px = rnd.Next(40, W - 40), py = rnd.Next(40, H - 40);
            if (!Ground(px, py)) continue;
            float wd = Dist(px, py, '~');
            if (wd < 10f || wd > 64f) continue;
            if (placed2.Any(q => (q.x - px) * (q.x - px) + (q.y - py) * (q.y - py) < 70 * 70)) continue;
            placed2.Add((px, py));
            puddles++;
            float rx = 15f + rnd.Next(13), ry = rx * 0.6f;
            for (int y = (int)(py - ry); y <= (int)(py + ry); y++)
                for (int x = (int)(px - rx); x <= (int)(px + rx); x++)
                {
                    if (x < 0 || y < 0 || x >= W || y >= H || !Ground(x, y)) continue;
                    float u = (x - px) / rx, v = (y - py) / ry;
                    float d = u * u + v * v;
                    if (d > 1f) continue;
                    var cur = buf[y * W + x];
                    Color c = Lerp(cur, Puddle, 0.70f);
                    if (d > 0.78f) c = Lerp(c, RockEdge, 0.25f);          // 洼沿压一圈深色
                    if (u < -0.10f && v < -0.18f && d < 0.50f) c = Lerp(c, PuddleHi, 0.62f);   // 反光
                    buf[y * W + x] = c;
                }
        }

        // 3) 礁石：四种大小、形状不规则，先大后小叠上去
        var rocks = new List<(float cx, float cy, float r, float ph, float warm)>();
        for (int gy = 12; gy < H; gy += 21)
            for (int gx = 12; gx < W; gx += 21)
            {
                if (!Ground(gx, gy)) continue;
                if (rnd.Next(100) > 25) continue;
                float r = new[] { 12f, 17f, 23f, 31f }[rnd.Next(10) switch { 0 or 1 or 2 => 0, 3 or 4 or 5 => 1, 6 or 7 => 2, _ => 3 }];
                rocks.Add((gx + rnd.Next(-7, 8), gy + rnd.Next(-7, 8), r, (float)rnd.NextDouble() * 6.28f, (float)rnd.NextDouble()));
            }

        foreach (var rk in rocks)   // 接触阴影
            for (int y = (int)(rk.cy - rk.r); y <= (int)(rk.cy + rk.r + 4); y++)
                for (int x = (int)(rk.cx - rk.r); x <= (int)(rk.cx + rk.r + 4); x++)
                {
                    if (x < 0 || y < 0 || x >= W || y >= H || !Ground(x, y)) continue;
                    float dx = x - rk.cx - 2f, dy = y - rk.cy - 3f;
                    if (dx * dx + dy * dy > rk.r * rk.r) continue;
                    var cur = buf[y * W + x];
                    buf[y * W + x] = Lerp(cur, RockEdge, 0.30f);
                }

        foreach (var rk in rocks.OrderByDescending(r => r.r))
            for (int y = (int)(rk.cy - rk.r - 2); y <= (int)(rk.cy + rk.r + 2); y++)
                for (int x = (int)(rk.cx - rk.r - 2); x <= (int)(rk.cx + rk.r + 2); x++)
                {
                    if (x < 0 || y < 0 || x >= W || y >= H || !Ground(x, y)) continue;
                    float dx = x - rk.cx, dy = y - rk.cy;
                    float ang = MathF.Atan2(dy, dx);
                    float rr = rk.r * (0.80f + 0.15f * MathF.Sin(ang * 3f + rk.ph) + 0.07f * MathF.Sin(ang * 5f + rk.ph * 2f));
                    float d = MathF.Sqrt(dx * dx + dy * dy);
                    if (d > rr) continue;
                    float s = (-dx - dy) / (rr * 1.6f);                  // 光从左上来
                    float t = Math.Clamp(0.5f + s * 0.55f, 0f, 1f);
                    Color c = t < 0.30f ? RockDark : t < 0.62f ? RockMid : RockLight;
                    c = Lerp(c, new Color(126, 112, 96), rk.warm * 0.34f);     // 每块石头色偏不同
                    if (d > rr - 1.8f) c = RockEdge;
                    buf[y * W + x] = c;
                }

        // 4) 海藻三丛：贴着水边长
        int placed = 0;
        for (int tries = 0; tries < 400 && placed < 3; tries++)
        {
            int px = rnd.Next(30, W - 30), py = rnd.Next(30, H - 30);
            if (!Ground(px, py)) continue;
            float wd = Dist(px, py, '~');
            if (wd < 2f || wd > 12f) continue;
            placed++;
            for (int s = 0; s < 9; s++)
            {
                float bx = px + rnd.Next(-10, 11), by = py + rnd.Next(-3, 4);
                float len = 10f + rnd.Next(11);
                float ph = (float)rnd.NextDouble() * 6.28f;
                for (int k = 0; k < len; k++)
                {
                    int x = (int)(bx + MathF.Sin(k * 0.55f + ph) * 2.4f);
                    int y = (int)(by - k);
                    if (x < 0 || y < 0 || x >= W || y >= H || !Ground(x, y)) continue;
                    buf[y * W + x] = k % 3 == 0 ? WeedB : WeedA;
                }
            }
        }

        // 5) 沿水边的白泡沫
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++)
            {
                char ch = m.At(x / T, y / T);
                float wob = Noise(x * 0.085f, y * 0.085f);
                if (ch == '~')
                {
                    float gdist = Dist(x, y, 's');
                    float reach = 1.5f + wob * 8.5f;           // 水边的白沫往水里吃掉一截，线就不直了
                    if (gdist > reach) continue;
                    buf[y * W + x] = new Color(Foam, (int)(215 * (1f - gdist / reach)));
                    continue;
                }
                if (!Ground(x, y)) continue;
                float wd = Dist(x, y, '~');
                if (wd > 6f) continue;
                float a = wd < 2.6f + wob * 2.5f ? 0.88f : (wd < 5.5f ? 0.40f : 0.14f * wob);
                buf[y * W + x] = Lerp(buf[y * W + x], Foam, a);
            }

        var tex = new Texture2D(gd, W, H);
        tex.SetData(buf);
        return tex;
    }
}
