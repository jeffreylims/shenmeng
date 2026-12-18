using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Input;
using Microsoft.Xna.Framework.Input.Touch;

namespace 深梦物语;

public partial class Game1 : Game
{
    public const int VW = Px.VW, VH = Px.VH, T = Px.T;

    readonly GraphicsDeviceManager _g;
    SpriteBatch _sb;
    RenderTarget2D _rt;
    Texture2D _px;

    MapData _map;
    Vector2 _heroPos;
    Vector2 _face = new(0, 1);
    bool _walking;
    double _anim, _tt;
    Vector2 _cam;

    readonly List<(string id, Vector2 pos)> _npcs = new();
    string _bubbleName = null, _bubbleText = null;
    readonly HashSet<string> _metNpc = new();
    bool _firstTalk;
    readonly List<string> _clues = new();
    bool _showCase;
    int _caseSel;
    static readonly string[] Suspects = { "霍尔曼", "科尔", "内德", "贝蒂", "凯拉", "汤姆" };
    // 时间轴是七件事的发生顺序，不是"谁在哪"。空串＝不用证据。
    static readonly string[] TlNeed = { "", "EV_WICK", "EV_WATCH", "EV_LADDER", "EV_WINDOW", "EV_HAIR", "" };
    const string TlTopic0 = "cole|酒账上那两笔";   // 第一段靠问过老科尔那句话解锁
    bool TlOpen(int idx)
    {
        if (idx < 0 || idx >= TlNeed.Length) return false;
        if (idx == 6) return true;                    // 你到场：本就在场
        if (idx == 0) return _spoken.Contains(TlTopic0);
        return _evidence.Contains(TlNeed[idx]);
    }

    /// <summary>把 "21:20 ……" 取成分钟数。</summary>
    static int TlMin(string s) =>
        int.TryParse(s.AsSpan(0, 2), out var h) && int.TryParse(s.AsSpan(3, 2), out var m) ? h * 60 + m : -1;

    /// <summary>这一段放在第 pos 格，跟前后已证实的段比先后。同刻并列任意顺序都算对。</summary>
    bool TlSlotOk(int pos)
    {
        int idx = _tlOrder[pos];
        if (!TlOpen(idx) || idx >= Interact.Timeline.Count) return true;
        int t = TlMin(Interact.Timeline[idx]);
        if (t < 0) return true;
        for (int k = 0; k < _tlOrder.Length; k++)
        {
            if (k == pos) continue;
            int j = _tlOrder[k];
            if (!TlOpen(j) || j >= Interact.Timeline.Count) continue;
            int u = TlMin(Interact.Timeline[j]);
            if (u < 0) continue;
            if (k < pos && u > t) return false;      // 前头排了个更晚的
            if (k > pos && u < t) return false;      // 后头排了个更早的
        }
        return true;
    }

    /// <summary>排错时说清是哪种错：还没证实的段夹在里头，或者先后反了。</summary>
    string TlFault()
    {
        for (int i = 0; i < _tlOrder.Length; i++)
            if (!TlOpen(_tlOrder[i])) return "这里对不上。这一段还不到时候。";
        for (int i = 0; i < _tlOrder.Length; i++)
            if (!TlSlotOk(i)) return "这里对不上。先后反了。";
        return null;
    }
    readonly int[] _susState = new int[6];   // 0 存疑 1 有嫌疑 2 已排除
    int _clueSel, _caseFocus;               // 0 线索栏 1 人栏
    bool _linking;
    readonly Dictionary<string, string> _clueOwner = new();
    string _caseMsg;
    bool _caseMsgBad;
    static readonly int[] TlDefault = { 2, 5, 0, 4, 6, 1, 3 };
    int[] _tlOrder = { 2, 5, 0, 4, 6, 1, 3 };
    int _tlSel;
    readonly HashSet<string> _confronted = new();
    int _press;
    int PressCount => _pressed.Count(k => Data.Npcs.Any(n => k.StartsWith(n.id + "|")));
    int _verdict;   // 0 未交 1 对 2 错
    NpcDef _talkNpc;
    int _talkSel;
    string _talkText;
    readonly HashSet<string> _evidence = new();
    readonly List<string> _clueEv = new();
    readonly List<(Vector2 pos, float r, bool warm)> _lights = new();   // 平行：每条线索对应 ev
    bool _showEnding;
    KeyboardState _prevKb;
    GamePadState _prevGp;
    InputFrame _in;
    bool _touchMode;
    float _stepAcc;
    float _walkDist;
    float _idleT;
    bool _focusHint;

    readonly string _startScene;
    string _scene;
    readonly Dictionary<string, (string scene, int sx, int sy)> _portals = new();
    readonly Dictionary<string, Vector2> _npcHome = new();
    readonly Dictionary<string, float> _npcDist = new();
    readonly string _shotPath;
    readonly int _shotFrames;
    double _narrT = 6.0;
    bool _narrOff;
    int _frame;

    bool _demoTalk, _demoCase, _doSave;
    string _demoConfront;
    string _demoEnding;
    readonly string _demoAbility;
    readonly int _demoStable;
    readonly bool _selftest;
    readonly bool _caseEmpty;
    readonly bool _demoBrief, _demoMap, _demoCycle, _demoChoice;
    readonly string _demoOutcome, _demoCut;
    readonly bool _demoRecord;
    string _at;
    readonly bool _demoLook;
    readonly string _demoGive, _demoAsk;
    readonly bool _demoPause;
    readonly int _demoPro;
    Vector2 _walkDir = Vector2.Zero;
    public Game1(string shotPath = null, int shotFrames = 0, string startScene = "village", bool demoTalk = false,
        bool demoCase = false, string at = null, string walk = null, bool noNarr = false, bool doSave = false, string demoConfront = null, string demoEnding = null,
        string demoAbility = null, int demoStable = -1, bool selftest = false, bool caseEmpty = false, bool demoBrief = false, bool demoMap = false, bool demoCycle = false, bool demoChoice = false, string demoOutcome = null, string demoCut = null, bool demoRecord = false, bool demoTouch = false, bool demoLook = false, bool demoPause = false, int demoPro = 0, string demoGive = null, string demoAsk = null, float demoClock = -1f, string demoEv = null, bool demoQuiz = false, int demoPick = -1, string demoTl = null, bool demoCase7 = false)
    {
        _demoLook = demoLook;
        _demoGive = demoGive;
        _demoAsk = demoAsk;
        if (demoClock >= 0f) _nightT = demoClock;
        if (demoEv != null) foreach (var e in demoEv.Split(',')) if (e.Length > 0) _evidence.Add(e);
        if (demoQuiz) OpenQuiz();
        if (demoCase7)
        {
            // 出图用：塞满七条反常，验证案卷第七行和时间轴标题不叠
            _showCase = true; _caseFocus = 0; _clueSel = 6;
            foreach (var c in new[]
            {
                "椅子｜椅腿压痕偏了两指", "怀表｜停在 21:40，表扣是解开的", "窗栓｜内侧新划痕",
                "灯芯｜齐根剪断", "药瓶｜空的，残留发苦", "铁梯｜第七级踏板发亮", "酒账｜多出一笔烈的"
            }) _clues.Add(c);
        }
        if (demoTl != null)
        {
            SeedFakeClue();
            _showCase = true; _caseFocus = 2; _caseSel = 0; _tlSel = 0;
            _tlOrder = demoTl == "bad" ? new[] { 0, 1, 3, 2, 4, 5, 6 } : new[] { 0, 1, 2, 3, 4, 5, 6 };
            foreach (var e in new[] { "EV_WICK", "EV_WATCH", "EV_LADDER", "EV_WINDOW", "EV_HAIR" }) _evidence.Add(e);
            _spoken.Add(TlTopic0);
        }
        if (demoPick >= 0) { OpenQuiz(); _quizPick[0] = 1; _quizQ = 1; _quizSel = 1; }
        _demoPause = demoPause;
        _demoPro = demoPro;
        _demoBrief = demoBrief;
        _demoMap = demoMap;
        _demoCycle = demoCycle;
        _demoChoice = demoChoice;
        _demoOutcome = demoOutcome;
        _demoCut = demoCut;
        _demoRecord = demoRecord;
        _touchMode = demoTouch;
        _caseEmpty = caseEmpty;
        _demoAbility = demoAbility;
        _demoStable = demoStable;
        _selftest = selftest;
        _startScene = startScene;
        _demoTalk = demoTalk;
        _demoCase = demoCase;
        _at = at;
        _narrOff = noNarr;
        _doSave = doSave;
        _demoConfront = demoConfront;
        _demoEnding = demoEnding;
        _walkDir = walk switch
        {
            "up" => new Vector2(0, -1), "down" => new Vector2(0, 1),
            "left" => new Vector2(-1, 0), "right" => new Vector2(1, 0), _ => Vector2.Zero
        };
        _shotPath = shotPath;
        _shotFrames = shotFrames;
        _g = new GraphicsDeviceManager(this)
        {
            PreferredBackBufferWidth = 1280,
            PreferredBackBufferHeight = 720,
            SynchronizeWithVerticalRetrace = false
        };
        Content.RootDirectory = "Content";
        IsMouseVisible = true;
        Window.Title = "Shenmeng - Gray Horn Lantern";
    }

    protected override void Initialize()
    {
        Window.AllowUserResizing = false;
        base.Initialize();
    }

    string RootDir()
    {
        var d = AppContext.BaseDirectory;
        for (int i = 0; i < 6 && d != null; i++)
        {
            if (Directory.Exists(Path.Combine(d, "assets/px2/tiles"))) return d;
            d = Path.GetDirectoryName(d.TrimEnd(Path.DirectorySeparatorChar));
        }
        return Environment.CurrentDirectory;
    }

    protected override void LoadContent()
    {
        _sb = new SpriteBatch(GraphicsDevice);
        PixelFont.Load(GraphicsDevice, RootDir());
        _rt = new RenderTarget2D(GraphicsDevice, VW, VH, false, SurfaceFormat.Color, DepthFormat.None);
        _px = new Texture2D(GraphicsDevice, 1, 1);
        _px.SetData(new[] { Color.White });
        InitAbilityFx(GraphicsDevice);

        var root = RootDir();
        Px.Load(GraphicsDevice, root);
        Sfx.Load(root);
        _touchMode |= TouchPanel.GetCapabilities().IsConnected;
        LoadCuts();

        Data.Load(Path.Combine(root, "assets/data.json"));
        Props.Load(Path.Combine(root, "assets/props.json"));
        Interact.Load(root);
        BuildPortals();
        _scene = _startScene;
        _map = MapData.Load(Path.Combine(root, "assets/maps", _scene + ".txt"), _scene);
        _heroPos = _map.IsRoom
            ? new Vector2(9 * T + T * 0.5f, 10 * T + T * 0.5f)
            : new Vector2((27 + 15) * T + T * 0.5f, (22 - 1) * T + T * 0.5f);
        BuildNpcs();
        BuildLights();
        if (_at != null)
        {
            var xy = _at.Split(',');
            _heroPos = new Vector2(int.Parse(xy[0]) * T + T * 0.5f, int.Parse(xy[1]) * T + T * 0.5f + 8);
        }
        _tint = _scene == "island" ? new Color(172, 178, 196)
            : _map.IsRoom ? new Color(216, 220, 226) : Night;
        if (_scene == "island") _shore = Shore.Build(GraphicsDevice, _map);
        if (_scene == "village") _villageGround = VillageGround.Build(GraphicsDevice, _map);
        _cam = CamTarget();
        if (_demoLook) TryInteract();
        if (_demoPause) OpenPause();
        if (_shotPath == null && !_doSave && !_selftest)
        {
            if (!LoadGame())
            {
                SeedFakeClue();
                PlayPrologue();
            }
        }
        if (_selftest) SeedFakeClue();
        if (_doSave) SaveGame();
        if (_demoConfront != null)
        {
            _clues.Clear();
            _clues.Add(_demoConfront + "｜看过的反常");
            _clueOwner[_demoConfront] = "霍尔曼";
            TryInteract();
        }
        if (_demoEnding != null)
        {
            _verdict = _demoEnding == "ok" ? 1 : 2;
            _press = 4;
            _showEnding = true;
        }
        if (_selftest)
        {
            int fails = Selftest();
            Exit();
            Environment.Exit(fails == 0 ? 0 : 1);
            return;
        }
        if (_demoStable >= 0) Dream.Stable = Math.Clamp(_demoStable, 0, 100);
        if (_demoAbility != null)
        {
            var ab = _demoAbility switch
            {
                "back" => Ability.Back, "echo" => Ability.Echo,
                "ghost" => Ability.Ghost, _ => Ability.Scan
            };
            TryAbility(ab);
            if (_demoStable >= 0) Dream.Stable = Math.Clamp(_demoStable, 0, 100);
            _awake = false;
            _fxT = 1.1f;
        }
        if (_demoTalk) TryInteract();
        if (_demoBrief) { SeedFakeClue(); StartBriefing(); _briefT = 1.2f; }
        if (_demoGive != null) { _items.Add(_demoGive); ShowToast("捡到：" + _demoGive); }
        if (_demoAsk != null)
        {
            var parts = _demoAsk.Split('|');
            if (parts.Length == 2)
            {
                OpenTalk(parts[0]);
                var tp = _talkNpc?.topics;
                int idx = tp == null ? -1 : tp.FindIndex(t => t.label == parts[1]);
                if (parts[1] == "give") TalkGive();
                else if (parts[1].StartsWith("@") && int.TryParse(parts[1][1..], out var srow)) _talkSel = srow;  // 出图用：只把光标停在某一行
                else if (idx >= 0 && idx < tp.Count) TalkAsk(idx, false);
            }
        }
        if (_demoMap) _dreamMap = true;
        if (_demoCut == "prologue")
        {
            PlayPrologue();
            _proPage = Math.Clamp(_demoPro, 0, ProPages.Length - 1);
            _proT = 99f;
        }
        else if (_demoCut != null) { PlayCut(_demoCut); _cutT = 0.9f; }
        if (_demoRecord) { SeedFakeClue(); _showCase = true; _caseFocus = 3; _choice = _startScene == "nofold" ? -1 : 0; }
        if (_demoChoice || _demoOutcome != null)
        {
            _verdict = 1; _showEnding = true; _showCase = false;
            if (_demoOutcome != null) { _choice = _demoOutcome == "hide" ? 1 : 0; _choiceOpen = false; }
            else { _choiceOpen = true; _choiceSel = 0; }
        }
        if (_demoCycle)
        {
            SeedFakeClue();
            foreach (var e in new[] { "EV_BODY", "EV_WICK", "EV_WINDOW", "EV_CHAIR", "EV_BOAT", "EV_PHOTO" }) _evidence.Add(e);
            _clues.Add("椅子｜椅腿压痕偏了两指");
            _clues.Add("怀表｜停在 21:40，表扣是解开的");
            _clues.Add("船骨｜断口是新的，木茬还白");
            _clueMark[FakeClue] = 1;
            NextLayer("醒了，但案子还在");
            _showCase = true; _caseFocus = 0;
        }
        if (_caseEmpty)
        {
            _showCase = true;
            _caseFocus = 2;
        }
        if (_demoCase)
        {
            _clues.Clear();
            SeedFakeClue();
            _clues.Add("椅子｜椅腿压痕偏了两指");
            _clues.Add("怀表｜停在 21:40，表扣解开");
            _clues.Add("窗栓｜内侧新划痕");
            _clues.Add("灯芯｜新的，剪口很齐");
            foreach (var e in new[] { "EV_CHAIR", "EV_WATCH", "EV_WINDOW", "EV_WICK", "EV_PHOTO", "EV_OIL", "EV_COAT" }) _evidence.Add(e);
            _clueMark[FakeClue] = 1;
            _clueMark["窗栓"] = 2;
            _susState[3] = 2;
            _caseSel = 0;
            _clueOwner["椅子"] = "霍尔曼";
            _caseMsg = "窗栓 挂不上 内德：内德整夜都在机房看表，窗是从里侧划的。";
            _caseMsgBad = true;
            _caseFocus = 2;
            _tlSel = 1;
            _showCase = true;
        }
        Console.WriteLine($"root={root} tiles={Px.Tiles.Count} chars={Px.Chars.Count} map={_map.W}x{_map.H} hero={_heroPos} cam={_cam}");
    }

    void BuildPortals()
    {
        _portals.Clear();
        // 村口三栋房的门 → 各室内
        _portals["village:36:20"] = ("room_tavern", 10, 8);
        _portals["village:48:20"] = ("room_store", 10, 8);
        _portals["village:60:20"] = ("room_kayla", 10, 8);
        _portals["village:15:50"] = ("room_office", 10, 8);
    }

    static readonly Dictionary<string, (string scene, int sx, int sy)> RoomExit = new()
    {
        ["room_tavern"] = ("village", 36, 22),
        ["room_store"] = ("village", 48, 22),
        ["room_kayla"] = ("village", 60, 22),
        ["room_office"] = ("village", 15, 51),
        ["room_engine"] = ("room_office", 10, 8),
        ["room_lamp"] = ("room_engine", 16, 7)
    };

    void BuildNpcs()
    {
        _npcs.Clear();
        _npcHome.Clear();
        void Add(string id, float x, float y)
        {
            _npcs.Add((id, new Vector2(x, y)));
            _npcHome[id] = new Vector2(x, y);
        }
        // 只有村口有这六个人；礁石滩和室内不再复制他们（同一个人不跨场景出现）
        if (_scene == "village")
        {
            Add("holman", 43 * T + 16, 25 * T + 30);   // 广场中央，盯着来往的人
            Add("cole", 36 * T + 16, 22 * T + 30);     // 酒馆门口
            Add("betty", 48 * T + 16, 22 * T + 30);    // 杂货铺门口
            Add("kayla", 60 * T + 16, 22 * T + 30);    // 自家门口
            Add("tom", 25 * T + 16, 53 * T + 30);      // 栈桥，等船
            Add("ned", 15 * T + 16, 47 * T + 30);      // 灯塔栈桥口
        }
        // v29：酒馆里不再放科尔 —— 同一个人不能在两个场景同时出现。
        // 店里换成米拉（替科尔看店），她有自己的人和话题，写进 data.json。
        else if (_scene == "room_tavern") Add("mira", 11 * T + 16, 6 * T + 30);
        // 内德只留村口栈桥那一处：值班室、机房里不再让他同时出现。
    }

    Texture2D _shore;
    Texture2D _villageGround;

    void EnterScene(string name, int sx, int sy)
    {
        _scene = name;
        _shore?.Dispose();
        _shore = null;
        _map = MapData.Load(Path.Combine(RootDir(), "assets/maps", name + ".txt"), name);
        _heroPos = new Vector2(sx * T + T * 0.5f, sy * T + T * 0.5f);
        _tint = name == "island" ? new Color(172, 178, 196) : _map.IsRoom ? new Color(216, 220, 226) : Night;
        _bubbleName = null;
        _bubbleText = null;
        _showCase = false;
        _narrT = 6.0;
        Sfx.SetAmbient(name switch
        {
            "room_tavern" => "fire_loop",
            "room_office" or "room_engine" or "room_lamp" => "wind_loop",
            _ => "ambient_waves"
        });
        if (name == "island") _shore = Shore.Build(GraphicsDevice, _map);
        BuildNpcs();
        BuildLights();
        _cam = CamTarget();
    }

    /// <summary>
    /// 相机跟一步。这里不取整：亚像素先攒足，最后画的时候才 Floor 一次。
    /// 以前 Lerp 之后又 Round，小于 1px 的位移每帧被抹掉，看着就是"帧数不高"。
    /// </summary>
    public static Vector2 CamStep(Vector2 cam, Vector2 target, float dt)
        => cam + (target - cam) * Math.Min(1f, dt * 12f);

    Vector2 CamTarget()
    {
        // 相机是视口左上角：以人为中心，再往上留一点，看到头顶的房子
        var want = new Vector2(_heroPos.X - VW * 0.5f, _heroPos.Y - VH * 0.5f - (_map.IsRoom ? 132f : 26f));
        var w = _map.W * T;
        var h = _map.H * T;
        // 室内背墙往上多砌了两格，相机要能卷上去看
        float up = _map.IsRoom ? RoomWallUp * T : 0f;
        return new Vector2(
            Math.Clamp(want.X, 0f, MathF.Max(0f, w - VW)),
            Math.Clamp(want.Y, -up, MathF.Max(-up, h - VH)));
    }

    protected override void Update(GameTime gt)
    {
        double dt = gt.ElapsedGameTime.TotalSeconds;
        _tt += dt;
        UpdateReveal((float)dt);
        _anim += dt;
        if (_narrT > 0) _narrT -= dt;

        var kb = Keyboard.GetState();
        var gp = GamePad.GetState(PlayerIndex.One);
        _in = InputFrame.Read(kb, _prevKb, gp, _prevGp, TouchPanel.GetState(), _touchMode, _showCase || _dreamMap);
        HandleClick();
        // v29：不再用 IsActive 一刀切冻结。键盘/鼠标/触屏/手柄只要有一点动静就算在场。
        // 只有「连着 1.5 秒完全没有输入，这时候又按着方向键」才提示点一下窗口 —— 那多半是焦点丢了。
        bool anyInput = _in.Any || _in.Move != Vector2.Zero || _clickedThisFrame
            || kb.GetPressedKeys().Length > 0
            || gp.ThumbSticks.Left != Vector2.Zero || gp.ThumbSticks.Right != Vector2.Zero
            || gp.IsButtonDown(Buttons.A) || gp.IsButtonDown(Buttons.B) || gp.IsButtonDown(Buttons.Start);
        _idleT = anyInput ? 0f : _idleT + (float)dt;
        _nightT += (float)dt;
        WatchTide();
        if (_itemT > 0f) _itemT -= (float)dt;
        _focusHint = !NoFocus && _idleT > 1.5f && _in.Move != Vector2.Zero;

        if (_prologue)
        {
            UpdatePrologue((float)dt);
            _prevKb = kb; _prevGp = gp;
            base.Update(gt);
            return;
        }

        bool pressedSpace = _in.Confirm;
        bool pressedJ = _in.Case;
        bool pressedF5 = _in.Save;
        bool pressedF9 = _in.Load;
        if (_in.Ambient) Sfx.ToggleAmbient();
        if (pressedF5) SaveGame();
        if (pressedF9) LoadGame();
        bool prsR = _in.AbBack;
        bool prsC = _in.AbRes;
        bool prsQ = _in.AbScan;
        bool prsG = _in.AbGhost;
        bool prsM = _in.Map;
        UpdateDream(dt);
        UpdateGuidance(dt);
        UpdateLayerToast(dt);
        bool pressedEnter = kb.IsKeyDown(Keys.Enter) && !_prevKb.IsKeyDown(Keys.Enter);
        if (UpdateCut(dt, pressedSpace, pressedEnter))
        {
            _prevKb = kb;
            _prevGp = gp;
            base.Update(gt);
            return;
        }
        if (_briefing)
        {
            if (pressedSpace || pressedEnter || prsM)
            {
                _briefing = false;
                _prevKb = kb;
                base.Update(gt);
                return;
            }
            if (_in.Move == Vector2.Zero)
            {
                _prevKb = kb;
                base.Update(gt);
                return;
            }
            // 方向键第一下先关面板，同一帧接着往下走，开局不会“按了没反应”
            _briefing = false;
        }
        if (prsM) _dreamMap = !_dreamMap;
        if (_dreamMap)
        {
            if (pressedSpace || pressedEnter) _dreamMap = false;
            _prevKb = kb;
            base.Update(gt);
            return;
        }
        _prevKb = kb;
        if (_narrT > 0 && _in.Move != Vector2.Zero) _narrT = 0;

        if (pressedJ) { _showCase = !_showCase; _bubbleText = null; }

        if (_awake)
        {
            if (pressedEnter || pressedSpace) NextLayer("醒了，但案子还在");
            base.Update(gt);
            return;
        }

        if (_showEnding)
        {
            if (_verdict == 1 && _choiceOpen)
            {
                bool up = kb.IsKeyDown(Keys.Up) && !_prevKb.IsKeyDown(Keys.Up);
                bool down = kb.IsKeyDown(Keys.Down) && !_prevKb.IsKeyDown(Keys.Down);
                if (up || down) _choiceSel = down ? 1 : 0;
                if (pressedEnter || pressedSpace) { _choice = _choiceSel; _choiceOpen = false; Sfx.Play("choice", 0.8f); SaveGame(); }
            }
            else if (_verdict == 1 && _choice < 0)
            {
                if (pressedEnter || pressedSpace) PlayCut("pier", "choice");
            }
            else if (pressedEnter || pressedSpace) { _showEnding = false; _showCase = false; }
            base.Update(gt);
            return;
        }
        if (_showCase && pressedEnter)
        {
            if (PressCount >= 3) OpenQuiz();          // 交卷：三问三选一
            else
            {
                _caseMsg = $"还得再问松 {3 - PressCount} 个人。松口满 3 条才能交卷。";
                _caseMsgBad = true;
            }
        }

        if (_showCase)
        {
            bool up = kb.IsKeyDown(Keys.Up) && !_prevKb.IsKeyDown(Keys.Up);
            bool dn = kb.IsKeyDown(Keys.Down) && !_prevKb.IsKeyDown(Keys.Down);
            bool lf = kb.IsKeyDown(Keys.Left) && !_prevKb.IsKeyDown(Keys.Left);
            bool rt = kb.IsKeyDown(Keys.Right) && !_prevKb.IsKeyDown(Keys.Right);
            bool tab = kb.IsKeyDown(Keys.Tab) && !_prevKb.IsKeyDown(Keys.Tab);
            bool linkC = kb.IsKeyDown(Keys.L) && !_prevKb.IsKeyDown(Keys.L);
            if (tab) _caseFocus = (_caseFocus + 1) % 4;

            if (_caseFocus == 0)
            {
                if (up) _clueSel = Math.Max(0, _clueSel - 1);
                if (dn) _clueSel = Math.Min(Math.Max(0, _clues.Count - 1), _clueSel + 1);
                if (linkC && _clues.Count > 0) { _linking = true; _caseFocus = 1; _caseMsg = "把这条挂到谁身上？上下选人，空格确认"; _caseMsgBad = false; }
                if (!_linking && _clues.Count > 0)
                {
                    if (lf) CycleClueMark(-1);
                    if (rt) CycleClueMark(1);
                }
            }
            else if (_caseFocus == 2)
            {
                int n = Interact.Timeline.Count;
                if (n == 0) { }
                else if (up)
                {
                    for (int k = _tlSel - 1; k >= 0; k--) if (TlOpen(_tlOrder[k])) { _tlSel = k; break; }
                }
                else if (dn)
                {
                    for (int k = _tlSel + 1; k < n; k++) if (TlOpen(_tlOrder[k])) { _tlSel = k; break; }
                }
                else if (lf && _tlSel > 0 && TlOpen(_tlOrder[_tlSel]) && TlOpen(_tlOrder[_tlSel - 1]))
                { (_tlOrder[_tlSel - 1], _tlOrder[_tlSel]) = (_tlOrder[_tlSel], _tlOrder[_tlSel - 1]); _tlSel--; }
                else if (rt && _tlSel < n - 1 && TlOpen(_tlOrder[_tlSel]) && TlOpen(_tlOrder[_tlSel + 1]))
                { (_tlOrder[_tlSel + 1], _tlOrder[_tlSel]) = (_tlOrder[_tlSel], _tlOrder[_tlSel + 1]); _tlSel++; }
            }
            else
            {
                if (up) _caseSel = (_caseSel + Suspects.Length - 1) % Suspects.Length;
                if (dn) _caseSel = (_caseSel + 1) % Suspects.Length;
                if (!_linking)
                {
                    if (lf) _susState[_caseSel] = (_susState[_caseSel] + 2) % 3;
                    if (rt) _susState[_caseSel] = (_susState[_caseSel] + 1) % 3;
                }
                else if (kb.IsKeyDown(Keys.Space) && !_prevKb.IsKeyDown(Keys.Space))
                {
                    TryLink();
                }
            }
            if (kb.IsKeyDown(Keys.Escape) && !_prevKb.IsKeyDown(Keys.Escape))
            {
                if (_linking) { _linking = false; _caseFocus = 0; _caseMsg = null; }
                else _showCase = false;
            }
        }
        if (_showCase)
        {
            _moveTo = null; _walking = false;
            base.Update(gt);
            return;
        }
        if (_talkNpc != null)
        {
            UpdateTalk((float)dt);
            _prevKb = kb;
            base.Update(gt);
            return;
        }
        if (_quizOpen)
        {
            _moveTo = null; _walking = false;
            UpdateQuiz();
            _prevKb = kb;
            base.Update(gt);
            return;
        }
        if (_openObj != null)
        {
            _moveTo = null; _walking = false;
            UpdateOpen((float)dt);
            _prevKb = kb;
            base.Update(gt);
            return;
        }

        // 暂停：Esc 只到这一层，再按一次才回去
        if (_paused) { UpdatePause(); _prevKb = kb; base.Update(gt); return; }
        // 过场、结局、苏醒页里 Esc 不抢戏，只在正常游玩时开暂停
        if (_in.Back && !_showEnding && _cutKey == null && !_awake)
        { OpenPause(); _prevKb = kb; base.Update(gt); return; }

        if (!_showCase)
        {
            if (prsR) TryAbility(Ability.Back);
            else if (prsC) TryAbility(Ability.Echo);
            else if (prsQ) TryAbility(Ability.Scan);
            else if (prsG) TryAbility(Ability.Ghost);
        }

        if (pressedSpace)
        {
            if (_bubbleText != null) _bubbleText = null;
            else if (!_showCase) TryInteract();
        }

        var mv = _in.Move;
        if (mv != Vector2.Zero) _moveTo = null;
        if (mv == Vector2.Zero && _walkDir == Vector2.Zero && _moveTo.HasValue)
            mv = ClickMove();

        if (_walkDir != Vector2.Zero) mv = _walkDir;
        _walking = mv != Vector2.Zero;
        if (_walking) StepHero(mv, (float)dt);

        // 门：脚底所在格
        int gx = (int)(_heroPos.X / T);
        int gy = (int)((_heroPos.Y - 6) / T);
        char doorCh = _map.At(gx, gy);
        if (doorCh == 'd')
        {
            _walkDir = Vector2.Zero;
            if (_scene == "village") EnterScene("island", 19, 23);
            else EnterScene("village", 24, 53);
            base.Update(gt);
            return;
        }
        if (doorCh == 'e')
        {
            _walkDir = Vector2.Zero;
            if (_scene == "room_office") EnterScene("room_engine", 10, 2);
            else EnterScene("room_office", 17, 3);
            base.Update(gt);
            return;
        }
        if (doorCh == 'D')
        {
            _walkDir = Vector2.Zero;
            Sfx.Play("door", 0.55f);
            if (_map.IsRoom && RoomExit.TryGetValue(_scene, out var ex))
            {
                EnterScene(ex.scene, ex.sx, ex.sy);
                base.Update(gt);
                return;
            }
            if (_portals.TryGetValue($"{_scene}:{gx}:{gy}", out var pt))
            {
                EnterScene(pt.scene, pt.sx, pt.sy);
                base.Update(gt);
                return;
            }
        }

        UpdateNpcPatrol((float)dt);

        // v29：相机只做亚像素累加，_cam 里保留小数；取整只发生在最后 blit 那一处。
        _cam = CamStep(_cam, CamTarget(), (float)dt);

        base.Update(gt);
    }

    void BuildLights()
    {
        _lights.Clear();
        // 窗：冷月光，两格半径
        for (int y = 0; y < _map.H; y++)
            for (int x = 0; x < _map.W; x++)
                if (_map.At(x, y) == 'w')
                {
                    bool lit = !_map.IsRoom;   // 夜里住户的窗是暖的
                    _lights.Add((new Vector2(x * T + T / 2f, y * T + T / 2f + 18), lit ? 58f : 50f, lit));
                }
        // 火与灯机：暖光
        foreach (var pr in Props.All)
        {
            if (pr.room != _scene) continue;
            if (pr.kind == "fireplace")
                _lights.Add((new Vector2((pr.x + pr.w * 0.5f) * T, (pr.y + pr.h * 0.95f) * T), 240f, true));
            else if (pr.kind == "machine")
                _lights.Add((new Vector2((pr.x + pr.w * 0.5f) * T, (pr.y + pr.h * 0.45f) * T), 110f, true));
            else if (pr.kind == "lamp" )
                _lights.Add((new Vector2((pr.x + pr.w * 0.5f) * T, (pr.y + pr.h * 0.3f) * T), pr.kind == "candle" ? 62f : 108f, true));
        }
        // 室内补两盏吊灯式环境光，别让屋子平铺一块色
        if (_map.IsRoom && _lights.Count < 3)
        {
            // 两盏吊灯：打在加高背墙的下半截和地板前部，墙不再是死黑一块
            _lights.Add((new Vector2(_map.W * T * 0.28f, -24f), 200f, true));
            _lights.Add((new Vector2(_map.W * T * 0.72f, -24f), 200f, true));
        }
        // 值班室：遗体上方一盏压低的灯，命案现场得有光落在他身上
        if (_map.Name == "room_office")
            _lights.Add((new Vector2(9.5f * T, 7.2f * T), 78f, true));
        // 室外路灯
        if (_scene == "village")
        {
            _lights.Add((new Vector2(46 * T, 19 * T), 118f, true));
            _lights.Add((new Vector2(60 * T, 19 * T), 96f, true));
        }
    }

    void DrawLights()
    {
        float lf = LightFactor;
        bool dim = Dream.Stable <= 20;

        // 1) 叠加光：灯、暖光池、提灯。始终画，房间没有灯也要有光
        _sb.End();
        _sb.Begin(SpriteSortMode.Deferred, BlendState.Additive, SamplerState.LinearClamp);
        if (!dim)
        {
            foreach (var (p, r, warm) in _lights)
            {
                var tex = Px.Get(Px.Fx, warm ? "light_warm" : "light_cold");
                if (tex == null) continue;
                int d = (int)(r * 2);
                // 灯也会喘气：每盏灯自己的相位，少数窗偶尔暗一下
                float ph = p.X * 0.031f + p.Y * 0.057f;
                float fk = 0.80f + 0.20f * MathF.Sin((float)_tt * 1.05f + ph);
                int hz = (int)((p.X + p.Y) * 0.1f) % 11;
                if (hz == 0) fk *= 0.52f + 0.48f * MathF.Abs(MathF.Sin((float)_tt * 2.7f + ph));
                _sb.Draw(tex, new Rectangle((int)(p.X - _cam.X - r), (int)(p.Y - _cam.Y - r), d, d),
                    (warm ? new Color(252, 210, 170) : new Color(150, 182, 218)) * (0.38f + 0.28f * lf) * fk);
            }
            // 光里的浮尘：只在暖光池附近亮，慢慢往上飘
            for (int i = 0; i < 44; i++)
            {
                int hx = (i * 7919) % 1000, hy = (i * 104729) % 1000;
                float bx = hx / 1000f * VW, by = hy / 1000f * VH;
                float t = (float)_tt * (0.10f + (i % 5) * 0.013f);
                float px = bx + MathF.Sin(t * 2.1f + i) * 14f;
                float py = (by - t * 26f) % VH;
                if (py < 0) py += VH;
                float near = 0f;
                foreach (var (lp, lr2, warm) in _lights)
                {
                    if (!warm) continue;
                    float dx = lp.X - _cam.X - px, dy = lp.Y - _cam.Y - py;
                    float d = MathF.Sqrt(dx * dx + dy * dy);
                    if (d < lr2 * 0.75f) near = MathF.Max(near, 1f - d / (lr2 * 0.75f));
                }
                if (near <= 0.05f) continue;
                int a = (int)(near * (70 + 60 * (MathF.Sin((float)_tt * 1.7f + i * 1.9f) * 0.5f + 0.5f)));
                _sb.Draw(_px, new Rectangle((int)px, (int)py, 1, 1), new Color(255, 226, 190, a));
            }
            // 炉火的火星
            foreach (var pr in Props.All)
            {
                if (pr.room != _scene || pr.kind != "fireplace") continue;
                float fxp = (pr.x + pr.w * 0.5f) * T - _cam.X, fyp = (pr.y + pr.h * 0.62f) * T - _cam.Y;
                for (int i = 0; i < 7; i++)
                {
                    float life = ((float)_tt * (0.5f + i * 0.07f) + i * 0.37f) % 1f;
                    int ex = (int)(fxp + MathF.Sin((float)_tt * 1.3f + i * 2.2f) * (5 + life * 12));
                    int ey = (int)(fyp - life * 46f);
                    int ea = (int)(190 * (1f - life));
                    _sb.Draw(_px, new Rectangle(ex, ey, 1, 1), new Color(255, 168, 92, ea));
                }
            }
            // 环境不再整屏加暖黄，改成压一层冷灰，暖只留在灯池里
            _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(24, 30, 40, 150));
            if (_map.IsRoom)
            {
                SoftGlow(VW * 0.30f, VH * 0.42f, 150f, new Color(250, 206, 156, 78));
                SoftGlow(VW * 0.74f, VH * 0.30f, 132f, new Color(250, 206, 156, 62));
            }
        }
        float lr = dim ? 104f : 58f;
        float la = dim ? 1f : 0.4f + (1f - lf) * 0.5f;
        SoftGlow(_heroPos.X - _cam.X, _heroPos.Y - _cam.Y - 12, lr,
            new Color(252, 212, 168) * la);
        _sb.End();

        // 2) 梦薄时的压黑
        if (dim)
        {
            _sb.Begin(SpriteSortMode.Deferred, BlendState.AlphaBlend, SamplerState.PointClamp);
            float k = 1f - Dream.Stable / 20f;
            _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(2, 4, 9) * (0.5f + 0.22f * k));
            _sb.End();
        }

        // 3) 暗角
        var vg = Px.Get(Px.Fx, "vignette");
        if (vg != null)
        {
            _sb.Begin(SpriteSortMode.Deferred, BlendState.NonPremultiplied, SamplerState.LinearClamp);
            float va = MathF.Min(1f, 0.55f + (1f - lf) * 0.30f);
            if (_map.IsRoom) va = MathF.Min(va, 0.82f);
            _sb.Draw(vg, new Rectangle(0, 0, VW, VH), Color.White * va);
            _sb.End();
        }
        _sb.Begin(SpriteSortMode.Deferred, BlendState.NonPremultiplied, SamplerState.PointClamp);
    }

    void SoftGlow(float cx, float cy, float radius, Color col)
    {
        for (int L = 0; L < 10; L++)
        {
            float rr = radius * (1f - L * 0.072f);
            int g = 2 + 4 * L;
            var c = new Color(g + 3, g, (int)(g * 0.7f), 255) * MathF.Min(1f, col.A / 255f);
            for (int yy = -(int)rr; yy <= (int)rr; yy += 2)
            {
                int half = (int)MathF.Sqrt(MathF.Max(0f, rr * rr - yy * yy));
                _sb.Draw(_px, new Rectangle((int)cx - half, (int)cy + yy, half * 2, 2), c);
            }
        }
    }

    /// <summary>
    /// 走一步：方向、朝向、脚步、撞墙单轴滑行。键盘、鼠标点击、触屏都调这一个函数，
    /// 里面不看窗口焦点、不认设备 —— v29 之前"只有鼠标能走"就是因为走路被 IsActive 挡在门外。
    /// </summary>
    bool StepHero(Vector2 mv, float dt)
    {
        if (mv == Vector2.Zero) return false;
        mv.Normalize();
        _face = MathF.Abs(mv.X) > MathF.Abs(mv.Y)
            ? new Vector2(MathF.Sign(mv.X), 0)
            : new Vector2(0, MathF.Sign(mv.Y));
        var before = _heroPos;
        var np = _heroPos + mv * WalkSpeed * dt;
        if (!Blocked(np)) _heroPos = np;
        else
        {
            // 斜着撞墙时沿单轴滑一下，贴着墙角也能走过去
            var nx = _heroPos + new Vector2(mv.X, 0) * WalkSpeed * dt;
            var ny = _heroPos + new Vector2(0, mv.Y) * WalkSpeed * dt;
            if (mv.X != 0 && !Blocked(nx)) _heroPos = nx;
            else if (mv.Y != 0 && !Blocked(ny)) _heroPos = ny;
            else _moveTo = null;
        }
        float moved = Vector2.Distance(before, _heroPos);
        if (moved <= 0.0001f) return false;
        _walkDist += moved;                 // 走路帧按走过的距离推进，脚不打滑
        _stepAcc += moved;
        if (_stepAcc > 26f) { _stepAcc = 0f; Sfx.Step(0.45f, !_map.IsRoom); }
        return true;
    }

    const float WalkSpeed = 120f;
    const int RoomWallUp = 4;             // 室内背墙往上加高的格数（不动地图坐标）
    const float FrameStep = 6f;            // 每走 6px 换一帧
    public static bool NoFocus;

    // ---- v30：夜里的钟、手上的东西、松过口的话 ----
    public const int NightStart = 22 * 60 + 40;                 // 22:40
    float _nightT;
    const float MinsPerSec = 0.05f;                              // 1 秒走 3 秒的钟：22:40 到 23:10 要真走十分钟
    public int NightMinute => Math.Min(NightStart + (int)(_nightT * MinsPerSec), 23 * 60 + 59);
    public string NightClock => $"{(NightMinute / 60) % 24:00}:{NightMinute % 60:00}";
    /// <summary>0 = 22:40 那一站，1 = 22:55，2 = 23:10</summary>
    public int SchedIndex => NightMinute >= 23 * 60 + 10 ? 2 : NightMinute >= 22 * 60 + 55 ? 1 : 0;

    readonly HashSet<string> _items = new();     // 捡到手上的东西
    readonly HashSet<string> _pressed = new();   // 已经松过口的话（"npcId|话题"）
    readonly HashSet<string> _given = new();     // 东西已经递过去的人（递了才开私事）
    readonly HashSet<string> _spoken = new();    // 已经问过一遍的话
    string _itemToast;
    float _itemT;
    bool _abilityTut;

    public void ShowToast(string text, float sec = 2.6f)
    {
        _itemToast = text;
        _itemT = sec;
    }            // --nofocus：远程/无窗管会话里连提示都不要

    bool Blocked(Vector2 p)
    {
        var pts = new[]
        {
            new Vector2(p.X - 10, p.Y - 4), new Vector2(p.X + 10, p.Y - 4),
            new Vector2(p.X - 10, p.Y - 14), new Vector2(p.X + 10, p.Y - 14)
        };
        foreach (var q in pts)
        {
            if (Terrain.IsSolid(_map, (int)(q.X / T), (int)(q.Y / T))) return true;
            // 家具实心格：脚底矩形与家具占位相交就走不进去
            foreach (var pr in Props.All)
            {
                if (!pr.solid || pr.room != _map.Name) continue;
                var r = new Rectangle(pr.x * T, pr.y * T, pr.w * T, pr.h * T);
                if (r.Contains((int)q.X, (int)q.Y)) return true;
            }
        }
        return false;
    }

    protected override void Draw(GameTime gt)
    {
        GraphicsDevice.SetRenderTarget(_rt);
        GraphicsDevice.Clear(new Color(10, 12, 16));

        var camSave = _cam;
        if (_revealT > 0)
        {
            float k = MathF.Sin(MathF.Min(1f, (1f - _revealT / _revealDur) * 3.2f) * MathF.PI * 0.5f)
                    * (1f - MathF.Pow(1f - _revealT / _revealDur, 2f));
            _cam += _revealPush * k;
        }

        _sb.Begin(SpriteSortMode.Deferred, BlendState.NonPremultiplied, SamplerState.PointClamp, null, null, null, Matrix.Identity);
        DrawWorld();
        DrawRoomAir();
        DrawLights();
        DrawFirstSight();
        DrawAbilityFx();
        DrawRevealFx();
        DrawHud();
        if (_paused) DrawPause();
        DrawTouch();
        if (_focusHint) DrawFocusHint();
        if (_cutKey == null && !_prologue)
        {
            DrawGuide();
            DrawObjectiveCard();
            DrawLayerToast();
            DrawDreamMap();
            DrawBriefing();
            DrawAwake();
        }
        _sb.End();
        _cam = camSave;

        GraphicsDevice.SetRenderTarget(null);
        GraphicsDevice.Clear(Color.Black);
        var pp = GraphicsDevice.PresentationParameters;
        int sc = Math.Max(1, Math.Min(pp.BackBufferWidth / VW, pp.BackBufferHeight / VH));
        int dw = VW * sc, dh = VH * sc;
        int dx = (pp.BackBufferWidth - dw) / 2;
        int dy = (pp.BackBufferHeight - dh) / 2;
        _sb.Begin(SpriteSortMode.Deferred, BlendState.Opaque, SamplerState.PointClamp);
        int shx = _shake > 0 ? (int)(MathF.Sin((float)_tt * 92f) * _shake) * sc / 2 : 0;
        int shy = _shake > 0 ? (int)(MathF.Cos((float)_tt * 77f) * _shake) * sc / 2 : 0;
        _sb.Draw(_rt, new Rectangle(dx + shx, dy + shy, dw, dh), Color.White);
        _sb.End();

        if (_shotPath != null)
        {
            _frame++;
            if (_frame >= _shotFrames)
            {
                SaveShot(_shotPath);
                Exit();
            }
        }

        base.Draw(gt);
    }

    protected override void EndDraw()
    {
        if (_missing.Count > 0)
        {
            Console.WriteLine("missing tiles: " + string.Join(",", _missing));
            _missing.Clear();
        }
        base.EndDraw();
    }

    void SaveShot(string path)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(path))!);
        using var fs = File.Create(path);
        _rt.SaveAsPng(fs, VW, VH);
        Console.WriteLine("shot -> " + path);
    }

    static readonly Color Night = new(202, 194, 186);
    Color _tint = Night;
    readonly HashSet<string> _missing = new();

    string SceneTitle()
    {
        if (_scene == "island") return "北湾 · 礁石滩";
        if (_map.IsRoom)
            return _scene switch
            {
                "room_tavern" => "灰角 · 酒馆",
                "room_office" => "灯塔 · 值班室",
                "room_engine" => "灯塔 · 机房",
                "room_lamp" => "灯塔 · 灯室",
                "room_store" => "灰角 · 杂货铺",
                "room_kayla" => "凯拉的家",
                "island" => "礁石滩",
                _ => "室内"
            };
        return "灰角 · 村口";
    }

    string SceneNarration()
    {
        if (_scene == "island")
            return "船碎成三段，肋骨插在礁石缝里。\n帆布下面，是他们把三个人摆整齐的地方。";
        if (_map.IsRoom)
            return _scene switch
            {
                "room_tavern" => "炉火在响，没有人说话。\n角落里有人一直在擦同一张货单。",
                "room_office" => "奥斯半躺在椅子上，下巴上沾着一层白末。\n椅子被挪过，地板上的压痕和椅腿对不上。",
                "room_engine" => "灯芯是新的，可灯灭了。\n有人比今晚的风更早到过这里。",
                "room_store" => "柜台上压着半张账，墨还没干。",
                "room_kayla" => "窗台上落着一根发绳，油味很重。",
                "island" => "船碎成三段，肋骨插在礁石缝里。\n帆布下面，是他们把三个人摆整齐的地方。",
                _ => ""
            };
        if (_scene == "village")
            return "雾没散，木板路是湿的。\n灯塔在东边立着，没有火。";
        return "你是被海水呛醒的——不，你没醒。\n你站在一片不属于你的沙滩上。";
    }

    ObjDef NearestObj(float reach)
    {
        ObjDef best = null;
        float bd = reach;
        foreach (var o in Data.Objects)
        {
            if (o.area != _scene || o.pos == null || o.pos.Length < 2) continue;
            if (o.tide == "low" && !TideLow) continue;      // 涨潮时水底下那三件不看
            var c = new Vector2(o.pos[0] * T + T * 0.5f, o.pos[1] * T + T * 0.5f);
            float d = Vector2.Distance(_heroPos, c);
            if (d < bd) { bd = d; best = o; }
        }
        return best;
    }

    void TryInteract()
    {
        Sfx.Play("look", 0.55f);
        // 1) 现场物件：最近的一件，60px
        var obj = NearestObj(60f);
        string bestId = null;
        float bestD = 68f;
        Vector2 bestPos = Vector2.Zero;
        foreach (var (id, pos) in _npcs)
        {
            float d = Vector2.Distance(_heroPos, pos + new Vector2(0, -8));
            if (d < bestD) { bestD = d; bestId = id; bestPos = pos; }
        }

        // 人比物件近时先跟人说话
        if (bestId != null && (obj == null || bestD < 56f))
        {
            OpenTalk(bestId);
            return;
        }
        if (obj != null)
        {
            // 铁梯：走近按上，人跟着上灯室
            if (!string.IsNullOrEmpty(obj.climb))
            {
                EnterScene(obj.climb, 9, 12);
                return;
            }
            // 能打开的东西：拉开一格格翻，不是"看一眼"
            if (OpensTo(obj)) { OpenContainer(obj); return; }

            bool gated = !string.IsNullOrEmpty(obj.ev) && Dream.IsGated(obj.ev);
            bool known = !string.IsNullOrEmpty(obj.ev) && _evidence.Contains(obj.ev);
            bool fresh = !string.IsNullOrEmpty(obj.ev) && !known && !gated;
            _bubbleName = fresh ? "记入案卷 · " + obj.name : obj.name;
            _bubbleText = gated && !known ? obj.view + "\n（只看得见表皮，再往里就糊了。）" : obj.view;
            if (!string.IsNullOrEmpty(obj.item) && _items.Add(obj.item))
                ShowToast("捡到：" + ItemName(obj.item) + "　（可以递给某个人）");
            if (fresh)
            {
                _evidence.Add(obj.ev);
                BeginReveal(new Vector2(obj.pos[0] * T + T * 0.5f, obj.pos[1] * T + T * 0.6f),
                            RevealWeight());
                Sfx.Play("evidence", 0.8f);
                _clues.Add(obj.name + "｜" + obj.view);
                _clueEv.Add(obj.ev);
                AfterEvidence();
            }
            return;
        }
        if (bestId != null) { OpenTalk(bestId); return; }

        // 2) 家具（无证物的生活细节）
        PropLook best = null;
        float bd = 84f;
        foreach (var p in Props.All)
        {
            if (p.room != _scene) continue;
            var c = new Vector2((p.x + p.w * 0.5f) * T, (p.y + p.h) * T - 12);
            float d = Vector2.Distance(_heroPos, c);
            if (d < bd)
            {
                var look = Interact.Find(p.room, p.kind);
                if (look != null) { bd = d; best = look; }
            }
        }
        if (best != null)
        {
            _bubbleName = best.Name;
            _bubbleText = best.Text;
        }
    }

    /// <summary>
    /// 人身上的两行字，全在场景里出，不占面板：
    /// 走近了先看见"他在干嘛"（擦杯子/等船/数钱），凑到 24px 才出名字。
    /// </summary>
    void DrawNpcLabels(int cx, int cy)
    {
        if (!PixelFont.Ready) return;
        foreach (var n in _npcs)
        {
            var def = Data.Npcs.FirstOrDefault(q => q.id == n.id);
            if (def == null) continue;
            float d = Vector2.Distance(n.pos, _heroPos);
            int sx = (int)n.pos.X - cx;
            int sy = (int)n.pos.Y - cy;
            if (d < 168f && !string.IsNullOrEmpty(def.doing))
            {
                string t = def.doing;
                int w = PixelFont.Measure(t);
                _sb.Draw(_px, new Rectangle(sx - w / 2 - 3, sy - 44, w + 6, 13), new Color(6, 8, 9, 130));
                PixelFont.Draw(_sb, t, sx - w / 2, sy - 43, new Color(186, 178, 158));
            }
            if (d < 24f)
            {
                string t = def.name;
                int w = PixelFont.Measure(t);
                _sb.Draw(_px, new Rectangle(sx - w / 2 - 4, sy - 59, w + 8, 14), new Color(10, 9, 7, 190));
                PixelFont.Draw(_sb, t, sx - w / 2, sy - 57, new Color(242, 226, 184));
            }
        }
    }

    void OpenTalk(string id)
    {
        var def = Data.Npcs.FirstOrDefault(n => n.id == id);
        if (def == null) return;
        _talkNpc = def;
        _firstTalk = _metNpc.Add(id);   // 只有第一次搭话才在面板上交代一句身份
        _talkSel = 0;
        _talkText = null;
        _bubbleText = null;
        _talkHover = -1;
        try { _wheelPrev = Mouse.GetState().ScrollWheelValue; } catch { _wheelPrev = 0; }
        _cam = new Vector2(_cam.X, _cam.Y + 76f);
    }

    /// <summary>手上那件东西叫什么（捡起来时说的名字，不是"船骨"）。</summary>
    static string ItemName(string id) => id switch
    {
        "IT_CUFFLINK" => "一枚银袖扣",
        "IT_CHART" => "一张航线图",
        "IT_TUITION" => "一张学费单",
        "IT_IOU" => "一张欠条",
        "IT_LEDGER" => "一本空白账本",
        "IT_HOOK" => "一只旧鱼钩",
        "IT_PEN" => "一支笔",
        _ => id
    };

    bool HasNeed(Topic t) => t.need == null || t.need.Count == 0 || t.need.All(n => _evidence.Contains(n) || _items.Contains(n));

    /// <summary>记录上的矛盾也到手了——这才叫松口。</summary>
    bool HasContra(Topic t) => t.need2 == null || t.need2.Count == 0 || t.need2.All(n => _evidence.Contains(n));

    /// <summary>案情话题永远问得出口（没东西他就绕）；私事要先把东西递到手上；改口要前置那条松过。</summary>
    bool TopicReady(Topic t)
        => (t.k != "private" || _given.Contains(_talkNpc?.id ?? ""))
           && (string.IsNullOrEmpty(t.after) || _pressed.Contains(t.after));

    string SavePath => Path.Combine(RootDir(), "save.json");

    sealed class SaveData
    {
        public string scene { get; set; }
        public float x { get; set; }
        public float y { get; set; }
        public List<string> clues { get; set; } = new();
        public Dictionary<string, string> owners { get; set; } = new();
        public int[] sus { get; set; } = new int[6];
        public int[] tl { get; set; } = new int[4];
        public List<string> confronted { get; set; } = new();
        public List<string> evidence { get; set; } = new();
        public int? stable { get; set; }
        public int[] uses { get; set; } = new int[4];
        public int recovered { get; set; }
        public int layer { get; set; } = 1;
        public Dictionary<string, int> marks { get; set; } = new();
        public List<string> visited { get; set; } = new();
        public int? choice { get; set; }
        // v34：手上的东西、递过谁、柜子里拿过什么、问过哪些话、松过哪些口、钟走到哪
        public List<string> items { get; set; }
        public List<string> given { get; set; }
        public List<string> taken { get; set; }
        public List<string> spoken { get; set; }
        public List<string> pressed { get; set; }
        public float? clock { get; set; }
    }

    public void SaveGame()
    {
        try
        {
            var d = new SaveData
            {
                scene = _scene, x = _heroPos.X, y = _heroPos.Y,
                clues = new List<string>(_clues),
                owners = new Dictionary<string, string>(_clueOwner),
                sus = (int[])_susState.Clone(), tl = (int[])_tlOrder.Clone(),
                confronted = new List<string>(_confronted),
                evidence = new List<string>(_evidence),
                stable = Dream.Stable, uses = (int[])Dream.Used.Clone(), recovered = Dream.Recovered,
                layer = _layer, marks = new Dictionary<string, int>(_clueMark), visited = new List<string>(_visitedScene),
                choice = _choice >= 0 ? _choice : null,
                items = new List<string>(_items), given = new List<string>(_given),
                taken = new List<string>(_taken), spoken = new List<string>(_spoken),
                pressed = new List<string>(_pressed), clock = _nightT
            };
            File.WriteAllText(SavePath, JsonSerializer.Serialize(d,
                new JsonSerializerOptions { WriteIndented = true }));
            Console.WriteLine("saved -> " + SavePath);
        }
        catch (Exception e) { Console.WriteLine("save fail: " + e.Message); }
    }

    public bool LoadGame()
    {
        try
        {
            if (!File.Exists(SavePath)) return false;
            var d = JsonSerializer.Deserialize<SaveData>(File.ReadAllText(SavePath));
            if (d == null) return false;
            // 坏档：没写场景就别硬进场景，否则整局状态会被带崩
            if (string.IsNullOrEmpty(d.scene)) return false;
            EnterScene(d.scene, 0, 0);
            _heroPos = new Vector2(d.x, d.y);
            _cam = CamTarget();
            _clues.Clear(); _clues.AddRange(d.clues);
            _clueOwner.Clear();
            foreach (var kv in d.owners) _clueOwner[kv.Key] = kv.Value;
            for (int i = 0; i < _susState.Length && i < d.sus.Length; i++) _susState[i] = d.sus[i];
            // 老档可能只存了四段、或者存了重复的段：不是 0..6 的一个排列就整条重置，别让两段撞在一起
            bool tlOk = d.tl != null && d.tl.Length == _tlOrder.Length
                && d.tl.Distinct().Count() == _tlOrder.Length
                && d.tl.All(v => v >= 0 && v < _tlOrder.Length);
            if (tlOk) for (int i = 0; i < _tlOrder.Length; i++) _tlOrder[i] = d.tl[i];
            else _tlOrder = (int[])TlDefault.Clone();
            _confronted.Clear();
            if (d.confronted != null) foreach (var c in d.confronted) _confronted.Add(c);
            _evidence.Clear();
            if (d.evidence != null) foreach (var e in d.evidence) _evidence.Add(e);
            Dream.Stable = d.stable ?? 100;
            Dream.Used = d.uses != null && d.uses.Length == 4 ? (int[])d.uses.Clone() : new int[4];
            Dream.Recovered = d.recovered;
            _layer = d.layer > 0 ? d.layer : 1;
            _driftSeed = _layer * 7 + 3;
            _clueMark.Clear();
            if (d.marks != null) foreach (var kv in d.marks) _clueMark[kv.Key] = kv.Value;
            _visitedScene.Clear();
            if (d.visited != null) foreach (var v in d.visited) _visitedScene.Add(v);
            _choice = d.choice ?? -1;
            _items.Clear(); if (d.items != null) foreach (var v in d.items) _items.Add(v);
            _given.Clear(); if (d.given != null) foreach (var v in d.given) _given.Add(v);
            _taken.Clear(); if (d.taken != null) foreach (var v in d.taken) _taken.Add(v);
            _spoken.Clear(); if (d.spoken != null) foreach (var v in d.spoken) _spoken.Add(v);
            _pressed.Clear(); if (d.pressed != null) foreach (var v in d.pressed) _pressed.Add(v);
            if (d.clock.HasValue) _nightT = d.clock.Value;
            _press = _confronted.Count;
            Console.WriteLine("loaded <- " + SavePath);
            return true;
        }
        catch (Exception e) { Console.WriteLine("load fail: " + e.Message); return false; }
    }

    void TryLink()
    {
        if (_clues.Count == 0) return;
        string clue = _clues[Math.Clamp(_clueSel, 0, _clues.Count - 1)].Split('｜')[0];
        string person = Suspects[_caseSel];
        if (clue.StartsWith("镇上的说法"))
        {
            _clueOwner[clue] = person;
            _caseMsg = link_fake(person);
            _caseMsgBad = true;
            _linking = false;
            _caseFocus = 0;
            return;
        }
        var link = Interact.Link(clue);
        _clueOwner[clue] = person;
        if (link != null && link.Owner == person)
        {
            _susState[_caseSel] = 1;
            _caseMsg = $"{clue} → {person}：对得上，这条站住了。";
            _caseMsgBad = false;
        }
        else
        {
            _caseMsg = link != null && link.Wrong == person
                ? $"{clue} 挂不上 {person}：{link.Why}"
                : $"{clue} 和 {person} 之间还差一层佐证。";
            _caseMsgBad = true;
            WrongLink();
        }
        _linking = false;
        _caseFocus = 0;
    }

    void DrawCase()
    {
        if (!_showCase) return;
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(0, 0, 0, 198));
        int x = 26, y = 2, w = 588, h = 354;   // 整块收进 360 的高度，底边和提示行都不被切
        _sb.Draw(_px, new Rectangle(x, y, w, h), new Color(23, 19, 15, 250));
        _sb.Draw(_px, new Rectangle(x, y, w, 2), new Color(198, 162, 96));
        _sb.Draw(_px, new Rectangle(x, Math.Min(y + h - 2, VH - 2), w, 2), new Color(198, 162, 96));
        PixelFont.Draw(_sb, "案 卷", x + 14, y + 8, new Color(238, 220, 180));
        string head = $"{(_layer > 1 ? $"第{_layer}层 · 案子还在" : "第一夜")} · 松口 {PressCount}/3 · 反面 {ReverseCount}/4";
        PixelFont.Draw(_sb, head, x + w - 14 - PixelFont.Measure(head), y + 8, new Color(150, 138, 114));

        if (_caseFocus == 3)
        {
            DrawRecordPage(x, y, w, h);
            PixelFont.Draw(_sb, "Tab 切回反常   J 关上", x + 14, y + h - 22, new Color(146, 136, 120));
            return;
        }

        // 左栏：反常
        int lx = x + 14, lw = 286;
        bool focusClue = _caseFocus == 0;
        PixelFont.Draw(_sb, $"反常 · {_clues.Count}   灯 {Dream.LampLeft}", lx, y + 30,
            focusClue ? new Color(226, 196, 132) : new Color(160, 146, 118));
        int ly = y + 48;
        int shown = 7;
        int from = Math.Clamp(_clueSel - 3, 0, Math.Max(0, _clues.Count - shown));
        for (int slot = 0; slot < shown && from + slot < _clues.Count; slot++)
        {
            int i = from + slot;
            var parts = _clues[i].Split('｜');
            int ey = ly + slot * 28;
            bool sel = focusClue && i == _clueSel;
            if (sel)
            {
                _sb.Draw(_px, new Rectangle(lx - 4, ey - 1, lw + 8, 27), new Color(52, 42, 26, 210));
                _sb.Draw(_px, new Rectangle(lx - 4, ey - 1, 2, 27), new Color(236, 198, 122));
            }
            _sb.Draw(_px, new Rectangle(lx - 4, ey + 27, lw + 8, 1), new Color(46, 38, 28, 190));
            int mk = _clueMark.TryGetValue(parts[0], out var mv) ? mv : 0;
            var nameCol = mk == 2 ? new Color(122, 116, 106) : mk == 1 ? new Color(226, 176, 116) : new Color(232, 200, 140);
            PixelFont.Draw(_sb, PixelFont.Clip(parts[0], lw - 74), lx + 9, ey + 2, nameCol);
            if (parts.Length > 1)
                PixelFont.Draw(_sb, PixelFont.Clip(parts[1], lw - 74), lx + 9, ey + 14,
                    mk == 2 ? new Color(124, 118, 108) : new Color(184, 174, 156));
            if (mk != 0)
            {
                string mtag = mk == 2 ? "已排除" : "存疑";
                PixelFont.Draw(_sb, mtag, lx + lw - 8 - PixelFont.Measure(mtag), ey + 2,
                    mk == 2 ? new Color(126, 150, 132) : new Color(216, 164, 104));
            }
            if (parts[0] == FakeClue)
            {
                string qtag = "待核";
                PixelFont.Draw(_sb, qtag, lx + 9 + PixelFont.Measure(PixelFont.Clip(parts[0], lw - 74)) + 6, ey + 2, new Color(150, 130, 96));
            }
            if (_clueOwner.TryGetValue(parts[0], out var owner))
            {
                string tag = "→ " + owner;
                PixelFont.Draw(_sb, tag, lx + lw - 8 - PixelFont.Measure(tag), ey + 2, new Color(150, 190, 150));
            }
        }
        if (_clues.Count == 0)
            PixelFont.Draw(_sb, "还没有记下任何反常。", lx, ly, new Color(150, 142, 128));

        // 右栏：人
        int rx = x + 312, rw = w - 326;
        bool focusMan = _caseFocus == 1;
        PixelFont.Draw(_sb, "人", rx, y + 30, focusMan ? new Color(226, 196, 132) : new Color(160, 146, 118));
        for (int i = 0; i < Suspects.Length; i++)
        {
            int ey = y + 46 + i * 31;
            bool sel = i == _caseSel;
            if (sel)
            {
                _sb.Draw(_px, new Rectangle(rx - 4, ey - 1, rw + 8, 28), new Color(52, 42, 26, 205));
                if (focusMan) _sb.Draw(_px, new Rectangle(rx - 4, ey - 1, 2, 28), new Color(232, 196, 120));
            }
            _sb.Draw(_px, new Rectangle(rx - 4, ey + 28, rw + 8, 1), new Color(44, 36, 27, 180));
            PixelFont.Draw(_sb, Suspects[i], rx + 9, ey + 5,
                sel ? new Color(244, 232, 208) : new Color(208, 200, 186));
            var (txt, col) = _susState[i] switch
            {
                1 => ("有嫌疑", new Color(214, 170, 96)),
                2 => ("已排除", new Color(122, 158, 122)),
                _ => ("存疑", new Color(138, 130, 116))
            };
            PixelFont.Draw(_sb, txt, rx + rw - 7 - PixelFont.Measure(txt), ey + 5, col);
        }

        // 时间轴：两列竖排七段，可挪顺序
        int ty = y + 272;
        bool focusTl = _caseFocus == 2;
        int nseg = _tlOrder.Length;
        _sb.Draw(_px, new Rectangle(x + 14, ty - 8, w - 28, 1), new Color(70, 60, 46));
        PixelFont.Draw(_sb, "时间轴 · 先后自己排", x + 14, ty - 22,
            focusTl ? new Color(226, 196, 132) : new Color(160, 146, 118));
        {
            var fault = _caseMsg == null ? TlFault() : null;
            if (fault != null)
                PixelFont.Draw(_sb, fault, x + w - 14 - PixelFont.Measure(fault), ty - 22,
                    fault.Contains("时候") ? new Color(176, 158, 116) : new Color(196, 132, 104));
        }
        int colW = (w - 34) / 2, rows = (nseg + 1) / 2;
        for (int i = 0; i < nseg; i++)
        {
            int idx = _tlOrder[i];
            bool open = TlOpen(idx);
            bool wrong = open && !TlSlotOk(i);
            bool sel = focusTl && i == _tlSel && open;
            int sx = x + 16 + (i / rows) * colW;
            int sy = ty + (i % rows) * 14;
            if (sel) _sb.Draw(_px, new Rectangle(sx - 3, sy - 2, colW - 6, 13), new Color(54, 45, 28, 230));
            string num = (i + 1).ToString();
            PixelFont.Draw(_sb, num, sx, sy,
                !open ? new Color(96, 88, 76) : wrong ? new Color(208, 110, 92) : new Color(198, 162, 96));
            string line = open ? Interact.Timeline[idx] : "—— 未证实";
            PixelFont.Draw(_sb, PixelFont.Clip(line, colW - 20), sx + 11, sy,
                open ? (wrong ? new Color(206, 146, 128) : new Color(190, 180, 160)) : new Color(104, 98, 88));
        }

        // 提示行
        string verdictTip = PressCount >= 3 ? "   Enter 交卷" : "";
        string tip = _linking ? "上下 选人   空格 挂上   Esc 取消"
            : focusClue ? "上下 选反常   ←→ 标存疑/排除   L 挂到人身上   Tab 切栏   J 关上"
            : _caseFocus == 2 ? "上下 选段   左右 挪位置   Tab 切栏   J 关上"
            : "上下 选人   左右 标状态   Tab 切栏   J 关上";
        if (_caseMsg != null && !_demoCycle)
        {
            var col = _caseMsgBad ? new Color(216, 122, 102) : new Color(152, 202, 152);
            var lines = PixelFont.Wrap(_caseMsg, w - 28);
            int my = y + h - 46;
            _sb.Draw(_px, new Rectangle(x + 10, my - 3, w - 20, 17 * lines.Count + 5), new Color(46, 20, 18, 230));
            for (int i = 0; i < lines.Count; i++)
                PixelFont.Draw(_sb, lines[i], x + 16, my + i * 17, col);
        }

        PixelFont.Draw(_sb, tip + verdictTip, x + 14, y + h - 22,
            _linking ? new Color(226, 190, 120) : (PressCount >= 3 ? new Color(206, 176, 118) : new Color(146, 136, 120)));
    }

    void DrawEnding()
    {
        if (_verdict == 1 && _choiceOpen) { DrawChoice(); return; }
        if (_verdict == 1 && _choice >= 0) { DrawOutcome(); return; }
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(4, 4, 6, 235));
        bool ok = _verdict == 1;
        var head = ok ? "真 相" : "指 认 错 了";
        var col = ok ? new Color(226, 198, 140) : new Color(198, 118, 100);
        PixelFont.Draw(_sb, head, (VW - PixelFont.Measure(head)) / 2, 52, col);
        _sb.Draw(_px, new Rectangle(120, 76, VW - 240, 1), new Color(120, 104, 76));

        string[] body = ok
            ? new[]
            {
                "霍尔曼是外乡来的码头管事，待人客气，说话留三分。",
                "奥斯握了他的把柄，要去自首——他必须让奥斯闭嘴。",
                "",
                "椅子是他挪的，为了够到窗；表是他摘的，为了造一个早死的假象；",
                "灯芯是他剪的，船才会在礁石上碎开。",
                "",
                "他怕水，从不上船。可那一夜，他上了灯塔。"
            }
            : new[]
            {
                "你把这一夜推到一个人身上，可对不上的地方还摆在那儿。",
                "",
                "椅子为什么被挪过？表扣为什么是解开的？",
                "灯芯剪得那么齐，是谁的手？",
                "",
                "天快亮了。这个梦还没醒。"
            };
        int by = 96;
        foreach (var line in body)
        {
            if (line.Length > 0)
                PixelFont.Draw(_sb, line, 120, by, new Color(206, 198, 182));
            by += 20;
        }
        string tail = ok ? "汤姆还在码头。他儿子在船上。" : "再翻一遍案卷";
        PixelFont.Draw(_sb, tail, (VW - PixelFont.Measure(tail)) / 2, 300, new Color(150, 138, 114));
        PixelFont.Draw(_sb, ok ? "Enter 去码头" : "Enter 继续", VW - 110, 314, new Color(120, 112, 98));
    }

    Color GroundShadow(Vector2 world)
    {
        int gx = (int)(world.X / T), gy = (int)((world.Y - 2) / T);
        char c = _map.At(gx, gy);
        if (_map.IsRoom) return _scene == "room_engine" ? new Color(24, 26, 30) : new Color(44, 28, 18);
        return c switch
        {
            ',' => new Color(46, 34, 22),
            's' => new Color(58, 52, 42),
            '=' or 'o' or 'd' => new Color(38, 26, 16),
            '~' => new Color(14, 24, 34),
            'r' => new Color(30, 30, 32),
            _ => new Color(26, 36, 24)
        };
    }

    /// <summary>画一件家具：底边 2~3px 接触阴影 + 贴图；rot 不为 0 时绕底边中点转（歪/倒）。</summary>
    void DrawProp(PropDef pr, Texture2D t, int cx, int cy)
    {
        var fr = PropRect(pr, t, cx, cy);
        bool onWall = pr.wall || pr.kind.StartsWith("wall");
        if (!onWall && pr.kind != "rug")
        {
            var fsh = GroundShadow(new Vector2((pr.x + pr.w * 0.5f) * T, (pr.y + pr.h) * T));
            _sb.Draw(_px, new Rectangle(fr.X + 2, fr.Bottom - 3, fr.Width - 4, 3), new Color(fsh, 105));
            _sb.Draw(_px, new Rectangle(fr.X + fr.Width / 4, fr.Bottom - 2, fr.Width / 2, 2), new Color(fsh, 150));
        }
        if (MathF.Abs(pr.rot) < 0.01f)
        {
            _sb.Draw(t, fr, _tint);
            return;
        }
        _sb.Draw(t, new Vector2(fr.X + fr.Width / 2f, fr.Bottom), null, _tint,
            MathHelper.ToRadians(pr.rot), new Vector2(t.Width / 2f, t.Height),
            new Vector2(fr.Width / (float)t.Width, fr.Height / (float)t.Height),
            SpriteEffects.None, 0f);
    }

    static Rectangle PropRect(PropDef pr, Microsoft.Xna.Framework.Graphics.Texture2D t, int cx, int cy)
    {
        int dw = pr.w * T;
        int dh = (int)MathF.Round(t.Height * (dw / (float)t.Width));
        return new Rectangle(pr.x * T - cx, (pr.y + pr.h) * T - cy - dh, dw, dh);
    }

    static string ObjKind(string k) => k switch
    {
        "body" or "bodies" => "corpse",
        "window" => "windowbar",
        "wicktool" or "wrench" => "tool",
        "log" or "script" or "chart" => "paper",
        "ledger" or "ledger2" or "books" => "book",
        "wreck" => "bones",
        "boatv" or "boati" => "boat",
        "moorrope" or "rope4" or "coil" => "rope",
        "driftwood" => "rope",
        "cups" => "cup",
        "oldcloth" => "coat",
        "box" or "sack" => "bag",
        "stairs" => "ladder",
        "oil" => "drum",
        "tub" => "basin",
        "wickcut" => "lamp",
        _ => k
    };

    void DrawBubble()
    {
        if (_talkNpc != null) return;    // 说话时别让物件气泡压在对话面板上
        var lines = PixelFont.Wrap(_bubbleText, 534);
        int h = 16 + lines.Count * 15;
        int top = 306 - h;
        _sb.Draw(_px, new Rectangle(24, top, 592, h), new Color(10, 9, 8, 214));
        _sb.Draw(_px, new Rectangle(24, top, 592, 1), new Color(198, 164, 98, 220));
        if (_bubbleName != null)
            PixelFont.Draw(_sb, _bubbleName, 33, top + 3, new Color(214, 178, 104));
        int by = top + (_bubbleName != null ? 18 : 6);
        foreach (var l in lines)
        {
            PixelFont.Draw(_sb, l, 33, by, new Color(238, 230, 212));
            by += 15;
        }
    }

    void DrawTalk()
    {
        var n = _talkNpc;
        var ts = n.topics ?? new List<Topic>();
        int h = TalkH, x = 24, w = TalkW, y = 306 - h;
        int tx = x + 156, tw2 = TalkW - 156 - 14;
        var say = PixelFont.Wrap(n.say, tw2);
        var body = _talkText != null ? PixelFont.Wrap(_talkText, tw2) : null;

        _sb.Draw(_px, new Rectangle(x, y, w, h), new Color(14, 12, 10, 252));
        _sb.Draw(_px, new Rectangle(x, y, w, 1), new Color(198, 164, 98, 210));
        _sb.Draw(_px, new Rectangle(x, y, 1, h), new Color(198, 164, 98, 80));
        _sb.Draw(_px, new Rectangle(x + w - 1, y, 1, h), new Color(198, 164, 98, 80));

        // 立绘：左栏 128×160，暗底 + 暖边，稳定度低时压冷并加一道红边
        var pw = 132; var ph = 160;
        _sb.Draw(_px, new Rectangle(x + 8, y + 8, pw, ph), new Color(9, 8, 7, 255));
        _sb.Draw(_px, new Rectangle(x + 8, y + 8, pw, 1), new Color(120, 104, 74, 190));
        _sb.Draw(_px, new Rectangle(x + 8, y + 8 + ph - 1, pw, 1), new Color(60, 54, 42, 190));
        var tone = Dream.Stable < 50 ? new Color(178, 184, 200) : new Color(226, 226, 220);
        var pk = Dream.Stable < 50 && Px.PortraitHi.ContainsKey(n.id + "_tense") ? n.id + "_tense" : n.id;
        if (Px.PortraitHi.TryGetValue(pk, out var ph2))
            _sb.Draw(ph2, new Rectangle(x + 10, y + 10, pw - 4, ph - 4), tone);
        else if (Px.Portrait.TryGetValue(n.id, out var pl))
            _sb.Draw(pl, new Rectangle(x + 34, y + 56, 64, 64), tone);
        if (Dream.Stable < 50)
            _sb.Draw(_px, new Rectangle(x + 8 + pw - 1, y + 8, 2, ph), new Color(122, 40, 34, 190));

        PixelFont.Draw(_sb, n.name, tx, y + 8, new Color(236, 214, 160));
        // 第一次说话才把身份带出来；熟了以后名字后面不再挂头衔
        if (_firstTalk && !string.IsNullOrEmpty(n.role))
            PixelFont.Draw(_sb, n.role, tx + 8 + PixelFont.Measure(n.name), y + 8, new Color(152, 142, 122));

        int cy = y + 26;
        foreach (var l in say) { PixelFont.Draw(_sb, l, tx, cy, new Color(202, 194, 178)); cy += 15; }
        cy += 6;
        _sb.Draw(_px, new Rectangle(tx, cy, tw2, 1), new Color(110, 100, 84, 150));
        cy += 7;

        if (_talkText != null)
        {
            foreach (var l in body) { PixelFont.Draw(_sb, l, tx, cy, new Color(246, 240, 226)); cy += 15; }
            PixelFont.Draw(_sb, "点一下 或 空格 返回", x + w - 140, y + h - 20, new Color(146, 136, 118));
            return;
        }

        var ts2 = n.topics ?? new List<Topic>();
        if (ts2.Count == 0) return;
        foreach (var (i, row) in TalkRows())
        {
            bool give = i >= ts2.Count;
            bool on = give || TopicReady(ts2[i]);
            bool sel = i == _talkSel;
            if (sel)
            {
                _sb.Draw(_px, row, new Color(on ? 62 : 32, on ? 53 : 30, on ? 31 : 26, 210));
                _sb.Draw(_px, new Rectangle(row.X, row.Y, 2, row.Height), new Color(200, 166, 100, 235));
            }
            else if (i == _talkHover)
            {
                _sb.Draw(_px, row, new Color(38, 34, 24, 150));
            }
            var col = on ? new Color(238, 230, 212) : new Color(112, 106, 96);
            PixelFont.Draw(_sb, give ? $"把{ItemName(n.want)}递给{Ta(n)}" : ts2[i].label, row.X + 8, row.Y + 3, col);
            // 锁住的只画一把小锁，不再在右边刷一排红字
            if (!on) DrawLock(x + w - 18, row.Y + 3, new Color(118, 106, 88));
            else if (give) DrawGiveMark(x + w - 20, row.Y + 4, new Color(212, 176, 104));
        }
        // 底边一行：选中锁住的行就说清为什么，否则放操作提示。多一行会压到列表，所以不并存。
        var reason = TalkReason();
        if (reason != null)
            PixelFont.Draw(_sb, reason, tx, y + h - 20, new Color(206, 172, 120));
        else
            PixelFont.Draw(_sb, "上下 或 W S 选   点一下 问   Esc 走开", tx, y + h - 20, new Color(146, 136, 118));
    }

    /// <summary>女人称"她"。贝蒂、凯拉、米拉。</summary>
    static string Ta(NpcDef n) => n != null && (n.id == "betty" || n.id == "kayla" || n.id == "mira") ? "她" : "他";

    /// <summary>选中那一条为什么现在问不出口——一句话，说人话，不重复三遍。</summary>
    string TalkReason()
    {
        var n = _talkNpc;
        if (n == null || n.topics == null) return null;
        var ts2 = n.topics;
        if (_talkSel < 0 || _talkSel >= ts2.Count + (CanGive(n) ? 1 : 0)) return null;
        if (_talkSel >= ts2.Count) return $"手上正好有这件，递过去，{Ta(n)}就欠你一句实话。";
        var t = ts2[_talkSel];
        if (TopicReady(t)) return null;
        if (t.k == "private" && !_given.Contains(n.id)) return $"手上没那件东西，{Ta(n)}不肯往下说。";
        if (t.k == "private" && !HasNeed(t)) return $"手上没那件东西，{Ta(n)}不肯往下说。";
        if (!string.IsNullOrEmpty(t.after) && !_pressed.Contains(t.after)) return "这条还压着，先把前面那条问实。";
        if (t.k == "case" && !HasNeed(t)) return "空口问不出来，得先有凭据。";
        return null;
    }

    /// <summary>7×9 的小锁：锁住的话题只用它表示，不用文字。</summary>
    void DrawLock(int x, int y, Color c)
    {
        _sb.Draw(_px, new Rectangle(x + 1, y, 5, 1), c);
        _sb.Draw(_px, new Rectangle(x + 1, y + 1, 1, 2), c);
        _sb.Draw(_px, new Rectangle(x + 5, y + 1, 1, 2), c);
        _sb.Draw(_px, new Rectangle(x, y + 3, 7, 5), c);
        _sb.Draw(_px, new Rectangle(x + 3, y + 4, 1, 3), new Color(24, 20, 16));
    }

    /// <summary>“递给他”那一行右侧的金色小方点，比“递出去”三个字安静。</summary>
    void DrawGiveMark(int x, int y, Color c)
    {
        _sb.Draw(_px, new Rectangle(x + 2, y, 3, 3), c);
        _sb.Draw(_px, new Rectangle(x, y + 2, 3, 3), c);
        _sb.Draw(_px, new Rectangle(x + 4, y + 2, 3, 3), c);
        _sb.Draw(_px, new Rectangle(x + 2, y + 4, 3, 3), c);
    }

    /// <summary>室内：墙根的压暗、四边的暗角。让屋子看起来是围起来的，不是一张平铺的木板。</summary>
    void DrawRoomAir()
    {
        if (!_map.IsRoom) return;
        for (int i = 0; i < 56; i++)
        {
            int a = (int)(92 * MathF.Pow(1f - i / 56f, 1.6f));
            if (a <= 0) continue;
            _sb.Draw(_px, new Rectangle(0, i, VW, 1), new Color(6, 6, 8, a));
        }
        for (int i = 0; i < 26; i++)
        {
            int a = (int)(70 * MathF.Pow(1f - i / 26f, 1.5f));
            if (a <= 0) continue;
            _sb.Draw(_px, new Rectangle(0, i, 1, VH), new Color(5, 5, 7, a));
            _sb.Draw(_px, new Rectangle(VW - 1 - i, 0, 1, VH), new Color(5, 5, 7, a));
            _sb.Draw(_px, new Rectangle(0, VH - 1 - i, VW, 1), new Color(5, 5, 7, a));
        }
    }

    void DrawHud()
    {
        if (!PixelFont.Ready) return;
        if (_prologue) { DrawPrologue(); return; }
        if (_cutKey != null) { DrawCut(); return; }
        if (_showEnding) { DrawEnding(); return; }

        string title = SceneTitle();
        int tw = PixelFont.Measure(title);
        _sb.Draw(_px, new Rectangle(8, 8, tw + 12, 20), new Color(0, 0, 0, (int)(150 * 0.75f)));
        PixelFont.Draw(_sb, title, 14, 11, new Color(246, 238, 222));

        string sub = "第一夜 · " + NightClock + (_scene == "island" ? (TideLow ? "　潮位·退" : "　潮位·涨") : "");
        int sw = PixelFont.Measure(sub);
        _sb.Draw(_px, new Rectangle(8, 28, sw + 12, 18), new Color(0, 0, 0, 110));
        PixelFont.Draw(_sb, sub, 14, 30, new Color(206, 186, 140));

        if (_evidence.Count > 0)
        {
            string ab = "R 回溯   C 共鸣   Q 扫描   G 重影";
            int aw2 = PixelFont.Measure(ab);
            _sb.Draw(_px, new Rectangle(8, VH - 28, aw2 + 12, 18), new Color(0, 0, 0, 120));
            PixelFont.Draw(_sb, ab, 14, VH - 26, new Color(176, 194, 210));
        }
        else
        {
            string ab = HintText("WASD 走   空格 走近看");
            int aw2 = PixelFont.Measure(ab);
            int hy = _touchMode ? VH - 128 : VH - 26;
            _sb.Draw(_px, new Rectangle(8, hy - 2, aw2 + 12, 18), new Color(0, 0, 0, 120));
            PixelFont.Draw(_sb, ab, 14, hy, new Color(208, 196, 170));
        }

        if (_showCase) { DrawCase(); return; }
        if (_quizOpen) { DrawQuiz(); return; }
        if (_openObj != null) { DrawOpen(); return; }
        if (_talkNpc != null) { DrawTalk(); return; }

        if (_itemT > 0f && !string.IsNullOrEmpty(_itemToast) && PixelFont.Ready)
        {
            int tw2 = PixelFont.Measure(_itemToast);
            _sb.Draw(_px, new Rectangle(VW / 2 - tw2 / 2 - 6, VH - 54, tw2 + 12, 18), new Color(12, 12, 10, 190));
            PixelFont.Draw(_sb, _itemToast, VW / 2 - tw2 / 2, VH - 52, new Color(232, 208, 150));
        }

        string line = SceneNarration();
        if (_bubbleText != null) { DrawBubble(); }
        else if (line.Length > 0 && !_narrOff && _narrT > 0)
        {
            var lines = PixelFont.Wrap(line, 430);
            int bw = 0;
            foreach (var l in lines) bw = Math.Max(bw, PixelFont.Measure(l));
            bw = Math.Min(452, bw + 20);
            int h = 10 + lines.Count * 15;
            int top = 302 - h;
            float fade = MathF.Min(1f, (float)_narrT * 0.6f);     // 最后两秒淡下去，不是啪一下消失
            int ba = (int)(188 * fade);
            _sb.Draw(_px, new Rectangle(24, top, bw, h), new Color(10, 9, 8, ba));
            _sb.Draw(_px, new Rectangle(24, top, 2, h), new Color(196, 162, 96, (int)(210 * fade)));
            for (int i = 0; i < lines.Count; i++)
                PixelFont.Draw(_sb, lines[i], 34, top + 5 + i * 15, new Color(238, 230, 212) * fade);
        }

        // 近旁名牌：靠近才显示，别把整屏写满
        foreach (var (id, pos) in _npcs)
        {
            if (!Interact.Npcs.TryGetValue(id, out var npc)) continue;
            float d = Vector2.Distance(_heroPos, pos);
            if (d > 132f) continue;
            int nx = (int)pos.X - (int)_cam.X;
            int ny = (int)pos.Y - (int)_cam.Y - 60;
            int nw = PixelFont.Measure(npc.Name);
            _sb.Draw(_px, new Rectangle(nx - nw / 2 - 3, ny - 2, nw + 6, 15), new Color(0, 0, 0, 140));
            PixelFont.Draw(_sb, npc.Name, nx - nw / 2, ny, new Color(240, 228, 200));
        }

        if (_bubbleText == null)
        {
            string near = null;
            foreach (var (id, pos) in _npcs)
                if (Vector2.Distance(_heroPos, pos) < 72f && Interact.Npcs.TryGetValue(id, out var n0))
                    near = n0.Name;
            string hint = near != null ? HintText($"空格 问 {near}")
                : Stage switch
                {
                    0 => HintText("先看遗体 · 空格 看"),
                    1 => "用 R/C/Q/G 拿关键证物",
                    2 => "找人问话 · 对质满 4 条",
                    _ => HintText("J 案卷 · Enter 交卷")
                };
            int hw = PixelFont.Measure(hint);
            PixelFont.DrawOutline(_sb, hint, 632 - hw, _touchMode ? 302 : 340, new Color(224, 208, 168), new Color(0, 0, 0, 200));
        }
    }

    /// <summary>礁群整群画一张：洪泛取出连成片的 k 格，按群外框选图，不再逐格拼方块。</summary>
    void DrawReefs(int cx, int cy, int x0, int y0, int x1, int y1)
    {
        var seen = new HashSet<(int, int)>();
        for (int y = y0; y < y1; y++)
        {
            for (int x = x0; x < x1; x++)
            {
                if (_map.At(x, y) != 'k' || seen.Contains((x, y))) continue;
                var q = new Queue<(int, int)>();
                q.Enqueue((x, y));
                seen.Add((x, y));
                int bx0 = x, bx1 = x, by0 = y, by1 = y;
                while (q.Count > 0)
                {
                    var p = q.Dequeue();
                    bx0 = Math.Min(bx0, p.Item1); bx1 = Math.Max(bx1, p.Item1);
                    by0 = Math.Min(by0, p.Item2); by1 = Math.Max(by1, p.Item2);
                    foreach (var d in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
                    {
                        var n = (p.Item1 + d.Item1, p.Item2 + d.Item2);
                        if (_map.At(n.Item1, n.Item2) == 'k' && seen.Add(n)) q.Enqueue(n);
                    }
                }
                int bw = bx1 - bx0 + 1, bh = by1 - by0 + 1;
                string key = bw >= bh * 1.3f
                    ? "reef_d"
                    : new[] { "reef_a", "reef_b", "reef_c" }[Math.Abs(bx0 * 5 + by0 * 7) % 3];
                var tex = Px.Get(Px.Tiles, key);
                if (tex == null) continue;
                int px = bx0 * T - cx + (bw * T - tex.Width) / 2;
                int py = by0 * T - cy + bh * T - tex.Height + 8;
                _sb.Draw(tex, new Rectangle(px, py, tex.Width, tex.Height), _tint);
            }
        }
    }

    static readonly (int x, int y)[] Chimneys = { (36, 17), (48, 17), (60, 17) };

    static bool c_is_wall(string n) => n != null && n.StartsWith("wall") && n != "wall_top" && n != "wall_eave";

    void DrawWorld()
    {
        var cam = _cam;
        int cx = (int)cam.X, cy = (int)cam.Y;
        int x0 = Math.Max(0, cx / T - 1);
        int y0 = _map.IsRoom ? cy / T - 1 : Math.Max(0, cy / T - 1);
        int x1 = Math.Min(_map.W, x0 + VW / T + 3);
        int y1 = Math.Min(_map.H, y0 + VW / T + 3);
        y1 = Math.Min(_map.H, y0 + VH / T + 3);

        // 室内：地图上方的加高墙、天花板横梁、挂画线、壁柱
        if (_map.IsRoom)
            for (int y = Math.Max(-RoomWallUp, y0); y < 0; y++)
                for (int x = x0; x < x1; x++)
                {
                    string wn = x == 0 ? "wall_left" : x >= _map.W - 1 ? "wall_right" : "wall_wood";
                    var wt = Px.Get(Px.Tiles, wn);
                    if (wt == null) continue;
                    var wc = new Color((int)(_tint.R * 0.70f), (int)(_tint.G * 0.74f), (int)(_tint.B * 0.86f));
                    int px = x * T - cx, py = y * T - cy;
                    _sb.Draw(wt, new Rectangle(px, py, T, T), wc);
                    if (y == -RoomWallUp)
                    {
                        // 天花板：压一条梁，梁下留一道受光
                        _sb.Draw(_px, new Rectangle(px, py, T, 7), new Color(20, 14, 10, 255));
                        _sb.Draw(_px, new Rectangle(px, py + 7, T, 2), new Color(96, 72, 50, 150));
                    }
                    if (y == -1)
                    {
                        // 挂画线：墙腰上一道浅木条，把两段墙分开
                        _sb.Draw(_px, new Rectangle(px, py + T - 5, T, 2), new Color(126, 96, 66, 190));
                        _sb.Draw(_px, new Rectangle(px, py + T - 3, T, 1), new Color(30, 22, 16, 190));
                    }
                    // 壁柱：每六格一根，打断一整面木板
                    if (x > 0 && x < _map.W - 1 && x % 6 == 3)
                    {
                        _sb.Draw(_px, new Rectangle(px + 10, py, 12, T), new Color(40, 28, 20, 120));
                        _sb.Draw(_px, new Rectangle(px + 10, py, 2, T), new Color(18, 12, 9, 170));
                        _sb.Draw(_px, new Rectangle(px + 20, py, 2, T), new Color(140, 108, 76, 110));
                    }
                }

        for (int y = Math.Max(0, y0); y < y1; y++)
        {
            for (int x = x0; x < x1; x++)
            {
                // 灯座：整块铁板一次画完，别一格一格铺
                char c2 = _map.At(x, y);
                if (_map.IsRoom && c2 == '%')
                {
                    int lx0 = x, ly0 = y, lx1 = x, ly1 = y;
                    for (int yy = 0; yy < _map.H; yy++)
                        for (int xx = 0; xx < _map.W; xx++)
                            if (_map.At(xx, yy) == '%')
                            {
                                lx0 = Math.Min(lx0, xx); lx1 = Math.Max(lx1, xx);
                                ly0 = Math.Min(ly0, yy); ly1 = Math.Max(ly1, yy);
                            }
                    var lb = Px.Get(Px.Tiles, "lampbase");
                    if (lb != null && y == ly0 && x == lx0)
                        _sb.Draw(lb, new Rectangle(lx0 * T - cx, ly0 * T - cy,
                            (lx1 - lx0 + 1) * T, (ly1 - ly0 + 1) * T), Color.White);
                }
                var name = Terrain.TileName(_map, x, y, _tt, out _);
                if (name == null) continue;
                var tex = Px.Get(Px.Tiles, name);
                if (tex == null) { _missing.Add(name); continue; }
                // 室内：墙比地板暗且偏冷，墙地才分得开
                var tc = _tint;
                if (_map.IsRoom && name != null && name.StartsWith("wall"))
                    tc = new Color((int)(_tint.R * 0.70f), (int)(_tint.G * 0.74f), (int)(_tint.B * 0.86f));
                else if (_map.IsRoom && name == "floor_stone")
                    // 机房石板：压暗一点、偏土，别像公厕瓷砖
                    tc = new Color((int)(_tint.R * 0.86f), (int)(_tint.G * 0.82f), (int)(_tint.B * 0.74f));
                else if (_map.IsRoom && name != null && name.StartsWith("floor"))
                    // 地板压成暖木色：原来偏蓝，像浴室
                    tc = new Color((int)(_tint.R * 0.96f), (int)(_tint.G * 0.78f), (int)(_tint.B * 0.60f));
                _sb.Draw(tex, new Rectangle(x * T - cx, y * T - cy, T, T), tc);
                // 水面：两道随时间滑动的碎光，夜里才显得出潮气
                if (_map.At(x, y) == '~')
                {
                    int hx = Math.Abs(x * 13 + y * 29);
                    for (int k = 0; k < 2; k++)
                    {
                        float ph = (float)_tt * (0.55f + 0.13f * k) + hx * 0.37f + k * 2.1f;
                        int wy = (int)((MathF.Sin(ph) * 0.5f + 0.5f) * (T - 6)) + 3;
                        int wx = (int)((MathF.Sin(ph * 0.7f + 1.3f) * 0.5f + 0.5f) * (T - 12)) + 2;
                        int len = 5 + (int)((MathF.Sin(ph * 1.9f) * 0.5f + 0.5f) * 7);
                        int a = (int)(46 + 40 * (MathF.Sin(ph * 2.3f) * 0.5f + 0.5f));
                        _sb.Draw(_px, new Rectangle(x * T - cx + wx, y * T - cy + wy, len, 1), new Color(196, 214, 236, a));
                    }
                }
                if (_map.IsRoom && c_is_wall(name) && x > 0 && x < _map.W - 1 && x % 6 == 3)
                {
                    int px = x * T - cx, py = y * T - cy;
                    _sb.Draw(_px, new Rectangle(px + 10, py, 12, T), new Color(40, 28, 20, 120));
                    _sb.Draw(_px, new Rectangle(px + 10, py, 2, T), new Color(18, 12, 9, 170));
                    _sb.Draw(_px, new Rectangle(px + 20, py, 2, T), new Color(140, 108, 76, 110));
                }
                // 最前排：越往下越暗，把地板收进屋檐的影子里
                if (_map.IsRoom && y >= _map.FrontY)
                {
                    int fy2 = y * T - cy;
                    int k2 = Math.Min(4, y - _map.FrontY);
                    _sb.Draw(_px, new Rectangle(x * T - cx, fy2, T, T),
                        new Color((byte)10, (byte)7, (byte)5, (byte)(40 + k2 * 26)));
                }
                // 室内地板：压一层碎颗粒，把那圈砖缝盖掉
                if (_map.IsRoom && (c2 == 'F' || c2 == '_' || c2 == 'f' || c2 == '.'))
                {
                    int fx = x * T - cx, fy = y * T - cy;
                    int hv3 = Math.Abs(x * 59 + y * 31 + 7);
                    _sb.Draw(_px, new Rectangle(fx, fy, T, T),
                        new Color((byte)24, (byte)20, (byte)18, (byte)(8 + hv3 % 7)));
                    for (int d = 0; d < 3; d++)
                    {
                        int dx = hv3 * (d + 3) % T - 2, dy = hv3 / (d + 2) % T - 2;
                        _sb.Draw(_px, new Rectangle(fx + dx, fy + dy, 2, 1),
                            new Color((byte)46, (byte)38, (byte)32, (byte)(30 + (hv3 + d) % 26)));
                    }
                    if (hv3 % 6 == 0)
                        _sb.Draw(_px, new Rectangle(fx + hv3 % 20, fy + hv3 % 24, 3, 2),
                            new Color((byte)18, (byte)15, (byte)13, (byte)40));
                }
                // 栈桥：给木板边缘一圈厚度和立柱，不然一条棕色带子贴在海上像堵墙
                if (_scene == "island" && (c2 == '=' || c2 == 'd'))
                {
                    int px3 = x * T - cx, py3 = y * T - cy;
                    bool westWater = _map.At(x - 1, y) != '=' && _map.At(x - 1, y) != 'd';
                    bool eastWater = _map.At(x + 1, y) != '=' && _map.At(x + 1, y) != 'd';
                    if (westWater)
                    {
                        _sb.Draw(_px, new Rectangle(px3, py3, 4, T), new Color(38, 28, 20, 210));
                        _sb.Draw(_px, new Rectangle(px3 + 4, py3, 2, T), new Color(124, 96, 62, 170));
                    }
                    if (eastWater)
                    {
                        _sb.Draw(_px, new Rectangle(px3 + T - 4, py3, 4, T), new Color(30, 22, 16, 200));
                        _sb.Draw(_px, new Rectangle(px3 + T - 6, py3, 2, T), new Color(110, 84, 54, 150));
                    }
                    // 立柱：每四格一对，插进水里
                    if (y % 4 == 0 && westWater)
                    {
                        _sb.Draw(_px, new Rectangle(px3 - 2, py3 + 16, 6, 22), new Color(26, 19, 14, 190));
                        _sb.Draw(_px, new Rectangle(px3 - 1, py3 + 16, 2, 20), new Color(78, 58, 40, 150));
                    }
                    if (y % 4 == 0 && eastWater)
                    {
                        _sb.Draw(_px, new Rectangle(px3 + T - 4, py3 + 16, 6, 22), new Color(26, 19, 14, 190));
                        _sb.Draw(_px, new Rectangle(px3 + T - 3, py3 + 16, 2, 20), new Color(78, 58, 40, 150));
                    }
                }
                // 墙脚压一条深色踢脚线：墙与地板不靠颜色也能分清
                if (_map.IsRoom && name.StartsWith("wall") && name != "wall_top" && name != "wall_eave")
                {
                    var below = Terrain.TileName(_map, x, y + 1, _tt, out _);
                    if (below != null && below.StartsWith("floor"))
                        _sb.Draw(_px, new Rectangle(x * T - cx, y * T - cy + T - 3, T, 3), new Color(26, 20, 16, 210));
                }
            }
        }

        // 礁石滩：不规则地表盖在平铺地砖上，格子接缝就没了
        if (_shore != null)
            _sb.Draw(_shore, new Rectangle(-cx, -cy, _shore.Width, _shore.Height), _tint);

        // 海面：一层慢涌、一层碎浪。水格不再是一块死蓝
        if (_scene == "island")
        {
            for (int y = y0; y < y1; y++)
            {
                for (int x = x0; x < x1; x++)
                {
                    if (_map.At(x, y) != '~') continue;
                    int sx2 = x * T - cx, sy2 = y * T - cy;
                    int hv = Math.Abs(x * 41 + y * 67 + 13);
                    // 慢涌：一格一道，整体随潮位上下挪一两像素
                    int ph = (int)((_tt * 0.9f + hv * 0.13f) % 1f * T);
                    int swell = 3 + (hv % 4);
                    _sb.Draw(_px, new Rectangle(sx2, sy2 + ph, T, swell),
                        new Color(132, 158, 184, 16));
                    _sb.Draw(_px, new Rectangle(sx2 + 2, sy2 + ph, T - 6, 1),
                        new Color(168, 192, 214, 30));
                    // 碎浪：隔几格一道短亮线，横着慢慢推
                    if (hv % 5 == 0)
                    {
                        int off = (int)((_tt * 11f + hv % 23) % (T + 26)) - 18;
                        _sb.Draw(_px, new Rectangle(sx2 + off, sy2 + 6 + (hv % 7) * 3, 9 + hv % 7, 1),
                            new Color(196, 214, 232, 44));
                    }
                }
            }
        }

        // 村口地表：整张烘好的草/土/沙，盖掉平铺地砖的格子
        if (_villageGround != null)
            _sb.Draw(_villageGround, new Rectangle(-cx, -cy, _map.W * T, _map.H * T), _tint);

        DrawReefs(cx, cy, x0, y0, x1, y1);

        if (_scene == "village")
        {
            var ch = Px.Get(Px.Decor, "chimney");
            if (ch != null)
                foreach (var (px, py) in Chimneys)
                    _sb.Draw(ch, new Rectangle(px * T - cx + 2, py * T - cy, 28, 52), _tint);
        }

        for (int y = y0; y < y1; y++)
        {
            for (int x = x0; x < x1; x++)
            {
                char c = _map.At(x, y);
                if (c == 'T')
                {
                    var use = Px.Get(Px.Decor, "tree" + (Math.Abs(x * 5 + y * 3) % 3))
                              ?? Px.Get(Px.Tiles, "tree0");
                    if (use != null)
                    {
                        // 树影：贴地一团，别让树像贴纸
                        _sb.Draw(_px, new Rectangle(x * T - cx + 3, y * T - cy + T - 7, T - 6, 5), new Color(0, 0, 0, 62));
                        _sb.Draw(_px, new Rectangle(x * T - cx + 8, y * T - cy + T - 9, T - 16, 5), new Color(0, 0, 0, 46));
                        _sb.Draw(use, new Rectangle(x * T - cx, y * T - 64 - cy, T, 96), _tint);
                    }
                }
                else if (c == 'L')
                {
                    var lamp = Px.Get(Px.Tiles, "lamp");
                    if (lamp != null)
                        _sb.Draw(lamp, new Rectangle(x * T - cx, y * T - 32 - cy, T, 64), _tint);
                }
            }
        }

        // 家具：地毯类先铺地，solid 的稍后按 y 排
        foreach (var pr in Props.All)
        {
            if (pr.room != _map.Name || pr.solid) continue;
            var t = Px.Get(Px.Props, pr.kind);
            if (t == null) continue;
            DrawProp(pr, t, cx, cy);
        }

        // 现场物件（证物/家具/生活物）：先收起来，跟人、家具一起按底边排深度，
        // 否则像遗体这种躺在椅子上的，会被桌子和椅子盖掉半个身子。
        var objs = new List<(float y, ObjDef o)>();
        foreach (var o in Data.Objects)
        {
            if (o.area != _map.Name) continue;
            if (o.pos == null || o.pos.Length < 2) continue;
            if (o.tide == "low" && !TideLow) continue;    // 涨潮就沉回水里
            objs.Add(((o.pos[1] + 1) * T, o));
        }
        objs.Sort((x, y) => x.y.CompareTo(y.y));

        void DrawObj(ObjDef o)
        {
            var tex = Px.Get(Px.Objs, ObjKind(o.kind)) ?? Px.Get(Px.Props, o.kind);
            if (tex == null)
            {
                // 没有贴图的生活物：只在近处亮一颗小点，提示可查看
                int mx = o.pos[0] * T - cx + T / 2, my = o.pos[1] * T - cy + T - 6;
                float dd = Vector2.Distance(_heroPos, new Vector2(o.pos[0] * T + T / 2, o.pos[1] * T + T / 2));
                if (dd < 110f)
                {
                    int al = (int)(110 + 90 * MathF.Sin((float)_tt * 2.2f + o.pos[0]));
                    _sb.Draw(_px, new Rectangle(mx - 2, my - 2, 5, 4), new Color(232, 202, 140, Math.Clamp(al, 60, 190)));
                }
                return;
            }
            int ox = o.pos[0] * T - cx;
            int oy = o.pos[1] * T - cy;
            float ds = Depth.Scale((o.pos[1] + 1) * T, cy, VH);
            bool anomaly = _map.Name == "room_office"
                && (ObjKind(o.kind) == "corpse" || o.kind == "chair" || o.kind == "watch" || o.kind == "windowbar");
            float k = anomaly ? 1.5f : 1.18f;
            int w = Math.Max(4, (int)(tex.Width * ds * k)), hh = Math.Max(4, (int)(tex.Height * ds * k));
            var dst = new Rectangle(ox + T / 2 - w / 2, oy + T - hh, w, hh);
            // 遗体：压低几像素，坐在桌前而不是被桌沿压住头
            if (ObjKind(o.kind) == "corpse") dst.Y += 7;
            _sb.Draw(_px, new Rectangle(dst.X + 2, dst.Bottom - 3, w - 4, 3), new Color(0, 0, 0, 70));
            _sb.Draw(tex, dst, _tint * Depth.Alpha((o.pos[1] + 1) * T, cy, VH));
        }

        // 土路装饰：石子、水渍、脚印，让路面不像一块色板
        if (!_map.IsRoom)
        {
            for (int y = y0; y < y1; y++)
            {
                for (int x = x0; x < x1; x++)
                {
                    if (_map.At(x, y) != ',') continue;
                    int hv = Math.Abs(x * 53 + y * 97 + 7);
                    if (hv % 4 != 0) continue;
                    string[] pool = { "pebble", "stain", "foot", "pebble", "chips" };
                    var d = Px.Get(Px.Decor, pool[hv % pool.Length]);
                    if (d != null)
                        _sb.Draw(d, new Rectangle(x * T - cx, y * T - cy, T, T), _tint);
                }
            }
        }

        // 草地装饰：稀疏草簇/石子，只在草格
        if (!_map.IsRoom)
        {
            for (int y = y0; y < y1; y++)
            {
                for (int x = x0; x < x1; x++)
                {
                    if (_map.At(x, y) != '.') continue;
                    int hv = Math.Abs(x * 37 + y * 61 + 11);
                    if (hv % 3 != 0) continue;            // 三格里撒一簇，别整片均匀
                    var d = Px.Get(Px.Decor, "tuft" + (hv % 3));
                    if (d != null)
                    {
                        int ox = (hv / 3) % 9 - 4, oy = (hv / 7) % 5 - 3;   // 错开格心，打散瓦片格
                        _sb.Draw(d, new Rectangle(x * T - cx + ox, y * T - cy + oy, T, T),
                            _tint * (0.94f + (hv % 4) * 0.03f));
                    }
                }
            }
        }

        // 海面浪线：礁石滩的水格上撒几道浪，别是一整片空灰
        if (_scene == "island")
        {
            for (int y = y0; y < y1; y++)
            {
                for (int x = x0; x < x1; x++)
                {
                    if (_map.At(x, y) != '~') continue;
                    int hv = Math.Abs(x * 47 + y * 71 + 3);
                    if (hv % 6 != 0) continue;
                    var wv = Px.Get(Px.Decor, "wave");
                    if (wv != null)
                        _sb.Draw(wv, new Rectangle(x * T - cx, y * T - cy + (hv % 5) * 3, T, 16),
                            _tint * 0.9f);
                }
            }
        }

        // 房子贴地：墙脚下压一条影，屋子不飘
        for (int y = y0; y < y1; y++)
        {
            for (int x = x0; x < x1; x++)
            {
                char c = _map.At(x, y);
                if (c != '#' && c != 'w' && c != 'D') continue;
                char dn = _map.At(x, y + 1);
                if (dn == '#' || dn == 'w' || dn == 'D') continue;
                int sx0 = x * T - cx, sy0 = (y + 1) * T - cy;
                _sb.Draw(_px, new Rectangle(sx0, sy0 - 3, T, 3), new Color(0, 0, 0, 60));
                _sb.Draw(_px, new Rectangle(sx0 + 2, sy0, T - 4, 3), new Color(0, 0, 0, 40));
            }
        }

        // 实体家具：按底边 y 与人物一起排序
        var furn = new List<(float y, PropDef p)>();
        foreach (var pr in Props.All)
        {
            if (pr.room != _map.Name || !pr.solid) continue;
            furn.Add(((pr.y + pr.h) * T, pr));
        }
        furn.Sort((a, b) => a.y.CompareTo(b.y));

        var list = new List<(float y, string id, Vector2 pos, bool walk, double anim, Vector2 face, float dist)>
        {
            (_heroPos.Y, "player", _heroPos, _walking, _anim, _face, _walkDist)
        };
        foreach (var n in _npcs)
        {
            bool moving = _npcMove.TryGetValue(n.id, out var mv2) && mv2;
            Vector2 face;
            if (moving && _npcDir.TryGetValue(n.id, out var dir0)) face = dir0;
            else
            {
                face = _heroPos - n.pos;
                if (face.Length() >= 260f) face = new Vector2(0, 1);
            }
            int breathe = moving ? 0 : (int)MathF.Round(MathF.Sin((float)_tt * 1.6f + n.id.Length * 0.7f));
            _npcDist.TryGetValue(n.id, out var nd);
            list.Add((n.pos.Y, n.id, n.pos - new Vector2(0, breathe), moving, moving ? _tt * 3.0 : 0, face, nd));
        }
        list.Sort((a, b) => a.y.CompareTo(b.y));

        var fg = Foreground.Items(_map.Name);
        Foreground.SortByDepth(fg);
        int gi = 0;

        int fi = 0, oi = 0;
        foreach (var a in list)
        {
            while (gi < fg.Count && fg[gi].BaseY(T) <= a.y)
            {
                Foreground.Draw(_sb, _px, fg[gi], cx, cy, _tint);
                gi++;
            }
            while (fi < furn.Count && furn[fi].y <= a.y)
            {
                var pr = furn[fi].p;
                var ft = Px.Get(Px.Props, pr.kind);
                if (ft != null) DrawProp(pr, ft, cx, cy);
                fi++;
            }
            while (oi < objs.Count && objs[oi].y <= a.y)
            {
                DrawObj(objs[oi].o);
                oi++;
            }
            var tex = Px.Get(Px.Chars, a.id);
            if (tex == null) continue;
            int row;
            if (MathF.Abs(a.face.X) > MathF.Abs(a.face.Y) * 0.9f) row = a.face.X < 0 ? 2 : 3;
            else row = a.face.Y < -0.2f ? 1 : 0;
            // 走路帧按走过的距离推：站住不动帧就不动，脚不会在原地打滑
            int col = a.walk ? (int)(a.dist / FrameStep) % 4 : 0;

            int sx = (int)a.pos.X - cx;
            int sy = (int)a.pos.Y - cy;

            // 贴脚投影：压在脚底那一行上，不是压在格心
            var sh = GroundShadow(a.pos);
            _sb.Draw(_px, new Rectangle(sx - 11, sy - 4, 22, 5), new Color(sh, 95));
            _sb.Draw(_px, new Rectangle(sx - 7, sy - 3, 15, 4), new Color(sh, 145));
            _sb.Draw(_px, new Rectangle(sx - 4, sy - 2, 9, 3), new Color(sh, 180));

            // 接地：按这一帧实测的脚底行对齐到 a.pos，不是按 64 框底部对齐
            int bob = a.walk ? (int)MathF.Round(MathF.Sin((float)(a.anim * 6.283)) * 1.2f) : 0;
            float ds2 = Depth.Scale(a.pos.Y, cy, VH);
            // v29：帧表现在是 128×128（单帧 32，1:1 真像素），按 32 画，屏幕上不再出现 2×2 色块
            int dw = Math.Max(8, (int)MathF.Round(32 * ds2)), dh = Math.Max(8, (int)MathF.Round(32 * ds2));
            int foot = FootRow(tex, a.id, row, col);
            int footOff = (int)MathF.Round((31 - foot) * (dh / 32f));
            _sb.Draw(tex, new Rectangle(sx - dw / 2, sy - dh + footOff + bob, dw, dh),
                     new Rectangle(col * 32, row * 32, 32, 32),
                     _tint * Depth.Alpha(a.pos.Y, cy, VH));
        }
        for (; fi < furn.Count; fi++)
        {
            var pr = furn[fi].p;
            var ft = Px.Get(Px.Props, pr.kind);
            if (ft != null) DrawProp(pr, ft, cx, cy);
        }
        for (; oi < objs.Count; oi++) DrawObj(objs[oi].o);
        // 剩下的前景（底边比所有人都靠下）：盖在人身上
        for (; gi < fg.Count; gi++)
            Foreground.Draw(_sb, _px, fg[gi], cx, cy, _tint);

        DrawNpcLabels(cx, cy);
        DrawVillageMood(cx, cy, x0, y0, x1, y1);
        DrawDrift();
    }
}
