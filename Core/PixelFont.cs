using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace 深梦物语;

/// <summary>12px 中文点阵字体：图集 PNG + json 索引，逐字绘制。</summary>
public static class PixelFont
{
    const int CW = 14, CH = 16;
    static Texture2D _tex;
    static readonly Dictionary<char, (int i, int w)> G = new();
    static int _cols = 48;

    public static bool Ready => _tex != null;

    public static void Load(GraphicsDevice gd, string root)
    {
        var png = Path.Combine(root, "assets/px2/font/font12.png");
        var js = Path.Combine(root, "assets/px2/font/font12.json");
        if (!File.Exists(png) || !File.Exists(js)) return;
        using (var fs = File.OpenRead(png)) _tex = Texture2D.FromStream(gd, fs);
        using var doc = JsonDocument.Parse(File.ReadAllText(js));
        _cols = doc.RootElement.GetProperty("cols").GetInt32();
        foreach (var kv in doc.RootElement.GetProperty("glyphs").EnumerateObject())
        {
            if (kv.Name.Length == 0) continue;
            G[kv.Name[0]] = (kv.Value.GetProperty("i").GetInt32(), kv.Value.GetProperty("w").GetInt32());
        }
    }

    public static int Width(char c) => G.TryGetValue(c, out var g) ? g.w : 6;

    public static int Measure(string s, int spacing = 1)
    {
        int w = 0;
        foreach (var c in s) w += Width(c) + spacing;
        return w;
    }

    public static void Draw(SpriteBatch sb, string s, int x, int y, Color c, int spacing = 1)
    {
        if (_tex == null) return;
        int cx = x;
        foreach (var ch in s)
        {
            if (ch == '\n') continue;
            if (G.TryGetValue(ch, out var g))
            {
                var src = new Rectangle((g.i % _cols) * CW, (g.i / _cols) * CH, CW, CH);
                sb.Draw(_tex, new Rectangle(cx, y, CW, CH), src, c);
                cx += g.w + spacing;
            }
            else cx += 6 + spacing;
        }
    }

    /// <summary>按像素宽度折行，返回行列表。</summary>
    public static List<string> Wrap(string s, int maxW, int spacing = 1)
    {
        var lines = new List<string>();
        var cur = "";
        int w = 0;
        foreach (var ch in s)
        {
            if (ch == '\n') { lines.Add(cur); cur = ""; w = 0; continue; }
            int cw = Width(ch) + spacing;
            if (w + cw > maxW && cur.Length > 0) { lines.Add(cur); cur = ""; w = 0; }
            cur += ch;
            w += cw;
        }
        if (cur.Length > 0) lines.Add(cur);
        return lines;
    }

    /// <summary>按像素宽度截断，末尾给省略号。</summary>
    public static string Clip(string s, int maxW, int spacing = 1)
    {
        if (Measure(s, spacing) <= maxW) return s;
        int w = 0, i = 0;
        var sb = new System.Text.StringBuilder();
        foreach (var c in s)
        {
            int cw = Width(c) + spacing;
            if (w + cw > maxW - 8) break;
            sb.Append(c);
            w += cw;
            i++;
        }
        return sb + "…";
    }

    /// <summary>带描边的文字（1px 四向），保证浅底也读得清。</summary>
    public static void DrawOutline(SpriteBatch sb, string s, int x, int y, Color c, Color edge, int spacing = 1)
    {
        Draw(sb, s, x - 1, y, edge, spacing);
        Draw(sb, s, x + 1, y, edge, spacing);
        Draw(sb, s, x, y - 1, edge, spacing);
        Draw(sb, s, x, y + 1, edge, spacing);
        Draw(sb, s, x, y, c, spacing);
    }
}
