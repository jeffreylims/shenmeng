using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;

namespace 深梦物语;

/// <summary>点击走位 + 焦点：桌面版点地面就走过去，点人点物件等于查看；窗口失焦时冻结输入并提示。</summary>
public partial class Game1
{
    MouseState _prevMouse;
    bool _clickedThisFrame;
    Vector2? _moveTo;
    bool _clickWantsInteract;


    readonly Dictionary<Microsoft.Xna.Framework.Graphics.Texture2D, Color[]> _sheetPix = new();
    readonly Dictionary<(string, int, int), int> _footRow = new();

    /// <summary>实测这一帧最下面一像素不透明行，贴图按它落地，不按 32 框落地。</summary>
    int FootRow(Microsoft.Xna.Framework.Graphics.Texture2D tex, string id, int row, int col)
    {
        var key = (id, row, col);
        if (_footRow.TryGetValue(key, out var v)) return v;
        if (!_sheetPix.TryGetValue(tex, out var px))
        {
            px = new Color[tex.Width * tex.Height];
            tex.GetData(px);
            _sheetPix[tex] = px;
        }
        const int F = 32;              // 帧表现在是 128×128、单帧 32（1:1 像素）
        int foot = F - 1;
        bool found = false;
        for (int y = F - 1; y >= 0 && !found; y--)
            for (int x = 0; x < F; x++)
            {
                var c = px[(row * F + y) * tex.Width + col * F + x];
                if (c.A > 10) { foot = y; found = true; break; }
            }
        _footRow[key] = foot;
        return foot;
    }

    bool PanelsOpen => _paused || _prologue || InputFrame.PanelBlocks(_briefing, _cutKey != null, _showCase, _dreamMap,
        _talkNpc != null, _showEnding, _awake);

    /// <summary>鼠标当前落在内部 640×360 的哪儿；窗口外、拿不到鼠标就返回 false。</summary>
    bool TryMouseInternal(out Vector2 ip)
    {
        ip = Vector2.Zero;
        MouseState ms;
        try { ms = Mouse.GetState(); } catch { return false; }
        var pp = GraphicsDevice.PresentationParameters;
        ip = InputFrame.ScreenToInternal(new Vector2(ms.X, ms.Y), pp.BackBufferWidth, pp.BackBufferHeight);
        return ip.X >= 0 && ip.Y >= 0 && ip.X <= Px.VW && ip.Y <= Px.VH;
    }

    void HandleClick()
    {
#if __ANDROID__
        return;
#endif
        _clickedThisFrame = false;
        MouseState ms;
        try { ms = Mouse.GetState(); } catch { return; }
        bool press = ms.LeftButton == ButtonState.Pressed && _prevMouse.LeftButton == ButtonState.Released;
        _prevMouse = ms;
        if (!press) return;
        if (!IsActive) return;                 // 第一次点击只是把窗口点活
        _clickedThisFrame = true;
        if (_prologue) return;                  // 序章只认"翻页"，别顺手给角色设走路目标
        var pp = GraphicsDevice.PresentationParameters;
        var ip = InputFrame.ScreenToInternal(new Vector2(ms.X, ms.Y), pp.BackBufferWidth, pp.BackBufferHeight);
        if (ip.X < 0 || ip.Y < 0 || ip.X > Px.VW || ip.Y > Px.VH) return;

        // 面板优先吃点击：暂停、对话都能直接点，不会穿透成"走过去"
        if (_paused) { PauseClick(ip); return; }
        if (_talkNpc != null) { TalkClick(ip); return; }
        if (_showCase || _dreamMap || _briefing || _cutKey != null || _showEnding || _awake) return;

        var world = ip + _cam;
        foreach (var (id, pos) in _npcs)
        {
            if (Vector2.Distance(world, pos) < 30f)
            {
                _moveTo = pos; _clickWantsInteract = true; return;
            }
        }
        foreach (var o in Data.Objects)
        {
            if (o.pos == null || o.pos.Length < 2) continue;
            var wp = new Vector2(o.pos[0] * T + T * 0.5f, o.pos[1] * T + T * 0.9f);
            if (Vector2.Distance(world, wp) < 26f)
            {
                _moveTo = wp; _clickWantsInteract = true; return;
            }
        }
        if (!Blocked(world)) { _moveTo = world; _clickWantsInteract = false; }
    }

    /// <summary>朝点击点走；到点后若是点人/点物就等价于按一次查看。</summary>
    Vector2 ClickMove()
    {
        if (!_moveTo.HasValue) return Vector2.Zero;
        var d = _moveTo!.Value - _heroPos;
        float len = d.Length();
        if (len < 10f)
        {
            _moveTo = null;
            if (_clickWantsInteract) { _clickWantsInteract = false; TryInteract(); }
            return Vector2.Zero;
        }
        return d / len;
    }

    void DrawFocusHint()
    {
        // 只是提示，不冻结：画面照常，键盘其实还能走
        string a = "点一下窗口继续";
        const int w = 168, h = 34;
        int x = (Px.VW - w) / 2, y = 64;
        _sb.Draw(_px, new Rectangle(x, y, w, h), new Color(10, 12, 16, 210));
        _sb.Draw(_px, new Rectangle(x, y, w, 1), new Color(150, 128, 88, 190));
        PixelFont.Draw(_sb, a, x + (w - PixelFont.Measure(a)) / 2, y + 10, new Color(240, 228, 198));
    }
}
