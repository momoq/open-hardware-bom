#!/usr/bin/env python3
"""Rebuild LM393-class small sensor modules as parametric GLBs.

2026-12-26: SW-420 / LDR spot-check found photo-template 3D useless
(28x42 generic board + photo). This rebuilds the same class (8 parts)
with real board proportions, distinct sensor heads, LM393, trim pot,
LEDs and labelled pin headers. Dimensions are typical-variant values
labelled as such in models.json; pin order varies by batch, silkscreen
on the physical board wins.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from glbkit import Mesh, BASE_MATS, pcb_texture, write_glb
from builders_param import H, mats, header_pins

ROOT = os.path.join(os.path.dirname(__file__), '..')

def board(m, W, L, labels, base=(16, 70, 130), holes=()):
    top = pcb_texture(W, L, base=base, labels=labels, holes=list(holes),
                      traces_seed=hash((W, L)) % 999, px_per_mm=22)
    bot = pcb_texture(W, L, base=tuple(int(c*0.8) for c in base),
                      holes=list(holes), traces_seed=5, px_per_mm=22)
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.5, 'metal': 0.05},
               'pcb_bot': {'tex': 1, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': [0.04, 0.22, 0.42, 1], 'rough': 0.6, 'metal': 0}})
    m.rounded_prism('pcb_top', 'pcb_bot', 'pcb_edge', W, L, 1.6, 1.2)
    return mm, [top, bot]

def soic8(m, x, z, y=0.8):
    m.box('black_plastic', x, y+0.7, z, 3.9, 1.4, 4.9)
    for i in range(4):
        zz = z - 1.9 + i*1.27
        m.box('silver', x-2.3, y+0.25, zz, 0.9, 0.25, 0.45)
        m.box('silver', x+2.3, y+0.25, zz, 0.9, 0.25, 0.45)
    m.cyl('hole', x-1.1, y+1.42, z-1.6, 0.45, 0.06, 12)

def pot(m, x, z, y=0.8):
    m.box('blue_plastic', x, y+2.4, z, 6.8, 4.8, 6.8)
    m.cyl('silver', x, y+4.85, z, 2.1, 0.35, 20)
    m.box('steel_dark', x, y+5.05, z, 3.2, 0.18, 0.7)
    m.box('steel_dark', x, y+5.05, z, 0.7, 0.18, 3.2)

def led0805(m, x, z, mat='led_red', y=0.8):
    m.box(mat, x, y+0.45, z, 1.6, 0.9, 0.9)
    m.box('silver', x-0.95, y+0.3, z, 0.35, 0.5, 0.9)
    m.box('silver', x+0.95, y+0.3, z, 0.35, 0.5, 0.9)

def resistor(m, x, z, y=0.8):
    m.box('passive', x, y+0.4, z, 1.6, 0.8, 0.85)
    m.box('silver', x-0.95, y+0.3, z, 0.35, 0.5, 0.85)
    m.box('silver', x+0.95, y+0.3, z, 0.35, 0.5, 0.85)

def pins(m, labels, z, W):
    n = len(labels)
    xs = [-(n-1)*2.54/2 + i*2.54 for i in range(n)]
    header_pins(m, xs, z, y_top=0.8, pin_len=7.0)
    return xs

def pin_labels(labels, z, W):
    n = len(labels)
    return [(-(n-1)*2.54/2 + i*2.54, z-3.4, t, 1.7, 90)
            for i, t in enumerate(labels)]

# ------------------------------------------------------------------ parts
def sw420():
    W, L = 14.0, 32.0; m = Mesh(); hot = []
    pl = ['DO', 'GND', 'VCC']
    labels = pin_labels(pl, L/2-2.2, W) + [(-4.5, 8.5, 'PWR-LED', 1.5, 90),
                                           (4.5, 8.5, 'DO-LED', 1.5, 90),
                                           (0, -3, 'SW-420', 2.0, 90)]
    mm, tex = board(m, W, L, labels, holes=[(0, 6.5, 1.6)])
    # blue vibration switch cylinder lying along z at far end
    m.cyl('blue_plastic', 0, 3.6, -11.5, 2.8, 10.5, 24, axis='z')
    m.cyl('hole', 0, 3.6, -16.6, 0.9, 0.4, 14, axis='z')
    m.tube('silver', [(-1.2, 3.2, -16.4), (-1.6, 1.2, -15.2), (-1.6, 0.8, -13.5)], 0.32)
    m.tube('silver', [(1.2, 3.2, -16.4), (1.6, 1.2, -15.2), (1.6, 0.8, -13.5)], 0.32)
    H(hot, 'sw420', 'SW-420 震动开关（蓝色圆柱）',
      '常闭型：静止导通，震动时内部滚珠/弹簧瞬时断开。须竖直或按厂商方向安装，灵敏度与方向有关。', 0, 10, -11.5)
    pot(m, 1.2, 1.8)
    H(hot, 'pot', '灵敏度电位器（103 / 10kΩ）',
      '蓝色 3362 型可调电阻，顺/逆时针调比较器阈值；调到 DO-LED 临界闪烁附近再回退一点。', 1.2, 8, 1.8)
    soic8(m, -3.4, -6.0)
    H(hot, 'lm393', 'LM393 比较器',
      '把震动开关状态与电位器阈值比较，输出数字 DO；不是模拟量，没有 AO。', -3.4, 4.5, -6.0)
    resistor(m, -3.8, -9); resistor(m, 3.8, -9); resistor(m, 4.2, 3.5)
    led0805(m, -3.6, 9.0, 'led_red'); led0805(m, 3.6, 9.0, 'led_green')
    H(hot, 'leds', 'PWR / DO 指示灯', '电源灯常亮；DO 灯随震动触发变化，调试时先看它再接 MCU。', 0, 4, 10.5)
    pins(m, pl, L/2-2.2, W)
    H(hot, 'pins', '3 针接口 DO / GND / VCC',
      '3.3–5V 供电（以板上丝印为准）；DO 接 MCU 数字输入/外部中断，震动是瞬时脉冲，建议中断+消抖。', 0, 9, L/2-2.2)
    H(hot, 'back', '背面', '背面为焊点与走线；安装孔 Ø3.2mm 左右，固定时勿让板面受力弯曲误触发。', 0, -4, 0, 'back')
    return m, mm, tex, hot, [W, L]

def ldr():
    W, L = 14.0, 32.0; m = Mesh(); hot = []
    pl = ['AO', 'DO', 'GND', 'VCC']
    labels = pin_labels(pl, L/2-2.2, W) + [(0, -4, 'LDR', 2.2, 90),
                                           (-4.6, 8.5, 'PWR', 1.5, 90),
                                           (4.6, 8.5, 'DO', 1.5, 90)]
    mm, tex = board(m, W, L, labels, holes=[(0, 6.5, 1.6)])
    # GL5528 photoresistor: upright disc on two leads, squiggle face up-front
    for dx in (-1.9, 1.9):
        m.tube('silver', [(dx, 0.8, -11.5), (dx, 6.5, -11.5)], 0.3)
    m.cyl('white', 0, 8.6, -11.5, 2.7, 1.5, 24, axis='z')
    # orange serpentine trace on the face
    pts = []
    for i in range(5):
        x = -1.8 + i*0.9
        pts += [(x, 7.6 if i % 2 == 0 else 9.6, -12.35),
                (x, 9.6 if i % 2 == 0 else 7.6, -12.35)]
    m.tube('orange', pts, 0.22, seg=6)
    H(hot, 'ldr', '光敏电阻 GL5528（蛇形面）',
      '光越强阻值越小；蛇形面朝向光源。无极性。AO 是分压模拟量，不是 lux，须自己标定。', 0, 13, -11.5)
    pot(m, 1.2, 1.8)
    H(hot, 'pot', '阈值电位器', '只调 DO 数字输出的翻转光照阈值，不改变 AO 分压曲线。', 1.2, 8, 1.8)
    soic8(m, -3.4, -6.0)
    H(hot, 'lm393', 'LM393 比较器', '比较分压电压与电位器阈值，输出 DO；AO 直接引出分压点。', -3.4, 4.5, -6.0)
    resistor(m, 4.2, -8); resistor(m, 4.2, 3.5)
    led0805(m, -3.8, 9.0, 'led_red'); led0805(m, 3.8, 9.0, 'led_green')
    H(hot, 'leds', 'PWR / DO 指示灯', '遮光/照光时看 DO 灯翻转，确认阈值方向（多数板光强 DO 为低，以实测为准）。', 0, 4, 10.5)
    pins(m, pl, L/2-2.2, W)
    H(hot, 'pins', '4 针接口 AO / DO / GND / VCC',
      'AO 接 ADC 读相对光强，DO 接数字口做光控开关；针序批次间可能不同，以板上丝印为准。', 0, 9, L/2-2.2)
    H(hot, 'back', '背面', '背面焊点与走线；注意与无比较器的 3 针 KY-018 光敏板区分，本模型为 LM393 4 针版。', 0, -4, 0, 'back')
    return m, mm, tex, hot, [W, L]

def comparator(name, head, head_name, head_desc, pl, W=14.0, L=32.0,
               pot_xy=(1.2, 1.8), chip_xy=(-3.4, -6.0)):
    m = Mesh(); hot = []
    labels = pin_labels(pl, L/2-2.2, W) + [(0, -4, name, 2.0, 90)]
    mm, tex = board(m, W, L, labels, holes=[(0, 6.5, 1.6)] if W <= 16 else [])
    head(m)
    H(hot, 'head', head_name, head_desc, 0, 12, -11)
    pot(m, *pot_xy)
    H(hot, 'pot', '灵敏度/阈值电位器', '调比较器阈值；调到指示灯临界翻转附近再回退。', pot_xy[0], 8, pot_xy[1])
    soic8(m, *chip_xy)
    H(hot, 'lm393', 'LM393 比较器', '模拟量与阈值比较输出 DO；AO 为原始模拟量（若引出）。', chip_xy[0], 4.5, chip_xy[1])
    resistor(m, W/2-2.6, -8); resistor(m, W/2-2.6, 3.5)
    led0805(m, -W/2+3.2, 10.5, 'led_red'); led0805(m, W/2-3.2, 10.5, 'led_green')
    H(hot, 'leds', 'PWR / DO 指示灯', '先看 DO 灯确认触发方向，再接 MCU。', 0, 4, 10.5)
    pins(m, pl, L/2-2.2, W)
    H(hot, 'pins', f"{len(pl)} 针接口 {' / '.join(pl)}",
      '针序批次间可能不同，以板上丝印为准；供电电压以规格为准。', 0, 9, L/2-2.2)
    H(hot, 'back', '背面', '背面焊点与走线示意。', 0, -4, 0, 'back')
    return m, mm, tex, hot, [W, L]

def flame():
    def head(m):
        for dx in (-1.27, 1.27):
            m.tube('silver', [(dx, 0.8, -11.5), (dx, 4.5, -11.5)], 0.3)
        m.cyl('black_plastic', 0, 7.5, -11.5, 2.6, 6.0, 20)
        m.cyl('glass_dark', 0, 10.8, -11.5, 2.2, 1.2, 20)
    return comparator('FLAME', head, '红外火焰探头（黑色圆头）',
        '感应 760–1100nm 红外，圆头朝向火源；对阳光/白炽灯也会响应，不能当烟雾报警器。',
        ['AO', 'DO', 'GND', 'VCC'])

def sound():
    def head(m):
        m.cyl('silver', 0, 3.0, -11.5, 3.0, 4.4, 24)
        m.cyl('hole', 0, 5.25, -11.5, 0.8, 0.15, 12)
        m.cyl('black_plastic', 0, 0.9, -11.5, 3.2, 0.8, 24)
    return comparator('SOUND', head, '驻极体咪头（银色圆柱）',
        '拾音孔朝外；AO 是声压包络/波形模拟量，不是分贝计，DO 为阈值触发。',
        ['AO', 'GND', 'VCC', 'DO'])

def mq(label):
    def make():
        def head(m):
            m.cyl('black_plastic', 0, 1.6, -10.5, 6.4, 1.8, 24)
            m.cyl('silver', 0, 6.2, -10.5, 5.9, 7.6, 28)
            for i in range(3):
                m.cyl('steel_dark', 0, 3.6+i*2.6, -10.5, 6.0, 0.35, 28)
            m.cyl('steel_dark', 0, 10.1, -10.5, 5.9, 0.3, 28)
        return comparator(label, head, f'{label} 气敏元件（金属网罩圆柱）',
            '5V 加热型气敏传感器，须预热数分钟再读数；AO 只作趋势/阈值指示，未标定不能报 ppm。',
            ['VCC', 'GND', 'DO', 'AO'], W=22.0, L=32.0,
            pot_xy=(4.5, -0.5), chip_xy=(-5.5, -3.5))
    return make

def rain():
    # control board + separate rain plate with interdigitated traces
    m, mm, tex, hot, dims = comparator(
        'RAIN', lambda m: m.box('green_terminal', 0, 2.6, -11.5, 7.5, 3.6, 5.0),
        '雨滴板接线端子', '接独立雨滴感应板两线；感应板走线遇水导通改变分压，AO 随湿润面积变化。',
        ['AO', 'DO', 'GND', 'VCC'])
    # rain plate beside board
    plate = pcb_texture(20, 40, base=(20, 90, 60), traces_seed=3, px_per_mm=18)
    for i in range(9):
        pass
    from PIL import ImageDraw
    d = ImageDraw.Draw(plate)
    Wp, Hp = plate.size
    for i in range(10):
        y = 30 + i*(Hp-60)//9
        d.line([20, y, Wp-20, y], fill=(210, 180, 90), width=7)
        x = 20 if i % 2 == 0 else Wp-20
        d.line([x, y, x, y+(Hp-60)//9], fill=(210, 180, 90), width=7)
    mm['rain_plate'] = {'tex': 2, 'rough': 0.5, 'metal': 0.2}
    tex.append(plate)
    m.box('rain_plate', 24, 0, -2, 20, 1.6, 40)
    m.tube('red', [(2, 3.5, -11.5), (12, 5, -14), (20, 2, -16)], 0.45)
    m.tube('dark', [(-2, 3.5, -11.5), (10, 4, -8), (20, 2, -10)], 0.45)
    H(hot, 'plate', '雨滴感应板（叉指走线）',
      '裸露叉指铜箔遇水导通；长期通电易电解腐蚀，宜间歇供电并定期擦净。', 24, 6, -2)
    return m, mm, tex, hot, [48, 40]

def hall():
    W, L = 15.0, 26.0; m = Mesh(); hot = []
    pl = ['S', '+', '-']
    labels = pin_labels(pl, L/2-2.2, W) + [(0, -2, 'HALL', 2.0, 90)]
    mm, tex = board(m, W, L, labels)
    # TO-92 hall sensor upright at far end
    for dx in (-2.54, 0, 2.54):
        m.tube('silver', [(dx, 0.8, -9.5), (dx, 5.0, -9.5)], 0.3)
    m.cyl('black_plastic', 0, 7.6, -9.5, 2.6, 5.2, 18)
    m.box('black_plastic', 0, 7.6, -8.2, 5.2, 5.2, 1.4)
    H(hot, 'hall', '霍尔元件（TO-92 黑色半圆）',
      '平面朝向磁铁；A3144 为开关型（磁场够强翻转），49E 为线性型（输出随磁场变），下单分清。', 0, 12.5, -9.5)
    resistor(m, 3.8, -2); led0805(m, -3.8, 2, 'led_red')
    H(hot, 'led', '指示灯与限流电阻', '开关型触发时指示灯变化；线性型以 S 脚模拟电压为准。', 0, 4, 0)
    pins(m, pl, L/2-2.2, W)
    H(hot, 'pins', '3 针接口 S / + / -',
      'S 为信号输出，+ 接 3.3–5V（以规格为准），- 接地；针序以板上丝印为准。', 0, 9, L/2-2.2)
    H(hot, 'back', '背面', '背面焊点与走线示意。', 0, -4, 0, 'back')
    return m, mm, tex, hot, [W, L]

BUILDERS = {
    'sw420-vibration-sensor': (sw420, 'SW-420 模块典型版 32×14mm（卡片实拍核对：蓝色震动圆柱/103电位器/LM393/DO-GND-VCC）'),
    'ldr-sensor-module': (ldr, 'LM393 光敏模块典型版 32×14mm（GL5528+电位器+LM393+AO/DO/GND/VCC；与3针KY-018区分）'),
    'flame-sensor-module': (flame, '火焰传感器模块典型版 32×14mm（红外探头+电位器+LM393）'),
    'sound-sensor-module': (sound, '声音传感器模块典型版 32×14mm（驻极体咪头+电位器+LM393）'),
    'mq2-gas-sensor': (mq('MQ-2'), 'MQ-2 模块典型版 32×22mm（金属网罩气敏元件+电位器+LM393）'),
    'mq135-air-sensor': (mq('MQ-135'), 'MQ-135 模块典型版 32×22mm（金属网罩气敏元件+电位器+LM393）'),
    'rain-sensor-module': (rain, '雨滴模块典型版：控制板32×14mm+独立叉指感应板（LM393）'),
    'hall-sensor-module': (hall, '霍尔模块典型版 26×15mm（TO-92霍尔元件+指示灯，S/+/-）'),
}

if __name__ == '__main__':
    models_path = os.path.join(ROOT, 'data/models.json')
    data = json.load(open(models_path))
    for slug, (fn, src) in BUILDERS.items():
        mesh, mm, tex, hot, dims = fn()
        path = os.path.join(ROOT, 'assets/models', slug + '.glb')
        write_glb(mesh, mm, tex, path,
                  {'slug': slug, 'grade': 'parametric-rebuild'})
        data['models'][slug] = {
            'file': f'assets/models/{slug}.glb',
            'bytes': os.path.getsize(path),
            'route': 'ref', 'grade': 'parametric-rebuild',
            'source': f'参数化重建（造物工坊自写，非官方渲染）：{src}；尺寸为典型版估算，针序以实物丝印为准',
            'dimsMm': dims, 'form': 'module', 'hotspots': hot,
        }
        print(slug, os.path.getsize(path), 'tris', mesh.tris_count(), 'hot', len(hot))
    json.dump(data, open(models_path, 'w'), ensure_ascii=False, indent=1)
    print('models.json updated')
