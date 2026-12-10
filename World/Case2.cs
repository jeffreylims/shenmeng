using System.Collections.Generic;

namespace 深梦物语;

/// <summary>
/// 第二关骨架（v28）：只跑通链路，文案全部为占位，等正式投喂词替换。
/// 结构对齐第一关：看现场 → 三件关键证物 → 对质 4 条 → 交卷 → 真相 → 抉择。
/// </summary>
public static class Case2
{
    public const int Stage = 2;
    public const string Scene = "room_engine";
    public const string Title = "接 案 · 灯 灭 之 后";
    public const string Time = "第二夜 · 23:10";

    public static readonly string[] Suspects = { "内德", "科尔", "贝蒂", "凯拉", "汤姆" };
    public const string Answer = "内德";

    // 三件关键证物（占位 ID，与第一关不重名）
    public static readonly string[] KeyEv = { "EV_LOG", "EV_WICK2", "EV_BOOT" };
    public static readonly string[] KeyName = { "值班簿", "灯芯剪口", "湿靴印" };

    // 时间轴四条（占位）
    public static readonly string[] TlNeed = { "EV_BODY2", "EV_LOG", "EV_WICK2", "EV_BOOT" };

    // 开场简报三行（占位）
    public static readonly string[] Brief =
    {
        "【第二关占位】死者：老穆，守夜人。地点：灯塔机房。",
        "说法：灯油烧干，他自己踩空，摔在油泵边。",
        "对不上的：值班簿写他整夜在机房，靴印却是从铁梯上去、没有再下来。"
    };

    public const string BriefTail = "先看油泵边的现场。铁梯在机房西侧。";

    public static readonly string[] Truth =
    {
        "【第二关占位·真相】值班簿的那一页是内德补的。",
        "老穆上梯子换灯芯，他在下面抽走了梯脚的木楔。",
        "",
        "灯芯的剪口太齐——那不是失手，是有人剪好了等他上去。",
        "油泵边的靴印只有上去的，没有下来的。",
        "",
        "这条真相的正式文案，等投喂词替换。"
    };

    public static readonly string[] Wrong =
    {
        "你把这一夜推到一个人身上，可对不上的地方还摆在那儿。",
        "",
        "值班簿为什么只改了一行？靴印为什么只有上去的？",
        "灯芯剪得那么齐，是谁的手？",
        "",
        "天快亮了。这个梦还没醒。"
    };

    // 交卷后抉择（占位）：两段文案对应“交上去 / 压下来”
    public static readonly string[] OutcomeTell =
    {
        "【第二关占位·交上去】你把补过的那页值班簿誊清，签了名。",
        "",
        "内德被带走的时候没说话，只回头看了一眼铁梯。",
        "灯塔重新亮起来，海面上什么都没有。"
    };

    public static readonly string[] OutcomeHide =
    {
        "【第二关占位·压下来】你把那页折起来，塞回案卷最底下。",
        "",
        "内德照旧守他的夜班。灯亮了，可你总觉得那盏灯是借来的。",
        "案卷里多了一页不属于本案的记录。"
    };

    public const string HookTell = "第三层：灯亮之后，还有人没下梯子。";
    public const string HookHide = "第三层：灯亮着，梯子上站着一个人。";
}
