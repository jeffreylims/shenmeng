using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;

namespace 深梦物语;

/// <summary>
/// 能打开的东西：柜子、抽屉、工具箱、木箱、搁浅的舢板。翻开来一件件看，能拿的直接进手。
/// 潮汐：礁石滩每 20 分钟一轮，退潮才看得见水线底下那三件。
/// </summary>
public partial class Game1
{
    ObjDef _openObj;              // 正在翻的容器
    int _openSel;
    string _openText;             // 翻开之后那一段
    int _openRows;                // 供点击命中用
    readonly HashSet<string> _taken = new();   // 已经从柜子里拿走的东西（容器 id|条目名）

    /// <summary>现在是不是退潮。20 分钟一轮：前 10 分钟退，后 10 分钟涨。</summary>
    public bool TideLow => (((NightMinute - NightStart) / 10) % 2) == 1;   // 记录为准：22:40 涨 / 22:50 退 / 23:00 涨
    bool _tideWasLow;
    /// <summary>潮位翻一次就响一声，人在礁石滩才听得见。</summary>
    void WatchTide()
    {
        bool low = TideLow;
        if (low == _tideWasLow) return;
        _tideWasLow = low;
        if (_scene == "island") Sfx.Play("tide", 0.5f);
    }

    bool OpensTo(ObjDef o) => o != null && o.open != null && o.open.Count > 0;

    void OpenContainer(ObjDef o)
    {
        _openObj = o;
        _openSel = 0;
        _openText = null;
        _talkNpc = null;
        _bubbleText = null;
        _bubbleName = null;
        _cam = new Vector2(_cam.X, _cam.Y + 76f);
        Sfx.Play("page", 0.5f);
    }

    void CloseContainer()
    {
        if (_openObj == null) return;
        _openObj = null;
        _openText = null;
        _cam = new Vector2(_cam.X, _cam.Y - 76f);
    }

    static Rectangle OpenRect => new(36, 96, 500, 214);   // 让开右上角的目标卡
    static Rectangle OpenRow(int i) => new(52, 150 + i * 20, 468, 18);

    List<(int idx, Rectangle r)> OpenRows()
    {
        var rows = new List<(int, Rectangle)>();
        if (_openObj?.open == null) return rows;
        int from = Math.Clamp(_openSel - 2, 0, Math.Max(0, _openObj.open.Count - 4));
        for (int s = 0; s < 4 && from + s < _openObj.open.Count; s++)
            rows.Add((from + s, OpenRow(s)));
        return rows;
    }

    bool TakenKey(ObjDef o, int i) => _taken.Contains(o.id + "|" + i);

    void OpenChoose(int i)
    {
        var o = _openObj;
        if (o?.open == null || i < 0 || i >= o.open.Count) return;
        var h = o.open[i];
        _openSel = i;
        _openText = h.text;
        if (!string.IsNullOrEmpty(h.item) && !TakenKey(o, i))
        {
            _taken.Add(o.id + "|" + i);
            if (_items.Add(h.item))
                ShowToast("拿到：" + h.name + "　（可以递给某个人）");
        }
    }

    void UpdateOpen(float dt)
    {
        var o = _openObj;
        if (o?.open == null) { CloseContainer(); return; }
        int n = o.open.Count;

        if (_openText != null)
        {
            if (_in.Confirm || _in.Back) { _openText = null; return; }
            // 点一下也行
            if (TryMouseInternal(out _)) _openText = null;
            return;
        }
        if (_in.Back) { CloseContainer(); return; }
        if (_in.MenuUp) _openSel = (_openSel + n - 1) % n;
        if (_in.MenuDown) _openSel = (_openSel + 1) % n;
        if (_in.Confirm) { OpenChoose(_openSel); return; }

        if (TryMouseInternal(out var ip))
            foreach (var (idx, r) in OpenRows())
                if (r.Contains((int)ip.X, (int)ip.Y)) { _openSel = idx; break; }
    }

    bool OpenClick(Vector2 ip)
    {
        if (_openText != null) { _openText = null; return true; }
        foreach (var (idx, r) in OpenRows())
            if (r.Contains((int)ip.X, (int)ip.Y)) { OpenChoose(idx); return true; }
        if (!OpenRect.Contains((int)ip.X, (int)ip.Y)) { CloseContainer(); return true; }
        return true;
    }

    void DrawOpen()
    {
        var o = _openObj;
        if (o?.open == null) return;
        var r = OpenRect;
        _sb.Draw(_px, r, new Color(12, 11, 9, 246));
        _sb.Draw(_px, new Rectangle(r.X, r.Y, r.Width, 1), new Color(198, 164, 98, 210));
        _sb.Draw(_px, new Rectangle(r.X, r.Y + r.Height - 1, r.Width, 1), new Color(70, 62, 48, 170));

        PixelFont.Draw(_sb, o.name, r.X + 16, r.Y + 10, new Color(236, 214, 160));
        int done = 0;
        for (int i = 0; i < o.open.Count; i++) if (TakenKey(o, i)) done++;
        string cnt = $"{done}/{o.open.Count}";
        PixelFont.Draw(_sb, cnt, r.X + r.Width - 16 - PixelFont.Measure(cnt), r.Y + 10, new Color(140, 128, 108));
        _sb.Draw(_px, new Rectangle(r.X + 16, r.Y + 30, r.Width - 32, 1), new Color(110, 100, 84, 150));

        if (_openText != null)
        {
            int by = r.Y + 40;
            foreach (var l in PixelFont.Wrap(_openText, r.Width - 40))
            {
                PixelFont.Draw(_sb, l, r.X + 18, by, new Color(246, 240, 226));
                by += 15;
            }
            PixelFont.Draw(_sb, "点一下 或 空格 返回", r.X + r.Width - 152, r.Y + r.Height - 20, new Color(146, 136, 118));
            return;
        }

        foreach (var (i, row) in OpenRows())
        {
            bool sel = i == _openSel;
            bool got = TakenKey(o, i);
            if (sel) { _sb.Draw(_px, row, new Color(62, 53, 31, 214)); _sb.Draw(_px, new Rectangle(row.X, row.Y, 2, row.Height), new Color(200, 166, 100, 235)); }
            var col = got ? new Color(120, 112, 100) : sel ? new Color(238, 230, 212) : new Color(198, 190, 174);
            PixelFont.Draw(_sb, o.open[i].name, row.X + 8, row.Y + 4, col);
            if (got) PixelFont.Draw(_sb, "已经拿了", row.X + row.Width - 12 - PixelFont.Measure("已经拿了"), row.Y + 4, new Color(126, 106, 90));
            else if (!string.IsNullOrEmpty(o.open[i].item))
                PixelFont.Draw(_sb, "能拿走", row.X + row.Width - 12 - PixelFont.Measure("能拿走"), row.Y + 4, new Color(190, 160, 96));
        }
        PixelFont.Draw(_sb, "上下 或 W S 选   点一下 翻   Esc 关回去", r.X + 18, r.Y + r.Height - 20, new Color(146, 136, 118));
    }
}
