# Open Hardware BOM · 开源硬件价格检索

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Parts](https://img.shields.io/badge/parts-486-blue.svg)](data/parts.json)
[![Live page](https://img.shields.io/badge/live%20page-GitHub%20Pages-brightgreen.svg)](https://momoq.github.io/open-hardware-bom/)

**中文** · [English](#english)

> 做 AI 硬件先算账：开发板、传感器、显示、音频、机器人、智能家居到高端 AI 硬件，486 项零件带实拍图、规格与价格来源，¥0.03–¥29,999 全覆盖；25 个整机 BOM 示例 + 51 个外部 DIY 项目索引。查不到的价格标待核实，不编价。整机示例仍以 ¥100 内为主。（数字截至 2026-12-22）

![Open Hardware BOM](assets/cover.png)

**在线检索 / Live:** [GitHub Pages](https://momoq.github.io/open-hardware-bom/) · [tangoai.club 版](https://tangoai.club/tools/hardware.html)

## 一键部署

本站为纯静态站（根目录 `index.html` + `assets/` + `data/`，无构建步骤），可一键部署到任意静态托管：

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/momoq/open-hardware-bom)
[![Deploy to Netlify](https://www.netlify.com/img/deploy/button.svg)](https://app.netlify.com/start/deploy?repository=https://github.com/momoq/open-hardware-bom)
[![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/momoq/open-hardware-bom)

- GitHub Pages：已上线 https://momoq.github.io/open-hardware-bom/ （Settings → Pages → main / root）
- Vercel：仓库含 `vercel.json`（cleanUrls）
- Netlify：仓库含 `netlify.toml`（publish 为根目录）
- Cloudflare：仓库含 `wrangler.toml`（静态资产目录为根）；也可在 Cloudflare Pages 控制台连接本仓库，构建命令留空、输出目录填 `/`


## 这是什么

| 层 | 内容 | 数据文件 |
|---|---|---|
| 1. 零件价格库 | 486 项零件：开发板 / 线材连接 / 底板结构 / 摄像头 / 音频 / 无线 / 电源 / 基础元件 / 驱动执行 / 传感 / 显示 / 家居执行 / 智能家居成品参照 / 树莓派配件，含规格、价格区间、价格类型、来源、核价日期、备注（486 项均带产品图，来源见 CREDITS.md） | [`data/parts.json`](data/parts.json) · [`data/parts.csv`](data/parts.csv) |
| 2. 整机 BOM 示例 | 25 个 AI 硬件点子，含 BOM 明细与合计（合计只算已计价项） | [`data/projects.json`](data/projects.json) `examples` |
| 3. 外部 DIY 项目索引 | 51 个已核实的开源 AI 硬件项目（含 16 个树莓派项目），含链接、许可证、难度、预算，并引用本仓零件——项目查价格、零件反查项目 | [`data/projects.json`](data/projects.json) `externalProjects` |
| 4. 买前验证 | iterx 仿真流程与第一梯队状态位（未仿真通过不进采购） | [`data/sim-validation.json`](data/sim-validation.json) |

## 淘宝实核价（口径说明）

2026-12-22 登录淘宝逐项核价，取典型商品低价–中位价，排除引流/配件 SKU 起价。

| 零件 | 规格 | 价格 | 备注 |
|---|---|---|---|
| ESP32-S3 开发板 | N16R8（16MB Flash + 8MB PSRAM）裸板 | **¥10.4–18** | ¥1.7–7.31 多为低配SKU引流起价；代表商品¥17.42包邮 |
| ESP32-CAM | AI-Thinker，含 OV2640 摄像头 | **¥22.3–28** | 含摄像头+烧录座典型¥25–32；代表商品¥25.98包邮 |
| 树莓派 Zero 2 W | 带 Wi-Fi/蓝牙 | **¥171–297** | 比参考价贵很多；结果混Zero/Zero W/套件，下单前确认2W裸板 |
| Seeed XIAO ESP32S3 Sense | 带摄像头+麦克风的拇指大小开发板 | **¥48.99–62** | 认准Sense版（带OV3660 ¥49包邮）；¥22.77起为无摄像头标准版 |
| SU-03T 离线语音模块 | 离线语音识别，免联网 | **¥7.79–9.1** | 完整模块典型¥7.8–11.9；¥1–3.65为引流起价 |
| INMP441 麦克风模块 | I2S 数字麦克风 | **¥2.98–6.6** | 混兼容版；代表商品¥8.64包邮1000+人付款 |
| LD2410 毫米波雷达 | 人体存在感应 | **¥7.5–11.7** | 混LD2410B/C/D变体，按后缀选；代表商品¥12.72包邮 |
| DHT22 温湿度传感器 | 数字温湿度 | **¥2.9–5.3** | DHT22/AM2302模块典型¥4.3–6.5；代表商品¥4.62包邮 |

其余零件为公开参考价（标注来源与日期）或待核实，见 [parts.csv](data/parts.csv)。

## 最便宜的整机示例

| 项目 | 一句话 | 已计价合计 |
|---|---|---|
| 离线语音开关改造件 | SU-03T + 继电器塞进旧家电，几十块让老风扇/台灯听懂人话。 | ¥9–30 +1 项待核实 |
| BirdNETMic 阳台听鸟站 | ESP32 麦克风 24 小时听阳台，服务端 BirdNET 识别 6500+ 鸟种，自动生成到访清单和录音。 | ¥13.38–24.6 +1 项待核实 |
| 小智 AI 面包板桌面助手 | 小智开源固件面包板方案：离线唤醒+云端大模型流式对话，MCP 控制舵机/LED，桌面助手最快落地路径。 | ¥13.38–24.6 +1 项待核实 |
| Gizmo 智能巢箱相机 | ESP32-CAM 帧差检测有鸟进巢自动拍照存卡，¥30 级起步验证阳台有没有鸟来。 | ¥22.3–28 +2 项待核实 |
| BirdWatch 太阳能 AI 喂鸟器 | PIR 唤醒拍照深睡、太阳能供电，服务端 AI 认种+访客档案，阳台长期部署拍素材。 | ¥22.3–28 +1 项待核实 |
| 阳台 AI 认鸟相机 | ESP32-CAM 守在喂鸟器旁，拍到鸟就识别种类并推送记录，像给阳台装了个观鸟员。 | ¥37–64 |
| XIAO 端侧鸟叫识别（国内重训） | XIAO Sense 板载麦克风+75KB 量化 CNN 端侧听声辨鸟，用 xeno-canto 录音管线重训国内鸟种。 | ¥48.99–62 +1 项待核实 |
| lynx 云台跟踪相机 | XIAO Sense + 双舵机云台端侧人脸/猫脸跟踪，自带 MCP Server 让 AI Agent 驱动它看向指定方向。 | ¥48.99–62 +1 项待核实 |

全部 25 个示例与 BOM 明细见在线页或 `data/projects.json`。

## 外部 AI 硬件 DIY 项目索引

共 51 个项目，分类计数：语音助手 6；认鸟听鸟 4；视觉相机 8；感知节点 8；可穿戴 2；桌面机器人 4；灵感参考 3；树莓派·视觉相机 3；树莓派·认鸟听鸟 2；树莓派·语音助手 1；树莓派·感知节点 3；树莓派·桌面小工具 3；树莓派·机器人 3；树莓派·灵感参考 1。

完整索引（链接/许可证/难度/预算/所用零件）见在线页或 [`data/projects.json`](data/projects.json) `externalProjects`。树莓派项目整机普遍超 ¥100（Zero 2 W 本身淘宝实核 ¥171–297），价值在借架构与生态，降本靠 ESP32/Pico 替代，逐项已标注。
️ 标注非商用（Noncommercial）的项目只能自用/学习，不能进收费产品；外部项目许可证以各仓库为准。

## 五段流程与买前验证（iterx 仿真）

先有创意，仿真验证可行性，然后采购，通过步骤和图片指导组装甚至焊接，最后出成品。BOM 管价格、iterx 管买前验证。**闸门：未仿真通过的点子不进采购清单。**

五段：①创意（创意库立项，Bodhi 从本库组 BOM）→ ②仿真验证可行性（iterx 建项目→`check` 接线校验，目录查不到的裸模块如 INMP441/MAX98357/SSD1306 用虚拟件自定义针脚→`build` 编译→`sim` 仿真，验逻辑接线、**验不了音质/功耗/WiFi**；树莓派 iterx 不支持）→ ③采购（对照 BOM 下单，泉确认）→ ④组装指导（步骤+图片，含焊接指导与注意事项，模板见数据文件 `assemblyTemplate`）→ ⑤成品（点亮验收+记录）。每个点子带五段进度指示。

状态口径：未验证 → 已建项目 → 编译通过 → 仿真通过，数据在 [`data/sim-validation.json`](data/sim-validation.json)，在线页「买前验证」区与整机 BOM 卡片同步显示。

| 点子 | 状态 | 日期 | 结果 |
|---|---|---|---|
| 小智桌面助手 | 仿真通过 | 2026-12-22 | 五段：创意✓ 仿真✓ 采购待淘宝核价完成 组装/成品未开始；desktop-assistant 实证（ESP32-S3+DHT+OLED）OLED 显示 25.0C/50% |
| BirdNETMic 阳台听鸟站 | 未验证 | — | 待建项目；INMP441 需虚拟件定义针脚 |
| Gizmo 巢箱相机 | 未验证 | — | 待建项目 |
| LD2410 在场感知节点 | 未验证 | — | 待建项目 |

## 数据口径

- **淘宝实核价**：登录淘宝核价，典型商品低价–中位价，备注写明规格陷阱（如 ESP32-S3 认准 N16R8、XIAO 认准 Sense 版、Zero 2 W 认准裸板）。
- **公开参考价**：厂商/经销商标价或第三方清单，一律标注来源与检索日期。
- **待核实**（`priceLow: null`）：查不到可信价格就不编价，待核价后回填。
- 价格会变动，以购买时为准。
- **BOM 闭包**：51 个外部项目与 25 个整机示例提到的每个硬件零件都在零件库有条目（有价带来源，或待核实占位）；`scripts/build.py` 校验示例 BOM 零件名必须存在于零件库。

## 本地运行 / 生成

`index.html` 数据内嵌，GitHub Pages 与本地双击打开都能用。

```bash
python3 scripts/build.py        # 校验数据并重新生成 index.html 与 data/parts.csv
python3 -m http.server 8000     # 可选：本地预览 http://localhost:8000
```

改数据只改 `data/parts.json` / `data/projects.json`，然后跑 build.py（会校验 slug、待核实价格、来源链接、图片与零件引用）。

## 贡献

见 [CONTRIBUTING.md](CONTRIBUTING.md)。核心规则：**价格必须有来源链接 + 核价日期 + 明确规格，禁止编价**；新项目请附仓库链接与许可证。

## 许可证

代码与数据整理采用 [MIT](LICENSE)。**图片除外**：`assets/` 下为第三方产品图，仅作零件识别示意，不在 MIT 范围内，来源见 [CREDITS.md](CREDITS.md)，权利人可要求移除。

---

# English

[中文](#open-hardware-bom--开源硬件价格检索) · **English**

> Price the parts before building AI hardware: 486 parts from dev boards, sensors, displays, audio, robotics and smart-home gear to premium AI hardware, each with a photo, specs and a price source, spanning ¥0.03–¥29,999; plus 25 ready-to-build BOM examples and an index of 51 external DIY projects. Unverifiable prices are labeled TBD — never invented. Example builds still mostly target under ¥100. (Figures as of 2026-12-22.)

![Open Hardware BOM](assets/cover.png)

**Live:** [GitHub Pages](https://momoq.github.io/open-hardware-bom/) · [tangoai.club version](https://tangoai.club/tools/hardware.html)

## What is this

| Layer | Contents | Data |
|---|---|---|
| 1. Parts price database | 486 parts across dev boards / cables & connectors / baseplates & structure / cameras / audio / wireless / power / basic components / drivers & actuators / sensing / displays / home actuators / smart-home finished-product references / Raspberry Pi accessories, each with specs, price range, price type, source, check date and notes (all 486 with product photos; sources in CREDITS.md) | [`data/parts.json`](data/parts.json) · [`data/parts.csv`](data/parts.csv) |
| 2. Project BOM examples | 25 AI hardware ideas with itemized BOMs and totals (totals count priced items only) | [`data/projects.json`](data/projects.json) `examples` |
| 3. External DIY project index | 51 verified open-source projects (including 16 Raspberry Pi projects) with links, licenses, difficulty, budgets, and references to parts in this repo | [`data/projects.json`](data/projects.json) `externalProjects` |

## Taobao-verified prices (8 parts)

Checked item-by-item while logged in on Taobao, 2026-12-22. Range = typical-listing low to median, excluding bait/accessory SKU prices. Spec traps are noted in the data (e.g. ESP32-S3 must be N16R8, XIAO must be the Sense variant).

| Part | Spec | Price (CNY) | Note |
|---|---|---|---|
| ESP32-S3 开发板 | N16R8（16MB Flash + 8MB PSRAM）裸板 | **¥10.4–18** | ¥1.7–7.31 多为低配SKU引流起价；代表商品¥17.42包邮 |
| ESP32-CAM | AI-Thinker，含 OV2640 摄像头 | **¥22.3–28** | 含摄像头+烧录座典型¥25–32；代表商品¥25.98包邮 |
| 树莓派 Zero 2 W | 带 Wi-Fi/蓝牙 | **¥171–297** | 比参考价贵很多；结果混Zero/Zero W/套件，下单前确认2W裸板 |
| Seeed XIAO ESP32S3 Sense | 带摄像头+麦克风的拇指大小开发板 | **¥48.99–62** | 认准Sense版（带OV3660 ¥49包邮）；¥22.77起为无摄像头标准版 |
| SU-03T 离线语音模块 | 离线语音识别，免联网 | **¥7.79–9.1** | 完整模块典型¥7.8–11.9；¥1–3.65为引流起价 |
| INMP441 麦克风模块 | I2S 数字麦克风 | **¥2.98–6.6** | 混兼容版；代表商品¥8.64包邮1000+人付款 |
| LD2410 毫米波雷达 | 人体存在感应 | **¥7.5–11.7** | 混LD2410B/C/D变体，按后缀选；代表商品¥12.72包邮 |
| DHT22 温湿度传感器 | 数字温湿度 | **¥2.9–5.3** | DHT22/AM2302模块典型¥4.3–6.5；代表商品¥4.62包邮 |

All other parts are public reference prices (with source and date) or TBD — see [parts.csv](data/parts.csv). Part names/specs/notes are in Chinese; the JSON schema is language-neutral.

## Cheapest example builds

See the Chinese table above or `data/projects.json` — 25 builds with itemized BOMs; totals count priced items only, unverified items are labeled, never invented.

## External AI hardware DIY projects

51 projects in total. Category counts (Chinese labels): 语音助手 6；认鸟听鸟 4；视觉相机 8；感知节点 8；可穿戴 2；桌面机器人 4；灵感参考 3；树莓派·视觉相机 3；树莓派·认鸟听鸟 2；树莓派·语音助手 1；树莓派·感知节点 3；树莓派·桌面小工具 3；树莓派·机器人 3；树莓派·灵感参考 1. Full index with links/licenses/difficulty/budgets/parts is on the live page or in `data/projects.json`. Raspberry Pi builds generally exceed ¥100 (Zero 2 W alone is ¥171–297 verified); their value is architecture/ecosystem, with ESP32/Pico as the budget path. ⚠️ Projects marked Noncommercial are for personal/learning use only and must not ship in paid products.

## Five-stage flow & pre-purchase validation (iterx)

Idea first, simulate feasibility, then buy, assemble (even solder) with step-by-step photo guidance, and ship a finished product. This repo prices the parts; iterx validates before buying. **Gate: ideas that have not passed simulation do not enter the purchase list.**

Stages: ① Idea (BOM from this repo) → ② Simulation (iterx project → wiring `check`, virtual parts for catalog-missing modules like INMP441/MAX98357/SSD1306 → `build` → `sim`; validates logic/wiring, **not** audio quality, power draw, or WiFi; Raspberry Pi unsupported) → ③ Purchase against the BOM → ④ Assembly guidance (steps + photos, incl. soldering notes; template in `assemblyTemplate`) → ⑤ Finished product (power-on acceptance + record). Each idea shows a five-stage progress indicator.

Status scale: unverified → project created → build passed → simulation passed. Data lives in [`data/sim-validation.json`](data/sim-validation.json) and is shown on the live page and on example-build cards. As of 2026-12-22 the desktop-assistant proof (ESP32-S3+DHT+OLED) passed simulation (OLED showed 25.0C/50%); BirdNETMic, Gizmo nest camera and the LD2410 presence node are unverified.

## Price policy

- **Verified Taobao prices**: logged-in checks, typical low–median range, spec traps noted.
- **Public reference prices**: vendor/third-party prices, always with source and date.
- **TBD** (`priceLow: null`): no trustworthy price found — labeled, not invented.
- Prices change; verify before ordering.
- **BOM closure**: every hardware part mentioned by the 51 external projects and 25 example builds has an entry in the parts database (priced with source, or TBD placeholder); `scripts/build.py` enforces that example BOM part names exist in the database.

## Run / build

Data is embedded into `index.html`, so it works on GitHub Pages and as a local file.

```bash
python3 scripts/build.py        # validate data, regenerate index.html and data/parts.csv
python3 -m http.server 8000     # optional local preview
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Every price needs a source link, a check date and an exact spec. No invented prices. New projects need a repo link and license.

## License

Code and data curation: [MIT](LICENSE). **Images excluded**: photos in `assets/` are third-party product images shown for part identification only; see [CREDITS.md](CREDITS.md). External projects keep their own licenses.

## One-click deploy

Pure static site (root `index.html` + `assets/` + `data/`, no build step):

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/momoq/open-hardware-bom)
[![Deploy to Netlify](https://www.netlify.com/img/deploy/button.svg)](https://app.netlify.com/start/deploy?repository=https://github.com/momoq/open-hardware-bom)
[![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/momoq/open-hardware-bom)

- GitHub Pages: live at https://momoq.github.io/open-hardware-bom/ (Settings → Pages → main / root)
- Vercel: `vercel.json` included (cleanUrls)
- Netlify: `netlify.toml` included (publish = root)
- Cloudflare: `wrangler.toml` included (static assets = root); or connect the repo in Cloudflare Pages with no build command and output directory `/`

