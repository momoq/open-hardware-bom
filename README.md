# Open Hardware BOM · 开源硬件价格检索

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Parts](https://img.shields.io/badge/parts-36-blue.svg)](data/parts.json)
[![Verified prices](https://img.shields.io/badge/Taobao%20verified-8-orange.svg)](#淘宝实核价-8-项)
[![Live page](https://img.shields.io/badge/live%20page-GitHub%20Pages-brightgreen.svg)](https://momoq.github.io/open-hardware-bom/)

**中文** · [English](#english)

> 做 AI 硬件，先算账。ESP32、树莓派、XIAO、传感器与辅料的零件价格库 + 整机 BOM 示例 + 外部 AI 硬件 DIY 项目索引。便宜档优先，整机目标 ¥100 内。查不到的价格标「待核实」，不编价。

![Open Hardware BOM](assets/cover.png)

**在线检索 / Live:** [GitHub Pages](https://momoq.github.io/open-hardware-bom/) · [tangoai.club 版](https://tangoai.club/tools/hardware.html)

## 这是什么

| 层 | 内容 | 数据文件 |
|---|---|---|
| 1. 零件价格库 | 36 项零件：开发板 / 语音 / 视觉 / 传感 / 执行 / 显示 / 电源 / 辅料，含规格、价格区间、价格类型、来源、核价日期、备注、产品图 | [`data/parts.json`](data/parts.json) · [`data/parts.csv`](data/parts.csv) |
| 2. 整机 BOM 示例 | 25 个 AI 硬件点子，含 BOM 明细与合计（合计只算已计价项） | [`data/projects.json`](data/projects.json) `examples` |
| 3. 外部 DIY 项目索引 | 17 个已核实的开源 AI 硬件项目，含链接、许可证、难度、预算，并引用本仓零件——项目查价格、零件反查项目 | [`data/projects.json`](data/projects.json) `externalProjects` |

## 淘宝实核价 8 项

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

| 项目 | 分类 | 许可证 | 难度 | 预算口径 |
|---|---|---|---|---|
| [小智 XiaoZhi（ESP32 大模型语音助手）](https://github.com/78/xiaozhi-esp32) | 语音助手 | MIT | ★★ | 已知件 ¥13–25，整机大概率 ¥100 内（功放/喇叭/屏待核价） |
| [ElatoAI 实时语音 AI](https://github.com/akdeb/ElatoAI) | 语音助手 | MIT（README 标注，商用前核对 LICENSE 原文） | ★★★★ | 已知件 ¥13–25 + 待核实件 |
| [ESP-SR 离线语音命令（乐鑫官方）](https://github.com/espressif/esp-sr) | 语音助手 | 乐鑫官方开源（见仓库 LICENSE） | ★★★ | 已知件 ¥13–25 + 执行件待核实 |
| [BirdNETMic + BirdNET-Go 阳台听鸟站](https://github.com/Sukecz/esp32-birdnet-mic) | 认鸟听鸟 | BirdNETMic MIT；BirdNET-Go/模型 CC BY-NC-SA 4.0 非商用 | ★★★ | ¥13–25（或 XIAO Sense ¥49–62），服务端用现有电脑 |
| [Bird_Acoustics 端侧鸟叫识别](https://github.com/arcTanMyAngle/Bird_Acoustics) | 认鸟听鸟 | MIT | ★★★★★ | ¥49–62 + microSD 待核实 |
| [BirdNET-Pi 鸟叫监听站](https://birdnet.cornell.edu/birdnet-pi) | 认鸟听鸟 | CC BY-NC-SA 非商用 | ★★★ | 超 ¥100（Zero 2 W 本身 ¥171–297，官方推荐 Pi 4/5） |
| [Gizmo Birdhouse 智能巢箱](https://github.com/open-gizmo/gizmo-birdhouse) | 视觉相机 | MIT | ★★ | ¥22–28 + 待核实件 |
| [BirdWatch 太阳能 AI 喂鸟器](https://github.com/danielson187/birdwatch/blob/HEAD/RELEASE_NOTES.md) | 视觉相机 | PolyForm Noncommercial 1.0.0 + CC BY-NC-SA，非商用 | ★★★★ | ¥22–28 + 电源件待核实，整机进 ¥100 不能保证 |
| [ESP-WHO 视觉框架（乐鑫官方）](https://github.com/espressif/esp-who) | 视觉相机 | 乐鑫官方开源（见仓库 LICENSE） | ★★★★ | XIAO Sense ¥49–62（官方板价格待核实） |
| [lynx 云台跟踪相机](https://github.com/alexnodeland/lynx) | 视觉相机 | MIT | ★★★★ | ¥49–62 + 舵机/打印件待核实 |
| [MagPi Wildlife Camera 移动触发动物相机](https://magazine.raspberrypi.com/articles/wildlife-camera-object-recognition) | 视觉相机 | 教程项目（Pi-timolo 开源） | ★★ | 原版超预算；ESP32-CAM 迁移版主控+传感器约 ¥30–40 |
| [MagPi 智能喂鸟器认种（A Bird in the Hand）](https://magazine.raspberrypi.com/articles/a-bird-in-the-hand-smart-bird-feeder) | 认鸟听鸟 | 杂志项目展示 | ★★★ | 原版超预算；ESP32-CAM 迁移版有机会 ¥100 内（外壳另算） |
| [LD2410 在场感知节点（ESPHome）](https://github.com/Wimboro/esp32-ld2410c-presence) | 感知节点 | MIT（配置样例；成熟度来自 ESPHome 内置 ld2410 组件） | ★ | 已知件约 ¥21–35 + 灯带待核实 |
| [OpenGlass 开源 AI 眼镜](https://github.com/BasedHardware/OpenGlass) | 可穿戴 | MIT（已停维护，迁移至 Omi） | ★★★ | ¥49–62 + 电池/打印夹待核实 |
| [StackChan AI 桌面机器人](https://github.com/m5stack/StackChan) | 桌面机器人 | 许可待核实（根目录未见 LICENSE） | ★★★ | 超 ¥100，灵感参考 |
| [Edison 语音 AI 助手时钟](https://github.com/DevMiser/Edison) | 灵感参考 | 开源（见仓库） | ★★★ | 原版 Pi 4 超预算；ESP32-S3 无屏迁移版 ¥100 内概率高 |
| [DaVinci 语音生图墨水屏画框](https://github.com/DevMiser/DaVinci_The_Artist) | 灵感参考 | 开源（见仓库） | ★★★★ | 超 ¥100，灵感参考 |

⚠️ 标注非商用（Noncommercial）的项目只能自用/学习，不能进收费产品；外部项目许可证以各仓库为准。

## 数据口径

- **淘宝实核价**：登录淘宝核价，典型商品低价–中位价，备注写明规格陷阱（如 ESP32-S3 认准 N16R8、XIAO 认准 Sense 版、Zero 2 W 认准裸板）。
- **公开参考价**：厂商/经销商标价或第三方清单，一律标注来源与检索日期。
- **待核实**（`priceLow: null`）：查不到可信价格就不编价，待核价后回填。
- 价格会变动，以购买时为准。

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

> Price the parts before building AI hardware. A parts price database (ESP32, Raspberry Pi, XIAO, sensors, accessories) + ready-to-build project BOMs + an index of external open-source AI hardware DIY projects. Budget-first: whole builds target under ¥100. Prices we cannot verify are labeled TBD — never invented.

![Open Hardware BOM](assets/cover.png)

**Live:** [GitHub Pages](https://momoq.github.io/open-hardware-bom/) · [tangoai.club version](https://tangoai.club/tools/hardware.html)

## What is this

| Layer | Contents | Data |
|---|---|---|
| 1. Parts price database | 36 parts across dev boards / voice / vision / sensing / actuation / display / power / accessories, each with specs, price range, price type, source, check date, notes and a product photo | [`data/parts.json`](data/parts.json) · [`data/parts.csv`](data/parts.csv) |
| 2. Project BOM examples | 25 AI hardware ideas with itemized BOMs and totals (totals count priced items only) | [`data/projects.json`](data/projects.json) `examples` |
| 3. External DIY project index | 17 verified open-source projects with links, licenses, difficulty, budgets, and references to parts in this repo | [`data/projects.json`](data/projects.json) `externalProjects` |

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

See the index table above (17 projects: voice assistants, bird listening/cameras, vision, presence sensing, wearables, desktop robots). ⚠️ Projects marked Noncommercial are for personal/learning use only and must not ship in paid products.

## Price policy

- **Verified Taobao prices**: logged-in checks, typical low–median range, spec traps noted.
- **Public reference prices**: vendor/third-party prices, always with source and date.
- **TBD** (`priceLow: null`): no trustworthy price found — labeled, not invented.
- Prices change; verify before ordering.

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
