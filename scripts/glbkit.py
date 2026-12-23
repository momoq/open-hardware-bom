#!/usr/bin/env python3
"""Shared procedural-GLB kit for IdeaForge model rebuilds.

Coordinate convention (same as build_esp32_s3_n16r8.py sample):
mm everywhere in builder code; x = width, y = up (thickness/height),
z = length. GLB stores metres. Hotspot posMm uses the same mm frame.
Materials are named; a material may carry a texture index into the
texture list passed to write_glb, or a flat PBR colour.
"""
import io, json, math, struct
from PIL import Image, ImageDraw, ImageFont

def font(sz, bold=True):
    names = ['DejaVuSans-Bold.ttf', 'DejaVuSans.ttf'] if bold else ['DejaVuSans.ttf']
    for n in names:
        try:
            return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{n}', sz)
        except Exception:
            pass
    return ImageFont.load_default()

# name -> {color RGBA 0-1, rough, metal, emissive?, tex? (set per model)}
BASE_MATS = {
    'silver':     {'color': [0.80, 0.82, 0.85, 1], 'rough': 0.28, 'metal': 0.92},
    'steel_dark': {'color': [0.32, 0.34, 0.37, 1], 'rough': 0.40, 'metal': 0.85},
    'gold':       {'color': [0.85, 0.64, 0.24, 1], 'rough': 0.30, 'metal': 0.95},
    'copper':     {'color': [0.72, 0.45, 0.25, 1], 'rough': 0.38, 'metal': 0.9},
    'dark':       {'color': [0.05, 0.05, 0.06, 1], 'rough': 0.50, 'metal': 0.15},
    'black_plastic': {'color': [0.07, 0.07, 0.08, 1], 'rough': 0.55, 'metal': 0.0},
    'hole':       {'color': [0.015, 0.015, 0.018, 1], 'rough': 0.9, 'metal': 0.0},
    'white':      {'color': [0.93, 0.94, 0.92, 1], 'rough': 0.38, 'metal': 0.0},
    'yellow':     {'color': [0.98, 0.76, 0.10, 1], 'rough': 0.45, 'metal': 0.0},
    'green_terminal': {'color': [0.16, 0.72, 0.30, 1], 'rough': 0.45, 'metal': 0.0},
    'red':        {'color': [0.78, 0.10, 0.12, 1], 'rough': 0.45, 'metal': 0.0},
    'blue_plastic': {'color': [0.05, 0.25, 0.85, 1], 'rough': 0.35, 'metal': 0.0},
    'orange':     {'color': [0.95, 0.45, 0.08, 1], 'rough': 0.45, 'metal': 0.0},
    'brown_wire': {'color': [0.35, 0.16, 0.10, 1], 'rough': 0.6, 'metal': 0.0},
    'passive':    {'color': [0.10, 0.09, 0.08, 1], 'rough': 0.5, 'metal': 0.1},
    'cap_tan':    {'color': [0.62, 0.42, 0.20, 1], 'rough': 0.5, 'metal': 0.1},
    'tantalum':   {'color': [0.85, 0.48, 0.12, 1], 'rough': 0.42, 'metal': 0.1},
    'screen':     {'color': [0.08, 0.10, 0.28, 1], 'rough': 0.22, 'metal': 0.1},
    'glass_dark': {'color': [0.03, 0.04, 0.08, 1], 'rough': 0.15, 'metal': 0.2},
    'lens':       {'color': [0.05, 0.10, 0.30, 1], 'rough': 0.08, 'metal': 0.3},
    'led_red':    {'color': [0.72, 0.07, 0.05, 1], 'rough': 0.35, 'metal': 0.0,
                   'emissive': [0.35, 0.02, 0.01]},
    'led_green':  {'color': [0.08, 0.55, 0.18, 1], 'rough': 0.35, 'metal': 0.0,
                   'emissive': [0.02, 0.28, 0.06]},
    'led_blue':   {'color': [0.08, 0.22, 0.72, 1], 'rough': 0.35, 'metal': 0.0,
                   'emissive': [0.02, 0.08, 0.35]},
    'led_amber':  {'color': [0.85, 0.55, 0.08, 1], 'rough': 0.35, 'metal': 0.0,
                   'emissive': [0.35, 0.18, 0.01]},
}

class Mesh:
    def __init__(self):
        self.groups = {}   # material -> dict(pos,norm,uv,idx), pos in metres
    def _g(self, mat):
        return self.groups.setdefault(mat, {'pos': [], 'norm': [], 'uv': [], 'idx': []})
    def quad(self, mat, corners, normal, uvs=None):
        g = self._g(mat); base = len(g['pos'])
        uvs = uvs or [(0, 0), (1, 0), (1, 1), (0, 1)]
        for c, uv in zip(corners, uvs):
            g['pos'].append(tuple(v / 1000 for v in c))
            g['norm'].append(normal); g['uv'].append(uv)
        g['idx'] += [base, base + 1, base + 2, base, base + 2, base + 3]
    def tri(self, mat, corners, normal, uvs=None):
        g = self._g(mat); base = len(g['pos'])
        uvs = uvs or [(0, 0), (1, 0), (0, 1)]
        for c, uv in zip(corners, uvs):
            g['pos'].append(tuple(v / 1000 for v in c))
            g['norm'].append(normal); g['uv'].append(uv)
        g['idx'] += [base, base + 1, base + 2]
    def box(self, mat, cx, cy, cz, dx, dy, dz, uv_top=None, uv_bot=None, uv_front=None):
        x0, x1 = cx - dx / 2, cx + dx / 2
        y0, y1 = cy - dy / 2, cy + dy / 2
        z0, z1 = cz - dz / 2, cz + dz / 2
        u = uv_top or (0, 0, 1, 1); b = uv_bot or u; fr = uv_front or (0, 0, 1, 1)
        self.quad(mat, [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)],
                  (0, 1, 0), [(u[0], u[3]), (u[2], u[3]), (u[2], u[1]), (u[0], u[1])])
        self.quad(mat, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
                  (0, -1, 0), [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])])
        self.quad(mat, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
                  (0, 0, 1), [(fr[0], fr[1]), (fr[2], fr[1]), (fr[2], fr[3]), (fr[0], fr[3])])
        self.quad(mat, [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], (0, 0, -1))
        self.quad(mat, [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], (1, 0, 0))
        self.quad(mat, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0))
    def cyl(self, mat, cx, cy, cz, r, h, seg=20, axis='y', cap=True, r2=None):
        r2 = r if r2 is None else r2
        for i in range(seg):
            a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
            def pt(a, s):
                rr = r if s < 0 else r2
                c, sn = math.cos(a) * rr, math.sin(a) * rr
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
                rr = r if s < 0 else r2
                if axis == 'y':
                    ctr, n = (cx, cy + s * h / 2, cz), (0, s, 0)
                    ring = [(cx + math.cos(2 * math.pi * i / seg) * rr,
                             cy + s * h / 2,
                             cz + math.sin(2 * math.pi * i / seg) * rr) for i in range(seg)]
                elif axis == 'z':
                    ctr, n = (cx, cy, cz + s * h / 2), (0, 0, s)
                    ring = [(cx + math.cos(2 * math.pi * i / seg) * rr,
                             cy + math.sin(2 * math.pi * i / seg) * rr,
                             cz + s * h / 2) for i in range(seg)]
                else:
                    ctr, n = (cx + s * h / 2, cy, cz), (s, 0, 0)
                    ring = [(cx + s * h / 2,
                             cy + math.sin(2 * math.pi * i / seg) * rr,
                             cz + math.cos(2 * math.pi * i / seg) * rr) for i in range(seg)]
                g = self._g(mat)
                for i in range(seg):
                    base = len(g['pos'])
                    tri = [ctr, ring[i], ring[(i + 1) % seg]] if s > 0 else \
                          [ctr, ring[(i + 1) % seg], ring[i]]
                    for c in tri:
                        g['pos'].append(tuple(v / 1000 for v in c))
                        g['norm'].append(n); g['uv'].append((0.5, 0.5))
                    g['idx'] += [base, base + 1, base + 2]
    def prism(self, mat_top, mat_bot, mat_side, outline, t, cy=0.0, uv_box=None):
        """Extrude an xz outline (list of (x,z), CCW seen from +y) along y.
        Top/bottom are triangle fans around the centroid; outline must be
        star-convex w.r.t. centroid (boards, chassis plates: fine)."""
        xs = [p[0] for p in outline]; zs = [p[1] for p in outline]
        cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
        if uv_box:
            ux0, uz0, ux1, uz1 = uv_box
        else:
            ux0, uz0, ux1, uz1 = min(xs), min(zs), max(xs), max(zs)
        def uv(x, z):
            return ((x - ux0) / (ux1 - ux0), (z - uz0) / (uz1 - uz0))
        y0, y1 = cy - t / 2, cy + t / 2
        n = len(outline)
        for i in range(n):
            x0, z0 = outline[i]; x1, z1 = outline[(i + 1) % n]
            dx, dz = x1 - x0, z1 - z0
            ln = math.hypot(dx, dz) or 1
            self.quad(mat_side, [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)],
                      (dz / ln, 0, -dx / ln))
            self.tri(mat_top, [(cx, y1, cz), (x1, y1, z1), (x0, y1, z0)], (0, 1, 0),
                     [uv(cx, cz), uv(x1, z1), uv(x0, z0)])
            u0 = uv(x0, z0); u1 = uv(x1, z1); uc = uv(cx, cz)
            self.tri(mat_bot, [(cx, y0, cz), (x0, y0, z0), (x1, y0, z1)], (0, -1, 0),
                     [(1 - uc[0], uc[1]), (1 - u0[0], u0[1]), (1 - u1[0], u1[1])])
    def rounded_prism(self, mat_top, mat_bot, mat_side, w, l, t, r, cy=0.0, cx=0.0, cz=0.0):
        pts = []
        for ccx, ccz, a0 in ((w/2-r, l/2-r, 0), (-w/2+r, l/2-r, 90),
                             (-w/2+r, -l/2+r, 180), (w/2-r, -l/2+r, 270)):
            for i in range(7):
                a = math.radians(a0 + i * 15)
                pts.append((cx + ccx + math.cos(a) * r, cz + ccz + math.sin(a) * r))
        self.prism(mat_top, mat_bot, mat_side, pts, t, cy=cy,
                   uv_box=(cx - w/2, cz - l/2, cx + w/2, cz + l/2))
    def tube(self, mat, points, r, seg=8):
        """Polyline tube (cables) through mm points."""
        for p0, p1 in zip(points, points[1:]):
            d = [p1[i] - p0[i] for i in range(3)]
            ln = math.sqrt(sum(v * v for v in d)) or 1
            d = [v / ln for v in d]
            ref = (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)
            u = [d[1]*ref[2]-d[2]*ref[1], d[2]*ref[0]-d[0]*ref[2], d[0]*ref[1]-d[1]*ref[0]]
            ul = math.sqrt(sum(v*v for v in u)) or 1; u = [v/ul for v in u]
            w = [d[1]*u[2]-d[2]*u[1], d[2]*u[0]-d[0]*u[2], d[0]*u[1]-d[1]*u[0]]
            for i in range(seg):
                a0, a1 = 2*math.pi*i/seg, 2*math.pi*(i+1)/seg
                def pt(p, a):
                    return tuple(p[k] + r*(math.cos(a)*u[k] + math.sin(a)*w[k]) for k in range(3))
                def nrm(a):
                    return tuple(math.cos(a)*u[k] + math.sin(a)*w[k] for k in range(3))
                g = self._g(mat); base = len(g['pos'])
                for p, a in ((p0, a0), (p0, a1), (p1, a1), (p1, a0)):
                    g['pos'].append(tuple(v/1000 for v in pt(p, a)))
                    g['norm'].append(nrm(a)); g['uv'].append((0, 0))
                g['idx'] += [base, base+1, base+2, base, base+2, base+3]
    def add_tris(self, mat, tris_mm, normals=None):
        """Append raw triangles (N x 3 x 3 mm) under a material."""
        g = self._g(mat)
        for i, t in enumerate(tris_mm):
            if normals is not None:
                n = tuple(normals[i])
            else:
                a = [t[1][k]-t[0][k] for k in range(3)]
                b = [t[2][k]-t[0][k] for k in range(3)]
                n = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
                ln = math.sqrt(sum(v*v for v in n)) or 1
                n = tuple(v/ln for v in n)
            base = len(g['pos'])
            for c in t:
                g['pos'].append(tuple(v/1000 for v in c))
                g['norm'].append(n); g['uv'].append((0, 0))
            g['idx'] += [base, base+1, base+2]
    def tris_count(self):
        return sum(len(g['idx']) // 3 for g in self.groups.values())

def pcb_texture(w_mm, l_mm, base=(18, 92, 52), ink=(235, 238, 235),
                labels=(), pads=(), holes=(), traces_seed=7, px_per_mm=14):
    """Procedural PCB top/bottom texture. labels: (x,z,text,size_mm,rot_deg)
    in board mm coords (x right, z toward viewer-bottom of texture);
    pads: (x,z,dx,dz,color); holes: (x,z,r)."""
    import random
    W = max(256, int(w_mm * px_per_mm)); H = max(256, int(l_mm * px_per_mm))
    im = Image.new('RGB', (W, H), base)
    d = ImageDraw.Draw(im, 'RGBA')
    sx, sy = W / w_mm, H / l_mm
    def px(x, z):
        return ((x + w_mm/2) * sx, (z + l_mm/2) * sy)
    rnd = random.Random(traces_seed)
    lite = tuple(min(255, c + 34) for c in base)
    for _ in range(int(w_mm * l_mm / 14)):
        x, y = rnd.randrange(W), rnd.randrange(H)
        ln = rnd.randrange(20, 130)
        if rnd.random() < 0.5:
            d.line([x, y, x+ln, y], fill=lite+(120,), width=2)
            d.line([x+ln, y, x+ln, y+rnd.choice([-36, 36])], fill=lite+(120,), width=2)
        else:
            d.line([x, y, x, y+ln], fill=lite+(120,), width=2)
    for (x, z, dx, dz, col) in pads:
        cx, cy = px(x, z)
        d.rectangle([cx-dx*sx/2, cy-dz*sy/2, cx+dx*sx/2, cy+dz*sy/2], fill=col)
    for (x, z, r) in holes:
        cx, cy = px(x, z)
        d.ellipse([cx-r*sx, cy-r*sy, cx+r*sx, cy+r*sy], fill=(190, 160, 90))
        d.ellipse([cx-r*sx*0.55, cy-r*sy*0.55, cx+r*sx*0.55, cy+r*sy*0.55],
                  fill=(12, 12, 12))
    for (x, z, text, size_mm, rot) in labels:
        f = font(max(10, int(size_mm * px_per_mm)))
        if rot:
            t = Image.new('RGBA', (int(f.getlength(text)) + 8, int(size_mm*px_per_mm) + 8),
                          (0, 0, 0, 0))
            ImageDraw.Draw(t).text((4, 2), text, fill=ink + (255,), font=f)
            t = t.rotate(rot, expand=True)
            cx, cy = px(x, z)
            im.paste(t, (int(cx - t.width/2), int(cy - t.height/2)), t)
        else:
            cx, cy = px(x, z)
            d.text((cx, cy), text, fill=ink, font=f, anchor='mm')
    return im

def chip_texture(lines, w=384, h=384, bg=(24, 24, 27), ink=(205, 208, 212)):
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.ellipse([22, 22, 54, 54], outline=(150, 150, 155), width=4)
    size = 44 if max(len(s) for s in lines) <= 10 else 34
    for i, s in enumerate(lines):
        d.text((w/2, h/2 + (i - (len(lines)-1)/2) * (size + 16)), s,
               fill=ink, font=font(size), anchor='mm')
    return im

def write_glb(mesh, mats, textures, path, extras, node_name='model'):
    """mats: name->dict(color|tex index, rough, metal, emissive?).
    textures: list of PIL images."""
    buf = bytearray(); views = []; accessors = []
    def add_view(data, target=None):
        off = len(buf); buf.extend(data)
        while len(buf) % 4: buf.append(0)
        v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
        if target: v['target'] = target
        views.append(v); return len(views) - 1
    def add_acc(view, ctype, count, typ, mn=None, mx=None):
        a = {'bufferView': view, 'componentType': ctype, 'count': count, 'type': typ}
        if mn is not None: a['min'] = mn; a['max'] = mx
        accessors.append(a); return len(accessors) - 1
    img_views = []
    for im in textures:
        b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=84)
        img_views.append(add_view(b.getvalue()))
    materials = []; mat_index = {}
    for name in mesh.groups:
        m = mats.get(name) or BASE_MATS.get(name) or {'color': [0.5, 0.5, 0.5, 1]}
        pbr = {'metallicFactor': m.get('metal', 0.05),
               'roughnessFactor': m.get('rough', 0.55)}
        if 'tex' in m:
            pbr['baseColorTexture'] = {'index': m['tex']}
        else:
            pbr['baseColorFactor'] = m.get('color', [0.5, 0.5, 0.5, 1])
        mat = {'name': name, 'pbrMetallicRoughness': pbr, 'doubleSided': True}
        if 'emissive' in m:
            mat['emissiveFactor'] = m['emissive']
        mat_index[name] = len(materials); materials.append(mat)
    prims = []
    for name, g in mesh.groups.items():
        # dedupe vertices
        seen = {}; pos_l = []; norm_l = []; uv_l = []; remap = []
        for i, p in enumerate(g['pos']):
            key = (p, g['norm'][i], g['uv'][i])
            j = seen.get(key)
            if j is None:
                j = len(pos_l); seen[key] = j
                pos_l.append(p); norm_l.append(g['norm'][i]); uv_l.append(g['uv'][i])
            remap.append(j)
        import array as _arr
        pos = _arr.array('f', [v for p in pos_l for v in p])
        norm = _arr.array('f', [v for p in norm_l for v in p])
        uv = _arr.array('f', [v for p in uv_l for v in p])
        idx = _arr.array('I', [remap[i] for i in g['idx']])
        mins = [min(p[k] for p in pos_l) for k in range(3)]
        maxs = [max(p[k] for p in pos_l) for k in range(3)]
        pa = add_acc(add_view(pos.tobytes(), 34962), 5126, len(pos_l), 'VEC3', mins, maxs)
        na = add_acc(add_view(norm.tobytes(), 34962), 5126, len(norm_l), 'VEC3')
        ia = add_acc(add_view(idx.tobytes(), 34963), 5125, len(idx), 'SCALAR')
        attrs = {'POSITION': pa, 'NORMAL': na}
        if textures:
            ua = add_acc(add_view(uv.tobytes(), 34962), 5126, len(uv_l), 'VEC2')
            attrs['TEXCOORD_0'] = ua
        prims.append({'attributes': attrs,
                      'indices': ia, 'material': mat_index[name]})
    gltf = {
        'asset': {'version': '2.0', 'generator': 'IdeaForge P0 ready-3D pipeline',
                  'extras': extras},
        'scene': 0, 'scenes': [{'nodes': [0]}],
        'nodes': [{'mesh': 0, 'name': node_name}],
        'meshes': [{'name': node_name, 'primitives': prims}],
        'materials': materials,
        'bufferViews': views, 'accessors': accessors,
        'buffers': [{'byteLength': len(buf)}],
        'extras': extras,
    }
    if textures:
        gltf['textures'] = [{'source': i, 'sampler': 0} for i in range(len(textures))]
        gltf['images'] = [{'bufferView': v, 'mimeType': 'image/jpeg'} for v in img_views]
        gltf['samplers'] = [{'magFilter': 9729, 'minFilter': 9987,
                             'wrapS': 33071, 'wrapT': 33071}]
    js = json.dumps(gltf, ensure_ascii=False).encode()
    while len(js) % 4: js += b' '
    while len(buf) % 4: buf.append(0)
    total = 12 + 8 + len(js) + 8 + len(buf)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
    return total
