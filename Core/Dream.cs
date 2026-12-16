namespace 深梦物语;

/// <summary>四个梦能力。</summary>
public enum Ability { Back = 0, Echo = 1, Scan = 2, Ghost = 3 }

/// <summary>稳定度轴与能力代价。梦越用越薄，灯越用越暗。</summary>
public static class Dream
{
    public const int Max = 100;
    public static int Stable = 100;
    public static int[] Used = new int[4];
    public static int Recovered;          // 已靠关键物证回收的次数（≤3）

    public static int Cost(Ability a) => a switch
    {
        Ability.Back => 15,
        Ability.Echo => 9,
        Ability.Scan => 7,   // v34：扫描能开两条关键链，太便宜会让人只用它
        Ability.Ghost => 12,
        _ => 0
    };

    public static string Name(Ability a) => a switch
    {
        Ability.Back => "回溯",
        Ability.Echo => "共鸣",
        Ability.Scan => "扫描",
        _ => "重影"
    };

    public static string KeyName(Ability a) => a switch
    {
        Ability.Back => "R",
        Ability.Echo => "C",
        Ability.Scan => "Q",
        _ => "G"
    };

    /// <summary>关键物证只能由指定能力打开。</summary>
    public static bool GateMatch(string ev, Ability a) => ev switch
    {
        "EV_WICK" => a == Ability.Back,
        "EV_PILL" => a == Ability.Echo || a == Ability.Scan,
        "EV_WINDOW" => a == Ability.Ghost || a == Ability.Scan,
        _ => false
    };

    public static bool IsGated(string ev) => ev is "EV_WICK" or "EV_PILL" or "EV_WINDOW";

    public static void Reset()
    {
        Stable = Max;
        Used = new int[4];
        Recovered = 0;
    }

    /// <summary>还能撑几次回溯（按最贵的能力换算，给玩家一个"灯"的直觉）。</summary>
    public static int LampLeft => Stable <= 0 ? 0 : (Stable + 14) / 15;
}
