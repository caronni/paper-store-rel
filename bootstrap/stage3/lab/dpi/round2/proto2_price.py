"""Card 5.8, second round: the coded price of the local lattice at radius 2 and
of the guard at radius 3 and 2, as the first round's proto_price.py priced the
radius-3 local lattice: c.py coded with typed/cm2_enc.py, b.py of the chain
build as the primer, the chain's orders (0, 1, 2, 3, 4, 6), against c.py with
the change carried by hand into its minified text, spelled with c.py's own
names (AB = fit_lattice, N = Scan.place, R = Scan.score, O = Scan.frame,
C = None, A = len, v = printed_word):
  proto_price/c_proto_min.py            the first round's radius-3 form (re-priced here)
  round2/ll2_price/c_proto_r2_min.py    radius 2: '<4' -> '<3' in it
  round2/ll2_price/c_guard_min.py       the guard, radius 3: place_tile places both
                                        predictions and keeps the better score, and
                                        stores each tile's residual against the
                                        global lattice; decode_tile as c_proto_min
  round2/ll2_price/c_guard_r2_min.py    the guard, radius 2
The real price needs make_c.py's renaming pipeline, which this does not run; it
is an estimate.  Writes build/stage3-revamp/dpi/round2/proto2_price.json.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/proto2_price.py [--jobs 2]
"""
import json
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(BOOT, 'typed'))
import cm2_enc  # noqa: E402

ORDERS = (0, 1, 2, 3, 4, 6)
PRIMER = open(os.path.join(BOOT, 'build/sheets/stage1/upper/b.py'), 'rb').read()
DPI = os.path.join(BOOT, 'build/stage3-revamp/dpi')
FORMS = [('c.py', os.path.join(BOOT, 'stage3/c.py')),
         ('local lattice, radius 3 (first round)', os.path.join(DPI, 'proto_price/c_proto_min.py')),
         ('local lattice, radius 2', os.path.join(DPI, 'round2/ll2_price/c_proto_r2_min.py')),
         ('guard, radius 3', os.path.join(DPI, 'round2/ll2_price/c_guard_min.py')),
         ('guard, radius 2', os.path.join(DPI, 'round2/ll2_price/c_guard_r2_min.py'))]


def job(args):
    label, path = args
    data = open(path, 'rb').read()
    t, c = time.time(), time.process_time()
    n = len(cm2_enc.encode(data, PRIMER, ORDERS))
    return label, os.path.relpath(path, BOOT), len(data), n, round(time.time() - t, 1), round(time.process_time() - c, 1)


if __name__ == '__main__':
    jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 2
    with Pool(jobs) as p:
        R = p.map(job, FORMS)
    base_n, base_c = R[0][3], R[0][2]
    rows = [dict(form=l, file=f, chars=c, chars_delta=c - base_c, cm2_bytes=n, delta=n - base_n,
                 wall_s=s, process_s=ps) for l, f, c, n, s, ps in R]
    for r in rows:
        print(r)
    json.dump(dict(primer='build/sheets/stage1/upper/b.py', orders=ORDERS, spare_bytes=1915, rows=rows),
              open(os.path.join(DPI, 'round2/proto2_price.json'), 'w'), indent=1)
