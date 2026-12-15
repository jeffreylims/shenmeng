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
            "灰角灯的灯塔熄了四十分钟。",
            "进港的货船「灰鸥」在防波堤外撞上礁石。",
            "三个人没能上岸。"
        }),
        ("死 者", new[]
        {
            "天亮前，值守的人推开了灯塔值班室的门。",
            "守夜人奥斯半躺在椅子上，嘴角一层白沫。",
            "镇上给了说法：心疾，人自己倒下的。",
            "没有验尸，没有报官。"
        }),
        ("你", new[]
        {
            "你不是镇上的人。",
            "你从海上过来，替活人钻进死人的那一夜。",
            "雇你的是奥斯的侄女，凯拉。",
            "她说叔叔心脏好得很，前一夜还一个人扛了两桶煤油上楼。",
            "她不信这镇上任何人——包括管事霍尔曼。"
        }),
        ("规 矩", new[]
        {
            "这个梦只有一夜：从二十二点四十，到天亮。",
            "走得越深，痕迹越清。梦醒了案子没查清，就只能从头再来。",
            "天亮了还指不出凶手，这一夜就白过。"
        }),
        ("今 晚", new[]
        {
            "先看遗体——值班室在村口东边，灯塔脚下。",
            "再找三样对不上的东西：灯芯、药瓶、窗栓。",
            "梦能力：R 回溯　C 共鸣　Q 扫描　G 重影。",
            "问人、对质、记进案卷，够了就回案卷交卷。"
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
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(6, 7, 9, 255));

        // 背后压一层没人看的村口远景，让黑屏不至于太空
        if (Px.MapThumb.TryGetValue("village", out var bg))
        {
            _sb.Draw(bg, new Rectangle(-40, -30, VW + 80, VH + 60), Color.White * 0.30f);
            _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(6, 7, 9, 190));
        }
        // 上下压暗，把字托出来
        for (int i = 0; i < 60; i++)
        {
            int a = (int)(150 * (1f - i / 60f));
            _sb.Draw(_px, new Rectangle(0, i, VW, 1), new Color(4, 5, 7, a));
            _sb.Draw(_px, new Rectangle(0, VH - 1 - i, VW, 1), new Color(4, 5, 7, a));
        }

        var (title, lines) = ProPages[_proPage];
        int x = 66, w = 508;
        PixelFont.Draw(_sb, title, x, 74, new Color(238, 216, 168));
        _sb.Draw(_px, new Rectangle(x, 92, 42, 2), new Color(198, 162, 96));
        _sb.Draw(_px, new Rectangle(x + 44, 92, w - 46, 1), new Color(70, 62, 48));

        // 逐字出：读得慢一点，才像有人在讲
        int budget = (int)(_proT * ProSpeed);
        int cy = 112;
        foreach (var raw in lines)
        {
            var parts = PixelFont.Wrap(raw, w);
            foreach (var p in parts)
            {
                if (budget <= 0) { cy += 18; continue; }
                int take = Math.Min(p.Length, budget);
                budget -= p.Length;
                PixelFont.Draw(_sb, p.Substring(0, take), x, cy, new Color(228, 222, 206));
                cy += 18;
            }
            cy += 4;
        }

        // 页码点
        for (int i = 0; i < ProPages.Length; i++)
        {
            var c = i == _proPage ? new Color(226, 196, 132) : new Color(70, 66, 58);
            _sb.Draw(_px, new Rectangle(x + i * 10, VH - 34, i == _proPage ? 6 : 4, 4), c);
        }
        string tip = _proPage + 1 < ProPages.Length ? "空格 或 点一下 继续　　Esc 跳过" : "空格 或 点一下 接案　　Esc 跳过";
        PixelFont.Draw(_sb, tip, x, VH - 52, new Color(146, 138, 120));
    }
}
