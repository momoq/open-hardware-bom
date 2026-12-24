#!/usr/bin/env python3
"""Core-100 supplement batch: ready-made official CAD (STEP/STL)
converted via cascadio to raw GLB (prepared outside the repo,
CORE3D_RAW_DIR), re-oriented to house frame (x width, y up, z length,
mm), decimated to distributable size, recoloured where the source is
uncoloured, plus parametric fittings the source omits (screen face,
antenna shield). Source geometry itself is untouched.
Sources/licences/grades: scripts/core3d_meta.py."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import trimesh
from glbkit import Mesh, BASE_MATS, pcb_texture
from builders_param import H, mats

RAW = os.environ.get(
    'CORE3D_RAW_DIR',
    '/home/hatch/workspace/your_files/hardware-ai-bom/core3d-batch/glb-raw')
SRC = os.environ.get(
    'CORE3D_SRC_DIR',
    '/home/hatch/workspace/your_files/hardware-ai-bom/core3d-batch/src')

SKIP = ('SILKSCREEN', 'PASTEMASK', 'SOLDERMASK', 'Logo', 'Common')


def import_glb(mesh, mats_out, path, transform, color_map,
               skip=SKIP, decimate_above=60):
    """transform: (N,3) raw mm -> final mm. color_map(geom_name, rgba255,
    tri_mm) -> (mat_name, mat_dict)."""
    scene = trimesh.load(path)
    if isinstance(scene, trimesh.Trimesh):
        scene = trimesh.Scene(scene)
    basis = transform(np.array([[0., 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]]))
    rot = np.stack([basis[1] - basis[0], basis[2] - basis[0],
                    basis[3] - basis[0]], axis=1)
    det = np.linalg.det(rot)
    for node in scene.graph.nodes_geometry:
        T, gname = scene.graph[node]
        if any(gname.startswith(s) for s in skip):
            continue
        g = scene.geometry[gname]
        v = trimesh.transformations.transform_points(g.vertices, T) * 1000.0
        faces = np.asarray(g.faces)
        if len(faces) > decimate_above:
            # tiered: big shells/boards keep shape, small passives cap hard
            if len(faces) > 4000:
                target = max(900, int(len(faces) * 0.22))
            elif len(faces) > 900:
                target = max(270, int(len(faces) * 0.30))
            elif len(faces) > 240:
                target = 72
            else:
                target = 36
            try:
                dg = trimesh.Trimesh(vertices=v, faces=faces, process=False)
                dg = dg.simplify_quadric_decimation(face_count=target)
                v, faces = np.asarray(dg.vertices), np.asarray(dg.faces)
            except Exception:
                pass
        v = transform(v)
        tris = v[faces]
        fc = None
        vis = g.visual
        if vis.kind == 'face' and vis.face_colors is not None \
                and len(vis.face_colors) == len(g.faces) \
                and len(faces) == len(g.faces):
            fc = np.asarray(vis.face_colors)
        elif getattr(vis, 'material', None) is not None:
            base = getattr(vis.material, 'baseColorFactor', None)
            if base is not None:
                fc = np.tile(np.asarray(base) * 255, (len(faces), 1))
        if fc is None:
            fc = np.tile(np.array([160, 160, 160, 255]), (len(faces), 1))
        fn = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        vn = np.zeros_like(v)
        for k in range(3):
            np.add.at(vn, faces[:, k], fn)
        normals = vn @ rot.T
        nl = np.linalg.norm(normals, axis=1)
        nl[nl == 0] = 1
        normals = normals / nl[:, None]
        groups = {}
        for i in range(len(tris)):
            name, mdict = color_map(gname, fc[i], tris[i])
            if name not in mats_out:
                mats_out[name] = mdict
            groups.setdefault(name, []).append(i)
        for name, idx in groups.items():
            idx = np.asarray(idx)
            sub_faces = faces[idx]
            if det < 0:  # mirror transform: flip winding
                sub_faces = sub_faces[:, [0, 2, 1]]
            # indexed append (shared vertices keep GLB compact)
            used, remap = np.unique(sub_faces, return_inverse=True)
            g = mesh._g(name)
            base = len(g['pos'])
            for vi in used:
                g['pos'].append(tuple(float(c) / 1000 for c in v[vi]))
                g['norm'].append(tuple(float(c) for c in normals[vi]))
                g['uv'].append((0, 0))
            g['idx'] += [int(base + i) for i in remap.ravel()]


def keep_color(prefix):
    def f(gname, rgba, tri):
        key = f"{prefix}_{int(rgba[0])}_{int(rgba[1])}_{int(rgba[2])}"
        return key, {'color': [rgba[0] / 255, rgba[1] / 255, rgba[2] / 255, 1],
                     'rough': 0.5, 'metal': 0.25}
    return f


def solid(name, rgb, rough=0.5, metal=0.05):
    return name, {'color': [rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, 1],
                  'rough': rough, 'metal': metal}


# ------------------------------------------------------------ Camera Module 3
def pi_camera_3():
    m = Mesh(); hot = []; mm = mats()
    # raw: x 0..23.9, y 0..25 (board), z -7.7 lens .. 2.6 connector.
    # final: lens faces +y, connector on back.
    def xf(v):
        return np.stack([v[:, 1] - 12.5, -v[:, 2], v[:, 0] - 11.95], axis=1)
    def cmap(gname, rgba, tri):
        if gname.startswith('ATMEL'):      # lens barrel (misnamed in STEP)
            return solid('lens_barrel', (18, 18, 22), 0.4, 0.2)
        if gname.startswith('FCI'):        # FPC connector, back
            return solid('fpc_conn', (196, 198, 200), 0.5, 0.1)
        if gname.startswith('HIROSE'):
            return solid('dark', (30, 30, 34))
        if gname.startswith('Dielectric'):
            return solid('pcb_green', (14, 92, 46), 0.55)
        return keep_color('cam')(gname, rgba, tri)
    import_glb(m, mm, f'{RAW}/pi-camera-3.glb', xf, cmap,
               skip=SKIP + ('Dielectric',))
    holes = [(-9.5, -9.5, 1.6), (9.5, -9.5, 1.6), (-9.5, 9.5, 1.6),
             (9.5, 9.5, 1.6)]
    top = pcb_texture(25, 23.9, base=(14, 92, 46), holes=holes,
                      labels=[(0, -10, 'Camera Module 3', 2.2, 0)],
                      traces_seed=83)
    mm['pcb_top'] = {'tex': 0, 'rough': 0.55, 'metal': 0.05}
    mm['pcb_edge'] = {'color': [0.05, 0.32, 0.16, 1], 'rough': 0.6,
                      'metal': 0}
    m.rounded_prism('pcb_top', 'pcb_top', 'pcb_edge', 25, 23.9, 0.9, 2.5,
                    cy=-0.45)
    textures = [top]
    # lens glass
    m.cyl('lens', 0, 7.55, 2.45, 3.1, 0.5, seg=28)
    H(hot, 'lens', 'IMX708 镜头（标准版）',
      '12MP IMX708，自动对焦，标准版视场约 66°（广角版 120° 为另一 SKU）。官方 STEP 标准版。',
      0, 10, 2.45)
    H(hot, 'board', '25×24mm 板体',
      '四角 M2 安装孔；与 Pi 5/Zero 用 22pin 排线、与 Pi 4 用 15pin 排线。',
      -9, 3, -8)
    H(hot, 'fpc', 'FPC 排线接口（背面）',
      '背面 22pin FPC 座；排线为散件未建模。', 0, -4.5, 8.8, 'back')
    return m, mm, textures, hot, [25.0, 23.9]


# ------------------------------------------------------------ Pico W / Pico 2
def _pico(raw_file, chip_name, chip_desc, shield=False):
    m = Mesh(); hot = []; mm = mats()
    if 'pico-2' in raw_file:
        # raw: x -10.5..10.5, y -25.5..26.8 (USB at +y), z -0.1..3.7
        def xf(v):
            return np.stack([v[:, 0], v[:, 2] - 0.5, -(v[:, 1] - 0.65)], axis=1)
    else:
        # raw: x 0..21, y 0..52.3 (USB at +y), z -1..2.7
        def xf(v):
            return np.stack([v[:, 0] - 10.5, v[:, 2] - 0.5,
                             -(v[:, 1] - 25.5)], axis=1)
    def cmap(gname, rgba, tri):
        c = tri.mean(axis=0)
        if gname.startswith(('Dielectric', 'rpi_pico2_PCB')):
            return solid('pcb_green', (16, 96, 48), 0.55)
        if 'SHIELD' in gname or 'TONEPARTS' in gname:
            return solid('silver', (204, 209, 217), 0.3, 0.9)
        if gname.startswith(('FCI', 'Fusion')) and c[2] < -20:
            return solid('silver', (190, 195, 200), 0.35, 0.85)  # USB-C/micro
        return keep_color('pico')(gname, rgba, tri)
    import_glb(m, mm, f'{RAW}/{raw_file}', xf, cmap,
               skip=SKIP + ('Dielectric', 'rpi_pico2_PCB', 'Fusion_2'))
    holes = []
    for i in range(20):
        z = -22.86 + i * 2.54
        holes += [(-8.89, z, 0.8), (8.89, z, 0.8)]
    top = pcb_texture(21, 51, base=(16, 96, 48), holes=holes,
                      labels=[(0, 18, 'Raspberry Pi', 2.6, 90)],
                      traces_seed=89)
    mm['pcb_top'] = {'tex': 0, 'rough': 0.55, 'metal': 0.05}
    mm['pcb_edge'] = {'color': [0.05, 0.32, 0.16, 1], 'rough': 0.6,
                      'metal': 0}
    m.rounded_prism('pcb_top', 'pcb_top', 'pcb_edge', 21, 51, 1.0, 2.0,
                    cy=-0.5)
    if shield:
        # Pico 2 W: official STEP is the Pico 2 board; antenna shield
        # can补建 per card photo (top end, USB side).
        m.box('silver', 0, 1.6, -19.5, 12.5, 2.2, 11)
        m.box('dark', 0, 2.75, -19.5, 11, 0.15, 9.5)
        H(hot, 'wifi', 'Wi-Fi/蓝牙屏蔽罩（补建）',
          '官方 STEP 为 Pico 2 无线版同板型文件、缺天线凸起；屏蔽罩按卡片实拍补建，位置为近似。',
          0, 5, -19.5)
    H(hot, 'usb', 'USB 接口', 'micro-USB 供电/烧录，BOOTSEL 按键在旁。',
      0, 5, -24.5)
    H(hot, 'soc', chip_name, chip_desc, 0, 4.5, -2)
    H(hot, 'gpio', '2×20 排针孔（ castellated）',
      '两侧 40 孔半孔焊盘，可焊排针或贴片；排针为散件未建模。', -10.5, 3, 4)
    H(hot, 'back', '背面', '背面为走线与测试点。', 0, -3.5, 6, 'back')
    return m, mm, [top], hot, [21.0, 51.0]


def pico_w():
    return _pico('pico-w.glb', 'RP2040 + CYW43439',
                 'RP2040 双核 M0+，CYW43439 提供 2.4GHz Wi-Fi/蓝牙（屏蔽罩下）。')


def pico_2():
    return _pico('pico-2.glb', 'RP2350',
                 'RP2350 双核 Cortex-M33/RISC-V 可切换，520KB SRAM，4MB Flash，无无线。')


def pico_2w():
    return _pico('pico-2.glb', 'RP2350 + CYW43439',
                 'RP2350 + CYW43439 Wi-Fi/蓝牙；板型与 Pico 2 相同。',
                 shield=True)


# ------------------------------------------------------------ Arduino Uno R4 WiFi
def uno_r4():
    m = Mesh(); hot = []; mm = mats()
    # raw: x -2..68.6 (length), y 0..53.3 (width), z -3.4..11.1
    def xf(v):
        return np.stack([v[:, 1] - 26.65, v[:, 2] - 0.8,
                         v[:, 0] - 33.3], axis=1)
    def cmap(gname, rgba, tri):
        if gname.endswith('1.1.1'):        # board slab
            return solid('pcb_teal', (0, 92, 110), 0.55)
        if 'Header' in gname or tuple(rgba[:3]) == (1, 100, 203):
            return solid('black_plastic', (18, 18, 20), 0.55)
        return keep_color('uno')(gname, rgba, tri)
    import_glb(m, mm, f'{RAW}/uno-r4.glb', xf, cmap)
    H(hot, 'soc', 'Renesas RA4M1',
      'Cortex-M4 48MHz，256KB Flash/32KB SRAM；WiFi 版另有 ESP32-S3 做无线协处理。',
      2, 6, -2)
    H(hot, 'usb', 'USB-C 接口', 'USB-C 供电/烧录，5V 桶式电源口在旁。',
      -18, 8, -30)
    H(hot, 'led', '12×8 LED 矩阵',
      '板载 96 颗红色 LED 矩阵（Uno R4 标志）。', 8, 5, 14)
    H(hot, 'headers', 'Arduino 排母',
      '与 Uno 盾板兼容的排母布局，3.3V/5V 双电源轨。', 24, 9, 0)
    H(hot, 'back', '背面', '背面为走线与安装孔。', 0, -4, 0, 'back')
    return m, mm, [], hot, [53.3, 68.6]


# ------------------------------------------------------------ ESP32-S3-BOX-3
def box_3():
    m = Mesh(); hot = []; mm = mats()
    white = lambda g, r, t: solid('shell_white', (238, 239, 240), 0.42)
    # top case raw: x -33..33, y -30.5..30.5, z -2..8.1 (screen frame)
    # bottom raw: x -33..33, y -18..-7.8, z -30.5..30.5 (rotated frame)
    # dock raw: x -9.7..60.8, y -8.9..41, z -10.5..28.6
    # Compose upright: screen faces +z, y up. Main unit 66 wide x 61 tall.
    def xf_top(v):
        return np.stack([v[:, 0], v[:, 1] + 30.5, v[:, 2] + 2], axis=1)
    def xf_bot(v):
        return np.stack([v[:, 0], v[:, 2] + 30.5, -(v[:, 1] + 7.8)], axis=1)
    import_glb(m, mm, f'{RAW}/box3-top.glb', xf_top, white)
    import_glb(m, mm, f'{RAW}/box3-bottom.glb', xf_bot, white)
    # screen face补建 inside frame opening (2.4in 320x240)
    m.box('glass_dark', 0, 36, 9.6, 52, 42, 1.2)
    m.box('screen', 0, 37, 10.25, 48, 36, 0.2)
    m.cyl('dark', 0, 10.5, 10.2, 4.2, 0.8, seg=24, axis='z')  # home button
    # dock: stand under unit, tilted back slightly in card photo; keep axis
    def xf_dock(v):
        return np.stack([v[:, 0] - 25.5, v[:, 2] + 10.5, v[:, 1] - 16],
                        axis=1)
    # dock imported separately then shifted down via second transform pass:
    # (geometry is large; place by bounds measured at build time below)
    dock = Mesh(); dmm = dict(mm)
    import_glb(dock, dmm, f'{RAW}/box3-dock.glb', xf_dock, white)
    mm.update(dmm)
    # merge dock tris shifted so its top meets unit bottom (y=0)
    ys = [p[1] for g in dock.groups.values() for p in g['pos']]
    dy = -max(ys) + 2
    for name, g in dock.groups.items():
        tris = []
        pos = g['pos']; idx = g['idx']
        for i in range(0, len(idx), 3):
            tris.append([(pos[idx[i + k]][0] * 1000,
                          pos[idx[i + k]][1] * 1000 + dy,
                          pos[idx[i + k]][2] * 1000 - 6) for k in range(3)])
        m.add_tris(name, tris)
    H(hot, 'screen', '2.4寸触摸屏',
      '320×240 SPI 触摸屏（红圈为触摸区）；屏面为补建，壳体为乐鑫官方 STEP。',
      0, 44, 13)
    H(hot, 'mic', '双麦克风阵列',
      'ESP32-S3-WROOM-1（16MB Flash+16MB PSRAM），双数字麦 + 扬声器，语音唤醒。',
      -24, 58, 12)
    H(hot, 'btn', '功能键', '正面主页键 + 侧面功能键，USB-C 供电/调试。',
      0, 10.5, 13)
    H(hot, 'dock', 'DOCK 扩展底座',
      '金手指扩展：USB/IO/Pmod 引出；套件另含 SENSOR/BRACKET/BREAD 配件。',
      0, -14, 16)
    H(hot, 'back', '背面', '背面为扬声器孔与扩展接口。', 0, 36, -6, 'back')
    return m, mm, [], hot, [66.0, 61.0]


# ------------------------------------------------------------ M5Stack CoreS3
def cores3():
    m = Mesh(); hot = []; mm = mats()
    stl = trimesh.load(f'{SRC}/cores3.stl')
    parts = stl.split(only_watertight=False)
    # assembled shells sit at origin: top y -4.3..11.2, bottom -20.3..-3.3
    shells = [p for p in parts
              if abs(p.bounds[0][0] + 27) < 0.5 and abs(p.bounds[1][0] - 27) < 0.5]
    for p in shells:
        dg = p.simplify_quadric_decimation(
            face_count=max(1200, int(len(p.faces) * 0.22)))
        v = np.asarray(dg.vertices); f = np.asarray(dg.faces)
        # raw: x/z = 54x54 footprint, y = height -20.3..11.2
        tris = np.stack([v[:, 0], v[:, 1] + 20.3, v[:, 2]], axis=1)[f]
        m.add_tris('shell_black', tris)
    mm['shell_black'] = {'color': [0.08, 0.08, 0.09, 1],
                         'rough': 0.45, 'metal': 0.05}
    # screen face补建 on top (2in IPS touch)
    m.box('glass_dark', 0, 31.6, 0, 46, 0.8, 46)
    m.box('screen', 0, 32.05, -1, 40, 0.2, 40)
    H(hot, 'screen', '2寸 IPS 触摸屏',
      '320×240 IPS 电容触摸；屏面为补建，壳体为 M5Stack 官方结构 STL。',
      0, 35, -4)
    H(hot, 'cam', '摄像头 + 双麦',
      'GC0308 摄像头、双麦克风、扬声器、六轴 IMU、地磁、光距传感。',
      16, 34, 20)
    H(hot, 'bus', 'M-Bus 底座接口',
      '底部 M-Bus 排座接 Stack 模块；USB-C 供电/烧录在侧面。', 0, 4, 27)
    H(hot, 'back', '底面', '底面为 M-Bus 与电池仓（500mAh）。',
      0, -3.5, 0, 'back')
    return m, mm, [], hot, [54.0, 54.0]


BUILDERS = {
    'pi-camera-3': pi_camera_3,
    'raspberry-pi-pico-w': pico_w,
    'raspberry-pi-pico-2': pico_2,
    'raspberry-pi-pico-2w': pico_2w,
    'arduino-uno-r4': uno_r4,
    'esp32-s3-box-3': box_3,
    'm5stack-cores3': cores3,
}
