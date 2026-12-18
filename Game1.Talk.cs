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

    static readonly int TalkW = 592;

    /// <summary>面板高度按内容算：说的话几行 + 话题几行（八条，手上正好有他要的东西时再加一行“递给他”）。</summary>
    int TalkH
    {
        get
        {
            int say = _talkNpc == null ? 0 : PixelFont.Wrap(_talkNpc.say, TalkTextW).Count;
            int rows = _talkNpc == null ? 0 : Math.Min(9, (_talkNpc.topics?.Count ?? 0) + (CanGive(_talkNpc) ? 1 : 0));
            // 底部留两行：上面一行是操作提示，下面一行只说"这一条为什么问不出口"
            return 26 + say * 15 + 10 + Math.Max(1, rows) * 17 + 41;
        }
    }
    static int TalkX => 24;
    int TalkY => 306 - TalkH;
    static int TalkTextW => TalkW - 156 - 14;

    Rectangle TalkRect => new(TalkX, TalkY, TalkW, TalkH);

    /// <summary>当前可见的话题行（最多四行）及其屏幕矩形，绘制与点击都从这里取。</summary>
    /// <summary>手上正拿着他想要的那件东西、还没递出去。</summary>
    bool CanGive(NpcDef n) => n != null && !string.IsNullOrEmpty(n.want)
        && _items.Contains(n.want) && !_given.Contains(n.id);

    List<(int idx, Rectangle r)> TalkRows()
    {
        var rows = new List<(int, Rectangle)>();
        if (_talkNpc == null) return rows;
        var ts = _talkNpc.topics ?? new List<Topic>();
        int total = ts.Count + (CanGive(_talkNpc) ? 1 : 0);
        if (total == 0) return rows;
        int say = PixelFont.Wrap(_talkNpc.say, TalkTextW).Count;
        int cy = TalkY + 26 + say * 15 + 12;
        const int slots = 9;          // 八条话题 + 可能多一行“递给他”，一屏看完
        int from = Math.Clamp(_talkSel - 3, 0, Math.Max(0, total - slots));
        for (int s = 0; s < slots && from + s < total; s++)
        {
            rows.Add((from + s, new Rectangle(TalkX + 152, cy - 3, TalkW - 166, 16)));
            cy += 17;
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
        _cam = new Vector2(_cam.X, _cam.Y - 76f);
    }

    /// <summary>把手上的东西递过去：从包里扣掉，他收下，私事这时才开。</summary>
    bool TalkGive()
    {
        var n = _talkNpc;
        if (!CanGive(n)) return false;
        _items.Remove(n.want);
        _given.Add(n.id);
        _talkText = string.IsNullOrEmpty(n.accept) ? "他收下了，没多说什么。" : n.accept;
        Sfx.Play("give", 0.6f);
        return true;
    }

    /// <summary>问这一条。缺证据就问不动，给一声闷响当反馈。</summary>
    bool TalkAsk(int idx, bool sfx = true)
    {
        var ts = _talkNpc?.topics;
        if (ts == null || ts.Count == 0) return false;
        if (idx >= ts.Count) return TalkGive();      // 多出来那一行就是"递给他"
        var t = ts[Math.Clamp(idx, 0, ts.Count - 1)];
        if (!TopicReady(t)) { Sfx.Play("wrong", 0.5f); return false; }

        string key = _talkNpc.id + "|" + t.label;   // 用 id 不用名字：改了名字也不至于断掉
        bool again = _spoken.Contains(key);

        if (t.k == "case" && !HasContra(t))
        {
            // 三态之一：手上什么都没有 → 回避；只有一件 → 狡辩，问过两遍就反咬
            if (!HasNeed(t))
                _talkText = string.IsNullOrEmpty(t.avoid) ? "那晚我睡下了。别的记不清。" : t.avoid;
            else
                _talkText = again
                    ? "你倒说说，那晚你自己在哪儿？拿一件东西就想把我钉住？"
                    : "那是两回事。你手上那点东西，串不到一块儿去。";
            _spoken.Add(key);
            Sfx.Play("wrong", 0.45f);
            return true;
        }

        if (t.k == "chat")
        {
            // 闲谈：每次都换一句，说不完也不消耗
            var idle = _talkNpc.idle;
            _talkText = idle != null && idle.Count > 0
                ? idle[Random.Shared.Next(idle.Count)]
                : t.text;
        }
        else if (again && !string.IsNullOrEmpty(t.text2))
            _talkText = t.text2;          // 松口之后再说，就不是原来那套了
        else
            _talkText = t.text;

        _spoken.Add(key);
        if (t.k == "case") _pressed.Add(key);   // 松口：永久记账
        Sfx.Play("look", 0.35f);

        // 老存档/老数据的对质计数还认那两个 key
        if (t.k == "press" || t.k == "press2")
            if (!_confronted.Contains(key)) _confronted.Add(key);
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

        // 行数要算上“递给他”那一行，否则键盘永远选不到它
        int total = ts.Count + (CanGive(_talkNpc) ? 1 : 0);
        if (_in.MenuUp) _talkSel = (_talkSel + total - 1) % Math.Max(1, total);
        if (_in.MenuDown) _talkSel = (_talkSel + 1) % Math.Max(1, total);

        // 滚轮也翻话题：手放在鼠标上就不用回键盘
        int wheel = Mouse.GetState().ScrollWheelValue;
        if (wheel != _wheelPrev && total > 1)
        {
            int step = wheel > _wheelPrev ? -1 : 1;
            _talkSel = (_talkSel + total + step) % total;
            _wheelPrev = wheel;
        }

        // 鼠标悬停就给高亮，点哪儿问哪儿；出图时不让默认鼠标位置抢走光标
        _talkHover = -1;
        if (_shotPath == null && TryMouseInternal(out var ip))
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
