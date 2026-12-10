# 素材合规清单 v27（第十二批：CC0 角色包）

核对日期 2026-12-10。本表取代 `ASSETS-素材合规-v18.md` 里的人物相关条目；
瓦片 / 家具 / 物件 / 装饰 / 字体 / 音效条目不变，仍按 v18 执行。

## 一、变更条目

| 素材 | 数量/位置 | 来源 | 许可 | 署名要求 | 商用 |
|---|---|---|---|---|---|
| 七人地图帧表（小人） | 7 · `px2/chars/*.png` | **2D RPG Character Walk Spritesheet**（作者 Eldiran，`https://opengameart.org/content/2d-rpg-character-walk-spritesheet`，文件 `rpg_sprite_walk.png`），`tools/cc0_chars.py` 换色 + 叠帽/须/围裙/披肩/提灯后合成 | **CC0 1.0**（页面双挂 CC-BY 4.0 / CC0 1.0，本项目取 CC0 分支） | **无** | 可 |
| CC0 源图留档 | 1 · `px2/_src/cc0_rpg_walk.png` | 同上，原始 192×128 未改动 | CC0 1.0 | 无 | 可 |
| 旧七人帧表（v24 手绘 / v26 续用） | 7 · `px2/_attic/chars/*.png` | 本项目脚本 `tools/hand_chars.py` 早期输出 | 项目自有 | 无 | 可（不在加载目录，不计 lint） |
| 七人立绘（常规 + tense） | 14 · `px2/portraits/`、`px2/portraits/hi/` | 本项目 `tools/hand_chars.py` 脚本手绘（v26 重写，非 AI 生成） | 项目自有 | 无 | 可 |

## 二、LPC 署名义务

- 旧 `px2/chars/LICENSE-lpc.txt` 对应的 LPC 派生帧表已全部被 CC0 包替换，旧图归档到
  `px2/_attic/chars/`，不在加载目录、不参与构建与 lint。
- 结论：**LPC 的 CC-BY-SA 3.0 署名 / 同许可共享义务不再触发**（发行包不含该派生图）。
  许可证文件 `LICENSE-lpc.txt` 保留在仓库，避免历史溯源断链。

## 三、CC0 出处与红线自查

- 包主页 License(s) 栏：`CC-BY 4.0` 与 `CC0 1.0` 并列（双许可，任选其一）；本项目明确取
  CC0 1.0 分支（deed: `https://creativecommons.org/publicdomain/zero/1.0/`），故无署名义务。
- 未使用任何商业游戏解包图、未使用来源不明素材；源图、许可说明均入库（
  `px2/chars/LICENSE-cc0.txt`、`px2/_src/cc0_rpg_walk.png`）。
- 若验收口径要求“主页只能挂 CC0”而不接受双许可，则本包不合红线，备选纯 CC0 包为
  **Character Base RPG 2D**（`https://opengameart.org/content/character-base-rpg-2d`，
  32×32、CC0，但仅 3 帧 / 无帽，需重做叠层）。

## 四、署名落地

- 游戏内 credits 不再需要 LPC 署名；CC0 分支无强制署名，仍可在致谢里写：
  “Map character base: Eldiran (CC0 1.0), recolored & extended by 深梦物语 project.”
- 字体：Noto Sans CJK, SIL OFL 1.1（`px2/font/LICENSE-OFL.txt`）。
