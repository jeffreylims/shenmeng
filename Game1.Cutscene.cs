using System;
using System.Collections.Generic;
using System.IO;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace 深梦物语;

partial class Game1
{
    readonly Dictionary<string, Texture2D> _cuts = new();
    readonly HashSet<string> _cutSeen = new();
    string _cutKey;
    string _cutNext;
    float _cutT;
    const float CutHold = 1.9f;

    void LoadCuts()
    {
        foreach (var f in new[] { "cut_intro", "cut_light", "cut_pier" })
        {
            try
            {
                using var fs = File.OpenRead(Path.Combine(RootDir(), "assets/px2/fx", f + ".png"));
                _cuts[f] = Texture2D.FromStream(GraphicsDevice, fs);
            }
            catch (Exception e) { Console.WriteLine($"cut {f} fail: {e.Message}"); }
        }
    }

    void PlayCut(string key, string then = null)
    {
        if (!_cuts.ContainsKey(key)) key = "cut_" + key;
        if (!_cuts.ContainsKey(key)) { if (then != null) RunCutNext(then); return; }
        _cutKey = key;
        _cutNext = then;
        _cutT = 0f;
        _cutSeen.Add(key);
    }

    void RunCutNext(string then)
    {
        if (then == "briefing") StartBriefing();
        else if (then == "choice") { _verdict = 1; _showEnding = true; _choiceOpen = true; _choiceSel = 0; }
    }

    bool UpdateCut(double dt, bool pressedSpace, bool pressedEnter)
    {
        if (_cutKey == null) return false;
        if (_shotPath != null && _demoCut != null) return true;   // 出图时定格
        _cutT += (float)dt;
        if (pressedSpace || pressedEnter) _cutT = Math.Max(_cutT, CutHold - 0.35f);
        if (_cutT >= CutHold)
        {
            var then = _cutNext;
            _cutKey = null;
            _cutNext = null;
            if (then != null) RunCutNext(then);
        }
        return true;
    }

    void DrawCut()
    {
        if (_cutKey == null) return;
        var tex = _cuts[_cutKey];
        // 淡入 0.55s / 定格 / 淡出 0.55s
        float a = MathF.Min(1f, _cutT / 0.55f);
        a = MathF.Min(a, (CutHold - _cutT) / 0.55f);
        a = Math.Clamp(a, 0f, 1f);
        // 先铺满黑底，再让过场图淡入：淡入时不会把实机画面一起透出来
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), Color.Black);
        _sb.Draw(tex, new Rectangle(0, 0, VW, VH), Color.White * a);
        // 上下胶片边：过场和结局页用同一套黑边 + 细线
        int bar = 26;
        _sb.Draw(_px, new Rectangle(0, 0, VW, bar), Color.Black);
        _sb.Draw(_px, new Rectangle(0, VH - bar, VW, bar), Color.Black);
        _sb.Draw(_px, new Rectangle(0, bar, VW, 1), new Color(120, 110, 92, (int)(160 * a)));
        _sb.Draw(_px, new Rectangle(0, VH - bar - 1, VW, 1), new Color(120, 110, 92, (int)(160 * a)));

        var (cap, sub) = _cutKey switch
        {
            "cut_intro" => ("入 梦", "第一夜 · 灰角灯"),
            "cut_light" => ("灯 芯", "有人不希望灯塔亮着"),
            "cut_pier" => ("码 头", "天快亮了，汤姆还在等"),
            _ => ("", "")
        };
        if (cap.Length > 0 && a > 0.35f)
        {
            PixelFont.Draw(_sb, cap, 22, VH - 21, new Color(226, 214, 190) * a);
            int cw = PixelFont.Measure(cap);
            PixelFont.Draw(_sb, sub, 22 + cw + 12, VH - 20, new Color(150, 156, 168) * a);
        }
        if (_cutT > 0.7f && a > 0.5f)
            PixelFont.Draw(_sb, "空格 跳过", VW - 84, VH - 21, new Color(150, 150, 150, (int)(150 * a)));
    }
}
