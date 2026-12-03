"""Card 5.8, second round: page 2 distorted as page 1 is, for the warps and the
two-axis 8 % keystone at 600 dpi, so that a volume can be closed from two pages
distorted alike (part (d) of the local-lattice brief).

Makes p2_warp_1200_a8, p2_warp_1200_a16, p2_warpn_1200_a2_n8 and
p2_persp_600_k8_v8 with the first round's own generators (material.py's j_warp
and j_persp, proto_material.py's j_warp_period), fed page 2's ghostscript
renders (proto_material.py's load2, which reuses
build/stage3-revamp/dpi/proto_material/base/r{600,1200}_page2.pgm).  Nothing of
the first round is written: the images go to
build/stage3-revamp/dpi/round2/material/ and their records, in truth.json's
form, to build/stage3-revamp/dpi/round2/ll2_truth.json.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/material_p2.py [--jobs 2]
"""
import json
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import material as M  # noqa: E402
import proto_material as PM  # noqa: E402

R2 = os.path.join(M.OUT, 'round2')
MAT2 = os.path.join(R2, 'material')

JOBS = [('warp', (1200, 8)), ('warp', (1200, 16)), ('warpn', (1200, 2, 8)), ('persp', (600, 8, 8))]


def run(job):
    kind, args = job
    for d in (600, 1200):                    # page 2's renders must exist: never render here
        assert os.path.exists(os.path.join(PM.PBASE, 'r%d_page2.pgm' % d))
    M.MAT = MAT2
    M.load = PM.load2
    osave = M.save
    M.save = lambda a, name: osave(a, 'p2_' + name)
    t, c = time.time(), time.process_time()
    r = {'persp': M.j_persp, 'warp': M.j_warp, 'warpn': PM.j_warp_period}[kind](*args)
    r['name'] = 'p2_' + r['name']
    r['source'] = 'stage4-release-pages.pdf page 2'
    r['path'] = os.path.join(MAT2, r['name'] + '.pgm')
    r['make_s'] = round(time.time() - t, 2)
    r['make_process_s'] = round(time.process_time() - c, 2)
    print('%-28s %s pitch %.4f %.1f s' % (r['name'], r['size_hw'], r['pitch_px'], r['make_s']), flush=True)
    return r


if __name__ == '__main__':
    n = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 2
    os.makedirs(MAT2, exist_ok=True)
    t = time.time()
    with Pool(n, maxtasksperchild=1) as pool:
        R = pool.map(run, JOBS, chunksize=1)
    json.dump(dict(made=time.strftime('%Y-%m-%d %H:%M'), images=R),
              open(os.path.join(R2, 'll2_truth.json'), 'w'), indent=1)
    print('%d images in %.1f s' % (len(R), time.time() - t))
