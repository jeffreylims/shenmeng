using System;
using Microsoft.Xna.Framework;

namespace 深梦物语;

/// <summary>第一关的“活气”：烟囱冒烟、水面雾、岸边碎浪。窗与灯的呼吸在 DrawLights 里做。</summary>
public partial class Game1
{
    void DrawVillageMood(int cx, int cy, int x0, int y0, int x1, int y1)
    {
        if (_scene != "village") return;
        float lf = LightFactor;
        var t = (float)_tt;

        // 1) 烟囱：风从西边来，烟贴着屋顶往东飘；竖直往上会出画，所以只抬一点点
        foreach (var (px, py) in Chimneys)
        {
            int bx = px * T - cx + 18, by = py * T - cy + 34;
            for (int i = 0; i < 13; i++)
            {
                float q = (t * 0.20f + i * 0.077f + px * 0.05f) % 1f;
                int xx = bx + (int)(q * 78);
                int yy = by - (int)(q * 15) + (int)(MathF.Sin(q * 3.1f + px) * 2);
                float prof = MathF.Sin(q * 3.14159f);                  // 两头淡、中段浓
                int al = (int)(94 * prof * (0.45f + 0.55f * lf));
                int w = 5 + (int)(q * 16), h = 4 + (int)(q * 10);
                _sb.Draw(_px, new Rectangle(xx, yy, w, h), new Color(158, 158, 152, al));
                _sb.Draw(_px, new Rectangle(xx + 2, yy - 2, Math.Max(3, w - 5), Math.Max(2, h - 3)),
                    new Color(178, 178, 170, Math.Max(0, al - 14)));
            }
        }

        // 2) 水面：两层不同速度的雾 + 每 8 帧滚一次的细纹 + 贴着岸的碎浪
        int roll = (int)(t * 60f) / 8 % 8;          // 定帧滚动，8 帧一跳
        for (int y = y0; y < y1; y++)
        {
            for (int x = x0; x < x1; x++)
            {
                if (_map.At(x, y) != '~') continue;
                int hv = Math.Abs(x * 47 + y * 71 + 5);
                int sx = x * T - cx, sy = y * T - cy;

                // 雾：两层，慢的一层贴水面，快的一层更高更淡，疏密按哈希来
                if (hv % 4 == 0)
                {
                    int off1 = (int)((t * 3.2f + hv % 19) % (T + 40)) - 18;
                    _sb.Draw(_px, new Rectangle(sx + off1 - 14, sy + (hv % 6) * 4, 58, 8),
                        new Color(160, 174, 190, (int)(30 * lf + 12)));
                    int off2 = (int)((t * 7.6f + hv % 23) % (T + 52)) - 22;
                    _sb.Draw(_px, new Rectangle(sx + off2 - 10, sy + (hv % 6) * 4 - 3, 46, 5),
                        new Color(176, 190, 204, (int)(16 * lf + 7)));
                }

                // 细纹：每隔 8 帧整格错一次位置，像水在慢慢滚
                if (hv % 5 == 0)
                {
                    int ly = sy + 4 + (hv % 3) * 7;
                    int lx = sx + roll * 4 - 6;
                    _sb.Draw(_px, new Rectangle(lx, ly, 12, 1), new Color(196, 212, 226, (int)(22 * lf + 8)));
                }

                // 碎浪：任意一侧靠岸就画，水面边界是竖的也别漏
                bool shore = _map.At(x, y + 1) != '~' || _map.At(x, y - 1) != '~'
                          || _map.At(x + 1, y) != '~' || _map.At(x - 1, y) != '~';
                if (shore && hv % 3 != 0)
                {
                    int ph = (int)((t * 8.5f + hv % 11) % 9);
                    int al = 34 + (ph < 4 ? 26 : 0);
                    _sb.Draw(_px, new Rectangle(sx + 5 + ph, sy + T - 12, T - 12, 2),
                        new Color(214, 224, 232, al));
                    _sb.Draw(_px, new Rectangle(sx + 13, sy + T - 9, T - 22, 1),
                        new Color(198, 212, 224, al / 2));
                }
            }
        }

        // 3) 草：贴着地面 ±1px 慢摆，风从西边来，同排同相、隔列差半拍
        for (int y = y0; y < y1; y++)
        {
            for (int x = x0; x < x1; x++)
            {
                char c = _map.At(x, y);
                if (c != '.' && c != 'x' && c != ',') continue;
                int hv = Math.Abs(x * 31 + y * 17);
                if (hv % 3 != 0) continue;
                int sx = x * T - cx, sy = y * T - cy;
                float ph2 = t * 1.15f + x * 0.35f + y * 0.12f;
                int sw = MathF.Sin(ph2) >= 0f ? 1 : -1;      // 只 ±1px，不做整格晃
                int al2 = (int)(46 * lf + 18);
                _sb.Draw(_px, new Rectangle(sx + 7 + sw, sy + T - 9, 1, 6), new Color(96, 118, 78, al2));
                _sb.Draw(_px, new Rectangle(sx + 12 - sw, sy + T - 11, 1, 7), new Color(104, 126, 84, al2));
                _sb.Draw(_px, new Rectangle(sx + 21 + sw, sy + T - 8, 1, 5), new Color(88, 110, 72, al2));
            }
        }
    }
}
