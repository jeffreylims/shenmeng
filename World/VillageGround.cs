using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace 深梦物语;

/// <summary>
/// 村口地表：跟礁石滩一套做法——整张烘出来盖在平铺地砖上。
/// 草、土路、沙岸的边界用噪声扭曲过，不是沿着 32 格切直线；
/// 一层大块起伏 + 一层细颗粒 + 散落的石子草簇，看上去是一块地，不是一格一格拼的。
/// 半分辨率烘（每像素 2×2），贴图按两倍拉回去，省一半内存和时间，像素风看不出来。
/// </summary>
public static class VillageGround
{
    const int T = 32;
    const int Sub = 2;                 // 烘焙分辨率：1 像素 = 2 屏幕像素

    static readonly Color GrassA = new(96, 122, 74);
    static readonly Color GrassB = new(84, 110, 66);
    static readonly Color GrassC = new(110, 136, 82);
    static readonly Color GrassD = new(72, 96, 58);
    static readonly Color GrassDead = new(122, 122, 82);
    static readonly Color DirtA = new(112, 88, 62);
    static readonly Color DirtB = new(126, 100, 70);
    static readonly Color DirtC = new(96, 74, 52);
    static readonly Color SandA = new(198, 178, 142);
    static readonly Color SandB = new(210, 192, 158);
    static readonly Color SandC = new(182, 162, 128);
    static readonly Color RockDark = new(62, 66, 72);
    static readonly Color RockMid = new(96, 100, 106);
    static readonly Color RockLight = new(132, 136, 142);
    static readonly Color RockEdge = new(30, 32, 38);
    static readonly Color WaterDark = new(34, 46, 58);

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
    {
        t = Math.Clamp(t, 0f, 1f);
        return new Color(
            (int)(a.R + (b.R - a.R) * t),
            (int)(a.G + (b.G - a.G) * t),
            (int)(a.B + (b.B - a.B) * t), 255);
    }

    /// <summary>这些格子算"地"：草、土、沙、树根、灯座、礁底。</summary>
    static bool GroundChar(char c) => c is '.' or ',' or 's' or 'x' or 'k' or 'T' or 'L';

    static bool GrainChar(char c) => c is '.' or ',' or 's' or 'r' or 'x' or 'k';

    static int IHash(int x, int y)
        => (unchecked(x * 73856093) ^ unchecked(y * 19349663)) & 0x7fffffff;

    static char CellAt(MapData m, float wx, float wy)
    {
        int tx = (int)MathF.Floor(wx / (T / (float)Sub));
        int ty = (int)MathF.Floor(wy / (T / (float)Sub));
        return m.At(tx, ty);
    }

    public static Texture2D Build(GraphicsDevice gd, MapData m)
    {
        int W = m.W * T / Sub, H = m.H * T / Sub;
        var buf = new Color[W * H];
        var rnd = new Random(4421 + m.W * 17 + m.H * 3);

        // 边界的扭曲：采样坐标先被低频噪声推一下，草/土/沙的交界就变成弯的
        char Warp(int x, int y)
        {
            float ox = (Noise(x * 0.045f, y * 0.045f) - 0.5f) * 13f;
            float oy = (Noise(x * 0.045f + 71f, y * 0.045f + 13f) - 0.5f) * 11f;
            char c = CellAt(m, x + ox, y + oy);
            if (GroundChar(c) || c == 'r') return c;
            // 扭到不该长草的地方（房子/水）就退回原位，免得地面爬进屋里
            char c0 = CellAt(m, x, y);
            return GroundChar(c0) || c0 == 'r' ? c0 : '~';
        }

        for (int y = 0; y < H; y++)
        {
            for (int x = 0; x < W; x++)
            {
                char c = Warp(x, y);
                if (c == '~') continue;                        // 水、房子、栈桥留给地砖
                float big = Noise(x * 0.012f, y * 0.012f) * 0.6f + Noise(x * 0.05f, y * 0.05f) * 0.4f;
                float fine = Noise(x * 0.35f, y * 0.35f);
                Color col;

                if (c == 's')
                {
                    col = big < 0.42f ? SandC : big < 0.62f ? SandA : SandB;
                    if (fine > 0.72f) col = Lerp(col, SandC, 0.5f);            // 沙粒
                    if (fine < 0.18f) col = Lerp(col, new Color(168, 148, 116), 0.45f);
                }
                else if (c == ',')
                {
                    col = big < 0.40f ? DirtC : big < 0.66f ? DirtA : DirtB;
                    // 车辙/踩踏：沿路的暗条，方向按噪声取，不是棋盘
                    float rut = Noise(x * 0.07f + 30f, y * 0.16f);
                    if (rut > 0.62f) col = Lerp(col, DirtC, (rut - 0.62f) * 1.6f);
                    if (fine > 0.80f) col = Lerp(col, new Color(140, 118, 88), 0.5f);
                }
                else
                {
                    col = big < 0.34f ? GrassD : big < 0.58f ? GrassB : big < 0.78f ? GrassA : GrassC;
                    if (fine > 0.74f) col = Lerp(col, GrassC, 0.55f);          // 亮草尖
                    if (fine < 0.16f) col = Lerp(col, GrassD, 0.55f);          // 草根的暗
                    // 枯黄斑：低频块，别整片同色
                    float dry = Noise(x * 0.02f + 200f, y * 0.02f + 90f);
                    if (dry > 0.74f) col = Lerp(col, GrassDead, (dry - 0.74f) * 1.3f);
                }

                // 交界处压一道暗边：草压土、土压沙，看起来是贴着的，不是切开的
                char cl = Warp(x - 5, y), cr = Warp(x + 5, y), cu = Warp(x, y - 5), cd = Warp(x, y + 5);
                if (cl != c || cr != c || cu != c || cd != c)
                {
                    char other = cl != c ? cl : cr != c ? cr : cu != c ? cu : cd;
                    bool darker = Rank(c) > Rank(other);
                    if (darker) col = Lerp(col, new Color(48, 56, 40), 0.22f);
                }
                buf[y * W + x] = col;
            }
        }

        // 礁石阶地：整片石头按噪声起伏上色，台地边缘压成暗的坡脚，再撒一层碎块
        bool Rock(int x, int y) => Warp(x, y) == 'r';
        for (int y = 0; y < H; y++)
        {
            for (int x = 0; x < W; x++)
            {
                if (!Rock(x, y)) continue;
                float mass = Noise(x * 0.016f, y * 0.016f) * 0.55f + Noise(x * 0.055f, y * 0.055f) * 0.45f;
                mass = Math.Clamp((mass - 0.28f) / 0.44f, 0f, 1f);
                Color col = mass < 0.5f
                    ? Lerp(RockDark, RockMid, mass * 2f)
                    : Lerp(RockMid, RockLight, (mass - 0.5f) * 2f);

                // 石纹：斜着的细层理，不是横平竖直
                float strata = Noise(x * 0.035f + y * 0.09f, y * 0.035f - x * 0.06f);
                if (strata > 0.74f) col = Lerp(col, RockEdge, (strata - 0.74f) * 1.6f);
                if (strata < 0.16f) col = Lerp(col, new Color(156, 160, 170), 0.20f);

                // 台地立面：往下 12px 内碰到地面 → 坡脚，越靠下越黑
                int face = 0;
                for (int k = 1; k <= 12; k++)
                    if (!Rock(x, y + k)) { face = k; break; }
                if (face > 0)
                {
                    float f = 1f - face / 13f;
                    col = Lerp(col, RockEdge, 0.26f + 0.46f * f);
                }
                else
                {
                    int up = 0;
                    for (int k = 1; k <= 3; k++)
                        if (!Rock(x, y - k)) { up = k; break; }
                    if (up > 0) col = Lerp(col, new Color(168, 172, 182), 0.34f - up * 0.08f);
                }
                buf[y * W + x] = col;
            }
        }

        // 石头上的碎块：大小不一，左上受光、右下压暗、一圈深边，看起来是凸出来的
        for (int gy = 6; gy < H; gy += 17)
            for (int gx = 6; gx < W; gx += 17)
            {
                if (!Rock(gx, gy)) continue;
                if (rnd.Next(100) > 46) continue;
                int bx = gx + rnd.Next(0, 17), by = gy + rnd.Next(0, 17);
                int rx = 3 + rnd.Next(4), ry = 2 + rnd.Next(3);
                for (int yy = -ry; yy <= ry; yy++)
                    for (int xx = -rx; xx <= rx; xx++)
                    {
                        float u = xx / (float)rx, v = yy / (float)ry;
                        if (u * u + v * v > 1f) continue;
                        int x2 = bx + xx, y2 = by + yy;
                        if (x2 < 0 || y2 < 0 || x2 >= W || y2 >= H) continue;
                        float s = (-u - v) * 0.5f;
                        Color c = s > 0.28f ? new Color(158, 162, 172)
                                : s < -0.30f ? new Color(58, 60, 70)
                                : Lerp(RockMid, RockLight, 0.35f);
                        if (u * u + v * v > 0.72f) c = RockEdge;
                        buf[y2 * W + x2] = c;
                    }
                // 碎块的接触影往右下
                for (int yy = -ry; yy <= ry + 2; yy++)
                    for (int xx = -rx; xx <= rx + 2; xx++)
                    {
                        int x2 = bx + xx + 1, y2 = by + yy + 2;
                        if (x2 < 0 || y2 < 0 || x2 >= W || y2 >= H) continue;
                        float u = xx / (float)(rx + 1), v = yy / (float)(ry + 1);
                        if (u * u + v * v <= 1f) continue;
                        if (u * u + v * v > 2.1f) continue;
                        buf[y2 * W + x2] = Lerp(buf[y2 * W + x2], RockEdge, 0.28f);
                    }
            }

        // 礁石与地面之间：一圈深色接触影（宽度按噪声抖，不直）
        for (int y = 0; y < H; y++)
        {
            for (int x = 0; x < W; x++)
            {
                if (Rock(x, y)) continue;
                char c = CellAt(m, x, y);
                if (!GroundChar(c)) continue;
                float wob = Noise(x * 0.13f, y * 0.13f);
                int reach = 2 + (int)(wob * 7f);
                bool near = Rock(x - reach, y) || Rock(x + reach, y) || Rock(x, y - reach) || Rock(x, y + reach);
                if (!near) continue;
                buf[y * W + x] = Lerp(buf[y * W + x], RockEdge, 0.30f);
            }
        }

        // 沙滩靠水：湿沙带 + 一条细泡沫（水里那半还是地砖，不抢）
        for (int y = 0; y < H; y++)
        {
            for (int x = 0; x < W; x++)
            {
                char c = CellAt(m, x, y);
                if (c != 's' && c != 'r') continue;
                int reach = 16 + (int)(Noise(x * 0.1f, y * 0.1f) * 12f);
                bool nearWater = CellAt(m, x - reach, y) == '~' || CellAt(m, x + reach, y) == '~'
                              || CellAt(m, x, y - reach) == '~' || CellAt(m, x, y + reach) == '~';
                if (!nearWater) continue;
                float k = 0.30f + Noise(x * 0.2f, y * 0.2f) * 0.22f;
                buf[y * W + x] = Lerp(buf[y * W + x], new Color(96, 96, 96), k);
            }
        }

        // 散落物：草丛、石子、苔、旧木屑。用世界坐标定哈希，画多少看低频疏密
        int px2 = 0;
        for (int gy = 0; gy < H; gy += 9)
            for (int gx = 0; gx < W; gx += 9)
            {
                float pick = Noise(gx * 0.09f, gy * 0.09f);
                if (pick < 0.42f) continue;
                int cx2 = gx + rnd.Next(0, 9), cy2 = gy + rnd.Next(0, 9);
                if (cx2 < 2 || cy2 < 2 || cx2 >= W - 2 || cy2 >= H - 2) continue;
                char c = CellAt(m, cx2, cy2);
                if (!GroundChar(c)) continue;
                px2++;
                if (c == '.')
                {
                    // 草簇：三根长短不一的竖线，顶端偏亮
                    int len = 3 + rnd.Next(4);
                    var g1 = new Color(120, 148, 88);
                    var g2 = new Color(86, 114, 66);
                    for (int k2 = 0; k2 < 3; k2++)
                    {
                        int xx = cx2 + rnd.Next(-2, 3);
                        int ll = len - rnd.Next(0, 2);
                        for (int j = 0; j < ll; j++)
                        {
                            int yy = cy2 - j;
                            if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
                            buf[yy * W + xx] = j == ll - 1 ? g1 : g2;
                        }
                    }
                }
                else if (c == ',')
                {
                    var pc = new Color(150, 142, 128);
                    int r = 1 + rnd.Next(2);
                    for (int yy = -r; yy <= r; yy++)
                        for (int xx = -r; xx <= r; xx++)
                        {
                            if (xx * xx + yy * yy > r * r) continue;
                            int x2 = cx2 + xx, y2 = cy2 + yy;
                            if (x2 < 0 || y2 < 0 || x2 >= W || y2 >= H) continue;
                            buf[y2 * W + x2] = Lerp(buf[y2 * W + x2], pc, 0.55f);
                        }
                }
                else if (c == 's')
                {
                    var pc = new Color(168, 150, 118);
                    for (int k2 = 0; k2 < 2; k2++)
                    {
                        int x2 = cx2 + rnd.Next(-2, 3), y2 = cy2 + rnd.Next(-1, 2);
                        if (x2 < 0 || y2 < 0 || x2 >= W || y2 >= H) continue;
                        buf[y2 * W + x2] = Lerp(buf[y2 * W + x2], pc, 0.5f);
                    }
                }
            }

        // 收尾：全地面撒一层 1px 颗粒。没有这层，噪声插值出来的就是一块块平的色斑
        for (int y = 0; y < H; y++)
        {
            for (int x = 0; x < W; x++)
            {
                int gx2 = x / 2, gy2 = y / 2;
                if (!GrainChar(Warp(gx2, gy2))) continue;
                int hv2 = IHash(x >> 1, y >> 1);
                int d2 = (hv2 % 5) - 2;           // -2..+2
                if (hv2 % 7 != 0) d2 = 0;         // 只动三成像素，别做成砂纸
                var c0 = buf[y * W + x];
                int r0 = Math.Clamp(c0.R + d2, 0, 255);
                int g0 = Math.Clamp(c0.G + d2, 0, 255);
                int b0 = Math.Clamp(c0.B + d2, 0, 255);
                // 草格再偏一点绿，石头偏一点蓝，别互相串味
                char cc = Warp(gx2, gy2);
                if (cc == '.') g0 = Math.Clamp(g0 + 3, 0, 255);
                if (cc == 'r') b0 = Math.Clamp(b0 + 2, 0, 255);
                buf[y * W + x] = new Color(r0, g0, b0, 255);
            }
        }

        // 石台上再压几道裂缝：不定向的短线，跟着噪声走
        for (int y = 4; y < H - 4; y += 3)
        {
            for (int x = 4; x < W - 4; x += 3)
            {
                int gx2 = x / 2, gy2 = y / 2;
                if (Warp(gx2, gy2) != 'r') continue;
                if (Noise(x * 0.09f, y * 0.09f) < 0.62f) continue;
                int len = 4 + IHash(x, y) % 7;
                int dx = IHash(x + 7, y) % 3 - 1;
                for (int k = 0; k < len; k++)
                {
                    int xx = x + k, yy = y + (k * dx) / 2;
                    if (xx < 0 || yy < 0 || xx >= W || yy >= H) break;
                    buf[yy * W + xx] = Lerp(buf[yy * W + xx], RockEdge, 0.45f);
                }
            }
        }

        // 草叶与石粒：8px 一格撒几根 1px 的短线，草地上才有一层"长着东西"的绒
        for (int by = 0; by < H; by += 8)
        {
            for (int bx = 0; bx < W; bx += 8)
            {
                int gx2 = bx / 2, gy2 = by / 2;
                char cc = Warp(gx2, gy2);
                if (cc != '.' && cc != 'r' && cc != ',') continue;
                int hv3 = IHash(bx, by);
                int n = 2 + hv3 % 3;
                for (int k = 0; k < n; k++)
                {
                    int xx = bx + (IHash(bx + k, by) % 8);
                    int yy = by + (IHash(bx, by + k) % 8);
                    if (xx < 1 || yy < 2 || xx >= W - 1 || yy >= H - 1) continue;
                    if (cc == '.')
                    {
                        int len = 2 + (IHash(xx, yy) % 3);
                        var dark = new Color(58, 84, 44);
                        var lit = new Color(126, 152, 88);
                        for (int j = 0; j < len; j++)
                        {
                            int y2 = yy - j;
                            if (y2 < 1) break;
                            buf[y2 * W + xx] = j == len - 1 ? lit : dark;
                        }
                    }
                    else
                    {
                        buf[yy * W + xx] = (hv3 + k) % 2 == 0
                            ? new Color(150, 154, 164)
                            : new Color(48, 50, 58);
                    }
                }
            }
        }

        var tex = new Texture2D(gd, W, H);
        tex.SetData(buf);
        return tex;
    }

    static int Rank(char c) => c switch { '~' => 0, 's' => 1, ',' => 2, '.' => 3, 'r' => 4, _ => 3 };
}
