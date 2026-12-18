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

    static readonly string[] KeyEv = { "EV_WICK", "EV_PILL", "EV_WINDOW" };
    static readonly string[] KeyName = { "灯芯", "药瓶", "窗栓" };

    int KeyCount => KeyEv.Count(e => _evidence.Contains(e));
    string KeyMissing()
    {
        var miss = new List<string>();
        for (int i = 0; i < KeyEv.Length; i++) if (!_evidence.Contains(KeyEv[i])) miss.Add(KeyName[i]);
        return miss.Count == 0 ? "" : "缺 " + string.Join(" · ", miss);
    }

    int Stage => !_evidence.Contains("EV_BODY") ? 0 : KeyCount < 3 ? 1 : PressCount < 3 ? 2 : 3;

    static readonly string[] StageName = { "看遗体", "凑三件关键证物", "对质镇上的人", "案卷交卷" };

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
        PixelFont.Draw(_sb, "接 案 · 灰 角 灯", x + 16, y + 10, new Color(238, 220, 180) * a);
        PixelFont.Draw(_sb, "第一夜 · 22:40", x + w - 16 - PixelFont.Measure("第一夜 · 22:40"), y + 10,
            new Color(150, 138, 114) * a);

        string[] rows =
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
        PixelFont.Draw(_sb, "进门先看遗体。值夜室在村口东边，灯塔脚下。", x + 16, ry + 16,
            new Color(196, 178, 146) * a);
        string tip = "空格 接案 · 方向键也能直接走";
        PixelFont.Draw(_sb, tip, x + w - 16 - PixelFont.Measure(tip), y + h - 24,
            new Color(226, 196, 132) * a);
    }

    // ---------------- 目标卡：一行处境 + 三个问题（不再是进度清单） ----------------
    // 三个问题各自绑一件证据，凑到就把结论填上；没凑到就写"还没看出来"。
    static readonly string[] QuizQ =
    {
        "灯为什么灭的？",
        "他为什么没反抗？",
        "人是怎么出的屋？"
    };
    static readonly string[] QuizEv = { "EV_WICK", "EV_PILL", "EV_WINDOW" };
    static readonly string[] QuizA =
    {
        "灯芯是新的——火让人吹了",
        "药瓶空了，他没力气挣",
        "窗栓松着，是翻窗出去的"
    };
    const string QuizNone = "还没看出来";

    string QuizLine(int i) => _evidence.Contains(QuizEv[i]) ? QuizA[i] : QuizNone;

    /// <summary>卡片顶上那行"现在的处境"：具体的一句话，不是 0/3 的计数器。</summary>
    string SituationLine()
    {
        if (!_evidence.Contains("EV_BODY")) return "值班室的门开着";
        if (!_evidence.Contains("EV_WICK")) return "他嘴角一层白沫，椅子被挪过";
        if (!_evidence.Contains("EV_PILL")) return "灯芯是新的，火却灭了";
        if (!_evidence.Contains("EV_WINDOW")) return "药瓶在椅子底下，人却没挣";
        return "三件事对上同一个人";
    }

    /// <summary>任何面板开着，目标卡都得收起（交给自测检查）。</summary>
    bool CardHidden => _showEnding || _showCase || _awake || _briefing
        || _talkNpc != null || _openObj != null || _quizOpen || _paused || _prologue;

    void DrawObjectiveCard()
    {
        if (CardHidden) return;
        int w = 208, x = VW - w - 8, y = 8;
        int h = 24 + 16 + 6 + QuizQ.Length * 26 + 8;
        _sb.Draw(_px, new Rectangle(x, y, w, h), new Color(10, 11, 14, 232));
        _sb.Draw(_px, new Rectangle(x, y, w, 1), new Color(150, 128, 88, 200));
        _sb.Draw(_px, new Rectangle(x, y + h - 1, w, 1), new Color(70, 62, 48, 170));

        PixelFont.Draw(_sb, $"今夜 · 第 {_layer} 层", x + 8, y + 6, new Color(226, 206, 166));
        string t = NightClock;   // v30：卡片上的钟要跟着夜里走，不是钉在 22:40
        PixelFont.Draw(_sb, t, x + w - 8 - PixelFont.Measure(t), y + 6, new Color(150, 138, 114));

        PixelFont.Draw(_sb, SituationLine(), x + 8, y + 22, new Color(238, 226, 200));
        _sb.Draw(_px, new Rectangle(x + 8, y + 38, w - 16, 1), new Color(84, 74, 58, 200));

        for (int i = 0; i < QuizQ.Length; i++)
        {
            int qy = y + 44 + i * 26;
            PixelFont.Draw(_sb, QuizQ[i], x + 8, qy, new Color(206, 196, 176));
            string ans = QuizLine(i);
            bool ok = ans != QuizNone;
            PixelFont.Draw(_sb, ans, x + 16, qy + 12, ok ? new Color(228, 200, 138) : new Color(104, 100, 94));
        }
    }

    /// <summary>指向当前该去的地方；出了屏幕就在边上给箭头。</summary>
    void DrawGuide()
    {
        if (_briefing || _showCase || _showEnding || _awake || _talkNpc != null || _openObj != null) return;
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
        // 字要避开底部那块旁白/按键提示（占 y 250 以下），宁可挪到箭头上方
        int ty = ay + 10;
        if (ty > VH - 108) ty = ay - 24;
        ty = Math.Clamp(ty, 4, VH - 110);
        _sb.Draw(_px, new Rectangle(tx - 3, ty - 2, tw + 6, 15), new Color(0, 0, 0, 150));
        PixelFont.Draw(_sb, label, tx, ty, ac);
    }

    (Vector2 pos, string label)? GuideTarget()
    {
        switch (Stage)
        {
            case 0:
                if (_scene == "room_office")
                    return (new Vector2(9 * T + T / 2f, 8 * T + T), "奥斯 · 遗体");
                if (_scene == "room_engine")
                    return (new Vector2(10 * T + T / 2f, 8 * T + T), "回值班室");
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
            int rad = id is "body" or "chair" ? 19 : 13;      // 大件（遗体、椅子）框大一点，别压在人身上
            foreach (var sxy in new[] { -1, 1 })
                foreach (var sy in new[] { -1, 1 })
                {
                    _sb.Draw(_px, new Rectangle(cx + sxy * rad - (sxy < 0 ? 7 : 0), cy + sy * rad, 7, 1), c);
                    _sb.Draw(_px, new Rectangle(cx + sxy * rad, cy + sy * rad - (sy < 0 ? 7 : 0), 1, 7), c);
                }
            var target = new Vector2(o.pos[0] * T + T / 2f, o.pos[1] * T + T / 2f);
            if (Vector2.Distance(_heroPos, target) > 112f) continue;   // 只在走近时出标签，别糊满场景
            string lbl = id switch { "body" => "遗体", "chair" => "椅子", "watch" => "怀表", "window" => "窗栓", _ => "" };
            int lw2 = PixelFont.Measure(lbl);
            PixelFont.Draw(_sb, lbl, cx - lw2 / 2, cy - rad - 18, new Color(238, 224, 190));
        }
    }

    /// <summary>漂移痕迹：同一处画三份错开的影子，越偏离越说明有人停在这儿。</summary>
    void DriftTutorial()
    {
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

    // ---------------- 梦图：按地图数据实算当前场景，不再是贴一张缩略图 ----------------
    static string ShortScene(string sc) => sc switch
    {
        "village" => "村口",
        "island" => "礁石滩",
        "room_tavern" => "酒馆",
        "room_store" => "杂货铺",
        "room_kayla" => "凯拉家",
        "room_office" => "值班室",
        "room_engine" => "机房",
        _ => sc
    };

    /// <summary>一格地图在梦图上是什么颜色。跟场景里铺的地面同一套字符。</summary>
    static Color MapTileColor(MapData m, int x, int y)
    {
        char c = m.At(x, y);
        if (c == 'D' || c == 'd' || c == 'e') return new Color(226, 186, 108);
        switch (c)
        {
            case '~': return new Color(26, 42, 58);
            case 's': return new Color(86, 78, 56);
            case ',': return new Color(62, 56, 40);
            case '.': return new Color(44, 58, 38);
            case 'k': return new Color(33, 44, 47);
            case 'r': return new Color(58, 60, 64);
            case '=': case 'o': return new Color(96, 76, 48);
            case '#': case '%': case 'w': return new Color(72, 66, 58);
            case '^': case '&': case 'y': return new Color(88, 56, 44);
            case 'T': case 'L': case 'x': return new Color(28, 44, 30);
            case '_': case 'F': return new Color(78, 60, 42);
            case 'X': return new Color(20, 22, 26);
            default: return new Color(52, 52, 44);
        }
    }

    /// <summary>世界坐标 → 梦图上的像素点。绘制和自测共用这一处换算。</summary>
    static Vector2 DreamMapProject(MapData m, Vector2 world, Rectangle box)
    {
        float tx = box.Width / (float)Math.Max(1, m.W);
        float ty = box.Height / (float)Math.Max(1, m.H);
        return new Vector2(box.X + world.X / T * tx, box.Y + world.Y / T * ty);
    }

    /// <summary>梦图上要画的人：一个人一个点，绘制与自测共用这一份。</summary>
    public List<(Vector2 p, string name)> DreamMapNpcPoints(Rectangle box)
    {
        var l = new List<(Vector2, string)>();
        foreach (var n in _npcs)
        {
            var def = Data.Npcs.FirstOrDefault(q => q.id == n.id);
            l.Add((DreamMapProject(_map, n.pos, box), def?.name ?? n.id));
        }
        return l;
    }

    public Vector2 DreamMapHeroPoint(Rectangle box) => DreamMapProject(_map, _heroPos, box);

    void DrawDreamMap()
    {
        if (!_dreamMap) return;
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(0, 0, 0, 196));
        int x = 20, y = 22, w = VW - 40, h = VH - 44;
        _sb.Draw(_px, new Rectangle(x, y, w, h), new Color(16, 20, 27, 250));
        _sb.Draw(_px, new Rectangle(x, y, w, 2), new Color(118, 158, 188));
        PixelFont.Draw(_sb, $"梦 图 · 第 {_layer} 层", x + 12, y + 8, new Color(214, 232, 244));
        string here = SceneTitle();
        PixelFont.Draw(_sb, here, x + w - 12 - PixelFont.Measure(here), y + 8, new Color(160, 186, 204));

        // 左半：当前场景实算缩略图（逐格读地图字符上色），不是一张图片
        var box = new Rectangle(x + 14, y + 34, 288, 196);
        _sb.Draw(_px, new Rectangle(box.X - 2, box.Y - 2, box.Width + 4, box.Height + 4), new Color(46, 56, 68, 220));
        float tw = box.Width / (float)Math.Max(1, _map.W);
        float th = box.Height / (float)Math.Max(1, _map.H);
        for (int gy = 0; gy < _map.H; gy++)
            for (int gx = 0; gx < _map.W; gx++)
            {
                int px0 = box.X + (int)(gx * tw), px1 = box.X + (int)((gx + 1) * tw);
                int py0 = box.Y + (int)(gy * th), py1 = box.Y + (int)((gy + 1) * th);
                int cw = Math.Max(1, px1 - px0), chh = Math.Max(1, py1 - py0);
                _sb.Draw(_px, new Rectangle(px0, py0, cw, chh), MapTileColor(_map, gx, gy));
            }

        // 可进入的门：村口看 _portals，室内看 RoomExit
        var doors = new List<(int gx, int gy, string to)>();
        foreach (var kv in _portals)
        {
            var parts = kv.Key.Split(':');
            if (parts.Length != 3 || parts[0] != _scene) continue;
            doors.Add((int.Parse(parts[1]), int.Parse(parts[2]), kv.Value.scene));
        }
        if (_map.IsRoom && RoomExit.TryGetValue(_scene, out var ex)) doors.Add((-1, -1, ex.scene));
        for (int di = 0; di < doors.Count; di++)
        {
            var (dgx, dgy, _) = doors[di];
            Vector2 dp;
            if (dgx < 0)
                dp = DreamMapProject(_map, new Vector2(_map.W * 0.5f * T, (_map.H - 1) * T), box);   // 室内门在底墙正中
            else dp = DreamMapProject(_map, new Vector2((dgx + 0.5f) * T, (dgy + 0.5f) * T), box);
            _sb.Draw(_px, new Rectangle((int)dp.X - 3, (int)dp.Y - 3, 6, 6), new Color(240, 200, 120));
            _sb.Draw(_px, new Rectangle((int)dp.X - 1, (int)dp.Y - 1, 2, 2), new Color(40, 30, 12));
            // 门只标号，名字放右栏：小图上四个名字挤在一起会糊
            PixelFont.Draw(_sb, (di + 1).ToString(), (int)dp.X - 1, (int)dp.Y - 13, new Color(244, 210, 140));
        }

        // 在场的人：位置点 + 名字，点数就是场景里的人数；名字互相避让，不压成一团
        var placed = new List<Rectangle>();
        foreach (var (p, nm) in DreamMapNpcPoints(box))
        {
            _sb.Draw(_px, new Rectangle((int)p.X - 1, (int)p.Y - 1, 3, 3), new Color(226, 196, 150));
            int nw = PixelFont.Measure(nm);
            int lx = 0, ly = 0;
            var cands = new (int dx, int dy)[] { (4, -4), (4, 6), (-nw - 4, -4), (4, -14), (-nw - 4, 6), (4, 14), (-nw - 4, -14) };
            bool ok = false;
            foreach (var (dx, dy) in cands)
            {
                lx = Math.Clamp((int)p.X + dx, box.X, box.Right - nw);
                ly = Math.Clamp((int)p.Y + dy, box.Y, box.Bottom - 9);
                var rr = new Rectangle(lx, ly, nw, 8);
                if (!placed.Exists(z => z.Intersects(rr))) { placed.Add(rr); ok = true; break; }
            }
            if (!ok) placed.Add(new Rectangle(lx, ly, nw, 8));
            _sb.Draw(_px, new Rectangle(lx - 1, ly, nw + 2, 8), new Color(12, 14, 18, 170));
            PixelFont.Draw(_sb, nm, lx, ly, new Color(220, 204, 172));
        }

        // 你：亮点 + 朝向
        var hp = DreamMapHeroPoint(box);
        _sb.Draw(_px, new Rectangle((int)hp.X - 2, (int)hp.Y - 2, 5, 5), new Color(120, 210, 236));
        _sb.Draw(_px, new Rectangle((int)hp.X - 1, (int)hp.Y - 1, 3, 3), new Color(236, 250, 255));
        var fd = _face.LengthSquared() < 0.01f ? new Vector2(0, 1) : Vector2.Normalize(_face);
        _sb.Draw(_px, new Rectangle((int)(hp.X + fd.X * 5) - 1, (int)(hp.Y + fd.Y * 5) - 1, 3, 3), new Color(150, 226, 246));

        // 右半：这一处有什么、通到哪儿，别处的痕迹在最后
        int rx = box.Right + 16;
        int rw = x + w - 14 - rx;
        int ry = box.Y;
        PixelFont.Draw(_sb, "门", rx, ry, new Color(150, 176, 194));
        ry += 15;
        if (doors.Count == 0) { PixelFont.Draw(_sb, "没有门", rx + 4, ry, new Color(120, 126, 132)); ry += 14; }
        for (int di = 0; di < doors.Count; di++)
        {
            PixelFont.Draw(_sb, $"{di + 1} {ShortScene(doors[di].to)}", rx + 4, ry, new Color(206, 184, 138));
            ry += 14;
        }
        ry += 4;
        PixelFont.Draw(_sb, "在场", rx, ry, new Color(150, 176, 194));
        ry += 15;
        foreach (var n in _npcs)
        {
            var def = Data.Npcs.FirstOrDefault(q => q.id == n.id);
            PixelFont.Draw(_sb, "· " + (def?.name ?? n.id), rx + 4, ry, new Color(198, 190, 172));
            ry += 14;
        }

        ry += 6;
        _sb.Draw(_px, new Rectangle(rx, ry, rw, 1), new Color(76, 92, 108));
        ry += 8;
        PixelFont.Draw(_sb, "别处的痕迹", rx, ry, new Color(150, 176, 194));
        ry += 15;
        foreach (var s in DreamRoute.Spots)
        {
            PixelFont.Draw(_sb, "· " + s.Label, rx + 4, ry, new Color(168, 186, 200));
            ry += 14;
        }

        // 漂移率：右下角一行小字，不占主位
        float hh = 0f;
        foreach (var s in DreamRoute.Spots) hh = MathF.Max(hh, DreamRoute.Heat(s, _driftT, _driftSeed));
        string dv = $"梦里漂移 {hh * 100:0}%";
        PixelFont.Draw(_sb, dv, x + w - 96, y + h - 18, new Color(122, 140, 156));
        string tip = "M 关上";
        PixelFont.Draw(_sb, tip, x + 12, y + h - 18, new Color(150, 178, 196));
    }
}
