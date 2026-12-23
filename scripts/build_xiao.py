#!/usr/bin/env python3
"""XIAO ESP32S3 Sense from Seeed official KiCad PCB (V1.51, CC BY-SA 4.0):
board outline / pads / silkscreen / footprint positions parsed from the
official .kicad_pcb; component bodies approximated by footprint class.
Sense expansion board (camera/mic/microSD) is parametric on top, stacked
on the BTB connector position from the official board. Camera version:
card/spec OV3660 (OV2640 discontinued, newer batches OV5640 — same
module footprint class)."""
import math, re, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbkit import Mesh, BASE_MATS, pcb_texture, chip_texture, font
from PIL import Image, ImageDraw
from builders_param import H, mats

import os
PCB = os.path.join(os.path.dirname(__file__), '..', 'assets', 'source',
                   'xiao-esp32s3-sense', 'XIAO_ESP32S3_V1.51.kicad_pcb')

def parse_sexpr(text):
    toks = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', text)
    def parse(i=0):
        out = []
        while i < len(toks):
            t = toks[i]
            if t == '(':
                sub, i = parse(i + 1); out.append(sub)
            elif t == ')':
                return out, i + 1
            else:
                out.append(t[1:-1] if t.startswith('"') else t); i += 1
        return out, i
    return parse()[0][0]

def find_all(node, key):
    r = []
    if isinstance(node, list):
        if node and node[0] == key:
            r.append(node)
        for c in node:
            r += find_all(c, key)
    return r

def child(node, key):
    for c in node:
        if isinstance(c, list) and c and c[0] == key:
            return c
    return None

def load_board():
    root = parse_sexpr(open(PCB, encoding='utf-8').read())
    # board bbox from Edge.Cuts geometry
    pts = []
    for g in find_all(root, 'gr_line') + find_all(root, 'gr_arc') + find_all(root, 'gr_circle'):
        lay = child(g, 'layer')
        if not lay or lay[1] != 'Edge.Cuts':
            continue
        for k in ('start', 'end', 'mid', 'center'):
            c = child(g, k)
            if c:
                pts.append((float(c[1]), float(c[2])))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    bbox = (min(xs), min(ys), max(xs), max(ys))
    fps = []
    for fp in find_all(root, 'footprint'):
        at = child(fp, 'at'); lay = child(fp, 'layer')
        if not at:
            continue
        pads = []
        for p in find_all(fp, 'pad'):
            pat = child(p, 'at'); size = child(p, 'size')
            if pat and size:
                pads.append((float(pat[1]), float(pat[2]),
                             float(pat[3]) if len(pat) > 3 else 0.0,
                             float(size[1]), float(size[2])))
        texts = []
        for t in find_all(fp, 'fp_text'):
            tat = child(t, 'at'); tlay = child(t, 'layer')
            if tat and len(t) > 2:
                texts.append((t[2], float(tat[1]), float(tat[2]),
                              float(tat[3]) if len(tat) > 3 else 0.0,
                              tlay[1] if tlay else ''))
        fps.append({'name': fp[1].split(':')[-1],
                    'x': float(at[1]), 'y': float(at[2]),
                    'rot': float(at[3]) if len(at) > 3 else 0.0,
                    'layer': lay[1] if lay else 'F.Cu',
                    'pads': pads, 'texts': texts})
    silk = {'F.SilkS': [], 'B.SilkS': []}
    for g in find_all(root, 'gr_line'):
        lay = child(g, 'layer')
        if lay and lay[1] in silk:
            s, e = child(g, 'start'), child(g, 'end')
            silk[lay[1]].append(('line', float(s[1]), float(s[2]),
                                 float(e[1]), float(e[2])))
    for g in find_all(root, 'gr_text'):
        lay = child(g, 'layer'); at = child(g, 'at')
        if lay and lay[1] in silk and at:
            silk[lay[1]].append(('text', g[1], float(at[1]), float(at[2]),
                                 float(at[3]) if len(at) > 3 else 0.0))
    return bbox, fps, silk

# footprint class -> (dx, dz, height, material) in footprint local frame
def body_for(name):
    n = name.upper()
    if 'QFN56' in n: return (7, 7, 0.85, 'chip')
    if 'USB' in n: return (7.4, 8.9, 3.2, 'silver')
    if 'BTB' in n: return (7.52, 2.97, 1.14, 'dark')
    if 'U-FL' in n: return (2.6, 2.6, 1.0, 'gold')
    if n.startswith('SW'): return (2.6, 1.6, 0.9, 'silver')
    if 'LED' in n: return (1.0, 0.5, 0.45, 'led_amber')
    if 'USON' in n: return (4, 3, 0.8, 'dark')
    if 'WLCSP' in n: return (0.92, 1.16, 0.4, 'dark')
    if 'BGA' in n: return (2.2, 2.2, 0.5, 'dark')
    if n.startswith('X4'): return (1.6, 1.2, 0.4, 'silver')
    if 'L0603' in n: return (1.6, 0.8, 0.8, 'passive')
    if '0201' in n: return (0.6, 0.3, 0.3, 'cap_tan' if n[0] == 'C' else 'passive')
    if 'DFN' in n or 'PMOS' in n: return (1.0, 0.6, 0.4, 'dark')
    return None

def build():
    (x0, y0, x1, y1), fps, silk = load_board()
    W, L = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    def M(x, y):  # kicad mm -> model mm (x right, z down-board)
        return (x - cx, y - cy)
    print(f'XIAO board bbox {W:.2f} x {L:.2f} mm, {len(fps)} footprints')
    # textures with real pads + silkscreen
    def make_tex(side):
        px_mm = 36
        im = Image.new('RGB', (int(W * px_mm), int(L * px_mm)), (22, 23, 25))
        d = ImageDraw.Draw(im, 'RGBA')
        def P(x, y):
            mx, mz = M(x, y)
            return ((mx + W / 2) * px_mm, (mz + L / 2) * px_mm)
        # pads of footprints on this side (gold) + castellated edge pads
        for fp in fps:
            if (fp['layer'] == 'F.Cu') != (side == 'F'):
                continue
            rot = math.radians(fp['rot'])
            for (px_, py_, prot, dx, dz) in fp['pads']:
                gx = fp['x'] + px_ * math.cos(rot) - py_ * math.sin(rot)
                gy = fp['y'] + px_ * math.sin(rot) + py_ * math.cos(rot)
                a = rot + math.radians(prot)
                corners = []
                for sx_, sz_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    lx, ly = sx_ * dx / 2, sz_ * dz / 2
                    corners.append(P(gx + lx * math.cos(a) - ly * math.sin(a),
                                     gy + lx * math.sin(a) + ly * math.cos(a)))
                d.polygon(corners, fill=(196, 162, 92))
        for item in silk['F.SilkS' if side == 'F' else 'B.SilkS']:
            if item[0] == 'line':
                d.line([P(item[1], item[2]), P(item[3], item[4])],
                       fill=(232, 234, 232), width=2)
            else:
                _, text, tx, ty, trot = item
                f = font(30)
                t = Image.new('RGBA', (int(f.getlength(text)) + 6, 40), (0, 0, 0, 0))
                ImageDraw.Draw(t).text((3, 2), text, fill=(232, 234, 232, 255), font=f)
                if trot:
                    t = t.rotate(trot, expand=True)
                px_, py_ = P(tx, ty)
                im.paste(t, (int(px_ - t.width / 2), int(py_ - t.height / 2)), t)
        for fp in fps:
            for (text, tx, ty, trot, tlay) in fp['texts']:
                if ('F.SilkS' in tlay) != (side == 'F'):
                    continue
                if not text or text.startswith('${'):
                    continue
                rot = math.radians(fp['rot'])
                gx = fp['x'] + tx * math.cos(rot) - ty * math.sin(rot)
                gy = fp['y'] + tx * math.sin(rot) + ty * math.cos(rot)
                f = font(24)
                t = Image.new('RGBA', (int(f.getlength(text)) + 6, 34), (0, 0, 0, 0))
                ImageDraw.Draw(t).text((3, 2), text, fill=(220, 222, 220, 255), font=f)
                ang = fp['rot'] + trot
                if ang:
                    t = t.rotate(ang, expand=True)
                px_, py_ = P(gx, gy)
                im.paste(t, (int(px_ - t.width / 2), int(py_ - t.height / 2)), t)
        return im
    top_tex, bot_tex = make_tex('F'), make_tex('B')
    m = Mesh(); hot = []
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.55, 'metal': 0.05},
               'pcb_bot': {'tex': 1, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': [0.06, 0.06, 0.07, 1], 'rough': 0.6, 'metal': 0},
               'chip': {'tex': 2, 'rough': 0.45, 'metal': 0.1},
               'exp_top': {'tex': 3, 'rough': 0.55, 'metal': 0.05}})
    T = 1.0  # XIAO board ~1.0mm class
    m.rounded_prism('pcb_top', 'pcb_bot', 'pcb_edge', W, L, T, 1.2)
    ty = T / 2
    btb = None
    for fp in fps:
        body = body_for(fp['name'])
        if not body:
            continue
        dx, dz, h, mat = body
        if abs(fp['rot']) % 180 == 90:
            dx, dz = dz, dx
        mx, mz = M(fp['x'], fp['y'])
        y = ty + h / 2 if fp['layer'] == 'F.Cu' else -ty - h / 2
        if 'USB' in fp['name']:
            # USB-C shell overhangs -z edge
            m.box('silver', mx, ty + 1.6, mz, dx, 3.2, dz)
            m.box('dark', mx, ty + 1.6, mz - dz / 2 + 0.2, dx - 2.2, 1.9, 0.5)
            H(hot, 'usb', 'USB-C 接口', '供电+烧录+USB OTG，板端居中。', mx, 6.5, mz)
            continue
        m.box(mat, mx, y, mz, dx, h, dz)
        if 'QFN56' in fp['name']:
            H(hot, 'soc', 'ESP32-S3R8 主控', '双核 LX7 240MHz，8MB Flash + 8MB PSRAM。',
              mx, 4.0, mz)
        if 'BTB' in fp['name']:
            btb = (mx, mz)
        if 'U-FL' in fp['name']:
            H(hot, 'ufl', 'U.FL 天线座', '外接 2.4GHz 天线座，板载陶瓷天线在板端。',
              mx, 4.0, mz)
    # castellated edge pads (14P) visual: gold half-holes both long edges
    for side in (-1, 1):
        for i in range(7):
            z = -7.62 + i * 2.54
            m.cyl('gold', side * (W / 2 - 0.55), 0, z, 0.85, T + 0.1, seg=12, cap=False)
            m.cyl('hole', side * (W / 2 - 0.55), 0, z, 0.5, T + 0.16, seg=10, cap=False)
    H(hot, 'gpio', '两侧城堡孔 GPIO', '14 个 2.54mm 城堡孔，可贴片焊接或焊排针。',
      W / 2 - 0.6, 3.5, 0)
    # buttons are on front near USB (from footprint positions already placed)
    H(hot, 'btn', 'BOOT / RST 按键', 'USB 两侧小按键：BOOT（GPIO0）与 RST。',
      -5.8, 4.0, -8.6)
    # ---- Sense expansion board stacked on BTB ----
    exp_y = ty + 3.4          # expansion PCB centre height
    exp_cz = 2.8  # expansion covers BTB end, USB end stays exposed
    exp_tex = pcb_texture(17.8, 15.4, base=(22, 23, 25), traces_seed=71,
                          px_per_mm=30,
                          labels=[(0, 5.8, 'XIAO Sense', 1.6, 0)])
    m.rounded_prism('exp_top', 'exp_top', 'pcb_edge', 17.8, 15.4, 1.0, 1.2,
                    cy=exp_y, cz=exp_cz)
    # camera module (OV3660 class) centre-front of expansion
    cam_z = exp_cz - 2.2
    m.box('black_plastic', 0, exp_y + 1.6, cam_z, 8.5, 2.4, 8.5)
    m.cyl('black_plastic', 0, exp_y + 3.6, cam_z, 3.4, 2.2, seg=24)
    m.cyl('lens', 0, exp_y + 4.8, cam_z, 2.3, 0.5, seg=24)
    m.cyl('glass_dark', 0, exp_y + 5.05, cam_z, 1.4, 0.15, seg=20)
    H(hot, 'camera', '摄像头（OV3660）',
      'Sense 扩展板摄像头；OV2640 已停产，新批次或为 OV5640，以实物为准。',
      0, exp_y + 8.5, cam_z)
    # PDM microphone
    m.box('silver', 6.2, exp_y + 0.9, exp_cz + 4.6, 3.5, 0.9, 2.65)
    H(hot, 'mic', 'PDM 数字麦克风', '扩展板载 MSM261D3526H1CPM 类 PDM 麦克风。',
      6.2, exp_y + 4.0, exp_cz + 4.6)
    # microSD slot on expansion underside edge
    m.box('silver', -4.5, exp_y - 1.1, exp_cz + 3.4, 12.5, 1.4, 11)
    m.box('dark', -4.5, exp_y - 1.1, exp_cz + 8.9, 10, 0.8, 0.5)
    H(hot, 'sd', 'microSD 卡槽', '扩展板卡槽，存照片/录音。', -4.5, exp_y + 2.5,
      exp_cz + 6.5)
    H(hot, 'back', '背面电池焊盘', '背面 BAT+/BAT− 焊盘接 3.7V 锂电池，板载充电。',
      0, -3.5, 2, 'back')
    textures = [top_tex, bot_tex, chip_texture(['ESP32-S3', 'R8'], w=320, h=320),
                exp_tex]
    return m, mm, textures, hot, [round(W, 1), round(L, 1)]
