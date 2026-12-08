# BUILD · 立绘与建筑 v15（第一关收口：人物一致性 + 室内精度）

- 版本：v15
- 引擎：MonoGame 3.8.6.1 / .NET 8（保留，未升级）
- 构建：`dotnet build -c Release` → 0 error
- 自测：`--selftest` → 61 项，FAILS:0
- 素材 lint：`python3 tools/lint_art.py` → 153 张，FAILS:0

## 一、人物（条目 1–5）

1. 七人帧表全部重合成：重新拉 LPC 分层（body/eyes/hair/beards/torso/legs/feet/hat/cape），
   逐人按立绘核对发型、帽子、披肩、围裙、服装色：
   - 主角：深棕短发、白衬衫 + 深蓝呢大衣、黑靴；
   - 霍尔曼：黑礼帽、深灰小胡子、墨绿礼服呢、棕靴（壮实体型）；
   - 老科尔：白发白须、白衬衫 + 棕围裙、棕裤；
   - 内德：黑长发、炭灰鸭舌帽（feather cap）、蓝灰衬衫 + 炭灰马甲、黑靴；
   - 贝蒂：栗色低髻、棕衬衫 + 白围裙、棕裙、黑鞋；
   - 凯拉：黑长卷发、蓝灰衬衫 + 青灰披肩、炭灰裙；
   - 汤姆：灰白头发与白须、胡桃色油布外套、棕靴（壮实体型）。
2. 眼睛统一棕色（原先默认蓝眼在 64px 上读成青白点，最扎眼的一处）。
3. 轮廓认人：礼帽 / 鸭舌帽 / 白发白须 / 低髻 / 长卷发 + 披肩 / 胡桃外套，
   七人站一排不靠颜色也能分开。
4. 接地与呼吸：角色脚底落在格子下缘（`sy`），接触影三档贴脚底；待机呼吸 ±1.6px，
   走路重心上下约 3px；纵深缩放 0.84→1.16 保留。
5. 紧张态：`assets/px2/portraits/hi/<id>_tense.png` 七张入位（同一张脸压暗 0.8 / 偏冷 / 提对比），
   `DrawTalk()` 在 `Stable<50` 时优先取 tense 图，缺图回落常态。

## 二、室内精度（条目 6–9）

6. 地板：`tools/paint_indoor.py` 重画 `floor_wood0/1/2`、`floor_wood_dark`、`floor_stone`、
   `wall_wood`、`wall_left/right/front`——长木板顺纹、板缝、磨痕、钉眼；石地错缝 + 缝影；
   护墙板竖板 + 顶线 + 踢脚，墙比地板暗一档。
7. 家具：`tools/paint_props_v2.py` 重画 16 件（桌面厚度、短粗腿 + 横撑、柜门把手与铰链、
   床褥枕头折边、梯子横档、桶箍、机器表盘与飞轮、炉膛火）；`DrawWorld` 给实心家具补落地投影。
8. 生活小物：`tools/paint_life_props.py` 15 张（陶杯、点菜单、收据、腌菜罐、断齿木梳、
   蜡烛、油壶、抹布、靴子、鹿角挂饰、木牌、照片、值班表、地图），`props.json` 全部 `solid:false`，
   `interact.json` 每条一句日子话，不进证据链。
9. 值班室四反常（遗体白末、错位椅子、解开的停表、窗栓反向划痕）：绘制放大 `1.5×`（常规 1.18×），
   首屏不用能力也看得见。

补充：室内补光把纯黑提起来（环境补光 + 暗角在室内收到 0.82），夜景灯池与暗角整体重调一档。

## 三、碰撞与自测（条目 11）

- `Blocked()` 增加实心家具判定：脚底四点矩形与家具占位相交即不可进入，41 件实心家具全部不可站上。
- 新增断言：立绘 512×640、七人 tense 齐备、实心家具不可站上；原有七人帧表 256×256 断言保留。

## 四、建筑立面（本轮加做）

`tools/paint_facade.py` 重画 `wall_stone`（暖灰石 + 石缝 + 苔点雨痕）、`wall_top`（深木梁）、
`wall_eave`（檐下阴影）、`window`（木框 + 暖光玻璃 + 窗棂 + 窗台）、`door`（竖板 + 横撑 + 铁钉 + 门环）、
`roof/roof_mid0/1/roof_ridge/roof_eave/roof_side`（错缝瓦 + 脊瓦 + 檐口）。

## 五、素材许可（条目 10）

| 资产 | 来源 | 许可 |
|---|---|---|
| `assets/px2/chars/*.png` 七人帧表 | Universal LPC Spritesheet Character Generator 分层合成 | CC-BY-SA 3.0 / GPL 3.0 双许可（部分层 CC0），署名见 `assets/px2/chars/LICENSE-lpc.txt` |
| `assets/px2/portraits/hi/*.png` 与 `*_tense.png` | AI 生成（厚涂），本项目内使用 | 商用授权待确认，分发前单独核 |
| 瓦片 / 家具 / 生活小物 / 立面 / 过场 | 本项目脚本绘制（`tools/paint_*.py`） | 本项目原创 |

商用分发前：LPC 分支走 CC-BY-SA 3.0，保留署名，避开 GPL 传染分支。

## 六、文件行数

| 文件 | 行数 |
|---|---|
| Game1.cs | 1634 |
| Game1.Selftest.cs | 255 |
| World/Data.cs | 57 |
| World/DreamRoute.cs | 43 |
| World/Foreground.cs | 189 |
| World/Interact.cs | 72 |
| World/MapData.cs | 40 |
| World/Props.cs | 27 |
| World/Terrain.cs | 106 |
| tools/compose_lpc.py | 145 |
| tools/paint_indoor.py | 143 |
| tools/paint_props_v2.py | 433 |
| tools/paint_life_props.py | 165 |
| tools/paint_facade.py | 218 |

## 七、验收图（docs/px）

- `v15_lineup.png` 七人立绘 + 帧表前排对照
- `v15_village.png` 村口立面（暖光窗、木门、石墙、瓦顶）
- `v15_talk.png` 霍尔曼对话（立绘 + 地图小人同框）
- `v15_room_tavern.png` / `v15_room_store.png` / `v15_room_kayla.png` / `v15_room_engine.png` / `v15_room_office.png`

## 八、复现

```
export DOTNET_ROOT=/home/user/.dotnet PATH=/home/user/.dotnet:$PATH
dotnet build -c Release
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --selftest
python3 tools/lint_art.py
LPC_SRC=/tmp/lpc/src/spritesheets python3 tools/compose_lpc.py
python3 tools/paint_indoor.py && python3 tools/paint_props_v2.py && python3 tools/paint_life_props.py
python3 tools/paint_facade.py
```

## 九、尚未重画的占位

- 梦中层像素小图（`assets/px2/*` 旧图，未重画）
- 音效（无音频资源，全部留空）
- 手柄 / 触屏输入
- 礁石滩海面与礁石层次（空灰，下一批素材收口再做）
- 过场三张 640×360 为旧版

## 十、v15.2 补记

- 人物：此前七人**根本没叠头层**（`head/heads/human/*`），帧表里脸的位置是空的，所以怎么调色都是色块。补头层后脸、耳、嘴齐了；内德改深色扁帽（去掉红羽毛）、霍尔曼改黑髭、去掉多余 eyes 层（头层自带眼睛）。
- 光照：`DrawLights()` 原来整段被 `_lights.Count > 0 || Stable < 100` 门住——室内没有灯，等于整段跳过，房间平铺一块色。改为：叠加光（灯 + 暖光池 + 提灯）始终画，压黑与暗角单独成段；室内加两处暖光池。
- 立面：`wall_stone` 改灰泥 + 半木边梁，`roof` 改横向瓦垄（去掉竖缝，避免读成砖），窗压到 20 色。

### v15.3 补记（灯真正亮起来）

- `LoadContent()` 直接设了场景却**没调 BuildLights()**，所以开局与出图时 `_lights` 一直是 0，酒馆/杂货铺/机房全靠环境色——这也是"室内平涂"的最后一层原因。已在 `BuildNpcs()` 后补调。
- 灯强度重调：窗 58/50、灯 108、火 240，叠加倍率 0.40+0.22·lf；窗口不再过曝成白柱。

### v15.4 补记（招牌刻字 + 墙地分层）

- `tools/paint_signs.py`：三块店招改成 64×32 双格挂板，Noto Sans CJK Bold 16px 二值化刻字（酒馆 / 杂货 / 凯拉），带铁艺吊架、板缝、凹刻阴影与角钉；props.json 三块招牌 `w` 改 2。
- 室内墙瓦片单独压暗偏冷（0.78/0.80/0.90），和暖色地板拉开一层。
