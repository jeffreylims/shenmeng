using System;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;
using Microsoft.Xna.Framework.Input.Touch;

namespace 深梦物语;

/// <summary>键盘 / 手柄 / 触屏三路输入汇到同一组动作，Update 里只认动作不认设备。</summary>
public enum Act
{
    Confirm, Back, MenuUp, MenuDown,
    AbilityBack, AbilityRes, AbilityScan, AbilityGhost,
    Case, DreamMap, Save, Load, Ambient
}

public struct InputFrame
{
    public Vector2 Move;
    public bool Confirm, Back, MenuUp, MenuDown;
    public bool AbBack, AbRes, AbScan, AbGhost;
    public bool Case, Map, Save, Load, Ambient;
    public bool Any => Confirm || Back || MenuUp || MenuDown || AbBack || AbRes || AbScan || AbGhost || Case || Map;

    // 触屏虚拟键（内部 640×360 坐标）
    public static readonly Rectangle[] Dpad =
    {
        new(60, 262, 46, 46),   // up
        new(60, 336, 46, 46),   // down
        new(16, 300, 46, 46),   // left
        new(104, 300, 46, 46),  // right
    };
    public static readonly Rectangle BtnA = new(516, 250, 46, 46);
    public static readonly Rectangle BtnB = new(570, 254, 42, 42);
    public static readonly Rectangle BtnCase = new(470, 210, 46, 30);
    public static readonly Rectangle BtnMap = new(470, 178, 46, 26);
    public static readonly Rectangle BtnSave = new(470, 146, 46, 26);
    public static readonly Rectangle[] AbilityBtns =
    {
        new(584, 128, 48, 22), new(584, 154, 48, 22),
        new(584, 180, 48, 22), new(584, 206, 48, 22),
    };

    public static readonly (Act act, string label)[] TouchHints =
    {
        (Act.Confirm, "A 查看"),
        (Act.Back, "B 走开"),
        (Act.Case, "案卷"),
    };


    /// <summary>后缓冲像素 → 内部 640×360：整数缩放 + 居中黑边。</summary>
    public static Vector2 ScreenToInternal(Vector2 screen, int bbW, int bbH)
    {
        int sc = Math.Max(1, Math.Min(bbW / 640, bbH / 360));
        float dxo = (bbW - 640 * sc) / 2f, dyo = (bbH - 360 * sc) / 2f;
        return new Vector2((screen.X - dxo) / sc, (screen.Y - dyo) / sc);
    }

    /// <summary>面板开没开会拦住走路：自测里直接拿它验状态机。</summary>
    public static bool PanelBlocks(bool briefing, bool cut, bool caseOpen, bool map, bool talk, bool ending, bool awake)
        => briefing || cut || caseOpen || map || talk || ending || awake;

    public static InputFrame Read(KeyboardState kb, KeyboardState prev, GamePadState gp, GamePadState gpp,
        TouchCollection touch, bool touchMode, bool menuMode)
    {
        var f = new InputFrame();
        bool Down(Keys k) => kb.IsKeyDown(k);
        bool Hit(Keys k) => kb.IsKeyDown(k) && !prev.IsKeyDown(k);
        bool PadHit(Buttons b) => gp.IsButtonDown(b) && !gpp.IsButtonDown(b);

        // ---- 键盘 ----
        var mv = Vector2.Zero;
        if (Down(Keys.W) || Down(Keys.Up)) mv.Y -= 1;
        if (Down(Keys.S) || Down(Keys.Down)) mv.Y += 1;
        if (Down(Keys.A) || Down(Keys.Left)) mv.X -= 1;
        if (Down(Keys.D) || Down(Keys.Right)) mv.X += 1;
        f.Move = mv;

        f.Confirm = Hit(Keys.Space) || Hit(Keys.Enter);
        f.Back = Hit(Keys.Escape);
        f.MenuUp = Hit(Keys.Up) || Hit(Keys.W);
        f.MenuDown = Hit(Keys.Down) || Hit(Keys.S);
        f.AbBack = Hit(Keys.R);
        f.AbRes = Hit(Keys.C);
        f.AbScan = Hit(Keys.Q);
        f.AbGhost = Hit(Keys.G);
        f.Case = Hit(Keys.J);
        f.Map = Hit(Keys.M);
        f.Save = Hit(Keys.F5);
        f.Load = Hit(Keys.F9);
        f.Ambient = Hit(Keys.N);

        // ---- 手柄 ----
        var stick = gp.ThumbSticks.Left;
        if (stick.Length() > 0.22f)
        {
            var v = new Vector2(stick.X, -stick.Y);
            f.Move = new Vector2(v.X, v.Y);
        }
        if (gp.DPad.Up == ButtonState.Pressed) f.MenuUp = true;
        if (gp.DPad.Down == ButtonState.Pressed) f.MenuDown = true;
        if (gp.DPad.Left == ButtonState.Pressed) f.Move.X -= 1;
        if (gp.DPad.Right == ButtonState.Pressed) f.Move.X += 1;

        f.Confirm |= PadHit(Buttons.A) || PadHit(Buttons.Start);
        f.Back |= PadHit(Buttons.B);
        f.AbBack |= PadHit(Buttons.LeftShoulder);
        f.AbScan |= PadHit(Buttons.RightShoulder);
        f.AbRes |= gp.Triggers.Left > 0.35f && gpp.Triggers.Left <= 0.35f;
        f.AbGhost |= gp.Triggers.Right > 0.35f && gpp.Triggers.Right <= 0.35f;
        f.Case |= PadHit(Buttons.X);
        f.Map |= PadHit(Buttons.Y);
        f.Ambient |= PadHit(Buttons.Back);
        f.Save |= PadHit(Buttons.LeftStick);
        f.Load |= PadHit(Buttons.RightStick);

        // ---- 触屏 ----
        if (touchMode)
        {
            var tmove = Vector2.Zero;
            bool hitA = false, hitB = false, hitCase = false;
            bool[] hitAb = new bool[4];
            bool hitMap = false, hitSave = false;
            foreach (var t in touch)
            {
                if (t.State != TouchLocationState.Pressed && t.State != TouchLocationState.Moved) continue;
                if (Dpad[0].Contains(t.Position)) tmove.Y -= 1;
                if (Dpad[1].Contains(t.Position)) tmove.Y += 1;
                if (Dpad[2].Contains(t.Position)) tmove.X -= 1;
                if (Dpad[3].Contains(t.Position)) tmove.X += 1;
                if (BtnA.Contains(t.Position)) hitA = true;
                if (BtnB.Contains(t.Position)) hitB = true;
                if (BtnCase.Contains(t.Position)) hitCase = true;
                if (BtnMap.Contains(t.Position)) hitMap = true;
                if (BtnSave.Contains(t.Position)) hitSave = true;
                for (int i = 0; i < AbilityBtns.Length; i++)
                    if (AbilityBtns[i].Contains(t.Position)) hitAb[i] = true;
            }
            if (tmove != Vector2.Zero) f.Move = tmove;
            if (hitA) f.Confirm = true;
            if (hitB) f.Back = true;
            if (hitCase) f.Case = true;
            if (hitMap) f.Map = true;
            if (hitSave) f.Save = true;
            f.AbBack |= hitAb[0]; f.AbRes |= hitAb[1]; f.AbScan |= hitAb[2]; f.AbGhost |= hitAb[3];
        }

        leftStickMenu(ref f, menuMode);
        return f;
    }

    static void leftStickMenu(ref InputFrame f, bool menuMode)
    {
        // 菜单里摇杆/方向键也走同一套上下选择
        if (!menuMode) return;
        if (f.Move.Y < -0.2f) f.MenuUp = true;
        if (f.Move.Y > 0.2f) f.MenuDown = true;
    }
}
