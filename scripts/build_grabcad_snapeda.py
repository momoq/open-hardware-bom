#!/usr/bin/env python3
"""GrabCAD/SnapEDA-referenced parametric rebuilds (2026-12-24).

GrabCAD community models: private use by default, commercial use needs
designer permission -> reference only, no model file redistributed.
SnapEDA Design Files: CC BY-SA 4.0 + Design Exception, >10 files to one
location needs written permission, downloads need login -> reference only.
Geometry below is our own parametric rebuild from public dimensions.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from glbkit import Mesh, pcb_texture, chip_texture, write_glb
from builders_param import H, mats, header_pins

ROOT = os.path.join(os.path.dirname(__file__), '..')

def pcb(W, L, color, label, seed=7, T=1.6):
    m = Mesh(); hot = []
    top = pcb_texture(W, L, base=color, labels=[(0, L/2-4, label, 2.2, 0)],
                      traces_seed=seed)
    bot = pcb_texture(W, L, base=tuple(int(c*0.85) for c in color),
                      traces_seed=seed+1)
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.55, 'metal': 0.05},
               'pcb_bot': {'tex': 1, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': [color[0]/255, color[1]/255, color[2]/255, 1],
                            'rough': 0.6, 'metal': 0},
               'soc': {'tex': 2, 'rough': 0.45, 'metal': 0.1}})
    m.rounded_prism('pcb_top', 'pcb_bot', 'pcb_edge', W, L, T, 2.0)
    return m, hot, mm, [top, bot]

def finish(m, hot, mm, tex, chip_lines, W, L):
    tex = tex + [chip_texture(chip_lines)]
    H(hot, 'back', '背面', '背面焊点与丝印。', 0, -4, 0, 'back')
    return m, mm, tex, hot, [W, L]

def pi4():
    W, L = 56.0, 85.0
    m, hot, mm, tex = pcb(W, L, (16, 96, 48), 'Raspberry Pi 4', 31)
    ty = 0.8
    m.box('soc', -8, ty+0.7, -6, 15, 1.4, 15)
    H(hot, 'soc', 'BCM2711 四核 A72', '1.5GHz，官方尺寸 85×56mm 重建。', -8, 4.5, -6)
    m.box('dark', -8, ty+0.6, 14, 12, 1.2, 12)
    H(hot, 'ram', 'LPDDR4 内存', '2/4/8GB 版本可选。', -8, 4, 14)
    m.box('silver', 16, ty+6, 28, 16, 13, 16)   # ethernet
    H(hot, 'eth', '千兆网口', 'RJ45 千兆以太网。', 16, 16, 28)
    for z in (8, -10):
        m.box('silver', 16, ty+7.5, z, 15, 15, 14)
        m.box('blue_plastic', 23.2, ty+10, z, 0.8, 3, 10)
    H(hot, 'usb', 'USB 3.0 ×2 + USB 2.0 ×2', '双层 USB-A 座。', 16, 18, 0)
    for i in range(20):
        z = -24.13 + i*2.54
        for x in (-24.5, -21.96):
            m.cyl('gold', x, ty+4, z, 0.32, 8, seg=8)
    m.box('black_plastic', -23.2, ty+1.25, 0, 5.1, 2.5, 51)
    H(hot, 'gpio', '40 针 GPIO', '2×20 排针。', -23, 12, 0)
    m.box('silver', 8, ty+1.5, -38, 9, 3, 7.5)   # USB-C
    for x in (-6, 6):
        m.box('silver', x, ty+1.4, -38.5, 7.5, 2.8, 6)  # micro HDMI
    H(hot, 'ports', 'USB-C 供电 + 双 micro HDMI', '5V/3A，双 4K 输出。', 0, 6, -38)
    m.box('silver', -18, ty+0.8, -30, 12, 1.6, 12)  # wifi can
    H(hot, 'wifi', 'Wi-Fi/蓝牙屏蔽罩', '双频 Wi-Fi 5 + BT 5.0。', -18, 4.5, -30)
    return finish(m, hot, mm, tex, ['BCM2711'], W, L)

def breadboard():
    W, L = 54.6, 165.1
    m = Mesh(); hot = []
    mm = mats({'bb': {'color': [0.94, 0.94, 0.92, 1], 'rough': 0.5, 'metal': 0}})
    m.box('bb', 0, 4.25, 0, W, 8.5, L)
    for i in range(63):
        z = -78.7 + i*2.54
        for x in (-19.05, -16.51, -13.97, -11.43, -8.89, 8.89, 11.43, 13.97, 16.51, 19.05):
            m.box('hole', x, 8.55, z, 1.1, 0.3, 1.1)
        if i % 5 == 0:
            for x in (-24.1, -21.6, 21.6, 24.1):
                m.box('hole', x, 8.55, z, 1.1, 0.3, 1.1)
    m.box('red', -25.4, 8.6, 0, 0.8, 0.25, L-10)
    m.box('blue_plastic', 25.4, 8.6, 0, 0.8, 0.25, L-10)
    H(hot, 'holes', '830 孔插孔区', '63 列 ×10 孔 + 电源轨，孔距 2.54mm；整板约 165×55mm。', 0, 13, 0)
    H(hot, 'rails', '电源轨', '红蓝线标正负电源轨。', -24, 12, 40)
    H(hot, 'back', '背面', '背面胶垫。', 0, -3, 0, 'back')
    return m, mm, [], hot, [W, L]

def pir():
    W, L = 24.0, 32.0
    m, hot, mm, tex = pcb(W, L, (20, 110, 60), 'HC-SR501', 41, T=1.6)
    mm.update(mats({'dome': {'color': [0.92, 0.92, 0.90, 1], 'rough': 0.35, 'metal': 0}}))
    m.cyl('dome', 0, 6, -4, 11, 9, seg=24, r2=6)
    H(hot, 'dome', '菲涅尔透镜罩', '白色半球透镜，感应角约 110°；模块约 32×24mm。', 0, 13, -4)
    for x in (-6, 6):
        m.cyl('orange', x, 3.2, 11, 2.6, 4.8, seg=16)
    H(hot, 'pots', '延时/灵敏度电位器', '橙色旋钮调触发延时与距离。', 0, 8, 11)
    header_pins(m, [-2.54, 0, 2.54], 14.5)
    H(hot, 'pins', 'VCC/OUT/GND', '三针输出高电平触发。', 0, 10, 14.5)
    return finish(m, hot, mm, tex, ['BISS0001'], W, L)

def module(W, L, color, label, chip, seed, pin_n, pin_z=None, extra=None):
    m, hot, mm, tex = pcb(W, L, color, label, seed)
    ty = 0.8
    m.box('soc', 0, ty+0.6, -2, min(W-6, 12), 1.2, min(L-10, 12))
    H(hot, 'chip', chip[0], chip[1], 0, 4, -2)
    xs = [(i-(pin_n-1)/2)*2.54 for i in range(pin_n)]
    header_pins(m, xs, pin_z if pin_z is not None else L/2-2.5)
    H(hot, 'pins', f'{pin_n} 针排针', '2.54mm 间距排针。', 0, 10, L/2-2.5)
    if extra:
        extra(m, hot)
    return finish(m, hot, mm, tex, [label], W, L)

def mpu6050():
    return module(16, 21, (30, 60, 140), 'GY-521', ('MPU6050 六轴 IMU', '三轴加速度+三轴陀螺，I2C；GY-521 板约 21×16mm。'), 43, 8)
def bh1750():
    return module(13.9, 18.5, (30, 60, 140), 'GY-302', ('BH1750 光照传感器', 'I2C 数字光照，1–65535 lux；GY-302 板约 18.5×13.9mm。'), 45, 5)
def max30102():
    def ex(m, hot):
        m.box('glass_dark', 0, 2.2, -6, 5.6, 1.6, 3.3)
        H(hot, 'led', '红光/红外 LED + 光电二极管', '贴手指测心率血氧。', 0, 6, -6)
    return module(15, 20, (140, 30, 40), 'MAX30102', ('MAX30102 心率血氧', 'I2C 输出 PPG 原始数据；模块约 20×15mm。'), 47, 7, extra=ex)
def hc05():
    def ex(m, hot):
        m.box('silver', 0, 2.0, -8, 13, 2.4, 18)
        H(hot, 'can', '蓝牙模块屏蔽罩', '板载天线在罩外端；底板约 37×16mm。', 0, 6, -8)
    return module(16, 37, (30, 60, 140), 'HC-05', ('HC-05 蓝牙串口', 'SPP 串口透传，AT 指令配置。'), 49, 6, extra=ex)
def gps():
    def ex(m, hot):
        m.box('silver', 0, 2.4, -6, 25, 3.2, 25)
        m.box('ceramic', 0, 4.4, -6, 18, 0.8, 18)
        H(hot, 'antenna', '陶瓷天线', '25×25mm 陶瓷贴片天线朝天放置；板约 36×25mm。', 0, 8, -6)
        m.cyl('silver', 9, 2.2, 12, 2.2, 2.8, seg=14)
        H(hot, 'battery', '后备电池', '纽扣电池保持星历热启动。', 9, 6, 12)
    m_, mm, tex, hot, dims = module(25, 36, (30, 60, 140), 'NEO-6M', ('u-blox NEO-6M', 'GPS 接收，UART 输出 NMEA。'), 51, 4, extra=ex)
    mm.update(mats({'ceramic': {'color': [0.85, 0.80, 0.72, 1], 'rough': 0.4, 'metal': 0}}))
    return m_, mm, tex, hot, dims
def nrf24():
    def ex(m, hot):
        for i in range(5):
            m.box('gold', -6+i*3, 1.0, -12.5, 1.6, 0.3, 4)
        H(hot, 'ant', 'PCB 蛇形天线', '2.4GHz 板载天线区勿覆铜遮挡；板约 29×15mm。', 0, 4, -12.5)
    return module(15, 29, (20, 110, 60), 'nRF24L01', ('nRF24L01+ 2.4GHz', 'SPI 接口，125 频道。'), 53, 4, extra=ex)
def pn532():
    def ex(m, hot):
        for i, s in enumerate((34, 28, 22)):
            m.box('copper', 0, 1.0+i*0.25, -2, s, 0.3, s*0.8)
        H(hot, 'coil', 'NFC 天线线圈', '13.56MHz 板载线圈，刷卡区；板约 43×40mm。', 0, 5, -2)
    return module(40, 43, (140, 30, 40), 'PN532', ('PN532 NFC 控制器', 'I2C/SPI/UART，读 Mifare 卡。'), 55, 4, extra=ex)
def ov2640():
    W = L = 24.0
    m, hot, mm, tex = pcb(W, L, (20, 110, 60), 'OV2640', 57)
    m.box('black_plastic', 0, 4.5, 0, 10, 7.4, 10)
    m.cyl('lens', 0, 9.5, 0, 3.6, 3, seg=24)
    m.cyl('glass_dark', 0, 11.2, 0, 2.2, 0.6, seg=20)
    H(hot, 'lens', 'OV2640 镜头模组', '200 万像素，手动对焦旋镜头；板约 24×24mm。', 0, 14, 0)
    xs = [(i-8.5)*1.27 for i in range(18)]
    for x in xs:
        m.box('gold', x, 1.2, 10.5, 0.7, 0.8, 2)
    H(hot, 'fpc', '18P 排线座', '接 ESP32-CAM 等 DVP 接口。', 0, 5, 10.5)
    return finish(m, hot, mm, tex, ['OV2640'], W, L)
def speaker():
    m = Mesh(); hot = []
    mm = mats({'cone': {'color': [0.15, 0.15, 0.17, 1], 'rough': 0.7, 'metal': 0},
               'magnet': {'color': [0.35, 0.35, 0.38, 1], 'rough': 0.35, 'metal': 0.8}})
    m.cyl('steel_dark', 0, 2, 0, 20, 4, seg=36)
    m.cyl('cone', 0, 5.5, 0, 17, 3, seg=36, r2=7)
    m.cyl('dark', 0, 7.5, 0, 7, 1.6, seg=24)
    H(hot, 'cone', '40mm 纸盆', '8Ω 0.5–3W 常见规格，纸盆朝外安装。', 0, 11, 0)
    m.cyl('magnet', 0, -3, 0, 11, 6, seg=28)
    H(hot, 'magnet', '磁钢', '背面磁路，勿贴近磁传感器。', 0, -8, 0, 'back')
    for x, c in ((-8, 'red'), (8, 'dark')):
        m.box(c, x, -1, 16, 1.4, 1.4, 8)
    H(hot, 'wires', '正负极引线', '红正黑负，接功放输出。', 0, 2, 18)
    return m, mm, [], hot, [40, 40]
def epaper():
    W, L = 30.5, 65.0
    m, hot, mm, tex = pcb(W, L, (20, 20, 24), '2.13 e-Paper', 59)
    mm.update(mats({'epd': {'color': [0.92, 0.92, 0.90, 1], 'rough': 0.35, 'metal': 0}}))
    m.box('epd', 0, 1.6, -4, 23.7, 1.6, 48.6)
    m.box('white', 0, 2.5, -4, 21.2, 0.3, 43.2)
    for i in range(6):
        m.box('dark', -4, 2.7, -20+i*6, 12, 0.15, 1.2)
    H(hot, 'screen', '2.13 寸墨水屏', '250×122，断电保持显示；模块约 65×30.5mm。', 0, 6, -4)
    xs = [(i-3.5)*2.54 for i in range(8)]
    header_pins(m, xs, 28)
    H(hot, 'pins', 'SPI 8 针', 'VCC/GND/DIN/CLK/CS/DC/RST/BUSY。', 0, 10, 28)
    return finish(m, hot, mm, tex, ['SSD1680'], W, L)
def microsd():
    W, L = 11.0, 15.0
    m = Mesh(); hot = []
    mm = mats({'card': {'color': [0.08, 0.08, 0.10, 1], 'rough': 0.4, 'metal': 0}})
    m.box('card', 0, 0.5, 0, W, 1.0, L)
    for i in range(8):
        m.box('gold', -3.85+i*1.1, 1.05, -5.5, 0.8, 0.15, 3.2)
    H(hot, 'contacts', '8 触点', 'microSD 标准 15×11×1mm，触点面朝下插入卡槽。', 0, 4, -5.5)
    m.box('white', 0, 1.05, 2.5, 8, 0.12, 7)
    H(hot, 'label', '容量标贴面', '标贴面朝上，缺口端先入槽。', 0, 4, 2.5)
    H(hot, 'back', '背面', '触点在背面端部。', 0, -3, 0, 'back')
    return m, mm, [], hot, [W, L]
def ds18b20():
    m = Mesh(); hot = []
    mm = mats({'tube': {'color': [0.78, 0.80, 0.83, 1], 'rough': 0.25, 'metal': 0.95}})
    m.cyl('tube', 0, 3, -25, 3, 50, seg=20, axis='z')
    m.cyl('tube', 0, 3, -50.5, 3, 1.5, seg=20, axis='z', r2=1.2)
    H(hot, 'probe', '不锈钢探头 Ø6×50mm', '防水封装，-55–125°C，1-Wire。', 0, 9, -30)
    m.cyl('black_plastic', 0, 3, 2, 3.6, 6, seg=16, axis='z')
    H(hot, 'seal', '热缩密封段', '探头与线缆接合处防水密封。', 0, 9, 2)
    for x, c in ((-2.2, 'red'), (0, 'yellow'), (2.2, 'dark')):
        m.cyl(c, x, 3, 28, 0.9, 46, seg=10, axis='z')
    H(hot, 'wires', '三芯线缆', '红 VCC、黄 DQ、黑 GND（颜色随批次）。', 0, 8, 35)
    return m, mm, [], hot, [12, 110]

GC = 'GrabCAD 社区模型仅私人使用/商用需作者许可，未直接搬用模型文件；'
SE = 'SnapEDA 模型 CC BY-SA+Design Exception 且下载需登录/分发上限，未直接搬用；'
BUILDERS = {
 'raspberry-pi-4': (pi4, 'sbc', GC+'参照 GrabCAD Raspberry Pi 4 Model B 与官方 85×56mm 尺寸参数化重建。3D 重建演示，非官方渲染。'),
 'breadboard': (breadboard, 'sheet', GC+'参照 GrabCAD 面包板模型与 830 孔标准尺寸 165×55mm 参数化重建。3D 重建演示，非官方渲染。'),
 'pir-hc-sr501': (pir, 'module', GC+SE+'参照 HC-SR501 公开尺寸 32×24mm 参数化重建。3D 重建演示，非官方渲染。'),
 'mpu6050-imu': (mpu6050, 'module', GC+SE+'参照 GY-521 公开尺寸 21×16mm 参数化重建。3D 重建演示，非官方渲染。'),
 'bh1750': (bh1750, 'module', GC+SE+'参照 GY-302 公开尺寸 18.5×13.9mm 参数化重建。3D 重建演示，非官方渲染。'),
 'max30102': (max30102, 'module', GC+'SnapEDA 无此件；参照公开模块尺寸 20×15mm 参数化重建。3D 重建演示，非官方渲染。'),
 'hc-05-bluetooth': (hc05, 'module', GC+SE+'参照 HC-05 底板公开尺寸 37×16mm 参数化重建。3D 重建演示，非官方渲染。'),
 'gps-neo6m-module': (gps, 'module', SE+'参照 GY-NEO6MV2 公开尺寸 36×25mm 参数化重建。3D 重建演示，非官方渲染。'),
 'nrf24l01-module': (nrf24, 'module', GC+SE+'参照公开模块尺寸 29×15mm 参数化重建。3D 重建演示，非官方渲染。'),
 'pn532-nfc-module': (pn532, 'module', 'GrabCAD/SnapEDA 均无命中；参照公开模块尺寸 43×40mm 参数化重建。3D 重建演示，非官方渲染。'),
 'ov2640-camera': (ov2640, 'camera', GC+SE+'参照公开模块尺寸 24×24mm 参数化重建。3D 重建演示，非官方渲染。'),
 'speaker': (speaker, 'speaker', GC+'参照 GrabCAD 40mm 喇叭与公开尺寸参数化重建。3D 重建演示，非官方渲染。'),
 'epaper-213': (epaper, 'display', GC+'参照 Waveshare 2.13 寸模块公开尺寸 65×30.5mm 参数化重建。3D 重建演示，非官方渲染。'),
 'microsd-card': (microsd, 'smallbox', 'GrabCAD 只有转接卡无卡本体；按 microSD 标准 15×11×1mm 参数化重建。3D 重建演示，非官方渲染。'),
 'ds18b20-probe': (ds18b20, 'probe', SE+'参照防水探头公开尺寸 Ø6×50mm 参数化重建。3D 重建演示，非官方渲染。'),
}

if __name__ == '__main__':
    mp = os.path.join(ROOT, 'data/models.json')
    data = json.load(open(mp)); models = data['models']
    for slug, (fn, form, source) in BUILDERS.items():
        mesh, mm, tex, hot, dims = fn()
        out = os.path.join(ROOT, 'assets/models', slug + '.glb')
        write_glb(mesh, mm, tex, out,
                  {'slug': slug, 'grade': 'parametric-rebuild', 'source': source},
                  node_name=slug)
        models[slug] = {'file': f'assets/models/{slug}.glb',
                        'bytes': os.path.getsize(out), 'route': 'ref',
                        'source': source, 'dimsMm': dims, 'form': form,
                        'grade': 'parametric-rebuild', 'hotspots': hot}
        print(slug, models[slug]['bytes'], dims, len(hot))
    json.dump(data, open(mp, 'w'), ensure_ascii=False, indent=1)
    print('models.json updated', len(BUILDERS))
