# Core-100 supplement batch: source / licence / grade records (2026-12-24)
# grade taxonomy: official-step | official-shell-cad |
# official-cad-rebuild | official-kicad-rebuild | parametric-rebuild |
# photo-datasheet-rebuild. Checked-but-not-used files are recorded in
# the source text so the licence trail stays auditable.
META = {
 'm5stack-cores3': {
   'grade': 'official-shell-cad',
   'board': 'M5Stack CoreS3（官方结构 STL 上下壳 + 补建屏面）',
   'source': ('M5Stack 官方结构文件 CoreS3.stl（M5_Hardware 仓库 MIT，'
              'https://github.com/m5stack/M5_Hardware/tree/master/Products/K128_CoreS3/Structures ）'
              '取装配位上下壳转 GLB 并抽稀；2寸屏面/摄像头区按卡片补建。'
              '3D 重建演示，非官方渲染。')},
 'pi-camera-3': {
   'grade': 'official-step',
   'board': 'Raspberry Pi Camera Module 3 标准版（IMX708）',
   'source': ('Raspberry Pi 官方 STEP（Camera_module_3_std_model_simple，'
              'https://pip.raspberrypi.com/categories/1207-design-files ）转 GLB 并抽稀，'
              '丝印层未随模型分发、板色按实物上色。3D 重建演示，非官方渲染。')},
 'raspberry-pi-pico-w': {
   'grade': 'official-step',
   'board': 'Raspberry Pi Pico W（RP2040 + CYW43439）',
   'source': ('Raspberry Pi 官方 STEP（RP-008318，设计文件开放无限制，'
              'https://pip.raspberrypi.com/categories/686-raspberry-pi-pico-w ）转 GLB 并抽稀。'
              '3D 重建演示，非官方渲染。')},
 'raspberry-pi-pico-2': {
   'grade': 'official-step',
   'board': 'Raspberry Pi Pico 2（RP2350，无无线）',
   'source': ('Raspberry Pi 官方 STEP（RP-009061，MIT，'
              'https://pip.raspberrypi.com/documents/RP-009061-CA ）转 GLB 并抽稀。'
              '3D 重建演示，非官方渲染。')},
 'raspberry-pi-pico-2w': {
   'grade': 'official-step',
   'board': 'Raspberry Pi Pico 2 W（RP2350 + CYW43439）',
   'source': ('官方 STEP 为 Pico 2 同板型文件（RP-009061，MIT，'
              'https://pip.raspberrypi.com/documents/RP-009061-CA ），缺天线凸起；'
              'Wi-Fi 屏蔽罩按卡片实拍补建、位置近似。3D 重建演示，非官方渲染。')},
 'arduino-uno-r4': {
   'grade': 'official-step',
   'board': 'Arduino Uno R4 WiFi（RA4M1 + ESP32-S3）',
   'source': ('Arduino 官方 STEP（ABX00087，'
              'https://docs.arduino.cc/hardware/uno-r4-wifi/ ）转 GLB 并抽稀。'
              '3D 重建演示，非官方渲染。')},
 'esp32-s3-box-3': {
   'grade': 'official-step',
   'board': 'ESP32-S3-BOX-3 主机 + DOCK 底座（官方外壳 STEP）',
   'source': ('乐鑫官方外壳 STEP（esp-box 仓库 Apache-2.0，'
              'https://github.com/espressif/esp-box/tree/master/hardware/esp32_s3_box_3_shell ）'
              '上下壳 + DOCK 转 GLB 并抽稀；2.4寸屏面与主页键按卡片补建。'
              '3D 重建演示，非官方渲染。')},
 'microbit-v2': {
   'grade': 'parametric-rebuild',
   'board': 'micro:bit V2（官方机械尺寸 51.6×42mm）',
   'source': ('参数化重建：官方机械尺寸 + 卡片实拍布局（5×5 LED/按键/金手指）。'
              '官方参考设计仓库（Solderpad SHL-0.51）的 V2 KiCad 为占位空文件、'
              '无可分发整板 STEP，未冒充。3D 重建演示，非官方渲染。')},
 'pca9685-servo-driver': {
   'grade': 'official-cad-rebuild',
   'board': 'PCA9685 16 路舵机驱动板（Adafruit 版型，蓝色克隆版）',
   'source': ('Adafruit 官方 Eagle 板文件 rev C（CC BY-SA，'
              'https://github.com/adafruit/Adafruit-16-Channel-PWM-Servo-Driver-PCB ）'
              '解析板框 62.23×25.4mm 与器件位置重建，板色/端子按卡片克隆版。'
              '3D 重建演示，非官方渲染。')},
 'bme280-sensor': {
   'grade': 'parametric-rebuild',
   'board': 'BME280 模块 GY 版（紫板 4 针）',
   'source': ('参数化重建：GY-BME280 紫板版型 + BME280 LGA-8 封装尺寸 2.5×2.5mm'
              '（KiCad 官方库同封装）。3D 重建演示，非官方渲染。')},
 'ws2812-strip': {
   'grade': 'parametric-rebuild',
   'board': 'WS2812B 灯带 60 灯/米（17cm 段示意）',
   'source': ('参数化重建：WS2812B 5050 封装（KiCad 官方封装尺寸）阵列于 10mm 柔性板，'
              '整卷 1 米取一段示意。3D 重建演示，非官方渲染。')},
 'hc-sr04': {
   'grade': 'parametric-rebuild',
   'board': 'HC-SR04 通用蓝板（45×20mm）',
   'source': ('参数化重建：通用版规格 45×20mm + 卡片实拍。Soldered 官方 STEP'
              '（TAPR OHL）为 easyC 转接板、无探头，版型与卡片不符，未使用。'
              '3D 重建演示，非官方渲染。')},
 'soil-moisture': {
   'grade': 'parametric-rebuild',
   'board': '电容式土壤湿度传感器 v1.2（黑板探针）',
   'source': ('参数化重建：v1.2 黑板版型 + 卡片实拍。Soldered 官方 STEP'
              '（TAPR OHL）为绿色 easyC 版，版型与卡片不符，未使用。'
              '3D 重建演示，非官方渲染。')},
 'relay-module': {
   'grade': 'parametric-rebuild',
   'board': '单路光耦隔离继电器模块（双蓝端子通用版）',
   'source': ('参数化重建：通用版版型 + 卡片实拍。Soldered 官方 STEP'
              '（TAPR OHL）为单端子绿色板，版型与卡片不符，未使用。'
              '3D 重建演示，非官方渲染。')},
 'tb6612-motor-driver': {
   'grade': 'parametric-rebuild',
   'board': 'TB6612FNG 驱动板（红板 SparkFun 版型）',
   'source': ('参数化重建：红板版型 25.4×20.3mm + 卡片实拍。Pololu 官方 STEP '
              '授权未确认，未随 GLB 分发。3D 重建演示，非官方渲染。')},
 'drv8833-motor-driver': {
   'grade': 'parametric-rebuild',
   'board': 'DRV8833 驱动模块（黑板 Pololu 版型）',
   'source': ('参数化重建：黑板版型 20.3×15.2mm + 卡片实拍。Pololu 官方 STEP '
              '授权未确认，未随 GLB 分发。3D 重建演示，非官方渲染。')},
 'ld2410': {
   'grade': 'parametric-rebuild',
   'board': 'HLK-LD2410 毫米波雷达模块（蓝板长条）',
   'source': ('参数化重建：模块版型 + 卡片实拍。立创 C5183133 声称有 3D，'
              '分发条款未核实，未使用。3D 重建演示，非官方渲染。')},
 'su-03t': {
   'grade': 'parametric-rebuild',
   'board': 'SU-03T 离线语音模块（绿板）',
   'source': ('参数化重建：模块版型 + 卡片实拍。立创 C879203 声称有 3D，'
              '分发条款未核实，未使用。3D 重建演示，非官方渲染。')},
 'mg90s': {
   'grade': 'parametric-rebuild',
   'board': 'MG90S 金属齿微型舵机',
   'source': ('参数化重建：公开规格 22.8×12×22.5mm + 卡片实拍。GrabCAD STEP '
              '默认仅私人使用，未随 GLB 分发。3D 重建演示，非官方渲染。')},
 'mg996r-servo': {
   'grade': 'parametric-rebuild',
   'board': 'MG996R 金属齿标准舵机',
   'source': ('参数化重建：公开规格 40.7×19.7×42.9mm + 卡片实拍。GrabCAD STEP '
              '默认仅私人使用，未随 GLB 分发。3D 重建演示，非官方渲染。')},
 'tt-geared-motor': {
   'grade': 'parametric-rebuild',
   'board': 'TT 直流减速电机（黄齿轮箱双轴）',
   'source': ('参数化重建：TT 马达公开规格 + 小车底盘同款版型；无授权干净的现成 STEP。'
              '卡片图为 N20 齿轮电机，模型按 TT 规格。3D 重建演示，非官方渲染。')},
}
