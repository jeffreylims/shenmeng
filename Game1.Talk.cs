using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;

namespace 深梦物语;

/// <summary>
/// 对话与暂停：所有面板都能用鼠标点。行位置由 TalkRows() 一处算出，绘制和点击共用，
/// 不会出现"看得见点不到"。Esc 只关面板，绝不再直接退出程序。
/// </summary>
public partial class Game1
{
    int _talkHover = -1;
    bool _paused;
    int _pauseSel;
    int _pauseHover = -1;
    int _wheelPrev;

    static readonly int TalkW = 592, TalkH = 176;
    static int TalkX => 24;
    static int TalkY => 306 - TalkH;
    static int TalkTextW => TalkW - 156 - 14;

    Rectangle TalkRect => new(TalkX, TalkY, TalkW, TalkH);

    /// <summary>当前可见的话题行（最多四行）及其屏幕矩形，绘制与点击都从这里取。</summary>
    List<(int idx, Rectangle r)> TalkRows()
    {
        var rows = new List<(int, Rectangle)>();
        if (_talkNpc == null) return rows;
        var ts = _talkNpc.topics ?? new List<Topic>();
        if (ts.Count == 0) return rows;
        int say = PixelFont.Wrap(_talkNpc.say, TalkTextW).Count;
        int cy = TalkY + 26 + say * 15 + 13;
        const int slots = 4;
        int from = Math.Clamp(_talkSel - 1, 0, Math.Max(0, ts.Count - slots));
        for (int s = 0; s < slots && from + s < ts.Count; s++)
        {
            rows.Add((from + s, new Rectangle(TalkX + 152, cy - 3, TalkW - 166, 18)));
            cy += 19;
        }
        return rows;
    }

    int TalkRowAt(Vector2 ip)
    {
        foreach (var (idx, r) in TalkRows())
            if (r.Contains((int)ip.X, (int)ip.Y)) return idx;
        return -1;
    }

    void CloseTalk()
    {
        if (_talkNpc == null) return;
        _talkNpc = null;
        _talkText = null;
        _talkHover = -1;
        _cam = new Vector2(_cam.X, MathF.Round(_cam.Y - 76f));
    }

    /// <summary>问这一条。缺证据就问不动，给一声闷响当反馈。</summary>
    bool TalkAsk(int idx)
    {
        var ts = _talkNpc?.topics;
        if (ts == null || ts.Count == 0) return false;
        var t = ts[Math.Clamp(idx, 0, ts.Count - 1)];
        if (!TopicReady(t)) { Sfx.Play("wrong", 0.5f); return false; }
        _talkText = t.text;
        Sfx.Play("look", 0.35f);
        if (t.k == "press" || t.k == "press2")
        {
            string key = _talkNpc.name + "|" + t.label;
            if (!_confronted.Contains(key)) _confronted.Add(key);
        }
        return true;
    }

    /// <summary>对话里的一帧输入：键盘、滚轮、鼠标都认。</summary>
    void UpdateTalk(float dt)
    {
        var ts = _talkNpc?.topics ?? new List<Topic>();

        if (_talkText != null)
        {
            if (_in.Confirm || _in.Back) { _talkText = null; Sfx.Play("look", 0.2f); }
            return;
        }
        if (_in.Back) { CloseTalk(); return; }

        if (_in.MenuUp) _talkSel = (_talkSel + ts.Count - 1) % Math.Max(1, ts.Count);
        if (_in.MenuDown) _talkSel = (_talkSel + 1) % Math.Max(1, ts.Count);

        // 滚轮也翻话题：手放在鼠标上就不用回键盘
        int wheel = Mouse.GetState().ScrollWheelValue;
        if (wheel != _wheelPrev && ts.Count > 1)
        {
            int step = wheel > _wheelPrev ? -1 : 1;
            _talkSel = (_talkSel + ts.Count + step) % ts.Count;
            _wheelPrev = wheel;
        }

        // 鼠标悬停就给高亮，点哪儿问哪儿
        _talkHover = -1;
        if (TryMouseInternal(out var ip))
        {
            int hover = TalkRowAt(ip);
            if (hover >= 0) { _talkSel = hover; _talkHover = hover; }
        }

        if (_in.Confirm && ts.Count > 0) TalkAsk(_talkSel);
    }

    /// <summary>鼠标左键：点行=问，点正文=收起正文，点面板外=走开。</summary>
    bool TalkClick(Vector2 ip)
    {
        if (_talkText != null) { _talkText = null; return true; }
        int idx = TalkRowAt(ip);
        if (idx >= 0) { _talkSel = idx; TalkAsk(idx); return true; }
        if (!TalkRect.Contains((int)ip.X, (int)ip.Y)) { CloseTalk(); return true; }
        return true;
    }

    // ---------------- 暂停（Esc 只到这儿，不再退出程序） ----------------

    static readonly string[] PauseItems = { "继续游戏", "存档并退出", "退出（不存档）" };
    static Rectangle PauseRect => new(196, 106, 248, 150);
    static Rectangle PauseRow(int i) => new(212, 152 + i * 26, 216, 22);

    void OpenPause()
    {
        _paused = true;
        _pauseSel = 0;
        _pauseHover = -1;
        _moveTo = null;
        Sfx.Play("look", 0.3f);
    }

    void PauseChoose(int idx)
    {
        switch (idx)
        {
            case 1: SaveGame(); Exit(); break;
            case 2: Exit(); break;
            default: _paused = false; break;
        }
    }

    void UpdatePause()
    {
        int n = PauseItems.Length;
        if (_in.MenuUp) _pauseSel = (_pauseSel + n - 1) % n;
        if (_in.MenuDown) _pauseSel = (_pauseSel + 1) % n;
        if (_in.Back) { _paused = false; return; }
        // 暂停里鼠标只做高亮，不改选中：避免指针恰好停在"退出"上被回车带走
        _pauseHover = -1;
        if (TryMouseInternal(out var ip))
        {
            for (int i = 0; i < n; i++)
                if (PauseRow(i).Contains((int)ip.X, (int)ip.Y)) _pauseHover = i;
        }
        if (_in.Confirm) PauseChoose(_pauseSel);
    }

    bool PauseClick(Vector2 ip)
    {
        for (int i = 0; i < PauseItems.Length; i++)
            if (PauseRow(i).Contains((int)ip.X, (int)ip.Y)) { _pauseSel = i; PauseChoose(i); return true; }
        if (!PauseRect.Contains((int)ip.X, (int)ip.Y)) _paused = false;
        return true;
    }

    void DrawPause()
    {
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(6, 6, 8, 170));
        var r = PauseRect;
        _sb.Draw(_px, r, new Color(16, 14, 12, 246));
        _sb.Draw(_px, new Rectangle(r.X, r.Y, r.Width, 1), new Color(198, 164, 98, 200));
        _sb.Draw(_px, new Rectangle(r.X, r.Y + r.Height - 1, r.Width, 1), new Color(90, 80, 62, 200));
        PixelFont.Draw(_sb, "暂停", r.X + 16, r.Y + 14, new Color(236, 214, 160));
        for (int i = 0; i < PauseItems.Length; i++)
        {
            var row = PauseRow(i);
            bool sel = i == _pauseSel;
            if (!sel && i == _pauseHover)
                _sb.Draw(_px, row, new Color(36, 32, 24, 150));
            if (sel)
            {
                _sb.Draw(_px, row, new Color(62, 53, 31, 214));
                _sb.Draw(_px, new Rectangle(row.X, row.Y, 2, row.Height), new Color(200, 166, 100, 235));
            }
            PixelFont.Draw(_sb, PauseItems[i], row.X + 10, row.Y + 5,
                sel ? new Color(238, 230, 212) : new Color(150, 142, 126));
        }
        PixelFont.Draw(_sb, "上下 选   点一下也行   Esc 继续", r.X + 16, r.Y + r.Height - 22,
            new Color(140, 130, 112));
    }
}
