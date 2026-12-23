#!/usr/bin/env python3
"""Post-process ready-made STEP conversions (cascadio GLB) into final
models: re-orient to house frame (x width, y up, z length, mm),
recolour where the source file is uncoloured / clone-variant colour,
and add parametric fittings the STEP omits (terminal, header, cable).
Source geometry itself is untouched."""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
sys.path.insert(0, __import__('os').path.dirname(__file__))
import numpy as np
import trimesh
from glbkit import Mesh, BASE_MATS, chip_texture, font
from builders_param import H, mats
from PIL import Image, ImageDraw

import os
RAW = os.environ.get('P0_RAW_DIR', '/home/hatch/workspace/your_files/hardware-ai-bom/p0-ready-3d/glb-raw')

def import_step(mesh, mats_out, path, transform, color_map):
    """transform: (N,3) raw mm -> final mm. color_map(geom_name, rgba255)
    -> (mat_name, mat_dict) or None to keep source colour."""
    scene = trimesh.load(path)
    if isinstance(scene, trimesh.Trimesh):
        scene = trimesh.Scene(scene)
    for node in scene.graph.nodes_geometry:
        T, gname = scene.graph[node]
        g = scene.geometry[gname]
        v = trimesh.transformations.transform_points(g.vertices, T) * 1000.0
        v = transform(v)
        tris = v[g.faces]
        # face colours
        fc = None
        vis = g.visual
        if vis.kind == 'face' and vis.face_colors is not None:
            fc = np.asarray(vis.face_colors)
        elif vis.kind == 'vertex' and vis.vertex_colors is not None:
            fc = np.asarray(vis.vertex_colors)[g.faces][:, 0]
        elif getattr(vis, 'material', None) is not None:
            base = getattr(vis.material, 'baseColorFactor', None)
            if base is not None:
                fc = np.tile(np.asarray(base), (len(g.faces), 1))
        if fc is None:
            fc = np.tile(np.array([160, 160, 160, 255]), (len(g.faces), 1))
        # indexed import preserving source vertices/normals (compact);
        # detect mirror transforms and flip winding to keep faces outward
        basis = transform(np.array([[0.,0,0],[1,0,0],[0,1,0],[0,0,1]]))
        det = np.linalg.det(np.stack([basis[1]-basis[0], basis[2]-basis[0],
                                      basis[3]-basis[0]], axis=1))
        rot = np.stack([basis[1]-basis[0], basis[2]-basis[0], basis[3]-basis[0]], axis=1)
        # manual vertex normals (avoid trimesh/scipy path)
        fn = np.cross(v[g.faces[:,1]]-v[g.faces[:,0]], v[g.faces[:,2]]-v[g.faces[:,0]])
        vn = np.zeros_like(v)
        for k in range(3):
            np.add.at(vn, g.faces[:,k], fn)
        normals = vn @ rot.T
        nl = np.linalg.norm(normals, axis=1); nl[nl == 0] = 1
        normals = normals / nl[:, None]
        groups = {}
        for i in range(len(tris)):
            name, mdict = color_map(gname, fc[i], tris[i])
            groups.setdefault(name, []).append(i)
            if name not in mats_out:
                mats_out[name] = mdict
        for name, idx in groups.items():
            idx = np.array(idx)
            faces = g.faces[idx]
            if det < 0:
                faces = faces[:, ::-1]
                normals_use = -normals
            else:
                normals_use = normals
            used, inv = np.unique(faces, return_inverse=True)
            grp = mesh._g(name)
            base = len(grp['pos'])
            for vi in used:
                grp['pos'].append(tuple(v[vi] / 1000))
                grp['norm'].append(tuple(normals_use[vi]))
                grp['uv'].append((0, 0))
            grp['idx'] += [base + int(j) for j in inv.reshape(-1)]
    return mesh

def keep_color(prefix):
    def f(gname, rgba, tri):
        key = f"{prefix}_{int(rgba[0])}_{int(rgba[1])}_{int(rgba[2])}"
        return key, {'color': [rgba[0]/255, rgba[1]/255, rgba[2]/255, 1],
                     'rough': 0.5, 'metal': 0.25}
    return f

# ---------------------------------------------------------------- MAX98357
def max98357():
    m = Mesh(); hot = []; mm = mats()
    def xf(v):
        return np.stack([v[:, 0] - 8.89, v[:, 2] - 0.8, v[:, 1] - 9.525], axis=1)
    def cmap(gname, rgba, tri):
        if gname.startswith('Board'):
            return 'pcb_purple', {'color': [0.34, 0.13, 0.48, 1], 'rough': 0.55, 'metal': 0.05}
        if gname.startswith('QFN'):
            return 'dark', BASE_MATS['dark']
        return keep_color('smd')(gname, rgba, tri)
    import_step(m, mm, f'{RAW}/max98357.glb', xf, cmap)
    ty = 0.8  # board top
    # green 2P screw terminal (STEP omits it; card A-version fitting)
    m.box('green_terminal', 0, ty + 4.6, 5.6, 10.4, 9.2, 7.4)
    m.box('green_terminal', 0, ty + 9.4, 5.6, 9.2, 0.8, 6.2)
    for x in (-2.54, 2.54):
        m.cyl('dark', x, ty + 9.6, 5.6, 1.55, 0.7, seg=16)       # screw holes
        m.cyl('silver', x, ty + 9.35, 5.6, 1.15, 0.5, seg=12)    # screw heads
        m.box('dark', x, ty + 2.2, 9.35, 3.4, 3.6, 0.5)          # wire entries
    H(hot, 'terminal', '绿色螺丝端子（喇叭输出）',
      'A 版标志：2P 螺丝端子接喇叭 +/−（B 版为 PH2.0，不可互换）。STEP 源文件无端子，端子为按卡片补建。',
      0, 12.5, 5.6)
    # 7-pin header row at -z end (soldered, pins down as card)
    xs = [-7.62 + i * 2.54 for i in range(7)]
    for x in xs:
        m.box('black_plastic', x, -ty - 1.25, -8.25, 2.54, 2.5, 2.54)
        m.box('gold', x, -ty - 2.5 - 2.6, -8.25, 0.64, 6.4, 0.64)
        m.cyl('silver', x, ty + 0.35, -8.25, 0.8, 0.7, seg=10)   # solder joints
    H(hot, 'gpio', '7 针排针 LRC/BCLK/DIN/GAIN/SD/GND/VIN',
      'I2S 输入侧排针，针序以板面丝印为准。', 0, 3.5, -8.25)
    H(hot, 'soc', 'MAX98357A 芯片', 'I2S 数字功放，3.2W@4Ω/5V，免耦合电容。',
      0, 3.5, -1.5)
    H(hot, 'back', '背面', '背面为排针座与走线。', 0, -4, 0, 'back')
    return m, mm, [], hot, [17.8, 19.1]

# ---------------------------------------------------------------- INMP441
def inmp441():
    m = Mesh(); hot = []; mm = mats()
    def xf(v):
        return np.stack([v[:, 0], v[:, 2] - 0.8, v[:, 1]], axis=1)
    def cmap(gname, rgba, tri):
        c = tri.mean(axis=0)
        r = math.hypot(c[0], c[2])
        if c[1] > 0.95 and abs(c[0]) < 3.4 and abs(c[2]) < 3.4:
            return 'silver', BASE_MATS['silver']          # MEMS mic can
        if c[1] > 0.95:
            return 'passive', BASE_MATS['passive']        # small passives
        if r > 5.6 and c[1] > 0.55:
            return 'gold', BASE_MATS['gold']              # edge ring / pads
        return 'pcb_black', {'color': [0.06, 0.06, 0.07, 1], 'rough': 0.55, 'metal': 0.05}
    import_step(m, mm, f'{RAW}/inmp441.glb', xf, cmap)
    # loose yellow 6-pin header beside board (as card photo)
    for i in range(6):
        z = -6.35 + i * 2.54
        m.box('yellow', 11.5, 0, z, 2.54, 2.5, 2.54)
        m.box('silver', 15.6, 0, z, 5.8, 0.64, 0.64)
        m.box('silver', 8.6, 0, z, 3.2, 0.64, 0.64)
    H(hot, 'main', 'INMP441 MEMS 麦克风', 'I2S 数字麦克风，圆形 Ø14mm 模块版（与卡片一致）。',
      0, 4.5, 0)
    H(hot, 'iface', '6 孔焊盘 + 散件排针',
      'VDD/GND/SCK/WS/SD/L/R 六孔，黄色排针为散件未焊（卡片同款）。', 11.5, 4.0, 0)
    H(hot, 'back', '背面', '背面为焊盘与走线，拾音孔在正面芯片上。', 0, -3.5, 0, 'back')
    return m, mm, [], hot, [14.0, 14.0]

# ---------------------------------------------------------------- SG90
def sg90():
    m = Mesh(); hot = []; mm = mats()
    def xf(v):
        return np.stack([v[:, 0], v[:, 2], v[:, 1] - 11.5], axis=1)
    import_step(m, mm, f'{RAW}/sg90.glb', xf, keep_color('sg'))
    # label on +x face
    lab = Image.new('RGB', (384, 320), (18, 18, 20))
    d = ImageDraw.Draw(lab)
    d.rectangle([10, 10, 373, 309], outline=(220, 200, 150), width=5)
    d.text((192, 105), 'Micro Servo', fill=(235, 220, 175), font=font(52), anchor='mm')
    d.text((192, 175), '9g', fill=(235, 220, 175), font=font(52), anchor='mm')
    d.text((192, 255), 'SG90', fill=(235, 220, 175), font=font(64), anchor='mm')
    mm['label'] = {'tex': 0, 'rough': 0.5, 'metal': 0}
    # thin label plate on both broad faces (x = +-5.9)
    for s in (1, -1):
        x = s * 5.96
        corners = [(x, 6, -2), (x, 6, 14), (x, 20, 14), (x, 20, -2)] if s > 0 else \
                  [(x, 6, 14), (x, 6, -2), (x, 20, -2), (x, 20, 14)]
        m.quad('label', corners, (s, 0, 0), [(0, 1), (1, 1), (1, 0), (0, 0)])
    # 3-wire cable from bottom + connector (STEP omits cable)
    cols = ['orange', 'red', 'brown_wire']
    for i, col in enumerate(cols):
        off = (i - 1) * 1.7
        pts = [(off, 3.5, -14.5), (off, 1.2, -19), (off + 2, 0.8, -26),
               (off + 7, 1.0, -31), (off + 13, 1.4, -33)]
        m.tube(col, pts, 0.85, seg=8)
    m.box('black_plastic', 15.5, 1.6, -33, 7.8, 3.2, 2.6)
    H(hot, 'horn', '输出轴（花键）', '9g 微型舵机输出轴，配舵盘/舵臂（散件）。',
      0, 33, 5.5)
    H(hot, 'body', '舵机本体', 'SG90 塑料齿轮，4.8–6V，扭矩约 1.8kg·cm@4.8V。',
      7.5, 16, 4)
    H(hot, 'cable', '三线引线', '橙=信号、红=电源、棕=地，JR/Futaba 插头。',
      13, 6, -30)
    return m, mm, [lab], hot, [11.8, 32.4]

# ---------------------------------------------------------------- Pi 5
def raspberry_pi_5():
    m = Mesh(); hot = []; mm = mats()
    def xf(v):
        # raw: x length 0..88, y width 0..57.6, z height; final x=width, z=length
        return np.stack([v[:, 1] - 28.0, v[:, 2], v[:, 0] - 42.5], axis=1)
    import_step(m, mm, f'{RAW}/raspberry-pi-5-final.glb', xf, keep_color('pi'))
    # hotspots calibrated after render check (see build script notes)
    H(hot, 'soc', 'BCM2712 SoC', '四核 Cortex-A76 2.4GHz，带金属散热盖。', -2, 12, -8)
    H(hot, 'gpio', '40 针 GPIO 排针', '沿长边 2×20 排针，针脚定义以官方文档为准。',
      24, 14, -6)
    H(hot, 'ports', 'USB / 千兆网口', '2×USB3 + 2×USB2 + 千兆以太网，板端一字排开。',
      0, 16, 40)
    H(hot, 'pwr', 'USB-C 供电', '5V/5A USB-C PD 供电口，与双 micro-HDMI 同侧。', -24, 10, -27)
    H(hot, 'back', '背面 microSD / PCIe', '背面 microSD 卡槽，正面 PCIe FPC 接口。',
      0, -5, 10, 'back')
    return m, mm, [], hot, [56.0, 85.0]

BUILDERS = {'max98357': max98357, 'inmp441': inmp441, 'sg90': sg90,
            'raspberry-pi-5': raspberry_pi_5}
