#!/usr/bin/env python3
"""ESP32-S3 N16R8 双 USB-C 裸板样板模型（S31 标准试点）。

板型冻结依据（2026-12-23）：
- 价格册卡片 spec：N16R8（16MB Flash + 8MB PSRAM）裸板；卡片实拍
  assets/esp32-s3.jpg 为黑色双 USB-C、2x22 排针未焊（黄色排针散件）、
  模组屏蔽罩印 S3-N16R8、带 IPEX 座、RST/BOOT 按键、白色 RGB 扩散罩。
  与乐鑫 ESP32-S3-DevKitC-1（双 Micro-USB、62.74x25.40mm）不是同一块板，
  旧模型即 DevKitC-1 参考设计重建，本脚本替换之。
- 外形尺寸：同版式克隆板（YD-ESP32-S3 类）公开规格 PCB 57.15x27.94mm、
  排针 2x22 / 间距 2.54mm / 行距 25.40mm；模组 ESP32-S3-WROOM-1
  官方尺寸 18.0x25.5mm，天线端悬出板边。卡片未标注具体厂商/批次，
  串口芯片封装与丝印细节随批次有别——按诚实分级标 photo-datasheet-rebuild（照片与同版式公开规格重建），
  不标 official STEP / measured。
- 几何：PCB 圆角板框+安装孔、模组/屏蔽罩/天线/IPEX、双 USB-C 舌片与
  开口、按键、LDO、钽电容、串口芯片、RGB/指示 LED、阻容、散件排针
  针体均为真实几何；走线/丝印/焊盘/刻字走贴图。正面/背面/侧面均有结构。
坐标：mm，x 横向（-W/2..W/2），z 纵向（天线 -L/2 .. USB +L/2），y 向上，
PCB 厚 1.6mm 居中。GLB 内转米。热点 posMm 与此坐标系一致。
"""
import io, json, math, random, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, L, T = 27.94, 57.15, 1.6          # PCB 外形（同版式公开规格）
PIN_X, PIN_PITCH, PIN_N = 12.70, 2.54, 22
PIN_Z0 = -(PIN_N - 1) * PIN_PITCH / 2  # -26.67
LEFT = ['GND','3V3','EN','4','5','6','7','15','16','17','18','8','3','46',
        '9','10','11','12','13','14','5V','GND']
RIGHT = ['GND','1','TX','RX','2','42','41','40','39','38','37','36','35','0',
         '45','48','47','21','20','19','GND','VSIN']

def font(sz, bold=True):
    names = ['DejaVuSans-Bold.ttf', 'DejaVuSans.ttf'] if bold else ['DejaVuSans.ttf']
    for n in names:
        try:
            return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{n}', sz)
        except Exception:
            pass
    return ImageFont.load_default()

# ---------------- textures ----------------
TW, TH = 640, 1280
SX, SY = TW / W, TH / L
def px(x, z):
    return ((x + W / 2) * SX, (z + L / 2) * SY)

def pcb_base(seed):
    rnd = random.Random(seed)
    im = Image.new('RGB', (TW, TH), (18, 20, 22))
    d = ImageDraw.Draw(im, 'RGBA')
    # matte texture noise
    for _ in range(1800):
        x, y = rnd.randrange(TW), rnd.randrange(TH)
        v = rnd.randrange(-6, 9)
        d.point((x, y), fill=(18 + v, 20 + v, 22 + v))
    # traces: orthogonal runs with 45deg bends, slightly lighter than mask
    for _ in range(240):
        x, z = rnd.uniform(-11, 11), rnd.uniform(-27, 27)
        pts = [px(x, z)]
        for _ in range(rnd.randrange(2, 5)):
            if rnd.random() < 0.5:
                x += rnd.uniform(-7, 7)
            else:
                z += rnd.uniform(-9, 9)
            x = max(-12.6, min(12.6, x)); z = max(-27.6, min(27.6, z))
            pts.append(px(x, z))
        d.line(pts, fill=(38, 44, 46, 160), width=rnd.choice([3, 3, 4, 6]))
        ex, ey = pts[-1]
        d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=(52, 58, 58, 200))
    # ground pour hatch near edges
    for i in range(0, TW, 26):
        d.line([(i, 0), (i + 60, 90)], fill=(30, 36, 38, 90), width=2)
        d.line([(i, TH), (i + 60, TH - 90)], fill=(30, 36, 38, 90), width=2)
    return im, d

def pad_ring(d, x, z, r_mm=0.95, hole_mm=0.5):
    cx, cy = px(x, z); r, h = r_mm * SX, hole_mm * SX
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(196, 200, 204))
    d.ellipse([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78],
              fill=(150, 155, 160))
    d.ellipse([cx - h, cy - h, cx + h, cy + h], fill=(8, 9, 10))

def top_texture():
    im, d = pcb_base(20261223)
    silk = (232, 235, 233)
    # pin pads + labels (labels inboard of pads, rotated along board)
    f = font(40)
    for side, labels in ((-1, LEFT), (1, RIGHT)):
        for i, lab in enumerate(labels):
            z = PIN_Z0 + i * PIN_PITCH
            pad_ring(d, side * PIN_X, z)
            lx, ly = px(side * (PIN_X - 2.1), z)
            txt = Image.new('RGBA', (150, 52), (0, 0, 0, 0))
            td = ImageDraw.Draw(txt)
            td.text((75, 26), lab, fill=silk + (255,), font=f, anchor='mm')
            txt = txt.rotate(90 if side < 0 else -90, expand=True)
            im.paste(txt, (int(lx - txt.width / 2), int(ly - txt.height / 2)), txt)
    d = ImageDraw.Draw(im, 'RGBA')
    # mounting holes
    for x in (-11.4, 11.4):
        for z in (-25.6, 25.6):
            pad_ring(d, x, z, r_mm=1.75, hole_mm=1.05)
    # component silkscreen outlines
    def rect(x0, z0, x1, z1, wdt=4):
        a, b = px(x0, z0), px(x1, z1)
        d.rectangle([a, b], outline=silk + (210,), width=wdt)
    rect(-9.6, -28.4, 9.6, -8.6)                 # module
    rect(-5.4, -7.6, -0.2, -2.4)                 # RST
    rect(-0.4, -3.1, 4.8, 2.1)                   # BOOT
    rect(2.2, -10.6, 7.8, -5.0)                  # RGB
    rect(-9.2, 1.4, -3.4, 7.6)                   # LDO
    rect(-1.6, 10.6, 8.6, 17.4)                  # serial chip
    rect(-11.6, 20.6, -1.8, 28.4); rect(1.8, 20.6, 11.6, 28.4)  # USB-C
    # jumper pads RGB / IN-OUT
    for cx, cz, lab in ((9.3, -7.8, 'RGB'), (-9.6, 10.5, 'IN-OUT')):
        for dx in (-0.8, 0.8):
            a, b = px(cx + dx - 0.65, cz - 0.9), px(cx + dx + 0.65, cz + 0.9)
            d.rectangle([a, b], fill=(205, 180, 110, 255))
        lx, ly = px(cx, cz + 2.2)
        d.text((lx, ly), lab, fill=silk, font=font(34), anchor='mm')
    # labels
    def text(x, z, s, sz=44, rot=0):
        lx, ly = px(x, z)
        if rot:
            t = Image.new('RGBA', (560, 80), (0, 0, 0, 0))
            ImageDraw.Draw(t).text((280, 40), s, fill=silk + (255,),
                                   font=font(sz), anchor='mm')
            t = t.rotate(rot, expand=True)
            im.paste(t, (int(lx - t.width / 2), int(ly - t.height / 2)), t)
        else:
            d.text((lx, ly), s, fill=silk, font=font(sz), anchor='mm')
    text(-2.8, -1.2, 'RST', 40); text(2.2, 3.4, 'BOOT', 40)
    text(-6.7, 19.2, 'COM', 46); text(6.7, 19.2, 'USB', 46)
    text(0, 6.2, 'ESP32-S3', 52, rot=90)
    text(0, -12.5, 'N16R8', 40, rot=90)
    return im

def bottom_texture():
    im, d = pcb_base(777)
    silk = (225, 228, 226)
    for side in (-1, 1):
        for i in range(PIN_N):
            pad_ring(d, side * PIN_X, PIN_Z0 + i * PIN_PITCH)
    for x in (-11.4, 11.4):
        for z in (-25.6, 25.6):
            pad_ring(d, x, z, r_mm=1.75, hole_mm=1.05)
    # test points
    rnd = random.Random(42)
    for _ in range(46):
        pad_ring(d, rnd.uniform(-9, 9), rnd.uniform(-24, 24),
                 r_mm=0.55, hole_mm=0.28)
    # USB-OTG jumper
    for dx in (-0.8, 0.8):
        a, b = px(dx - 0.65, 15.1), px(dx + 0.65, 16.9)
        d.rectangle([a, b], fill=(205, 180, 110, 255))
    lx, ly = px(0, 18.6)
    d.text((lx, ly), 'USB-OTG', fill=silk, font=font(38), anchor='mm')
    # board name + abstract QR-like block (decorative, not a scannable code)
    lx, ly = px(0, -14)
    t = Image.new('RGBA', (700, 90), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((350, 45), 'ESP32-S3-N16R8', fill=silk + (255,),
                           font=font(58), anchor='mm')
    t = t.rotate(90, expand=True)
    im.paste(t, (int(lx - t.width / 2), int(ly - t.height / 2)), t)
    qx, qy = px(-4.5, 2.0); cell = 13
    rnd2 = random.Random(9)
    for r in range(15):
        for c in range(15):
            if rnd2.random() < 0.46:
                d.rectangle([qx + c * cell, qy + r * cell,
                             qx + (c + 1) * cell - 2, qy + (r + 1) * cell - 2],
                            fill=silk + (235,))
    return im

def shield_texture():
    im = Image.new('RGB', (768, 896), (172, 176, 180))
    d = ImageDraw.Draw(im, 'RGBA')
    rnd = random.Random(5)
    for _ in range(2600):  # brushed metal
        y = rnd.randrange(896); x = rnd.randrange(768)
        v = rnd.randrange(-14, 15)
        d.line([(x, y), (x + rnd.randrange(30, 160), y)],
               fill=(172 + v, 176 + v, 180 + v, 90), width=1)
    d.rectangle([14, 14, 753, 881], outline=(118, 122, 126), width=5)
    ink = (52, 55, 58)
    t = Image.new('RGBA', (760, 300), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
    td.text((380, 70), 'S3-N16R8', fill=ink + (255,), font=font(104), anchor='mm')
    td.text((150, 205), 'CE', fill=ink + (230,), font=font(120), anchor='mm')
    td.text((430, 205), 'FC', fill=ink + (230,), font=font(120), anchor='mm')
    t = t.rotate(90, expand=True)
    im.paste(t, (384 - t.width // 2, 448 - t.height // 2), t)
    return im

def antenna_texture():
    im = Image.new('RGB', (640, 256), (16, 18, 20))
    d = ImageDraw.Draw(im)
    # meander trace
    pts = []
    x = 40
    for i in range(9):
        y = 36 if i % 2 == 0 else 220
        pts.append((x, y)); x += 62
        pts.append((x, y))
    d.line(pts, fill=(198, 168, 96), width=15)
    d.line([(40, 128), (40, 36)], fill=(198, 168, 96), width=15)
    return im

def chip_texture(lines, w=512, h=256, bg=(24, 24, 27)):
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.ellipse([26, 26, 62, 62], outline=(150, 150, 155), width=4)
    for i, s in enumerate(lines):
        d.text((w / 2, h / 2 + (i - (len(lines) - 1) / 2) * 62), s,
               fill=(205, 208, 212), font=font(46), anchor='mm')
    return im

# ---------------- geometry ----------------
class Mesh:
    def __init__(self):
        self.groups = {}   # material -> dict(pos,norm,uv,idx)
    def _g(self, mat):
        return self.groups.setdefault(mat, {'pos': [], 'norm': [], 'uv': [], 'idx': []})
    def quad(self, mat, corners, normal, uvs=None):
        g = self._g(mat); base = len(g['pos'])
        uvs = uvs or [(0, 0), (1, 0), (1, 1), (0, 1)]
        for c, uv in zip(corners, uvs):
            g['pos'].append(tuple(v / 1000 for v in c))
            g['norm'].append(normal); g['uv'].append(uv)
        g['idx'] += [base, base + 1, base + 2, base, base + 2, base + 3]
    def box(self, mat, cx, cy, cz, dx, dy, dz, uv_top=None, uv_bot=None):
        x0, x1 = cx - dx / 2, cx + dx / 2
        y0, y1 = cy - dy / 2, cy + dy / 2
        z0, z1 = cz - dz / 2, cz + dz / 2
        u = uv_top or (0, 0, 1, 1); b = uv_bot or u
        self.quad(mat, [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)],
                  (0, 1, 0), [(u[0], u[3]), (u[2], u[3]), (u[2], u[1]), (u[0], u[1])])
        self.quad(mat, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
                  (0, -1, 0), [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])])
        self.quad(mat, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1))
        self.quad(mat, [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], (0, 0, -1))
        self.quad(mat, [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], (1, 0, 0))
        self.quad(mat, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0))
    def cyl(self, mat, cx, cy, cz, r, h, seg=20, axis='y', cap=True):
        # axis y: height along y; axis z: along z; axis x: along x
        for i in range(seg):
            a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
            def pt(a, s):
                c, sn = math.cos(a) * r, math.sin(a) * r
                if axis == 'y': return (cx + c, cy + s * h / 2, cz + sn)
                if axis == 'z': return (cx + c, cy + sn, cz + s * h / 2)
                return (cx + s * h / 2, cy + sn, cz + c)
            def nrm(a):
                c, sn = math.cos(a), math.sin(a)
                if axis == 'y': return (c, 0, sn)
                if axis == 'z': return (c, sn, 0)
                return (0, sn, c)
            g = self._g(mat); base = len(g['pos'])
            for a, s in ((a0, -1), (a1, -1), (a1, 1), (a0, 1)):
                g['pos'].append(tuple(v / 1000 for v in pt(a, s)))
                g['norm'].append(nrm(a)); g['uv'].append((0, 0))
            g['idx'] += [base, base + 1, base + 2, base, base + 2, base + 3]
        if cap:
            for s in (-1, 1):
                if axis == 'y':
                    ctr, n = (cx, cy + s * h / 2, cz), (0, s, 0)
                    ring = [(cx + math.cos(2 * math.pi * i / seg) * r,
                             cy + s * h / 2,
                             cz + math.sin(2 * math.pi * i / seg) * r) for i in range(seg)]
                elif axis == 'z':
                    ctr, n = (cx, cy, cz + s * h / 2), (0, 0, s)
                    ring = [(cx + math.cos(2 * math.pi * i / seg) * r,
                             cy + math.sin(2 * math.pi * i / seg) * r,
                             cz + s * h / 2) for i in range(seg)]
                else:
                    ctr, n = (cx + s * h / 2, cy, cz), (s, 0, 0)
                    ring = [(cx + s * h / 2,
                             cy + math.sin(2 * math.pi * i / seg) * r,
                             cz + math.cos(2 * math.pi * i / seg) * r) for i in range(seg)]
                g = self._g(mat)
                for i in range(seg):
                    base = len(g['pos'])
                    tri = [ctr, ring[i], ring[(i + 1) % seg]] if s > 0 else \
                          [ctr, ring[(i + 1) % seg], ring[i]]
                    for c in tri:
                        g['pos'].append(tuple(v / 1000 for v in c))
                        g['norm'].append(n); g['uv'].append((0.5, 0.5))
                    g['idx'] += [base, base + 1, base + 2]
    def rounded_prism(self, mat_top, mat_bot, mat_side, w, l, t, r, cy=0.0,
                      uv_scale=None):
        # rounded-rect outline in xz, extruded along y; top/bottom fan + sides
        pts = []
        for cx, cz, a0 in ((w/2-r, l/2-r, 0), (-w/2+r, l/2-r, 90),
                           (-w/2+r, -l/2+r, 180), (w/2-r, -l/2+r, 270)):
            for i in range(7):
                a = math.radians(a0 + i * 15)
                pts.append((cx + math.cos(a) * r, cz + math.sin(a) * r))
        y0, y1 = cy - t / 2, cy + t / 2
        def uv(x, z):
            return ((x + w / 2) / w, (z + l / 2) / l)
        n = len(pts)
        for i in range(n):
            x0, z0 = pts[i]; x1, z1 = pts[(i + 1) % n]
            # side
            dx, dz = x1 - x0, z1 - z0
            ln = math.hypot(dx, dz) or 1
            self.quad(mat_side, [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)],
                      (dz / ln, 0, -dx / ln))
            # top fan
            g = self._g(mat_top); base = len(g['pos'])
            for c in [(0, y1, 0), (x1, y1, z1), (x0, y1, z0)]:
                g['pos'].append(tuple(v / 1000 for v in c))
                g['norm'].append((0, 1, 0)); g['uv'].append(uv(c[0], c[2]))
            g['idx'] += [base, base + 1, base + 2]
            # bottom fan (mirrored u so text reads correctly from below)
            g = self._g(mat_bot); base = len(g['pos'])
            for c in [(0, y0, 0), (x0, y0, z0), (x1, y0, z1)]:
                g['pos'].append(tuple(v / 1000 for v in c))
                g['norm'].append((0, -1, 0))
                u, v = uv(c[0], c[2]); g['uv'].append((1 - u, v))
            g['idx'] += [base, base + 1, base + 2]

MATS = {
    'pcb_top':    {'tex': 0, 'rough': 0.58, 'metal': 0.05},
    'pcb_bottom': {'tex': 1, 'rough': 0.58, 'metal': 0.05},
    'shield':     {'tex': 2, 'rough': 0.34, 'metal': 0.88},
    'antenna':    {'tex': 3, 'rough': 0.5, 'metal': 0.35},
    'serial_chip':{'tex': 4, 'rough': 0.46, 'metal': 0.1},
    'ldo_chip':   {'tex': 5, 'rough': 0.46, 'metal': 0.1},
    'pcb_edge':   {'color': [0.05, 0.06, 0.06, 1], 'rough': 0.62, 'metal': 0.0},
    'module_pcb': {'color': [0.04, 0.05, 0.05, 1], 'rough': 0.55, 'metal': 0.05},
    'silver':     {'color': [0.80, 0.82, 0.85, 1], 'rough': 0.28, 'metal': 0.92},
    'steel_dark': {'color': [0.32, 0.34, 0.37, 1], 'rough': 0.4, 'metal': 0.85},
    'gold':       {'color': [0.85, 0.64, 0.24, 1], 'rough': 0.3, 'metal': 0.95},
    'dark':       {'color': [0.05, 0.05, 0.06, 1], 'rough': 0.5, 'metal': 0.15},
    'hole':       {'color': [0.015, 0.015, 0.018, 1], 'rough': 0.9, 'metal': 0.0},
    'white':      {'color': [0.93, 0.94, 0.92, 1], 'rough': 0.38, 'metal': 0.0},
    'yellow':     {'color': [0.98, 0.76, 0.10, 1], 'rough': 0.45, 'metal': 0.0},
    'tantalum':   {'color': [0.85, 0.48, 0.12, 1], 'rough': 0.42, 'metal': 0.1},
    'passive':    {'color': [0.10, 0.09, 0.08, 1], 'rough': 0.5, 'metal': 0.1},
    'cap':        {'color': [0.55, 0.40, 0.22, 1], 'rough': 0.5, 'metal': 0.1},
    'led_red':    {'color': [0.72, 0.07, 0.05, 1], 'rough': 0.35, 'metal': 0.0,
                   'emissive': [0.35, 0.02, 0.01]},
    'led_green':  {'color': [0.08, 0.55, 0.18, 1], 'rough': 0.35, 'metal': 0.0,
                   'emissive': [0.02, 0.28, 0.06]},
    'led_blue':   {'color': [0.08, 0.22, 0.72, 1], 'rough': 0.35, 'metal': 0.0,
                   'emissive': [0.02, 0.08, 0.35]},
}

HOTSPOTS = []
def hotspot(id_, name, desc, x, y, z, side='front'):
    HOTSPOTS.append({'id': id_, 'no': len(HOTSPOTS) + 1, 'side': side,
                     'name': name, 'desc': desc,
                     'posMm': [round(x, 2), round(y, 2), round(z, 2)]})

def build():
    m = Mesh()
    top = T / 2  # 0.8
    # PCB: rounded corners r=2.2, textured top/bottom, dark edge
    m.rounded_prism('pcb_top', 'pcb_bottom', 'pcb_edge', W, L, T, 2.2)
    # pin holes + mounting holes: dark through-tubes (visual bore) + rim
    for side in (-1, 1):
        for i in range(PIN_N):
            z = PIN_Z0 + i * PIN_PITCH
            m.cyl('hole', side * PIN_X, 0, z, 0.5, T + 0.06, seg=14, cap=False)
            m.cyl('silver', side * PIN_X, -top - 0.05, z, 0.92, 0.1, seg=14)
    for x in (-11.4, 11.4):
        for z in (-25.6, 25.6):
            m.cyl('hole', x, 0, z, 1.05, T + 0.06, seg=20, cap=False)
            m.cyl('silver', x, top + 0.04, z, 1.7, 0.08, seg=20)
            m.cyl('silver', x, -top - 0.04, z, 1.7, 0.08, seg=20)
    hotspot('holes', '安装孔 ×4',
            '四角 Ø2.1mm 安装孔（位置按实拍比例重建）；排针孔 Ø1.0mm、'
            '间距 2.54mm、行距 25.40mm。尺寸依据：同版式公开规格，'
            '批次间以实物卡尺为准。', -11.4, 2.2, -25.6)

    # ---- WROOM-1 module: substrate overhangs antenna end ----
    mod_z1, mod_z0 = -8.8, -8.8 - 25.5     # 25.5 long, antenna past board edge
    m.box('module_pcb', 0, top + 0.45, (mod_z0 + mod_z1) / 2, 18.0, 0.9, 25.5)
    # antenna meander plate on overhang
    m.box('antenna', 0, top + 0.98, mod_z0 + 3.1, 16.4, 0.16, 6.0)
    # shield can with engraved texture on top
    sh_z0, sh_z1 = mod_z0 + 6.6, mod_z1 - 0.7
    m.box('shield', 0, top + 0.9 + 1.15, (sh_z0 + sh_z1) / 2, 15.6, 2.3,
          sh_z1 - sh_z0, uv_top=(0, 0, 1, 1))
    # castellated pads along module sides + bottom edge
    for side in (-1, 1):
        for i in range(15):
            z = mod_z0 + 7.2 + i * 1.27
            if z > mod_z1 - 0.5: break
            m.box('gold', side * 8.85, top + 0.28, z, 0.9, 0.55, 0.72)
    for i in range(9):
        m.box('gold', -5.1 + i * 1.27, top + 0.28, mod_z1 - 0.2, 0.72, 0.55, 0.9)
    hotspot('module', 'ESP32-S3-WROOM-1 模组（N16R8）',
            '16MB Flash + 8MB Octal PSRAM，屏蔽罩印 S3-N16R8；模组官方'
            '尺寸 18.0×25.5mm。GPIO35/36/37 被 Octal PSRAM 占用，勿外接。'
            '来源：乐鑫模组规格 + 卡片实拍。', 0, 5.6, (sh_z0 + sh_z1) / 2)
    # IPEX (U.FL) connector beside shield, gold
    m.cyl('gold', 7.0, top + 1.35, mod_z0 + 7.6, 1.45, 1.1, seg=20)
    m.cyl('dark', 7.0, top + 1.95, mod_z0 + 7.6, 0.62, 0.25, seg=16)
    hotspot('antenna', 'PCB 天线 + IPEX 座',
            '模组天线端悬出板边（净空区勿放金属/电池）；旁有 IPEX 座，'
            '外接天线通常需改 0Ω 跳线选通，以实物丝印为准。',
            4.5, 4.4, mod_z0 + 3.2)

    # ---- RGB LED (white diffuser) + indicator LEDs ----
    m.box('white', 5.0, top + 0.65, -7.8, 5.0, 1.3, 5.0)
    m.box('dark', 5.0, top + 0.12, -7.8, 5.5, 0.24, 5.5)
    hotspot('rgb', '板载 RGB LED',
            '白色扩散罩可寻址 RGB（WS2812 类），同版式板多由 GPIO48 '
            '驱动；旁有 RGB 焊接跳线。来源：卡片实拍 + 同版式公开资料。',
            5.0, 3.4, -7.8)
    for i, mat in enumerate(('led_red', 'led_green', 'led_blue')):
        m.box(mat, -6.4 + i * 2.6, top + 0.42, 9.6, 1.6, 0.85, 0.9)
    hotspot('leds', '电源 / TX / RX 指示灯',
            '三颗小 LED：电源与串口收发指示（颜色顺序随批次）。',
            -3.8, 2.6, 9.6)

    # ---- tactile buttons RST / BOOT ----
    for cx, cz, id_, name, desc in (
            (-2.8, -5.0, 'rst', 'RST 按键', '复位按键（EN 拉低复位）。'),
            (2.2, -0.5, 'boot', 'BOOT 按键',
             'GPIO0 启动模式键：按住 BOOT 再按 RST 进入下载模式。')):
        m.box('steel_dark', cx, top + 0.75, cz, 4.6, 1.5, 4.6)
        m.cyl('dark', cx, top + 1.75, cz, 1.15, 0.55, seg=20)
        for dx in (-2.5, 2.5):
            for dz in (-1.6, 1.6):
                m.box('silver', cx + dx, top + 0.14, cz + dz, 0.9, 0.28, 0.9)
        hotspot(id_, name, desc + '来源：卡片实拍位置重建。', cx, 3.8, cz)

    # ---- LDO + tantalum + passives ----
    m.box('ldo_chip', -6.3, top + 0.85, 4.5, 3.6, 1.7, 5.2, uv_top=(0, 0, 1, 1))
    m.box('silver', -6.3, top + 0.22, 7.9, 3.2, 0.45, 1.6)   # tab
    for i in range(3):
        m.box('silver', -7.5 + i * 1.2, top + 0.16, 1.55, 0.8, 0.32, 0.9)
    m.box('tantalum', -7.6, top + 1.0, -2.6, 3.0, 2.0, 4.4)
    m.box('silver', -7.6, top + 2.02, -4.3, 3.0, 0.1, 0.9)   # polarity band
    hotspot('ldo', '5V→3.3V LDO + 钽电容',
            'USB 5V 稳压到 3.3V 给模组与外设；橙色钽电容为输出滤波。'
            '具体 LDO 型号随批次，以实物丝印为准。', -6.3, 3.6, 4.5)

    # ---- USB-to-UART chip (SOP, as in card photo) ----
    m.box('serial_chip', 3.5, top + 0.8, 14.0, 9.6, 1.6, 5.4, uv_top=(0, 0, 1, 1))
    for i in range(8):
        x = 0.1 + i * 0.98
        m.box('silver', x, top + 0.18, 11.05, 0.42, 0.36, 0.85)
        m.box('silver', x, top + 0.18, 16.95, 0.42, 0.36, 0.85)
    hotspot('uart-chip', 'USB 转串口芯片',
            'COM 口的 USB-to-UART 桥（卡片图为 SOP 封装，型号随批次，'
            '常见 CH340/CH343 类），带 DTR/RTS 自动下载电路。',
            3.5, 3.4, 14.0)
    # auto-download transistors + passives clusters
    rnd = random.Random(31)
    clusters = [(-8.5, 12.5), (-4.5, 13.5), (8.8, 8.5), (-8.8, -7.5),
                (0.5, 7.8), (8.6, 17.5), (-3.5, 17.8), (6.2, 3.2)]
    for cx, cz in clusters:
        for _ in range(4):
            x, z = cx + rnd.uniform(-1.4, 1.4), cz + rnd.uniform(-1.6, 1.6)
            rot = rnd.random() < 0.5
            m.box('passive' if rnd.random() < 0.6 else 'cap', x, top + 0.36, z,
                  1.5 if rot else 0.85, 0.72, 0.85 if rot else 1.5)
    for x, z in ((-1.2, 12.2), (8.2, 11.8)):   # SOT-23 transistors
        m.box('dark', x, top + 0.55, z, 1.7, 1.1, 2.4)

    # ---- dual USB-C: shell, opening, tongue ----
    for cx, id_, name, desc in (
            (-6.7, 'usb-com', 'COM 口 USB-C',
             '经 USB 转串口芯片：烧录与串口日志。'),
            (6.7, 'usb-native', 'USB 口 USB-C（原生）',
             'ESP32-S3 原生 USB（GPIO19/20）：OTG / Serial-JTAG 调试。')):
        cz = L / 2 - 3.4
        m.box('silver', cx, top + 1.62, cz, 9.0, 3.24, 7.6)
        m.box('steel_dark', cx, top + 3.3, cz - 1.2, 7.6, 0.22, 4.6)  # top plate seam
        # opening: dark inset + tongue at the board edge face
        m.box('hole', cx, top + 1.62, L / 2 + 0.42, 7.9, 2.35, 0.3)
        m.box('dark', cx, top + 1.62, L / 2 + 0.3, 6.6, 0.85, 0.9)
        for dx in (-3.9, 3.9):   # shell solder feet
            m.box('silver', cx + dx, top + 0.16, cz - 3.2, 1.1, 0.32, 1.6)
            m.box('silver', cx + dx, top + 0.16, cz + 3.0, 1.1, 0.32, 1.6)
        hotspot(id_, name, desc + '双 Type-C 为本板与 DevKitC-1（双 '
                'Micro-USB）的关键区别。', cx, 5.4, cz + 1.5)

    # ---- loose pin headers (bare board ships unsoldered, as in photo) ----
    for side in (-1, 1):
        hx = side * (W / 2 + 5.2)
        m.box('yellow', hx, 0.0, 0, 2.54, 2.54, PIN_N * PIN_PITCH)
        for i in range(PIN_N):
            z = PIN_Z0 + i * PIN_PITCH
            m.box('gold', hx, 4.4, z, 0.64, 6.2, 0.64)    # long pin up
            m.box('gold', hx, -2.6, z, 0.64, 2.7, 0.64)   # short pin down
    hotspot('headers', '2×22 排针（散件未焊）',
            '裸板附带两条黄色 22 针排针，需自行焊接；间距 2.54mm、'
            '行距 25.40mm，引脚丝印以板面为准（GPIO35–37 被 PSRAM 占用）。',
            -(W / 2 + 5.2), 6.4, 0)

    # ---- back side: a few real structures ----
    m.box('dark', 5.5, -top - 0.5, -18, 3.2, 1.0, 3.2)       # back component
    m.box('passive', -5.0, -top - 0.4, 6.0, 2.0, 0.8, 1.2)
    m.box('cap', -5.0, -top - 0.4, 9.0, 2.0, 0.8, 1.2)
    hotspot('back', '背面',
            '背面走线/测试点/焊盘与 USB-OTG 焊接跳线（贴图+少量器件几何）；'
            '排针焊好后焊点在此面。', 0, -3.2, 2.0, side='back')
    return m

def write_glb(mesh, textures, path):
    buf = bytearray(); views = []; accessors = []
    def add_view(data, target=None):
        while len(buf) % 4: buf.append(0)
        off = len(buf); buf.extend(data)
        v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
        if target: v['target'] = target
        views.append(v); return len(views) - 1
    def add_acc(view, ctype, count, typ, mn=None, mx=None):
        a = {'bufferView': view, 'componentType': ctype, 'count': count, 'type': typ}
        if mn is not None: a['min'] = mn; a['max'] = mx
        accessors.append(a); return len(accessors) - 1
    img_views = []
    for tex in textures:
        bio = io.BytesIO(); tex.save(bio, 'JPEG', quality=80)
        img_views.append(add_view(bio.getvalue()))
    materials, mat_index = [], {}
    for name, mt in MATS.items():
        pbr = {'roughnessFactor': mt['rough'], 'metallicFactor': mt['metal']}
        if 'tex' in mt: pbr['baseColorTexture'] = {'index': mt['tex']}
        else: pbr['baseColorFactor'] = mt['color']
        mat = {'name': name, 'pbrMetallicRoughness': pbr}
        if 'emissive' in mt: mat['emissiveFactor'] = mt['emissive']
        mat_index[name] = len(materials); materials.append(mat)
    prims = []
    for name, g in mesh.groups.items():
        # dedupe identical (pos, norm, uv) vertices to keep the GLB lean
        seen = {}; remap = []; pos_l, norm_l, uv_l = [], [], []
        for i in range(len(g['pos'])):
            key = (g['pos'][i], g['norm'][i], g['uv'][i])
            j = seen.get(key)
            if j is None:
                j = len(pos_l); seen[key] = j
                pos_l.append(g['pos'][i]); norm_l.append(g['norm'][i]); uv_l.append(g['uv'][i])
            remap.append(j)
        pos = np.array(pos_l, np.float32); norm = np.array(norm_l, np.float32)
        uv = np.array(uv_l, np.float32)
        idx = np.array([remap[i] for i in g['idx']], np.uint32)
        pa = add_acc(add_view(pos.tobytes(), 34962), 5126, len(pos), 'VEC3',
                     pos.min(0).tolist(), pos.max(0).tolist())
        na = add_acc(add_view(norm.tobytes(), 34962), 5126, len(norm), 'VEC3')
        ua = add_acc(add_view(uv.tobytes(), 34962), 5126, len(uv), 'VEC2')
        ia = add_acc(add_view(idx.tobytes(), 34963), 5125, len(idx), 'SCALAR')
        prims.append({'attributes': {'POSITION': pa, 'NORMAL': na, 'TEXCOORD_0': ua},
                      'indices': ia, 'material': mat_index[name]})
    source = ('照片与同版式公开规格重建（尺寸未经实测验证）：卡片实拍（双 USB-C N16R8 裸板）+ '
              'WROOM-1 模组官方尺寸 18.0x25.5mm + 同版式克隆板公开规格 '
              'PCB 57.15x27.94mm/排针 2x22·2.54mm；非官方 STEP、非实测，'
              '厂商/批次未标注，细节以实物为准')
    gltf = {
        'asset': {'version': '2.0',
                  'generator': 'IdeaForge procedural rebuild (esp32-s3-n16r8 sample)',
                  'extras': {'board': 'ESP32-S3 N16R8 双 USB-C 裸板（2x22，排针未焊）',
                             'source_grade': 'photo-datasheet-rebuild',
                             'source': source,
                             'note': '3D 重建演示，非官方渲染',
                             'dims_mm': [W, L, T]}},
        'scene': 0, 'scenes': [{'nodes': [0]}],
        'nodes': [{'mesh': 0, 'name': 'ESP32-S3 N16R8 dual USB-C bare board'}],
        'meshes': [{'name': 'esp32-s3-n16r8', 'primitives': prims}],
        'materials': materials,
        'textures': [{'source': i, 'sampler': 0} for i in range(len(textures))],
        'images': [{'bufferView': v, 'mimeType': 'image/jpeg'} for v in img_views],
        'samplers': [{'magFilter': 9729, 'minFilter': 9987,
                      'wrapS': 33071, 'wrapT': 33071}],
        'bufferViews': views, 'accessors': accessors,
        'buffers': [{'byteLength': len(buf)}],
        'extras': {'hotspots': HOTSPOTS, 'board_mm': [W, L, T],
                   'source_grade': 'photo-datasheet-rebuild', 'source': source},
    }
    js = json.dumps(gltf, ensure_ascii=False).encode()
    while len(js) % 4: js += b' '
    while len(buf) % 4: buf.append(0)
    total = 12 + 8 + len(js) + 8 + len(buf)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
    return total, source

def main():
    textures = [top_texture(), bottom_texture(), shield_texture(),
                antenna_texture(),
                chip_texture(['USB-UART', 'SOP-16']),
                chip_texture(['AMS1117', '3.3V'], w=384, h=512)]
    mesh = build()
    out = ROOT / 'assets' / 'models' / 'esp32-s3.glb'
    size, source = write_glb(mesh, textures, out)
    tris = sum(len(g['idx']) // 3 for g in mesh.groups.values())
    # sync models.json entry only (600 entries; never rewrite the whole set)
    doc = json.loads((ROOT / 'data' / 'models.json').read_text(encoding='utf-8'))
    doc['models']['esp32-s3'] = {
        'file': 'assets/models/esp32-s3.glb', 'bytes': size, 'route': 'ref',
        'source': source, 'dimsMm': [W, L], 'form': 'devkit',
        'grade': 'photo-datasheet-rebuild',
        'board': 'ESP32-S3 N16R8 双 USB-C 裸板（2×22，排针未焊）',
        'hotspots': HOTSPOTS}
    (ROOT / 'data' / 'models.json').write_text(
        json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'GLB {size} bytes, {tris} tris, {len(HOTSPOTS)} hotspots -> {out}')
    print(json.dumps(HOTSPOTS, ensure_ascii=False))

if __name__ == '__main__':
    main()
