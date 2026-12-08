# 素材合规清单 v18（第一关封板）

核对日期 2026-12-08。统计口径：`assets/` 下实际入库文件。

## 一、逐条清单

| 素材 | 数量/位置 | 来源 | 许可 | 署名要求 | 商用 |
|---|---|---|---|---|---|
| 地图瓦片（地表/墙/地板/屋顶/海面/沙/栈桥/礁石） | 84 · `px2/tiles/` | 本项目脚本原创（`tools/paint_ground*.py`、`paint_indoor.py`、`paint_facade.py`、`paint_shore.py`、`paint_signs.py`、`gen_px_interior.py`） | 项目自有 | 无 | 可 |
| 旧版瓦片 | 15 · `px2/tiles_orig/` | 同上脚本早期输出 | 项目自有 | 无 | 可（当前地图未引用，仅留档） |
| 七人帧表 | 7 · `px2/chars/*.png` | Universal LPC Spritesheet Character Generator 分层素材，`tools/compose_lpc.py` 合成 | **CC-BY-SA 3.0**（上游双许可 CC-BY-SA 3.0 / GPL 3.0，本项目只走 CC-BY-SA 分支） | **必须署名**，见 `chars/LICENSE-lpc.txt` | 可，但这 7 张及其派生需同许可共享 |
| 七人立绘（常规 + tense） | 14 · `px2/portraits/`、`px2/portraits/hi/` | 本项目用图像生成模型产出（7 人 × 2 态） | **商用授权待确认** | 未定 | **待确认，暂不列入可商用清单** |
| 家具/道具 | 39 · `px2/props/` | 本项目脚本原创（`paint_props*.py`、`paint_life_props.py`） | 项目自有 | 无 | 可 |
| 现场物件 | 23 · `px2/obj/` | 本项目脚本原创（`gen_px_interior.py` 等） | 项目自有 | 无 | 可 |
| 装饰小物 | 13 · `px2/decor/` | 本项目脚本原创 | 项目自有 | 无 | 可 |
| 特效贴图（光晕/暗角/扫描环等） | 8 · `px2/fx/` | 程序生成（`InitAbilityFx`、PIL 光晕） | 项目自有 | 无 | 可 |
| 点阵字体图集 | 2 · `px2/font/font12.png` + `.json` | Noto Sans CJK 二值化派生（`tools/gen_px_font.py`） | **SIL OFL 1.1** | 保留许可说明，见 `font/LICENSE-OFL.txt` | 可，随附 OFL |
| 音效占位 | 10 · `assets/audio/*.wav` | 本项目脚本合成正弦/噪声 | **CC0（项目自行释出）** | 无 | 可，可整条替换 |
| 梦图小图 | 7 · `px2/mapthumbs/` | 本项目脚本按地图+家具生成（`tools/gen_map_thumbs.py`） | 项目自有 | 无 | 可 |
| 环境底噪 | 1 · `assets/audio/ambient_waves.wav` | 本项目脚本合成 | CC0 | 无 | 可 |
| 过场画面 | 3 段 · 代码程序绘制（`Game1.Cutscene.cs`） | 项目原创 | 项目自有 | 无 | 可 |

## 二、结论

- **可商用（有条件）**：项目原创瓦片/家具/物件/装饰/特效/音效（无附加条件）；LPC 7 张帧表（CC-BY-SA 3.0，保留署名并同许可共享这 7 张及其改动）；点阵字体（OFL 1.1，随附许可）。
- **待确认，暂不可商用**：14 张 AI 立绘（含 tense）。在拿到明确商用授权前，发行版应替换为自绘或授权素材，或整体去掉立绘改用 LPC 半身裁切。
- **已剔除**：本仓库不含任何商业游戏解包、盗用图包、来源不明素材；`assets/` 全部文件均能对应到上表来源或本项目脚本。
- **存疑单列**：无（除 AI 立绘授权一项外，无来源不明项）。

## 三、署名落地

- 游戏内 credits / 发行说明需包含：
  - “Character sprites built on Universal LPC Spritesheet Character Generator (CC-BY-SA 3.0), modified by 深梦物语 project.”
  - 字体：Noto Sans CJK, SIL OFL 1.1。
- 仓库内许可文件：`assets/px2/chars/LICENSE-lpc.txt`、`assets/px2/font/LICENSE-OFL.txt`。
