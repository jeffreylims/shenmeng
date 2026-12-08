using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace 深梦物语;

public partial class Game1
{
    /// <summary>触屏虚拟键：半透明四向 + A/B + 案卷。只在触摸设备或 --touch 时出现。</summary>
    /// <summary>触屏下把键位提示换成手势/按钮说法，不出现键盘字样。</summary>
    string HintText(string s) => _touchMode
        ? s.Replace("WASD 走   空格 走近看", "左下手 走   A 查看   B 走开  案 案卷")
           .Replace("空格", "A").Replace("WASD 走", "左下手 走").Replace("Esc", "B")
        : s;

    /// <summary>结局/真相页统一的上下胶片边，和过场共用一套版式。</summary>
    void DrawPageEdges()
    {
        const int bar = 22;
        _sb.Draw(_px, new Rectangle(0, 0, VW, bar), Color.Black);
        _sb.Draw(_px, new Rectangle(0, VH - bar, VW, bar), Color.Black);
        _sb.Draw(_px, new Rectangle(0, bar, VW, 1), new Color(110, 100, 82, 170));
        _sb.Draw(_px, new Rectangle(0, VH - bar - 1, VW, 1), new Color(110, 100, 82, 170));
    }

    void DrawTouch()
    {
        if (!_touchMode) return;
        var dim = new Color(0, 0, 0, 92);
        var line = new Color(246, 241, 228, 225);
        var fill = new Color(30, 28, 24, 110);

        // 四向
        for (int i = 0; i < InputFrame.Dpad.Length; i++)
        {
            var r = InputFrame.Dpad[i];
            FillRect(r, fill);
            FrameRect(r, line);
            int cx = r.X + r.Width / 2, cy = r.Y + r.Height / 2;
            int a = 8;
            switch (i)
            {
                case 0: Tri(cx, cy - a, cx - a, cy + a, cx + a, cy + a, line); break;
                case 1: Tri(cx, cy + a, cx - a, cy - a, cx + a, cy - a, line); break;
                case 2: Tri(cx - a, cy, cx + a, cy - a, cx + a, cy + a, line); break;
                case 3: Tri(cx + a, cy, cx - a, cy - a, cx - a, cy + a, line); break;
            }
        }

        // 梦图 / 存档
        foreach (var (r, lbl) in new[] { (InputFrame.BtnMap, "梦图"), (InputFrame.BtnSave, "存档") })
        {
            FillRect(r, fill);
            FrameRect(r, line);
            PixelFont.Draw(_sb, lbl, MidX(lbl, r), r.Y + 5, line);
        }

        // 四能力
        string[] abNames = { "回溯", "共鸣", "扫描", "重影" };
        for (int i = 0; i < InputFrame.AbilityBtns.Length; i++)
        {
            var r = InputFrame.AbilityBtns[i];
            FillRect(r, fill);
            FrameRect(r, line);
            PixelFont.Draw(_sb, abNames[i], MidX(abNames[i], r), r.Y + 4, line);
        }

        // A / B
        Circle(InputFrame.BtnA, fill, line);
        Circle(InputFrame.BtnB, fill, line);
        FillRect(InputFrame.BtnCase, fill);
        FrameRect(InputFrame.BtnCase, line);

        static int MidX(string s, Rectangle r) => r.X + (r.Width - PixelFont.Measure(s)) / 2;
        PixelFont.Draw(_sb, "A", MidX("A", InputFrame.BtnA), InputFrame.BtnA.Y + 15, line);
        PixelFont.Draw(_sb, "B", MidX("B", InputFrame.BtnB), InputFrame.BtnB.Y + 13, line);
        PixelFont.Draw(_sb, "案", MidX("案", InputFrame.BtnCase), InputFrame.BtnCase.Y + 6, line);
    }

    void FillRect(Rectangle r, Color c) => _sb.Draw(_px, r, c);

    void FrameRect(Rectangle r, Color c, int t = 2)
    {
        _sb.Draw(_px, new Rectangle(r.X, r.Y, r.Width, t), c);
        _sb.Draw(_px, new Rectangle(r.X, r.Bottom - t, r.Width, t), c);
        _sb.Draw(_px, new Rectangle(r.X, r.Y, t, r.Height), c);
        _sb.Draw(_px, new Rectangle(r.Right - t, r.Y, t, r.Height), c);
    }

    void Circle(Rectangle box, Color fill, Color rim)
    {
        int cx = box.X + box.Width / 2, cy = box.Y + box.Height / 2;
        int rad = box.Width / 2;
        for (int y = -rad; y <= rad; y++)
        {
            int w = (int)MathF.Sqrt(rad * rad - y * y);
            _sb.Draw(_px, new Rectangle(cx - w, cy + y, w * 2, 1), rim);
            if (Math.Abs(y) < rad - 3)
                _sb.Draw(_px, new Rectangle(cx - w + 2, cy + y, Math.Max(1, w * 2 - 4), 1), fill);
        }
    }

    void Tri(int x1, int y1, int x2, int y2, int x3, int y3, Color c)
    {
        for (int y = Math.Min(y1, Math.Min(y2, y3)); y <= Math.Max(y1, Math.Max(y2, y3)); y++)
        {
            int l = int.MaxValue, r = int.MinValue;
            void Edge(int ax, int ay, int bx, int by)
            {
                if ((ay <= y && by >= y) || (by <= y && ay >= y))
                {
                    if (ay == by) { l = Math.Min(l, Math.Min(ax, bx)); r = Math.Max(r, Math.Max(ax, bx)); }
                    else
                    {
                        int x = ax + (bx - ax) * (y - ay) / (by - ay);
                        l = Math.Min(l, x); r = Math.Max(r, x);
                    }
                }
            }
            Edge(x1, y1, x2, y2); Edge(x2, y2, x3, y3); Edge(x3, y3, x1, y1);
            if (l <= r) _sb.Draw(_px, new Rectangle(l, y, Math.Max(1, r - l), 1), c);
        }
    }
}
