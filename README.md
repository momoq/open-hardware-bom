# Open Hardware BOM · 开源硬件价格检索

做 AI 硬件先算账。ESP32、树莓派、XIAO、传感器与辅料的零件价格库 + 整机 BOM 示例 + 外部 AI 硬件 DIY 项目索引。便宜档优先，整机目标 ¥100 内。

在线版 / Live page: https://tangoai.club/tools/hardware.html

## 三层结构

1. **零件价格库**（`data/parts.json` / `data/parts.csv`）：36 项零件，分类预留扩展——开发板 / 语音 / 视觉 / 传感 / 执行 / 显示 / 电源 / 辅料。每项含规格、价格区间、价格类型、来源链接、核价日期、备注与产品图。
2. **整机 BOM 示例**（`data/projects.json` 的 `examples`）：25 个 AI 硬件点子，含 BOM 明细与合计。合计只算已计价项，待核实项单独标注。
3. **外部 DIY 项目索引**（`data/projects.json` 的 `externalProjects`）：17 个已核实的开源 AI 硬件项目，按语音助手 / 认鸟听鸟 / 视觉相机 / 感知节点 / 可穿戴 / 桌面机器人 / 灵感参考分类，含真实链接、许可证、难度、预算口径，并用零件 slug 引用本仓零件——从项目能查到零件价格，从零件能反查能做哪些项目。

## 数据口径与核价方法

- **淘宝实核价**（8 项）：2026-12-22 登录淘宝逐项核价，取典型商品低价–中位价区间，排除明显引流/配件 SKU 起价，备注里写明规格陷阱。
- **公开参考价**：厂商/经销商标价、第三方清单标注的淘宝参考价、公开渠道价，一律标注来源与检索日期。
- **待核实**（`priceLow: null`）：查不到可信价格就不编价，包括 5 项扩充占位（WS2812 灯带、HC-SR04、BH1750、MG90S、microSD），待淘宝核价后回填。
- 价格会变动，以购买时为准；下单前请按备注核对规格（如 ESP32-S3 认准 N16R8、XIAO 认准 Sense 版）。

## 本地运行 / 生成

静态页 `index.html` 数据内嵌（`scripts/build.py` 把 `data/*.json` 嵌入页面），这样 GitHub Pages 和本地直接双击打开（`file://`）都能用，不依赖 fetch 本地 JSON。

```bash
python3 scripts/build.py          # 校验数据并重新生成 index.html 与 data/parts.csv
python3 -m http.server 8000       # 可选：本地起服务预览 http://localhost:8000
```

改数据只改 `data/parts.json` / `data/projects.json`，然后跑一遍 build.py。脚本会校验：slug 不重复、待核实价格必须为 null、实核价必须有来源链接、图片文件存在、外部项目引用的零件 slug 存在。

## 如何贡献新价格

见 [CONTRIBUTING.md](CONTRIBUTING.md)。核心规则：**必须有来源链接 + 核价日期 + 明确规格，禁止编价**；查不到就标待核实。

## 许可证

代码与数据整理采用 [MIT](LICENSE)。**图片除外**：`assets/` 下为第三方产品图，仅作零件识别示意，不在 MIT 范围内，来源见 [CREDITS.md](CREDITS.md)，权利人可要求移除。价格数据为事实整理，均注明出处；外部项目的许可证以各仓库为准，标注非商用的项目只能自用/学习。

---

# Open Hardware BOM (English)

Price the parts before building AI hardware. A parts price database (ESP32, Raspberry Pi, XIAO, sensors, accessories) + ready-to-build project BOMs + an index of external open-source AI hardware DIY projects. Budget-first: whole builds target under ¥100.

Live page: https://tangoai.club/tools/hardware.html

## Three layers

1. **Parts price database** (`data/parts.json` / `data/parts.csv`): 36 parts across dev boards / voice / vision / sensing / actuation / display / power / accessories, each with specs, price range, price type, source link, check date, notes and a product photo.
2. **Project BOM examples** (`examples` in `data/projects.json`): 25 AI hardware ideas with itemized BOMs and totals. Totals count priced items only; unverified items are labeled, never invented.
3. **External DIY project index** (`externalProjects` in `data/projects.json`): 17 verified open-source projects (voice assistants, bird listening/cameras, vision, presence sensing, wearables, desktop robots, inspiration), with real links, licenses, difficulty, budget notes, and references to parts in this repo by slug.

## Price policy

- **Verified Taobao prices** (8 parts): checked item-by-item while logged in on 2026-12-22; range is typical-listing low to median, excluding bait/accessory SKU prices, with spec traps noted.
- **Public reference prices**: vendor prices and third-party lists, always with source and date.
- **Unverified** (`priceLow: null`): no trustworthy price found — we label it instead of inventing one.
- Prices change; check specs in the notes before ordering (e.g. ESP32-S3 must be N16R8, XIAO must be the Sense variant).

## Run / build

Data is embedded into `index.html` by `scripts/build.py`, so it works on GitHub Pages and as a local file.

```bash
python3 scripts/build.py
python3 -m http.server 8000
```

## Contributing prices

See [CONTRIBUTING.md](CONTRIBUTING.md). Every price needs a source link, a check date and an exact spec. No invented prices.

## License

Code and data curation: [MIT](LICENSE). **Images excluded**: photos in `assets/` are third-party product images shown for part identification only; see [CREDITS.md](CREDITS.md). External projects keep their own licenses; noncommercial ones are for personal/learning use only.
