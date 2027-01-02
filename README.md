# 造物工坊 · IdeaForge

1215+ 项零件带图、66 件有文档依据 3D、1195 项有参考价、20 项待核实不编价，零件库持续扩充、不定时更新，核心 100 项亚马逊美元价核到 89 项。一句话描述想法，拆出零件清单和整机 BOM 预估，买之前先跑仿真，外壳可以生成 STL 打印。需求拆解支持自带 API Key（BYOK）。

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Parts](https://img.shields.io/badge/parts-1215%2B-blue.svg)](data/parts.json)
[![Live page](https://img.shields.io/badge/live%20page-GitHub%20Pages-brightgreen.svg)](https://momoq.github.io/open-hardware-bom/)

**中文** · [English](#open-hardware-workshop-english) · [日本語](README.ja.md)

> **把想法，做成真的。** 我们相信，做硬件应该像做软件一样简单。今天，AI 能陪一个想法，走完从灵感到成品的路。先算钱，再下单；仿真跑通了，再掏钱买。1215+ 项零件都有图（持续扩充、不定时更新），66 件有文档依据 3D、其余实拍图；1195 项价格我查到了，20 项没查到，标了待核实，没编。点开零件详情有淘宝/京东/Amazon/1688 多家比价。核心 100 项又查了亚马逊美元价，查到 89 项。30 个我攒的点子 + 63 个别人的项目，桌面 AI 助手整机预估 ¥74.38 起。从想法到做完，五段都在这儿，整套开源，MIT。

![造物工坊 · IdeaForge：把想法，做成真的——1215 项元器件、66 件有文档依据 3D，右侧 ESP-Mosaico 与 ESP32-S3 两块板高精度 3D](assets/cover-1215-v3.jpg)

*封面右侧两块板：ESP-Mosaico（ESP32-S31，¥425–648，价格册第 600 项）与 ESP32-S3 开发板（¥10.4–18），均为泉用 kaataa3d 制作的高精度 3D 截图；Raspberry Pi 5（价格册第 3 项，¥500–600）另有泉用 kaataa3d 制作的高细节 3D 页（[`assets/kaataa-pi5/`](assets/kaataa-pi5/)，点 CPU / 电源 / GPIO / RP1 看特写）；Raspberry Pi Pico 2（价格册第 76 项，¥36–43，RP2350）另有泉用 kaataa3d 制作的高细节 3D 页（[`assets/kaataa-pico2/`](assets/kaataa-pico2/)，点器件切换视角、看引脚图）——四块 kaataa3d 高细节板（ESP-Mosaico / ESP32-S3 / Raspberry Pi 5 / Pico 2）；1215 项零件带图、66 件有文档依据 3D，1195 项有参考价，20 项待核实不编价。*


**在线检索 / Live:** [GitHub Pages](https://momoq.github.io/open-hardware-bom/) · [动手实验室 lab.html](https://momoq.github.io/open-hardware-bom/lab.html) · [ESP32工程教程七篇19课 esp.html](https://momoq.github.io/open-hardware-bom/esp.html) · [tangoai.club 版](https://tangoai.club/tools/hardware.html) · [tangoai 实验室](https://tangoai.club/tools/lab.html)

页面首屏为叙事入口（大字主张 + 四大数字 + 双 CTA，可收起并记忆），下方三 Tab 药丸滑动切换：**BOM 价格册**默认打开、**AI 硬件创意流水线**次之、**PCB 下单前检查卡**第三（14 问可复制：整卡/入门 5/进阶 10/高阶 14 + 打回话术，四关分组；深链 `#pcb-check` 直达）；**ESP32 工程教程 · 七篇19课**为独立页面 [`esp.html`](esp.html)（同一块 ESP32-S3-DevKitC-1 长成桌面环境小站，八层收敛排障、每课取证验收，含可选语音篇共19课、不含16课，逐课建设不定时更新）；**动手实验室**为独立页面 [`lab.html`](lab.html)（20 个小实验、6 阶段、真 3D，含圣诞树点灯；旧深链 `#hands-on-lab` / `#lab-<实验>` 自动跳转）；支持方向键切 Tab、卡片键盘聚焦与 Enter/Space 打开、搜索清除与结果播报、抽屉 Esc/回焦、回顶与统一 toast，动效遵循 `prefers-reduced-motion`。四语切换（中文 / English / 日本語 / 한국어，默认中文、选择会记住）：EN 译 UI，日/韩译叙事 Hero 与顶栏/三 Tab 等骨架；零件备注等数据文本仍为中文，页内有标注，不假装全译。

**零件详情与多家比价**：点零件卡（或卡上「价格来源 / Amazon」）先打开详情抽屉，不直接跳外站——大图、规格、分类/分组、核价日期、文档依据、3D（仅 66 件有文档依据）、小实验、用在哪些项目、同类零件都在详情里，外链只在详情内「去来源」。多家价格对比表逐渠道列价：88 件已有 ≥2 家已核价（淘宝/天猫、京东、Amazon 等，`data/parts.json` 的 `offers[]`，含来源说明与核价日期；2026-12-27 淘宝+京东登录搜索页主流价回填 17 件，未计运费）；只有一家的明示「第二家待核实，不编价」，并给淘宝/京东/1688/Amazon 搜索比价入口（标注非已核价）。深链 `#part-<slug>` 直达详情。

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
| 1. 零件价格库 | 1215 项零件：开发板 / 线材连接 / 底板结构 / 摄像头 / 音频 / 无线 / 电源 / 基础元件 / 驱动执行 / 传感 / 显示 / 家居执行 / 智能家居成品参照 / 树莓派配件，含规格、价格区间、价格类型、来源、核价日期、备注（1215 项均带产品图，来源见 CREDITS.md）；核心 100 项另有 Amazon.com 美元价（89 项核到、11 项待核实，2026-12-23 核，人民币按汇率 7.15 折算，多件装注明换算，数据 [`data/amazon-core100.json`](data/amazon-core100.json)），其余标「Amazon 价待补」 | [`data/parts.json`](data/parts.json) · [`data/parts.csv`](data/parts.csv) |
| 2. 整机 BOM 示例 | 25 个 AI 硬件点子，含 BOM 明细与合计（合计只算已计价项） | [`data/projects.json`](data/projects.json) `examples` |
| 3. 外部 DIY 项目索引 | 63 个已核实的开源项目（含 16 个树莓派项目、1 个画板工具 OpenPE、1 个通信射频 NoModem、1 个传感仪器 SonicCam-64），含链接、许可证、难度、预算，并引用本仓零件——项目查价格、零件反查项目 | [`data/projects.json`](data/projects.json) `externalProjects` |
| 4. 创意库 + 火花碰撞器 | 30 个点子全量（平台/AI能力/场景、四维评分、状态、BOM、五段字段）+ 平台×AI能力×场景三槽碰撞词表与组合逻辑 | [`data/ideas.json`](data/ideas.json) |
| 6. 需求拆解 Skill + 本地规则 | 一句话想法→功能拆解→平台选型→BOM→五段步骤→风险；本地规则引擎关键词匹配生成草稿（非 AI 生成） | [`skills/hardware-idea-decompose/SKILL.md`](skills/hardware-idea-decompose/SKILL.md) · [`data/decompose-rules.json`](data/decompose-rules.json) |
| 5. 五段流程与买前验证 | 创意→仿真→采购→组装→成品；iterx 仿真状态全量（未仿真通过不进采购）、已验证接线图/屏幕输出、组装模板 | [`data/sim-validation.json`](data/sim-validation.json) · [`data/ideas.json`](data/ideas.json) `simRecords` |
| 7. 3D/热点板卡查看器 | 项目详情内整机可旋转/缩放/翻面，组件编号热点与索引联动，点看参数/接线针脚/价格册，组装步骤与 BOM 行联动高亮（真 GLB 模型，懒加载） | [`data/board-viewer.json`](data/board-viewer.json) |


## 创意库 25 点子全量 + 火花碰撞器

工作台「硬件+AI 创意库」全流程同步至本仓：在线页含可交互火花碰撞器（平台 × AI 能力 × 场景三槽随机/手选，命中已有组合展示对应点子，未命中本地生成草稿骨架；不调用模型、不保存——AI 展开与一键跑仿真只在工作台）和 25 点子卡片（评分/状态/五段进度/BOM 明细）。评分顺序：可行性/趣味/实用/成本（成本分由 BOM 中位价推导）。

| 点子 | 平台 | AI 能力 | 场景 | 评分 | BOM 合计 | 状态 | 仿真 |
|---|---|---|---|---|---|---|---|
| 桌面 AI 小助手（会听会说带表情） | ESP32 | 大模型对话 | 桌面 | 5/5/3/5 | ¥58.7–97 | 评估中 | 未验证 |
| 阳台 AI 认鸟相机 | ESP32 | 视觉识别 | 阳台/户外 | 4/5/3/5 | ¥37–64 | 灵感 | 未验证 |
| 树莓派 5 本地 AI 家庭中枢 | 树莓派 | 本地大模型 | 家居 | 4/4/5/3 | ¥680–860 | 灵感 | 未验证 |
| 墨水屏 AI 每日一诗台历 | 树莓派 | 内容生成 | 桌面 | 5/4/3/4 | ¥121.59–228.78 | 灵感 | 未验证 |
| 离线语音智能台灯 | Arduino | 离线语音 | 家居 | 5/3/4/4 | ¥185–211 | 灵感 | 未验证 |
| Jetson 视觉跟随机器人 | Jetson | 视觉识别 | 机器人 | 3/5/3/1 | ¥3204–4026 | 灵感 | 未验证 |
| RK3588 本地大模型一体机 | RK3588/国产AI板 | 本地大模型 | 桌面 | 3/4/5/2 | ¥950–950 | 评估中 | 未验证 |
| M5Stack 桌面宠物机器人 | M5Stack | 大模型对话 | 桌面 | 4/5/2/3 | ¥269–450 | 灵感 | 未验证 |
| XIAO AI 胸针记录仪 | Seeed XIAO | 多模态理解 | 可穿戴 | 4/4/4/5 | ¥66–123 | 灵感 | 未验证 |
| micro:bit AI 体感游戏手柄 | micro:bit | 动作识别 | 教育/娱乐 | 5/5/2/4 | ¥140–190 | 灵感 | 未验证 |
| MaixCAM 手势门禁 | AI 摄像头模组 | 视觉识别 | 家居 | 3/4/4/4 | ¥174–410 | 灵感 | 未验证 |
| 离线语音开关改造件 | 语音模块 | 离线语音 | 家居 | 4/3/5/5 | ¥9–30（另1项待核实） | 灵感 | 未验证 |
| AI 翻译/提词智能眼镜 | 智能眼镜 | 多模态理解 | 可穿戴 | 2/5/4/? | ¥0–0（另1项待核实） | 灵感 | 未验证 |
| AI 健康手环（心率血氧） | 可穿戴设备 | 健康分析 | 可穿戴 | 4/3/4/4 | ¥74–143 | 灵感 | 未验证 |
| AI 巡逻小车（看家） | 机器人套件 | 视觉识别 | 机器人 | 3/5/3/5 | ¥57–101 | 灵感 | 未验证 |
| 在场感知 AI 灯光管家 | ESP32 | 传感分析 | 家居 | 5/3/5/5 | ¥50–101 | 评估中 | 未验证 |
| AI 植物管家 | 树莓派 | 传感分析 | 家居 | 5/3/4/4 | ¥95–190 | 灵感 | 未验证 |
| Gizmo 智能巢箱相机 | ESP32 | 视觉触发拍照 | 阳台/户外 | 5/4/3/5 | ¥22.3–28（另2项待核实） | 灵感 | 未验证 |
| BirdNETMic 阳台听鸟站 | ESP32 | 鸟叫识别 | 阳台/户外 | 4/5/4/5 | ¥13.38–24.6（另1项待核实） | 灵感 | 未验证 |
| BirdWatch 太阳能 AI 喂鸟器 | ESP32 | 视觉识别 | 阳台/户外 | 3/5/4/5 | ¥22.3–28（另1项待核实） | 灵感 | 未验证 |
| XIAO 端侧鸟叫识别（国内重训） | Seeed XIAO | 端侧鸟叫识别 | 阳台/户外 | 3/5/4/5 | ¥48.99–62（另1项待核实） | 灵感 | 未验证 |
| 小智 AI 面包板桌面助手 | ESP32 | 大模型对话 | 桌面 | 5/5/4/5 | ¥13.38–24.6（另1项待核实） | 灵感 | 仿真通过 |
| lynx 云台跟踪相机 | Seeed XIAO | 视觉跟踪 | 内容拍摄 | 3/5/3/5 | ¥48.99–62（另1项待核实） | 灵感 | 未验证 |
| OpenGlass 开源 AI 眼镜 | 智能眼镜 | 多模态理解 | 可穿戴 | 3/5/3/5 | ¥48.99–62（另1项待核实） | 灵感 | 未验证 |
| ESP-WHO 手势识别控拍摄 | Seeed XIAO | 手势识别 | 内容拍摄 | 3/4/4/5 | ¥48.99–62 | 灵感 | 未验证 |

## 需求拆解 Skill + 本地规则拆解

页面顶部三 Tab：「BOM 价格册」在前默认打开，「AI 硬件创意流水线」（五段流程+需求拆解+火花碰撞器+创意库）随后，「PCB 下单前检查卡」第三。动手实验室在独立页 `lab.html`，从首页顶栏与三 Tab 下方入口进入。需求拆解三入口：一句话快捷、**步骤引导向导**（7 步：想做什么/用在哪/感知/执行/供电/联网/预算，选项+自由补充、进度条、可回退，汇总后一键拆解）、**粘贴链接做同款**（解析公开页面标题/描述/预览图提取功能形态，自研实现不复制设计素材、注明灵感来源，解析失败补一句描述继续；自部署中转 `scripts/decompose_relay.py` 含 `/link-meta` 端点，SSRF 防护+限流，只抓公开元信息）。

把一句话硬件想法拆成可落地的点子，有两层：

- **Skill（方法沉淀）**：[`skills/hardware-idea-decompose/SKILL.md`](skills/hardware-idea-decompose/SKILL.md)——功能需求拆解六问、平台选型规则（ESP32-S3 / XIAO ESP32S3 Sense / ESP32-CAM / 树莓派 Zero 2 W / 树莓派 5 / Jetson / RK3588 / micro:bit / M5Stack 的适用场景与算力/摄像头/音频/功耗/价格取舍）、对接 1215 项价格册组 BOM 预估单（核心件/辅料/可选件三组分列，整机总价=核心+辅料已计价项、可选另计，查不到标待核实、不编价，可复制清单）、五段实现步骤模板（创意→iterx `check/build/sim` 仿真→采购闸门→组装焊接→成品验收）、风险与替代方案。输出字段与 `data/ideas.json` 点子对齐（title/pitch/platform/scene/aiCapability/hardware/aiApproach/mvpSteps/risks/bom/评分），可一键存点子。
- **规则数据（本地引擎）**：[`data/decompose-rules.json`](data/decompose-rules.json)——12 条场景规则（认鸟/摄像头识别、语音助手、温湿度监测、智能灯光/在场感知、机器人小车、穿戴/健康、浇花/农业、门禁/安防、桌面摆件/表情、音频播放、本地大模型中枢），每条含关键词、平台推荐（理由/备选/取舍）、零件与价格（引自 `parts.json`）、五段步骤与风险。网站默认走**本地规则拆解**（2026-12-23 起，Grok AI 拆解先停）；Grok 服务器中转与服务器 Key 配置保留、前端开关 `OHB_DECOMPOSE_AI` 预留，充值后改开关即可切回网站 AI（Key 只在服务器端、前端不接触，限流防刷），中转脚本见 [`scripts/decompose_relay.py`](scripts/decompose_relay.py)（自部署需在服务器环境文件自配 `AI_API_KEY`/`AI_BASE_URL`/`AI_MODEL`，兼容旧名 `GROK_*`，仓库不含任何密钥）；开源库默认本地规则，用户也可主动配置自己的 API Key 直连 AI 拆解（见下「BYOK 多厂商接入」，Key 只存本机浏览器 localStorage，不上传服务器）：关键词匹配生成结构化草稿，不调用模型，页面标注「本地规则拆解（非 AI 生成）」；草稿采购前仍须走仿真闸门并复核价格规格。

### BYOK 多厂商接入（开源版自配 API Key）

部署后打开页面「AI 硬件创意流水线 → 需求拆解 → 我的 API Key」，选厂商、填 Key 即可用自己的模型拆解（prompt 沿用 Skill 方法，零件价格仍由本地价格册匹配组 BOM 预估单，不编价）。Key 只存你本机浏览器 localStorage、由浏览器直连厂商 API，不上传任何服务器；点「清除」立即删除。未配置时默认本地规则；AI 调用失败自动降级本地规则并明示原因。

| 厂商 | base_url（预设，可改） | 默认模型 | 浏览器直连 |
|---|---|---|---|
| Grok（xAI） | `https://api.x.ai/v1` | `grok-4.1-fast` | ✅ 可直连 |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` | ⚠️ 多被 CORS 拦截，走中转 |
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` | ✅ 可直连 |
| 通义千问（阿里云百炼） | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-plus` | ⚠️ 多被 CORS 拦截，走中转 |
| 智谱 GLM | `https://open.bigmodel.cn/api/paas/v4` | `glm-4-flash` | ⚠️ 多被 CORS 拦截，走中转 |
| 月之暗面 Kimi | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` | ⚠️ 多被 CORS 拦截，走中转 |
| 自定义 | 自填任意 OpenAI 兼容端点 | 自填 | 需端点允许 CORS，否则走中转 |

CORS 不通的厂商自部署中转：运行 [`scripts/decompose_relay.py`](scripts/decompose_relay.py)，服务器环境变量设 `AI_API_KEY`（你的 Key）、`AI_BASE_URL`（上表地址）、`AI_MODEL`（模型名），再把页面「接口地址」改成你的中转地址（如 `https://your-host/tools/decompose-api` 的同源反代，或中转服务地址）。中转含限流，Key 只在服务器环境文件（建议 root 600），仓库与前端不含任何密钥。模型名都可在页面改（如换 `deepseek-reasoner`、`qwen-max`、`glm-4-plus`、Kimi 新模型）。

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

共 63 个项目，分类计数：语音助手 7；认鸟听鸟 4；视觉相机 8；感知节点 8；可穿戴 2；桌面机器人 4；灵感参考 3；树莓派·视觉相机 3；树莓派·认鸟听鸟 2；树莓派·语音助手 1；树莓派·感知节点 3；树莓派·桌面小工具 3；树莓派·机器人 3；树莓派·灵感参考 1；画板工具 1（OpenPE，Apache-2.0，AI 辅助电力电子画板与仿真，原生 KiCad 10 文件、Agent 提议人工 Review）；通信射频 1（NoModem，AGPL-3.0 强传染，ESP32-S3 软件无线电 LTE；⚠️发射为授权频段、仅屏蔽实验室/许可，本仓只收录只接收扫描演示）；传感仪器 1（SonicCam-64，64 麦克风 FPGA 声学相机，⚠️仓库无 LICENSE、传播帖称 MIT 不成立，复刻/商用先向作者确认）。

完整索引（链接/许可证/难度/预算/所用零件）见在线页或 [`data/projects.json`](data/projects.json) `externalProjects`。树莓派项目整机普遍超 ¥100（Zero 2 W 本身淘宝实核 ¥171–297），价值在借架构与生态，降本靠 ESP32/Pico 替代，逐项已标注。
️ 标注非商用（Noncommercial）的项目只能自用/学习，不能进收费产品；外部项目许可证以各仓库为准。

## 五段流程与买前验证（iterx 仿真）

先有创意，仿真验证可行性，然后采购，通过步骤和图片指导组装甚至焊接，最后出成品。BOM 管价格、iterx 管买前验证。**闸门：未仿真通过的点子不进采购清单。**

五段：①创意（创意库立项，Bodhi 从本库组 BOM）→ ②仿真验证可行性（iterx 建项目→`check` 接线校验，目录查不到的裸模块如 INMP441/MAX98357/SSD1306 用虚拟件自定义针脚→`build` 编译→`sim` 仿真，验逻辑接线、**验不了音质/功耗/WiFi**；树莓派 iterx 不支持）→ ③采购（对照 BOM 下单，泉确认）→ ④组装指导（步骤+图片，含焊接指导与注意事项，模板见数据文件 `assemblyTemplate`）→ ⑤成品（点亮验收+记录）。每个点子带五段进度指示。

**整机 3D/热点查看器**：小智桌面助手详情的仿真段内嵌查看器——拖动旋转、滚轮/双指缩放、翻转背面、自动旋转；9 个组件热点（ESP32-S3/OLED/INMP441/MAX98357A/DHT22/喇叭/18650+TP4056/排针焊点/USB-C）与正/背面索引联动，点击看参数、接线针脚（GPIO5/6/7/10 等）与价格册入口；组装步骤点击亮起对应热点，BOM 行 hover/点击定位组件。真 GLB 模型重建示意、非官方渲染，参数以接线图/BOM 为准；交互形式灵感来自浏览器内硬件说明书式查看器（如 @NebulaInscribe 的 ESP32-S31 查看器），自写实现、未用其素材/模型/文案。数据：[`data/board-viewer.json`](data/board-viewer.json)。

**66 件有文档依据 3D（其余只留实拍图）**：只有 66 件有开源文档/公开尺寸依据的展示 3D 入口（点开懒加载 GLB，`assets/models/`，旋转/翻面/点热点看组件），其余零件只留实拍图、不展示平铺贴图假 3D；第 600 项 ESP-Mosaico（ESP32-S31，¥425–648）点开直达泉用 kaataa3d 制作的高精度三维展示页（[`assets/kaataa-mosaico/`](assets/kaataa-mosaico/)，整机/核心板正面/背面三视图，程序化 Three.js、非 GLB）；第 601 项 M5Stack Stamp-P4X（ESP32-P4，¥93，模块价）点开为造物工坊程序化示意页（[`assets/stamp-p4x/`](assets/stamp-p4x/)，拖动旋转/拆开看分层，非官方图）。52 项按官方尺寸/参考设计/现成 3D 重建（P0 核心件 + core-100 补充批：Pi 5/Camera Module 3/Pico W/Pico 2/Pico 2 W/Uno R4 WiFi/BOX-3/MAX98357/INMP441/SG90 为官方/开源 STEP 转 GLB，CoreS3 为官方结构 STL，XIAO ESP32S3 Sense 按 Seeed 官方 KiCad 工程、PCA9685 按 Adafruit Eagle 工程重建，ESP32-S3 为 N16R8 双 USB-C 裸板照片+公开规格重建，其余为参数化重建；逐项分级 grade 见 models.json），548 项用产品图照片贴图+形状模板重建（显示屏/模块板/电池电机/线缆/工具/成品盒/灯带/轮子/机械臂等 27 类模板）并标注；逐项来源与路线见 [`data/models.json`](data/models.json)，生成脚本 [`scripts/build_models.py`](scripts/build_models.py) + [`scripts/build_models_all.py`](scripts/build_models_all.py)。全部为重建示意、非官方渲染，尺寸为典型值估算。

**参数化外壳生成（组装子步）**：桌面 AI 小助手详情的组装段内嵌外壳生成器——按 ESP32-S3 官方尺寸（62.74×25.40mm）参数化生成底壳+上盖（USB 开口、OLED 窗、喇叭槽、拾音孔、散热槽、螺丝柱/卡扣），壁厚/间隙/内高/公差档可调、联动重算外形与耗材，纯前端导出 STL/3MF 可直接打印，附打印校验提示（粗估、非工业认证）。参数化思路灵感来自 Claude 3D Builds，自写实现、未用其服务/代码/素材。离线生成脚本 [`scripts/enclosure.py`](scripts/enclosure.py)，数据格式 [`data/enclosure.json`](data/enclosure.json)，样例文件 [`assets/enclosure/xiaozhi/`](assets/enclosure/xiaozhi/)（STL/3MF/GLB/预览图）。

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
- **BOM 闭包**：63 个外部项目与 25 个整机示例提到的每个硬件零件都在零件库有条目（有价带来源，或待核实占位）；`scripts/build.py` 校验示例 BOM 零件名必须存在于零件库。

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

# IdeaForge · Open Hardware Workshop (English)

1215 parts with photos, 66 with document-based 3D, 1195 priced, 20 marked unverified (no invented prices), 89 of the core 100 checked on Amazon. Describe an idea in one sentence and get a parts list with a BOM estimate; simulate before you buy, and generate a printable enclosure (STL). Idea breakdown supports bring-your-own API key (BYOK). MIT-licensed.

[中文](#造物工坊--ideaforge) · **English** · [日本語](README.ja.md)

> **Ideas, made real.** We believe building hardware should be as easy as building software. Today, AI can walk an idea all the way from spark to finished product. Price it before you order; simulate first, spend after it passes. 1215 parts, all with photos, 66 with document-based 3D; 1,195 prices I tracked down, 20 I couldn't find are marked unverified — not invented. Of the core 100 parts, 89 also have Amazon USD prices. 30 of my ideas + 63 other people's projects; the desktop AI assistant build estimates from ¥74.38. From idea to finished, all five stages here, fully open source, MIT.

![IdeaForge: Ideas, made real — 1215 parts, 66 with document-based 3D; ESP-Mosaico and ESP32-S3 high-detail 3D on the right](assets/cover-1215-v3.jpg)

*The two boards on the cover: ESP-Mosaico (ESP32-S31, ¥425–648, part #600 in the price book) and the ESP32-S3 dev board (¥10.4–18), both high-detail 3D made by Quan with kaataa3d; Raspberry Pi 5 (part #3, ¥500–600) also has a high-detail kaataa3d page by Quan ([`assets/kaataa-pi5/`](assets/kaataa-pi5/), tap CPU / power / GPIO / RP1 for close-ups); Raspberry Pi Pico 2 (part #76, ¥36–43, RP2350) also has a high-detail kaataa3d page by Quan ([`assets/kaataa-pico2/`](assets/kaataa-pico2/), tap components to switch views, pinout included) — four kaataa3d high-detail boards in all (ESP-Mosaico / ESP32-S3 / Raspberry Pi 5 / Pico 2); 1215 parts with photos, 66 with document-based 3D, 1195 priced, 20 marked unverified.*


**Live:** [GitHub Pages](https://momoq.github.io/open-hardware-bom/) · [Hands-on Lab](https://momoq.github.io/open-hardware-bom/lab.html) · [tangoai.club version](https://tangoai.club/tools/hardware.html) · [tangoai lab](https://tangoai.club/tools/lab.html)

The page opens with a narrative hero (headline, four key numbers, dual CTAs; collapsible and remembered), then pill-style triple tabs: **BOM Price Book** by default, **AI Hardware Pipeline** second, **PCB Pre-order Checklist** third (14 copyable questions, tiered 5/10/14, four gates; deep link `#pcb-check`). The **Hands-on Lab** is a standalone page, [`lab.html`](lab.html) (20 experiments, 6 stages, real 3D; legacy `#hands-on-lab` / `#lab-<slug>` links redirect there). Arrow-key tab switching, keyboard-focusable cards (Enter/Space to open), search clear + live result count, drawer Esc/focus-return, back-to-top and unified toasts; motion respects `prefers-reduced-motion`. Four languages (中文 / English / 日本語 / 한국어; Chinese by default, choice remembered): EN translates the UI, JA/KO cover the narrative hero and the top-bar/triple-tab skeleton; part notes and other data text remain in Chinese, noted on-page — not pretending to be fully translated.

**Part detail & multi-store price comparison**: clicking a part card (or its price-source / Amazon link) opens a detail drawer first instead of jumping to a store — photo, specs, category/group, check date, datasheet basis, 3D (only the 66 document-based models), hands-on lab links, projects using it, and similar parts; outbound links live inside the drawer. The comparison table lists each checked channel: 88 parts already have ≥2 verified offers (Taobao/Tmall, JD, Amazon, etc. in `offers[]` in `data/parts.json`, with source notes and check dates; 17 parts backfilled 2026-12-27 from logged-in Taobao + JD search-page mainstream prices, shipping excluded). Single-offer parts say so plainly ("second source unverified — no invented price") and offer Taobao / JD / 1688 / Amazon search links for comparison (labeled not verified). Deep link `#part-<slug>` opens the detail directly.

## What is this

| Layer | Contents | Data |
|---|---|---|
| 1. Parts price database | 1215 parts across dev boards / cables & connectors / baseplates & structure / cameras / audio / wireless / power / basic components / drivers & actuators / sensing / displays / home actuators / smart-home finished-product references / Raspberry Pi accessories, each with specs, price range, price type, source, check date and notes (all 1,215 with product photos; sources in CREDITS.md) | [`data/parts.json`](data/parts.json) · [`data/parts.csv`](data/parts.csv) |
| 2. Project BOM examples | 25 AI hardware ideas with itemized BOMs and totals (totals count priced items only) | [`data/projects.json`](data/projects.json) `examples` |
| 4. Decomposition Skill + local rules | One-line idea → functional decomposition → platform choice → BOM → five stages → risks; local keyword-rule draft (not AI-generated) | [`skills/hardware-idea-decompose/SKILL.md`](skills/hardware-idea-decompose/SKILL.md) · [`data/decompose-rules.json`](data/decompose-rules.json) |
| 3. External DIY project index | 63 verified open-source projects (including 16 Raspberry Pi projects, 1 PCB design tool OpenPE, 1 RF/comms project NoModem, and 1 sensing instrument SonicCam-64) with links, licenses, difficulty, budgets, and references to parts in this repo | [`data/projects.json`](data/projects.json) `externalProjects` |

## Idea-decomposition Skill + local rule-based decomposition

The page opens with triple top tabs: **BOM Price Book** first (default; 1,215 parts with photos/prices, whole-machine BOMs, per-part detail drawer), **AI Hardware Pipeline** second (five-stage flow, idea decomposition with step-by-step wizard + paste-a-link clone, Spark Collider, idea library), **PCB Pre-order Checklist** third. Deep links such as `#idea-1` auto-switch to the pipeline tab.

Turn a one-line hardware idea into a buildable project, in two layers:

- **Skill (the method)**: [`skills/hardware-idea-decompose/SKILL.md`](skills/hardware-idea-decompose/SKILL.md) — functional decomposition, platform selection rules (ESP32-S3 / XIAO ESP32S3 Sense / ESP32-CAM / Raspberry Pi Zero 2 W / Raspberry Pi 5 / Jetson / RK3588 / micro:bit / M5Stack: compute/camera/audio/power/price trade-offs), BOM estimate against the 1215-part price database (core/accessories/optional grouped, total = priced core+accessories, optional counted separately, unverifiable prices labeled TBD, never invented, copyable list), the five-stage template (idea → iterx `check/build/sim` → purchase gate → assembly/soldering → acceptance), risks and alternatives. Output fields match `data/ideas.json` ideas, so a draft can be saved as an idea in one click. (Skill text is in Chinese.)
- **Rule data (local engine)**: [`data/decompose-rules.json`](data/decompose-rules.json) — 12 scene rules (bird/camera recognition, voice assistant, temperature/humidity monitoring, presence lighting, robot car, wearable/health, watering/agriculture, access/security, desktop pet/expression, audio player, local-LLM hub), each with keywords, platform recommendation (reason/alternatives/trade-offs), parts priced from `parts.json`, five-stage steps and risks. The website defaults to **local rule-based decomposition** (since 2026-12-23; Grok AI decomposition paused); the Grok server relay and server-side key config are retained with a front-end `OHB_DECOMPOSE_AI` switch to re-enable website AI after topping up (the key lives only on the server, never reaches the browser, rate-limited), relay script in [`scripts/decompose_relay.py`](scripts/decompose_relay.py) (self-hosting requires your own `AI_API_KEY`/`AI_BASE_URL`/`AI_MODEL` in a server env file, legacy `GROK_*` names still work; this repo contains no keys); the open-source edition defaults to local rules and optionally lets users supply their own API key for AI decomposition (see "BYOK multi-provider" below; stored only in the browser localStorage, never uploaded): keyword matching produces a structured draft without calling a model, labeled "local rule-based decomposition (not AI-generated)"; drafts still must pass the simulation gate and a price/spec recheck before purchase.

### BYOK multi-provider (bring your own API key)

After deploying, open "AI hardware pipeline → decomposition → My API Key", pick a provider and paste your key to decompose with your own model (same Skill prompt; part prices still come from the local price book for the BOM estimate, never invented). The key lives only in your browser localStorage and the browser calls the provider API directly — nothing is uploaded to any server; "Clear" deletes it instantly. Unconfigured = local rules by default; AI failures fall back to local rules with the reason shown.

| Provider | base_url (preset, editable) | Default model | Browser direct |
|---|---|---|---|
| Grok (xAI) | `https://api.x.ai/v1` | `grok-4.1-fast` | ✅ direct |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` | ⚠️ usually CORS-blocked, use relay |
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` | ✅ direct |
| Qwen (Alibaba Bailian) | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-plus` | ⚠️ usually CORS-blocked, use relay |
| Zhipu GLM | `https://open.bigmodel.cn/api/paas/v4` | `glm-4-flash` | ⚠️ usually CORS-blocked, use relay |
| Moonshot Kimi | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` | ⚠️ usually CORS-blocked, use relay |
| Custom | any OpenAI-compatible endpoint | your choice | needs CORS, else relay |

For CORS-blocked providers, self-host the relay: run [`scripts/decompose_relay.py`](scripts/decompose_relay.py) with server env `AI_API_KEY` (your key), `AI_BASE_URL` (table above), `AI_MODEL`, then point the page's endpoint field at your relay. The relay is rate-limited; keep the key in a server env file (root 600 recommended) — no keys in repo or front-end. Model names are editable on the page.

## Taobao-verified prices (25 parts)

First 8 checked item-by-item while logged in on Taobao, 2026-12-22 (table below). On 2026-12-27 another 17 parts were backfilled from logged-in Taobao/JD search-page mainstream prices (excl. shipping; battery+TP4056 counted as one combined part), each with Taobao + JD (+ Amazon where available) rows in `offers[]` — see data/parts.json. Range = typical-listing low to median, excluding bait/accessory SKU prices. Spec traps are noted in the data (e.g. ESP32-S3 must be N16R8, XIAO must be the Sense variant).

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

55 projects in total. Category counts (Chinese labels): 语音助手 7；认鸟听鸟 4；视觉相机 8；感知节点 8；可穿戴 2；桌面机器人 4；灵感参考 3；树莓派·视觉相机 3；树莓派·认鸟听鸟 2；树莓派·语音助手 1；树莓派·感知节点 3；树莓派·桌面小工具 3；树莓派·机器人 3；树莓派·灵感参考 1; 画板工具 1 (OpenPE, Apache-2.0, AI-assisted power-electronics PCB design & simulation, native KiCad 10 files, agent proposals with human review); 通信射频 1 (NoModem, AGPL-3.0 copyleft, ESP32-S3 software-radio LTE; transmitting uses licensed spectrum, shielded lab/licence only — indexed here for the receive-only scanner demo); 传感仪器 1 (SonicCam-64, 64-mic FPGA acoustic camera; ⚠️ no LICENSE in repo despite MIT claims in posts — ask the author before copying/commercial use). Full index with links/licenses/difficulty/budgets/parts is on the live page or in `data/projects.json`. Raspberry Pi builds generally exceed ¥100 (Zero 2 W alone is ¥171–297 verified); their value is architecture/ecosystem, with ESP32/Pico as the budget path. ⚠️ Projects marked Noncommercial are for personal/learning use only and must not ship in paid products.

## Idea library (25) + Spark Collider

The full workbench workflow is mirrored here: an interactive Spark Collider (platform × AI capability × scene; matches show existing ideas, new combos get a local draft skeleton — no model calls, nothing saved; AI expansion and one-click simulation live only in the workbench) and all 25 idea cards with scores, status, five-stage progress and BOM details. Data: [`data/ideas.json`](data/ideas.json).

## Five-stage flow & pre-purchase validation (iterx)

Idea first, simulate feasibility, then buy, assemble (even solder) with step-by-step photo guidance, and ship a finished product. This repo prices the parts; iterx validates before buying. **Gate: ideas that have not passed simulation do not enter the purchase list.**

Stages: ① Idea (BOM from this repo) → ② Simulation (iterx project → wiring `check`, virtual parts for catalog-missing modules like INMP441/MAX98357/SSD1306 → `build` → `sim`; validates logic/wiring, **not** audio quality, power draw, or WiFi; Raspberry Pi unsupported) → ③ Purchase against the BOM → ④ Assembly guidance (steps + photos, incl. soldering notes; template in `assemblyTemplate`) → ⑤ Finished product (power-on acceptance + record). Each idea shows a five-stage progress indicator.

**3D/hotspot board viewer**: the Xiaozhi desktop assistant detail embeds a viewer in its simulation stage — drag to rotate, wheel/pinch to zoom, flip to the back, auto-rotate; 9 component hotspots (ESP32-S3/OLED/INMP441/MAX98357A/DHT22/speaker/18650+TP4056/solder joints/USB-C) linked with front/back index, click for specs, wiring pins (GPIO5/6/7/10 etc.) and price-library links; assembly steps light up their hotspots and BOM rows locate components. Real GLB-model reconstruction for illustration, not an official render — wiring diagram/BOM prevail. Interaction form inspired by in-browser hardware-manual viewers (e.g. @NebulaInscribe's ESP32-S31 viewer); independently implemented, no assets/models/copy reused. Data: [`data/board-viewer.json`](data/board-viewer.json).

**Document-based 3D for 66 parts (others photo only)**: every price-library item carries a "3D" button; only the 66 with document-based 3D lazy-load a GLB (`assets/models/`embly, ~7-544KB each, ~58KB average) with rotate/flip/hotspots, while part #600, the ESP-Mosaico (ESP32-S31, ¥425–648), opens the high-detail 3D page Quan made with kaataa3d ([`assets/kaataa-mosaico/`](assets/kaataa-mosaico/): whole unit / core-board front / back, procedural Three.js, not a GLB), and part #601, the M5Stack Stamp-P4X (ESP32-P4, ¥93 module price), opens an IdeaForge procedural showcase page ([`assets/stamp-p4x/`](assets/stamp-p4x/), drag to rotate / exploded layers, not an official render). 52 are rebuilt from official dimensions/reference designs/ready-made 3D (P0 core + core-100 supplement: Pi 5/Camera Module 3/Pico W/Pico 2/Pico 2 W/Uno R4 WiFi/BOX-3/MAX98357/INMP441/SG90 from official/open STEP files, CoreS3 from the official structure STL, XIAO ESP32S3 Sense from Seeed's official KiCad project, PCA9685 from Adafruit's Eagle board, ESP32-S3 as the N16R8 dual-USB-C bare board from photo + published specs, the rest parametric; per-item grade in models.json); 548 use labelled photo-texture + shape-template reconstructions (27 templates: displays, modules, batteries/motors, cables, tools, enclosures, LED strips, wheels, robot arms, ...). Per-item route/source: [`data/models.json`](data/models.json); generators: [`scripts/build_models.py`](scripts/build_models.py) + [`scripts/build_models_all.py`](scripts/build_models_all.py). All are reconstructions, not official renders; dimensions are typical-size estimates.

Status scale: unverified → project created → build passed → simulation passed. Data lives in [`data/sim-validation.json`](data/sim-validation.json) and is shown on the live page and on example-build cards. As of 2026-12-22 the desktop-assistant proof (ESP32-S3+DHT+OLED) passed simulation (OLED showed 25.0C/50%); BirdNETMic, Gizmo nest camera and the LD2410 presence node are unverified.

## Price policy

- **Verified Taobao prices**: logged-in checks, typical low–median range, spec traps noted.
- **Public reference prices**: vendor/third-party prices, always with source and date.
- **TBD** (`priceLow: null`): no trustworthy price found — labeled, not invented.
- Prices change; verify before ordering.
- **BOM closure**: every hardware part mentioned by the 55 external projects and 25 example builds has an entry in the parts database (priced with source, or TBD placeholder); `scripts/build.py` enforces that example BOM part names exist in the database.

**Parametric enclosure generator (assembly sub-step)**: the desktop AI assistant detail embeds an enclosure generator in its assembly stage — bottom shell + lid sized from official ESP32-S3 dimensions (62.74x25.40mm) with USB cutout, OLED window, speaker slots, mic holes, vents and screw posts; wall/gap/height/tolerance parameters recompute size and filament estimates live, exporting print-ready STL/3MF entirely in the browser with rough print checks (not industrial certification). Parametric approach inspired by Claude 3D Builds; independently implemented, no service/code/assets reused. Offline generator [`scripts/enclosure.py`](scripts/enclosure.py), data format [`data/enclosure.json`](data/enclosure.json), samples in [`assets/enclosure/xiaozhi/`](assets/enclosure/xiaozhi/).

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

