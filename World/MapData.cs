using System;
using System.IO;

namespace 深梦物语;

/// <summary>文本地图：一行一串字符，'.' 草 ',' 土 's' 沙 '~' 水 'r' 岩 '=' 栈道 …</summary>
public class MapData
{
    public string Name;
    public int W, H;
    public string[] Rows;

    public static MapData Load(string path, string name = null)
    {
        var raw = File.ReadAllLines(path);
        // 去掉末尾空行，否则地图底部会多出一行"墙外"
        int n = raw.Length;
        while (n > 0 && string.IsNullOrWhiteSpace(raw[n - 1])) n--;
        var lines = new string[n];
        System.Array.Copy(raw, lines, n);
        var m = new MapData
        {
            Name = name ?? Path.GetFileNameWithoutExtension(path),
            H = lines.Length,
            Rows = lines,
            W = lines.Length > 0 ? lines[0].Length : 0
        };
        return m;
    }

    public char At(int x, int y)
    {
        if (x < 0 || y < 0 || y >= H) return 'X';
        var r = Rows[y];
        if (x >= r.Length) return 'X';
        return r[x];
    }

    public bool IsRoom => Name.StartsWith("room_");

    int _frontY = -1;
    /// <summary>前墙从第几行开始：地板往下第一整行都是墙/门的那一行。</summary>
    public int FrontY
    {
        get
        {
            if (_frontY >= 0) return _frontY;
            _frontY = H;
            for (int y = 3; y < H; y++)
            {
                bool allWall = true, floorAbove = false;
                for (int x = 0; x < W; x++)
                {
                    char c = At(x, y), u = At(x, y - 1);
                    if (c != '#' && c != 'D') { allWall = false; break; }
                    if (u == '_' || u == '.' || u == 'F') floorAbove = true;
                }
                if (allWall && floorAbove) { _frontY = y; break; }
            }
            return _frontY;
        }
    }
}
