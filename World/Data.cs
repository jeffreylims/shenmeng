using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;

namespace 深梦物语;

public class Hold
{
    public string name { get; set; }     // 柜子里这一件叫什么
    public string text { get; set; }     // 翻开之后看到的那句话
    public string item { get; set; }     // 能拿走的，写 IT_*
}

public class ObjDef
{
    public string id { get; set; }
    public string area { get; set; }
    public int[] pos { get; set; }
    public string name { get; set; }
    public string kind { get; set; }
    public string view { get; set; }
    public string back { get; set; }
    public string echo { get; set; }
    public string scan { get; set; }
    public string ev { get; set; }
    public string cat { get; set; }
    public bool fake { get; set; }
    public string item { get; set; }      // 可以捡起来、能递给某个人的东西
    public List<Hold> open { get; set; }  // 能打开的柜子/抽屉/箱子：里头一件件翻
    public string tide { get; set; }      // "low" = 只有退潮时才露出来
    public string climb { get; set; }     // 铁梯：走近按上，换场景
}

public class Sched
{
    public string at { get; set; }        // "22:40"
    public int[] pos { get; set; }        // 到这个点他站在哪格
    public string place { get; set; }     // 记录本上写的叫法
}

public class Topic
{
    public string k { get; set; }         // chat 闲谈 / case 案情 / private 私事 / retract 改口
    public string label { get; set; }
    public List<string> need { get; set; } // 证据 id 或捡到的 item id
    public List<string> need2 { get; set; } // 记录上的矛盾：这条也有了才算他松口
    public string after { get; set; }      // 要先让某条松口（"名字|话题"）才问得动
    public string text { get; set; }
    public string text2 { get; set; }      // 松口之后再问一遍，说的就不是原来那套了
    public string avoid { get; set; }      // 手上没东西时，他只会这样绕
}

public class NpcDef
{
    public string accept { get; set; }   // 把东西递给他时，他收下的那一句
    public string id { get; set; }
    public string area { get; set; }
    public int[] pos { get; set; }
    public string name { get; set; }
    public string role { get; set; }
    public string say { get; set; }
    public string doing { get; set; }   // 走近时头顶那行"他在干嘛"
    public string want { get; set; }    // 他想要的东西（item id）
    public List<Sched> sched { get; set; } = new();   // 三个时点、三个地方
    public List<string> idle { get; set; }
    public string echo { get; set; }
    public List<Topic> topics { get; set; } = new();
}

public static class Data
{
    public static List<ObjDef> Objects = new();
    public static List<NpcDef> Npcs = new();

    public static void Load(string path)
    {
        if (!File.Exists(path)) return;
        using var doc = JsonDocument.Parse(File.ReadAllText(path));
        Objects = JsonSerializer.Deserialize<List<ObjDef>>(doc.RootElement.GetProperty("objects").GetRawText());
        Npcs = JsonSerializer.Deserialize<List<NpcDef>>(doc.RootElement.GetProperty("npcs").GetRawText());
    }
}
