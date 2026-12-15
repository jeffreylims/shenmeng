using System;
using Microsoft.Xna.Framework;

namespace 深梦物语;

/// <summary>
/// 序章：进游戏前把「出了什么事、死的是谁、你是谁、为什么非查不可」说清楚。
/// 一页一页读，空格/点击翻页，Esc 整段跳过。读完才落到接案卡。
/// </summary>
public partial class Game1
{
    bool _prologue;
    int _proPage;
    float _proT;

    static readonly (string title, string[] lines)[] ProPages =
    {
        ("灰 角 灯 · 第 一 夜", new[]
        {
            "十二月十二日，夜。",
            "灯塔熄了四十分钟，货船「灰鸥」撞在礁上。",
            "三个人没能上岸。"
        }),
        ("死 者", new[]
        {
            "天亮前，值守的人推开了值班室的门。",
            "守夜人奥斯半躺在椅子上，嘴角一层白沫。",
            "镇上说是心疾。没有验尸，没有报官。"
        }),
        ("你", new[]
        {
            "你不是镇上的人。",
            "雇你的是奥斯的侄女，凯拉。",
            "她不信这镇上任何人——包括管事霍尔曼。"
        }),
        ("规 矩", new[]
        {
            "这个梦只有一夜：二十二点四十，到天亮。",
            "醒了案子没查清，就只能从头再来。",
            "天亮还指不出凶手，这一夜白过。"
        }),
        ("今 晚", new[]
        {
            "先看遗体，再找三样对不上的东西。",
            "灯芯　　药瓶　　窗栓",
            "R 回溯　C 共鸣　Q 扫描　G 重影"
        })
    };

    void PlayPrologue()
    {
        _prologue = true;
        _proPage = 0;
        _proT = 0f;
    }

    void EndPrologue()
    {
        _prologue = false;
        StartBriefing();
    }

    void UpdatePrologue(float dt)
    {
        _proT += dt;
        if (_proT < 0.25f) return;          // 翻页键别把刚出来的字一起吃掉
        if (_in.Back) { EndPrologue(); return; }
        if (!_in.Confirm && !_clickedThisFrame) return;

        if (_proT * ProSpeed < ProCharCount(_proPage)) { _proT = 99f; return; }  // 第一下先把整页亮出来
        if (_proPage + 1 < ProPages.Length) { _proPage++; _proT = 0f; Sfx.Play("look", 0.3f); }
        else EndPrologue();
    }

    const float ProSpeed = 34f;   // 每秒出多少字

    int ProCharCount(int page)
    {
        int n = 0;
        foreach (var l in ProPages[page].lines) n += l.Length;
        return n;
    }

    void DrawPrologue()
    {
        var (title, lines) = ProPages[_proPage];
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(6, 7, 9, 255));

        // 插画：满幅，缓慢推镜 + 横向轻移（ken burns），一页一个方向
        var art = Px.Get(Px.Fx, "pro_" + (_proPage + 1));
        if (art != null && art.Height < VH)
        {
            // 横条图（村口地图）：按原比例铺满上方，别推镜，别把字挤歪
            _sb.Draw(art, new Rectangle(0, 0, VW, art.Height), Color.White);
        }
        else if (art != null)
        {
            float t = Math.Min(_proT, 9f);
            float zoom = 1.03f + t / 9f * 0.05f;
            float dir = (_proPage % 2 == 0) ? 1f : -1f;
            float pan = MathF.Sin(t * 0.5f) * 6f * dir;
            float iw = VW * zoom, ih = VH * zoom;
            float ax = (VW - iw) * 0.5f + pan;
            float ay = (VH - ih) * 0.5f - 3f;
            _sb.Draw(art, new Rectangle((int)ax, (int)ay, (int)iw, (int)ih), Color.White);
        }
        else if (Px.MapThumb.TryGetValue("village", out var bg))
        {
            _sb.Draw(bg, new Rectangle(-40, -30, VW + 80, VH + 60), Color.White * 0.30f);
        }

        // 顶部与底部各留一点压边，画面别硬顶着屏幕边
        for (int i = 0; i < 24; i++)
            _sb.Draw(_px, new Rectangle(0, i, VW, 1), new Color(4, 5, 8, (int)(66 * (1f - i / 24f))));
        for (int i = 0; i < 30; i++)
            _sb.Draw(_px, new Rectangle(0, VH - 1 - i, VW, 1), new Color(4, 5, 8, (int)(90 * (1f - i / 30f))));

        // 字幕卡：压得住字，又不把画挡死
        var panel = new Rectangle(28, 238, 584, 106);
        _sb.Draw(_px, panel, new Color(7, 9, 12, 168));
        _sb.Draw(_px, new Rectangle(panel.X, panel.Y, panel.Width, 1), new Color(126, 108, 78, 130));
        _sb.Draw(_px, new Rectangle(panel.X, panel.Bottom - 1, panel.Width, 1), new Color(126, 108, 78, 70));
        _sb.Draw(_px, new Rectangle(panel.X, panel.Y, 1, panel.Height), new Color(126, 108, 78, 70));
        _sb.Draw(_px, new Rectangle(panel.Right - 1, panel.Y, 1, panel.Height), new Color(126, 108, 78, 70));

        int x = panel.X + 16, w = panel.Width - 32;
        PixelFont.Draw(_sb, title, x, panel.Y + 8, new Color(242, 220, 172));
        _sb.Draw(_px, new Rectangle(x, panel.Y + 26, 30, 2), new Color(202, 166, 98));
        _sb.Draw(_px, new Rectangle(x + 32, panel.Y + 26, w - 32, 1), new Color(70, 62, 48));

        // 逐字出：读得慢一点，才像有人在讲
        int budget = (int)(_proT * ProSpeed);
        int cy = panel.Y + 36;
        foreach (var raw in lines)
        {
            foreach (var p in PixelFont.Wrap(raw, w))
            {
                if (budget <= 0) { cy += 17; continue; }
                int take = Math.Min(p.Length, budget);
                budget -= p.Length;
                PixelFont.Draw(_sb, p.Substring(0, take), x, cy, new Color(234, 230, 216));
                cy += 17;
            }
            cy += 3;
        }

        // 页码点
        for (int i = 0; i < ProPages.Length; i++)
        {
            var c = i == _proPage ? new Color(230, 200, 136) : new Color(76, 72, 62);
            _sb.Draw(_px, new Rectangle(x + i * 11, panel.Bottom - 12, i == _proPage ? 7 : 4, 4), c);
        }
        string tip = _proPage + 1 < ProPages.Length ? "空格 或 点一下 继续　Esc 跳过" : "空格 或 点一下 接案　Esc 跳过";
        PixelFont.Draw(_sb, tip, panel.Right - 16 - PixelFont.Measure(tip), panel.Bottom - 19, new Color(168, 156, 134));
    }
}
