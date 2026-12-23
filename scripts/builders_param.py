#!/usr/bin/env python3
"""Parametric rebuilds for P0 parts without a redistributable ready-made
3D file (GrabCAD/LCSC licence-blocked or no reliable STEP). Dimensions
from official mechanical specs / card photo; labelled honestly in
models.json (grade=parametric-rebuild). Returns (mesh, mats, textures,
hotspots, dimsMm)."""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbkit import Mesh, BASE_MATS, pcb_texture, chip_texture, font
from PIL import Image, ImageDraw

def H(hot, id_, name, desc, x, y, z, side='front'):
    hot.append({'id': id_, 'no': len(hot) + 1, 'side': side, 'name': name,
                'desc': desc, 'posMm': [round(x, 1), round(y, 1), round(z, 1)]})

def mats(*extra):
    m = dict(BASE_MATS)
    for e in extra:
        m.update(e)
    return m

def header_pins(m, xs, z, y_top=0.8, plastic='black_plastic', pin_len=6.0):
    for x in xs:
        m.box(plastic, x, y_top + 1.25, z, 2.54, 2.5, 2.54)
        m.box('gold', x, y_top + 2.5 + pin_len / 2 - 1.0, z, 0.64, pin_len, 0.64)

# ---------------------------------------------------------------- Pi Zero 2 W
def pi_zero_2w():
    W, L, T = 30.0, 65.0, 1.4   # official 65x30mm; x=width, z=length
    m = Mesh(); hot = []
    # GPIO holes along -x long edge, ports along +x edge (photo orientation)
    pads, holes = [], []
    for i in range(20):
        z = -24.13 + i * 2.54
        for x in (-12.7, -10.16):
            holes.append((x, z, 0.85))
    labels = [(2, -18, 'Raspberry Pi', 3.2, 90), (6.5, -18, 'Zero 2 W', 3.2, 90),
              (11.5, 26, 'PWR', 1.8, 0), (11.5, 14, 'USB', 1.8, 0),
              (-8.2, 0, 'GPIO', 2.0, 90)]
    top = pcb_texture(W, L, base=(16, 96, 48), labels=labels, holes=holes,
                      traces_seed=11)
    bot = pcb_texture(W, L, base=(14, 84, 42), holes=holes, traces_seed=12,
                      labels=[(0, 0, 'Raspberry Pi Zero 2 W', 2.6, 90)])
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.55, 'metal': 0.05},
               'pcb_bot': {'tex': 1, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': [0.05, 0.30, 0.15, 1], 'rough': 0.6, 'metal': 0},
               'soc': {'tex': 2, 'rough': 0.45, 'metal': 0.1}})
    m.rounded_prism('pcb_top', 'pcb_bot', 'pcb_edge', W, L, T, 3.0)
    top_y = T / 2
    # RP3A0 SiP (BCM2710A1 + RAM) 12x12
    m.box('soc', -1.5, top_y + 0.7, -6, 12, 1.4, 12)
    H(hot, 'soc', 'RP3A0 SiP（BCM2710A1+512MB）',
      '四核 Cortex-A53 1GHz，512MB LPDDR2 封装内集成。官方尺寸 65×30mm 重建。',
      -1.5, 4.5, -6)
    # WiFi shield can
    m.box('silver', 3.5, top_y + 0.8, 8, 11, 1.6, 13)
    m.box('dark', 3.5, top_y + 1.65, 8, 9.5, 0.12, 11.5)
    H(hot, 'wifi', 'Wi-Fi/蓝牙屏蔽罩', '2.4GHz Wi-Fi + BLE 4.2，天线区在板端净空。',
      3.5, 4.5, 8)
    # GPIO holes visual bores
    for i in range(20):
        z = -24.13 + i * 2.54
        for x in (-12.7, -10.16):
            m.cyl('hole', x, 0, z, 0.5, T + 0.06, seg=10, cap=False)
    H(hot, 'gpio', '40 针 GPIO 孔（未焊排针）',
      '2×20 孔距 2.54mm，出厂未焊排针，HAT 需自焊。', -11.4, 4.0, 0)
    # ports on +x edge: microSD (z=24), PWR microUSB (z=14), USB OTG (z=4), mini HDMI (z=-12)
    m.box('silver', 12.2, top_y + 1.1, 24, 5.6, 2.2, 12)          # microSD slot
    m.box('dark', 14.9, top_y + 1.1, 24, 0.4, 1.2, 9)
    H(hot, 'sd', 'microSD 卡槽', '系统卡槽，卡片从板边插入。', 12.2, 5.0, 24)
    for z, name in ((14, 'PWR'), (4, 'USB')):
        m.box('silver', 13.2, top_y + 1.35, z, 3.6, 2.7, 7.6)     # micro USB
        m.box('dark', 14.9, top_y + 1.35, z, 0.4, 1.6, 5.6)
    H(hot, 'pwr', 'PWR / USB micro-B ×2',
      '靠外为 PWR 供电口，内侧 USB OTG；5V/2.5A 供电。', 13.2, 5.5, 9)
    m.box('silver', 13.0, top_y + 1.6, -12, 4.0, 3.2, 11.4)       # mini HDMI
    m.box('dark', 14.9, top_y + 1.6, -12, 0.4, 2.0, 8.6)
    H(hot, 'hdmi', 'mini HDMI', '1080p60 输出，需 mini HDMI 转接线。', 13.0, 5.5, -12)
    # CSI camera connector on -z short edge
    m.box('white', 0, top_y + 0.9, -30.2, 17, 1.8, 4.2)
    m.box('dark', 0, top_y + 1.5, -30.2, 15, 0.7, 2.2)
    H(hot, 'csi', 'CSI 摄像头接口', '22 针 0.5mm FPC，接树莓派摄像头（需 Zero 专用排线）。',
      0, 4.5, -30.2)
    # activity LED + small passives
    m.box('led_green', 11.5, top_y + 0.4, -24, 1.6, 0.8, 0.9)
    for i, (x, z) in enumerate([(8, -22), (8, -18), (-8, 16), (-8, 20), (9, 19)]):
        m.box('passive' if i % 2 else 'cap_tan', x, top_y + 0.45, z, 1.6, 0.9, 0.9)
    H(hot, 'back', '背面', '背面为焊点与测试点，无大器件。', 0, -4, 0, 'back')
    textures = [top, bot, chip_texture(['RP3A0', 'BCM2710A1'])]
    return m, mm, textures, hot, [W, L]

# ---------------------------------------------------------------- ESP32-CAM
def esp32_cam():
    W, L, T = 27.0, 40.5, 1.6   # Ai-Thinker spec 40.5x27mm
    m = Mesh(); hot = []
    pads = []
    for side in (-1, 1):
        for i in range(8):
            z = -8.89 + i * 2.54
            pads.append((side * 11.4, z + 6, 1.8, 1.8, (190, 160, 90)))
    labels = [(0, 18.4, 'ESP32-CAM', 2.2, 0), (-11.4, -14, '5V', 1.5, 90),
              (11.4, -14, 'GND', 1.5, 90)]
    top = pcb_texture(W, L, base=(20, 20, 22), labels=labels, pads=pads,
                      traces_seed=21)
    bot = pcb_texture(W, L, base=(16, 16, 18), traces_seed=22,
                      labels=[(0, 8, 'Ai-Thinker', 2.4, 0)])
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.55, 'metal': 0.05},
               'pcb_bot': {'tex': 1, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': [0.05, 0.05, 0.06, 1], 'rough': 0.6, 'metal': 0},
               'shield': {'tex': 2, 'rough': 0.34, 'metal': 0.88}})
    m.rounded_prism('pcb_top', 'pcb_bot', 'pcb_edge', W, L, T, 1.6)
    ty = T / 2
    # ESP32-S module at -z end: substrate + shield + antenna
    m.box('dark', 0, ty + 0.5, -12.5, 18, 1.0, 15)
    m.box('shield', 0, ty + 1.0 + 1.15, -11.5, 15.4, 2.3, 12.5)
    m.box('dark', 0, ty + 0.75, -18.6, 16.4, 0.5, 2.6)   # antenna area
    H(hot, 'soc', 'ESP32-S 模组', 'ESP32 双核 + 4MB PSRAM，屏蔽罩下含 Flash。',
      0, 6.5, -11.5)
    # OV2640 camera: base + barrel + lens, centre z=2
    m.box('black_plastic', 0, ty + 1.0, 2, 8.6, 2.0, 8.6)
    m.cyl('black_plastic', 0, ty + 3.2, 2, 3.6, 2.6, seg=24)
    m.cyl('lens', 0, ty + 4.6, 2, 2.5, 0.5, seg=24)
    m.cyl('glass_dark', 0, ty + 4.85, 2, 1.5, 0.15, seg=20)
    H(hot, 'camera', 'OV2640 摄像头', '200 万像素，FPC 排线连接，可拆换 OV3660 等。',
      0, 8.5, 2)
    # FPC connector under camera
    m.box('white', 0, ty + 0.7, 8.6, 10, 1.4, 3.4)
    # reset button + flash LED
    m.box('silver', -8.5, ty + 0.8, 12, 3.4, 1.6, 2.6)
    m.box('dark', -8.5, ty + 1.7, 12, 2.2, 0.4, 1.6)
    H(hot, 'btn', '复位按键', 'RST 按键；下载程序需 GPIO0 拉低后复位。', -8.5, 4.5, 12)
    m.cyl('white', 8.5, ty + 0.9, 12, 1.7, 1.8, seg=16)
    H(hot, 'flash', '闪光灯 LED', 'GPIO4 控制的高亮 LED，补光用。', 8.5, 4.5, 12)
    # side pin headers 2x8 (downward, as shipped soldered)
    for side in (-1, 1):
        m.box('black_plastic', side * 11.4, -ty - 1.25, 6, 2.54, 2.5, 20.32)
        for i in range(8):
            z = -2.89 + i * 2.54
            m.box('gold', side * 11.4, -ty - 2.5 - 2.4, z, 0.64, 6.2, 0.64)
    H(hot, 'gpio', '2×8 排针', '引出 GPIO/5V/3V3/GND/U0TXD/U0RXD，针脚定义见官方图。',
      11.4, -6, 6, 'back')
    # microSD slot on back
    m.box('silver', 0, -ty - 1.0, -6, 14.5, 2.0, 15)
    m.box('dark', 0, -ty - 1.0, 1.6, 11.5, 1.1, 0.6)
    H(hot, 'sd', 'microSD 卡槽（背面）', '背面 TF 卡槽，与摄像头共用部分 GPIO。',
      0, -5, -6, 'back')
    # LDO + passives
    m.box('dark', -7.5, ty + 0.6, 16.5, 3.2, 1.2, 3.2)
    for x, z in [(7.5, 16.5), (4, 17.5), (-4, 17.5)]:
        m.box('cap_tan', x, ty + 0.5, z, 1.8, 1.0, 1.1)
    textures = [top, bot, chip_texture(['ESP32-S', 'Ai-Thinker'], w=512, h=384)]
    return m, mm, textures, hot, [W, L]

# ---------------------------------------------------------------- OLED 0.96
def oled_096():
    W, L, T = 27.3, 27.8, 1.6   # generic blue 4-pin module (card variant)
    m = Mesh(); hot = []
    holes = [(-11.8, -11.8, 1.6), (11.8, -11.8, 1.6), (-11.8, 11.8, 1.6),
             (11.8, 11.8, 1.6)]
    labels = [(-5.7, -11.6, 'GND', 1.7, 0), (-1.9, -11.6, 'VCC', 1.7, 0),
              (1.9, -11.6, 'SCL', 1.7, 0), (5.7, -11.6, 'SDA', 1.7, 0)]
    top = pcb_texture(W, L, base=(18, 62, 128), labels=labels, holes=holes,
                      traces_seed=31)
    bot = pcb_texture(W, L, base=(16, 54, 112), holes=holes, traces_seed=32,
                      labels=[(0, 0, '0.96 OLED 128x64 I2C', 2.0, 0)])
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.55, 'metal': 0.05},
               'pcb_bot': {'tex': 1, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': [0.05, 0.18, 0.40, 1], 'rough': 0.6, 'metal': 0}})
    m.rounded_prism('pcb_top', 'pcb_bot', 'pcb_edge', W, L, T, 1.4)
    ty = T / 2
    for x, z, r in holes:
        m.cyl('hole', x, 0, z, 1.05, T + 0.06, seg=16, cap=False)
        m.cyl('silver', x, ty + 0.04, z, 1.6, 0.08, seg=16)
    # glass panel + display area (dark blue, as card)
    m.box('glass_dark', 0, ty + 0.85, 1.2, 26.7, 1.7, 19.3)
    m.box('screen', 0, ty + 1.75, 0.4, 21.7, 0.12, 10.9)
    # COG driver strip + FPC tail at +z
    m.box('dark', 0, ty + 0.9, 9.6, 15, 1.8, 3.2)
    m.box('dark', 0, ty + 0.35, 12.2, 12, 0.7, 2.4)
    H(hot, 'screen', '0.96寸 OLED 玻璃', '128×64 SSD1306，I2C 地址多为 0x3C。',
      0, 5.5, 0.4)
    # 4 pins at -z edge, soldered upward stubs + header below
    xs = [-3.81, -1.27, 1.27, 3.81]
    for x in xs:
        m.cyl('silver', x, ty + 0.5, -11.6, 0.55, 1.0, seg=10)
        m.box('gold', x, -ty - 3.4, -11.6, 0.64, 6.8, 0.64)
    m.box('black_plastic', 0, -ty - 1.25, -11.6, 10.16, 2.5, 2.54)
    H(hot, 'iface', '4 针接口 GND/VCC/SCL/SDA',
      '针序按卡片丝印 GND·VCC·SCL·SDA（批次间有 VCC/GND 互换版，接线前核对）。',
      0, 4.0, -11.6)
    H(hot, 'back', '驱动板背面', '背面为排针座与走线，无大器件。', 0, -5, 4, 'back')
    return m, mm, [top, bot], hot, [W, L]

# ---------------------------------------------------------------- DHT22 module
def dht22():
    m = Mesh(); hot = []
    # white sensor body 15.1 wide, 25 tall (standing), grille front (+z)
    m.rounded_prism('white', 'white', 'white', 15.1, 7.7, 25.0, 2.0, cy=12.5)
    # grille slots on front face: dark recessed boxes
    for r in range(6):
        for c in range(4):
            m.box('dark', -4.8 + c * 3.2, 8 + r * 2.9, 3.86, 1.7, 1.5, 0.12)
    m.box('dark', 0, 22.6, 3.86, 11.5, 1.4, 0.12)
    H(hot, 'body', 'DHT22/AM2302 本体', '电容式湿度+热敏电阻温度，单总线数字输出。',
      0, 26, 2)
    # black module PCB behind/below sensor
    top = pcb_texture(15.1, 19, base=(18, 18, 20), traces_seed=41,
                      labels=[(0, 6, 'DHT22', 2.4, 0)])
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': [0.05, 0.05, 0.06, 1], 'rough': 0.6, 'metal': 0}})
    m.rounded_prism('pcb_top', 'pcb_top', 'pcb_edge', 15.1, 19, 1.6, 1.2,
                    cy=0.8, cz=5.5)
    # pull-up resistor + cap on PCB
    m.box('passive', -4.5, 2.1, 8.5, 2.0, 1.0, 1.2)
    m.box('cap_tan', 4.5, 2.1, 8.5, 2.0, 1.0, 1.2)
    H(hot, 'pcb', '模块小板（上拉电阻）', '模块版已带 4.7kΩ 上拉，DATA 直连 GPIO。',
      0, 5, 9)
    # 3 pins at far end pointing +z/down
    for x in (-2.54, 0, 2.54):
        m.box('gold', x, 0.8, 16.5, 0.64, 0.64, 7.0)
    m.box('black_plastic', 0, 0.8, 13.6, 7.62, 2.5, 2.54)
    H(hot, 'iface', '3 针接口 +/OUT/−', 'VCC 3.3–5V、DATA、GND，针序以丝印为准。',
      0, 4, 16.5)
    H(hot, 'back', '背面', '传感器背面为封闭壳体，勿堵正面气孔。', 0, 14, -5, 'back')
    return m, mm, [top], hot, [15.1, 32.0]

# ---------------------------------------------------------------- battery+TP4056
def battery_tp4056():
    # Integrated holder + red PCB (card variant): Micro-USB, with protection.
    # Board along z: holder z -46..30, PCB tail z 30..46; width 21.
    W = 21.0
    m = Mesh(); hot = []
    top = pcb_texture(W, 92, base=(178, 24, 28), traces_seed=51,
                      labels=[(0, 38, 'TP4056', 2.6, 0), (-7, 43, 'OUT-', 1.8, 0),
                              (7, 43, 'OUT+', 1.8, 0)])
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': [0.45, 0.06, 0.08, 1], 'rough': 0.6, 'metal': 0},
               'chip': {'tex': 1, 'rough': 0.45, 'metal': 0.1}})
    m.rounded_prism('pcb_top', 'pcb_top', 'pcb_edge', W, 92, 1.6, 2.0, cy=0.8)
    ty = 1.6
    # holder trough: floor + two side walls + end walls (black plastic)
    m.box('black_plastic', 0, ty + 1.0, -8, 20.4, 2.0, 76)
    for side in (-1, 1):
        m.box('black_plastic', side * 9.4, ty + 7.5, -8, 1.6, 13, 76)
        m.box('black_plastic', side * 8.6, ty + 13.6, -8, 3.2, 1.2, 76)  # lip
    m.box('black_plastic', 0, ty + 7.5, -45.2, 20.4, 13, 1.6)   # - end wall
    m.box('black_plastic', 0, ty + 7.5, 29.2, 20.4, 13, 1.6)    # + end wall
    # spring contacts
    m.box('silver', 0, ty + 7.0, -43.6, 9, 9, 1.2)
    m.box('silver', 0, ty + 7.0, 27.6, 9, 9, 1.2)
    m.cyl('silver', 0, ty + 7.0, -42.6, 2.6, 1.0, seg=14, axis='z')
    H(hot, 'holder', '18650 电池座（空仓）',
      '一体式电池座+充电板，电芯另购；装入注意正负极方向。', 0, 17, -8)
    H(hot, 'pole', '正极端', '靠充电板一端多为正极，以座内 +/− 标记为准。',
      0, 15, 27.6)
    # TP4056 chip + protection ICs on tail
    m.box('chip', -4.5, ty + 0.6, 36, 5.0, 1.2, 5.0)
    m.box('dark', 4.8, ty + 0.55, 35, 3.4, 1.1, 4.6)     # DW01+FS8205 area
    m.box('dark', 4.8, ty + 0.5, 40.5, 3.0, 1.0, 3.0)
    for x, z in [(-8, 32.5), (-8, 40), (0, 32.5), (8.5, 43)]:
        m.box('cap_tan', x, ty + 0.5, z, 1.8, 1.0, 1.1)
    m.box('led_red', -8.2, ty + 0.45, 36, 1.6, 0.9, 0.9)
    m.box('led_blue', -8.2, ty + 0.45, 38.2, 1.6, 0.9, 0.9)
    H(hot, 'tp4056', 'TP4056 充电 + 保护',
      '1A 线性充电，带 DW01/FS8205 过充过放保护；红灯充电、蓝/绿灯充满（随批次）。',
      -4.5, 5, 36)
    # Micro-USB at tail end
    m.box('silver', 2.5, ty + 1.5, 43.6, 7.6, 3.0, 5.2)
    m.box('dark', 2.5, ty + 1.5, 46.1, 5.4, 1.7, 0.4)
    H(hot, 'usb', 'Micro-USB 充电口', '卡片版为 Micro-USB（另有 Type-C 版，勿混）。',
      2.5, 6.5, 43.6)
    H(hot, 'back', '背面', '背面为红板焊点与走线。', 0, -3.5, 0, 'back')
    textures = [top, chip_texture(['TP4056', '4056A'], w=256, h=256)]
    return m, mm, textures, hot, [W, 92.0]

# ---------------------------------------------------------------- robot chassis
def robot_chassis():
    m = Mesh(); hot = []
    # acrylic plate 200(z) x 140(x) with rounded front, tan/amber tint card
    outline = [(70, -95), (70, 55)]
    for i in range(1, 12):  # rounded front (z+), right -> left
        a = math.pi * i / 12
        outline.append((math.cos(a) * 70, 55 + math.sin(a) * 45))
    outline += [(-70, 55), (-70, -95)]
    plate_tex = pcb_texture(140, 200, base=(196, 158, 96),
                            ink=(90, 64, 30), traces_seed=61, px_per_mm=5,
                            labels=[(0, -70, '2WD CHASSIS', 7, 0)])
    mm = mats({'plate': {'tex': 0, 'rough': 0.4, 'metal': 0.0},
               'plate_edge': {'color': [0.62, 0.48, 0.28, 1], 'rough': 0.5, 'metal': 0},
               'tire': {'color': [0.06, 0.06, 0.07, 1], 'rough': 0.85, 'metal': 0}})
    m.prism('plate', 'plate', 'plate_edge', outline, 3.0, cy=26,
            uv_box=(-70, -100, 70, 100))
    H(hot, 'deck', '亚克力底盘板', '2WD 底盘板，预留电机/电池/主控安装孔位。',
      0, 33, -60)
    # TT motors + wheels both sides (wheel dia 65, width 27)
    for side in (-1, 1):
        m.box('yellow', side * 52, 26, 28, 22, 18, 36)              # TT gearbox
        m.cyl('silver', side * 52, 26, 2, 5.5, 18, seg=16, axis='z')  # motor can
        m.cyl('tire', side * 74, 26, 28, 32.5, 24, seg=36, axis='x')
        m.cyl('yellow', side * 74, 26, 28, 21, 25, seg=24, axis='x')
        m.cyl('dark', side * 74, 26, 28, 5, 26, seg=12, axis='x')
        for k in range(5):  # hub spokes holes visual
            a = 2 * math.pi * k / 5
            m.cyl('dark', side * 86.5, 26 + math.sin(a) * 12, 28 + math.cos(a) * 12,
                  4.2, 1.2, seg=12, axis='x')
    H(hot, 'wheel', '驱动轮 + TT 减速电机',
      '65mm 橡胶轮 + 黄色 TT 减速电机（3–6V），差速转向。', 74, 62, 28)
    H(hot, 'motor', 'TT 电机', '左右电机独立驱动，需电机驱动板（如 L298N/TB6612）。',
      -52, 40, 10)
    # caster wheel at rear
    m.box('silver', 0, 20, -78, 30, 3, 24)
    m.cyl('dark', 0, 10, -78, 10, 8, seg=20, axis='x')
    m.cyl('silver', 0, 10, -78, 3, 12, seg=10, axis='x')
    H(hot, 'caster', '万向轮', '尾部万向轮支撑，2WD 差速底盘。', 0, 26, -78)
    # battery box outline on deck
    m.box('black_plastic', 0, 33, -38, 58, 11, 42)
    H(hot, 'battery', '电池仓位（示意）', '底盘中部放电池盒/18650 组，注意重心。',
      0, 44, -38)
    return m, mm, [plate_tex], hot, [140.0, 200.0]

BUILDERS = {
    'pi-zero-2w': pi_zero_2w,
    'esp32-cam': esp32_cam,
    'oled-096': oled_096,
    'dht22': dht22,
    'battery-18650-tp4056': battery_tp4056,
    'robot-chassis': robot_chassis,
}
