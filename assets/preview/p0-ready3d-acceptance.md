# P0 核心件现成 3D 上架验收（2026-12-23）

11 件替换模板+照片贴图示意模型；ESP32-S3 样板（photo-datasheet-rebuild）此前已完成、本批未动。
全部标注「3D 重建演示，非官方渲染」；热点按新模型坐标校准；600 个模型入口数不变（599 器件+小智整机），路线计数 ref 37 / photo 563。
验收图：assets/preview/p0-<slug>-compare.png（实拍/正/45°/背并排，model-viewer 真渲染）。

| slug | grade | 板型 | bytes | 热点 | sha256(前16) |
|---|---|---|---|---|---|
| xiao-esp32s3-sense | official-kicad-rebuild | Seeed XIAO ESP32S3 Sense（底板 V1.51 + Sense 扩展板，摄像头 OV3660） | 242720 | 9 | 7f56196b3e31197e |
| raspberry-pi-5 | official-step | Raspberry Pi 5（官方整板 STEP 带丝印版） | 3999300 | 5 | 09bbd9e90aa53b6c |
| max98357 | official-step | MAX98357A 功放模块 A 版（紫板+绿色螺丝端子） | 214440 | 4 | bf6ce69b5e46d030 |
| inmp441 | official-step | INMP441 麦克风模块（圆形 Ø14mm 黑板） | 68884 | 3 | 597f2c4a3dca5805 |
| sg90 | official-step | SG90 9g 微型舵机（蓝色） | 178724 | 3 | 071960ef968d13b8 |
| pi-zero-2w | parametric-rebuild | Raspberry Pi Zero 2 W（官方尺寸 65×30mm） | 177732 | 8 | 8257f172ca64c8ac |
| esp32-cam | parametric-rebuild | Ai-Thinker ESP32-CAM（OV2640） | 107380 | 6 | 71ec0478caf3ee1c |
| oled-096 | parametric-rebuild | 0.96寸 OLED 模块（蓝板 4 针 GND/VCC/SCL/SDA） | 83568 | 3 | a586cc33e3f8d613 |
| battery-18650-tp4056 | parametric-rebuild | 18650 一体电池座+TP4056（Micro-USB，带保护） | 70632 | 5 | 3f94eb842113aa3c |
| dht22 | parametric-rebuild | DHT22/AM2302 模块版（白壳+黑小板+3 针） | 56872 | 4 | 11aa8419cc6d3e62 |
| robot-chassis | parametric-rebuild | 2WD 智能小车底盘（亚克力板+TT 电机+65mm 轮） | 186112 | 5 | 74d2b87336efe950 |

## 来源/授权

- **xiao-esp32s3-sense**：Seeed 官方 KiCad 工程 XIAO ESP32S3 Sense V1.51（CC BY-SA 4.0，https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/ ）：板框/焊盘/丝印/封装位置按官方 PCB 解析重建，器件本体按封装类近似；Sense 扩展板（摄像头/麦克风/microSD）为参数化补建。摄像头 OV3660（OV2640 已停产、新批次或 OV5640）。3D 重建演示，非官方渲染。
- **raspberry-pi-5**：Raspberry Pi 官方整板 3D STEP With Graphics（MIT，https://pip.raspberrypi.com/categories/892-raspberry-pi-5 ，RP-010082-CA-1）转 GLB 并抽稀至可分发体积；几何为官方模型，抽稀后细节以实物为准。3D 重建演示，非官方渲染。
- **max98357**：Adafruit 官方 STEP 3006 MAX98357（MIT，https://github.com/adafruit/Adafruit_CAD_Parts ）转 GLB；源文件无端子/排针，绿色螺丝端子与 7 针排针按卡片 A 版补建，板色按卡片克隆版紫色。3D 重建演示，非官方渲染。
- **inmp441**：Xem Studio 整模块 STEP（CC BY 4.0，https://xemstudio.com/objects/inmp441-i2s-microphone-module/ ）转 GLB 并按卡片上色（黑板/银色麦克风/金色焊盘环），黄色散件排针补建。3D 重建演示，非官方渲染。
- **sg90**：FreeCAD-library SG-90 STEP（CC-BY-3.0，https://github.com/FreeCAD/FreeCAD-library ，NASJI 镜像 https://nasji.com/engineering-library/models/freecad-electrical-parts-servos-sg-90-servo-sg90-42f12d34 ）转 GLB，标签与三线引线按卡片补建。3D 重建演示，非官方渲染。
- **pi-zero-2w**：参数化重建：官方机械尺寸 65×30mm + 卡片实拍布局。GrabCAD 社区 STEP （https://grabcad.com/library/raspberry-pi-zero-2-w-1 ）授权为私人/非商用公开，未随 GLB 分发。3D 重建演示，非官方渲染。
- **esp32-cam**：参数化重建：Ai-Thinker 规格 40.5×27mm + 卡片实拍（模组/摄像头/microSD 背槽/2×8 排针）。立创 EDA C277946 3D 权利归立创，未核到可分发条款，未使用。3D 重建演示，非官方渲染。
- **oled-096**：参数化重建：卡片版型 27.3×27.8mm、针序 GND/VCC/SCL/SDA。GrabCAD STP 授权为私人/非商用公开，未随 GLB 分发。3D 重建演示，非官方渲染。
- **battery-18650-tp4056**：参数化重建：卡片一体式红板（Micro-USB、带 DW01/FS8205 保护）。KiCad 官方电池座 STEP 为 PCB 焊接式座、与卡片一体版型不符，未冒充。3D 重建演示，非官方渲染。
- **dht22**：参数化重建：传感器本体 15.1×25mm 公开规格 + 卡片模块版布局；无可靠现成整模块 STEP。3D 重建演示，非官方渲染。
- **robot-chassis**：参数化重建：卡片 2WD 版型（底盘板/TT 减速电机/万向轮）；无可靠现成 STEP。3D 重建演示，非官方渲染。

## 授权卡点（未硬上）

- GrabCAD（Pi Zero 2 W 社区 STEP、OLED STP）：帮助页明示模型 generally for private use，商用需作者明确许可；本站/开源仓再分发不干净，改参数化重建。
- 立创 EDA C277946（ESP32-CAM）：权利归立创，未核到可分发条款，改参数化重建。
- MakerWorld ESP32-S3 社区 STEP：授权未确认，未使用（样板为照片+公开规格重建）。
- 18650 电池座 KiCad 官方 STEP 为 PCB 焊接式座，与卡片一体式座+TP4056 版型不符，未冒充，参数化重建。

## 构建

- scripts/build_p0_ready3d.py（+ builders_param.py / builders_step.py / build_xiao.py / p0_meta.py / glbkit.py）
- STEP→GLB 转换（cascadio/OCCT）在仓库外准备（P0_RAW_DIR）；XIAO 官方 KiCad PCB 存 assets/source/xiao-esp32s3-sense/ 可复现。
- Pi 5 官方 STEP 142MB/1.47M 面，过滤 <2mm 微几何+大件抽稀至 85,872 面/约 4.0MB；工作台 modelGlb 上限同步 2MB→5MB。
- xiaozhi-assembly 仍为旧拼装件，未用本批新零件重拼。
