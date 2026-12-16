using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace 深梦物语;

/// <summary>梦能力的触发、稳定度消耗、四段能力画面。</summary>
public partial class Game1
{
    Ability? _fxKind;
    float _fxT;
    Vector2 _fxPos;
    ObjDef _fxObj;
    string _fxLine;
    bool _awake;
    float _awakeT;
    RenderTarget2D _rtRed, _rtCyan;

    void InitAbilityFx(GraphicsDevice gd)
    {
        _rtRed = new RenderTarget2D(gd, VW, VH, false, SurfaceFormat.Color, DepthFormat.None);
        _rtCyan = new RenderTarget2D(gd, VW, VH, false, SurfaceFormat.Color, DepthFormat.None);
    }

    public int StableValue => Dream.Stable;

    void TryAbility(Ability a)
    {
        if (_awake || _showCase) return;
        Sfx.Play(a switch
        {
            Ability.Back => "ab_back",
            Ability.Echo => "ab_res",
            Ability.Scan => "ab_scan",
            _ => "ab_ghost",
        }, 0.7f);
        var o = NearestObj(64f);
        if (o == null)
        {
            _bubbleName = null;
            _bubbleText = "这里看不出异样。";
            return;
        }
        if (Dream.Stable <= 0) return;

        int before = Dream.Stable;
        Dream.Stable = Math.Max(0, Dream.Stable - Dream.Cost(a));
        Dream.Used[(int)a]++;
        // 灯快灭了：过线那一下说一声，别让人莫名其妙被苏醒
        if (before > 25 && Dream.Stable <= 25 && Dream.Stable > 0)
            ShowToast("灯快灭了。再用梦能力就要醒。", 3.2f);
        else if (before > 12 && Dream.Stable <= 12 && Dream.Stable > 0)
            ShowToast("只剩最后一口气。", 2.6f);

        _fxKind = a;
        _fxT = 1.5f;
        _fxObj = o;
        _fxPos = new Vector2(o.pos[0] * T + T * 0.5f, o.pos[1] * T + T * 0.5f);
        _bubbleText = null;

        _fxLine = a switch
        {
            Ability.Back => o.back,
            Ability.Echo => o.echo,
            Ability.Scan => o.scan,
            _ => o.echo
        };
        if (string.IsNullOrEmpty(_fxLine)) _fxLine = "梦薄了一点，还是看不出什么。";

        // 关键链：只有对应能力才把物证写进案卷
        if (!string.IsNullOrEmpty(o.ev) && !_evidence.Contains(o.ev))
        {
            bool gated = Dream.IsGated(o.ev);
            bool open = !gated || Dream.GateMatch(o.ev, a);
            if (open)
            {
                _evidence.Add(o.ev);
                Sfx.Play("evidence", 0.8f);
                _clues.Add(o.name + "｜" + (o.scan ?? o.view));
                _clueEv.Add(o.ev);
                AfterEvidence();
                if (o.ev == "EV_WICK" && _cutSeen.Add("cut_light")) PlayCut("light");
                if (gated && Dream.Recovered < 3)
                {
                    Dream.Recovered++;
                    Dream.Stable = Math.Min(Dream.Max, Dream.Stable + Dream.Recover);
                }
            }
        }

        if (Dream.Stable <= 0) { _awake = true; _awakeT = 0f; Sfx.Play("wake", 1f); }
    }

    void UpdateDream(double dt)
    {
        if (_fxT > 0) _fxT -= (float)dt;
        else _fxKind = null;
        if (_awake) _awakeT += (float)dt;
    }

    /// <summary>灯光强度：稳定度越低，全镇越暗。</summary>
    float LightFactor => Math.Clamp(Dream.Stable / 100f, 0.16f, 1f);

    void DrawAbilityFx()
    {
        if (_fxKind == null || _fxT <= 0) return;
        float t = 1f - _fxT / 1.5f;
        float a = MathF.Max(0f, 1f - t * t * 1.15f);
        var p = _fxPos - _cam;

        switch (_fxKind)
        {
            case Ability.Back: DrawBackFx(p, a); break;
            case Ability.Echo: DrawEchoFx(p, a, t); break;
            case Ability.Scan: DrawScanFx(p, a, t); break;
            case Ability.Ghost: DrawGhostFx(p, a); break;
        }

        if (!string.IsNullOrEmpty(_fxLine))
        {
            var lines = PixelFont.Wrap(_fxLine, 520);
            int h = 14 + lines.Count * 15;
            int top = 306 - h;
            _sb.Draw(_px, new Rectangle(24, top, 592, h), new Color(10, 12, 16, (int)(205 * MathF.Min(1f, a * 1.6f))));
            _sb.Draw(_px, new Rectangle(24, top, 592, 1), new Color(120, 168, 205, (int)(190 * a)));
            int y = top + 7;
            foreach (var l in lines)
            {
                PixelFont.Draw(_sb, l, 34, y, new Color(206, 224, 238) * a);
                y += 15;
            }
        }
    }

    void DrawBackFx(Vector2 p, float a)
    {
        var tex = Px.Get(Px.Objs, ObjKind(_fxObj.kind));
        int w = (tex?.Width ?? 24) * 3, h = (tex?.Height ?? 24) * 3;
        int jit = (int)(MathF.Sin((float)_tt * 42f) * 1.6f);
        if (tex != null)
        {
            for (int k = 0; k < 3; k++)
            {
                var dst = new Rectangle((int)p.X - w / 2 + jit + k * 3, (int)p.Y - h + 6 - k * 3, w, h);
                _sb.Draw(tex, dst, new Color(118, 172, 214) * (a * (0.62f - k * 0.15f)));
            }
        }
        // 旧胶片竖向划痕
        for (int i = 0; i < 4; i++)
        {
            int x = (int)p.X - 34 + i * 19 + (int)(MathF.Sin((float)_tt * 9f + i) * 2f);
            int len = 60 + (i * 13) % 40;
            _sb.Draw(_px, new Rectangle(x, (int)p.Y - len, 1, len), new Color(168, 210, 238, (int)(110 * a)));
        }
        // 只出手与动作轮廓，不给脸
        var oc = new Color(158, 206, 238) * (a * 0.9f);
        Line(p.X + 74, p.Y - 84, p.X + 50, p.Y - 40, 4, oc);
        _sb.Draw(_px, new Rectangle((int)p.X + 45, (int)(p.Y - 46), 11, 9), oc);
        Line(p.X + 54, p.Y - 38, p.X + 62, p.Y - 14, 2, oc);
        Line(p.X + 54, p.Y - 38, p.X + 40, p.Y - 12, 2, oc);
        _sb.Draw(_px, new Rectangle((int)p.X + 52, (int)(p.Y - 40), 3, 3), new Color(238, 246, 252) * a);
        // 边框
        var r = new Rectangle((int)p.X - w / 2 - 6, (int)p.Y - h - 2, w + 12, h + 12);
        Frame(r, new Color(120, 168, 205, (int)(150 * a)));
    }

    void DrawEchoFx(Vector2 p, float a, float t)
    {
        // 碎点从外向内聚拢
        for (int i = 0; i < 34; i++)
        {
            float ang = i * (MathF.PI * 2 / 34f) + i * 0.13f;
            float r = 104f * (1f - t) + 5f;
            float wob = MathF.Sin((float)_tt * 6f + i) * 2f;
            float cx = p.X + MathF.Cos(ang) * (r + wob);
            float cy = p.Y + MathF.Sin(ang) * (r + wob) * 0.8f;
            Line(cx + MathF.Cos(ang) * 11f, cy + MathF.Sin(ang) * 8f, cx, cy, 2,
                new Color(150, 198, 232) * (a * 0.8f));
            _sb.Draw(_px, new Rectangle((int)cx, (int)cy, 2, 2), new Color(214, 236, 252) * a);
        }
        // 亮核
        int core = 3 + (int)(2 * MathF.Sin(t * 3.1f));
        _sb.Draw(_px, new Rectangle((int)p.X - core * 4, (int)p.Y - core * 2, core * 8, core * 4), new Color(120, 180, 220, (int)(60 * a)));
        _sb.Draw(_px, new Rectangle((int)p.X - core, (int)p.Y - core, core * 2, core * 2), new Color(240, 248, 255, (int)(235 * a)));
        _sb.Draw(_px, new Rectangle((int)p.X - 1, (int)p.Y - core * 4, 2, core * 8), new Color(210, 236, 252) * (a * 0.5f));
    }

    void DrawScanFx(Vector2 p, float a, float t)
    {
        float r1 = 26f + 76f * t;
        float r2 = 26f + 76f * MathF.Max(0f, t - 0.22f);
        Ring(p, r1, new Color(140, 210, 230, (int)(180 * a)));
        Ring(p, r2, new Color(120, 180, 210, (int)(120 * a)));
        // 横向扫线
        int sy = (int)(p.Y - 54 + 108 * ((t * 2f) % 1f));
        _sb.Draw(_px, new Rectangle((int)p.X - 54, sy, 108, 1), new Color(160, 220, 235, (int)(150 * a)));
        // 四角括号
        int bx = 62, by = 54;
        var c = new Color(170, 224, 240, (int)(210 * a));
        _sb.Draw(_px, new Rectangle((int)p.X - bx, (int)p.Y - by, 14, 1), c);
        _sb.Draw(_px, new Rectangle((int)p.X - bx, (int)p.Y - by, 1, 12), c);
        _sb.Draw(_px, new Rectangle((int)p.X + bx - 14, (int)p.Y - by, 14, 1), c);
        _sb.Draw(_px, new Rectangle((int)p.X + bx - 1, (int)p.Y - by, 1, 12), c);
        _sb.Draw(_px, new Rectangle((int)p.X - bx, (int)p.Y + by, 14, 1), c);
        _sb.Draw(_px, new Rectangle((int)p.X - bx, (int)p.Y + by - 12, 1, 12), c);
        _sb.Draw(_px, new Rectangle((int)p.X + bx - 14, (int)p.Y + by, 14, 1), c);
        _sb.Draw(_px, new Rectangle((int)p.X + bx - 1, (int)p.Y + by - 12, 1, 12), c);
    }

    void DrawGhostScene(Vector2 p, float a)
    {
        if (_rtRed == null) return;
        _sb.End();
        GraphicsDevice.SetRenderTarget(_rtRed);
        GraphicsDevice.Clear(Color.Transparent);
        _sb.Begin(SpriteSortMode.Deferred, BlendState.NonPremultiplied, SamplerState.PointClamp);
        _sb.Draw(_rt, Vector2.Zero, new Color(255, 104, 96));
        _sb.End();

        GraphicsDevice.SetRenderTarget(_rtCyan);
        GraphicsDevice.Clear(Color.Transparent);
        _sb.Begin(SpriteSortMode.Deferred, BlendState.NonPremultiplied, SamplerState.PointClamp);
        _sb.Draw(_rt, Vector2.Zero, new Color(88, 198, 246));
        _sb.End();

        GraphicsDevice.SetRenderTarget(_rt);
        _sb.Begin(SpriteSortMode.Deferred, BlendState.NonPremultiplied, SamplerState.PointClamp);

        var src = new Rectangle((int)p.X - 118, (int)p.Y - 128, 236, 176);
        src.X = Math.Clamp(src.X, 0, VW - src.Width);
        src.Y = Math.Clamp(src.Y, 0, VH - src.Height);
        int off = 9;
        _sb.Draw(_rtRed, new Rectangle(src.X - off, src.Y, src.Width, src.Height), src, Color.White * (a * 0.62f));
        _sb.Draw(_rtCyan, new Rectangle(src.X + off, src.Y, src.Width, src.Height), src, Color.White * (a * 0.62f));

        for (int y = src.Y + 6; y < src.Bottom - 6; y += 9)
        {
            int ox = ((y / 9) % 2 == 0) ? -3 : 3;
            _sb.Draw(_px, new Rectangle((int)p.X + ox, y, 1, 9), new Color(246, 246, 240, (int)(130 * a)));
        }
        Frame(new Rectangle(src.X - off - 2, src.Y - 2, src.Width + off * 2 + 4, src.Height + 4),
            new Color(150, 190, 210, (int)(120 * a)));
    }

    void DrawGhostFx(Vector2 p, float a)
    {
        var tex = Px.Get(Px.Objs, ObjKind(_fxObj.kind));
        int tw = (tex?.Width ?? 24) * 3, th = (tex?.Height ?? 24) * 3;
        int pad = 10;
        int w = tw + pad * 2, h = th + pad * 2;
        var left = new Rectangle((int)p.X - w / 2 - 10, (int)p.Y - h + 4, w, h);
        var right = new Rectangle((int)p.X - w / 2 + 10, (int)p.Y - h + 4, w, h);

        // 两版场景切片：左偏红、右偏青，各自带框
        _sb.Draw(_px, left, new Color(196, 52, 42, (int)(120 * a)));
        _sb.Draw(_px, right, new Color(36, 132, 186, (int)(120 * a)));
        if (tex != null)
        {
            _sb.Draw(tex, new Rectangle(left.X + pad, left.Y + pad, tw, th), Color.White * (a * 0.8f));
            _sb.Draw(tex, new Rectangle(right.X + pad, right.Y + pad, tw, th), Color.White * (a * 0.8f));
        }
        Frame(left, new Color(246, 112, 98) * (a * 0.95f), 2);
        Frame(right, new Color(104, 206, 246) * (a * 0.95f), 2);

        // 错位处：两道边对不上，中间撕开
        for (int y = left.Y + 4; y < left.Bottom - 4; y += 9)
        {
            int ox = ((y / 9) % 2 == 0) ? -3 : 3;
            _sb.Draw(_px, new Rectangle((int)p.X + ox, y, 1, 9), new Color(246, 246, 240, (int)(150 * a)));
        }
        PixelFont.Draw(_sb, "?", (int)p.X - 3, left.Y - 14, new Color(220, 226, 232) * a);
    }

    void Ring(Vector2 c, float r, Color col)
    {
        int steps = (int)MathF.Max(24, r * 3.4f);
        for (int i = 0; i < steps; i++)
        {
            float ang = i * (MathF.PI * 2 / steps);
            int x = (int)(c.X + MathF.Cos(ang) * r);
            int y = (int)(c.Y + MathF.Sin(ang) * r * 0.78f);
            _sb.Draw(_px, new Rectangle(x, y, 1, 1), col);
        }
    }

    void DrawAwake()
    {
        if (!_awake) return;
        float a = MathF.Min(1f, _awakeT * 1.8f);
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(3, 4, 6, (int)(240 * a)));
        string h = "梦 断 了";
        PixelFont.Draw(_sb, h, (VW - PixelFont.Measure(h)) / 2, 120, new Color(186, 202, 218) * a);
        _sb.Draw(_px, new Rectangle(160, 146, VW - 320, 1), new Color(110, 130, 150, (int)(160 * a)));
        var lines = PixelFont.Wrap("你在床上坐起来，喉咙里全是海水的咸味。\n桌角那盏灯还亮着一格，梦里的东西正在从手缝里漏掉。", 460);
        for (int i = 0; i < lines.Count; i++)
            PixelFont.Draw(_sb, lines[i], (VW - PixelFont.Measure(lines[i])) / 2, 166 + i * 17, new Color(206, 216, 228) * a);
        string tip2 = "Enter 再睡回去";
        PixelFont.Draw(_sb, tip2, (VW - PixelFont.Measure(tip2)) / 2, 250, new Color(150, 170, 190) * a);
    }

    void Line(float x0, float y0, float x1, float y1, int thick, Color c)
    {
        int steps = (int)MathF.Max(MathF.Abs(x1 - x0), MathF.Abs(y1 - y0));
        for (int i = 0; i <= steps; i++)
        {
            float k = steps == 0 ? 0 : i / (float)steps;
            int x = (int)(x0 + (x1 - x0) * k);
            int y = (int)(y0 + (y1 - y0) * k);
            _sb.Draw(_px, new Rectangle(x, y, thick, thick), c);
        }
    }

    void Frame(Rectangle r, Color c) => Frame(r, c, 1);

    void Frame(Rectangle r, Color c, int th)
    {
        _sb.Draw(_px, new Rectangle(r.X, r.Y, r.Width, th), c);
        _sb.Draw(_px, new Rectangle(r.X, r.Bottom - th, r.Width, th), c);
        _sb.Draw(_px, new Rectangle(r.X, r.Y, th, r.Height), c);
        _sb.Draw(_px, new Rectangle(r.Right - th, r.Y, th, r.Height), c);
    }
}
