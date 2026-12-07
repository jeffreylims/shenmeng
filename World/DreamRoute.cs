using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;

namespace 深梦物语;

/// <summary>漂移痕迹：位置随时间轻微移动，移动越剧烈越是凶手停留的地方。</summary>
public static class DreamRoute
{
    public sealed class Spot
    {
        public string Scene;
        public int X, Y;
        public float Amp;      // 最大位移（像素）
        public float Period;   // 周期（秒）
        public string Label;   // 案卷/梦图上的叫法
    }

    public static readonly List<Spot> Spots = new()
    {
        new() { Scene = "room_engine", X = 7, Y = 10, Amp = 7f, Period = 3.4f, Label = "机房 · 楼梯下空地" },
        new() { Scene = "island", X = 8, Y = 9, Amp = 6f, Period = 4.2f, Label = "礁石滩 · 撞痕" },
        new() { Scene = "room_office", X = 7, Y = 7, Amp = 3f, Period = 5.0f, Label = "值班室 · 椅子压痕" }
    };

    /// <summary>某一层的漂移偏移；层数越高越平（越容易看清）。</summary>
    public static Vector2 Offset(Spot s, float t, int seed, int layer)
    {
        float calm = 1f / (1f + 0.55f * Math.Max(0, layer - 1));
        float a = MathF.Min(1f, s.Amp * calm / 4f);
        float ph = seed * 0.37f + s.X * 0.11f;
        float ox = MathF.Sin(t * (MathF.PI * 2 / s.Period) + ph) * s.Amp * calm;
        float oy = MathF.Cos(t * (MathF.PI * 2 / (s.Period * 1.6f)) + ph) * s.Amp * calm * 0.5f;
        return new Vector2(ox, oy);
    }

    /// <summary>0..1 的剧烈程度，用来决定虚影层数与亮度。</summary>
    public static float Heat(Spot s, float t, int seed)
    {
        float ph = seed * 0.37f + s.X * 0.11f;
        return 0.5f + 0.5f * MathF.Sin(t * (MathF.PI * 2 / s.Period) + ph);
    }
}
