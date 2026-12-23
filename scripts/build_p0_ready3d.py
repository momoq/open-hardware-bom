#!/usr/bin/env python3
"""P0 core parts: replace template+photo-texture models with ready-made
3D where a redistributable file exists (official STEP / official KiCad),
parametric rebuilds where licence blocks distribution or no reliable
STEP exists. ESP32-S3 sample (build_esp32_s3_n16r8.py) unchanged.

Sources/licences/grades: scripts/p0_meta.py. STEP conversions (cascadio)
are prepared outside the repo (P0_RAW_DIR, default the workbench
p0-ready-3d/glb-raw folder): max98357/inmp441/sg90 raw GLBs +
raspberry-pi-5-final.glb (official STEP, filtered+decimated).
Writes assets/models/<slug>.glb and updates data/models.json entries
only for the 11 P0 slugs (600 entries total, count unchanged)."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from pathlib import Path
from glbkit import write_glb
import builders_param, builders_step, build_xiao
from p0_meta import META

ROOT = Path(__file__).resolve().parent.parent
ALL = dict(builders_param.BUILDERS)
ALL.update(builders_step.BUILDERS)
ALL['xiao-esp32s3-sense'] = build_xiao.build

def main():
    doc = json.loads((ROOT / 'data' / 'models.json').read_text(encoding='utf-8'))
    assert len(doc['models']) == 600, len(doc['models'])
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
              f"{len(hotspots)} hotspots, grade={meta['grade']}, sha256={sha[:16]}")
    doc['meta'] = {'note': '3D 重建示意、非官方渲染；ref=官方尺寸/参考设计/现成3D，'
                           'photo=照片贴图+形状模板；P0 核心件分级见各条 grade/source；'
                           '参数以官方文档/BOM为准',
                   'count': len(doc['models'])}
    (ROOT / 'data' / 'models.json').write_text(
        json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    routes = {}
    for v in doc['models'].values():
        routes[v['route']] = routes.get(v['route'], 0) + 1
    print('models.json routes:', routes)

if __name__ == '__main__':
    main()
