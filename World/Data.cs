using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;

namespace 深梦物语;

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
    public int stage { get; set; }          // 0=第一关（默认） 2=第二关
}

public class Topic
{
    public string k { get; set; }
    public string label { get; set; }
    public List<string> need { get; set; }
    public string text { get; set; }
    public int stage { get; set; }          // 0=第一关（默认） 2=第二关
}

public class NpcDef
{
    public string id { get; set; }
    public string area { get; set; }
    public int[] pos { get; set; }
    public string name { get; set; }
    public string role { get; set; }
    public string say { get; set; }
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
