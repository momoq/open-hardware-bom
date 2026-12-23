# P0 ready-made 3D: source / licence / grade records (2026-12-23)
# grade taxonomy: official-step | official-kicad-rebuild |
# parametric-rebuild | photo-datasheet-rebuild (ESP32-S3 sample, existing)
META = {
 'xiao-esp32s3-sense': {
   'grade': 'official-kicad-rebuild',
   'board': 'Seeed XIAO ESP32S3 Sense（底板 V1.51 + Sense 扩展板，摄像头 OV3660）',
   'source': ('Seeed 官方 KiCad 工程 XIAO ESP32S3 Sense V1.51（CC BY-SA 4.0，'
              'https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/ ）：'
              '板框/焊盘/丝印/封装位置按官方 PCB 解析重建，器件本体按封装类近似；'
              'Sense 扩展板（摄像头/麦克风/microSD）为参数化补建。摄像头 OV3660'
              '（OV2640 已停产、新批次或 OV5640）。3D 重建演示，非官方渲染。')},
 'raspberry-pi-5': {
   'grade': 'official-step',
   'board': 'Raspberry Pi 5（官方整板 STEP 带丝印版）',
   'source': ('Raspberry Pi 官方整板 3D STEP With Graphics（MIT，'
              'https://pip.raspberrypi.com/categories/892-raspberry-pi-5 ，'
              'RP-010082-CA-1）转 GLB 并抽稀至可分发体积；几何为官方模型，'
              '抽稀后细节以实物为准。3D 重建演示，非官方渲染。')},
 'max98357': {
   'grade': 'official-step',
   'board': 'MAX98357A 功放模块 A 版（紫板+绿色螺丝端子）',
   'source': ('Adafruit 官方 STEP 3006 MAX98357（MIT，'
              'https://github.com/adafruit/Adafruit_CAD_Parts ）转 GLB；'
              '源文件无端子/排针，绿色螺丝端子与 7 针排针按卡片 A 版补建，'
              '板色按卡片克隆版紫色。3D 重建演示，非官方渲染。')},
 'inmp441': {
   'grade': 'official-step',
   'board': 'INMP441 麦克风模块（圆形 Ø14mm 黑板）',
   'source': ('Xem Studio 整模块 STEP（CC BY 4.0，'
              'https://xemstudio.com/objects/inmp441-i2s-microphone-module/ ）'
              '转 GLB 并按卡片上色（黑板/银色麦克风/金色焊盘环），黄色散件排针补建。'
              '3D 重建演示，非官方渲染。')},
 'sg90': {
   'grade': 'official-step',
   'board': 'SG90 9g 微型舵机（蓝色）',
   'source': ('FreeCAD-library SG-90 STEP（CC-BY-3.0，'
              'https://github.com/FreeCAD/FreeCAD-library ，NASJI 镜像 '
              'https://nasji.com/engineering-library/models/freecad-electrical-parts-servos-sg-90-servo-sg90-42f12d34 ）'
              '转 GLB，标签与三线引线按卡片补建。3D 重建演示，非官方渲染。')},
 'pi-zero-2w': {
   'grade': 'parametric-rebuild',
   'board': 'Raspberry Pi Zero 2 W（官方尺寸 65×30mm）',
   'source': ('参数化重建：官方机械尺寸 65×30mm + 卡片实拍布局。GrabCAD 社区 STEP '
              '（https://grabcad.com/library/raspberry-pi-zero-2-w-1 ）授权为私人/'
              '非商用公开，未随 GLB 分发。3D 重建演示，非官方渲染。')},
 'esp32-cam': {
   'grade': 'parametric-rebuild',
   'board': 'Ai-Thinker ESP32-CAM（OV2640）',
   'source': ('参数化重建：Ai-Thinker 规格 40.5×27mm + 卡片实拍（模组/摄像头/'
              'microSD 背槽/2×8 排针）。立创 EDA C277946 3D 权利归立创，未核到'
              '可分发条款，未使用。3D 重建演示，非官方渲染。')},
 'oled-096': {
   'grade': 'parametric-rebuild',
   'board': '0.96寸 OLED 模块（蓝板 4 针 GND/VCC/SCL/SDA）',
   'source': ('参数化重建：卡片版型 27.3×27.8mm、针序 GND/VCC/SCL/SDA。'
              'GrabCAD STP 授权为私人/非商用公开，未随 GLB 分发。'
              '3D 重建演示，非官方渲染。')},
 'battery-18650-tp4056': {
   'grade': 'parametric-rebuild',
   'board': '18650 一体电池座+TP4056（Micro-USB，带保护）',
   'source': ('参数化重建：卡片一体式红板（Micro-USB、带 DW01/FS8205 保护）。'
              'KiCad 官方电池座 STEP 为 PCB 焊接式座、与卡片一体版型不符，未冒充。'
              '3D 重建演示，非官方渲染。')},
 'dht22': {
   'grade': 'parametric-rebuild',
   'board': 'DHT22/AM2302 模块版（白壳+黑小板+3 针）',
   'source': ('参数化重建：传感器本体 15.1×25mm 公开规格 + 卡片模块版布局；'
              '无可靠现成整模块 STEP。3D 重建演示，非官方渲染。')},
 'robot-chassis': {
   'grade': 'parametric-rebuild',
   'board': '2WD 智能小车底盘（亚克力板+TT 电机+65mm 轮）',
   'source': ('参数化重建：卡片 2WD 版型（底盘板/TT 减速电机/万向轮）；'
              '无可靠现成 STEP。3D 重建演示，非官方渲染。')},
}
