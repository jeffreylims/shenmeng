using System;
using Microsoft.Xna.Framework;

namespace 深梦物语;

partial class Game1
{
    // −1 没到抉择 0 告诉了汤姆 1 瞒下
    int _choice = -1;
    bool _choiceOpen;
    int _choiceSel;
    float _choiceT;

    const string ChoiceTitle1 = "码 头 · 天 快 亮 了";
    const string ChoiceAsk1 = "汤姆蹲在栈桥尽头，手里攥着一截缆绳。";
    const string ChoiceAsk2_1 = "他儿子在船上。他知道船碎了，还不知道人也没了。";
    const string ChoiceTitle2 = "机 房 · 天 快 亮 了";
    const string ChoiceAsk2_2 = "内德站在铁梯下面，手里攥着那截换下来的灯芯。";
    const string ChoiceAsk2_3 = "【第二关占位】他补过值班簿。你知道，他也知道你知道。";
    string ChoiceTitle => _stage == 2 ? ChoiceTitle2 : ChoiceTitle1;
    string ChoiceAsk => _stage == 2 ? ChoiceAsk2_2 : ChoiceAsk1;
    string ChoiceAsk2 => _stage == 2 ? ChoiceAsk2_3 : ChoiceAsk2_1;

    static readonly string[] OptTell =
    {
        "告诉他：你儿子在船上，回不来了。",
        "把骨头交给他，让他自己系好缆绳。"
    };

    static readonly string[] OptHide =
    {
        "瞒下：船还没找到人，再等等。",
        "把那一页记录收进案卷，不给他看。"
    };

    static readonly string[] OptTell2 =
    {
        "交上去：把补过的那页值班簿誊清，签名。",
        "让灯塔重新亮起来，海面上一件事都不留。"
    };

    static readonly string[] OptHide2 =
    {
        "压下来：把那页折进案卷最底下。",
        "让他照旧守夜班，你当没看见。"
    };

    string[] OptAll => _choiceSel == 0 ? (_stage == 2 ? OptTell2 : OptTell) : (_stage == 2 ? OptHide2 : OptHide);
    string[] OptText => OptAll;

    void DrawChoice()
    {
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(8, 10, 14, 250));

        if (_stage == 2)
        {
            // 第二关占位：不画码头，画机房的铁梯和泵座
            int lx = 470;
            _sb.Draw(_px, new Rectangle(lx, 120, 3, 150), new Color(52, 54, 60));
            _sb.Draw(_px, new Rectangle(lx + 34, 120, 3, 150), new Color(52, 54, 60));
            for (int i = 0; i < 6; i++)
                _sb.Draw(_px, new Rectangle(lx, 132 + i * 24, 38, 3), new Color(62, 64, 70));
            _sb.Draw(_px, new Rectangle(300, 236, 120, 26), new Color(40, 42, 48));   // 泵座
            _sb.Draw(_px, new Rectangle(306, 230, 20, 8), new Color(58, 60, 66));     // 压力表
            _sb.Draw(_px, new Rectangle(430, 250, 26, 20), new Color(34, 36, 42));    // 提灯底影
            _sb.Draw(_px, new Rectangle(438, 240, 10, 12), new Color(236, 190, 104, 220));
            for (int i = 1; i <= 3; i++)
                _sb.Draw(_px, new Rectangle(430 - i * 6, 236 - i * 4, 26 + i * 12, 20 + i * 8),
                    new Color(238, 188, 100, (int)(14 - i * 4)));
            for (int i = 0; i < 3; i++)
                _sb.Draw(_px, new Rectangle(0, 276 + i * 14, VW, 1), new Color(86, 88, 96, 40));
            DrawChoiceText();
            return;
        }
        // 天光：海面一条冷灰，越往下越暗
        for (int i = 0; i < 64; i++)
        {
            int a = (int)(44 * (1f - i / 64f));
            _sb.Draw(_px, new Rectangle(0, 196 + i, VW, 1), new Color(120, 142, 168, a));
        }
        _sb.Draw(_px, new Rectangle(0, 262, VW, 1), new Color(160, 176, 198, 64));

        // 汤姆：蹲着的剪影，一盏提灯压在他脚边
        int tx = 438, ty = 250;
        var sil = new Color(74, 78, 86);
        var sil2 = new Color(58, 62, 70);
        // 蹲着的人：头 / 肩 / 背 / 左臂伸向提灯 / 两条蜷着的腿
        _sb.Draw(_px, new Rectangle(tx - 5, ty - 13, 10, 9), sil);          // 头
        _sb.Draw(_px, new Rectangle(tx - 6, ty - 4, 3, 3), sil);            // 颈
        _sb.Draw(_px, new Rectangle(tx - 9, ty - 2, 17, 6), sil);           // 肩
        _sb.Draw(_px, new Rectangle(tx - 10, ty + 3, 15, 10), sil);         // 背
        _sb.Draw(_px, new Rectangle(tx - 8, ty + 6, 4, 3), sil2);           // 背上衣褶
        _sb.Draw(_px, new Rectangle(tx - 16, ty + 4, 8, 4), sil);           // 左臂
        _sb.Draw(_px, new Rectangle(tx - 18, ty + 6, 4, 4), sil2);          // 手
        _sb.Draw(_px, new Rectangle(tx - 4, ty + 12, 9, 5), sil);           // 大腿
        _sb.Draw(_px, new Rectangle(tx - 6, ty + 16, 6, 8), sil2);          // 小腿
        _sb.Draw(_px, new Rectangle(tx + 3, ty + 14, 5, 10), sil2);         // 另一条腿
        _sb.Draw(_px, new Rectangle(tx - 8, ty + 24, 16, 2), new Color(0, 0, 0, 80));  // 脚下影
        // 轮廓光：海面反上来的一点冷白
        _sb.Draw(_px, new Rectangle(tx - 5, ty - 13, 10, 1), new Color(168, 180, 196, 220));
        _sb.Draw(_px, new Rectangle(tx - 10, ty + 3, 1, 10), new Color(150, 162, 180, 170));
        _sb.Draw(_px, new Rectangle(tx - 9, ty - 2, 17, 1), new Color(150, 162, 180, 160));
        // 栈桥：几道板缝，给下半屏一点结构
        for (int i = 0; i < 3; i++)
            _sb.Draw(_px, new Rectangle(0, 276 + i * 14, VW, 1), new Color(96, 86, 70, 40));
        // 缆绳
        for (int i = 0; i < 14; i++)
            _sb.Draw(_px, new Rectangle(tx + 8 + i, ty + 8 + (i % 4) * 2, 1, 1), new Color(126, 110, 78));
        _sb.Draw(_px, new Rectangle(tx + 20, ty + 10, 4, 3), new Color(104, 88, 60));
        // 提灯
        _sb.Draw(_px, new Rectangle(tx - 26, ty + 16, 5, 7), new Color(24, 20, 16));
        _sb.Draw(_px, new Rectangle(tx - 25, ty + 17, 3, 5), new Color(240, 196, 108, 230));
        for (int i = 1; i <= 3; i++)
            _sb.Draw(_px, new Rectangle(tx - 27 - i * 4, ty + 14 - i * 3, 14 + i * 8, 12 + i * 6),
                new Color(240, 190, 100, (int)(16 - i * 4)));

        DrawChoiceText();
    }

    void DrawChoiceText()
    {
        var head = ChoiceTitle;
        PixelFont.Draw(_sb, head, (VW - PixelFont.Measure(head)) / 2, 42, new Color(214, 202, 176));
        _sb.Draw(_px, new Rectangle(150, 64, VW - 300, 1), new Color(96, 92, 84, 180));

        PixelFont.Draw(_sb, ChoiceAsk, 96, 84, new Color(188, 184, 172));
        PixelFont.Draw(_sb, ChoiceAsk2, 96, 102, new Color(170, 166, 156));

        int y = 140;
        for (int i = 0; i < 2; i++)
        {
            bool sel = _choiceSel == i;
            var box = new Rectangle(96, y - 6, VW - 192, 20);
            if (sel)
            {
                _sb.Draw(_px, box, new Color(38, 34, 26, 220));
                _sb.Draw(_px, new Rectangle(box.X, box.Y, 2, box.Height), new Color(214, 176, 108));
            }
            string line = OptText[i];
            PixelFont.Draw(_sb, line, 106, y, sel ? new Color(244, 232, 206) : new Color(146, 140, 128));
            y += 44;
        }

        PixelFont.Draw(_sb, "上下 选   空格 说出口", 96, VH - 40, new Color(142, 132, 112));
        PixelFont.Draw(_sb, $"第{_layer}层梦 · 你没得选几次机会", VW - 176, VH - 40, new Color(96, 92, 84));
    }

    void DrawOutcome()
    {
        _sb.Draw(_px, new Rectangle(0, 0, VW, VH), new Color(4, 5, 7, 248));
        DrawPageEdges();
        bool tell = _choice == 0;
        var head = tell ? "告 诉" : "瞒 下";
        PixelFont.Draw(_sb, head, (VW - PixelFont.Measure(head)) / 2, 40,
            tell ? new Color(232, 206, 156) : new Color(150, 168, 186));
        _sb.Draw(_px, new Rectangle(120, 62, VW - 240, 1), new Color(110, 100, 80));

        string[] body = _stage == 2
            ? (tell ? Case2.OutcomeTell : Case2.OutcomeHide)
            : tell
            ? new[]
            {
                "汤姆听完没有抬头。他把那截缆绳在手腕上又绕了一圈，",
                "绕得很紧，像是要把什么东西拴住。",
                "",
                "“我知道。”他说。他早就知道了，只是没人肯说。",
                "",
                "他把骨头收进帆布包，站起来，把缆绳系在桩上。",
                "天亮了，海面平得像块铁。他终于肯回家了。"
            }
            : new[]
            {
                "你说船还没找到人，让他再等等。",
                "",
                "汤姆点点头，把缆绳松开，又攥紧。",
                "他还会在这里等下去，等一个不会回来的人。",
                "",
                "案卷里那一页“不属于本案的记录”，被你折了个角。",
                "折得很轻，可它一直在那儿。"
            };

        int by = 86;
        foreach (var line in body)
        {
            if (line.Length > 0)
                PixelFont.Draw(_sb, line, 116, by, tell ? new Color(214, 208, 192) : new Color(190, 194, 200));
            by += 20;
        }

        string lay = _layer switch { 1 => "一", 2 => "二", 3 => "三", 4 => "四", 5 => "五", _ => _layer.ToString() };
        string fin = $"第{lay}层梦 · 完";
        PixelFont.Draw(_sb, fin, (VW - PixelFont.Measure(fin)) / 2, 268,
            new Color(148, 138, 116));
        string hook = _stage == 2
            ? (tell ? Case2.HookTell : Case2.HookHide)
            : (tell ? "第二层：有人把灯重新点亮的那一夜。"
                    : "第二层：灯亮起来以后，他还在码头站着。");
        PixelFont.Draw(_sb, hook, (VW - PixelFont.Measure(hook)) / 2, 288, new Color(120, 130, 146));
        PixelFont.Draw(_sb, "Enter 收下这一夜", VW - 140, 314, new Color(132, 124, 108));
    }
}
