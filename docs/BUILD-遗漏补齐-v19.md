# BUILD · 历史遗漏补齐 v19

版本 v19 · 2026-12-08 · 前置 v18（`9d4387e` 封板）

本轮按 `docs/MISSING-遗漏盘点-v19.md` 逐条补历史欠账，不改案情与数值。

## 完成项

1. **梦图小图**：`tools/gen_map_thumbs.py` 生成 7 张 64×48 缩略图（地图 8×6 格居中裁剪 + 家具轮廓 + 房间识别），存 `assets/px2/mapthumbs/`；`Px.MapThumb` 加载，`DrawDreamMap` 每条地点带图、显示漂移百分比。
2. **触屏四能力键**：右侧竖排「回溯/共鸣/扫描/重影」，接 `InputFrame.AbilityBtns`，与键盘/手柄共用 `Act`，`DrawTouch` 半透明绘制。
3. **物件标签近距显示**：值班室四反常标签只在 112px 内出现，不再糊满场景。
4. **伪线索分层文案**：`FakeTexts` 三句（心疾 / 灯灭鞋干 / 椅子自己翻），进层先移除旧说法再重新生成。
5. **礁石滩实体**：新增 `k` 格（`Terrain` 映射 cliff/rock、`IsSolid` 实心），礁石滩放两处礁群，可看不可穿。
6. **过场淡入发白**：`DrawCut` 改「黑底 + 图片淡入」，淡入段不再叠着实机画面。
7. **环境底噪**：`ambient_waves.wav`（4s 循环浪声）+ `Sfx.ToggleAmbient`，键盘 N 开关；无设备时静默。

## 验收
- Release 0 error；`--selftest` **FAILS:0**（新增 4 条：小图 7 张、触屏能力键映射、伪线索分层文案、礁石格实心）。
- lint 153 张 PASS。
- 出图：`docs/px/v19_dreammap.png`、`v19_touch.png`、`v19_rocks.png`。

## 未完成（要新素材或要拍板）
旧过场重画、正式配乐配音、obj/decor/大件 props 重画、旧头像、AI 立绘授权、后六关；另有 4 条低优先（见盘点文档 C 类）。
