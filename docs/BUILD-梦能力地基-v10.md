# BUILD · 第一批 梦能力地基（v10）

## 版本
- 包：`深梦物语-mono-v10.zip`
- 引擎：MonoGame 3.8.6.1 / .NET 8.0（未变更）
- 构建：`dotnet build -c Release` → 0 warning / 0 error
- 无头自测：`--selftest` → **FAILS:0**（19 项）

## 各文件行数
| 文件 | 行数 | 说明 |
|---|---|---|
| `Game1.cs` | 1396 | 主循环 / 渲染 / 交互 / 案卷 / 存档（本批新增键位、ev_gate、时间轴锁、灯光衰减） |
| `Game1.Abilities.cs` | 306 | 新增：能力触发、稳定度消耗、四段能力画面、苏醒页、柔光提灯 |
| `Game1.Selftest.cs` | 123 | 新增：无头自测 |
| `Core/Dream.cs` | 59 | 新增：稳定度轴 + 能力表 + ev_gate 映射 |
| `Core/Px.cs` | 45 | — |
| `Core/PixelFont.cs` | 88 | — |
| `World/Data.cs` | 57 | — |
| `World/Interact.cs` | 72 | — |
| `World/MapData.cs` | 40 | — |
| `World/Props.cs` | 27 | — |
| `World/Terrain.cs` | 106 | — |

## 稳定度 / 能力字段名
| 位置 | 字段 | 含义 |
|---|---|---|
| `Core/Dream.cs` | `Dream.Stable` | 当前稳定度，开局 100 |
| | `Dream.Used[4]` | 四能力各自使用次数 |
| | `Dream.Recovered` | 已靠关键物证回收的次数（上限 3） |
| | `Dream.Max` | 100 |
| | `Dream.Cost(a)` | R 15 / C 9 / Q 5 / G 12 |
| | `Dream.GateMatch(ev, a)` | 关键物证 ↔ 能力 白名单 |
| | `Dream.IsGated(ev)` | `EV_WICK / EV_PILL / EV_WINDOW` |
| | `Dream.LampLeft` | 按最贵能力折算"灯还能撑几次"（案卷右上显示） |
| `Game1` | `LightFactor` | `clamp(Stable/100, 0.16, 1)`，全镇灯光乘这个系数 |
| | `_fxKind / _fxT` | 当前能力特效与剩余时长（1.5 s） |
| | `_awake` | 稳定度归零后的强制苏醒页 |
| | `TlNeed[]` | 时间轴四段各自需要的证物 |
| `SaveData` | `stable`(int?) | 旧档缺字段按 100 |
| | `uses`(int[4]) | 各能力使用次数 |
| | `recovered`(int) | 回收计数 |

## 本批改动清单
1. **四能力绑键**：世界状态下 R 回溯 / C 共鸣 / Q 扫描 / G 重影；案卷内 C 仍是"挂到人身上"，两处不冲突。
2. **稳定度轴**：开局 100，按能力扣分；每拿到一条关键物证回收 +10（最多 3 次）；降到 0 强制苏醒（本批为判定 + 一页文案，苏醒演出留第二批）。
3. **灯光视觉化**：所有场景光源强度乘 `LightFactor`；稳定度 ≤20 时场景光全灭、压暗遮罩加强，只剩主角提灯（10 层柔光）；不显示数字条，案卷右上写"灯还可撑 N 次"。
4. **ev_gate**：`EV_WICK→R`、`EV_PILL→C/Q`、`EV_WINDOW→G/Q`。普通空格查看这三件只出现象文案 + "只看得见表皮"提示，不写入案卷；其余佐证（椅子、怀表、发绳、账本、船骨等）普通查看仍入案。
5. **能力画面**（1.5 s，`_fxT` 走完自动淡出）：
   - R：物件 3 倍冷蓝三层重影 + 胶片抖动 + 竖向划痕 + 手/剪子动作轮廓（无脸）。
   - C：34 粒冷色碎点带尾迹由外向内聚拢，收成亮核，配情绪碎片文案。
   - Q：双圈渐隐（外圈先扩、内圈延迟）+ 横向扫线 + 四角括号。
   - G：红/青两版物件框错开 20px 叠放，中间撕裂缝，不指明哪版是真的。
6. **能力作用点**：就近 64px 内物件；没有物件只回"这里看不出异样"且不扣稳定度。
7. **案卷不泄底**：时间轴四段需持有 `EV_LEDGER / EV_WATCH / EV_WICK / EV_BOAT` 才解锁，未解锁显示「—— 未证实」，不可选、不可挪；开局案卷为空。时间轴文案去结论化：
   - `21:00 酒馆灯灭` / `21:40 怀表停摆` / `21:55 灯塔无火` / `22:05 船底新断`
8. **文案去结论化**（`assets/data.json`）：药瓶、窗栓、灯芯钳、灯芯的 scan 文案改为只写现象。
9. **存档**：新增 `stable / uses / recovered`，读档保留；旧档缺 `stable` 按 100。

## 自查记录（`--selftest`，FAILS:0）
```
PASS  药瓶 · 普通查看不入案
PASS  药瓶 · 普通查看只出现象文案
PASS  药瓶 · 现象文案不提结论
PASS  灯芯钳 · 普通查看不入案
PASS  灯芯钳 · 普通查看只出现象文案
PASS  窗栓 · 普通查看不入案
PASS  药瓶 · 用错能力仍不入案
PASS  药瓶 · 能力触发照样扣稳定度
PASS  药瓶 · 共鸣入案
PASS  药瓶 · 关键物证回收 +10（−9+10）
PASS  药瓶 · 回收计数 +1
PASS  灯芯 · 回溯入案
PASS  窗栓 · 重影入案
PASS  椅子 · 外观佐证普通查看可入案
PASS  时间轴 · 开局四段全锁
PASS  时间轴 · 拿到灯塔证物只解锁对应段
PASS  稳定度归零 · 强制苏醒
PASS  存档 · 写 stable / 写剩余能力次数
PASS  存档 · 读回 stable / 读回能力次数
PASS  旧档 · 缺 stable 按 100 初始化
```

## 复现
```bash
export DOTNET_ROOT=/home/user/.dotnet PATH=/home/user/.dotnet:$PATH
cd 深梦物语 && dotnet build -c Release
dotnet bin/Release/net8.0/深梦物语.dll --selftest

# 能力截图
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll \
  --scene room_engine --at 13,8 --ability back --shot docs/px/mg_ab_back.png --frames 15 --nonarr
xvfb-run ... --scene room_engine --at 13,8 --ability echo --shot docs/px/mg_ab_echo.png
xvfb-run ... --scene room_office --at 12,6 --ability scan --shot docs/px/mg_ab_scan.png
xvfb-run ... --scene room_engine --at 13,8 --ability ghost --shot docs/px/mg_ab_ghost.png
xvfb-run ... --scene village --at 42,21 --stable 14 --shot docs/px/mg_stable_low.png
xvfb-run ... --scene room_office --caseempty --shot docs/px/mg_case_empty.png
```

## 本批未做（按分工留后）
- 漂移热区、伪线索识破、四类反面物证、三态光影（第三批）
- 结局抉择、过场画、主角记忆埋点（第四批）
- 美术重画（第二批）
- 苏醒演出（本批只做判定与一页文案）
