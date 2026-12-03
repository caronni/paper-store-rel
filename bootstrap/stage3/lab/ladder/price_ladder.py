"""Card 5.8, 2026-11-04: the coded price of the ladder (lab/ladder/c_ladder.py),
by hand, as the lab priced its changes (lab/dpi/proto_price.py,
round2/price.py, round2/trough_price.py): the change's hunks carried into
c.py's minified text (bootstrap/stage3/c.py, the generator's output of
c_readable.py) as exact substitutions, each asserted to occur once, with
c.py's own names (Ab = Scan, Ag = Receiver, Ac = cos_sin, C = None, A = len,
the attributes through make_c.json's M3 map: i = pitch, r = aperture,
v = find_lattice, y = track, x = phase, A = read_scan, p = place_page; the
new method sweep spelled u, a free attribute); then cm2 under the chain
build's b.py (build/sheets/stage1/upper/b.py) as the primer at the orders
(0, 1, 2, 3, 4, 6), typed/cm2_enc.py, exact bytes, old and new.

Two minified forms: 'inlined', the ladder's two constants written as the
literals 1.4 and 29 (the generator's M1 inlines a constant used once, as it
did CELL_DOTS and TILE), the primary price; and 'named', the two kept as
module names (Ai, Aj, free in c.py), in case M1 keeps them.  Beside them the
readable price: c_readable.py and c_ladder.py (its header excluded), coded
the same way.  Hand-carried, not through the generator: an estimate.
The minified text is parsed and compiled behind b.py[:S2]; check_ladder.py
drives its main() and compares its sweep with the copy's.

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/ladder/price_ladder.py

Writes build/stage3-revamp/ladder/c_ladder.min.py (inlined), c_ladder.min-named.py
and price.json.  One process, sequential: four codings of c.py's size and two of
c_readable.py's, about 3 and 8 s each.
"""
import ast
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'ladder')
CHAIN = os.path.join(BOOT, 'build', 'sheets', 'stage1', 'upper')
sys.path.insert(0, os.path.join(BOOT, 'typed'))
import cm2_enc  # noqa: E402

ORDERS = (0, 1, 2, 3, 4, 6)
SPARE = 1915
C_PATH = os.path.join(BOOT, 'stage3', 'c.py')
CR_PATH = os.path.join(BOOT, 'stage3', 'c_readable.py')
COPY = os.path.join(HERE, 'c_ladder.py')


def body(path):
    """The copy without its header comment (everything before the module docstring)."""
    t = open(path, 'rb').read()
    return t[t.index(b'"""'):]


def subs(p0, k):
    """The hunks of c_ladder.diff in c.py's spelling; p0 and k as written in the ladder."""
    S = [
        # Scan.__init__: no dpi, no declared pitch, no aperture
        ('\tdef __init__(B,c,r):\n', '\tdef __init__(B,c):\n'),
        ('B.j,B.k,B.C=E,C+1,B.W*B.T;B.i=3*r/p;B.r(B.i)\n', 'B.j,B.k,B.C=E,C+1,B.W*B.T\n'),
        # Scan.find_lattice: the one trial pitch at the nine start points
        ('\t\t\tF,E=J.H*D,J.W*O\n'
         '\t\t\tfor U in(1,.96,1.04):\n'
         '\t\t\t\tB=J.i*U;J.r(B);C=J.y(F,E,B)\n'
         '\t\t\t\tif C:yield C\n',
         '\t\t\tC=J.y(J.H*D,J.W*O,J.i)\n'
         '\t\t\tif C:yield C\n'),
        # Scan.track split: the sweep (u) and the walk
        ('\tdef y(y,m,n,B):\n'
         '\t\tK=C\n'
         '\t\tfor x in range(-20,21):\n'
         '\t\t\tV,W=Ac(x*.5);O=m,n,B*V,-B*W,B*W,B*V;E=y.x(O,0,0,8,1)\n'
         '\t\t\tif E and(K is C or E[0]>K[0][0]):K=E,O\n'
         '\t\tif K and K[0][3]>1.2:\n',
         '\tdef u(y,m,n,B):\n'
         '\t\ty.r(B);K=C\n'
         '\t\tfor x in range(-20,21):\n'
         '\t\t\tV,W=Ac(x*.5);O=m,n,B*V,-B*W,B*W,B*V;E=y.x(O,0,0,8,1)\n'
         '\t\t\tif E and(K is C or E[0]>K[0][0]):K=E,O\n'
         '\t\treturn K\n'
         '\tdef y(y,m,n,B):\n'
         '\t\tK=y.u(m,n,B)\n'
         '\t\tif K and K[0][3]>1.2:\n'),
        # Receiver.read_scan: the ranked ladder, N2, the message without a dpi
        ('\tdef A(B,t,i):\n'
         '\t\tK=i;E=t;G=Ab(E,K);S=F=C;I=[K]+[A for(T,A)in sorted((abs(A-K),A)for A in(600,1200,2400)if A!=K)]\n'
         '\t\tfor(T,U)in enumerate(I):\n'
         "\t\t\tif T:print('%s: no tile placed at %d dpi, trying %d dpi'%(E,I[T-1],U))\n"
         '\t\t\tG.i=3*U/p\n'
         '\t\t\tfor J in G.v():\n'
         '\t\t\t\tS=J;F=B.p(G,J)\n'
         '\t\t\t\tif F:break\n'
         '\t\t\tif F:break\n'
         "\t\tif S is C:return'%s: no cell lattice found at %s dpi (one page, whole?)'%(E,', '.join(map(str,I)))\n",
         '\tdef A(B,t):\n'
         '\t\tE=t;G=Ab(E);S=F=C\n'
         '\t\tfor G.i in sorted((%s*1.08**A for A in range(%s)),reverse=True,key=lambda A:(G.u(G.H/2,G.W/2,A)or[[0]*4])[0][3]):\n'
         '\t\t\tfor(T,J)in enumerate(G.v()):\n'
         '\t\t\t\tS=J;F=B.p(G,J)\n'
         '\t\t\t\tif F or T:break\n'
         '\t\t\tif F:break\n'
         "\t\tif S is C:return'%%s: no cell lattice found (one page, whole?)'%%E\n" % (p0, k)),
        # read_scan's decoding loop: D16 as ruled (none of the first 16 certified)
        ('\t\tfor(L,H)in F.items():\n', '\t\tfor(L,H)in F.items():\n\t\t\tif(V,M)==(16,0):break\n'),
        # main: the prompt and the call without a dpi
        ("input('scan (PGM file [dpi]; empty line ends): ')", "input('scan (PGM file; empty line ends): ')"),
        ('print(B.A(E[0],int(E[1])if A(E)>1 else 1200))', 'print(B.A(E[0]))'),
    ]
    return S


def carry(src, named):
    if named:
        names = {n.id for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Name)}
        assert not names & {'Ai', 'Aj'}, 'Ai or Aj taken in c.py'
        S = [('p=600\n', 'p=600\nAi=1.4\nAj=29\n')] + subs('Ai', 'Aj')
    else:
        S = subs('1.4', '29')
    for a, b in S:
        assert src.count(a) == 1, ('not once in c.py', a[:70])
        src = src.replace(a, b)
    ast.parse(src)
    return src


def coded(label, data):
    t, w = time.process_time(), time.time()
    n = len(cm2_enc.encode(data, PRIMER, ORDERS))
    row = dict(label=label, chars=len(data), cm2_bytes=n, cpu_s=round(time.process_time() - t, 2),
               wall_s=round(time.time() - w, 2))
    print(row, flush=True)
    return row


PRIMER = open(os.path.join(CHAIN, 'b.py'), 'rb').read()


def main():
    os.makedirs(OUT, exist_ok=True)
    C = open(C_PATH, encoding='utf-8').read()
    s2 = json.load(open(os.path.join(CHAIN, 'build.json')))['s2']
    forms = {}
    for named in (False, True):
        t = carry(C, named)
        compile(PRIMER[:s2] + t.encode('utf-8'), 'c_ladder.min', 'exec')   # behind the prefix
        name = 'c_ladder.min-named.py' if named else 'c_ladder.min.py'
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write(t)
        forms['named' if named else 'inlined'] = t.encode('utf-8')
    t0 = time.process_time()
    rows = [coded('c.py', C.encode('utf-8')),
            coded('c.py + ladder, constants inlined (c_ladder.min.py)', forms['inlined']),
            coded('c.py + ladder, constants named (c_ladder.min-named.py)', forms['named'])]
    CR, CL = open(CR_PATH, 'rb').read(), body(COPY)
    rows += [coded('c_readable.py', CR), coded('c_ladder.py (header excluded)', CL)]
    base, rbase = rows[0], rows[3]
    for r in rows[:3]:
        r['delta_chars'], r['delta_cm2'] = r['chars'] - base['chars'], r['cm2_bytes'] - base['cm2_bytes']
        r['pct_of_spare'] = round(100 * r['delta_cm2'] / SPARE, 2)
    for r in rows[3:]:
        r['delta_chars'], r['delta_cm2'] = r['chars'] - rbase['chars'], r['cm2_bytes'] - rbase['cm2_bytes']
    out = dict(made=time.strftime('%Y-%m-%d %H:%M'), method='hand-carried hunks into c.py\'s minified text, '
               'cm2_enc.encode under build/sheets/stage1/upper/b.py at the orders (0, 1, 2, 3, 4, 6); '
               'not through the generator', orders=ORDERS,
               primer='build/sheets/stage1/upper/b.py (%d B)' % len(PRIMER), spare_bytes=SPARE,
               c_py=dict(chars=base['chars'], cm2_bytes=base['cm2_bytes']),
               ladder_inlined=dict(chars=rows[1]['chars'], cm2_bytes=rows[1]['cm2_bytes'],
                                   delta_chars=rows[1]['delta_chars'], delta_cm2=rows[1]['delta_cm2']),
               ladder_named=dict(chars=rows[2]['chars'], cm2_bytes=rows[2]['cm2_bytes'],
                                 delta_chars=rows[2]['delta_chars'], delta_cm2=rows[2]['delta_cm2']),
               readable=dict(c_readable=dict(bytes=rbase['chars'], cm2_bytes=rbase['cm2_bytes']),
                             c_ladder=dict(bytes=rows[4]['chars'], cm2_bytes=rows[4]['cm2_bytes']),
                             delta_bytes=rows[4]['delta_chars'], delta_cm2=rows[4]['delta_cm2']),
               subs=[dict(old=a, new=b) for a, b in subs('1.4', '29')],
               cpu_s_total=round(time.process_time() - t0, 2), rows=rows)
    json.dump(out, open(os.path.join(OUT, 'price.json'), 'w'), indent=1)
    print('c.py %d -> %d B coded (%+d, %.2f %% of the %d-byte spare); readable %+d B, %+d B coded'
          % (base['cm2_bytes'], rows[1]['cm2_bytes'], rows[1]['delta_cm2'], rows[1]['pct_of_spare'], SPARE,
             rows[4]['delta_chars'], rows[4]['delta_cm2']))


if __name__ == '__main__':
    main()
