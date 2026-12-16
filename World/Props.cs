using System.Collections.Generic;
using System.IO;
using System.Text.Json;

namespace 深梦物语;

public class PropDef
{
    public string kind { get; set; }
    public string room { get; set; }
    public int x { get; set; }
    public int y { get; set; }
    public int w { get; set; }
    public int h { get; set; }
    public bool solid { get; set; }
    public float rot { get; set; }      // 歪/倒：绕底边中点转的角度
    public bool wall { get; set; }      // 挂墙上的，不画接触阴影
}

public static class Props
{
    public static List<PropDef> All = new();

    public static void Load(string path)
    {
        if (!File.Exists(path)) return;
        All = JsonSerializer.Deserialize<List<PropDef>>(File.ReadAllText(path)) ?? new();
    }
}
