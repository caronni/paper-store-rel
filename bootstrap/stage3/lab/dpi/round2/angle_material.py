"""Card 5.8, second round (b): the rotations of plain_600 for the angle limit.

Made in material.j_rotated's way (the first round's base render r600.pgm,
PIL rotate by DEG degrees, bicubic, expand=True, fill 255; truth pitch 3.0
px), named angle_600_+DD, at 11, 12, 13, 14, 15, 16, 18 and 20 degrees.
Written to build/stage3-revamp/dpi/round2/material/ with the truth records
in build/stage3-revamp/dpi/round2/truth.json (the first round's form).  The
15 degree image is compared byte for byte with the first round's
rotated_600_+15.pgm and the 20 degree one with rotsweep_600_+20.pgm.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/angle_material.py
"""
import hashlib
import json
import os
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402
import material as M  # noqa: E402  (the first round's, on the lab path)

ANGLES = (11, 12, 13, 14, 15, 16, 18, 20)


def save(a, name):
    p = os.path.join(H.MAT, name + '.pgm')
    a = np.ascontiguousarray(a, np.uint8)
    with open(p + '.tmp', 'wb') as f:
        f.write(b'P5\n%d %d\n255\n' % (a.shape[1], a.shape[0]))
        f.write(a.tobytes())
    os.replace(p + '.tmp', p)
    return p


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main():
    t = time.time()
    a = M.load(600)
    recs = []
    for deg in ANGLES:
        name = 'angle_600_%+d' % deg
        b = np.asarray(Image.fromarray(a).rotate(deg, resample=Image.BICUBIC, expand=True, fillcolor=255))
        p = save(b, name)
        r = M.rec(name, 'angle', b, 600, M.pitch0(600), rotation_deg=deg, resample='bicubic', fill=255,
                  expand=True)
        r['path'] = p
        r['sha256'] = sha(p)
        recs.append(r)
        print(name, r['size_hw'], r['sha256'][:12], flush=True)
    same = {}
    for deg, old in ((15, 'rotated_600_+15'), (20, 'rotsweep_600_+20')):
        op = os.path.join(M.MAT, old + '.pgm')
        if os.path.exists(op):
            same['angle_600_%+d' % deg] = {'first_round': old, 'identical': sha(op) == next(
                r['sha256'] for r in recs if r['rotation_deg'] == deg)}
    json.dump(dict(made=time.strftime('%Y-%m-%d %H:%M'), wall_s=round(time.time() - t, 1),
                   base=M.base_path(600), same_as_first_round=same, images=recs),
              open(os.path.join(H.OUT, 'truth.json'), 'w'), indent=1)
    print(same, 'wall %.1f s' % (time.time() - t))


if __name__ == '__main__':
    main()
