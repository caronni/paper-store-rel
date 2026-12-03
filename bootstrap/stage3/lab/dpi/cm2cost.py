"""Card 5.8: the coded price of E1 on the R2 pages, measured with typed/cm2_enc.py.

c.py is coded with b.py as the primer and the chain's orders (0, 1, 2, 3, 4, 6)
(build/sheets/stage1/upper/sizes.txt: R2 payload 8,693 B).  This codes c.py as it
stands, and c.py with each compact E1 form appended, and prints the differences.

    PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/cm2cost.py
"""
import json, os, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(BOOT, 'typed'))
import cm2_enc

ORDERS = (0, 1, 2, 3, 4, 6)
PRIMER = open(os.path.join(BOOT, 'build/sheets/stage1/upper/b.py'), 'rb').read()
C = open(os.path.join(BOOT, 'stage3/c.py'), 'rb').read()


def body(name, drop_import=False):
    t = open(os.path.join(HERE, name), 'rb').read()
    return t


def job(args):
    label, data = args
    t = time.time()
    n = len(cm2_enc.encode(data, PRIMER, ORDERS))
    return label, len(data), n, round(time.time() - t, 1)


if __name__ == '__main__':
    mini = open(os.path.join(HERE, 'e1mini.py'), 'rb').read()
    nomul = open(os.path.join(HERE, 'e1mini_nomul.py'), 'rb').read()
    sep = b'' if C.endswith(b'\n') else b'\n'
    J = [('c.py', C), ('c.py + e1mini (with operator.mul)', C + sep + mini),
         ('c.py + e1mini_nomul', C + sep + nomul)]
    with Pool(3) as p:
        R = p.map(job, J)
    base = R[0][2]
    out = dict(orders=ORDERS, primer='build/sheets/stage1/upper/b.py (%d B)' % len(PRIMER),
               rows=[dict(label=l, raw=r, coded=n, delta_coded=n - base, delta_raw=r - len(C), seconds=s) for l, r, n, s in R])
    os.makedirs(os.path.join(BOOT, 'build/stage3-revamp/dpi'), exist_ok=True)
    json.dump(out, open(os.path.join(BOOT, 'build/stage3-revamp/dpi/cm2cost.json'), 'w'), indent=1)
    for row in out['rows']:
        print(row)
