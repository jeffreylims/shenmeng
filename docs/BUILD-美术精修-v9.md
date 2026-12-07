# BUILD：MonoGame 素材精修 v9

日期：2026-12-07
引擎：MonoGame 3.8.6.1 / .NET 8（未更换）
构建：`dotnet build -c Release` → 0 error
素材 lint：`python3 tools/lint_art.py` → **135 files, FAILS:0**

## 一、版本与代码行数

| 文件 | 行数 | 本批改动 |
|---|---|---|
| `Game1.cs` | 1272 | 接地影按地面材质、光源系统、暗角、家具等比缩放 |
| `Core/Px.cs` | 45 | 新增 `Fx` 纹理组（光/暗角） |
| `Core/PixelFont.cs` | 88 | 未动 |
| `World/Terrain.cs` | 106 | 水面改为不可通行 |
| `World/{Data,Interact,MapData,Props}.cs` | 196 | 未动（Data 上批已扩 topics/ev） |
| `tools/artkit.py` | 165 | 新：调色板、抖动、笔触、柔影、描边 |
| `tools/paint_ground.py` | 278 | 新：地面/水面/地板 |
| `tools/paint_build.py` | 434 | 新：石墙/鳞瓦/窗/门/路灯 |
| `tools/paint_chars.py` | 250 | 新：七人帧表 |
| `tools/paint_props.py` | 483 | 新：家具 18 件 |
| `tools/lint_art.py` / `quantize_art.py` | 88 | 新：色数 lint / 超限合并 |

## 二、素材张数

- tiles 84 张，本批重画 31 张（grass0-2、dirt0-2、sand0-2、water0-2、deck0-2、rock0-5、cliff0-3、floor_wood0-2、floor_stone）
- 建筑/门窗 19 张全重画（wall_stone、wall_top、wall_eave、roof_mid0/1、roof_ridge、roof_eave、roof_side、window、door、wall_wood、wall_left/right/front、lamp、fence_h/v、rail、stairs）
- chars 7 张全重画（player / holman / ned / betty / kayla / cole / tom，128×192，4 向 × 4 帧）
- props 22 张中重画 18 张（table、desk、stool、chair、counter、cabinet、wardrobe、shelf、bed、barrel、drum、cratebig、crate、rug、machine、fireplace、ladder、lamp）
- fx 新增 3 张（light_warm、light_cold、vignette）

## 三、lint 结果

```
lint: 135 files, FAILS:0
```
单块瓦片 ≤20 色、角色 19 色、家具 ≤26 色；超限图由 `quantize_art.py` 做 median-cut 合并，alpha 边界保留。

## 四、改动清单

1. **瓦片全部改手绘笔触**：草地＝低频明暗斑 + 草叶弯笔 + 苔点；土路＝断续车辙 + 石子（亮面/暗底）；沙滩＝风纹 + 贝壳；海面＝波峰波谷 + 浪线高光；石＝不规则轮廓挖形 + 裂纹 + 苔。
2. **鳞瓦**：行高 8px、错缝 4px，每片有脊线亮边与压底暗边；屋脊做圆筒瓦压顶。
3. **窗改为亮着的暖窗**（原深蓝玻璃在夜里像黑洞），门加门框、门板拼缝、门槛与门缝光。
4. **地板重做**：室内竖板 16px 一列、木纹稀疏随机、去掉规则网格（原版本平铺后像壁纸）。
5. **七人帧表重画**：三头身 32×48、脸有眼白/高光、侧面窄身、背面整头是发；剪影区分（霍尔曼宽肩戴帽、内德挽袖、贝蒂围裙宽身、科尔端杯、汤姆压帽抱缆绳、凯拉发绳窄肩）。
6. **接地影**：`GroundShadow()` 按脚底格取地面材质给色（草深绿 / 土褐 / 沙灰 / 木棕 / 石冷 / 水蓝黑），三层叠出中心实、外缘散。
7. **光源**：`BuildLights()` 自动扫描窗（冷月光）与壁炉/灯机/路灯（暖光），`DrawLights()` 加法混合叠加，再叠一层暗角。
8. **家具等比缩放**：`PropRect()` 按贴图宽高比缩放、底部对齐格底（原来所有家具被压成一格高，柜台像板凳）。
9. **家具描边加深**：`outline_alpha()` 给每件家具描 1px 暖黑，从地板里立起来。

## 五、占位未重画的素材（逐条标注）

- `assets/px2/obj/*.png`（22 张，24×24）：仍是旧程序图。位置：`assets/px2/obj/`。影响：桌上怀表、药瓶、发绳、船骨等小物件的造型还是"符号化"，只有外轮廓。
- `assets/px2/decor/*.png`（12 张）：tuft / pebble / stain / foot / chips / tree0-2 / moss / web / floor_wood / ground_macro，旧图。位置：`assets/px2/decor/`。
- `assets/px2/props/` 中 `boat.png`、`reef.png`、`corpse.png`、`coat.png` 4 张未重画（礁石滩与大件道具）。
- `assets/px2/portraits/`：旧 64px 头像，本批未做（对话面板目前不显示头像，属"对话头像"项的欠账）。
- `assets/px2/tiles/` 中带旧后缀的冗余图（`roof.png`、`sand.png`、`dirt.png`、`net.png`、`barrel.png`、`crate.png`）代码未引用，留作历史。

## 六、验收截图（实机，640×360 内部渲染点阵放大）

- `docs/px/mg_village.png` 村口：鳞瓦、石墙、暖窗、土路石子、角色接地影、路灯暖光
- `docs/px/mg_room_tavern.png` 酒馆：宽板地板、深色家具描边、吧台、暗角
- `docs/px/mg_room_office.png` 值班室：海图墙、桌、椅、地毯、怀表
- `docs/px/mg_room_engine.png` 机房：石砖地、灯机（深绿玻璃罩 + 中央灯芯）、油桶、铁梯

## 七、玩法回归

一次走通：开场 → 看遗体 → 搜证记档 → 挂线索/标人/排时间轴 → 对质 → 交卷；F5/F9 存档读写正常。
三条关键链（灯芯 / 药瓶 / 窗栓）、霍尔曼真凶判定、错挂矛盾理由未改动。

## 八、本批未做（按要求暂缓）

结局抉择分支、伪线索推翻链、主角现实记忆埋点、后六关、梦图小图。

## 九、复现命令

```bash
cd tools
python3 paint_ground.py && python3 paint_build.py && python3 paint_chars.py && python3 paint_props.py
python3 quantize_art.py && python3 lint_art.py
cd .. && dotnet build -c Release
```
