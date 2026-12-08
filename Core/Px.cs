using System.Collections.Generic;
using System.IO;
using Microsoft.Xna.Framework.Graphics;

namespace 深梦物语;

/// <summary>纹理与色板。全部走 PointClamp 采样，不走内容管线，改图即生效。</summary>
public static class Px
{
    public const int T = 32;          // 一格
    public const int VW = 640;        // 内部分辨率
    public const int VH = 360;

    public static readonly Dictionary<string, Texture2D> Tiles = new();
    public static readonly Dictionary<string, Texture2D> Chars = new();
    public static readonly Dictionary<string, Texture2D> Props = new();
    public static readonly Dictionary<string, Texture2D> Objs = new();
    public static readonly Dictionary<string, Texture2D> Portrait = new();
    public static readonly Dictionary<string, Texture2D> PortraitHi = new();
    public static readonly Dictionary<string, Texture2D> Decor = new();
    public static readonly Dictionary<string, Texture2D> Fx = new();
    public static readonly Dictionary<string, Texture2D> MapThumb = new();

    public static void Load(GraphicsDevice gd, string root)
    {
        LoadDir(gd, Path.Combine(root, "assets/px2/tiles"), Tiles);
        LoadDir(gd, Path.Combine(root, "assets/px2/chars"), Chars);
        LoadDir(gd, Path.Combine(root, "assets/px2/props"), Props);
        LoadDir(gd, Path.Combine(root, "assets/px2/obj"), Objs);
        LoadDir(gd, Path.Combine(root, "assets/px2/portraits"), Portrait);
        LoadDir(gd, Path.Combine(root, "assets/px2/portraits/hi"), PortraitHi);
        LoadDir(gd, Path.Combine(root, "assets/px2/decor"), Decor);
        LoadDir(gd, Path.Combine(root, "assets/px2/fx"), Fx);
        LoadDir(gd, Path.Combine(root, "assets/px2/mapthumbs"), MapThumb);
    }

    static void LoadDir(GraphicsDevice gd, string dir, Dictionary<string, Texture2D> into)
    {
        if (!Directory.Exists(dir)) return;
        foreach (var f in Directory.GetFiles(dir, "*.png"))
        {
            using var fs = File.OpenRead(f);
            into[Path.GetFileNameWithoutExtension(f)] = Texture2D.FromStream(gd, fs);
        }
    }

    public static Texture2D Get(Dictionary<string, Texture2D> d, string k)
        => d.TryGetValue(k, out var t) ? t : null;
}
