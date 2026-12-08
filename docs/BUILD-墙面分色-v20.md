# BUILD · 墙面分色与输入补口 v20

版本 v20 · 2026-12-08 · 前置 v19（`2d78ff3`）

## 改动

1. **冷灰木墙**：`tools/paint_wall_cool.py` 重画 `wall_wood / wall_left / wall_right / wall_front` 四张——竖向窄板、板缝、钉眼、上下压边，统一 20 色量化。墙从暖木色里脱离，与暖地板形成冷/暖两层。
2. **踢脚线**：`DrawWorld` 在室内墙瓦片下方、且下一格是地板时压 3px 深色线（`Color(26,20,16,210)`），墙脚有落影，不靠颜色也能读边界。
3. **墙面乘色加深**：`0.78/0.80/0.90 → 0.70/0.74/0.86`，进一步拉开墙/地明度。
4. **触屏梦图/存档**：右侧新增「梦图」「存档」两键（`BtnMap`/`BtnSave`），走 `InputFrame` 同一动作。
5. **手柄存档**：左摇杆按下 = 存档，右摇杆按下 = 读档（`Buttons.LeftStick/RightStick`）。
6. 旧 64px 头像确认是 hi 立绘缺失时的兜底，保留。

## 验收
- Release 0 error；`--selftest` **FAILS:0**（新增触屏梦图/存档两条断言）。
- lint 153 张 PASS（墙图重画后仍 20 色内）。
- 出图：`docs/px/v20_wall_tavern.png`、`v20_wall_office.png`、`v20_touch.png`。
