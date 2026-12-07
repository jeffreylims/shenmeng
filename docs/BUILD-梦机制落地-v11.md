# BUILD 记录 · 第二批「开场接案 + 梦机制落地」v11

引擎：MonoGame 3.8.6.1 / .NET 8（未换引擎）
构建：`dotnet build -c Release` → 0 error
自测：`--selftest` → 40 项，**FAILS:0**

---

## 一、本批落地清单

### 1) 开场接案（P0）

- `StartBriefing()`：落地即弹「接案 · 灰角灯」三行——
  死者奥斯（灯塔看守人）/ 地点灯塔值班室；镇上说法「心疾发作，人自己倒下的」；对不上的「船是撞礁沉的，灯塔又是 21:55 就没了火」。
  底部一行「进门先看遗体。值班室在村口东边，灯塔脚下。」，空格接案；接案期间阻断移动/案件/能力输入。
- 右侧常驻目标卡 `DrawObjectiveCard()`，四阶段：
  0 看遗体 / 1 凑三件关键证物 x/3（缺项点名 灯芯·药瓶·窗栓）/ 2 对质镇上的人 x/4 / 3 案卷交卷（Enter）。
- 指向 `DrawPointer()`：屏内画脉冲方框，屏外贴左右边缘画点线箭头 + 「遗体」「值班室」标签。
- `DrawFirstSight()`：值班室四反常（遗体 / 椅子压痕 / 停摆怀表 / 窗栓）首屏即带角括号 + 名称，未入案才画，不依赖能力。
- 分阶段按键提示：无证物只出「WASD 走 空格 走近看」；拿到第一件证物后解锁 R/C/Q/G 行；阶段 ≥1 后补 J 案卷、M 梦图提示。

### 2) 梦专属推理机制（P0）

- **漂移即路线** `World/DreamRoute.cs`：三点 —— 机房空地 (7,10) amp7/per3.4、礁石撞痕 (8,9) amp6/per4.2、值班室椅子压痕 (7,7) amp3/per5.0。
  `Offset(spot,t,seed,scene)` 做层叠正弦位移；层数越深越平（calm = 1/(1+0.55(layer-1)），与「下一层梦更容易看清」同口径）；`Heat()` 给 0..1 剧烈度。
- `DrawDrift()`：同一点画三份错开的**地面切片**（浅色块 + 亮顶边 + 暗底边），再叠 7 帧位移轨迹线与两道脚印，做成可观察的梯度而非单点高亮。
- `DriftTutorial()`：首次走进 90px 弹「这里的痕迹在挪 —— 会动的地方，是人停过的地方。」（每场景一次）。
- **假线索识破** `Game1.Mystery.cs`：开局 `SeedFakeClue()` 把「镇上的说法｜心疾发作，自己倒下。说法太顺，像背过一遍。」插在案卷第一条，带「待核」小标。
  `CycleClueMark(±1)`：案卷线索栏 ←→ 在 未标 → 存疑 → 已排除 三态循环；**系统不判真假**，只记玩家判断。`link_fake()` 对六人各给不同矛盾理由。
- **反面物证四类** `ReverseEv = {EV_COAT 方位, EV_WATCH 时间, EV_PHOTO 人物, EV_OIL 物品}`；凑齐 `AfterEvidence()` 追加线索「被删的那一页｜雨衣从里侧挂出、表停在 21:40、船照少一个人、油桶底有刮痕——四件事同在一夜，没有一件是自己发生的。」每件只给现象。

### 3) 轮回与稳定度收口（P1）

- `NextLayer(why)`：失败/苏醒进下一层，**保留**已入案物证、足迹、线索与标记；只重置漂移 seed 与伪线索标记；回 village (42,21)；横幅「第 N 层 · … 下一层梦更容易看清。」不清档。
- 稳定度归零 → `_awake` 页 → 空格 → `NextLayer("醒了，但案子还在")`。
- **C 双义拆分**：世界「共鸣 C」保留；案卷挂人改为 **L**；案卷提示逐条写明当前上下文键位（上下 选反常 / ←→ 存疑·排除 / L 挂到人身上 / Tab 切栏 / J 关上）。
- 交卷门槛：`PressCount >= 4`（不足给「还得再问 N 个人」）；案卷标题常显 `已对质 x/4 · 反面 x/4 · 灯 N 次`，层数 >1 时标题改为「第N层 · 醒了，案子还在」。

---

## 二、源码行数

| 文件 | 行数 | 说明 |
|---|---|---|
| `Game1.cs` | 1508 | 主循环/案卷/挂人/时间轴/对质/存档/HUD（本批改） |
| `Game1.Guidance.cs` | 314 | 新增：接案页/目标卡/箭头/四反常/漂移/教学/梦图 |
| `Game1.Mystery.cs` | 100 | 新增：伪线索/标记/反面物证/轮回/层横幅 |
| `Game1.Abilities.cs` | 307 | 四能力/稳定度/特效（第一批） |
| `Game1.Selftest.cs` | 170 | 无头自测 40 项 |
| `Core/Dream.cs` | 59 | 稳定度轴 + ev_gate |
| `Core/PixelFont.cs` | 105 | 新增 `Clip()` 按像素截断 |
| `World/DreamRoute.cs` | 43 | 新增：漂移点/偏移/热度 |
| `Program.cs` | 50 | 新增 `--brief` `--map` `--cycle` |

## 三、新增字段 / 机制名

- 存档：`layer`(int) `marks`(Dictionary<string,int>) `visited`(string[])；旧档缺字段按 1 / 空初始化。
- 状态：`_layer`、`_clueMark`、`_driftSeed = layer*7+3`、`_layerToast`、`_dreamMap`、`_briefing`。
- 常量：`FakeClue`、`FakeText`、`ReverseClue`、`ReverseEv[4]`、`DreamRoute.Spots[3]`。
- 计算属性：`Stage`（0..3）、`KeyCount`（关键链 x/3）、`ReverseCount`、`PressCount`。

## 四、验收物（`docs/px/`）

| 图 | 内容 |
|---|---|
| `mg_brief.png` | 接案三行 + 「空格 接案」 |
| `mg_office_four.png` | 值班室四反常（遗体/椅子/怀表/窗栓 括号+名称）+ 目标卡 |
| `mg_drift.png` | 机房漂移痕迹（三份错开地面切片）+ 教学横幅 |
| `mg_case_marks.png` | 案卷存疑/已排除状态 + 反面 4/4 + 伪线索「待核」 |
| `mg_cycle.png` | 失败轮回后案卷：第2层、4 条佐证全留、存疑标记保留 |
| `mg_dreammap.png` | M 梦图：层数 / 三漂移点 / 热度条 / 统计 |

自查结论：三条关键物证未用对应能力时不入案（自测 1–3 项 PASS）；普通查看只出现象文案且不含结论词；伪线索无系统真假标签；轮回后已入案佐证仍在。

## 五、改动清单

1. `assets/data.json`：`coat` 加 `rv=place`、view 改「从里侧挂上去、岸上木门关得好好的」；`watch` `rv=time`；`oil` `rv=item` + 桶底白结晶；`photo` 补 `ev=EV_PHOTO` `rv=person`、view 改「最右边空出半个身位，边上还留着半只鞋」。
2. `Game1.cs`：M 梦图、接案阻断、苏醒走 NextLayer、交卷门槛 4、L 挂人、线索 ←→ 标记、标题栏、分阶段 HUD/底栏、存档三字段、`TryLink` 伪线索分支。
3. 新增 `Game1.Guidance.cs` / `Game1.Mystery.cs` / `World/DreamRoute.cs`，未继续往 `Game1.cs` 堆长函数。
4. `Core/PixelFont.cs` 加 `Clip()`，修案卷长文案串列。

## 六、未做（下一批）

- 美术欠账：obj 22 张小物件、decor 11 张、4 张 props、旧头像重画。
- 前景遮挡层（门框/桌角/树枝）、地面纵深。
- 结局抉择（告不告诉汤姆）、三张过场画、主角现实记忆埋点。
- 后六关内容、梦图小图重画。

## 七、复现

```bash
cd 深梦物语
dotnet build -c Release
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --selftest
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene room_office --brief --shot docs/px/mg_brief.png --frames 15 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene room_office --at 12,10 --shot docs/px/mg_office_four.png --frames 15 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene room_engine --at 8,11 --shot docs/px/mg_drift.png --frames 15 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene room_office --case --shot docs/px/mg_case_marks.png --frames 15 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene village --cycle --shot docs/px/mg_cycle.png --frames 15 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene room_engine --at 8,11 --map --shot docs/px/mg_dreammap.png --frames 15 --nonarr
```
