#!/usr/bin/env python3
"""Core-100 supplement batch: replace template+photo-texture models
with ready-made official CAD where a redistributable file matches the
card variant, parametric rebuilds where licence blocks distribution
or the vendor file's form factor differs. P0 batch
(build_p0_ready3d.py) unchanged.

Sources/licences/grades: scripts/core3d_meta.py. STEP conversions
(cascadio) are prepared outside the repo (CORE3D_RAW_DIR): pi-camera-3
/ pico-w / pico-2 / uno-r4 / box3-top / box3-bottom / box3-dock raw
GLBs + CoreS3.stl (CORE3D_SRC_DIR). Writes assets/models/<slug>.glb
and updates data/models.json entries only for the 21 batch slugs
(600 entries total, count unchanged)."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from pathlib import Path
from glbkit import write_glb
import builders_core3d_param, builders_core3d_step
from core3d_meta import META

ROOT = Path(__file__).resolve().parent.parent
ALL = dict(builders_core3d_param.BUILDERS)
ALL.update(builders_core3d_step.BUILDERS)


def main():
    doc = json.loads((ROOT / 'data' / 'models.json').read_text(encoding='utf-8'))
    assert len(doc['models']) == 600, len(doc['models'])
    assert set(ALL) == set(META), (set(ALL) ^ set(META))
    for slug, fn in ALL.items():
        mesh, mats, textures, hotspots, dims = fn()
        out = ROOT / 'assets' / 'models' / f'{slug}.glb'
        meta = META[slug]
        extras = {'slug': slug, 'board': meta['board'],
                  'source_grade': meta['grade'], 'source': meta['source'],
                  'note': '3D 重建演示，非官方渲染', 'hotspots': hotspots}
        size = write_glb(mesh, mats, textures, out, extras, slug)
        sha = hashlib.sha256(out.read_bytes()).hexdigest()
        old = doc['models'][slug]
        doc['models'][slug] = {
            'file': f'assets/models/{slug}.glb', 'bytes': size,
            'route': 'ref', 'source': meta['source'], 'dimsMm': dims,
            'form': old.get('form', 'module'), 'grade': meta['grade'],
            'board': meta['board'], 'hotspots': hotspots}
        print(f"{slug}: {size} B, {mesh.tris_count()} tris, "
              f"{len(hotspots)} hotspots, grade={meta['grade']}, "
              f"sha256={sha[:16]}")
    doc['meta'] = {'note': '3D 重建示意、非官方渲染；ref=官方尺寸/参考设计/现成3D，'
                           'photo=照片贴图+形状模板；P0 与 core-100 补充批分级见各条 '
                           'grade/source；参数以官方文档/BOM为准',
                   'count': len(doc['models'])}
    (ROOT / 'data' / 'models.json').write_text(
        json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    routes = {}
    grades = {}
    for v in doc['models'].values():
        routes[v['route']] = routes.get(v['route'], 0) + 1
        if v.get('grade'):
            grades[v['grade']] = grades.get(v['grade'], 0) + 1
    print('models.json routes:', routes)
    print('grades:', grades)


if __name__ == '__main__':
    main()
