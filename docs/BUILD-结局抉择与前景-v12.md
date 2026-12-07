# BUILD 记录 · 第三批「结局抉择 + 空间前景」v12

引擎：MonoGame 3.8.6.1 / .NET 8
构建：`dotnet build -c Release` → 0 error
自测：`--selftest` → **50 项 FAILS:0**
素材 lint：135 张 **FAILS:0**

---

## 一、结局抉择（P0）

- 指认霍尔曼正确 → 真相页 → `Enter 去码头` → 抉择页（**不再是单页直收**）。
- 抉择页：`码头 · 天快亮了`，汤姆蹲在栈桥尽头、脚边一盏提灯，题目两行、
  两个选项上下选、空格确认：
  - 告诉他：你儿子在船上，回不来了 / 把骨头交给他，让他自己系好缆绳
  - 瞒下：船还没找到人，再等等 / 把那一页记录收进案卷，不给他看
- 两套结局文案：
  - 告 诉（暖）：汤姆把缆绳绕紧、收下骨头、系在桩上，"天亮了，海面平得像块铁。他终于肯回家了。"
  - 瞒 下（冷）：他还会等一个不会回来的人；案卷里"不属于本案的记录"被折了个角。
- 两页都收在 `第一层梦 · 完`，并留一句通往第二层的钩子（两套各一句）。
- 抉择写档：`SaveData.choice`（0 告诉 / 1 瞒下 / null 未选），读档回填，自测两套各跑一遍。
- 失败页保持原样：不骂人、把对不上的三处摆回去，Enter 可回案卷；抉择只在指认正确后出现。

## 二、空间前景遮挡（P0）

- 新增 `World/Foreground.cs`：前景件按底边 y 与人物同序排，底边更靠下就盖住人；
  和家具的中景排序分开——家具能绕到后面，前景贴着镜头。
- 五类画法：`Post` 门框立柱、`Beam` 门楣/靠墙板条、`Plank` 桌角/柜台前沿/栈桥板条、
  `Rail` 码头栏杆、`Branch` 低垂树枝、`Rock` 近景礁石棱。
- 落地位置：
  - 值班室：门口两侧立柱 + 门楣 + 右下桌角；
  - 酒馆：门口立柱 + 门楣 + 柜台前沿 + 靠墙板条 + 右下桌角；
  - 机房：门框；村口：码头栏杆、低垂树枝、近处木箱角；礁石滩：两处近景礁石棱。
- 效果：站在门里侧时身体被门框和门楣切掉一截，走出即恢复；桌角压住下半身。

## 三、地面纵深（P0）

- `Depth.Scale/Alpha`：以相机视口 55% 处为基准，纵向偏移 ±55% 视高映射到 0.84–1.16 缩放、0.86–1.00 不透明度。
- 人物按脚底为锚点缩放（不改变落点），现场物件按格底为锚点缩放；
  远处人小且淡、近处人大且实，脚底始终贴在地面。
- 自测：远处比近处小、远处比近处淡、极值不出 0.80–1.20。

## 四、美术收口（P1，部分）

- 新增 `tools/shade_sprites.py`：给现有小图补一层光（上缘冷白、左右收边、下缘压暗，超色按频次收档）。
- 已处理：`obj` 22 张（10–12 色 → 18–22 色）、`decor` 11 张、`props` 里 boat / reef / corpse / coat 4 张。
- 未重画（下一批）：七人半身像仍是旧版；村口房体、礁石滩大片滩面、其余 props 未逐张重画。

## 五、源码行数

| 文件 | 行数 |
|---|---|
| `Game1.cs` | 1549 |
| `Game1.Choice.cs` | 138（新增，抉择与两套结局） |
| `World/Foreground.cs` | 189（新增，前景层 + 纵深） |
| `Game1.Guidance.cs` | 314 |
| `Game1.Mystery.cs` | 100 |
| `Game1.Abilities.cs` | 307 |
| `Game1.Selftest.cs` | 197（50 项） |
| `World/DreamRoute.cs` | 43 |

## 六、新增字段 / 机制名

`_choice`(−1/0/1)、`_choiceOpen`、`_choiceSel`、`SaveData.choice`；
`FgStyle{Post,Beam,Plank,Rail,Branch,Rock}`、`FgItem`、`Foreground.Items/SortByDepth/Draw`、`Depth.Scale/Alpha`。

## 七、验收图（`docs/px/`）

| 图 | 内容 |
|---|---|
| `mg_choice.png` | 抉择页：汤姆剪影 + 提灯 + 两选项 |
| `mg_end_tell.png` | 告诉结局（暖） |
| `mg_end_hide.png` | 瞒下结局（冷） |
| `mg_fg_office.png` | 值班室：人站在门框后，被立柱与门楣切掉 |
| `mg_fg_tavern.png` | 酒馆：门口立柱挡住人 |
| `mg_depth.png` | 村口：远处科尔小且淡、近处霍尔曼大且实 |
| `mg_island_art.png` | 礁石滩：近景礁石棱 + 补光后的船/礁/尸/衣 |

## 八、复现

```bash
cd 深梦物语 && dotnet build -c Release
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --selftest
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --choice --shot docs/px/mg_choice.png --frames 12 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --outcome tell --shot docs/px/mg_end_tell.png --frames 12 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --outcome hide --shot docs/px/mg_end_hide.png --frames 12 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene room_office --at 9,12 --shot docs/px/mg_fg_office.png --frames 15 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene room_tavern --at 10,12 --shot docs/px/mg_fg_tavern.png --frames 15 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene village --at 40,24 --shot docs/px/mg_depth.png --frames 15 --nonarr
```
