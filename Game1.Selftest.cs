using System;
using System.IO;
using System.Linq;
using Microsoft.Xna.Framework;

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
        Chk("药瓶 · 关键物证回收 +10（−9+10）", Dream.Stable == Math.Min(100, st0 + 1));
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
        Chk("时间轴 · 开局四段全锁", !TlOpen(0) && !TlOpen(1) && !TlOpen(2) && !TlOpen(3));
        _evidence.Add("EV_WICK");
        Chk("时间轴 · 拿到灯塔证物只解锁对应段", TlOpen(2) && !TlOpen(0) && !TlOpen(1) && !TlOpen(3));

        // 6) 稳定度副作用：降到 0 强制苏醒
        Dream.Stable = 8;
        _awake = false;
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

        // 旧档兼容
        var legacy = js.Replace("\"stable\": 63", "\"stable\": null");
        File.WriteAllText(SavePath, legacy);
        Dream.Stable = 5;
        LoadGame();
        Chk("旧档 · 缺 stable 按 100 初始化", Dream.Stable == 100);

        try { File.Delete(SavePath); } catch { }
        Console.WriteLine(fail == 0 ? "FAILS:0" : $"FAILS:{fail}");
        return fail;
    }
}
