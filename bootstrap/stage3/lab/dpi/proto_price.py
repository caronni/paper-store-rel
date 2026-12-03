"""Card 5.8: the coded price of the incremental local lattice, as cm2cost.py
prices E1: c.py coded with typed/cm2_enc.py, b.py of the chain build as the
primer, the chain's orders (0, 1, 2, 3, 4, 6), against c.py with the
prototype's change hand-carried into its minified text
(build/stage3-revamp/dpi/proto_price/c_proto_min.py: place_tile's local fit
and the stored centre, decode_tile taking the tile's own lattice; spelled
with c.py's own names, AB = fit_lattice, O = frame, C = None).  The real
price needs make_c.py's renaming pipeline, which this does not run; it is an
estimate.  Writes build/stage3-revamp/dpi/proto_price/price.json.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/proto_price.py
"""
import json
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(BOOT, 'typed'))
import cm2_enc  # noqa: E402

ORDERS = (0, 1, 2, 3, 4, 6)
PRIMER = open(os.path.join(BOOT, 'build/sheets/stage1/upper/b.py'), 'rb').read()
OUT = os.path.join(BOOT, 'build/stage3-revamp/dpi/proto_price')


def job(args):
    label, path = args
    data = open(path, 'rb').read()
    t = time.time()
    n = len(cm2_enc.encode(data, PRIMER, ORDERS))
    return label, len(data), n, round(time.time() - t, 1)


if __name__ == '__main__':
    J = [('c.py', os.path.join(BOOT, 'stage3/c.py')),
         ('c.py + local lattice (hand-minified)', os.path.join(OUT, 'c_proto_min.py'))]
    with Pool(2) as p:
        R = p.map(job, J)
    base = R[0][2]
    rows = [dict(form=l, chars=c, cm2_bytes=n, delta=n - base, s=s) for l, c, n, s in R]
    for r in rows:
        print(r)
    json.dump(dict(primer='build/sheets/stage1/upper/b.py', orders=ORDERS, rows=rows),
              open(os.path.join(OUT, 'price.json'), 'w'), indent=1)
