using Microsoft.Xna.Framework;

namespace 深梦物语;

partial class Game1
{
    static readonly string[] RecordLines =
    {
        "我总在核对时间。钟快了一分，我会记下；表慢了一格，我会校回来。",
        "这一夜，有人把表停在 21:40。我盯着那个刻度看了很久。",
        "我想起自己也在等——等一个不会响的声音，等一句我没说出口的话。",
        "（这一页不属于本案。它只是我带来的，又被我夹进了这里。）"
    };

    /// <summary>瞒下 = 折角；告诉 = 平整。折角只是这页的状态，不改线索。</summary>
    bool RecordFolded => _choice == 1;

    void DrawRecordPage(int x, int y, int w, int h)
    {
        int px0 = x + 18, py = y + 40, pw = w - 36;
        _sb.Draw(_px, new Rectangle(px0, py, pw, h - 78), new Color(35, 30, 24, 235));
        _sb.Draw(_px, new Rectangle(px0, py, pw, 1), new Color(120, 104, 78));

        PixelFont.Draw(_sb, "不属于本案的记录", px0 + 14, py + 12, new Color(226, 200, 152));
        _sb.Draw(_px, new Rectangle(px0 + 14, py + 30, pw - 28, 1), new Color(92, 82, 62, 170));

        int ly = py + 40;
        foreach (var line in RecordLines)
        {
            var col = line.StartsWith("（") ? new Color(140, 132, 116) : new Color(208, 198, 178);
            var parts = PixelFont.Wrap(line, pw - 34);
            foreach (var p in parts)
            {
                PixelFont.Draw(_sb, p, px0 + 16, ly, col);
                ly += 16;
            }
            ly += 6;
        }

        string fold = RecordFolded ? "折角 · 已折" : "折角 · 平整";
        PixelFont.Draw(_sb, fold, px0 + pw - 16 - PixelFont.Measure(fold), py + 12,
            RecordFolded ? new Color(216, 164, 104) : new Color(140, 136, 126));

        // 右上角折角
        if (RecordFolded)
        {
            _sb.Draw(_px, new Rectangle(px0 + pw - 14, py, 14, 14), new Color(72, 60, 44));
            _sb.Draw(_px, new Rectangle(px0 + pw - 14, py, 1, 14), new Color(30, 25, 20));
            _sb.Draw(_px, new Rectangle(px0 + pw - 14, py, 14, 1), new Color(30, 25, 20));
        }

        string hint = "第二层梦里，这页还有下文。";
        PixelFont.Draw(_sb, hint, px0 + pw - 16 - PixelFont.Measure(hint), py + h - 108,
            new Color(108, 104, 94));
    }
}
