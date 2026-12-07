# BUILD 记录 · 第四批「素材入库 + 过场画 + 记忆埋点」v13

引擎：MonoGame 3.8.6.1 / .NET 8
构建：`dotnet build -c Release` → 0 error
自测：`--selftest` → **56 项 FAILS:0**
素材 lint：136 张 **FAILS:0**
仓库：https://github.com/jeffreylims/shenmeng

---

## 一、P0 修 `.gitignore` 吞素材的 bug

- 原因：`assets/**/obj/` 本意是忽略 .NET 编译中间件，结果把素材目录 `assets/px2/obj/` 一起忽略，22 张物件贴图没进仓库。
- 改法：保留编译中间件规则，紧跟两条反选——`!assets/px2/obj/`、`!assets/px2/obj/**`。
- 结果：`git ls-files assets/px2/obj` = **22**；`git clone` 到干净目录复核，22 张齐全。
- 复核 `Core/Px.cs` 的贴图路径与 `ObjKind()` 映射：26 类物件的 kind 全部能解析到 `obj/` 或 `props/` 贴图，缺图数 0（自测断言）。
- 补一张原本缺的 `ghost.png`（鬼影），`dust`/`log`/`ledger`/`oil`/`body`/`window` 等走已有映射。

## 二、三张过场画（640×360，1.9 秒淡入淡出）

新增 `tools/gen_cutscenes.py` + `Game1.Cutscene.cs`：

| 文件 | 内容 | 触发 |
|---|---|---|
| `assets/px2/fx/cut_intro.png` | 海底仰视：顶面波光碎裂、三道光柱、下沉的无脸剪影与气泡 | 新开局，淡出后进接案页 |
| `assets/px2/fx/cut_light.png` | 灯灭瞬间：油灯、被剪断的火苗、交叉的剪刀、右侧冷蓝压边 | 第一次用「回溯 R」拿到灯芯时 |
| `assets/px2/fx/cut_pier.png` | 汤姆海边：栈桥透视、戴帽蹲影、脚边提灯与海面倒影 | 真相页按 Enter 后，淡出进抉择页 |

- 1.9 秒：淡入 0.55s / 定格 / 淡出 0.55s，空格可跳；过场期间屏蔽 HUD、目标卡、提示。

## 三、记忆埋点：案卷末页「不属于本案的记录」

- `Tab` 在案卷里循环到第 4 页（反常 → 人 → 时间轴 → 记录）。
- 四行只给细节与执念，不揭姓名、不揭完整心结：
  1. 我总在核对时间。钟快了一分，我会记下；表慢了一格，我会校回来。
  2. 这一夜，有人把表停在 21:40。我盯着那个刻度看了很久。
  3. 我想起自己也在等——等一个不会响的声音，等一句我没说出口的话。
  4. （这一页不属于本案。它只是我带来的，又被我夹进了这里。）
- 折角状态跟抉择绑定：**瞒下 = 折角已折**（右上角折页 + 标签变暖色），**告诉 = 折角平整**。页脚留「第二层梦里，这页还有下文。」

## 四、素材收口

- 14 张头像改为从角色帧表直接裁上半身、2 倍最近邻放大，和帧表同一套剪影与配色；`_tense` 版压暗一档、加眉线。`docs/px/mg_portrait_cmp.png` 上帧表下头像逐人对照。
- 礁石滩补 `decor/wave.png`，水格按哈希撒浪线，不再一整片空灰。

## 五、源码行数

| 文件 | 行数 |
|---|---|
| `Game1.cs` | 1590 |
| `Game1.Cutscene.cs` | 76（新增） |
| `Game1.Record.cs` | 56（新增） |
| `Game1.Choice.cs` | 138 |
| `World/Foreground.cs` | 189 |
| `Game1.Selftest.cs` | 216（56 项） |

## 六、验收图（`docs/px/`）

`mg_cut_intro.png` / `mg_cut_light.png` / `mg_cut_pier.png` / `mg_record.png` / `mg_portrait_cmp.png` / `mg_island_art.png`

## 七、复现

```bash
cd 深梦物语 && dotnet build -c Release
git ls-files assets/px2/obj | wc -l          # 22
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --selftest
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --cut intro --shot docs/px/mg_cut_intro.png --frames 5 --nonarr
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene room_office --record --shot docs/px/mg_record.png --frames 10 --nonarr
```
