# BUILD · 音效与输入适配 v17（第八批）

版本 v17 · 2026-12-08
前置：v16（`5bcdaec`）画面收口已合入。玩法链路、稳定度/轮回/抉择/存档字段均未回退。

## 一、最小音效集

目录 `assets/audio/`，10 条占位 WAV（22050Hz 单声道，16bit），全部为本项目脚本合成的原创正弦/衰减音，按 CC0 释出，可整条替换为正式素材，文件名保持不变即可生效。

| 文件 | 事件 | 触发点 | 音量 |
|---|---|---|---|
| step.wav | 脚步 | 走路位移累计每 26px | 0.45 |
| look.wav | 查看物件 | `TryInteract()` 进入 | 0.55 |
| ab_back.wav | 回溯 | `TryAbility(Back)` | 0.7 |
| ab_res.wav | 共鸣 | `TryAbility(Echo)` | 0.7 |
| ab_scan.wav | 扫描 | `TryAbility(Scan)` | 0.7 |
| ab_ghost.wav | 重影 | `TryAbility(Ghost)` | 0.7 |
| evidence.wav | 关键物证入案卷 | 两处 `_evidence.Add(...)` 成功点 | 0.8 |
| wrong.wav | 错挂 / 误排除 | 线索被标成「已排除」 | 0.7 |
| choice.wav | 告诉 / 瞒下确认 | 抉择确认 | 0.8 |
| wake.wav | 稳定度归零强制苏醒 | `Dream.Stable<=0` 触发点 | 1.0 |

通道：`Core/Sfx.cs`。`Sfx.Load(root)` 扫描目录，逐条 try/catch 装载；`Sfx.Play(name, vol)` 找不到条目直接返回。
- 目录缺失、文件损坏、无声卡（xvfb/无头）均静默，不抛异常、不阻塞主循环。
- 统一主音量 `Sfx.Master`（默认 0.9）+ `Sfx.Muted` 开关。
- 无头自测实测 `已装载 0`（无音频设备），但有 10 条文件在位，逻辑分支正确。

BGM 本批未做（按要求暂缓）；如后续加，只做浪/风/炉火的低循环环境底噪，走同一 `Sfx` 通道。

## 二、输入抽象

新增 `Core/InputActions.cs`：

- 动作枚举 `Act`：`Confirm / Back / MenuUp / MenuDown / AbilityBack / AbilityRes / AbilityScan / AbilityGhost / Case / DreamMap / Save / Load`（12 个）。
- `InputFrame.Read(kb, prevKb, gp, prevGp, touch, touchMode, menuMode)` 把键盘、手柄、触屏三路合成一帧：`Move` 向量 + 各动作按下沿。
- `Game1.Update()` 不再逐设备判键，只读 `_in`；`pressedSpace / prsR / prsC / prsQ / prsG / prsM / pressedJ / F5 / F9` 全部由动作映射而来，移动直接用 `_in.Move`。

映射表：

| 动作 | 键盘 | 手柄 | 触屏 |
|---|---|---|---|
| 移动 | WASD / 方向键 | 左摇杆（>0.22）/ 十字键 | 左下四向虚拟键 |
| Confirm | Space / Enter | A / Start | A 圆键 |
| Back | Esc | B | B 圆键 |
| 回溯 | R | LB | —（触屏走案卷/能力条，本轮未加第四键） |
| 共鸣 | C | LT（>0.35 按下沿） | — |
| 扫描 | Q | RB | — |
| 重影 | G | RT（>0.35 按下沿） | — |
| 案卷 | J | X | 案 方键 |
| 梦图 | M | Y | — |
| 存档 / 读档 | F5 / F9 | — | — |

触屏布局（内部 640×360 坐标，半透明深底 + 亮边）：
- 四向键 46×46，中心 (83,283)/(83,357)/(37,321)/(125,321)；
- A 圆形 46px @ (516,250)；B 圆形 42px @ (570,254)；案 46×30 @ (470,210)。
- 触摸设备自动开启（`TouchPanel.GetCapabilities().IsConnected`），也可 `--touch` 强制显示用于出图。
- 触屏下键盘提示自动改写为「左下手 走 / A 查看 / B 走开 / 案 案卷」，不出现 WASD、空格字样；提示行上移避开按键区。

验收图：`docs/px/v17_touch.png`（酒馆内，四向键 + A/B + 案卷键布局）。

## 三、验收

- `dotnet build -c Release`：0 error（1 条历史 warning：`Game1.Choice.cs:_choiceT` 未使用）。
- `--selftest`：**FAILS:0**（新增 6 条：音频目录缺失不崩、占位音效在位、动作枚举 12 个齐全、触屏 A→确认、触屏 B→返回、手柄 A + 左摇杆映射）。
- lint 未新增素材，瓦片/人物张数不变，仍 153 张 PASS。

## 四、本批改动文件

- 新增 `Core/Sfx.cs`、`Core/InputActions.cs`、`Game1.Touch.cs`
- 新增 `assets/audio/*.wav`（10 条占位）
- 修改 `Game1.cs`（输入读取/移动/触屏绘制挂点/音效触发/提示改写）、`Game1.Abilities.cs`（能力音、入案音、苏醒音）、`Game1.Mystery.cs`（错挂音）、`Game1.Selftest.cs`（新断言）、`Program.cs`（`--touch`）
- 新增 `docs/px/v17_touch.png`

## 五、仍未做（照旧暂缓）

过场重画、梦图层小图、后六关、正式配乐与配音。
