using System;
using Microsoft.Xna.Framework;

namespace 深梦物语;

/// <summary>证物入案的“定格”：压暗全屏、目标处亮括号、扫描线扫过；第三件最重，带一下闪白与震屏。</summary>
public partial class Game1
{
    float _revealT, _revealDur;
    Vector2 _revealPos;
    int _revealW;
    float _shake;
    Vector2 _revealPush;

    int RevealWeight() => Math.Clamp(KeyCount, 1, 3);

    void BeginReveal(Vector2 worldPos, int weight)
    {
        weight = Math.Clamp(weight, 1, 3);
        _revealW = weight;
        _revealDur = weight >= 3 ? 1.05f : weight == 2 ? 0.82f : 0.62f;
        _revealT = _revealDur;
        _revealPos = worldPos;
        _shake = weight >= 3 ? 4.5f : 0f;
        // 镜头往证物推一下：以屏幕中心为基准，最多 34px
        var center = _cam + new Vector2(VW * 0.5f, VH * 0.5f);
        var push = (worldPos - center) * 0.35f;
        if (push.Length() > 34f) push = Vector2.Normalize(push) * 34f;
        _revealPush = push;
        Sfx.Play(weight >= 3 ? "mark_deep" : "mark_soft", weight >= 3 ? 0.75f : 0.6f);
    }

    void UpdateReveal(float dt)
    {
        if (_revealT > 0) _revealT -= dt;
        if (_shake > 0) _shake = MathF.Max(0f, _shake - dt * 22f);
    }

    void DrawRevealFx()
    {
        if (_revealT <= 0) return;
        float t = Math.Clamp(1f - _revealT / _revealDur, 0f, 1f);
        float fade = MathF.Min(1f, _revealT * 3.2f);
        int px0 = (int)(_revealPos.X - _cam.X);
        int py0 = (int)(_revealPos.Y - _cam.Y);

        // 1) 整屏压暗：证物亮，别的一切让一让
        int dk = (int)((74 + _revealW * 16) * fade);
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(6, 9, 14, dk));

        // 2) 目标处的光：三层叠，越外越淡
        int r = 20 + (int)(t * 10);
        int ga = (int)(MathF.Max(0f, 1f - t * 0.9f) * 78 * fade);
        _sb.Draw(_px, new Rectangle(px0 - r, py0 - r, r * 2, r * 2), new Color(236, 210, 158, ga / 2));
        _sb.Draw(_px, new Rectangle(px0 - r + 6, py0 - r + 6, (r - 6) * 2, (r - 6) * 2), new Color(244, 222, 178, ga / 2));

        // 3) 四角括号：往里收一点，像把东西框住了
        var br = new Color(238, 220, 172, (int)(fade * 210));
        int s = 13, gap = 2, w = 3;
        int lx = px0 - r - gap, rx = px0 + r + gap, ty = py0 - r - gap, by = py0 + r + gap;
        _sb.Draw(_px, new Rectangle(lx, ty, s, w), br);
        _sb.Draw(_px, new Rectangle(lx, ty, w, s), br);
        _sb.Draw(_px, new Rectangle(rx - s, ty, s, w), br);
        _sb.Draw(_px, new Rectangle(rx - w, ty, w, s), br);
        _sb.Draw(_px, new Rectangle(lx, by - w, s, w), br);
        _sb.Draw(_px, new Rectangle(lx, by - s, w, s), br);
        _sb.Draw(_px, new Rectangle(rx - s, by - w, s, w), br);
        _sb.Draw(_px, new Rectangle(rx - w, by - s, w, s), br);

        // 4) 扫描线：一条亮线自上而下穿过框
        int sy = ty + (int)(t * (by - ty));
        _sb.Draw(_px, new Rectangle(lx, sy, rx - lx, 1), new Color(216, 238, 252, (int)(fade * 190)));
        _sb.Draw(_px, new Rectangle(lx, sy + 1, rx - lx, 1), new Color(186, 214, 238, (int)(fade * 70)));

        // 5) 第三件：开头一下闪白，收得很快
        if (_revealW >= 3 && t < 0.16f)
            _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(244, 248, 255, (int)(92 * (1f - t / 0.16f))));
    }
}
