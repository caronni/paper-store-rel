"""Card 5.8 supplementary material, added after the first estimator run.

plain-area:      page 1 at 300..1500 dpi area-sampled (PIL BOX) from the 2400 dpi
                 render, as a scanner integrates; the plain gs renders at
                 non-integer dots per pixel are pixel-replicated instead.
blur-sweep:      600 dpi blur 1.1..1.4 px, 1200 dpi 2.0..3.0 px (the edge
                 estimator's blur limit in cells).
crop-sweep:      centred square windows of 40, 30, 20, 15, 10 mm at 600 and 1200 dpi.
rotation-sweep:  600 dpi rotations 7.5, 12.5, 20, 25, 35, 40 degrees.

Appends to (replaces by name in) truth.json and rewrites manifest.txt.
"""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import material as M


def j_area(dpi):
    name = f'area_{dpi}'
    a = M.load(2400)
    H, W = a.shape
    w2, h2 = round(W * dpi / 2400), round(H * dpi / 2400)
    b = np.asarray(Image.fromarray(a).resize((w2, h2), Image.BOX))
    del a
    M.save(b, name)
    sx, sy = w2 / W, h2 / H
    return M.rec(name, 'plain-area', b, dpi, 12.0 * (sx * sy) ** 0.5, pitch_xy=[12.0 * sx, 12.0 * sy],
                 source='stage4-release-pages.pdf page 1, gs 2400 dpi, PIL BOX resize', resample='box')


def j_blur(dpi, s):
    name = f'blursweep_{dpi}_b{s:.1f}'
    a = M.load(dpi)
    b = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(s)))
    del a
    M.save(b, name)
    return M.rec(name, 'blur-sweep', b, dpi, M.pitch0(dpi), blur_sigma_px=s, blur_sigma_cells=s / M.pitch0(dpi))


def j_window(dpi, mm):
    name = f'cropsweep_{dpi}_{mm}mm'
    W, H, _ = M.pgm_header(M.render(dpi))
    c = M.crop_box(W, H, f'{mm}mm', 'centre', dpi)
    a = M.load(dpi, c)
    M.save(a, name)
    return M.rec(name, 'crop-sweep', a, dpi, M.pitch0(dpi), crop=list(c), crop_desc=f'{mm} mm square from the centre')


def j_rot(deg):
    name = f'rotsweep_600_{deg:+g}'
    a = M.load(600)
    b = np.asarray(Image.fromarray(a).rotate(deg, resample=Image.BICUBIC, expand=True, fillcolor=255))
    del a
    M.save(b, name)
    return M.rec(name, 'rotation-sweep', b, 600, 3.0, rotation_deg=deg, resample='bicubic', fill=255, expand=True)


FN = dict(area=j_area, blur=j_blur, window=j_window, rot=j_rot)


def run(job):
    t = time.time()
    r = FN[job[0]](*job[1])
    r['make_s'] = round(time.time() - t, 2)
    print(f"{r['name']:32s} {r['size_hw']} pitch {r['pitch_px']:.4f} {r['make_s']} s", flush=True)
    return r


if __name__ == '__main__':
    J = [('area', (d,)) for d in (300, 400, 450, 500, 550, 750, 900, 1000, 1100, 1500)]
    J += [('blur', (600, s)) for s in (1.1, 1.2, 1.3, 1.4)] + [('blur', (1200, s)) for s in (2.0, 2.4, 2.8, 3.0)]
    J += [('window', (d, mm)) for d in (600, 1200) for mm in (40, 30, 20, 15, 10)]
    J += [('rot', (g,)) for g in (7.5, 12.5, 20, 25, 35, 40)]
    with Pool(6, maxtasksperchild=2) as pool:
        R = pool.map(run, J, chunksize=1)
    tp = os.path.join(M.OUT, 'truth.json')
    T = json.load(open(tp))
    names = {r['name'] for r in R}
    T['images'] = sorted([r for r in T['images'] if r['name'] not in names] + R, key=lambda r: (r['cls'], r['name']))
    T['supplement'] = time.strftime('%Y-%m-%d %H:%M') + ': material2.py (plain-area, blur-sweep, crop-sweep, rotation-sweep)'
    json.dump(T, open(tp, 'w'), indent=1)
    with open(os.path.join(M.OUT, 'manifest.txt'), 'w') as f:
        for r in T['images']:
            f.write(f"{r['cls']:16s} {r['name']:32s} {r['size_hw'][1]:6d} x {r['size_hw'][0]:6d}  pitch {r['pitch_px']:.4f}  {r['path']}\n")
    print(len(R), 'added;', len(T['images']), 'in truth.json')
