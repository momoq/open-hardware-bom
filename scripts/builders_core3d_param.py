#!/usr/bin/env python3
"""Core-100 supplement batch: parametric rebuilds where no
redistributable ready-made file matches the card variant (licence
unconfirmed / GrabCAD private / LCSC terms unverified / vendor STEP
form-factor mismatch), plus PCA9685 rebuilt from the official Adafruit
Eagle board file. Dimensions from official specs / card photo.
Sources/licences/grades: scripts/core3d_meta.py."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from glbkit import Mesh, BASE_MATS, pcb_texture, chip_texture, font
from builders_param import H, mats, header_pins
from PIL import Image, ImageDraw


def board(m, mm, W, L, base, labels=(), holes=(), seed=7, r=2.0, t=1.6):
    top = pcb_texture(W, L, base=base, labels=labels, holes=holes,
                      traces_seed=seed)
    bot = pcb_texture(W, L, base=tuple(max(0, c - 14) for c in base),
                      holes=holes, traces_seed=seed + 1)
    mm['pcb_top'] = {'tex': 0, 'rough': 0.55, 'metal': 0.05}
    mm['pcb_bot'] = {'tex': 1, 'rough': 0.55, 'metal': 0.05}
    mm['pcb_edge'] = {'color': [base[0] / 255, base[1] / 255, base[2] / 255, 1],
                      'rough': 0.6, 'metal': 0}
    m.rounded_prism('pcb_top', 'pcb_bot', 'pcb_edge', W, L, t, r)
    return [top, bot], t / 2


# ------------------------------------------------------------ PCA9685 (Eagle)
def pca9685():
    # Adafruit rev C Eagle: outline 62.23 x 25.4, element coords parsed
    # from the .brd (x -1.905..60.325, y -6.477..18.923); clone card is
    # blue with green terminal + colour header rows.
    W, L = 25.4, 62.23
    m = Mesh(); hot = []; mm = mats()
    def ex(x): return x - 29.21          # eagle x -> final z
    def ey(y): return y - 6.223          # eagle y -> final x
    holes = [(ey(15.748), ex(1.27), 1.4), (ey(-3.302), ex(1.27), 1.4),
             (ey(15.748), ex(57.15), 1.4), (ey(-3.302), ex(57.15), 1.4)]
    labels = [(-8, 24, 'PCA9685', 3.0, 90), (9.5, -24, '16CH PWM', 2.2, 90)]
    tex, ty = board(m, mm, W, L, (16, 62, 140), labels, holes, seed=21)
    # U1 TSSOP28 at eagle (29.21, 6.477) rot270: long axis along eagle x
    mm['chip'] = {'tex': 2, 'rough': 0.45, 'metal': 0.1}
    tex.append(chip_texture(['PCA9685', 'PW']))
    m.box('chip', ey(6.477), ty + 0.55, ex(29.21), 4.4, 1.1, 9.7)
    for i in range(14):
        z = ex(29.21) - 8.45 + i * 1.3
        for sx in (-2.9, 2.9):
            m.box('silver', ey(6.477) + sx, ty + 0.15, z, 1.4, 0.3, 0.5)
    H(hot, 'chip', 'PCA9685 芯片',
      '16 路 12 位 PWM，I2C 控制；器件位置按 Adafruit 官方 Eagle rev C 解析。',
      ey(6.477), 4.5, ex(29.21))
    # green 2P terminal J1 eagle (29.21, 15.113)
    m.box('green_terminal', ey(15.113), ty + 4.4, ex(29.21), 7.6, 8.8, 10.4)
    for dz in (-2.6, 2.6):
        m.cyl('dark', ey(15.113), ty + 8.9, ex(29.21) + dz, 1.5, 0.6, seg=14)
    H(hot, 'terminal', '绿色螺丝端子（舵机电源 V+）',
      '舵机电源独立输入 5–6V，与逻辑电源分开；克隆板同 Adafruit 版型。',
      ey(15.113), 12.5, ex(29.21))
    # servo header rows JP1/2/5/6: 3x4 groups along -x edge, colour rows
    cols = ['yellow', 'red', 'brown_wire']
    for gx in (8.89, 21.59, 36.83, 49.53):
        for i in range(4):
            z = ex(gx) - 3.81 + i * 2.54
            for j, col in enumerate(cols):
                x = ey(-2.54) + (j - 1) * 2.54
                m.box('black_plastic', x, ty + 1.25, z, 2.54, 2.5, 2.54)
                m.box(col, x, ty + 5.2, z, 0.64, 5.4, 0.64)
    H(hot, 'servo', '16 路舵机排针',
      '黄=信号、红=V+、棕=GND，每路 3 针；I2C 地址焊盘 A0–A5 在板端。',
      ey(-2.54), 10, 0)
    # electrolytic cap C2 + MOSFET Q1 + I2C headers JP3/JP4 ends
    m.cyl('dark', ey(14.732), ty + 4.2, ex(9.906), 4.0, 8.4, seg=20)
    m.cyl('silver', ey(14.732), ty + 8.5, ex(9.906), 3.6, 0.3, seg=20)
    m.box('dark', ey(15.178), ty + 1.1, ex(18.555), 6.6, 2.2, 10)
    for gx in (0, 58.42):
        for i in range(6):
            x = ey(6.35) - 6.35 + i * 2.54
            m.box('black_plastic', x, ty + 1.25, ex(gx), 2.54, 2.5, 2.54)
            m.box('gold', x, ty + 5.0, ex(gx), 0.64, 5.0, 0.64)
    H(hot, 'i2c', 'I2C 排针（两端）',
      'GND/OE/SCL/SDA/VCC/V+，可级联多块（地址焊盘改址）。',
      ey(6.35), 9, ex(58.42))
    H(hot, 'back', '背面', '背面为地址焊盘跳线与走线。', 0, -3.5, 0, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ micro:bit V2
def microbit_v2():
    W, L = 42.0, 51.6   # official mechanical 51.6 x 42 x 11.65
    m = Mesh(); hot = []; mm = mats()
    labels = [(0, 19.5, 'micro:bit', 4.2, 0)]
    tex, ty = board(m, mm, W, L, (18, 18, 20), labels, (), seed=31, r=3.0)
    # 5x5 LED matrix
    for r in range(5):
        for c in range(5):
            m.box('led_red', -8 + c * 4, ty + 0.35, -12 + r * 4,
                  1.8, 0.7, 1.8)
    H(hot, 'led', '5×5 LED 矩阵', '25 颗红色 LED，可编程显示图案/文字。',
      0, 4, -4)
    # buttons A/B + logo touch
    for sx, nm in ((-15.5, 'A'), (15.5, 'B')):
        m.cyl('dark', sx, ty + 1.1, -4, 3.4, 2.2, seg=20)
        m.cyl('silver', sx, ty + 2.3, -4, 2.2, 0.4, seg=16)
    m.box('gold', 0, ty + 0.25, 7.5, 7, 0.5, 5)
    H(hot, 'btn', '按键 A/B + 触摸 Logo',
      'V2 新增 Logo 电容触摸与板载扬声器、麦克风。', -15.5, 5, -4)
    # edge connector fingers (bottom edge +z)
    for i in range(25):
        x = -19.2 + i * 1.6
        big = i in (0, 6, 12, 18, 24)
        m.box('gold', x, ty + 0.12, 23.2, 1.1 if big else 0.8, 0.25, 4.6)
    for x in (-19.2, -9.6, 0, 9.6, 19.2):
        m.cyl('hole', x, ty + 0.2, 23.2, 1.5, 0.5, seg=16)
    H(hot, 'edge', '金手指边缘连接器',
      '25 针边缘接口，0/1/2/3V/GND 大孔可鳄鱼夹直连。', 0, 3.5, 23.2)
    # USB + battery connector + nRF52833 (back/top edge)
    m.box('silver', -9, ty + 1.6, -23.5, 7.5, 3.2, 5.5)
    m.box('white', 8, ty + 1.8, -23.8, 6, 3.6, 4)
    mm['chip'] = {'tex': 2, 'rough': 0.45, 'metal': 0.1}
    tex.append(chip_texture(['nRF52833']))
    m.box('chip', 0, -ty - 0.55, -14, 7, 1.1, 7)
    m.box('dark', -11, -ty - 0.5, -6, 3, 1.0, 3)      # IMU
    m.cyl('dark', 11, -ty - 0.9, 4, 4.5, 1.8, seg=20)  # speaker
    H(hot, 'usb', 'USB + 电池座',
      'micro-USB 烧录/供电，JST 电池座；nRF52833 在背面。', -9, 6, -23.5)
    H(hot, 'back', '背面 nRF52833 / 扬声器',
      '背面：主控、六轴 IMU、扬声器与复位键。', 0, -4.5, -8, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ BME280 GY module
def bme280():
    W, L = 11.0, 15.0   # GY-BME280 purple board approx
    m = Mesh(); hot = []; mm = mats()
    labels = [(0, 5.6, 'BME280', 2.2, 0), (0, -5.2, 'VIN GND SCL SDA', 1.3, 0)]
    tex, ty = board(m, mm, W, L, (86, 44, 130), labels,
                    [(-3.8, 5.6, 1.6), (3.8, 5.6, 1.6)], seed=41, r=1.5)
    # sensor can (LGA 2.5x2.5) with vent hole
    m.box('silver', 0, ty + 0.45, 1.8, 2.5, 0.9, 2.5)
    m.cyl('hole', 0, ty + 0.95, 1.8, 0.35, 0.25, seg=10)
    H(hot, 'sensor', 'BME280 传感器',
      '温湿度+气压三合一，I2C/SPI；金属盖小孔为气压/湿度通气孔，勿堵。',
      0, 3.5, 1.8)
    for x in (-3.81, -1.27, 1.27, 3.81):
        m.cyl('gold', x, ty + 0.15, -5.6, 0.85, 0.3, seg=12)
        m.cyl('hole', x, ty + 0.2, -5.6, 0.45, 0.35, seg=10)
    H(hot, 'pins', '4 针焊盘 VIN/GND/SCL/SDA',
      'I2C 地址 0x76/0x77（SDO 拉高低切换）；排针散件未焊（卡片同款）。',
      0, 3, -5.6)
    m.box('passive', -3.4, ty + 0.4, -1.5, 1.6, 0.8, 0.9)
    m.box('passive', 3.4, ty + 0.4, -1.5, 1.6, 0.8, 0.9)
    H(hot, 'back', '背面', '背面为走线。', 0, -3, 0, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ WS2812 strip segment
def ws2812_strip():
    # 60 LED/m, 10mm wide flex strip; model a 170mm segment (10 LEDs)
    W, L = 10.0, 170.0
    m = Mesh(); hot = []; mm = mats()
    labels = [(0, 78, 'WS2812B 5V', 2.4, 90)]
    tex, ty = board(m, mm, W, L, (240, 240, 238), labels, (), seed=43,
                    r=1.0, t=0.6)
    cols = ['led_red', 'led_green', 'led_blue', 'led_amber']
    for i in range(10):
        z = -76.5 + i * 17
        m.box('white', 0, ty + 0.8, z, 5, 1.6, 5)          # 5050 package
        m.cyl(cols[i % 4], 0, ty + 1.65, z, 1.7, 0.25, seg=18)
        for sx in (-3.6, 3.6):                              # cut pads
            m.box('gold', sx, ty + 0.12, z + 8.5, 1.8, 0.25, 2.2)
        m.box('gold', 0, ty + 0.12, z + 8.5, 1.8, 0.25, 2.2)
    H(hot, 'led', 'WS2812B 灯珠（5050）',
      '每颗内置驱动 IC，单线串行控制；本模型为 60 灯/米规格的 17cm 段示意。',
      0, 5, -25)
    H(hot, 'cut', '裁剪焊盘',
      '沿焊盘间虚线可裁剪，5V/GND/DIN 三焊盘；注意信号方向箭头。',
      0, 3.5, 34)
    # lead wires at end
    for j, col in enumerate(['red', 'white', 'black_plastic']):
        x = (j - 1) * 2.6
        pts = [(x, 0.8, 84), (x, 1.2, 92), (x + 3, 1.0, 100)]
        m.tube(col, pts, 0.9, seg=8)
    H(hot, 'wire', '引线 红=5V 白=DIN 黑=GND',
      '整卷 1 米常见规格；大电流需独立 5V 电源并共地。', 0, 4, 92)
    H(hot, 'back', '背面 3M 胶', '背面为 3M 双面胶。', 0, -3, 0, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ HC-SR04
def hc_sr04():
    W, L = 20.0, 45.0   # generic blue board 45x20
    m = Mesh(); hot = []; mm = mats()
    labels = [(0, 17.5, 'HC-SR04', 2.6, 0)]
    tex, ty = board(m, mm, W, L, (16, 62, 140), labels,
                    [(-8, -19.5, 1.6), (8, -19.5, 1.6),
                     (-8, 19.5, 1.6), (8, 19.5, 1.6)], seed=47, r=1.5)
    for sx, nm in ((-6.5, 'T'), (6.5, 'R')):
        m.cyl('silver', sx, ty + 5.5, -8, 8.0, 11, seg=28)
        m.cyl('steel_dark', sx, ty + 10.6, -8, 6.9, 1.0, seg=28)
        m.cyl('hole', sx, ty + 11.0, -8, 5.6, 0.6, seg=24)
    H(hot, 'trans', '超声波探头 T/R',
      '40kHz 发射/接收探头，量程约 2cm–4m；Soldered easyC 版为转接板无探头、版型不符未用。',
      -6.5, 15, -8)
    mm['chip'] = {'tex': 2, 'rough': 0.45, 'metal': 0.1}
    tex.append(chip_texture(['EM78P153']))
    m.box('chip', 0, ty + 0.8, 6, 6, 1.6, 9)
    m.cyl('silver', -6, ty + 2.2, 13, 2.6, 4.4, seg=16)   # crystal can
    header_pins(m, [-3.81, -1.27, 1.27, 3.81], 19.8, y_top=ty)
    H(hot, 'pins', '4 针 VCC/Trig/Echo/GND',
      '5V 供电，Trig 触发、Echo 回波脉宽测距；Echo 5V 电平接 3.3V MCU 需分压。',
      0, 10, 19.8)
    H(hot, 'back', '背面', '背面为探头焊点与走线。', 0, -3.5, -4, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ soil moisture v1.2
def soil_moisture():
    W, L = 23.0, 98.0   # capacitive v1.2 black probe
    m = Mesh(); hot = []; mm = mats()
    labels = [(0, 30, 'Capacitive Soil', 2.6, 90),
              (0, 12, 'Moisture Sensor v1.2', 2.2, 90)]
    tex, ty = board(m, mm, W, L, (22, 22, 24), labels, (), seed=53, r=2.0)
    # probe tip taper visual: dark wedge plates over lower end
    for s in (1, -1):
        m.box('black_plastic', s * 8.2, 0, -44, 7, 1.7, 10)
    # sensing area hatch (copper pour under solder mask hint)
    m.box('pcb_edge', 0, ty + 0.06, -22, 17, 0.12, 34)
    H(hot, 'probe', '电容感应探针',
      '电容式测土壤湿度，不直接接触电极、耐腐蚀；插入深度至标线。Soldered 版为绿色 easyC 版型不符未用。',
      0, 4, -26)
    mm['chip'] = {'tex': 2, 'rough': 0.45, 'metal': 0.1}
    tex.append(chip_texture(['NE555']))
    m.box('chip', 0, ty + 0.8, 34, 6, 1.6, 8)
    m.box('passive', -6.5, ty + 0.5, 40, 2, 1.0, 1.2)
    m.box('led_red', 6.5, ty + 0.5, 40, 1.8, 1.0, 1.2)
    # 3P JST at top + cable
    m.box('white', 0, ty + 2.0, 45.5, 8, 4.0, 5)
    for j, col in enumerate(['red', 'black_plastic', 'yellow']):
        x = (j - 1) * 2.4
        m.tube(col, [(x, 2.2, 48), (x, 2.6, 56), (x + 4, 2.0, 64)],
               0.85, seg=8)
    H(hot, 'iface', '3P 接口 VCC/GND/AOUT',
      '模拟量输出 AOUT，3.3–5.5V；干/湿标定后换算含水率。', 0, 7, 45.5)
    H(hot, 'back', '背面', '背面为感应铜箔区。', 0, -3.5, -20, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ relay module 1ch
def relay_module():
    W, L = 26.0, 50.0   # generic opto-isolated 1ch
    m = Mesh(); hot = []; mm = mats()
    labels = [(-9.5, 0, '1CH Relay', 2.2, 90)]
    tex, ty = board(m, mm, W, L, (16, 62, 140), labels,
                    [(-10.5, -22, 1.7), (10.5, -22, 1.7),
                     (-10.5, 22, 1.7), (10.5, 22, 1.7)], seed=59, r=2.0)
    # blue relay body
    mm['relay_blue'] = {'color': [0.05, 0.25, 0.85, 1], 'rough': 0.35,
                        'metal': 0}
    m.box('relay_blue', 0, ty + 7.8, -2, 15.5, 15.6, 19)
    m.box('white', 0, ty + 15.7, -2, 13, 0.25, 16)
    H(hot, 'relay', '继电器 SRD-05VDC',
      '5V 线圈，触点 10A/250VAC；Soldered 版为单端子绿色板、与卡片双蓝端子版型不符未用。',
      0, 19, -2)
    # blue screw terminals both ends (3P load side, 2P? card: 3+3)
    for ez, n in ((-20.5, 3), (20.5, 3)):
        m.box('blue_plastic', 0, ty + 4.6, ez, 15.2, 9.2, 7.6)
        for i in range(n):
            x = (i - 1) * 5.08
            m.cyl('dark', x, ty + 9.3, ez, 1.7, 0.6, seg=14)
            m.cyl('silver', x, ty + 9.1, ez, 1.2, 0.5, seg=12)
    H(hot, 'load', '负载端子 COM/NO/NC',
      '常开/常闭触点接负载；强电接线注意绝缘与线径。', 0, 13, -20.5)
    H(hot, 'ctrl', '控制端子 VCC/GND/IN',
      '光耦隔离输入，低电平触发（跳线可选高低电平版以实物为准）。',
      0, 13, 20.5)
    m.box('dark', -8.5, ty + 1.8, 12, 4.4, 3.6, 6)      # optocoupler
    m.box('led_red', 8.5, ty + 0.6, 12, 1.8, 1.2, 1.2)
    m.box('yellow', 8.5, ty + 1.4, 4, 5, 2.8, 2.6)       # jumper cap
    H(hot, 'back', '背面', '背面为触点走线（强电区）。', 0, -3.5, -6, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ TB6612 (red)
def tb6612():
    W, L = 20.3, 25.4   # SparkFun-form breakout 0.8x1.0in
    m = Mesh(); hot = []; mm = mats()
    labels = [(0, 10.2, 'TB6612FNG', 2.2, 0)]
    tex, ty = board(m, mm, W, L, (178, 24, 28), labels, (), seed=61, r=1.5)
    mm['chip'] = {'tex': 2, 'rough': 0.45, 'metal': 0.1}
    tex.append(chip_texture(['TB6612FNG']))
    m.box('chip', 0, ty + 0.55, 0, 5.2, 1.1, 8.1)
    for i in range(12):
        z = -7.15 + i * 1.3
        for sx in (-3.4, 3.4):
            m.box('silver', sx, ty + 0.15, z, 1.6, 0.3, 0.55)
    H(hot, 'chip', 'TB6612FNG 芯片',
      '双路 H 桥，1.2A 连续/3.2A 峰值，VM 4.5–13.5V；Pololu STEP 授权未确认未随模型分发。',
      0, 4.5, 0)
    for sx in (-7.62, 7.62):
        xs = [sx]
        for i in range(8):
            z = -8.89 + i * 2.54
            m.cyl('gold', sx, ty + 0.15, z, 0.85, 0.3, seg=12)
            m.cyl('hole', sx, ty + 0.2, z, 0.45, 0.35, seg=10)
    H(hot, 'pins', '两侧排针孔',
      'PWMA/AIN1/AIN2/STBY/BIN1/BIN2/PWMB 与 AO1/AO2/BO1/BO2 电机输出；排针散件。',
      -7.62, 3.5, 0)
    m.box('cap_tan', 0, ty + 0.9, -10.5, 3.2, 1.8, 1.8)
    m.box('cap_tan', 0, ty + 0.9, 10.5, 3.2, 1.8, 1.8)
    H(hot, 'back', '背面', '背面为走线。', 0, -3, 0, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ DRV8833 (black)
def drv8833():
    W, L = 15.2, 20.3   # Pololu-form carrier 0.6x0.8in
    m = Mesh(); hot = []; mm = mats()
    labels = [(0, 8.2, 'DRV8833', 2.0, 0)]
    tex, ty = board(m, mm, W, L, (20, 20, 22), labels, (), seed=67, r=1.5)
    mm['chip'] = {'tex': 2, 'rough': 0.45, 'metal': 0.1}
    tex.append(chip_texture(['DRV8833']))
    m.box('chip', 0, ty + 0.55, 0, 4.2, 1.1, 6.5)
    for i in range(8):
        z = -4.55 + i * 1.3
        for sx in (-2.9, 2.9):
            m.box('silver', sx, ty + 0.15, z, 1.4, 0.3, 0.55)
    H(hot, 'chip', 'DRV8833 芯片',
      '双路 H 桥，1.5A/路，VM 2.7–10.8V，适合低压小电机；Pololu STEP 授权未确认未随模型分发。',
      0, 4.5, 0)
    for sx in (-5.08, 5.08):
        for i in range(6):
            z = -6.35 + i * 2.54
            m.cyl('gold', sx, ty + 0.15, z, 0.85, 0.3, seg=12)
            m.cyl('hole', sx, ty + 0.2, z, 0.45, 0.35, seg=10)
    H(hot, 'pins', '两侧排针孔',
      'AIN1/AIN2/BIN1/BIN2 控制与 AOUT/BOUT 电机输出，nSLEEP/FAULT 引脚。',
      -5.08, 3.5, 0)
    m.box('cap_tan', 0, ty + 0.9, -8.6, 3.2, 1.8, 1.8)
    H(hot, 'back', '背面', '背面为走线。', 0, -3, 0, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ LD2410
def ld2410():
    W, L = 15.0, 44.0   # LD2410 module approx 44x15 (card long blue)
    m = Mesh(); hot = []; mm = mats()
    labels = [(0, -16, 'HLK-LD2410', 2.2, 90)]
    tex, ty = board(m, mm, W, L, (16, 52, 120), labels, (), seed=71, r=1.5)
    # antenna area (top end): gold patch + keepout
    m.box('gold', 0, ty + 0.15, 15, 11, 0.3, 11)
    m.box('pcb_edge', 0, ty + 0.32, 15, 8, 0.15, 8)
    H(hot, 'ant', '24GHz 雷达天线区',
      '毫米波人体存在感应，静止/运动目标距离门可调；天线前方勿遮挡金属。立创 3D 授权未确认未用。',
      0, 4, 15)
    mm['chip'] = {'tex': 2, 'rough': 0.45, 'metal': 0.1}
    tex.append(chip_texture(['LD2410']))
    m.box('chip', 0, ty + 0.7, 2, 6, 1.4, 6)
    m.box('silver', 0, ty + 0.6, -6, 5, 1.2, 3.2)   # crystal/shield hint
    header_pins(m, [-3.81, -1.27, 1.27, 3.81, 6.35], -19.5, y_top=ty)
    H(hot, 'pins', '5 针 VCC/GND/TX/RX/OUT',
      '5V 供电，UART 配置 + OUT 高低电平输出存在状态。', 0, 9, -19.5)
    H(hot, 'back', '背面', '背面为走线与屏蔽。', 0, -3.5, 4, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ SU-03T
def su_03t():
    W, L = 21.0, 29.0   # SU-03T module approx
    m = Mesh(); hot = []; mm = mats()
    labels = [(0, 12.2, 'SU-03T', 2.4, 0)]
    tex, ty = board(m, mm, W, L, (14, 96, 52), labels, (), seed=73, r=1.5)
    mm['chip'] = {'tex': 2, 'rough': 0.45, 'metal': 0.1}
    tex.append(chip_texture(['SU-03T', 'AI VOICE']))
    m.box('chip', 1.5, ty + 0.8, 3, 9, 1.6, 11)
    m.box('dark', -6.5, ty + 0.7, 6, 4.5, 1.4, 6)     # flash
    m.cyl('silver', -6.5, ty + 1.6, -3, 2.2, 3.2, seg=16)  # mic can hint
    m.cyl('hole', -6.5, ty + 3.25, -3, 0.5, 0.2, seg=10)
    H(hot, 'soc', 'SU-03T 离线语音 SoC',
      '离线语音识别，免联网，串口输出识别结果；立创 3D 授权未确认未用。',
      1.5, 5, 3)
    H(hot, 'mic', '麦克风',
      '板载麦克风拾音；外接喇叭可播报回复。', -6.5, 6, -3)
    for sx in (-8.89, 8.89):
        for i in range(8):
            z = -8.89 + i * 2.54
            m.cyl('gold', sx, ty + 0.15, z, 0.85, 0.3, seg=12)
            m.cyl('hole', sx, ty + 0.2, z, 0.45, 0.35, seg=10)
    H(hot, 'pins', '两侧排针孔',
      'VCC/GND/TX/RX 与 IO 口，针序以丝印为准。', -8.89, 3.5, 0)
    H(hot, 'back', '背面', '背面为走线。', 0, -3.5, 0, 'back')
    return m, mm, tex, hot, [W, L]


# ------------------------------------------------------------ servos / TT motor
def _servo(body_w, body_l, body_h, ear_z, shaft_r, label_lines, hot_desc):
    m = Mesh(); hot = []; mm = mats()
    # body along z, shaft up +y at +z end (SG90 house orientation)
    m.box('dark', 0, body_h / 2, 0, body_w, body_h, body_l)
    m.box('black_plastic', 0, body_h + 1.2, body_l / 2 - shaft_r - 2.5,
          body_w * 0.92, 2.4, shaft_r * 2 + 5)
    # mounting ears
    for sx in (-1, 1):
        m.box('dark', sx * (body_w / 2 + 2.2), ear_z, 0, 4.4, 2.2, body_l * 0.8)
        for dz in (-body_l * 0.28, body_l * 0.28):
            m.cyl('hole', sx * (body_w / 2 + 2.2), ear_z + 1.15, dz,
                  1.1, 0.3, seg=12)
    # output shaft + horn screw
    sz = body_l / 2 - shaft_r - 2.5
    m.cyl('white', 0, body_h + 4.2, sz, shaft_r, 3.6, seg=20)
    m.cyl('silver', 0, body_h + 6.1, sz, 1.1, 0.5, seg=12)
    # label both broad faces
    lab = Image.new('RGB', (384, 320), (24, 20, 32))
    d = ImageDraw.Draw(lab)
    d.rectangle([10, 10, 373, 309], outline=(190, 160, 220), width=5)
    for i, s in enumerate(label_lines):
        d.text((192, 110 + i * 90), s, fill=(230, 220, 245),
               font=font(58), anchor='mm')
    mm['label'] = {'tex': 0, 'rough': 0.5, 'metal': 0}
    for s in (1, -1):
        x = s * (body_w / 2 + 0.06)
        z0, z1 = -body_l * 0.32, body_l * 0.32
        y0, y1 = body_h * 0.22, body_h * 0.78
        corners = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)] \
            if s > 0 else [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)]
        m.quad('label', corners, (s, 0, 0), [(0, 1), (1, 1), (1, 0), (0, 0)])
    # 3-wire cable from bottom -z
    for i, col in enumerate(['orange', 'red', 'brown_wire']):
        off = (i - 1) * 1.7
        pts = [(off, 3.5, -body_l / 2), (off, 1.4, -body_l / 2 - 6),
               (off + 3, 1.0, -body_l / 2 - 13),
               (off + 9, 1.2, -body_l / 2 - 17)]
        m.tube(col, pts, 0.85, seg=8)
    m.box('black_plastic', 11, 1.6, -body_l / 2 - 17, 7.8, 3.2, 2.6)
    H(hot, 'horn', '输出轴（花键）', '配舵盘/舵臂（散件），中位 1500μs。',
      0, body_h + 8.5, sz)
    H(hot, 'body', label_lines[0] + ' 本体', hot_desc,
      body_w / 2 + 3, body_h * 0.6, 0)
    H(hot, 'cable', '三线引线', '橙=信号、红=电源、棕=地，JR/Futaba 插头。',
      9, 5, -body_l / 2 - 15)
    return m, mm, [lab], hot, [body_w, body_l]


def mg90s():
    return _servo(12.0, 22.8, 22.5, 17.5, 2.6, ['MG90S', 'Metal Gear'],
                  '金属齿轮微型舵机，4.8–6V，扭矩约 2.2kg·cm@6V；GrabCAD 模型仅私人使用未分发。')


def mg996r():
    return _servo(19.7, 40.7, 37.0, 29.0, 3.4, ['MG996R', 'Metal Gear'],
                  '金属齿轮标准舵机，4.8–7.2V，扭矩约 11kg·cm@6V，堵转电流大需独立供电；GrabCAD 模型仅私人使用未分发。')


def tt_motor():
    m = Mesh(); hot = []; mm = mats()
    # TT gearbox: yellow plastic box + motor can + D shaft, axis along z
    mm['tt_yellow'] = {'color': [0.98, 0.76, 0.10, 1], 'rough': 0.45,
                       'metal': 0}
    m.box('tt_yellow', 0, 11, 6, 22, 22, 26)                 # gearbox
    m.cyl('tt_yellow', 0, 11, 20.5, 8.5, 4, seg=24, axis='z')
    m.cyl('silver', 0, 11, 24.5, 2.7, 9, seg=16, axis='z')   # D shaft
    m.box('tt_yellow', 0, 11, 28.6, 5.4, 5.4, 1.2)
    H(hot, 'shaft', '输出轴（D 轴）',
      '双轴版两侧出轴，配 65mm 车轮；减速比常见 1:48，3–6V 约 200rpm。',
      0, 17, 24)
    # motor can behind gearbox
    m.cyl('silver', 0, 11, -13, 10.5, 18, seg=28, axis='z')
    m.cyl('steel_dark', 0, 11, -23.5, 8, 3, seg=24, axis='z')
    for sx in (-4.5, 4.5):
        m.box('gold', sx, 11, -26.5, 3.4, 0.7, 4.5)          # terminals
    H(hot, 'motor', '直流电机',
      'TT 马达本体，焊线端子在尾部；卡片图为 N20 齿轮电机，模型按 TT 规格重建。',
      0, 24, -13)
    # mounting holes on gearbox sides
    for sx in (-11.1, 11.1):
        for dz in (-2, 12):
            m.cyl('hole', sx, 11, dz, 1.6, 0.4, seg=12, axis='x')
    H(hot, 'mount', '安装孔', '侧面安装孔固定到底盘亚克力板。', 11.5, 11, 5)
    H(hot, 'back', '尾部端子', '正负极端子，交换极性反转。', 0, 11, -29, 'back')
    return m, mm, [], hot, [22.0, 55.0]


BUILDERS = {
    'pca9685-servo-driver': pca9685,
    'microbit-v2': microbit_v2,
    'bme280-sensor': bme280,
    'ws2812-strip': ws2812_strip,
    'hc-sr04': hc_sr04,
    'soil-moisture': soil_moisture,
    'relay-module': relay_module,
    'tb6612-motor-driver': tb6612,
    'drv8833-motor-driver': drv8833,
    'ld2410': ld2410,
    'su-03t': su_03t,
    'mg90s': mg90s,
    'mg996r-servo': mg996r,
    'tt-geared-motor': tt_motor,
}
