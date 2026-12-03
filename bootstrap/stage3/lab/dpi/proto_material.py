"""Card 5.8, the local-lattice prototype's own supplement: distortions past
the brief's material, made with material.py's own generators (j_persp,
j_warp) and a short-period warp of the same form, plus page-2 counterparts
of the perspective images so that a volume can be closed from two pages
distorted alike.  Writes build/stage3-revamp/dpi/proto_material/*.pgm and
proto_truth.json (records in truth.json's form).

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/proto_material.py [--jobs 4]
"""
import json
import math
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import material as M  # noqa: E402

PM = os.path.join(M.OUT, 'proto_material')
PBASE = os.path.join(PM, 'base')


def render2(dpi):
    p = os.path.join(PBASE, 'r%d_page2.pgm' % dpi)
    if not os.path.exists(p):
        subprocess.run([M.GS, '-q', '-dNOPAUSE', '-dBATCH', '-sDEVICE=pgmraw', '-r%d' % dpi,
                        '-dFirstPage=2', '-dLastPage=2', '-sOutputFile=' + p + '.tmp', M.PDF], check=True)
        os.replace(p + '.tmp', p)
    return p


def load2(dpi, crop=None):
    p = render2(dpi)
    W, H, off = M.pgm_header(p)
    m = np.memmap(p, np.uint8, 'r', off, (H, W))
    a = np.array(m if crop is None else m[crop[0]:crop[2], crop[1]:crop[3]])
    del m
    return a


def j_warp_period(dpi, A, n):
    """x' = x + A sin(2 pi n y / H): n periods over the page height (a curl)."""
    name = 'warpn_%d_a%g_n%d' % (dpi, A, n)
    a = M.load(dpi)
    H, W = a.shape
    p0 = M.pitch0(dpi)
    Apx = A * p0
    out = np.empty_like(a)
    xs = np.arange(W, dtype=np.float64)
    for y in range(H):
        s = Apx * math.sin(2 * math.pi * n * y / H)
        out[y] = np.rint(np.interp(xs - s, xs, a[y].astype(np.float64), left=255, right=255))
    del a
    M.save(out, name)
    shear = 2 * math.pi * n * Apx / H
    return M.rec(name, 'warp', out, dpi, p0, warp=dict(formula="x' = x + A sin(2 pi n y / H)", A_cells=A, n=n,
                 A_px=Apx, H=H, max_shear_rad=shear, max_shear_deg=math.degrees(shear),
                 pitch_y_max=p0 * math.hypot(1, shear), interp='linear'))


def run(job):
    kind, args, page = job
    M.MAT = PM
    t = time.time()
    if page == 2:
        M.load = load2
        osave = M.save
        M.save = lambda a, name: osave(a, 'p2_' + name)
    r = {'persp': M.j_persp, 'warp': M.j_warp, 'warpn': j_warp_period}[kind](*args)
    if page == 2:
        r['name'] = 'p2_' + r['name']
        r['source'] = 'stage4-release-pages.pdf page 2'
    r['path'] = os.path.join(PM, r['name'] + '.pgm')
    r['make_s'] = round(time.time() - t, 2)
    print('%-28s %s pitch %.4f %.1f s' % (r['name'], r['size_hw'], r['pitch_px'], r['make_s']), flush=True)
    return r


def jobs():
    J = []
    for d, kx, ky in ((1200, 12, 0), (1200, 16, 0), (1200, 24, 0), (1200, 4, 4), (1200, 8, 8),
                      (600, 12, 0), (600, 16, 0), (600, 8, 8)):
        J.append(('persp', (d, kx, ky), 1))
    for d, kx, ky in ((1200, 4, 0), (1200, 8, 0), (1200, 2, 2), (600, 4, 0), (600, 8, 0), (600, 2, 2),
                      (1200, 12, 0), (1200, 8, 8)):
        J.append(('persp', (d, kx, ky), 2))
    for A in (4, 8, 16):
        J.append(('warp', (1200, A), 1))
    for A, n in ((1, 4), (2, 4), (4, 4), (2, 8)):
        J.append(('warpn', (1200, A, n), 1))
    return J


if __name__ == '__main__':
    os.makedirs(PBASE, exist_ok=True)
    n = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 4
    for d in (600, 1200):
        render2(d)
        M.render(d)
    t = time.time()
    with Pool(n, maxtasksperchild=1) as pool:
        R = pool.map(run, jobs(), chunksize=1)
    json.dump(dict(made=time.strftime('%Y-%m-%d %H:%M'), images=R),
              open(os.path.join(M.OUT, 'proto_truth.json'), 'w'), indent=1)
    print('%d images in %.1f s' % (len(R), time.time() - t))
