"""lab_jpeg.py -- cost breakdown of jpeg_recode's model per decision family
(ideal code length of the mixed probabilities, no coder), per file.

  PYTHONPATH=src:. python bootstrap/stage5/codecs/lab_jpeg.py [--only SUBSTR] [--jobs N] [--fams] [KNOB=VALUE ...]
KNOB=VALUE sets a module global of jpeg_recode before the run (ints).
"""
import math
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jpeg_recode as jr  # noqa: E402
from test_jpeg_recode import FILES, TAG  # noqa: E402

LOG = [0.0] + [-math.log2(i / 4096) for i in range(1, 4097)]
NAMES = {1: 'nz', 4: 'zf', 7: 'ex', 10: 'ma', 12: 'sg', 14: 'ec', 16: 'ez', 19: 'ee', 22: 'em', 24: 'es',
         27: 'dz', 28: 'de', 30: 'dm', 32: 'ds'}


def one(args):
    path, knobs = args
    for k, v in knobs.items():
        setattr(jr, k, v)
    j = open(os.path.join(TAG, path), 'rb').read()
    head, tail, comps, blocks, exc = jr.huff_decode(j)
    cost, cur = {}, ['']

    def code(p, y):
        cost[cur[0]] = cost.get(cur[0], 0.0) + (LOG[p] if y else LOG[4096 - p])
        return 1 if y else 0

    bm = jr.mixer(code)

    def bit(cx, m, y):
        cur[0] = '%s%d' % (NAMES.get(m >> 40 & 63, str(m >> 40 & 63)), m >> 36 & 1)
        return bm(cx, m, y)

    t0 = time.time()
    jr.model(comps, blocks, bit)
    return path, len(j), {k: v / 8 for k, v in cost.items()}, time.time() - t0


def main():
    a = sys.argv[1:]
    jobs, only, knobs, fams = 3, None, {}, False
    i = 0
    while i < len(a):
        if a[i] == '--jobs':
            jobs, i = int(a[i + 1]), i + 2
        elif a[i] == '--only':
            only, i = a[i + 1], i + 2
        elif a[i] == '--fams':
            fams, i = True, i + 1
        else:
            k, v = a[i].split('=')
            knobs[k] = int(v)
            i += 1
    fl = [f for f in FILES if only is None or only in f]
    with Pool(jobs) as pool:
        rows = pool.map(one, [(f, knobs) for f in fl], chunksize=1)
    keys = sorted({k for r in rows for k in r[2]}) if fams else []
    print('%-40s %9s %9s %6s ' % ('file', 'orig', 'model', 's') + ' '.join('%7s' % k for k in keys))
    to = tm = 0
    tot = {}
    for path, n, c, s in rows:
        m = sum(c.values())
        to, tm = to + n, tm + m
        for k in keys:
            tot[k] = tot.get(k, 0) + c.get(k, 0)
        print('%-40s %9d %9d %6.1f ' % (path[-40:], n, m, s) + ' '.join('%7d' % c.get(k, 0) for k in keys))
    print('%-40s %9d %9d %6s ' % ('TOTAL', to, tm, '') + ' '.join('%7d' % tot[k] for k in keys))
    print('knobs %s  model/orig %.4f' % (knobs, tm / to))


if __name__ == '__main__':
    main()
