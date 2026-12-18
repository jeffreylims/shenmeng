using System;

namespace 深梦物语;

/// <summary>
/// 字符 → 贴图名。规则照旧地图约定，但过渡只用单格贴边，不再四向乱铺。
/// </summary>
public static class Terrain
{
    public static readonly string Solid = "#%^&wxX1234T L";   // 空格无效，单独处理

    public static bool IsSolid(MapData m, int x, int y)
    {
        char c = m.At(x, y);
        if (c == '#' || c == '%' || c == '^' || c == '&' || c == 'w' || c == 'X') return true;
        if (c == '1' || c == '2' || c == '3' || c == '4') return true;
        if (c == 'T' || c == 'L') return true;
        if (c == '~') return true;
        if (c == 'x') return true;
        if (c == 'k') return true;
        if (c == 'K') return true;   // 后厨门：只存在，不通行
        return false;
    }

    /// <summary>返回 (tile 名, 是否地板格)。</summary>
    public static string TileName(MapData m, int x, int y, double tt, out bool floorLayer)
    {
        floorLayer = false;
        char c = m.At(x, y);
        int h = Math.Abs(x * 7 + y * 13) % 3;
        int hv = Math.Abs(x * 13 + y * 29);

        if (m.IsRoom)
        {
            switch (c)
            {
                case '.':
                case '_':
                    if (m.Name == "room_engine") return "floor_stone";
                    return m.At(x, y - 1) == '#' ? "floor_wood_top" + h : "floor_wood" + h;
                case 'F': return m.Name == "room_engine" ? "floor_stone" : "floor_wood_dark";
                case 'K': return "door";   // 后厨那扇门：画出来，但推不开
                case '#':
                    if (x == 0) return "wall_left";
                    if (x >= m.W - 1) return "wall_right";
                    // 室内最靠前的那几排：地板铺到底，只用一层暗影收边。
                    // 原来是一整面石头墙，占掉小半个屏幕，像站在院子里
                    if (y >= m.FrontY) return "floor_wood" + h;
                    return "wall_wood";
            }
        }

        switch (c)
        {
            case '.': return "grass" + (hv % 6);
            case ',':
                // 土格贴草的那一侧才带草边，草格不画边，避免两层边叠成花边
                if (m.At(x, y - 1) == '.') return "grass_dirt_n";
                if (m.At(x, y + 1) == '.') return "grass_dirt_s";
                if (m.At(x - 1, y) == '.') return "grass_dirt_w";
                if (m.At(x + 1, y) == '.') return "grass_dirt_e";
                return "dirt" + h;
            case 's':
                if (m.At(x, y - 1) == '~') return "sand_water_n";
                if (m.At(x, y + 1) == '~') return "sand_water_s";
                if (m.At(x - 1, y) == '~') return "sand_water_w";
                if (m.At(x + 1, y) == '~') return "sand_water_e";
                if (m.At(x, y + 1) == '.') return "grass_sand_s";
                return "sand" + (hv % 4);
            case '~': return "water" + (hv % 4);
            case 'k':
                {
                    // 礁群底：跟着周围的滩面铺，别在沙滩上露出整块水
                    if (m.At(x, y + 1) == 's' || m.At(x, y - 1) == 's'
                        || m.At(x - 1, y) == 's' || m.At(x + 1, y) == 's') return "sand0";
                    if (m.At(x, y + 1) == '~' || m.At(x - 1, y) == '~' || m.At(x + 1, y) == '~') return "water0";
                    return "grass" + h;
                }
            case 'r':
                {
                    char up = m.At(x, y - 1);
                    if (up != 'r' && up != '~') return "cliff" + (Math.Abs(x * 3 + y * 7) % 4);
                    return "rock" + (Math.Abs(x * 5 + y * 11) % 6);
                }
            case '=':
            case 'o': return "deck" + h;
            case 'R': return "rail";
            case '#':
                {
                    char up = m.At(x, y - 1);
                    if (up == '^' || up == '&') return "wall_eave";
                    if (up == '#')
                    {
                        char up2 = m.At(x, y - 2);
                        if (up2 == '^' || up2 == '&') return "wall_top";
                    }
                    return "wall_stone";
                }
            case '%':
                // 灯室中间那块灯座单独画（lampbase.png），这里不铺地砖
                if (m.IsRoom) return null;
                return "wall_stone";
            case '^':
                {
                    char up = m.At(x, y - 1);
                    char dn = m.At(x, y + 1);
                    if (up != '^' && up != '&') return "roof_ridge";
                    if (dn == '#' || dn == 'w' || dn == '%') return "roof_eave";
                    return "roof_mid" + (h % 2);
                }
            case 'y': return "roof_side";
            case '&': return "roof_mid" + (h % 2);
            case 'x': return "grass" + h;
            case 'F': return m.Name == "room_engine" ? "floor_stone" : "floor_wood" + h;
            case 'w': return "window";
            case 'D': return "door";
            case 'd': return "deck0";
            case 'e': return "door";
        }
        // 物件格/标记格：按邻居给一块地面，不让地图漏黑
        if (m.At(x, y + 1) == ',' || m.At(x, y - 1) == ',') return "dirt" + h;
        if (m.At(x, y + 1) == 's' || m.At(x, y - 1) == 's') return "sand" + (hv % 4);
        return "grass" + h;
    }
}
