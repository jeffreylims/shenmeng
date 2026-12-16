using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;

namespace 深梦物语;

/// <summary>
/// 交卷：三问三选一。只点人名不算定罪。
/// 全对且三件物证在册才算说得清；全对缺物证是「说得出，证不出」；错一问给具体矛盾。
/// </summary>
public partial class Game1
{
    static readonly string[] QzQ =
    {
        "灯是怎么灭的",
        "真正的死因是什么",
        "是谁灭的口"
    };
    static readonly string[][] QzOpt =
    {
        new[] { "风浪打灭的", "奥斯自己剪短灯芯", "别人上塔灭的" },
        new[] { "心疾发作", "被灌了药", "从梯上摔的" },
        new[] { "内德", "霍尔曼", "凯拉" }
    };
    static readonly int QzRight = 1;      // 三问正解都是第二个：奥斯自己剪 / 被灌药 / 霍尔曼
    static readonly string[] QzWhy =
    {
        "灯不是被风打灭的：灯芯是齐根剪断的，剪口平得像用尺量的。",
        "他嘴角有白沫、指甲发青，那不是心疾，是被灌了药。",
        "窗栓是从里侧划开的，铁梯上留着往上走的手印——灭口的人上过塔。"
    };
    static readonly string[] QzEv = { "EV_WICK", "EV_PILL", "EV_WINDOW" };
    static readonly string[] QzEvName = { "剪短的灯芯", "空药瓶", "从里头划开的窗栓" };

    bool _quizOpen;
    int _quizQ, _quizSel;
    readonly int[] _quizPick = { -1, -1, -1 };

    void OpenQuiz()
    {
        _quizOpen = true;
        _quizQ = 0;
        _quizSel = -1;
        _quizPick[0] = _quizPick[1] = _quizPick[2] = -1;
        _caseMsg = null;
        Sfx.Play("look", 0.4f);
    }

    static Rectangle QuizRect => new(56, 42, 528, 268);
    static Rectangle QuizOpt(int i) => new(84, 120 + i * 26, 468, 22);

    /// <summary>三问都点过了，判。</summary>
    void JudgeQuiz()
    {
        var missing = new List<string>();
        for (int i = 0; i < QzEv.Length; i++)
            if (!_evidence.Contains(QzEv[i])) missing.Add(QzEvName[i]);

        int wrong = -1;
        for (int i = 0; i < 3; i++) if (_quizPick[i] != QzRight) { wrong = i; break; }

        _quizOpen = false;
        if (wrong >= 0)
        {
            _verdict = 2;
            _caseMsg = $"说不通。第{wrong + 1}问对不上：{QzWhy[wrong]}";
            _caseMsgBad = true;
            Sfx.Play("quiz_bad", 0.8f);
            _showEnding = true;
            return;
        }
        if (missing.Count > 0)
        {
            _verdict = 2;
            _caseMsg = "说得出，证不出。案卷里还缺：" + string.Join("、", missing) + "。";
            _caseMsgBad = true;
            Sfx.Play("wrong", 0.8f);
            _showEnding = true;
            return;
        }
        _verdict = 1;
        _caseMsg = null;
        Sfx.Play("quiz_ok", 0.8f);
        _showEnding = true;
    }

    void UpdateQuiz()
    {
        if (_in.Back) { _quizOpen = false; return; }
        if (_in.MenuUp) _quizSel = (_quizSel + 2) % 3;
        if (_in.MenuDown) _quizSel = (_quizSel + 1) % 3;

        if (TryMouseInternal(out var ip))
            for (int i = 0; i < 3; i++)
                if (QuizOpt(i).Contains((int)ip.X, (int)ip.Y)) _quizSel = i;

        if (!_in.Confirm) return;
        _quizPick[_quizQ] = _quizSel;
        Sfx.Play("look", 0.3f);
        if (_quizQ < 2) { _quizQ++; _quizSel = 0; }
        else JudgeQuiz();
    }

    bool QuizClick(Vector2 ip)
    {
        for (int i = 0; i < 3; i++)
            if (QuizOpt(i).Contains((int)ip.X, (int)ip.Y))
            {
                _quizSel = i;
                _quizPick[_quizQ] = i;
                Sfx.Play("look", 0.3f);
                if (_quizQ < 2) { _quizQ++; _quizSel = 0; }
                else JudgeQuiz();
                return true;
            }
        if (!QuizRect.Contains((int)ip.X, (int)ip.Y)) { _quizOpen = false; return true; }
        return true;
    }

    void DrawQuiz()
    {
        var r = QuizRect;
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(0, 0, 0, 150));
        _sb.Draw(_px, r, new Color(18, 15, 12, 250));
        _sb.Draw(_px, new Rectangle(r.X, r.Y, r.Width, 1), new Color(198, 164, 98, 220));
        _sb.Draw(_px, new Rectangle(r.X, r.Y + r.Height - 1, r.Width, 1), new Color(70, 62, 48, 180));

        PixelFont.Draw(_sb, "交 卷", r.X + 18, r.Y + 12, new Color(238, 220, 180));
        string step = $"{_quizQ + 1}/3";
        PixelFont.Draw(_sb, step, r.X + r.Width - 18 - PixelFont.Measure(step), r.Y + 12, new Color(150, 138, 114));
        _sb.Draw(_px, new Rectangle(r.X + 18, r.Y + 34, r.Width - 36, 1), new Color(110, 100, 84, 150));

        int qy = r.Y + 52;
        PixelFont.Draw(_sb, $"{_quizQ + 1}. {QzQ[_quizQ]}", r.X + 18, qy, new Color(246, 240, 226));

        for (int i = 0; i < 3; i++)
        {
            var row = QuizOpt(i);
            bool sel = i == _quizSel;
            if (sel) { _sb.Draw(_px, row, new Color(62, 53, 31, 220)); _sb.Draw(_px, new Rectangle(row.X, row.Y, 2, row.Height), new Color(200, 166, 100, 235)); }
            PixelFont.Draw(_sb, QzOpt[_quizQ][i], row.X + 10, row.Y + 6,
                sel ? new Color(238, 230, 212) : new Color(196, 188, 170));
        }

        // 上面几问已经答过的，列在选项下面，方便回头改
        int y0 = r.Y + 96 + 3 * 26;
        for (int i = 0; i < _quizQ; i++)
        {
            string past = $"已答 {i + 1}. {QzOpt[i][_quizPick[i]]}";
            PixelFont.Draw(_sb, past, r.X + 18, y0, new Color(132, 124, 108));
            y0 += 15;
        }

        PixelFont.Draw(_sb, "上下 或 W S 选   点一下 选   Esc 先不交", r.X + 18, r.Y + r.Height - 22, new Color(146, 136, 118));
    }
}
