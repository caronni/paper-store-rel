"""Card 5.8, second round: the coded price of the wider angle search and of the
refusal rules, through the chain's compressor (the first round's cm2cost.py
way: typed/cm2_enc.encode(text, primer = the chain build's b.py, orders
(0, 1, 2, 3, 4, 6))).

Each variant is c.py (bootstrap/stage3/c.py) with hand-minified exact
substitutions (each asserted to occur once, the result parsed by ast),
mirroring the readable variants of harness.py:
  wide    track's angle search -20 .. 20 degrees: range(-20,21) -> range(-40,41)
  N1      a dpi pass ends at the first lattice, placed or not
  N2      a dpi pass ends once two lattices have placed nothing
  N3      ... three lattices
  D16     a page's decoding ends once its first 16 tiles tried all failed
and their sums (N2+D16, ...).  Coded size minus c.py's coded size is the price.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/price.py [--jobs 2]

Record: build/stage3-revamp/dpi/round2/anatomy_price.json; the variant texts beside it
in build/stage3-revamp/dpi/round2/anatomy_price/.
"""
import ast
import json
import os
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H  # noqa: E402

sys.path.insert(0, os.path.join(H.BOOT, 'typed'))
import cm2_enc  # noqa: E402

ORDERS = (0, 1, 2, 3, 4, 6)
PRIMER_PATH = os.path.join(H.BOOT, 'build/sheets/stage1/upper/b.py')
C_PATH = os.path.join(H.BOOT, 'stage3/c.py')

LOOP = ('\t\t\tfor J in G.v():\n'
        '\t\t\t\tS=J;F=B.p(G,J)\n'
        '\t\t\t\tif F:break\n')
SUBS = {
    'wide': [('for x in range(-20,21):', 'for x in range(-40,41):')],
    'N1': [(LOOP, '\t\t\tfor J in G.v():\n'
                  '\t\t\t\tS=J;F=B.p(G,J);break\n')],
    'N2': [(LOOP, '\t\t\tfor T,J in enumerate(G.v()):\n'
                  '\t\t\t\tS=J;F=B.p(G,J)\n'
                  '\t\t\t\tif F or T:break\n')],
    'N3': [(LOOP, '\t\t\tfor T,J in enumerate(G.v()):\n'
                  '\t\t\t\tS=J;F=B.p(G,J)\n'
                  '\t\t\t\tif F or T>1:break\n')],
    'D16': [('\t\tfor(L,H)in F.items():\n',
             '\t\tfor(L,H)in F.items():\n'
             '\t\t\tif V>15>M:break\n')],
}
VARIANTS = ['c.py', 'wide', 'N1', 'N2', 'N3', 'D16', 'N1+D16', 'N2+D16', 'N3+D16', 'wide+N2+D16']


def text(name):
    src = open(C_PATH, encoding='utf-8').read()
    if name != 'c.py':
        for part in name.split('+'):
            for a, b in SUBS[part]:
                assert src.count(a) == 1, (name, a)
                src = src.replace(a, b)
    ast.parse(src)
    return src.encode('utf-8')


def job(name):
    data = text(name)
    primer = open(PRIMER_PATH, 'rb').read()
    k = H.Clock()
    n = len(cm2_enc.encode(data, primer, ORDERS))
    w, c = k.lap()
    d = os.path.join(H.OUT, 'anatomy_price')
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, name.replace('+', '_') + '.py'), 'wb').write(data)
    return dict(variant=name, raw=len(data), coded=n, wall=w, cpu=c)


def main():
    n = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 2
    t = time.time()
    with Pool(n) as p:
        rows = p.map(job, VARIANTS)
    base = rows[0]
    for r in rows:
        r['delta_raw'] = r['raw'] - base['raw']
        r['delta_coded'] = r['coded'] - base['coded']
        r['pct_of_spare_1915'] = round(100 * r['delta_coded'] / 1915, 2)
    out = dict(made=time.strftime('%Y-%m-%d %H:%M'), orders=ORDERS,
               primer='build/sheets/stage1/upper/b.py (%d B)' % os.path.getsize(PRIMER_PATH),
               c_py='bootstrap/stage3/c.py (%d B)' % base['raw'], subs=SUBS, wall_s=round(time.time() - t, 1),
               workers=n, rows=rows)
    json.dump(out, open(os.path.join(H.OUT, 'anatomy_price.json'), 'w'), indent=1)
    for r in rows:
        print(r)


if __name__ == '__main__':
    main()
