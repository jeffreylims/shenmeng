using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace 深梦物语;

public record PropLook(string Room, string Kind, string Name, string Text);
public record NpcLine(string Id, string Name, string Line);
public record ClueLink(string Clue, string Owner, string Wrong, string Why);
public record Confront(string Npc, string Clue, string Line);

public class LinkFile
{
    [JsonPropertyName("links")] public List<ClueLink> Links { get; set; } = new();
    [JsonPropertyName("timeline")] public List<string> Timeline { get; set; } = new();
    [JsonPropertyName("confront")] public List<Confront> Confronts { get; set; } = new();
}

/// <summary>交互文案：查看只给"第一眼的现象"，不给结论。</summary>
public static class Interact
{
    public static readonly List<PropLook> Props = new();
    public static readonly Dictionary<string, NpcLine> Npcs = new();
    public static readonly List<ClueLink> Links = new();
    public static readonly List<string> Timeline = new();
    public static readonly List<Confront> Confronts = new();

    public static void Load(string root)
    {
        var p = Path.Combine(root, "assets/interact.json");
        if (!File.Exists(p)) return;
        var parsed = JsonSerializer.Deserialize<LinkFile>(File.ReadAllText(p),
            new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        if (parsed != null)
        {
            Links.AddRange(parsed.Links);
            Timeline.AddRange(parsed.Timeline);
            Confronts.AddRange(parsed.Confronts);
        }
        using var doc = JsonDocument.Parse(File.ReadAllText(p));
        foreach (var e in doc.RootElement.GetProperty("props").EnumerateArray())
            Props.Add(new PropLook(
                e.GetProperty("room").GetString()!,
                e.GetProperty("kind").GetString()!,
                e.GetProperty("name").GetString()!,
                e.GetProperty("text").GetString()!));
        foreach (var e in doc.RootElement.GetProperty("npcs").EnumerateArray())
        {
            var n = new NpcLine(e.GetProperty("id").GetString()!, e.GetProperty("name").GetString()!,
                e.GetProperty("line").GetString()!);
            Npcs[n.Id] = n;
        }
    }

    public static Confront FindConfront(string npcName, string clueName)
        => Confronts.FirstOrDefault(c => c.Npc == npcName && c.Clue == clueName);

    public static ClueLink Link(string clueName)
    {
        var exact = Links.FirstOrDefault(l => l.Clue == clueName);
        if (exact != null) return exact;
        return Links.FirstOrDefault(l => clueName.Contains(l.Clue) || l.Clue.Contains(clueName));
    }

    public static PropLook Find(string room, string kind)
    {
        var exact = Props.FirstOrDefault(x => x.Room == room && x.Kind == kind);
        return exact ?? Props.FirstOrDefault(x => x.Room == "*" && x.Kind == kind);
    }
}
