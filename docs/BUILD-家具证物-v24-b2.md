# BUILD · v24 第二批：家具 38 件 + 现场证物 23 件

日期：2026-12-08　基线：`f12ed5b`（v24 第一批）

## 统一笔触语言

- 光从左上：顶面受光最亮 → 立面中档 → 侧边/底部再压一档；每个面都留 1px 明暗边。
- 木料：顺纹长线（沿板长走，颜色在 3 档间随机）、节疤 2×2、风化色差；金属：高光带 + 暗部 + 少量锈斑。
- 每件落地投影：只画在物体外侧透明区、带 alpha（60–95），不做成黑块。
- 实体边缘 1px 深棕描边（只描 alpha≥200 的像素，不描投影），保证从地板/沙地上立起来。
- 柜类必须有门缝、门板内凹、把手、铰链；椅凳必须有腿与横撑；桌有台面厚度 + 围板 + 短粗腿；床有床柱、床头尾板、枕头与被褶。

## 改动清单

| 类别 | 内容 |
|---|---|
| 大件家具 18 | table / desk / counter / cabinet / wardrobe / shelf / bed / chair / stool / crate / cratebig / barrel / drum / machine / fireplace / ladder / lamp / boat |
| 台面与柜体 | 台面 h12–15 厚板 + 高光边 + 木纹；柜门 2mm 内凹板 + 铰链 3×4 + 把手 5×3；抽屉三层（desk 左三抽） |
| 机器 | 锅炉筒体 + 铆钉列 + 两道焊缝 + 压力表（表盘三层）+ 管路法兰 + 阀轮 + 炉口暖光 + 底座 |
| 壁炉 | 石块错缝 18×7、壁炉台、炉膛黑腔、9 簇火苗、地面反光 |
| 地毯 | 重做：米色织边（菱形穿花）+ 暗红格纹内场 + 三层椭圆徽记 + 两端穗 |
| 小物 20 | cup / rag / receipt / order_slip / pickle_jar / boots / comb / candle / oilcan / 三块店招 / 五件挂墙物 / coat / corpse |
| 店招 | 去文字，只留图形：酒杯（酒馆）、罐子（杂货铺）、钥匙（凯拉家），深底提亮保证 64×32 内可辨 |
| 证物 23 | bottle / tool / windowbar / watch / chair / corpse / hairpin / coat / boat / drum / paper / book / rope / bones / basin / board / dust / ghost / ladder / lamp / reef / foot |
| 证物处理 | 关键件提对比（药瓶看清玻璃高光与瓶底残粉、停表看清表盘刻度、灯芯钳看清剪刃与柄）；ghost 冷调三层半透明、只出手/头/肩轮廓，不指认答案；礁石锯齿轮廓 + 苔痕 |
| 地板 | floor_wood0–2 / floor_stone 整体压暗压冷（累计 ×0.67，蓝通道保留更多），让家具从地面立起来 |

## 色数

- props 上限 32：最大 machine 约 25 色；prods 平均 10–18 色。
- obj 上限 26：最大 corpse 约 20 色；dust 由 38 色收敛到 12 色（只留四档固定色）。

## 验收

- `dotnet build -c Release`：0 error
- `--selftest`：FAILS:0
- `tools/lint_art.py`：139 张 PASS（新增 sand1–3 与 4 张沙岸过渡）
- 出图：`docs/px/v24b_tavern/store/office/kayla/engine.png`、`v24b_props.png`（家具一览）、`v24b_objs.png`（证物一览）

## 诚实判断

家具现在有体积了：台面厚度、门板内凹、铰链把手、腿与横撑、贴脚投影都能看清。但室内整体仍偏"一片棕"——墙、地板、家具同一色系，靠明度差拉不开。下一步（第三批）就是建筑立面与室内墙配色：墙转冷灰、地板压暖暗、家具提亮，才能出星露谷那种层次。人物帧表与立绘仍是最重的一块，排在第四批。
