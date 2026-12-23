#!/usr/bin/env python3
"""Parametric enclosure generator — Xiaozhi desktop assistant shell (prototype).

灵感来源 / Inspiration: Claude 3D Builds 的参数化建模思路（参数驱动 +
一键导出可打印文件），本实现为自写代码，未使用其任何资产/代码。

纯标准库（argparse/json/math/struct/zipfile/zlib），无第三方依赖。
坐标系：mm，Z 向上，原点在底壳外角。底壳与上盖为两个 part；
上盖按装配姿态建模（顶板在上、定位唇下垂），打印时翻面（顶面朝下）。

结构：盒体拼装、CSG-free —— 面板按开孔边缘分段成盒体拼合，
螺丝柱为带中心孔的圆筒。所有尺寸由参数公式推导：

    effGap = gap + tolCorrection          (loose +0.3 / normal 0 / tight -0.2)
    outerL = boardL + 20 + 2*effGap + 2*wall
    outerW = boardW + 30 + 2*effGap + 2*wall
    totalH = wall + innerH + wall         (底板厚 + 壁高 + 上盖厚)

用法:
    python3 scripts/enclosure.py                      # 默认参数 -> assets/enclosure/xiaozhi/
    python3 scripts/enclosure.py --wall 2.4 --tol loose --out /tmp/enc
    python3 scripts/enclosure.py --write-data         # 同时刷新 data/enclosure.json

产出: bottom.stl / lid.stl (binary STL), enclosure.3mf (双对象),
      enclosure.glb (双材质, 上盖抬高 18mm 爆炸视图), params.json, preview.png

注意: 原型粗估，非工业认证；打印前请用切片软件复核。
"""
import argparse
import json
import math
import struct
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "assets" / "enclosure" / "xiaozhi"

# ---- 共享规格默认值（与前端内嵌默认值一致，勿单边改） ----
DEFAULTS = {
    "boardL": 62.74,   # ESP32-S3 DevKitC-1 官方尺寸
    "boardW": 25.40,
    "wall": 2.0,
    "gap": 1.0,
    "innerH": 24.0,
    "tol": "normal",
}
TOL_CORRECTIONS = {"loose": 0.3, "normal": 0.0, "tight": -0.2}
BOARD_SOURCE = "ESP32-S3 DevKitC-1 官方尺寸（Espressif PCB V1.1 layout, 62.74x25.40mm）"
PLA_DENSITY = 1.24          # g/cm^3
INFILL_FACTOR = 0.9         # 粗估假设: 3 层墙 + 15% 填充, 薄壁件接近实心
EXPLODE_MM = 18.0           # GLB/预览爆炸视图上盖抬高


# ---------------------------------------------------------------- 几何基础
def add_box(tris, x0, x1, y0, y1, z0, z1):
    """轴对齐盒体 -> 12 个外向三角形。"""
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]
    for a, b, c, d in faces:
        tris.append((v[a], v[b], v[c]))
        tris.append((v[a], v[c], v[d]))


def add_panel(tris, u0, u1, v0, v1, holes, make_box):
    """带矩形孔的平板: 按孔边缘切网格, 同行相邻实心格合并成盒体 (CSG-free)。

    holes: [(hu0, hu1, hv0, hv1), ...]; make_box(u0,u1,v0,v1) -> (x0,x1,y0,y1,z0,z1)
    """
    us = sorted({u0, u1} | {h[0] for h in holes} | {h[1] for h in holes})
    vs = sorted({v0, v1} | {h[2] for h in holes} | {h[3] for h in holes})
    us = [u for u in us if u0 - 1e-9 <= u <= u1 + 1e-9]
    vs = [v for v in vs if v0 - 1e-9 <= v <= v1 + 1e-9]
    for j in range(len(vs) - 1):
        va, vb = vs[j], vs[j + 1]
        run = None
        for i in range(len(us) - 1):
            ua, ub = us[i], us[i + 1]
            cu, cv = (ua + ub) / 2, (va + vb) / 2
            solid = not any(h[0] < cu < h[1] and h[2] < cv < h[3] for h in holes)
            if solid and run is None:
                run = ua
            if (not solid or i == len(us) - 2) and run is not None:
                end = ub if solid else ua
                if end > run:
                    add_box(tris, *make_box(run, end, va, vb))
                run = None


def add_hollow_post(tris, cx, cy, z0, z1, r_out, r_in, seg=24):
    """带中心孔圆筒（螺丝柱）: 外壁 + 内壁 + 上下环面。"""
    ring = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ca, sa = math.cos(a), math.sin(a)
        ring.append(((cx + r_out * ca, cy + r_out * sa),
                     (cx + r_in * ca, cy + r_in * sa)))
    for i in range(seg):
        (ox0, oy0), (ix0, iy0) = ring[i]
        (ox1, oy1), (ix1, iy1) = ring[(i + 1) % seg]
        ob0, ob1 = (ox0, oy0, z0), (ox1, oy1, z0)
        ot0, ot1 = (ox0, oy0, z1), (ox1, oy1, z1)
        ib0, ib1 = (ix0, iy0, z0), (ix1, iy1, z0)
        it0, it1 = (ix0, iy0, z1), (ix1, iy1, z1)
        tris += [(ob0, ob1, ot1), (ob0, ot1, ot0)]      # 外壁
        tris += [(ib0, it1, ib1), (ib0, it0, it1)]      # 内壁（反向）
        tris += [(ot0, ot1, it1), (ot0, it1, it0)]      # 顶环
        tris += [(ob0, ib1, ob1), (ob0, ib0, ib1)]      # 底环


def tri_normal(t):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
    ux, uy, uz = bx - ax, by - ay, bz - az
    vx, vy, vz = cx - ax, cy - ay, cz - az
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / ln, ny / ln, nz / ln)


def mesh_bbox(tris):
    xs = [p[0] for t in tris for p in t]
    ys = [p[1] for t in tris for p in t]
    zs = [p[2] for t in tris for p in t]
    return {"x": [min(xs), max(xs)], "y": [min(ys), max(ys)], "z": [min(zs), max(zs)],
            "size": [max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)]}


def mesh_volume_mm3(tris):
    """散度定理有向体积（拼装件重叠区会重复计, 故为粗估）。"""
    vol = 0.0
    for (ax, ay, az), (bx, by, bz), (cx, cy, cz) in tris:
        vol += (ax * (by * cz - bz * cy)
                - ay * (bx * cz - bz * cx)
                + az * (bx * cy - by * cx)) / 6.0
    return abs(vol)


# ---------------------------------------------------------------- 参数与建模
def derive(p):
    corr = TOL_CORRECTIONS[p["tol"]]
    eff_gap = p["gap"] + corr
    d = {
        "tolCorrection": corr,
        "effGap": eff_gap,
        "fitClearance": 0.3 + corr,                    # 上盖定位唇与腔壁间隙
        "outerL": p["boardL"] + 20 + 2 * eff_gap + 2 * p["wall"],
        "outerW": p["boardW"] + 30 + 2 * eff_gap + 2 * p["wall"],
        "totalH": p["wall"] + p["innerH"] + p["wall"],
        "bottomH": p["wall"] + p["innerH"],
    }
    d["cavityL"] = d["outerL"] - 2 * p["wall"]
    d["cavityW"] = d["outerW"] - 2 * p["wall"]
    return d


def build_parts(p, d):
    """返回 (bottom_tris, lid_tris, features)。上盖为装配姿态坐标。"""
    wall, inner_h = p["wall"], p["innerH"]
    L, W = d["outerL"], d["outerW"]
    z_floor, z_top = wall, wall + inner_h          # 腔底 / 底壳顶沿
    fit = d["fitClearance"]
    bottom, lid = [], []
    features = []

    # ---- 底板 ----
    add_box(bottom, 0, L, 0, W, 0, wall)
    features.append("底板 %.1fmm" % wall)

    # ---- 前壁: USB 开口 12x6 居左 ----
    usb = (14.0, 26.0, wall + 3.0, wall + 9.0)     # x0,x1,z0,z1
    add_panel(bottom, 0, L, z_floor, z_top, [usb],
              lambda u0, u1, v0, v1: (u0, u1, 0, wall, v0, v1))
    features.append("前壁 USB 开口 12x6mm（居左）")

    # ---- 后壁 / 左壁 ----
    add_box(bottom, 0, L, W - wall, W, z_floor, z_top)
    add_box(bottom, 0, wall, wall, W - wall, z_floor, z_top)

    # ---- 右壁: 散热槽 5 条 ----
    vents = []
    for i in range(5):
        vz = wall + 6.0 + i * 3.6
        vents.append((18.0, 42.0, vz, vz + 2.2))   # y0,y1,z0,z1
    add_panel(bottom, wall, W - wall, z_floor, z_top, vents,
              lambda u0, u1, v0, v1: (L - wall, L, u0, u1, v0, v1))
    features.append("右侧壁散热槽 5 条（24x2.2mm）")

    # ---- 4 个螺丝柱（M2 自攻, 中心孔 Ø1.7）----
    inset = wall + 4.5
    post_centers = [(inset, inset), (L - inset, inset),
                    (inset, W - inset), (L - inset, W - inset)]
    for cx, cy in post_centers:
        add_hollow_post(bottom, cx, cy, z_floor, z_top, 3.2, 0.85)
    features.append("螺丝柱 x4（外 Ø6.4 / 中心孔 Ø1.7, M2 自攻）")

    # ---- 板卡定位: 垫高块 + 定位筋（板靠后壁, 前区留屏幕/喇叭）----
    bx0 = wall + d["effGap"] + 3.0
    bx1 = bx0 + p["boardL"]
    by1 = W - wall - d["effGap"]
    by0 = by1 - p["boardW"]
    for px, py in [(bx0 + 4, by0 + 4), (bx1 - 10, by0 + 4),
                   (bx0 + 4, by1 - 10), (bx1 - 10, by1 - 10)]:
        add_box(bottom, px, px + 6, py, py + 6, z_floor, z_floor + 3)
    rib_z1 = z_floor + 6
    for rx0, rx1 in [(bx0 + 6, bx0 + 18), (bx1 - 18, bx1 - 6)]:   # 前长边筋 x2
        add_box(bottom, rx0, rx1, by0 - 1.4, by0 - 0.2, z_floor, rib_z1)
    add_box(bottom, bx0 - 1.4, bx0 - 0.2, by0 + 4, by0 + 14, z_floor, rib_z1)
    add_box(bottom, bx1 + 0.2, bx1 + 1.4, by0 + 4, by0 + 14, z_floor, rib_z1)
    features.append("板卡定位筋 + 垫高块 x4（板区 %.2fx%.2fmm）" % (p["boardL"], p["boardW"]))

    # ---- 上盖顶板: OLED 窗 / 喇叭槽阵列 / 拾音孔 / 螺丝过孔 ----
    holes = []
    oled = (12.0, 40.0, 11.0, 27.0)                # 28x16
    holes.append(oled)
    features.append("上盖 OLED 屏幕窗 28x16mm")
    for i in range(5):                             # 喇叭孔阵列槽 x5
        sx = 54.0 + i * 6.0
        holes.append((sx, sx + 3.0, 14.0, 38.0))
    features.append("上盖喇叭孔阵列槽 x5（3x24mm）")
    for i in range(3):                             # 拾音孔小槽 x3
        mx = 14.0 + i * 6.0
        holes.append((mx, mx + 4.0, 5.2, 6.8))
    features.append("上盖拾音孔 x3（4x1.6mm 小槽）")
    for cx, cy in post_centers:                    # 螺丝过孔（方孔近似 Ø3.4）
        holes.append((cx - 1.7, cx + 1.7, cy - 1.7, cy + 1.7))
    features.append("上盖螺丝过孔 x4（3.4mm 方孔近似 Ø3.4）")
    add_panel(lid, 0, L, 0, W, holes,
              lambda u0, u1, v0, v1: (u0, u1, v0, v1, z_top, z_top + wall))

    # ---- 上盖定位唇（前后长边两条, 避开螺丝柱）+ 卡扣凸点 ----
    rail_len_x0, rail_len_x1 = 9.0, L - 9.0
    rail_z0 = z_top - 4.5
    snap = fit + 0.35                              # 凸点干涉量
    for side in ("front", "back"):
        if side == "front":
            ry0, ry1 = wall + fit, wall + fit + 1.2
            sy0, sy1 = ry0 - snap, ry0
        else:
            ry1, ry0 = W - wall - fit, W - wall - fit - 1.2
            sy0, sy1 = ry1, ry1 + snap
        add_box(lid, rail_len_x0, rail_len_x1, ry0, ry1, rail_z0, z_top)
        for sx in (L * 0.3, L * 0.62):
            add_box(lid, sx, sx + 8, sy0, sy1, rail_z0 + 0.7, rail_z0 + 2.1)
    features.append("上盖定位唇 x2 + 卡扣凸点 x4（干涉 %.2fmm）" % snap)

    return bottom, lid, features


# ---------------------------------------------------------------- 打印校验
def print_checks(p, d, bottom, lid):
    wall = p["wall"]
    warnings, notes = [], []
    if wall < 1.2:
        warnings.append("壁厚 %.2fmm < 1.2mm 最小壁厚：FDM 易破/漏光, 请加大 --wall" % wall)
    elif wall < 1.6:
        warnings.append("壁厚 %.2fmm 偏薄（<1.6mm）: 建议 3 层墙以上或加大 --wall" % wall)
    else:
        notes.append("壁厚 %.2fmm >= 1.2mm 最小壁厚, OK" % wall)
    notes.append("悬垂/桥接提示: 上盖 OLED 窗边（28mm 跨度）与 USB 开口上沿（12mm）、"
                 "散热槽上沿为桥接面 —— 上盖翻面（顶面朝下）打印可免支撑；"
                 "底壳开口上沿桥接 12mm 一般可直打, 垂丝明显时开局部支撑")
    notes.append("公差档位 %s: 间隙修正 %+.1fmm, 有效间隙 effGap=%.2fmm, "
                 "上盖定位唇配合间隙 %.2fmm（loose 更松/易装, tight 更紧/卡扣更牢, "
                 "首打建议 normal 试配）"
                 % (p["tol"], d["tolCorrection"], d["effGap"], d["fitClearance"]))
    if d["fitClearance"] < 0.15:
        warnings.append("配合间隙仅 %.2fmm: 打印涨缩可能导致上盖装不上, 建议 loose 档试打"
                        % d["fitClearance"])
    vol_b = mesh_volume_mm3(bottom) / 1000.0
    vol_l = mesh_volume_mm3(lid) / 1000.0
    grams = (vol_b + vol_l) * PLA_DENSITY * INFILL_FACTOR
    notes.append("估算体积: 底壳 %.1fcm3 + 上盖 %.1fcm3 = %.1fcm3; "
                 "PLA(%.2fg/cm3) 按 3 层墙+15%%填充(有效系数 %.2f)粗估耗材约 %.1fg"
                 % (vol_b, vol_l, vol_b + vol_l, PLA_DENSITY, INFILL_FACTOR, grams))
    notes.append("粗估非工业认证: 拼装几何重叠区体积重复计、未做强度/热仿真, "
                 "打印前请在切片软件复核尺寸与支撑")
    return {"warnings": warnings, "notes": notes,
            "volumeCm3": {"bottom": round(vol_b, 2), "lid": round(vol_l, 2),
                          "total": round(vol_b + vol_l, 2)},
            "filamentGramsPLA": round(grams, 1),
            "assumptions": {"plaDensityGCm3": PLA_DENSITY, "infillFactor": INFILL_FACTOR,
                            "infillNote": "3 层墙 + 15% 填充粗估"}}


# ---------------------------------------------------------------- 导出: STL
def write_stl(path, tris, name):
    with open(path, "wb") as f:
        header = ("binary STL %s - enclosure.py parametric prototype" % name).encode()
        f.write(header[:80].ljust(80, b"\0"))
        f.write(struct.pack("<I", len(tris)))
        for t in tris:
            n = tri_normal(t)
            f.write(struct.pack("<3f", *n))
            for vtx in t:
                f.write(struct.pack("<3f", *vtx))
            f.write(struct.pack("<H", 0))


# ---------------------------------------------------------------- 导出: 3MF
def _mf_object(oid, name, tris):
    verts, index, tris_idx = [], {}, []
    for t in tris:
        tri = []
        for vtx in t:
            key = tuple(round(c, 4) for c in vtx)
            if key not in index:
                index[key] = len(verts)
                verts.append(key)
            tri.append(index[key])
        tris_idx.append(tri)
    vxml = "".join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % v for v in verts)
    txml = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(t) for t in tris_idx)
    return ('<object id="%d" name="%s" type="model"><mesh>'
            "<vertices>%s</vertices><triangles>%s</triangles></mesh></object>"
            % (oid, name, vxml, txml))


def write_3mf(path, bottom, lid):
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="zh-CN" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             '<metadata name="Title">Xiaozhi desktop enclosure (parametric prototype)</metadata>'
             "<resources>%s%s</resources>"
             '<build><item objectid="1"/><item objectid="2"/></build></model>'
             % (_mf_object(1, "bottom", bottom), _mf_object(2, "lid", lid)))
    content_types = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                     '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                     '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                     '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                     "</Types>")
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
            "</Relationships>")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)


# ---------------------------------------------------------------- 导出: GLB
def _glb_part(tris, cx, cy):
    """mm/Z-up -> m/Y-up: (x,y,z) -> (x-cx, z, -(y-cy)) * 0.001, 逐面法线。"""
    pos, nor, idx = [], [], []
    for t in tris:
        n = tri_normal(t)
        base = len(pos) // 3
        for (x, y, z) in t:
            pos += [(x - cx) * 0.001, z * 0.001, -(y - cy) * 0.001]
            nor += [n[0], n[2], -n[1]]
        idx += [base, base + 1, base + 2]
    return pos, nor, idx


def write_glb(path, bottom, lid, d):
    cx, cy = d["outerL"] / 2, d["outerW"] / 2
    parts = [_glb_part(bottom, cx, cy), _glb_part(lid, cx, cy)]
    bin_chunks, buffer_views, accessors = [], [], []
    offset = 0

    def add_view(data, target):
        nonlocal offset
        pad = (-len(data)) % 4
        bin_chunks.append(data + b"\0" * pad)
        buffer_views.append({"buffer": 0, "byteOffset": offset,
                             "byteLength": len(data), "target": target})
        offset += len(data) + pad
        return len(buffer_views) - 1

    meshes = []
    for mi, (pos, nor, idx) in enumerate(parts):
        pv = add_view(struct.pack("<%df" % len(pos), *pos), 34962)
        nv = add_view(struct.pack("<%df" % len(nor), *nor), 34962)
        iv = add_view(struct.pack("<%dI" % len(idx), *idx), 34963)
        xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
        accessors.append({"bufferView": pv, "componentType": 5126, "count": len(pos) // 3,
                          "type": "VEC3", "min": [min(xs), min(ys), min(zs)],
                          "max": [max(xs), max(ys), max(zs)]})
        accessors.append({"bufferView": nv, "componentType": 5126,
                          "count": len(nor) // 3, "type": "VEC3"})
        accessors.append({"bufferView": iv, "componentType": 5125,
                          "count": len(idx), "type": "SCALAR"})
        meshes.append({"name": "bottom" if mi == 0 else "lid",
                       "primitives": [{"attributes": {"POSITION": mi * 3, "NORMAL": mi * 3 + 1},
                                       "indices": mi * 3 + 2, "material": mi}]})
    gltf = {
        "asset": {"version": "2.0", "generator": "enclosure.py (parametric prototype)"},
        "scene": 0,
        "scenes": [{"nodes": [0, 1]}],
        "nodes": [{"mesh": 0, "name": "bottom"},
                  {"mesh": 1, "name": "lid",
                   "translation": [0, EXPLODE_MM * 0.001, 0]}],
        "meshes": meshes,
        "materials": [
            {"name": "bottom-teal",
             "pbrMetallicRoughness": {"baseColorFactor": [0.055, 0.62, 0.56, 1.0],
                                      "metallicFactor": 0.0, "roughnessFactor": 0.55}},
            {"name": "lid-amber",
             "pbrMetallicRoughness": {"baseColorFactor": [0.95, 0.62, 0.18, 1.0],
                                      "metallicFactor": 0.0, "roughnessFactor": 0.5}},
        ],
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": offset}],
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    bin_data = b"".join(bin_chunks)
    total = 12 + 8 + len(js) + 8 + len(bin_data)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<I4s", len(js), b"JSON"))
        f.write(js)
        f.write(struct.pack("<I4s", len(bin_data), b"BIN\0"))
        f.write(bin_data)


# ---------------------------------------------------------------- 预览 PNG
# 5x7 点阵字体（仅大写/数字/常用符号）, 每字 7 行 x 5 列, '#' 为像素
_FONT = {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#", "B": "####./#...#/#...#/####./#...#/#...#/####.",
    "C": ".####/#..../#..../#..../#..../#..../.####", "D": "####./#...#/#...#/#...#/#...#/#...#/####.",
    "E": "#####/#..../#..../####./#..../#..../#####", "F": "#####/#..../#..../####./#..../#..../#....",
    "G": ".####/#..../#..../#.###/#...#/#...#/.###.", "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    "I": ".###./..#../..#../..#../..#../..#../.###.", "J": "..###/...#./...#./...#./...#./#..#./.##..",
    "K": "#...#/#..#./#.#../##.../#.#../#..#./#...#", "L": "#..../#..../#..../#..../#..../#..../#####",
    "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#", "N": "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.", "P": "####./#...#/#...#/####./#..../#..../#....",
    "Q": ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#", "R": "####./#...#/#...#/####./#.#../#..#./#...#",
    "S": ".####/#..../#..../.###./....#/....#/####.", "T": "#####/..#../..#../..#../..#../..#../..#..",
    "U": "#...#/#...#/#...#/#...#/#...#/#...#/.###.", "V": "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    "W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#", "X": "#...#/.#.#./..#../..#../..#../.#.#./#...#",
    "Y": "#...#/#...#/.#.#./..#../..#../..#../..#..", "Z": "#####/....#/...#./..#../.#.../#..../#####",
    "0": ".###./#..##/#.#.#/##..#/#...#/#...#/.###.", "1": "..#../.##../..#../..#../..#../..#../.###.",
    "2": ".###./#...#/....#/...#./..#../.#.../#####", "3": "#####/...#./..#../...#./....#/#...#/.###.",
    "4": "...#./..##./.#.#./#..#./#####/...#./...#.", "5": "#####/#..../####./....#/....#/#...#/.###.",
    "6": "..#../.#.../#..../####./#...#/#...#/.###.", "7": "#####/....#/...#./..#../..#../..#../..#..",
    "8": ".###./#...#/#...#/.###./#...#/#...#/.###.", "9": ".###./#...#/#...#/.####/....#/...#./..#..",
    " ": "...../...../...../...../...../...../.....", ".": "...../...../...../...../...../.##../.##..",
    ",": "...../...../...../...../.##../.##../.#...", ":": "...../.##../.##../...../.##../.##../.....",
    "-": "...../...../...../#####/...../...../.....", "+": "...../..#../..#../#####/..#../..#../.....",
    "/": "....#/....#/...#./..#../.#.../#..../#....", "(": "...##/..#../.#.../.#.../.#.../..#../...##",
    ")": "##.../..#../...#./...#./...#./..#../##...", "=": "...../...../#####/...../#####/...../.....",
    "%": "##..#/##.#./...#./..#../.#.../.#.##/#..##", "'": "..#../..#../.#.../...../...../...../.....",
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = [bg] * (w * h)

    def fill_span(self, y, x0, x1, color):
        if 0 <= y < self.h:
            x0, x1 = max(0, x0), min(self.w - 1, x1)
            if x1 >= x0:
                base = y * self.w
                self.px[base + x0:base + x1 + 1] = [color] * (x1 - x0 + 1)

    def tri(self, pts, color):
        """扫描线填充（画家算法由调用方排序）。"""
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = int(math.floor(min(y0, y1, y2))), int(math.ceil(max(y0, y1, y2)))
        edges = [((x0, y0), (x1, y1)), ((x1, y1), (x2, y2)), ((x2, y2), (x0, y0))]
        for y in range(ymin, ymax + 1):
            yc = y + 0.5
            xs = []
            for (ax, ay), (bx, by) in edges:
                if (ay <= yc < by) or (by <= yc < ay):
                    xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                self.fill_span(y, int(math.ceil(min(xs))), int(math.floor(max(xs))), color)

    def line(self, p0, p1, color, thick=2):
        x0, y0 = p0
        x1, y1 = p1
        steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
        for i in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * i / steps))
            y = int(round(y0 + (y1 - y0) * i / steps))
            for dy in range(thick):
                self.fill_span(y + dy, x, x + thick - 1, color)

    def text(self, x, y, s, color, scale=2):
        cx = x
        for ch in s.upper():
            glyph = _FONT.get(ch, _FONT[" "]).split("/")
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "#":
                        for dy in range(scale):
                            self.fill_span(y + r * scale + dy,
                                           cx + c * scale, cx + c * scale + scale - 1, color)
            cx += 6 * scale
        return cx

    def save_png(self, path):
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            for c in self.px[y * self.w:(y + 1) * self.w]:
                raw += bytes(((c >> 16) & 255, (c >> 8) & 255, c & 255))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
               + chunk(b"IEND", b""))
        Path(path).write_bytes(png)


def _shade(base, k):
    r = min(255, int(((base >> 16) & 255) * k))
    g = min(255, int(((base >> 8) & 255) * k))
    b = min(255, int((base & 255) * k))
    return (r << 16) | (g << 8) | b


def render_preview(path, p, d, bottom, lid, checks):
    Wpx, Hpx = 1280, 920
    bg, ink, dim = 0xF7F3EA, 0x22303A, 0x8A94A0
    cv = Canvas(Wpx, Hpx, bg)
    L, Wd = d["outerL"], d["outerW"]
    # 等距投影: u=(x-y)cos30, v=(x+y)sin30 - z; 视向 (1,-1,1)
    cos30, sin30 = math.cos(math.radians(30)), 0.5
    scale = 4.6
    ox, oy = 600, 500

    def proj(pt):
        # 相机方向 (1,-1,1): 看见前壁(y=0)与右壁(x=L); u 沿 (x+y), v 沿 (x-y)-z
        x, y, z = pt
        return (ox + ((x - L / 2) + (y - Wd / 2)) * cos30 * scale,
                oy + ((x - L / 2) - (y - Wd / 2)) * sin30 * scale - z * scale)

    light = (-0.35, -0.55, 0.76)

    def subdiv(t, max_edge=16.0):
        """渲染专用细分: 大三角形质心深度不准会盖错面, 切小再画家排序。"""
        a, b, c = t
        edges = [math.dist(a, b), math.dist(b, c), math.dist(c, a)]
        if max(edges) <= max_edge:
            return [t]
        ab = tuple((a[i] + b[i]) / 2 for i in range(3))
        bc = tuple((b[i] + c[i]) / 2 for i in range(3))
        ca = tuple((c[i] + a[i]) / 2 for i in range(3))
        out = []
        for sub in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)):
            out += subdiv(sub, max_edge)
        return out

    draw = []
    for tris, base, dz in ((bottom, 0x14957F, 0.0), (lid, 0xF09A2E, EXPLODE_MM)):
        for big in tris:
            for t in subdiv(big):
                n = tri_normal(t)
                if n[0] - n[1] + n[2] <= 0.01:        # 背面剔除
                    continue
                moved = [(x, y, z + dz) for (x, y, z) in t]
                depth = sum(x - y + z for (x, y, z) in moved) / 3
                k = 0.45 + 0.62 * max(0.0, n[0] * light[0] + n[1] * light[1] + n[2] * light[2])
                draw.append((depth, [proj(v) for v in moved], _shade(base, k)))
    for _, pts, color in sorted(draw, key=lambda e: e[0]):
        cv.tri(pts, color)

    def wall_z(pp, dz):
        return pp["wall"] + dz

    # ---- 开口描边（让 USB / OLED 在投影里可辨）----
    def rect3(pts, color):
        for i in range(len(pts)):
            cv.line(proj(pts[i]), proj(pts[(i + 1) % len(pts)]), color, 2)

    rect3([(14, 0, wall_z(p, 3)), (26, 0, wall_z(p, 3)),
           (26, 0, wall_z(p, 9)), (14, 0, wall_z(p, 9))], 0x0A4A3E)
    lz = d["totalH"] + EXPLODE_MM
    rect3([(12, 11, lz), (40, 11, lz), (40, 27, lz), (12, 27, lz)], 0x8A5208)

    # ---- 尺寸标注（沿边方向外偏, 不穿壳体）----
    def dim_line(pa, pb, outward, label):
        a, b = proj(pa), proj(pb)
        a2 = (a[0] + outward[0] * 38, a[1] + outward[1] * 38)
        b2 = (b[0] + outward[0] * 38, b[1] + outward[1] * 38)
        cv.line(a, a2, dim, 1); cv.line(b, b2, dim, 1); cv.line(a2, b2, ink, 2)
        mx, my = (a2[0] + b2[0]) / 2 + outward[0] * 22, (a2[1] + b2[1]) / 2 + outward[1] * 22
        cv.text(int(mx) - len(label) * 9, int(my), label, ink, 3)

    dim_line((0, 0, 0), (L, 0, 0), (-sin30, cos30), "%.1f MM" % L)     # 长
    dim_line((L, 0, 0), (L, Wd, 0), (sin30, cos30), "%.1f MM" % Wd)    # 宽
    top = proj((L, Wd, d["totalH"] + EXPLODE_MM))      # 总高 (含爆炸抬高示意)
    base_pt = proj((L, Wd, 0))
    hx = base_pt[0] + 64
    cv.line((hx, base_pt[1]), (hx, top[1]), ink, 2)
    cv.line((base_pt[0], base_pt[1]), (hx + 8, base_pt[1]), dim, 1)
    cv.line((top[0], top[1]), (hx + 8, top[1]), dim, 1)
    cv.text(int(hx) + 14, int((base_pt[1] + top[1]) / 2) - 20,
            "H %.1f" % d["totalH"], ink, 3)
    cv.text(int(hx) + 14, int((base_pt[1] + top[1]) / 2) + 6,
            "(LID +18 SHOWN)", dim, 2)

    # ---- 标题与图例 ----
    cv.text(36, 30, "XIAOZHI DESKTOP ENCLOSURE", ink, 4)
    cv.text(36, 72, "PARAMETRIC PROTOTYPE - EXPLODED VIEW (LID +18MM)", dim, 2)
    cv.text(36, 186, "LID: OLED 28X16", 0xB96F14, 2)
    cv.text(36, 212, "SPEAKER SLOTS X5 / MIC X3", 0xB96F14, 2)
    cv.line((330, 196), proj((26, 19, lz)), 0xB96F14, 1)
    cv.text(36, 580, "BOTTOM: USB 12X6 (FRONT)", 0x0E6B5C, 2)
    cv.text(36, 606, "VENTS X5 / POSTS X4 (M2)", 0x0E6B5C, 2)
    cv.line((310, 588), proj((20, 0, wall_z(p, 6))), 0x0E6B5C, 1)
    lines = [
        "OUTER %.1f X %.1f X %.1f MM   BOARD %.2f X %.2f (ESP32-S3 DEVKITC-1)"
        % (L, Wd, d["totalH"], p["boardL"], p["boardW"]),
        "WALL %.1f  GAP %.1f  INNER-H %.1f  TOL %s (%+.1f)  EFF-GAP %.2f"
        % (p["wall"], p["gap"], p["innerH"], p["tol"], d["tolCorrection"], d["effGap"]),
        "PLA EST %.1fG (VOL %.1fCM3, 3 WALLS + 15%% INFILL) - ROUGH EST, NOT CERTIFIED"
        % (checks["filamentGramsPLA"], checks["volumeCm3"]["total"]),
    ]
    for i, s in enumerate(lines):
        cv.text(36, Hpx - 96 + i * 30, s, ink, 2)
    if checks["warnings"]:
        cv.text(36, Hpx - 96 - 30, "WARNING: " + checks["warnings"][0][:64], 0xC0392B, 2)
    cv.save_png(path)


# ---------------------------------------------------------------- 主流程
def generate(p, out_dir):
    d = derive(p)
    bottom, lid, features = build_parts(p, d)
    checks = print_checks(p, d, bottom, lid)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_stl(out_dir / "bottom.stl", bottom, "bottom")
    write_stl(out_dir / "lid.stl", lid, "lid")
    write_3mf(out_dir / "enclosure.3mf", bottom, lid)
    write_glb(out_dir / "enclosure.glb", bottom, lid, d)
    render_preview(out_dir / "preview.png", p, d, bottom, lid, checks)
    params = {
        "template": "xiaozhi-desktop",
        "units": "mm",
        "params": p,
        "tolCorrections": TOL_CORRECTIONS,
        "derived": {k: round(v, 4) for k, v in d.items()},
        "features": features,
        "parts": {
            "bottom": {"triangles": len(bottom), "bbox": mesh_bbox(bottom)},
            "lid": {"triangles": len(lid), "bbox": mesh_bbox(lid)},
        },
        "printChecks": checks,
        "files": ["bottom.stl", "lid.stl", "enclosure.3mf",
                  "enclosure.glb", "params.json", "preview.png"],
        "disclaimer": "参数化原型粗估，非工业认证；打印前请用切片软件复核。",
    }
    (out_dir / "params.json").write_text(
        json.dumps(params, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return d, bottom, lid, features, checks


def write_data_json(p, d, features, checks):
    """data/enclosure.json —— 前端读取的模板数据（默认值与 DEFAULTS 一致）。"""
    rel = "assets/enclosure/xiaozhi"
    data = {
        "meta": {
            "schemaVersion": 1,
            "generator": "scripts/enclosure.py",
            "units": "mm",
            "inspiration": "借鉴 Claude 3D Builds 参数化思路自写，未使用其资产/代码",
            "disclaimer": "参数化原型粗估，非工业认证；打印前请用切片软件复核。",
        },
        "templates": [{
            "id": "xiaozhi-desktop",
            "name": "小智桌面助手外壳",
            "board": {"l": p["boardL"], "w": p["boardW"], "source": BOARD_SOURCE},
            "params": dict(p),
            "tolCorrections": TOL_CORRECTIONS,
            "derived": {k: round(v, 4) for k, v in d.items()},
            "features": features,
            "files": {
                "bottomStl": rel + "/bottom.stl",
                "lidStl": rel + "/lid.stl",
                "threeMf": rel + "/enclosure.3mf",
                "glb": rel + "/enclosure.glb",
                "params": rel + "/params.json",
                "preview": rel + "/preview.png",
            },
            "printNotes": checks["warnings"] + checks["notes"],
            "estimate": {"volumeCm3": checks["volumeCm3"],
                         "filamentGramsPLA": checks["filamentGramsPLA"],
                         "assumptions": checks["assumptions"]},
        }],
    }
    path = ROOT / "data" / "enclosure.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description="小智桌面助手外壳参数化生成器（原型）")
    ap.add_argument("--board-l", type=float, default=DEFAULTS["boardL"])
    ap.add_argument("--board-w", type=float, default=DEFAULTS["boardW"])
    ap.add_argument("--wall", type=float, default=DEFAULTS["wall"])
    ap.add_argument("--gap", type=float, default=DEFAULTS["gap"])
    ap.add_argument("--inner-h", type=float, default=DEFAULTS["innerH"])
    ap.add_argument("--tol", choices=sorted(TOL_CORRECTIONS), default=DEFAULTS["tol"])
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="输出目录")
    ap.add_argument("--write-data", action="store_true",
                    help="同时刷新 data/enclosure.json（前端模板数据）")
    args = ap.parse_args(argv)
    p = {"boardL": args.board_l, "boardW": args.board_w, "wall": args.wall,
         "gap": args.gap, "innerH": args.inner_h, "tol": args.tol}
    if p["wall"] <= 0 or p["innerH"] <= 12:
        ap.error("wall 须 >0, inner-h 须 >12（散热槽/定位唇需要高度）")
    d, bottom, lid, features, checks = generate(p, args.out)
    print("outer %.2f x %.2f x %.2f mm (effGap %.2f, tol %s)"
          % (d["outerL"], d["outerW"], d["totalH"], d["effGap"], p["tol"]))
    print("bottom %d tris, lid %d tris -> %s" % (len(bottom), len(lid), args.out))
    for w in checks["warnings"]:
        print("WARNING:", w)
    print("PLA 粗估 %.1fg（体积 %.1fcm3）" % (checks["filamentGramsPLA"],
                                             checks["volumeCm3"]["total"]))
    if args.write_data:
        print("data:", write_data_json(p, d, features, checks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
