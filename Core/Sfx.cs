using System;
using System.Collections.Generic;
using System.IO;
using Microsoft.Xna.Framework.Audio;

namespace 深梦物语;

/// <summary>音效通道：缺文件、缺音频设备都静默跳过，不影响主循环。</summary>
public static class Sfx
{
    public static float Master = 0.9f;
    public static bool Muted;

    static readonly Dictionary<string, SoundEffect> All = new();
    static SoundEffectInstance _amb;

    public static int Loaded => All.Count;
    public static int Found { get; private set; }

    public static void Load(string root)
    {
        All.Clear();
        try { _amb?.Dispose(); } catch { }
        _amb = null;
        Found = 0;
        var dir = Path.Combine(root, "assets/audio");
        if (!Directory.Exists(dir)) return;
        foreach (var f in Directory.GetFiles(dir, "*.wav"))
        {
            Found++;
            try
            {
                using var fs = File.OpenRead(f);
                All[Path.GetFileNameWithoutExtension(f)] = SoundEffect.FromStream(fs);
            }
            catch
            {
                // 没有音频设备 / 文件坏掉：这一条就不加载
            }
        }
    }

    public static bool AmbientOn { get; private set; }

    public static void ToggleAmbient()
    {
        AmbientOn = !AmbientOn;
        try
        {
            if (_amb == null && All.TryGetValue("ambient_waves", out var se))
            {
                _amb = se.CreateInstance();
                _amb.IsLooped = true;
                _amb.Volume = 0.35f * Master;
            }
            if (_amb == null) return;
            if (AmbientOn) _amb.Play(); else _amb.Pause();
        }
        catch { }
    }

    public static void Play(string name, float volume = 1f)
    {
        if (Muted || Master <= 0f) return;
        if (!All.TryGetValue(name, out var s)) return;
        try { s.Play(Math.Clamp(volume * Master, 0f, 1f), 0f, 0f); } catch { }
    }
}
