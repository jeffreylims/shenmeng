using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;

namespace 深梦物语;

/// <summary>开场接案、目标卡、按键分阶段提示、指向箭头、漂移痕迹与梦图。</summary>
public partial class Game1
{
    bool _briefing;
    float _briefT;
    bool _dreamMap;
    float _driftT;
    int _driftSeed = 1;
    readonly HashSet<string> _visitedScene = new();

    static readonly string[] KeyEv1 = { "EV_WICK", "EV_PILL", "EV_WINDOW" };
    static readonly string[] KeyName1 = { "灯芯", "药瓶", "窗栓" };
    string[] KeyEv => _stage == 2 ? Case2.KeyEv : KeyEv1;
    string[] KeyName => _stage == 2 ? Case2.KeyName : KeyName1;
    string BodyEv => _stage == 2 ? "EV_BODY2" : "EV_BODY";

    int KeyCount => KeyEv.Count(e => _evidence.Contains(e));
    string KeyMissing()
    {
        var miss = new List<string>();
        for (int i = 0; i < KeyEv.Length; i++) if (!_evidence.Contains(KeyEv[i])) miss.Add(KeyName[i]);
        return miss.Count == 0 ? "" : "缺 " + string.Join(" · ", miss);
    }

    int Stage => !_evidence.Contains(BodyEv) ? 0 : KeyCount < 3 ? 1 : PressCount < 4 ? 2 : 3;

    static readonly string[] StageName1 = { "看遗体", "凑三件关键证物", "对质镇上的人", "案卷交卷" };
    static readonly string[] StageName2 = { "看现场", "凑三件关键证物", "对质在场的人", "案卷交卷" };
    string[] StageName => _stage == 2 ? StageName2 : StageName1;

    void StartBriefing()
    {
        _briefing = true;
        _briefT = 0f;
    }

    void UpdateGuidance(double dt)
    {
        _driftT += (float)dt;
        if (_briefing) _briefT += (float)dt;
        if (!_visitedScene.Contains(_scene)) _visitedScene.Add(_scene);
    }

    void DrawBriefing()
    {
        if (!_briefing) return;
        float a = MathF.Min(1f, _briefT * 2f);
        int x = 44, y = 46, w = VW - 88, h = 176;
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(4, 6, 10, (int)(150 * a)));
        _sb.Draw(_px, new Rectangle(x, y, w, h), new Color(22, 20, 16, (int)(245 * a)));
        _sb.Draw(_px, new Rectangle(x, y, w, 2), new Color(198, 162, 96, (int)(235 * a)));
        string bTitle = _stage == 2 ? Case2.Title : "接 案 · 灰 角 灯";
        string bTime = _stage == 2 ? Case2.Time : "第一夜 · 22:40";
        PixelFont.Draw(_sb, bTitle, x + 16, y + 10, new Color(238, 220, 180) * a);
        PixelFont.Draw(_sb, bTime, x + w - 16 - PixelFont.Measure(bTime), y + 10,
            new Color(150, 138, 114) * a);

        string[] rows = _stage == 2 ? Case2.Brief : new[]
        {
            "死者：奥斯，灯塔看守人。地点：灯塔值班室。",
            "镇上的说法：心疾发作，人自己倒下的。",
            "对不上的：船是撞礁沉的，灯塔又是 21:55 就没了火。"
        };
        int ry = y + 40;
        for (int i = 0; i < rows.Length; i++)
        {
            _sb.Draw(_px, new Rectangle(x + 16, ry + 4, 3, 3), new Color(198, 162, 96) * a);
            PixelFont.Draw(_sb, rows[i], x + 28, ry, new Color(234, 226, 208) * a);
            ry += 24;
        }
        _sb.Draw(_px, new Rectangle(x + 16, ry + 6, w - 32, 1), new Color(90, 80, 62, (int)(200 * a)));
        string bTail = _stage == 2 ? Case2.BriefTail : "进门先看遗体。值夜室在村口东边，灯塔脚下。";
        PixelFont.Draw(_sb, bTail, x + 16, ry + 16, new Color(196, 178, 146) * a);
        string tip = "空格 接案 · 方向键也能直接走";
        PixelFont.Draw(_sb, tip, x + w - 16 - PixelFont.Measure(tip), y + h - 24,
            new Color(226, 196, 132) * a);
    }

    void DrawObjectiveCard()
    {
        if (_showEnding || _showCase || _awake || _briefing) return;
        int w = 166, h = 96;
        int x = VW - w - 8, y = 8;
        _sb.Draw(_px, new Rectangle(x, y, w, h), new Color(10, 11, 14, 236));
        _sb.Draw(_px, new Rectangle(x, y, w, 1), new Color(150, 128, 88, 200));
        PixelFont.Draw(_sb, "今夜目标", x + 8, y + 6, new Color(226, 206, 166));

        int st = Stage;
        for (int i = 0; i < 4; i++)
        {
            int ry = y + 24 + i * 17;
            bool cur = i == st;
            var col = cur ? new Color(250, 236, 206) : new Color(128, 124, 112);
            string mark = i < st ? "✓" : cur ? "·" : " ";
            string prog = i == 1 ? $" {KeyCount}/3" : i == 2 ? $" {PressCount}/4" : "";
            PixelFont.DrawOutline(_sb, $"{mark}{StageName[i]}{prog}", x + 8, ry, col, new Color(0, 0, 0, 210));
            if (cur && i == 1)
            {
                string miss = KeyMissing();
                if (miss.Length > 0)
                {
                    int mw = PixelFont.Measure(miss);
                    _sb.Draw(_px, new Rectangle(x + 8, ry + 14, mw + 4, 13), new Color(40, 34, 24, 220));
                    PixelFont.Draw(_sb, miss, x + 10, ry + 15, new Color(226, 172, 120));
                }
            }
        }
    }

    /// <summary>指向当前该去的地方；出了屏幕就在边上给箭头。</summary>
    void DrawGuide()
    {
        if (_briefing || _showCase || _showEnding || _awake || _talkNpc != null) return;
        var t = GuideTarget();
        if (t == null) return;
        var (pos, label) = t.Value;
        var sp = pos - _cam;
        bool onScreen = sp.X > 24 && sp.X < VW - 24 && sp.Y > 30 && sp.Y < VH - 40;
        if (onScreen)
        {
            float pulse = 0.5f + 0.5f * MathF.Sin(_driftT * 3f);
            int r = 13 + (int)(pulse * 4);
            var c = new Color(232, 200, 132, (int)(90 + 70 * pulse));
            _sb.Draw(_px, new Rectangle((int)sp.X - r, (int)sp.Y - r, r * 2, 1), c);
            _sb.Draw(_px, new Rectangle((int)sp.X - r, (int)sp.Y + r, r * 2, 1), c);
            _sb.Draw(_px, new Rectangle((int)sp.X - r, (int)sp.Y - r, 1, r * 2), c);
            _sb.Draw(_px, new Rectangle((int)sp.X + r, (int)sp.Y - r, 1, r * 2), c);
            return;
        }
        // 边缘箭头
        float cx = VW / 2f, cy = VH / 2f;
        var d = new Vector2(sp.X - cx, sp.Y - cy);
        if (d.LengthSquared() < 1f) return;
        d.Normalize();
        int ax = (int)Math.Clamp(sp.X, 22, VW - 22);
        int ay = (int)Math.Clamp(sp.Y, 34, VH - 46);
        ax = (int)(cx + d.X * MathF.Min(MathF.Abs(cx - 22) / MathF.Max(0.01f, MathF.Abs(d.X)), 9999f));
        ay = (int)(cy + d.Y * MathF.Min(MathF.Abs(cy - 40) / MathF.Max(0.01f, MathF.Abs(d.Y)), 9999f));
        ax = Math.Clamp(ax, 22, VW - 22);
        ay = Math.Clamp(ay, 44, VH - 44);
        var ac = new Color(236, 204, 138, 225);
        for (int i = 0; i < 8; i++)
            _sb.Draw(_px, new Rectangle(ax + (int)(d.X * i) - 1, ay + (int)(d.Y * i) - 1, 2, 2), ac);
        int tw = PixelFont.Measure(label);
        int tx = Math.Clamp(ax - tw / 2, 6, VW - tw - 6);
        int ty = ay + (d.Y >= 0 ? 10 : -22);
        _sb.Draw(_px, new Rectangle(tx - 3, ty - 2, tw + 6, 15), new Color(0, 0, 0, 150));
        PixelFont.Draw(_sb, label, tx, ty, ac);
    }

    (Vector2 pos, string label)? GuideTarget()
    {
        if (_stage == 2) return null;
        switch (Stage)
        {
            case 0:
                if (_scene == "room_office")
                    return (new Vector2(9 * T + T / 2f, 8 * T + T), "奥斯 · 遗体");
                if (_scene == "room_engine")
                    return (new Vector2(17 * T + T / 2f, 1 * T + T / 2f), "回值班室");
                if (_map.IsRoom)
                {
                    var ex = RoomExit.TryGetValue(_scene, out var e0) ? e0 : (scene: "village", sx: 42, sy: 21);
                    return (new Vector2(ex.sx * T + T / 2f, ex.sy * T + T / 2f), "出去 · 去值班室");
                }
                return (new Vector2(15 * T + T / 2f, 50 * T), "值班室 · 往里走");
            case 1:
                foreach (var ev in KeyEv)
                {
                    if (_evidence.Contains(ev)) continue;
                    var o = Data.Objects.FirstOrDefault(q => q.ev == ev && q.area == _scene);
                    if (o != null) return (new Vector2(o.pos[0] * T + T / 2f, o.pos[1] * T + T), o.name);
                }
                var any = Data.Objects.FirstOrDefault(q => q.ev == "EV_WICK" && q.area != _scene);
                if (any != null && _scene != any.area)
                {
                    var door = _scene == "village" ? new Vector2(15 * T + T / 2f, 50 * T) : new Vector2(17 * T, 2 * T);
                    return (door, _scene == "village" ? "灯塔值班室" : "回值班室");
                }
                return null;
            case 2:
                var np = _npcs.OrderBy(n => Vector2.Distance(_heroPos, n.pos)).FirstOrDefault();
                if (np.id != null) return (np.pos, Interact.Npcs.TryGetValue(np.id, out var d0) ? d0.Name : "问人");
                return null;
            default:
                return (_heroPos + new Vector2(0, -60), "J 打开案卷");
        }
    }

    /// <summary>值班室进门四反常：不靠能力，先给眼睛。</summary>
    void DrawFirstSight()
    {
        if (_scene != "room_office") return;
        string[] ids = { "body", "chair", "watch", "window" };
        foreach (var id in ids)
        {
            var o = Data.Objects.FirstOrDefault(q => q.id == id);
            if (o == null) continue;
            if (!string.IsNullOrEmpty(o.ev) && _evidence.Contains(o.ev)) continue;
            float px = o.pos[0] * T + T / 2f - _cam.X;
            float py = o.pos[1] * T + T / 2f - _cam.Y;
            float pulse = 0.5f + 0.5f * MathF.Sin(_driftT * 2.6f + o.pos[0]);
            var c = new Color(244, 230, 196, (int)(110 + 90 * pulse));
            int cx = (int)px, cy = (int)py;
            foreach (var sxy in new[] { -1, 1 })
                foreach (var sy in new[] { -1, 1 })
                {
                    _sb.Draw(_px, new Rectangle(cx + sxy * 13 - (sxy < 0 ? 7 : 0), cy + sy * 13, 7, 1), c);
                    _sb.Draw(_px, new Rectangle(cx + sxy * 13, cy + sy * 13 - (sy < 0 ? 7 : 0), 1, 7), c);
                }
            var target = new Vector2(o.pos[0] * T + T / 2f, o.pos[1] * T + T / 2f);
            if (Vector2.Distance(_heroPos, target) > 112f) continue;   // 只在走近时出标签，别糊满场景
            string lbl = id switch { "body" => "遗体", "chair" => "椅子", "watch" => "怀表", "window" => "窗栓", _ => "" };
            int lw2 = PixelFont.Measure(lbl);
            PixelFont.Draw(_sb, lbl, cx - lw2 / 2, cy - 27, new Color(238, 224, 190));
        }
    }

    /// <summary>漂移痕迹：同一处画三份错开的影子，越偏离越说明有人停在这儿。</summary>
    void DriftTutorial()
    {
        if (_stage == 2) return;      // 第二关骨架没有漂移路线
        foreach (var s in DreamRoute.Spots)
        {
            if (s.Scene != _scene) continue;
            float d = Vector2.Distance(_heroPos, new Vector2(s.X * T + T / 2, s.Y * T + T / 2));
            if (d < 90f && !_visitedScene.Contains("drift:" + s.Scene))
            {
                _visitedScene.Add("drift:" + s.Scene);
                _layerToast = "这里的痕迹在挪 —— 会动的地方，是人停过的地方。";
                _layerToastT = 4.5f;
            }
        }
    }

    void DrawDrift()
    {
        DriftTutorial();
        foreach (var s in DreamRoute.Spots)
        {
            if (s.Scene != _scene) continue;
            float heat = DreamRoute.Heat(s, _driftT, _driftSeed);
            int bx = s.X * T + T / 2, by = s.Y * T + T / 2;

            // 位移路径：把过去几帧的落点连成一条淡线，让人看见"它在动"
            int px0 = 0, py0 = 0;
            for (int k = 6; k >= 0; k--)
            {
                var off = DreamRoute.Offset(s, _driftT - k * 0.42f, _driftSeed, _layer);
                int cx = (int)(bx + off.X - _cam.X);
                int cy = (int)(by + off.Y - _cam.Y);
                int a = (int)(14 + 46 * (1f - k / 6f) * (0.4f + heat * 0.6f));
                if (k < 6 && (k % 2 == 0))
                    Line(px0, py0, cx, cy, 1, new Color(136, 168, 190, a));
                px0 = cx; py0 = cy;
            }

            var main = DreamRoute.Offset(s, _driftT, _driftSeed, _layer);
            int mx = (int)(bx + main.X - _cam.X);
            int my = (int)(by + main.Y - _cam.Y);

            // 三份错开的"地面切片"：看得见它在动
            for (int k = 2; k >= 0; k--)
            {
                var off = DreamRoute.Offset(s, _driftT - k * 0.34f, _driftSeed, _layer);
                int cx = (int)(bx + off.X - _cam.X);
                int cy = (int)(by + off.Y - _cam.Y);
                int a = (int)((k == 0 ? 70 : 34) * (0.4f + heat * 0.6f));
                _sb.Draw(_px, new Rectangle(cx - 14, cy - 6, 28, 15), new Color(196, 188, 168, a));
                _sb.Draw(_px, new Rectangle(cx - 14, cy - 6, 28, 1),
                    new Color(232, 224, 200, (int)((k == 0 ? 120 : 60) * (0.4f + heat * 0.6f))));
                _sb.Draw(_px, new Rectangle(cx - 14, cy + 8, 28, 1), new Color(30, 34, 34, a + 30));
                if (k > 0)
                {
                    _sb.Draw(_px, new Rectangle(cx - 13, cy - 5, 1, 13), new Color(180, 174, 156, a));
                    _sb.Draw(_px, new Rectangle(cx + 13, cy - 5, 1, 13), new Color(180, 174, 156, a));
                }
            }

            // 重心：两道脚印，深的那副站了很久
            int aa = (int)(110 + 70 * heat);
            _sb.Draw(_px, new Rectangle(mx - 6, my + 6, 5, 2), new Color(120, 150, 172, aa));
            _sb.Draw(_px, new Rectangle(mx + 3, my + 9, 5, 2), new Color(120, 150, 172, Math.Min(255, aa)));
        }
    }

    void DrawDreamMap()
    {
        if (!_dreamMap) return;
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(0, 0, 0, 190));
        int x = 60, y = 30, w = VW - 120, h = VH - 62;
        _sb.Draw(_px, new Rectangle(x, y, w, h), new Color(18, 22, 30, 248));
        _sb.Draw(_px, new Rectangle(x, y, w, 2), new Color(120, 160, 190));
        PixelFont.Draw(_sb, $"梦 图 · 第 {_layer} 层", x + 14, y + 10, new Color(214, 232, 244));
        PixelFont.Draw(_sb, "会动的地方，是有人停过的地方", x + 14, y + 32, new Color(150, 176, 194));

        int ry = y + 56;
        foreach (var s in DreamRoute.Spots)
        {
            float heat = DreamRoute.Heat(s, _driftT, _driftSeed);
            var thumb = Px.Get(Px.MapThumb, s.Scene);
            var box = new Rectangle(x + 14, ry, 64, 48);
            if (thumb != null)
            {
                _sb.Draw(_px, new Rectangle(box.X - 1, box.Y - 1, box.Width + 2, box.Height + 2), new Color(58, 70, 84, 220));
                _sb.Draw(thumb, box, Color.White);
            }
            else
            {
                _sb.Draw(_px, box, new Color(30, 38, 46));
            }
            PixelFont.Draw(_sb, s.Label, x + 88, ry + 6, new Color(206, 222, 236));
            PixelFont.Draw(_sb, $"漂移 {heat * 100:0}%", x + 88, ry + 24, new Color(140, 170, 192));
            int barw = 96;
            _sb.Draw(_px, new Rectangle(x + w - 96, ry + 40, barw, 4), new Color(46, 56, 68));
            _sb.Draw(_px, new Rectangle(x + w - 96, ry + 40, (int)(barw * heat), 4), new Color(150, 196, 226));
            ry += 54;
        }
        ry += 6;
        _sb.Draw(_px, new Rectangle(x + 14, ry, w - 28, 1), new Color(80, 100, 116));
        PixelFont.Draw(_sb, $"已入案 {_evidence.Count} 件 · 已标记 {_clueMark.Count} 条 · 已对质 {PressCount}/4",
            x + 14, ry + 8, new Color(186, 204, 220));
        var lines = PixelFont.Wrap("漂得越厉害，那个人在这儿站得越久。层数越深，漂移越轻，看得越清。", w - 28);
        for (int i = 0; i < lines.Count; i++)
            PixelFont.Draw(_sb, lines[i], x + 14, ry + 28 + i * 16, new Color(140, 166, 184));
        string tip = "M 关上";
        PixelFont.Draw(_sb, tip, x + w - 14 - PixelFont.Measure(tip), y + h - 20, new Color(150, 178, 196));
    }
}
