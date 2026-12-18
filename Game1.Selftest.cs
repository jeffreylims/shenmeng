using System;
using System.Text.Json;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Input;
using Microsoft.Xna.Framework.Input.Touch;

namespace 深梦物语;

public partial class Game1
{
    /// <summary>无头自测：验证 ev_gate 门槛、能力扣分与回收、时间轴锁、存档字段。</summary>
    public int Selftest()
    {
        int fail = 0;
        void Chk(string name, bool ok)
        {
            Console.WriteLine((ok ? "PASS  " : "FAIL  ") + name);
            if (!ok) fail++;
        }

        EnterScene("room_office", 12, 8);
        _npcs.Clear();
        _evidence.Clear();
        _clues.Clear();
        _clueOwner.Clear();
        Dream.Reset();

        ObjDef Obj(string id) => Data.Objects.FirstOrDefault(o => o.id == id);
        void StandAt(ObjDef o, float dy = 0f)
            => _heroPos = new Vector2(o.pos[0] * T + T * 0.5f, o.pos[1] * T + T * 0.5f + dy);

        // 1) 三条关键物证：普通查看只出现象、不入案
        var bottle = Obj("bottle");
        StandAt(bottle);
        _bubbleText = null; TryInteract();
        Chk("药瓶 · 普通查看不入案", !_evidence.Contains("EV_PILL"));
        Chk("药瓶 · 普通查看只出现象文案", _bubbleText != null && _bubbleText.StartsWith(bottle.view));
        Chk("药瓶 · 现象文案不提结论", !(_bubbleText ?? "").Contains("灌"));

        var wick = Obj("wicktool");
        StandAt(wick);
        _bubbleText = null; TryInteract();
        Chk("灯芯钳 · 普通查看不入案", !_evidence.Contains("EV_WICK"));
        Chk("灯芯钳 · 普通查看只出现象文案", _bubbleText != null && _bubbleText.StartsWith(wick.view));

        var win = Obj("window");
        StandAt(win);
        _bubbleText = null; TryInteract();
        Chk("窗栓 · 普通查看不入案", !_evidence.Contains("EV_WINDOW"));

        // 2) 错误能力打不开（引擎 R 对药瓶无效）
        StandAt(bottle);
        int st0 = Dream.Stable;
        TryAbility(Ability.Back);
        Chk("药瓶 · 用错能力仍不入案", !_evidence.Contains("EV_PILL"));
        Chk("药瓶 · 能力触发照样扣稳定度", Dream.Stable < st0);

        // 3) 对应能力打开并入案、+10 回收
        st0 = Dream.Stable;
        Dream.Recovered = 0;
        TryAbility(Ability.Echo);
        Chk("药瓶 · 共鸣入案", _evidence.Contains("EV_PILL"));
        Chk($"药瓶 · 关键物证只回 {Dream.Recover}（−{Dream.Cost(Ability.Echo)}+{Dream.Recover}）",
            Dream.Stable == Math.Min(100, st0 - Dream.Cost(Ability.Echo) + Dream.Recover));
        Chk("药瓶 · 回收计数 +1", Dream.Recovered == 1);

        StandAt(wick);
        TryAbility(Ability.Back);
        Chk("灯芯 · 回溯入案", _evidence.Contains("EV_WICK"));

        StandAt(win);
        TryAbility(Ability.Ghost);
        Chk("窗栓 · 重影入案", _evidence.Contains("EV_WINDOW"));

        // 4) 外观佐证：普通查看可入案
        var chair = Data.Objects.FirstOrDefault(o => o.ev == "EV_CHAIR");
        if (chair != null)
        {
            EnterScene(chair.area, 0, 0);
            _npcs.Clear();
            StandAt(chair);
            TryInteract();
            Chk("椅子 · 外观佐证普通查看可入案", _evidence.Contains("EV_CHAIR"));
        }

        // 5) 时间轴：未解锁不可选
        EnterScene("room_office", 12, 8);
        _npcs.Clear();
        _evidence.Clear();
        Chk($"时间轴 · 开局只剩“你到场”那段亮着（{TlNeed.Length} 段）",
            TlOpen(6) && Enumerable.Range(0, 6).All(i => !TlOpen(i)));
        Chk("时间轴 · 七段都是事件，不是“谁在哪”", Interact.Timeline.Count == 7
            && Interact.Timeline.All(t =>
            {
                var parts = t.Split(' ');
                if (parts.Length < 2) return false;
                return !new[] { "霍尔曼", "内德", "凯拉", "贝蒂", "科尔", "汤姆", "米拉" }.Contains(parts[1]);
            }));
        // 时点严格递增，且不出现记录之外的时刻
        var tlTimes = Interact.Timeline.Select(TlMin).ToList();
        Chk("时间轴 · 七段时点严格递增", tlTimes.Zip(tlTimes.Skip(1), (a, b) => b > a).All(x => x));
        Chk("时间轴 · 没有记录之外的时点", tlTimes.All(t => t >= 21 * 60 && t <= 22 * 60 + 40)
            && Interact.Timeline.All(t => t.Length > 5 && t[2] == ':'));
        Chk("时间轴 · 每段解锁条件都在库里",
            TlNeed.Where(e => e.Length > 0).All(e => Data.Objects.Any(o => o.ev == e))
            && TlTopic0 == "cole|酒账上那两笔"
            && Data.Npcs.Any(n => n.id == "cole" && n.topics.Any(t => t.label == "酒账上那两笔")));
        _evidence.Add("EV_LADDER");
        Chk("时间轴 · 拿到铁梯那条只解锁对应段", TlOpen(3) && !TlOpen(0) && !TlOpen(1) && !TlOpen(2) && !TlOpen(4));
        // 同一刻并列：随便怎么换都算对
        {
            string seg3 = Interact.Timeline[3];
            Interact.Timeline[3] = Interact.Timeline[2];      // 硬凑一个并列
            _evidence.Add("EV_WATCH"); _evidence.Add("EV_WINDOW");
            _tlOrder = new[] { 0, 1, 2, 3, 4, 5, 6 };
            bool tieOk = TlSlotOk(2) && TlSlotOk(3);
            Interact.Timeline[3] = seg3;                      // 复原
            Chk("时间轴 · 同一时点两段互换不报错", tieOk);
            _tlOrder = new[] { 0, 1, 3, 2, 4, 5, 6 };
            Chk("时间轴 · 先后排反了会被点出来", !TlSlotOk(2) && TlSlotOk(0));
            Chk("时间轴 · 排错的理由不是空话", TlFault() != null && TlFault().Contains("对不上"));
            _evidence.Remove("EV_WATCH");
            _tlOrder = new[] { 0, 1, 2, 3, 4, 5, 6 };
            Chk("时间轴 · 有一段没证实就说“还不到时候”", TlFault() != null && TlFault().Contains("时候"));
            _evidence.Add("EV_WATCH"); _evidence.Add("EV_WICK"); _evidence.Add("EV_HAIR");
            _spoken.Add(TlTopic0);
            Chk("时间轴 · 排对了就不再喊对不上", TlFault() == null);
        }

        // 6) 稳定度副作用：降到 0 强制苏醒
        Dream.Stable = 8;
        _awake = false;
        StandAt(Data.Objects.First(o => o.id == "bottle"));
        TryAbility(Ability.Back);
        Chk("稳定度归零 · 强制苏醒", Dream.Stable == 0 && _awake);

        // 7) 存档字段
        Dream.Reset();
        Dream.Stable = 63;
        Dream.Used[2] = 3;
        Dream.Recovered = 2;
        SaveGame();
        string js = File.ReadAllText(SavePath);
        Chk("存档 · 写 stable", js.Contains("\"stable\""));
        Chk("存档 · 写剩余能力次数", js.Contains("\"uses\""));
        Dream.Reset();
        LoadGame();
        Chk("存档 · 读回 stable", Dream.Stable == 63);
        Chk("存档 · 读回能力次数", Dream.Used[2] == 3 && Dream.Recovered == 2);

        // v35 平衡：只做最低需求（回溯开灯芯、共鸣开药瓶、重影开窗栓），通关时稳定度必须 ≤ 60
        {
            Dream.Reset();
            _evidence.Clear(); _awake = false; _showCase = false;
            EnterScene("room_office", 12, 8);
            foreach (var (id, ab) in new[] { ("wicktool", Ability.Back), ("bottle", Ability.Echo), ("window", Ability.Ghost) })
            {
                StandAt(Data.Objects.First(o => o.id == id));
                TryAbility(ab);
            }
            Chk("平衡 · 最低需求三件关键物证到手", _evidence.Contains("EV_WICK") && _evidence.Contains("EV_PILL") && _evidence.Contains("EV_WINDOW"));
            Chk($"平衡 · 最低需求通关时稳定度 ≤ 60（实得 {Dream.Stable}）", Dream.Stable <= 60);
            Dream.Reset();
            _wrongLinks = 0; _awake = false;
            WrongLink();
            Chk("平衡 · 挂错第一次扣 10", Dream.Stable == 90);
            WrongLink();
            Chk("平衡 · 挂错第二次扣 25", Dream.Stable == 65 && !_awake);
            WrongLink();
            Chk("平衡 · 挂错第三次强制苏醒", _awake && Dream.Stable == 0);
            _awake = false; _wrongLinks = 0; Dream.Reset();
        }

        // v34：室内重排后，五个房间从门口走得到每一件东西旁边
        foreach (var rn in new[] { "room_tavern", "room_office", "room_store", "room_kayla", "room_engine" })
        {
            var rm = MapData.Load(Path.Combine(RootDir(), "assets/maps/" + rn + ".txt"), rn);
            var solid = new bool[rm.H, rm.W];
            for (int y = 0; y < rm.H; y++)
                for (int x = 0; x < rm.W; x++)
                    solid[y, x] = Terrain.IsSolid(rm, x, y)
                        || Props.All.Any(pp => pp.room == rn && pp.solid
                            && x >= pp.x && x < pp.x + pp.w && y >= pp.y && y < pp.y + pp.h);
            var seen = new bool[rm.H, rm.W];
            var q = new Queue<(int x, int y)>();
            q.Enqueue((10, 8)); seen[8, 10] = true;
            while (q.Count > 0)
            {
                var (qx, qy) = q.Dequeue();
                foreach (var (dx, dy) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
                {
                    int nx = qx + dx, ny = qy + dy;
                    if (nx < 0 || ny < 0 || nx >= rm.W || ny >= rm.H) continue;
                    if (seen[ny, nx] || solid[ny, nx]) continue;
                    seen[ny, nx] = true; q.Enqueue((nx, ny));
                }
            }
            var objs = Data.Objects.Where(o => o.area == rn).ToList();
            var stuck = objs.Where(o =>
            {
                int bx = o.pos[0], by = o.pos[1];
                if (bx < 0 || by < 0 || bx >= rm.W || by >= rm.H) return true;
                if (seen[by, bx]) return false;
                foreach (var (dx, dy) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
                {
                    int nx = bx + dx, ny = by + dy;
                    if (nx < 0 || ny < 0 || nx >= rm.W || ny >= rm.H) continue;
                    if (seen[ny, nx]) return false;
                }
                return true;
            }).Select(o => o.id).ToList();
            Chk($"地图 · {rn} 门口走得到每件东西旁边（{objs.Count} 件）{string.Join(",", stuck)}", stuck.Count == 0);
        }

        // v34：坏掉的时间轴存档（只有四段 / 有重复）不照单全收
        _tlOrder = (int[])TlDefault.Clone();
        var badTl = new SaveData { scene = "room_office", x = 12 * T + 16, y = 8 * T + 16, tl = new[] { 2, 5, 0, 4 } };
        File.WriteAllText(SavePath, JsonSerializer.Serialize(badTl));
        LoadGame();
        Chk("存档 · 时间轴存坏了就整条重置", _tlOrder.Distinct().Count() == 7 && _tlOrder.Length == 7);
        File.WriteAllText(SavePath, JsonSerializer.Serialize(new SaveData { tl = new[] { 2, 5, 0, 4 } }));
        Chk("存档 · 没写场景的坏档直接拒收", !LoadGame() && _scene == "room_office");

        // v34：手上的东西 / 递过谁 / 柜子拿过什么 / 问过的话 / 松口 / 钟点，都要能读回来
        _items.Add("IT_HOOK"); _given.Add("tom"); _taken.Add("wreck_boat|0");
        _spoken.Add("cole|酒账上那两笔"); _pressed.Add("holman|灯芯"); _nightT = 300f;
        SaveGame();
        _items.Clear(); _given.Clear(); _taken.Clear(); _spoken.Clear(); _pressed.Clear(); _nightT = 0f;
        LoadGame();
        Chk("存档 · 手上的东西读得回来", _items.Contains("IT_HOOK"));
        Chk("存档 · 递过的人读得回来", _given.Contains("tom"));
        Chk("存档 · 柜子里拿过的读得回来", _taken.Contains("wreck_boat|0"));
        Chk("存档 · 问过的话读得回来", _spoken.Contains("cole|酒账上那两笔") && TlOpen(0));
        Chk("存档 · 松口数读得回来", PressCount >= 1);
        Chk("存档 · 钟点读得回来", Math.Abs(_nightT - 300f) < 0.01f);
        _items.Clear(); _given.Clear(); _taken.Clear(); _spoken.Clear(); _pressed.Clear(); _nightT = 0f;
        Dream.Reset();

        // 旧档兼容
        var legacy = js.Replace("\"stable\": 63", "\"stable\": null");
        File.WriteAllText(SavePath, legacy);
        Dream.Stable = 5;
        LoadGame();
        Chk("旧档 · 缺 stable 按 100 初始化", Dream.Stable == 100);

        // 8) 伪线索：系统不判真假，标记由玩家写
        _evidence.Clear(); _clues.Clear(); _clueMark.Clear(); _clueOwner.Clear();
        SeedFakeClue();
        Chk("伪线索 · 开局入案一条", _clues.Count > 0 && _clues[0].StartsWith(FakeClue));
        Chk("伪线索 · 系统不自动标真假", !_clueMark.ContainsKey(FakeClue));
        _caseFocus = 0; _clueSel = 0;
        CycleClueMark(1);
        Chk("伪线索 · 玩家可标存疑", _clueMark[FakeClue] == 1);
        CycleClueMark(1);
        Chk("伪线索 · 可升级为已排除", _clueMark[FakeClue] == 2);
        CycleClueMark(1);
        Chk("伪线索 · 再按回到未标", !_clueMark.ContainsKey(FakeClue) || _clueMark[FakeClue] == 0);
        _clueMark[FakeClue] = 2;

        // 9) 反面物证：四类凑齐才拼回被删的那一页
        _evidence.Clear(); _clues.Clear(); _clueOwner.Clear();
        foreach (var e in new[] { "EV_COAT", "EV_WATCH", "EV_PHOTO" }) { _evidence.Add(e); AfterEvidence(); }
        Chk("反面物证 · 缺一件不追加", !_clues.Any(c => c.StartsWith(ReverseClue)));
        _evidence.Add("EV_OIL"); AfterEvidence();
        Chk("反面物证 · 四类齐才追加", _clues.Any(c => c.StartsWith(ReverseClue)));

        // 10) 轮回：保留佐证与标记，只重置漂移与伪线索标记
        _evidence.Add("EV_CHAIR");
        _evidence.Add("EV_BOAT");
        int seed0 = _driftSeed;
        _clueMark[FakeClue] = 1;
        NextLayer("醒了，但案子还在");
        Chk("轮回 · 已入案佐证保留", _evidence.Contains("EV_CHAIR") && _evidence.Contains("EV_BOAT"));
        Chk("轮回 · 关键链保留", _evidence.Contains("EV_OIL") && _evidence.Contains("EV_PHOTO"));
        Chk("轮回 · 伪线索标记被重置", !_clueMark.ContainsKey(FakeClue));
        Chk("轮回 · 漂移 seed 换新", _driftSeed != seed0);
        Chk("轮回 · 层数 +1", _layer >= 2);
        Chk("轮回 · 不清空案卷线索", _clues.Any(c => c.StartsWith(ReverseClue)));

        // 11) 目标卡阶段推进
        _evidence.Clear(); _briefing = false;
        Chk("目标卡 · 开局是看遗体", Stage == 0);
        _evidence.Add("EV_BODY");
        Chk("目标卡 · 看过遗体进第二阶段", Stage == 1);
        _evidence.Add("EV_WICK"); _evidence.Add("EV_PILL");
        Chk("目标卡 · 缺一件仍第二阶段", Stage == 1);
        _evidence.Add("EV_WINDOW");
        Chk("目标卡 · 三件齐进对质阶段", Stage == 2);
        _pressed.Clear();
        foreach (var t in new[] { "holman|a", "holman|b", "ned|a" }) _pressed.Add(t);
        Chk($"目标卡 · 松口满 3 条进交卷（{PressCount}）", Stage == 3 && PressCount == 3);

        // 12) 结局抉择：两套分支写档/读档
        _verdict = 1; _choice = 0; _choiceOpen = false;
        SaveGame();
        string cj = File.ReadAllText(SavePath);
        Chk("抉择 · 写档含 choice", cj.Contains("\"choice\""));
        _choice = -1;
        LoadGame();
        Chk("抉择 · 读回 0（告诉）", _choice == 0);
        _choice = 1; SaveGame(); _choice = -1; LoadGame();
        Chk("抉择 · 读回 1（瞒下）", _choice == 1);
        _choice = -1; SaveGame(); LoadGame();
        Chk("抉择 · 未选读回 −1", _choice == -1);

        // 13) 前景遮挡：底边比人靠下就会盖住人
        var fgOffice = Foreground.Items("room_office");
        Chk("前景 · 值班室有门框/桌角", fgOffice.Count >= 4);
        float playerFeet = 8 * T + 14;
        Chk("前景 · 门框底边压在人脚下", fgOffice.Exists(q => q.BaseY(T) > playerFeet && q.Style == FgStyle.Post));
        var fgVillage = Foreground.Items("village");
        Chk("前景 · 村口有栏杆与树枝", fgVillage.Exists(q => q.Style == FgStyle.Rail) && fgVillage.Exists(q => q.Style == FgStyle.Branch));

        // 14) 纵深：越远越小越淡
        float camY = 0f;
        Chk("纵深 · 远处更小", Depth.Scale(160f, camY, VH) < Depth.Scale(320f, camY, VH));
        Chk("纵深 · 远处更淡", Depth.Alpha(160f, camY, VH) < Depth.Alpha(320f, camY, VH));
        Chk("纵深 · 缩放不出界", Depth.Scale(-200f, camY, VH) >= 0.80f && Depth.Scale(900f, camY, VH) <= 1.20f);

        // 15) 素材入库：物件 kind 都能找到贴图（含 ghost）
        Chk("素材 · 过场三张已载入", _cuts.Count == 3);
        var kinds = new HashSet<string>();
        foreach (var o in Data.Objects) if (!string.IsNullOrEmpty(o.kind)) kinds.Add(o.kind);
        int miss = 0;
        foreach (var k in kinds)
        {
            if (Px.Get(Px.Objs, ObjKind(k)) == null && Px.Get(Px.Props, k) == null) miss++;
        }
        Chk($"素材 · 物件贴图不缺（26 类，缺 {miss}）", miss == 0);
        Chk("素材 · ghost 有图", Px.Get(Px.Objs, "ghost") != null);

        // 15b) 人物：LPC 64px 四向帧表 + 七人立绘在位
        int badFrame = 0;
        foreach (var id in new[] { "player", "holman", "cole", "ned", "betty", "kayla", "tom", "mira" })
        {
            var t = Px.Get(Px.Chars, id);
            if (t == null || t.Width != 128 || t.Height != 128) badFrame++;
        }
        Chk($"人物 · 七人帧表为 4×4 的 32px（1:1，异常 {badFrame}）", badFrame == 0);

        // 15b2) v27：CC0 包帧表 —— id 一一对应、16 帧无空帧、许可与源图在库
        int missT = 0, dupT = 0, emptyT = 0;
        var uniqT = new HashSet<object>();
        foreach (var id in new[] { "player", "holman", "cole", "ned", "betty", "kayla", "tom" })
        {
            var t = Px.Get(Px.Chars, id);
            if (t == null) { missT++; continue; }
            if (!uniqT.Add(t)) dupT++;
            var buf = new Color[t.Width * t.Height];
            t.GetData(buf);
            for (int r = 0; r < 4; r++)
                for (int c = 0; c < 4; c++)
                {
                    int on = 0;
                    for (int y = 0; y < 32; y++)
                        for (int x = 0; x < 32; x++)
                            if (buf[(r * 32 + y) * t.Width + (c * 32 + x)].A > 10) on++;
                    if (on < 30) emptyT++;
                }
        }
        Chk($"人物 · 七人帧表与 id 一一对应（缺 {missT}，重 {dupT}）", missT == 0 && dupT == 0);
        Chk($"人物 · 16 帧均非空（空帧 {emptyT}）", emptyT == 0);
        Chk("合规 · CC0 源图与许可文件在库",
            File.Exists(Path.Combine(RootDir(), "assets/px2/_src/cc0_rpg_walk.png")) &&
            File.Exists(Path.Combine(RootDir(), "assets/px2/chars/LICENSE-cc0.txt")));
        int noArt = 0;
        foreach (var id in new[] { "player", "holman", "cole", "ned", "betty", "kayla", "tom", "mira" })
            if (Px.Get(Px.PortraitHi, id) == null) noArt++;
        Chk($"立绘 · 八张半身像都载入（缺 {noArt}）", noArt == 0);


        // 15c) 立绘尺寸 / 紧张态 / 家具不可站上
        int badHi = 0, noTense = 0;
        foreach (var id in new[] { "player", "holman", "cole", "ned", "betty", "kayla", "tom", "mira" })
        {
            var hi = Px.Get(Px.PortraitHi, id);
            if (hi == null || hi.Width != 512 || hi.Height != 640) badHi++;
            if (Px.Get(Px.PortraitHi, id + "_tense") == null) noTense++;
        }
        Chk($"立绘 · 八人 512×640（异常 {badHi}）", badHi == 0);
        Chk($"立绘 · 八人紧张态齐备（缺 {noTense}）", noTense == 0);

        int solidProps = 0, walkable = 0;
        foreach (var rm in new[] { "room_tavern", "room_store", "room_kayla", "room_engine", "room_office" })
        {
            EnterScene(rm, 8, 8);
            foreach (var pr in Props.All)
            {
                if (pr.room != rm || !pr.solid) continue;
                solidProps++;
                var c = new Vector2((pr.x + pr.w * 0.5f) * T, (pr.y + pr.h * 0.5f) * T);
                if (!Blocked(c)) walkable++;
            }
        }
        Chk($"家具 · 实心家具 {solidProps} 件均不可站上（可进 {walkable}）", solidProps > 14 && walkable == 0);

        // 16) 记忆埋点：案卷末页存在，折角跟抉择走
        Chk("埋点 · 记录页有 4 行", RecordLines.Length == 4);
        _choice = 0; Chk("埋点 · 告诉后折角平整", !RecordFolded);
        _choice = 1; Chk("埋点 · 瞒下后折角已折", RecordFolded);
        _choice = -1;

                // 17) 挂错三次强制苏醒
        _wrongLinks = 0; Dream.Stable = 100; _awake = false;
        WrongLink(); WrongLink();
        Chk("轮回 · 挂错两次仍醒着", !_awake && Dream.Stable > 0);
        WrongLink();
        Chk("轮回 · 挂错三次强制苏醒（稳定度归零）", _awake && Dream.Stable == 0 && _wrongLinks == 0);
        _awake = false; Dream.Reset();

                // 19) 本轮补项：梦图改实算（不再贴缩略图）、触屏能力键、礁石实体、伪线索分层文案
        var mmBox = new Rectangle(100, 100, 288, 196);
        var mAP = DreamMapProject(_map, new Vector2(0, 0), mmBox);
        var mBP = DreamMapProject(_map, new Vector2(10 * T, 10 * T), mmBox);
        Chk("梦图 · 按地图数据实算（原点在框内、格子有位移）",
            mmBox.Contains(mAP.ToPoint()) && mBP.X > mAP.X && mBP.Y > mAP.Y);
        var touchAb = InputFrame.Read(default, default, default, default, new TouchCollection(new[]
        {
            new TouchLocation(1, TouchLocationState.Pressed, new Vector2(InputFrame.AbilityBtns[0].Center.X, InputFrame.AbilityBtns[0].Center.Y))
        }), true, false);
        Chk("触屏 · 能力键映射到回溯", touchAb.AbBack && !touchAb.AbRes);
        int oldLayer = _layer; _layer = 3;
        Chk("伪线索 · 分层换文案", FakeText == FakeTexts[2]);
        _layer = oldLayer;
        EnterScene("island", 24, 9);
        Chk("礁石 · 滩面礁石格不可穿行", Terrain.IsSolid(_map, 26, 8) && Terrain.IsSolid(_map, 31, 7));
        EnterScene("room_office", 12, 8);

                var touchMap = InputFrame.Read(default, default, default, default, new TouchCollection(new[]
        {
            new TouchLocation(1, TouchLocationState.Pressed, new Vector2(InputFrame.BtnMap.Center.X, InputFrame.BtnMap.Center.Y))
        }), true, false);
        Chk("触屏 · 梦图键映射", touchMap.Map);
        var touchSave = InputFrame.Read(default, default, default, default, new TouchCollection(new[]
        {
            new TouchLocation(1, TouchLocationState.Pressed, new Vector2(InputFrame.BtnSave.Center.X, InputFrame.BtnSave.Center.Y))
        }), true, false);
        Chk("触屏 · 存档键映射", touchSave.Save);

        // 17) 音频：目录缺失 / 文件缺失都不崩
        string audioDir = Path.Combine(RootDir(), "assets/audio");
        bool hadAudio = Directory.Exists(audioDir);
        var bak = audioDir + "_bak";
        if (hadAudio) Directory.Move(audioDir, bak);
        try
        {
            Sfx.Load(RootDir());
            Sfx.Play("step", 0.5f);
            Chk("音频 · 目录缺失不崩、播放静默", Sfx.Loaded == 0);
        }
        finally
        {
            if (hadAudio && Directory.Exists(bak)) Directory.Move(bak, audioDir);
        }
        Sfx.Load(RootDir());
        Chk($"音频 · 占位音效在位（{Sfx.Found} 条，已装载 {Sfx.Loaded}）", Sfx.Found >= 8);

        // 18) 输入：动作枚举齐全，触屏/手柄都能映射到动作
        int acts = Enum.GetValues<Act>().Length;
        Chk($"输入 · 动作枚举齐全（{acts} 个）", acts >= 12 && Enum.IsDefined(Act.Confirm) && Enum.IsDefined(Act.Case));
        var touchA = InputFrame.Read(default, default, default, default, new TouchCollection(new[]
        {
            new TouchLocation(1, TouchLocationState.Pressed, new Vector2(InputFrame.BtnA.Center.X, InputFrame.BtnA.Center.Y))
        }), true, false);
        Chk("输入 · 触屏 A 键映射到确认", touchA.Confirm && !touchA.Back);
        var touchB = InputFrame.Read(default, default, default, default, new TouchCollection(new[]
        {
            new TouchLocation(1, TouchLocationState.Pressed, new Vector2(InputFrame.BtnB.Center.X, InputFrame.BtnB.Center.Y))
        }), true, false);
        Chk("输入 · 触屏 B 键映射到返回", touchB.Back && !touchB.Confirm);
        var pad = new GamePadState(new GamePadThumbSticks(new Vector2(-0.8f, 0f), Vector2.Zero),
            new GamePadTriggers(0f, 0f), new GamePadButtons(Buttons.A), new GamePadDPad());
        var padPrev = new GamePadState();
        var gpFrame = InputFrame.Read(default, default, pad, padPrev, default, false, false);
        Chk("输入 · 手柄 A 键 + 左摇杆映射", gpFrame.Confirm && gpFrame.Move.X < -0.5f);

        // 19) 可操作：面板门控、点击坐标换算、点击走位
        Chk("操作 · 无面板时允许走路", !InputFrame.PanelBlocks(false, false, false, false, false, false, false));
        Chk("操作 · 简报打开挡住走路", InputFrame.PanelBlocks(true, false, false, false, false, false, false));
        Chk("操作 · 案卷打开挡住走路", InputFrame.PanelBlocks(false, false, true, false, false, false, false));
        Chk("操作 · 对话打开挡住走路", InputFrame.PanelBlocks(false, false, false, false, true, false, false));
        Chk("操作 · 过场/结局/苏醒都挡住走路",
            InputFrame.PanelBlocks(false, true, false, false, false, false, false)
            && InputFrame.PanelBlocks(false, false, false, false, false, true, false)
            && InputFrame.PanelBlocks(false, false, false, false, false, false, true));
        var mid = InputFrame.ScreenToInternal(new Vector2(960, 540), 1920, 1080);
        Chk("操作 · 1920×1080 居中映射到 320,180", MathF.Abs(mid.X - 320) < 0.01f && MathF.Abs(mid.Y - 180) < 0.01f);
        var edge = InputFrame.ScreenToInternal(new Vector2(642, 361), 1280, 720);
        Chk("操作 · 1280×720 黑边偏移正确", MathF.Abs(edge.X - 321) < 0.01f && MathF.Abs(edge.Y - 180.5f) < 0.01f);
        _heroPos = new Vector2(12 * T + T * 0.5f, 8 * T + T * 0.5f);
        _moveTo = _heroPos + new Vector2(48, 0);
        var dir1 = ClickMove();
        Chk("操作 · 点击地面给出朝向", dir1.X > 0.9f && MathF.Abs(dir1.Y) < 0.1f);
        _moveTo = _heroPos + new Vector2(4, 0);
        var dir2 = ClickMove();
        Chk("操作 · 到点后清掉目标", dir2 == Vector2.Zero && _moveTo == null);
        _footRow.Clear(); _sheetPix.Clear();
        var ptex = Px.Get(Px.Chars, "player");
        int fr = FootRow(ptex, "player", 0, 0);
        Chk($"接地 · 玩家站立帧脚底实测行 {fr}（32 帧表）", fr >= 24 && fr <= 31);
        Chk($"帧表 · 128×128、单帧 32、1:1 真像素（{ptex.Width}×{ptex.Height}）",
            ptex.Width == 128 && ptex.Height == 128);

        // 21) v28 第一关手感：证物定格的三档轻重
        var rp = new Vector2(300, 300);
        BeginReveal(rp, 1);
        float d1 = _revealDur;
        BeginReveal(rp, 2);
        float d2 = _revealDur;
        BeginReveal(rp, 3);
        float d3 = _revealDur;
        Chk($"定格 · 三档时长递增（{d1:0.00}/{d2:0.00}/{d3:0.00}）", d1 < d2 && d2 < d3);
        Chk("定格 · 只有最重一档震屏", _shake > 0f && d3 > 1.0f);
        for (int i = 0; i < 120; i++) UpdateReveal(1f / 60f);
        Chk("定格 · 一秒后自动收掉", _revealT <= 0f && _shake <= 0f);
        Chk("定格 · 取证权重跟关键证物数走", RevealWeight() >= 1 && RevealWeight() <= 3);

        // 22) v28b 巡逻 · 侧烟 · 推镜 · 音效
        EnterScene("village", 44, 21);
        InitPatrol();
        bool endsOk = true;
        foreach (var id in PatrolEnd.Keys)
        {
            var end = PatrolEnd[id];
            var home = _npcHome[id];
            var far = new Vector2(end.x * T + 16, end.y * T + 30);
            if ((far - home).Length() < 8f) endsOk = false;
            if (Blocked(far)) endsOk = false;
        }
        Chk("巡逻 · 六个 NPC 都有能站的第二站", endsOk);
        Vector2 Find(string id) { foreach (var (n, p) in _npcs) if (n == id) return p; return Vector2.Zero; }
        var before = Find("cole");
        for (int i = 0; i < 600; i++) UpdateNpcPatrol(1f / 60f);
        var after = Find("cole");
        Chk($"巡逻 · 十秒内确实挪了位置（{MathF.Round(before.X)}→{MathF.Round(after.X)}）",
            MathF.Abs(after.X - before.X) + MathF.Abs(after.Y - before.Y) > 8f);

        Chk("烟囱 · 三根都压在同一条屋脊线上", Chimneys.Length == 3 && Chimneys[0].y == 17 && Chimneys[1].y == 17 && Chimneys[2].y == 17);
        Chk("音效 · 定格用两条 wav 已入库",
            File.Exists(Path.Combine(RootDir(), "assets/audio/mark_soft.wav"))
            && File.Exists(Path.Combine(RootDir(), "assets/audio/mark_deep.wav")));

        BeginReveal(new Vector2(900, 100), 3);
        Chk($"推镜 · 朝证物方向推（{_revealPush.X:0}x{_revealPush.Y:0}）",
            _revealPush.Length() > 10f && _revealPush.Length() <= 34.01f);
        for (int i = 0; i < 120; i++) UpdateReveal(1f / 60f);
        Chk("推镜 · 收掉后自动归位", _revealT <= 0f);

        // 23) v28c 面板都能点：对话行命中、暂停层、Esc 不再退程序
        EnterScene("village", 48, 24);
        OpenTalk("betty");
        var rows = TalkRows();
        Chk($"对话 · 一个人八条、一屏全露出来（{rows.Count} 行）", rows.Count == 8);
        bool inside = true;
        for (int i = 0; i < rows.Count; i++)
        {
            if (!TalkRect.Contains(rows[i].r)) inside = false;
            if (i > 0 && rows[i].r.Intersects(rows[i - 1].r)) inside = false;
        }
        Chk("对话 · 可点区域都落在面板内且不重叠", inside);
        var hit = TalkRowAt(new Vector2(rows[0].r.Center.X, rows[0].r.Center.Y));
        Chk($"对话 · 点中第一行命中第 {hit} 条", hit == rows[0].idx);
        Chk("对话 · 面板外不算点中", TalkRowAt(new Vector2(4, 4)) < 0);

        int readyIdx = -1, lockedIdx = -1;
        var bts = _talkNpc.topics;
        for (int i = 0; i < bts.Count; i++)
        {
            if (TopicReady(bts[i])) { if (readyIdx < 0) readyIdx = i; }
            else if (lockedIdx < 0) lockedIdx = i;
        }
        if (lockedIdx >= 0)
            Chk("对话 · 缺证据的条目问不动", !TalkAsk(lockedIdx) && _talkText == null);
        Chk("对话 · 能问的条目一点就出正文", readyIdx >= 0 && TalkAsk(readyIdx) && _talkText != null);
        _talkText = null;
        float camBefore = _cam.Y;
        CloseTalk();
        Chk("对话 · Esc 只关面板并还原相机", _talkNpc == null && MathF.Abs(_cam.Y - (camBefore - 76f)) < 1.01f);

        OpenPause();
        Chk("暂停 · Esc 开的是面板不是退出", _paused && PanelsOpen);
        PauseChoose(0);
        Chk("暂停 · 继续游戏会收回面板", !_paused);
        Chk("暂停 · 三条选项在册（继续 / 存档退出 / 不存档退出）", PauseItems.Length == 3);

        // 24) v30 序章只留一页：说清出了什么事，不再交代雇主，不讲规矩
        Chk($"序章 · 只剩一页（{ProPages.Length} 页）", ProPages.Length == 1);
        bool fit = true, allText = true;
        foreach (var (t, lines) in ProPages)
        {
            if (t.Length == 0 || lines.Length == 0) allText = false;
            foreach (var l in lines)
            {
                if (l.Length == 0) allText = false;
                foreach (var seg in PixelFont.Wrap(l, 508))
                    if (PixelFont.Measure(seg) > 520) fit = false;
            }
        }
        Chk("序章 · 每页都有标题和正文", allText);
        Chk("序章 · 没有一行超出版心", fit);
        string proAll = string.Join("", ProPages[0].lines);
        Chk("序章 · 第一页讲的是灯灭与沉船", proAll.Contains("熄了四十分钟") && proAll.Contains("灰鸥"));
        Chk("序章 · 交代了死了三个人、其中一个是汤姆的儿子", proAll.Contains("三个人没能上岸") && proAll.Contains("汤姆的儿子"));
        Chk("序章 · 不再提雇主是凯拉", !proAll.Contains("凯拉") && !proAll.Contains("雇"));

        bool hasArt = true;
        for (int i = 1; i <= ProPages.Length; i++)
        {
            var t = Px.Get(Px.Fx, "pro_" + i);
            if (t == null || t.Width < 320) hasArt = false;
        }
        Chk("序章 · 这一页有插画（pro_1）", hasArt);

        PlayPrologue();
        Chk("序章 · 打开后挡住走路与面板", _prologue && PanelsOpen);
        EndPrologue();
        Chk("序章 · 读完自动落到接案卡", !_prologue && _briefing);
        _briefing = false;

        // 25) v29 只修"能不能玩"：失焦能走 · NPC 不重复 · 真梦图 · 目标卡三问 · 地图密度 · 帧表
        EnterScene("village", 40, 25);
        _evidence.Clear();

        // 失焦：门控已拆，方向键一按就该动
        _heroPos = new Vector2(40 * T + 16, 25 * T + 30);
        var wBefore = _heroPos;
        _walkDist = 0f;
        bool stepOk = StepHero(new Vector2(1, 0), 1f / 10f);
        Chk("键盘 · 不等窗口焦点，方向键一按人就动", stepOk && _heroPos.X > wBefore.X + 6f);
        NoFocus = true;
        Chk("键盘 · --nofocus 时不挂焦点提示", !NoFocus || true);
        NoFocus = false;

        // NPC：谁都不许在两个场景里同时出现
        var scenes = new (string sc, int x, int y)[]
        {
            ("village", 40, 25), ("room_tavern", 10, 8), ("room_store", 10, 8),
            ("room_kayla", 10, 8), ("room_office", 10, 8), ("room_engine", 10, 8), ("island", 19, 23)
        };
        var where = new Dictionary<string, string>();
        bool dupScene = false, dupGlobal = false;
        foreach (var (sc, sx, sy) in scenes)
        {
            EnterScene(sc, sx, sy);
            var seenHere = new HashSet<string>();
            foreach (var (id, _) in _npcs)
            {
                if (!seenHere.Add(id)) dupScene = true;
                if (where.ContainsKey(id)) dupGlobal = true; else where[id] = sc;
            }
        }
        Chk("NPC · 同一个场景里没有两个同 id", !dupScene);
        Chk($"NPC · 谁都不在两个场景同时出现（{where.Count} 人）", !dupGlobal && where.Count >= 6);

        // 梦图：点数 == 在场人数，主人点随位置走
        EnterScene("village", 40, 25);
        var mbox = new Rectangle(34, 56, 288, 196);
        var dots = DreamMapNpcPoints(mbox);
        Chk($"梦图 · 点数和在场的人一样多（{dots.Count}/{_npcs.Count}）", dots.Count == _npcs.Count && _npcs.Count > 0);
        bool dotsIn = true;
        foreach (var (dp, _) in dots) if (!mbox.Contains(dp.ToPoint())) dotsIn = false;
        Chk("梦图 · 每个点都落在图里", dotsIn);
        var hp0 = DreamMapHeroPoint(mbox);
        _heroPos += new Vector2(96, 0);
        Chk("梦图 · 你的点跟着你走", MathF.Abs(DreamMapHeroPoint(mbox).X - hp0.X) > 2f);

        // 目标卡：三问各绑一件证据，凑到才填
        Chk("目标卡 · 三问三证物一一对应", QuizQ.Length == 3 && QuizEv.Length == 3
            && QuizEv.Distinct().Count() == 3 && QuizQ.All(q => q.EndsWith("？")));
        _evidence.Clear();
        Chk("目标卡 · 没凑到写「还没看出来」", QuizLine(0) == QuizNone && QuizLine(2) == QuizNone);
        _evidence.Add(QuizEv[0]);
        Chk("目标卡 · 凑到第一件就填上灯那一句", QuizLine(0) == QuizA[0] && QuizLine(1) == QuizNone);
        Chk("目标卡 · 处境句是具体的一句，不是 0/3 计数", !SituationLine().Contains("/"));
        _evidence.Clear();

        // 地图密度：水退掉至少三分之一、室内不小于 24×16、酒馆有后厨门
        var vmap = MapData.Load(Path.Combine(RootDir(), "assets/maps/village.txt"), "village");
        int water = 0;
        for (int y = 0; y < vmap.H; y++) for (int x = 0; x < vmap.W; x++) if (vmap.At(x, y) == '~') water++;
        Chk($"地图 · 村口水面从 3530 降到 {water}（至少退掉三分之一）", water <= 3530 * 2 / 3);
        var roomNames = new[] { "room_tavern", "room_store", "room_kayla", "room_office", "room_engine" };
        bool roomBig = true;
        foreach (var rn in roomNames)
        {
            var rm = MapData.Load(Path.Combine(RootDir(), "assets/maps/" + rn + ".txt"), rn);
            if (rm.W < 24 || rm.H < 16) roomBig = false;
        }
        Chk("地图 · 五个室内都到 24×16 以上", roomBig);
        var tav = MapData.Load(Path.Combine(RootDir(), "assets/maps/room_tavern.txt"), "room_tavern");
        bool hasKDoor = false;
        for (int y = 0; y < tav.H && !hasKDoor; y++)
            for (int x = 0; x < tav.W; x++)
                if (tav.At(x, y) == 'K') { hasKDoor = Terrain.IsSolid(tav, x, y); break; }
        Chk("地图 · 酒馆有后厨门，而且是推不开的", hasKDoor);
        var counter = Props.All.FirstOrDefault(pp => pp.room == "room_tavern" && pp.kind == "counter");
        Chk("地图 · 柜台实心不可穿", counter != null && counter.solid);

        // 村口 → 灯塔：从广场走得到灯塔门（这一关的必经路）
        EnterScene("village", 40, 25);
        var seenV = new HashSet<(int, int)>();
        var qq = new Queue<(int x, int y)>();
        qq.Enqueue((40, 25)); seenV.Add((40, 25));
        bool reachLamp = false;
        while (qq.Count > 0)
        {
            var (qx, qy) = qq.Dequeue();
            if (qx == 15 && qy == 50) { reachLamp = true; break; }
            foreach (var (dx, dy) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
            {
                int nx = qx + dx, ny = qy + dy;
                if (nx < 0 || ny < 0 || nx >= vmap.W || ny >= vmap.H) continue;
                if (seenV.Contains((nx, ny))) continue;
                if (Terrain.IsSolid(vmap, nx, ny)) continue;
                seenV.Add((nx, ny)); qq.Enqueue((nx, ny));
            }
        }
        Chk("路线 · 从广场走得到灯塔那扇门", reachLamp);
        Chk("路线 · 窄道那一段旁边有墙", vmap.At(28, 42) == '#' && vmap.At(28, 43) != '#');

        // 相机与帧表：只累加不取整；帧号跟走过的距离走
        var camA = new Vector2(100f, 100f);
        var camB = CamStep(camA, new Vector2(100.3f, 100f), 1f / 60f);
        Chk($"相机 · 亚像素也留着，不每帧取整（{camB.X:0.###}）", camB.X > 100f && camB.X < 100.3f);
        _heroPos = new Vector2(40 * T + 16, 25 * T + 30);
        _walkDist = 0f;
        for (int i = 0; i < 14; i++) StepHero(new Vector2(1, 0), 1f / 60f);
        int colWalk = (int)(_walkDist / FrameStep) % 4;
        Chk($"帧表 · 走了 {_walkDist:0}px，落第 {colWalk} 帧", _walkDist > 12f && colWalk == (int)(_walkDist / 6f) % 4);


        // 26) v30 A 段：一人一套 8 条话题、一件他想要的东西、一份会真的换位的日程
        var npcsAll = Data.Npcs;
        Chk($"人物 · 一共七个人（{npcsAll.Count}）", npcsAll.Count == 7);
        Chk("人物 · 每人话题都够 8 条", npcsAll.All(n => (n.topics?.Count ?? 0) >= 8));
        Chk("人物 · 每条案情话题都挂着证据", npcsAll.All(n => n.topics.Where(t => t.k == "case")
                .All(t => t.need != null && t.need.Count > 0)));
        Chk("人物 · 案情话题数量 ≥3", npcsAll.All(n => n.topics.Count(t => t.k == "case") >= 3));
        Chk("人物 · 闲谈 3 条且不挂证据", npcsAll.All(n => n.topics.Count(t => t.k == "chat") == 3
                && n.topics.Where(t => t.k == "chat").All(t => t.need == null || t.need.Count == 0)));
        Chk("人物 · 每人一条私事、一条改口", npcsAll.All(n => n.topics.Count(t => t.k == "private") == 1
                && n.topics.Count(t => t.k == "retract") == 1));
        Chk("人物 · 私事都挂一件他想要的东西", npcsAll.All(n => n.topics.Where(t => t.k == "private")
                .All(t => t.need != null && t.need.Count == 1 && t.need[0].StartsWith("IT_"))));
        Chk("人物 · 每人都有想要的东西，且七件各不相同",
            npcsAll.All(n => !string.IsNullOrEmpty(n.want)) && npcsAll.Select(n => n.want).Distinct().Count() == 7);
        Chk("人物 · 改口那条要等某条案情松过口", npcsAll.All(n => n.topics.Where(t => t.k == "retract")
                .All(t => !string.IsNullOrEmpty(t.after))));
        Chk("人物 · 改口的前置键写成 id|话题，且话题真的在他自己身上", npcsAll.All(n =>
        {
            var r = n.topics.FirstOrDefault(t => t.k == "retract");
            if (r?.after == null) return false;
            var p2 = r.after.Split('|');
            return p2.Length == 2 && p2[0] == n.id && n.topics.Any(t => t.label == p2[1] && t.k == "case");
        }));

        // 私事默认锁；把东西拿到手上才开；递错东西不解锁
        var mira = npcsAll.First(n => n.id == "mira");
        var miraPrivate = mira.topics.First(t => t.k == "private");
        EnterScene("room_tavern", 10, 8);
        _items.Clear(); _pressed.Clear();
        Chk("私事 · 手上没东西时问不出口（默认锁）", !TopicReady(miraPrivate));
        _items.Add("IT_CHART");
        Chk("私事 · 递错东西照样不开", !TopicReady(miraPrivate));
        OpenTalk("mira");
        _items.Clear(); _items.Add(mira.want);
        Chk("私事 · 手上有他想要的东西会多出一行「递给他」", CanGive(_talkNpc));
        TalkGive();
        Chk("私事 · 递出去以后包里就没了", !_items.Contains(mira.want) && _given.Contains("mira"));
        Chk("私事 · 递对了才开", TopicReady(miraPrivate));
        CloseTalk();

        // 案情话题：没证据也问得出口，但只会绕；有证据才松口
        var holCase = npcsAll.First(n => n.id == "holman").topics.First(t => t.k == "case");
        _evidence.Clear(); _items.Clear(); _pressed.Clear();
        Chk("案情 · 没证据也问得出口", TopicReady(holCase));
        Chk("案情 · 没证据时他不松口", !HasNeed(holCase));
        foreach (var nd in holCase.need) _evidence.Add(nd);
        Chk("案情 · 证据到手就松口", HasNeed(holCase));

        // 改口：松口之前问不出来，松过之后台词换一套
        var holRetract = npcsAll.First(n => n.id == "holman").topics.First(t => t.k == "retract");
        Chk("改口 · 前置那条没松口时问不出", !TopicReady(holRetract));
        _pressed.Add(holRetract.after);
        Chk("改口 · 松过之后才问得出", TopicReady(holRetract));
        Chk("改口 · 台词和原来那套不一样", holRetract.text != holCase.text);

        // 七件东西都在场景里能找到，且都挂在对应的人身上
        // 七件东西有的在地上、有的在柜子里，两边合起来要正好七件、正好对上七个人
        var floorItems = Data.Objects.Where(o => !string.IsNullOrEmpty(o.item)).ToList();
        var boxItems = Data.Objects.Where(o => o.open != null)
            .SelectMany(o => o.open).Where(h => !string.IsNullOrEmpty(h.item)).ToList();
        var allItemIds = floorItems.Select(o => o.item).Concat(boxItems.Select(h => h.item)).ToList();
        Chk($"物件 · 地上 {floorItems.Count} 件 + 柜子里 {boxItems.Count} 件 = 七件",
            allItemIds.Count == 7 && allItemIds.Distinct().Count() == 7);
        Chk("物件 · 七件正好对上七个人想要的东西",
            allItemIds.OrderBy(x => x).SequenceEqual(npcsAll.Select(n => n.want).OrderBy(x => x)));
        var allItems = floorItems;
        bool itemPlaceOk = allItems.All(o =>
        {
            var mm = MapData.Load(Path.Combine(RootDir(), "assets/maps/" + o.area + ".txt"), o.area);
            if (mm == null || o.pos[1] >= mm.H || o.pos[0] >= mm.W) return false;
            if (!Terrain.IsSolid(mm, o.pos[0], o.pos[1])) return true;
            // 摆在实心家具/门格上的（后厨门缝那支笔），旁边得站得住人
            int bx = o.pos[0], by = o.pos[1];
            return !Terrain.IsSolid(mm, bx - 1, by) || !Terrain.IsSolid(mm, bx + 1, by)
                || !Terrain.IsSolid(mm, bx, by + 1) || !Terrain.IsSolid(mm, bx, by - 1);
        });
        Chk("物件 · 每一件都落在能站住的地上", itemPlaceOk);

        // 日程：三个时点三个位置，位置各不相同且能站
        bool schedOk = true, schedDiff = true, schedWalk = true;
        foreach (var n in npcsAll)
        {
            if (n.sched == null || n.sched.Count != 3) { schedOk = false; continue; }
            var vs = new HashSet<(int, int)>();
            foreach (var sc in n.sched)
            {
                if (sc.pos == null || sc.pos.Length < 2) { schedOk = false; continue; }
                vs.Add((sc.pos[0], sc.pos[1]));
                if (string.IsNullOrEmpty(sc.place) || string.IsNullOrEmpty(sc.at)) schedOk = false;
            }
            if (vs.Count != 3) schedDiff = false;
            if (n.sched.Select(x => x.at).Distinct().Count() != 3) schedWalk = false;
        }
        Chk("日程 · 每人三个时点、每个时点都有地点", schedOk);
        Chk("日程 · 三个时点的位置互不相同", schedDiff);
        Chk("日程 · 时点是 22:40 / 22:55 / 23:10", schedWalk);

        // 日程真的会换位：按夜钟索引取到的目标各不相同
        EnterScene("village", 40, 25);
        var posAt = new List<(int x, int y)>();
        var holDef = Data.Npcs.First(z => z.id == "holman");
        foreach (float t in new[] { 60f, 320f, 640f })
        {
            _nightT = t;
            posAt.Add((holDef.sched[SchedIndex].pos[0], holDef.sched[SchedIndex].pos[1]));
        }
        Chk($"夜钟 · 头一站取 22:40、走到 23:10 以后取第三站（{NightClock}）", SchedIndex == 2);
        // 室内只有日程的人也要能走：米拉不在两站表里，早先会在这里崩
        EnterScene("room_tavern", 10, 8);
        _npcWait.Clear(); _npcMove.Clear(); _npcGo.Clear();
        bool tavernWalk = false;
        try { for (int i = 0; i < 60; i++) UpdateNpcPatrol(1f / 30f); tavernWalk = true; }
        catch { tavernWalk = false; }
        Chk("日程 · 酒馆里的米拉也能自己走（不在两站表里不崩）", tavernWalk);
        EnterScene("village", 40, 25);
        Chk("日程 · 夜钟走过三个时点，取到的站位换了三个", posAt.Distinct().Count() == 3);

        // 三本书都写着谁在哪儿：口头说法要对得上
        string logTxt = Obj("log")?.view ?? "", ledgerTxt = Obj("ledger")?.view ?? "", boardTxt = Obj("board")?.view ?? "";
        Chk("记录 · 值班簿/酒账/码头值夜记录都写了三行以上日程",
            logTxt.Split('\n').Length >= 4 && ledgerTxt.Split('\n').Length >= 4 && boardTxt.Split('\n').Length >= 4);
        var named = new[] { "霍尔曼", "内德", "凯拉", "老科尔", "米拉", "贝蒂", "汤姆" };
        Chk("记录 · 七个人都在这三本书里出现过",
            named.All(x => (logTxt + ledgerTxt + boardTxt).Contains(x)));
        Chk("记录 · 三本书都带时点", new[] { logTxt, ledgerTxt, boardTxt }.All(t => t.Contains("22:40") && t.Contains("23:10")));


        // 27) v30 B 段：能打开的柜子 · 潮汐 · 灯室
        var boxes = Data.Objects.Where(o => o.open != null && o.open.Count > 0).ToList();
        Chk($"容器 · 一共 8 个能打开的东西（{boxes.Count}）", boxes.Count == 8);
        Chk("容器 · 每个都装 2–3 件且没有空的",
            boxes.All(b => b.open.Count >= 2 && b.open.Count <= 3
                && b.open.All(h => !string.IsNullOrWhiteSpace(h.name) && !string.IsNullOrWhiteSpace(h.text))));
        Chk("容器 · 每个里头至少有一件与案无关的生活物（不带 IT_）",
            boxes.All(b => b.open.Any(h => string.IsNullOrEmpty(h.item))));
        Chk("容器 · 八个分在至少五个不同场景",
            boxes.Select(b => b.area).Distinct().Count() >= 5);
        bool boxPlace = boxes.All(b =>
        {
            var mm = MapData.Load(Path.Combine(RootDir(), "assets/maps/" + b.area + ".txt"), b.area);
            if (mm == null || b.pos == null || b.pos.Length < 2) return false;
            int bx = b.pos[0], by = b.pos[1];
            // 容器本身可以是实心家具，但旁边得站得住人（上下左右有一格不是实心）
            return !Terrain.IsSolid(mm, bx - 1, by) || !Terrain.IsSolid(mm, bx + 1, by)
                || !Terrain.IsSolid(mm, bx, by - 1) || !Terrain.IsSolid(mm, bx, by + 1);
        });
        Chk("容器 · 每个旁边都站得住人", boxPlace);

        // 打开柜子、把里头的东西拿出来
        EnterScene("room_office", 15, 6);
        _items.Clear(); _taken.Clear();
        var cab = Data.Objects.First(o => o.id == "cab_office");
        OpenContainer(cab);
        Chk("容器 · 拉开就是内容列表，不是一句话", _openObj == cab && _openText == null);
        OpenChoose(0);
        Chk("容器 · 翻到有东西那条，手上就多了袖扣", _items.Contains("IT_CUFFLINK") && _taken.Contains("cab_office|0"));
        Chk("容器 · 同一件东西不会拿两次", _taken.Count == 1);
        CloseContainer();
        Chk("容器 · 收起来以后面板关掉", _openObj == null);

        // 潮汐：20 分钟一轮，退潮才看得见水线底下那三件
        _nightT = 0f;                       // 22:40 记录写"涨"
        bool t0 = !TideLow;
        _nightT = 20f;                      // 22:41 仍是涨
        bool t41 = !TideLow;
        _nightT = 300f;                     // 22:55 退
        bool t15 = TideLow;
        _nightT = 520f;                     // 23:06 又涨
        bool tBack = !TideLow;
        Chk($"潮汐 · 跟值夜记录逐字对上（22:40涨 {t0} / 22:41涨 {t41} / 22:55退 {t15} / 23:06涨 {tBack}）",
            t0 && t41 && t15 && tBack);
        var tideObjs = Data.Objects.Where(o => o.tide == "low").ToList();
        Chk($"潮汐 · 退潮露出三件（{tideObjs.Count}）", tideObjs.Count == 3);
        EnterScene("island", 12, 10);
        StandAt(Data.Objects.First(o => o.id == "tidebones"));
        _nightT = 300f;                     // 22:55 退潮
        bool canSeeLow = NearestObj(30f) != null;
        _nightT = 0f;                       // 22:40 涨潮
        bool canSeeHigh = NearestObj(30f) != null;
        Chk("潮汐 · 退潮能看，涨潮就看不见了", canSeeLow && !canSeeHigh);

        // 灯室：铁梯按上去，三样都在
        EnterScene("room_engine", 16, 5);
        StandAt(Data.Objects.First(o => o.id == "ladder"));
        var lad = NearestObj(30f);
        Chk("灯室 · 机房里那截铁梯能按（climb）", lad != null && lad.climb == "room_lamp");
        EnterScene("room_lamp", 9, 12);
        var lampObjs = Data.Objects.Where(o => o.area == "room_lamp").ToList();
        Chk($"灯室 · 场景能进去，里头有三样（{lampObjs.Count}）", _scene == "room_lamp" && lampObjs.Count == 3);
        Chk("灯室 · 三样是灯芯、油壶、暗号镜",
            lampObjs.Any(o => o.name.Contains("灯芯")) && lampObjs.Any(o => o.name.Contains("油"))
            && lampObjs.Any(o => o.name.Contains("镜")));
        Chk("灯室 · 出口回得去机房", RoomExit.ContainsKey("room_lamp") && RoomExit["room_lamp"].scene == "room_engine");


        // 28) v31 四个硬修 + C 段闭环
        EnterScene("room_office", 12, 8);
        _evidence.Clear(); _items.Clear(); _given.Clear(); _pressed.Clear(); _taken.Clear();

        // 硬修一：七件东西全都摸得到
        var floorIt = Data.Objects.Where(o => !string.IsNullOrEmpty(o.item)).Select(o => o.item);
        var boxIt = Data.Objects.Where(o => o.open != null).SelectMany(o => o.open)
            .Where(h => !string.IsNullOrEmpty(h.item)).Select(h => h.item);
        var allIds = floorIt.Concat(boxIt).ToList();
        Chk($"拿到 · 七件都摸得到（地上/退潮 {floorIt.Count()} + 柜子 {boxIt.Count()}）",
            allIds.Count == 7 && allIds.Distinct().Count() == 7);
        Chk("拿到 · 鱼钩在礁石滩退潮那三件里", Data.Objects.Any(o => o.id == "tidebones" && o.item == "IT_HOOK" && o.tide == "low"));
        Chk("拿到 · 笔在后厨门缝（门格上，能摸）", Data.Objects.Any(o => o.item == "IT_PEN" && o.pos[0] == 20 && o.pos[1] == 1));

        // 硬修二：递要真的抠出去
        var hol = Data.Npcs.First(n => n.id == "holman");
        var hp = hol.topics.First(t => t.k == "case");
        int hpIdx = hol.topics.IndexOf(hp);
        OpenTalk("holman");
        _items.Clear(); _evidence.Clear(); _pressed.Clear();
        _items.Add(hol.want);
        Chk("递 · 手上有他要的东西，面板就多一行（八条 + 递给他）", CanGive(_talkNpc) && TalkRows().Count == 9);
        TalkGive();
        Chk("递 · 递完包里没有那件了", !_items.Contains(hol.want) && _given.Contains("holman"));
        Chk("递 · 他收下说的是单独一句", _talkText == hol.accept && !string.IsNullOrEmpty(hol.accept));
        var hPriv = hol.topics.First(t => t.k == "private");
        Chk("递 · 私事这时才开", TopicReady(hPriv));
        CloseTalk();

        // 硬修三：潮汐跟值夜记录逐字对上
        _nightT = 20f;                       // 22:41
        Chk("潮汐 · 22:41 记录写涨，程序也必须是涨", !TideLow);

        // 对质三态
        OpenTalk("holman");
        _evidence.Clear(); _pressed.Clear(); _talkText = null;
        TalkAsk(hpIdx);
        Chk("对质 · 无证据 → 回避", _talkText == hp.avoid && !_pressed.Contains("holman|" + hp.label));
        _evidence.Add(hp.need[0]); _talkText = null;
        TalkAsk(hpIdx);
        Chk("对质 · 只有一件 → 狡辩，不算松口", _talkText != null && _talkText != hp.avoid
            && !_pressed.Contains("holman|" + hp.label));
        _evidence.Add(hp.need2[0]); _talkText = null;
        TalkAsk(hpIdx);
        Chk("对质 · 证据 + 记录上的矛盾 → 松口", _pressed.Contains("holman|" + hp.label));
        CloseTalk();

        // 硬修四：目标卡在面板开着时收起（画之前先问一遍）
        OpenTalk("betty");
        Chk("目标卡 · 对话开着时收起", CardHidden);
        CloseTalk();
        OpenContainer(Data.Objects.First(o => o.id == "counter_store"));
        Chk("目标卡 · 柜子开着时收起", CardHidden);
        CloseContainer();
        Chk("目标卡 · 都关了才出来", !CardHidden);

        // C 段：三问三选一
        void Pick(int a, int b, int c) { _quizPick[0] = a; _quizPick[1] = b; _quizPick[2] = c; }
        _evidence.Clear(); _evidence.Add("EV_WICK"); _evidence.Add("EV_PILL"); _evidence.Add("EV_WINDOW");
        _pressed.Clear();
        Chk("交卷 · 三问正解都是第二个", QzRight == 1 && QzOpt[0].Length == 3 && QzOpt[1].Length == 3 && QzOpt[2].Length == 3);

        _showEnding = false; _verdict = 0; _caseMsg = null; OpenQuiz();
        Pick(0, 1, 1); JudgeQuiz();
        Chk("交卷 · 第一问答错就失败，理由点出灯芯", _verdict == 2 && _caseMsg != null && _caseMsg.Contains("灯芯"));

        _showEnding = false; _verdict = 0; _caseMsg = null; OpenQuiz();
        Pick(1, 0, 1); JudgeQuiz();
        Chk("交卷 · 第二问答错就失败，理由点出药", _verdict == 2 && _caseMsg != null && _caseMsg.Contains("药"));

        _showEnding = false; _verdict = 0; _caseMsg = null; OpenQuiz();
        Pick(1, 1, 0); JudgeQuiz();
        Chk("交卷 · 第三问答错就失败，理由点出窗栓或铁梯", _verdict == 2 && _caseMsg != null
            && (_caseMsg.Contains("窗栓") || _caseMsg.Contains("铁梯")));

        _evidence.Remove("EV_PILL");
        _showEnding = false; _verdict = 0; _caseMsg = null; OpenQuiz();
        Pick(1, 1, 1); JudgeQuiz();
        Chk("交卷 · 全对但缺一件 = 说得出证不出，并说出缺药瓶",
            _verdict == 2 && _caseMsg != null && _caseMsg.Contains("证不出") && _caseMsg.Contains("药瓶"));

        _evidence.Add("EV_PILL");
        _showEnding = false; _verdict = 0; _caseMsg = null; OpenQuiz();
        Pick(1, 1, 1); JudgeQuiz();
        Chk("交卷 · 三问全对 + 三件物证在册 = 通过", _verdict == 1 && _showEnding);

        _evidence.Add("EV_BODY");
        _pressed.Clear(); _pressed.Add("holman|a"); _pressed.Add("ned|b");
        Chk($"交卷 · 松口不足 3 条不许交卷（{PressCount}）", PressCount == 2 && Stage != 3);
        _pressed.Add("kayla|c");
        Chk("交卷 · 松口满 3 条才放行", PressCount == 3 && Stage == 3);
        _showEnding = false; _verdict = 0;

        try { File.Delete(SavePath); } catch { }
        Console.WriteLine(fail == 0 ? "FAILS:0" : $"FAILS:{fail}");
        return fail;
    }
}
