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

        // 1) 烟囱：一簇一簇往上，横向被风推开；顶部会超出画面，靠近屋顶时才看得见
        foreach (var (px, py) in Chimneys)
        {
            int bx = px * T - cx + 16, by = py * T - cy + 44;
            for (int i = 0; i < 11; i++)
            {
                float q = (t * 0.24f + i * 0.225f + px * 0.09f) % 1f;
                int yy = by - (int)(q * 58);
                int drift = (int)(MathF.Sin(q * 1.9f + px * 0.7f) * 14 * q) - 5;
                int al = (int)(44 * (1 - q * 0.8f) * (0.42f + 0.58f * lf));
                int w = 7 + (int)(q * 15), h = 5 + (int)(q * 8);
                _sb.Draw(_px, new Rectangle(bx + drift, yy, w, h), new Color(150, 150, 146, al));
                _sb.Draw(_px, new Rectangle(bx + drift + 3, yy - 3, Math.Max(4, w - 6), Math.Max(3, h - 4)),
                    new Color(170, 170, 164, Math.Max(0, al - 14)));
            }
        }

        // 2) 水面：长条雾 + 贴着岸的碎浪
        for (int y = y0; y < y1; y++)
        {
            for (int x = x0; x < x1; x++)
            {
                if (_map.At(x, y) != '~') continue;
                int hv = Math.Abs(x * 47 + y * 71 + 5);
                int sx = x * T - cx, sy = y * T - cy;

                // 雾：一条横着的淡灰，慢慢往东移，疏密按哈希来
                if (hv % 4 == 0)
                {
                    int off = (int)((t * 5.5f + hv % 19) % (T + 40)) - 18;
                    _sb.Draw(_px, new Rectangle(sx + off - 14, sy + (hv % 6) * 4, 58, 8),
                        new Color(160, 174, 190, (int)(30 * lf + 12)));
                    if (hv % 8 == 0)
                        _sb.Draw(_px, new Rectangle(sx + off - 4, sy + (hv % 6) * 4 + 2, 34, 5),
                            new Color(174, 188, 202, (int)(18 * lf + 6)));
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
    }
}
