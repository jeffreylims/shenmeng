using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;

namespace 深梦物语;

/// <summary>伪线索、存疑/已排除标记、反面物证、轮回层数。</summary>
public partial class Game1
{
    const string FakeClue = "镇上的说法";
    const string ReverseClue = "被删的那一页";
    static readonly string[] FakeTexts =
    {
        "心疾发作，自己倒下。说法太顺，像背过一遍。",
        "灯灭得太快，他自己慌了，脚下一滑。可鞋底是干的。",
        "没人进过屋，是他自己把椅子撞翻的。椅子腿却说不是。"
    };
    string FakeText => FakeTexts[Math.Clamp(_layer - 1, 0, FakeTexts.Length - 1)];
    int _layer = 1;
    int _wrongLinks;
    string _layerToast;
    float _layerToastT;
    readonly Dictionary<string, int> _clueMark = new();   // 0 未标 1 存疑 2 已排除

    static readonly string[] ReverseEv = { "EV_COAT", "EV_WATCH", "EV_PHOTO", "EV_OIL" };
    static readonly string[] ReverseName = { "方位：雨衣从里侧挂出", "时间：表停在 21:40", "人物：旧船照少一人", "物品：油桶底刮痕" };

    int ReverseCount => ReverseEv.Count(e => _evidence.Contains(e));
    bool ReverseDone => ReverseCount >= 4;

    void SeedFakeClue()
    {
        if (_clues.Any(c => c.Split('｜')[0] == FakeClue)) return;
        _clues.Insert(0, FakeClue + "｜" + FakeText);
    }

    /// <summary>线索栏里给某条标存疑 / 已排除。系统不判真假。</summary>
    void CycleClueMark(int dir)
    {
        if (_clues.Count == 0) return;
        string name = _clues[Math.Clamp(_clueSel, 0, _clues.Count - 1)].Split('｜')[0];
        int cur = _clueMark.TryGetValue(name, out var v) ? v : 0;
        int next = (cur + dir + 3) % 3;
        if (next == 0) _clueMark.Remove(name);
        else _clueMark[name] = next;
        _caseMsg = next == 0 ? $"{name}：取消标记。"
            : next == 1 ? $"{name}：记作存疑。"
            : $"{name}：记作已排除。";
        _caseMsgBad = false;
        if (next == 2) Sfx.Play("wrong", 0.7f);
    }

    /// <summary>拿到新证物后检查：反面物证凑齐一组，才拼回被删的那一页。</summary>
    void AfterEvidence()
    {
        if (!ReverseDone) return;
        if (_clues.Any(c => c.Split('｜')[0] == "被删的那一页")) return;
        _clues.Add("被删的那一页｜雨衣从里侧挂出、表停在 21:40、船照少一个人、油桶底有刮痕——四件事同在一夜，没有一件是自己发生的。");
        _caseMsg = "四件反常拼上了：这一页是被人从案卷里抽走的。";
        _caseMsgBad = false;
    }

    /// <summary>挂错三次：梦撑不住，强制苏醒进下一层。</summary>
    void WrongLink()
    {
        _wrongLinks++;
        if (_wrongLinks < 3)
        {
            _caseMsg += "（挂错 " + _wrongLinks + "/3，再错就撑不住了）";
            return;
        }
        Dream.Stable = 0;
        _awake = true;
        _awakeT = 0f;
        _wrongLinks = 0;
        Sfx.Play("wake", 1f);
    }

    /// <summary>第二关骨架收尾：这一夜重来（占位，正式版接第三层）。</summary>
    void Case2Restart()
    {
        _evidence.Clear(); _clues.Clear(); _clueMark.Clear(); _clueOwner.Clear(); _confronted.Clear();
        _caseSel = 0; for (int i = 0; i < _susState.Length; i++) _susState[i] = 0; _press = 0;
        _verdict = 0; _choice = -1; _choiceOpen = false;
        _showEnding = false; _showCase = false; _bubbleText = null;
        _layerToast = "第二关占位 · 这一夜还没醒"; _layerToastT = 3.5f;
        EnterScene(Case2.Scene, 9, 9);
    }

    /// <summary>下一层梦：物证、足迹、标记留着；只把漂移与伪线索重置。</summary>
    void NextLayer(string why)
    {
        _layer++;
        _wrongLinks = 0;
        _driftSeed = _layer * 7 + 3;
        _driftT = 0f;
        _clueMark.Remove(FakeClue);
        _clues.RemoveAll(c => c.Split('｜')[0] == FakeClue);
        SeedFakeClue();
        _layerToast = $"第 {_layer} 层 · {why}　下一层梦更容易看清。";
        _layerToastT = 5f;
        _awake = false;
        _showEnding = false;
        _verdict = 0;
        _bubbleText = null;
        _showCase = false;
        Dream.Reset();
        EnterScene("village", 42, 21);
    }

    /// <summary>把"心疾发作"挂到谁身上都说不通，理由各不相同。</summary>
    string link_fake(string person) => _stage == 2
        ? $"{person} 站不住这条：值班簿只改了一行，靴印只有上去的，没有下来的。"
        : person switch
    {
        "汤姆" => "汤姆 站不住这条：他整夜在海边等到 22:05，船是撞礁沉的，不是人自己倒下的。",
        "科尔" => "科尔 站不住这条：他说奥斯走时表还在腕上，表却停在 21:40 的桌上。",
        "凯拉" => "凯拉 站不住这条：她那晚在码头闻到灯油味，窗是从里侧划的。",
        "贝蒂" => "贝蒂 站不住这条：酒账上奥斯今晚没付钱，拿的是另一笔账。",
        "内德" => "内德 站不住这条：他在机房守到灯塔灭，21:55 之前没人下来。",
        _ => "霍尔曼 站不住这条：值夜记录上「灯塔」那行被改过，人不是自己倒下的。"
    };

    void UpdateLayerToast(double dt)
    {
        if (_layerToastT > 0) _layerToastT -= (float)dt;
    }

    void DrawLayerToast()
    {
        if (_layerToastT <= 0 || _layerToast == null || _showCase) return;
        float a = MathF.Min(1f, _layerToastT * 0.8f);
        int w = Math.Min(VW - 40, PixelFont.Measure(_layerToast) + 24);
        int x = Math.Min((VW - w) / 2, 456 - w), y = _showCase ? VH - 70 : 64;
        _sb.Draw(_px, new Rectangle(x, y, w, 22), new Color(10, 14, 20, (int)(210 * a)));
        _sb.Draw(_px, new Rectangle(x, y, w, 1), new Color(140, 180, 210, (int)(200 * a)));
        PixelFont.Draw(_sb, _layerToast, x + 12, y + 5, new Color(212, 228, 240) * a);
    }
}
