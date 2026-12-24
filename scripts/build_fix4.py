#!/usr/bin/env python3
"""Parametric rebuilds for 4 mismatched parts (2026-12-24 fix):
pi5-active-cooler / pi5-official-case / radxa-zero-s905y2 /
orange-pi-zero-2-h616. Official dims; labelled parametric-rebuild."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from glbkit import Mesh, BASE_MATS, pcb_texture, chip_texture, write_glb
from builders_param import H, mats, header_pins

ROOT = os.path.join(os.path.dirname(__file__), '..')

def cooler():
    W, L, Hh = 42.5, 63.5, 13.7  # official brief SC1148
    m = Mesh(); hot = []
    mm = mats({'alu': {'color': [0.78, 0.80, 0.83, 1], 'rough': 0.35, 'metal': 0.9}})
    # heatsink base plate + fin field (front half)
    m.box('alu', 0, 2.0, 0, W, 4.0, L)
    for i in range(14):
        z = -L/2 + 3 + i * 2.1
        m.box('alu', 0, 7.5, z, W - 4, 7.0, 0.9)
    H(hot, 'fins', '一体阳极氧化铝散热鳍片',
      '单件铝散热器，预贴导热贴贴合 SoC/RAM/PMIC。官方尺寸 63.5×42.5×13.7mm。', 0, 14, -16)
    # blower fan housing (rear half) 30x30
    m.box('black_plastic', 0, 8.5, 15, 32, 9.0, 32)
    m.cyl('dark', 0, 13.2, 15, 12.5, 1.2, seg=28)
    m.cyl('steel_dark', 0, 13.6, 15, 5.5, 1.4, seg=20)
    for i in range(9):
        a = i * 2 * math.pi / 9
        m.box('dark', math.cos(a)*9, 13.4, 15 + math.sin(a)*9, 5.5, 0.8, 2.2)
    H(hot, 'fan', '温控鼓风扇 30×30mm',
      'PWM 温控，最高 8000RPM、1.09CFM，接 Pi 5 四针风扇座。', 0, 16, 15)
    # spring push pins + screws
    for x, z in ((-17, -26), (17, 26)):
        m.cyl('white', x, 6, z, 2.2, 8, seg=14)
        m.cyl('silver', x, 10.5, z, 2.8, 1.6, seg=14)
    H(hot, 'pins', '弹簧卡扣 ×2', '对准 Pi 5 散热器专用孔按压固定，装后不建议拆除。', -17, 13, -26)
    # fan cable stub
    m.box('red', 14, 11, 29, 1.2, 1.2, 7); m.box('yellow', 15.6, 11, 29, 1.2, 1.2, 7)
    m.box('dark', 17.2, 11, 29, 1.2, 1.2, 7)
    H(hot, 'cable', '四针风扇线', '5V 供电 + PWM + 转速反馈。', 15.6, 14, 30)
    H(hot, 'back', '背面', '背面为导热贴与鳍片根部，贴合主板芯片。', 0, -4, 0, 'back')
    return m, mm, [], hot, [W, L]

def pi5_case():
    W, L, Hh = 70.3, 98.5, 33.0  # official brief SC1159
    m = Mesh(); hot = []
    mm = mats({'case_white': {'color': [0.94, 0.94, 0.93, 1], 'rough': 0.42, 'metal': 0},
               'case_red': {'color': [0.85, 0.10, 0.22, 1], 'rough': 0.42, 'metal': 0},
               'clear': {'color': [0.75, 0.80, 0.85, 0.55], 'rough': 0.2, 'metal': 0}})
    # red base tray + walls
    m.box('case_red', 0, 2, 0, W, 4, L)
    for x in (-W/2 + 2, W/2 - 2):
        m.box('case_red', x, 10, 0, 4, 12, L)
    for z in (-L/2 + 2, L/2 - 2):
        m.box('case_red', 0, 10, z, W, 12, 4)
    for i in range(6):  # base vents
        m.box('dark', -18 + i * 7.2, 4.2, 18, 3.5, 0.6, 26)
    H(hot, 'base', '红色底座', '四件套卡扣外壳之一，底部散热槽 + 硅胶脚垫。官方尺寸 98.5×70.3×33mm。', 0, 8, 30)
    # white frame with port cutouts (front edge)
    m.box('case_white', 0, 19, 0, W, 6, L)
    for x, w in ((-24, 14), (-6, 14), (13, 16)):  # USB/ethernet openings
        m.box('dark', x, 19, L/2 - 1, w, 5, 3)
    H(hot, 'frame', '白色中框', '预留 USB/网口/USB-C/HDMI 开口，免工具卡扣拆装。', 0, 24, 40)
    # clear fan assembly under lid
    m.box('clear', 0, 24.5, -6, 52, 3, 62)
    m.cyl('black_plastic', 0, 25, -6, 15, 4.5, seg=28)
    m.cyl('dark', 0, 27.5, -6, 6, 1.2, seg=20)
    H(hot, 'fan', '内置温控风扇', '接 Pi 5 四针风扇座，最高 8000RPM、2.79CFM；附 12×17×4mm 自粘散热片。', 0, 30, -6)
    # white lid, slightly domed slab + GPIO slot
    m.box('case_white', 0, 30, 0, W - 2, 5, L - 2)
    m.box('dark', -W/2 + 9, 32.6, 0, 7, 0.8, 52)
    H(hot, 'lid', '白色上盖', '可拆上盖露出风扇与 GPIO/排线槽；360° 进风缝在盖下。', 10, 35, 20)
    H(hot, 'back', '背面', '底座背面散热槽与堆叠安装特征。', 0, -4, 0, 'back')
    return m, mm, [], hot, [W, L]

def radxa_zero():
    W, L, T = 30.0, 65.0, 1.4  # Radxa docs 65x30
    m = Mesh(); hot = []
    holes = [(x, -24.13 + i * 2.54, 0.85) for i in range(20) for x in (-12.7, -10.16)]
    top = pcb_texture(W, L, base=(18, 110, 70), holes=holes, traces_seed=21,
                      labels=[(4, -14, 'Radxa Zero', 3.0, 90), (4, 6, 'S905Y2', 2.6, 90)])
    bot = pcb_texture(W, L, base=(16, 98, 62), holes=holes, traces_seed=22,
                      labels=[(0, 0, 'Radxa Zero', 2.6, 90)])
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.55, 'metal': 0.05},
               'pcb_bot': {'tex': 1, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': [0.06, 0.34, 0.20, 1], 'rough': 0.6, 'metal': 0},
               'soc': {'tex': 2, 'rough': 0.45, 'metal': 0.1}})
    m.rounded_prism('pcb_top', 'pcb_bot', 'pcb_edge', W, L, T, 3.0)
    ty = T / 2
    m.box('soc', -1, ty + 0.7, -8, 14, 1.4, 14)
    H(hot, 'soc', '晶晨 S905Y2', '四核 Cortex-A53 1.8GHz + Mali-G31；官方尺寸 65×30mm 重建。', -1, 4.5, -8)
    m.box('dark', -1, ty + 0.6, 8, 12, 1.2, 12)  # RAM/eMMC
    H(hot, 'ram', 'LPDDR4 / eMMC', '0.5–4GB LPDDR4、板载 eMMC（版本可选）。', -1, 4, 8)
    for i in range(20):
        z = -24.13 + i * 2.54
        for x in (-12.7, -10.16):
            m.cyl('hole', x, 0, z, 0.5, T + 0.06, seg=10, cap=False)
    H(hot, 'gpio', '40 针 GPIO 孔', '2×20 孔距 2.54mm，兼容树莓派 Zero 形态。', -11.4, 4, 0)
    # +x edge: microSD, USB-C x2, micro HDMI
    m.box('silver', 12.2, ty + 1.1, 25, 5.6, 2.2, 12)
    H(hot, 'sd', 'microSD 卡槽', '系统卡槽。', 12.2, 5, 25)
    for z in (13, 2):
        m.box('silver', 12.8, ty + 1.6, z, 4.4, 3.2, 9)
        m.box('dark', 14.9, ty + 1.6, z, 0.4, 1.8, 6.5)
    H(hot, 'usbc', 'USB-C ×2', 'USB 3.0 OTG + 供电口。', 12.8, 6, 7)
    m.box('silver', 12.8, ty + 1.5, -11, 4.2, 3.0, 8)
    m.box('dark', 14.9, ty + 1.5, -11, 0.4, 1.8, 5.5)
    H(hot, 'hdmi', 'Micro HDMI', '4K60 输出（官方文档口径，非 mini HDMI）。', 12.8, 6, -11)
    m.box('silver', 3, ty + 0.8, -24, 11, 1.6, 11)  # wifi shield
    H(hot, 'wifi', 'Wi-Fi/蓝牙屏蔽罩', '板载无线模块与天线区。', 3, 4.5, -24)
    H(hot, 'back', '背面', '背面焊点与测试点。', 0, -4, 0, 'back')
    return m, mm, [top, bot, chip_texture(['S905Y2', 'Amlogic'])], hot, [W, L]

def orange_zero2():
    W, L, T = 53.0, 60.0, 1.6  # official product page 53x60
    m = Mesh(); hot = []
    top = pcb_texture(W, L, base=(20, 70, 150), traces_seed=31,
                      labels=[(-14, -20, 'Orange Pi Zero 2', 3.0, 0), (-14, -14, 'H616', 2.6, 0)])
    bot = pcb_texture(W, L, base=(18, 62, 135), traces_seed=32,
                      labels=[(0, 0, 'Orange Pi Zero 2', 2.8, 0)])
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.55, 'metal': 0.05},
               'pcb_bot': {'tex': 1, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': [0.08, 0.28, 0.60, 1], 'rough': 0.6, 'metal': 0},
               'soc': {'tex': 2, 'rough': 0.45, 'metal': 0.1}})
    m.rounded_prism('pcb_top', 'pcb_bot', 'pcb_edge', W, L, T, 3.0)
    ty = T / 2
    m.box('soc', -6, ty + 0.7, 2, 14, 1.4, 14)
    H(hot, 'soc', '全志 H616', '四核 Cortex-A53 1.5GHz + Mali-G31；官方尺寸 53×60mm 重建。', -6, 4.5, 2)
    m.box('dark', 10, ty + 0.6, 8, 12, 1.2, 10)
    m.box('dark', 10, ty + 0.6, -6, 12, 1.2, 10)
    H(hot, 'ram', 'LPDDR3 1GB', '双颗内存颗粒。', 10, 4, 1)
    # RJ45 + USB-A on -z edge
    m.box('silver', -14, ty + 6.5, -23, 16, 13, 14)
    m.box('dark', -14, ty + 6.5, -30.2, 12, 9, 0.5)
    H(hot, 'rj45', '千兆 RJ45', '板载千兆以太网口。', -14, 16, -23)
    m.box('silver', 8, ty + 3.2, -25, 13, 6.4, 10)
    m.box('dark', 8, ty + 3.2, -30.2, 10, 4, 0.5)
    H(hot, 'usb', 'USB 2.0 Type-A', 'USB 主机口，另有 USB-C 供电。', 8, 10, -25)
    m.box('silver', 20, ty + 1.6, -18, 4.4, 3.2, 9)
    H(hot, 'usbc', 'USB-C 供电', '5V 供电口。', 20, 6, -18)
    # GPIO header rows both long edges
    header_pins(m, [24.5], 0)  # placeholder replaced below
    for x in (-24.5, 24.5):
        for i in range(13):
            z = -15.24 + i * 2.54
            m.box('black_plastic', x, ty + 1.25, z, 2.54, 2.5, 2.54)
            m.box('gold', x, ty + 4.5, z, 0.64, 4.0, 0.64)
    H(hot, 'gpio', '26 针 GPIO + 调试串口', '双侧排针，含 UART 调试口。', 24.5, 8, 0)
    m.box('silver', -16, ty + 0.8, 20, 12, 1.6, 12)  # wifi module
    m.cyl('gold', -22, ty + 1.2, 26, 1.6, 2.4, seg=12)
    H(hot, 'wifi', 'Wi-Fi/蓝牙 + IPEX 天线座', '双频 Wi-Fi 5 + BT 5.0，外置天线。', -16, 5, 20)
    m.box('silver', 14, ty + 1.1, 24, 12, 2.2, 5.6)  # microSD
    H(hot, 'sd', 'microSD 卡槽', '系统卡槽。', 14, 5, 24)
    H(hot, 'back', '背面', '背面焊点与丝印。', 0, -4, 0, 'back')
    return m, mm, [top, bot, chip_texture(['H616', 'Allwinner'])], hot, [W, L]

BUILDERS = {
    'pi5-active-cooler': (cooler, 'hat',
        '参数化重建：官方产品简报 SC1148 尺寸 63.5×42.5×13.7mm + 官方产品图布局。3D 重建演示，非官方渲染。'),
    'pi5-official-case': (pi5_case, 'box',
        '参数化重建：官方产品简报 SC1159 尺寸 98.5×70.3×33mm + 官方产品图布局。3D 重建演示，非官方渲染。'),
    'radxa-zero-s905y2': (radxa_zero, 'sbc',
        '参数化重建：Radxa 官方文档尺寸 65×30mm + 卡片实拍布局。3D 重建演示，非官方渲染。'),
    'orange-pi-zero-2-h616': (orange_zero2, 'sbc',
        '参数化重建：香橙派官方产品页尺寸 53×60mm + 卡片实拍布局。3D 重建演示，非官方渲染。'),
}

if __name__ == '__main__':
    mp = os.path.join(ROOT, 'data/models.json')
    data = json.load(open(mp))
    models = data['models']
    md = models if isinstance(models, dict) else {x['slug']: x for x in models}
    for slug, (fn, form, source) in BUILDERS.items():
        mesh, mm, tex, hot, dims = fn()
        out = os.path.join(ROOT, 'assets/models', slug + '.glb')
        write_glb(mesh, mm, tex, out,
                  {'slug': slug, 'grade': 'parametric-rebuild', 'source': source},
                  node_name=slug)
        entry = {'file': f'assets/models/{slug}.glb',
                 'bytes': os.path.getsize(out), 'route': 'ref',
                 'source': source, 'dimsMm': dims, 'form': form,
                 'grade': 'parametric-rebuild', 'hotspots': hot}
        if isinstance(models, dict):
            md[slug] = entry
        else:
            for i, x in enumerate(models):
                if x.get('slug') == slug:
                    models[i] = dict(entry, slug=slug); break
        print(slug, entry['bytes'], dims, len(hot), 'hotspots')
    json.dump(data, open(mp, 'w'), ensure_ascii=False, indent=1)
    print('models.json updated')
