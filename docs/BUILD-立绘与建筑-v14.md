# BUILD 记录 · 第五批「人物立绘与建筑收口」v14

引擎：MonoGame 3.8.6.1 / .NET 8
构建：`dotnet build -c Release` → 0 error
自测：`--selftest` → **58 项 FAILS:0**
素材 lint：139 张 FAILS:0
仓库：https://github.com/jeffreylims/shenmeng

---

## 一、人物：换掉手绘火柴人，改用 LPC 骨架

- 旧帧表是 32×48 的手绘小人：头大、无肩线、四帧只有腿在动，被点名"太丑"。
- 新帧表：**64×64 单帧，4 列 × 4 行，256×256**，行序仍是 0 下 / 1 上 / 2 左 / 3 右。
- 来源：Universal LPC Spritesheet Character Generator 的分层素材（body、eyes、hair、torso、legs、feet、hat、beard），按 7 人各自的身份拼装，再统一压饱和 0.72、降亮度 0.94，贴灰角灯的冷灰调。
- 七人造型：主角深蓝长呢大衣+白衬衫；霍尔曼黑礼帽+墨绿礼服呢、小胡子；老科尔围裙+花白头发；内德鸭舌帽+油污衬衫+马甲；贝蒂低髻+围裙+腰间钥匙；凯拉黑长发+青灰披肩；汤姆灰须+胡桃色油布外套。
- 脚本 `tools/compose_lpc.py`（`LPC_SRC` 指分层素材目录），许可与署名见 `assets/px2/chars/LICENSE-lpc.txt`（CC-BY-SA 3.0）。
- 渲染：`Game1.cs` 取帧与目标尺寸改成 64×64，脚下阴影不变，纵深缩放 0.84→1.16 继续生效。

## 二、立绘：七张半身像真正进游戏

- 之前 `portraits/` 是"帧表放大版头像"，且代码里**从未绘制**，是死资产。
- 新增 `assets/px2/portraits/hi/*.png`：7 张 512×640 半身立绘，同一套光源（左上灯油橙侧光）、同一冷灰底、同一厚涂颗粒质感，按人物身份各配道具（案卷、礼帽手杖、围裙、油灯、账页钥匙、断股发绳、缆绳）。
- `Core/Px.cs` 新增 `PortraitHi` 加载；对话框重排：
  - 面板从 448 宽扩到 592，左侧 128×160 立绘栏，暗底 + 暖边；
  - 文本列右移，正文换行宽度与原来一致；
  - 稳定度 < 50 时立绘压冷并加一道暗红边，跟"梦变薄"对上。
- 立绘原图去底：两张带黑底的用边界洪泛清掉，其余保留透明。

## 三、建筑与地面

- **亮灯窗**：村里的窗改成暖光光源（半径 96、暖色），室内窗仍是冷月光；夜色主色提亮一档（158/168/200 → 172/180/208），压暗系数 0.62 → 0.50。
- **烟囱**：新增 `assets/px2/decor/chimney.png`，村口三栋房各加一根（x=37/49/61，y=13）。
- **店招**：新增 `props/sign_tavern.png`、`sign_store.png`、`sign_kayla.png`（酒杯 / 罐子 / 钥匙），挂在三扇门左侧墙面上，`props.json` 加 3 条非碰撞条目。
- **地面**：`tools/paint_ground_v2.py` 重画草、土、草土接缝、草沙接缝——低频柔和色块替代原来的密集噪点，草叶减量、土路减石子，接缝带草根压暗线。

## 四、源码与素材

| 项 | 值 |
|---|---|
| `Game1.cs` | 1622 行 |
| `tools/compose_lpc.py` | 139 行 |
| `tools/paint_ground_v2.py` | 150 行 |
| 人物帧表 | 7 张 256×256（64px 单帧） |
| 立绘 | 7 张 512×640（共 2.6 MB） |
| 素材 lint | 139 张 FAILS:0（chars 限色放宽到 36） |

## 五、自测新增

- 人物 · 七人帧表为 4×4 的 64px（异常 0）
- 立绘 · 七人半身像已载入（缺 0）

## 六、验收图（`docs/px/`）

`v14_talk.png`（霍尔曼对话 + 立绘）、`v14_village.png`（村口亮灯窗与店招）、
`v14_portraits.png`（七人立绘拼图）、`v14_chars_cmp.png`（旧火柴人 vs 新 LPC 帧表）。

## 七、复现

```bash
cd 深梦物语 && dotnet build -c Release
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --selftest
LPC_SRC=<lpc 分层目录> python3 tools/compose_lpc.py
python3 tools/paint_ground_v2.py && python3 tools/lint_art.py
xvfb-run -a -s "-screen 0 1280x720x24" dotnet bin/Release/net8.0/深梦物语.dll --scene village --at 43,26 --talk --shot docs/px/v14_talk.png --frames 10 --nonarr
```
