"""The owner's order of 2026-11-04 (the estimate in front, the tile map, the
progress lines): the coded price of lab/estimate/c_estimate.py, by hand, as
lab/ladder/price_ladder.py priced the ladder: the change's hunks carried into
c.py's minified text (bootstrap/stage3/c.py, the generator's output of
c_readable.py) as exact substitutions, each asserted to occur once, in c.py's
own names (Ae = Scan, Aj = Receiver, Af = cos_sin, C = None, A = len, D = sum,
I = 0.0, p / O / P = TILES_Y / TILES_X / TILES_PER_PAGE; the attributes
through make_c.json's M3 map: E = bpp, L = buf, O = off, Q = row, y = pitch,
P = rot, B = symbols, S = vol, T = page, f = find_lattice, s = place_page,
m = sweep, U = track, r = aperture, n = phase; the new method estimate
spelled o, a free attribute); read_scan's parameter respelled Y, since the
map needs the module's p (TILES_Y) that the parameter shadowed.  Then cm2
under the chain build's b.py as the primer at the orders (0, 1, 2, 3, 4, 6),
typed/cm2_enc.py, exact bytes, under the upper b.py (the price of record)
and the lower.

Two forms, both with the estimate, the lines and the map:
  'keep'  Scan.sweep kept as a method of its own, called by track only;
  'fold'  sweep folded back into track (the box set first, the 41-angle
          sweep inline, as before the ladder), track's lattice local C
          respelled S since C is None there.
The cheaper is the one the harness copy carries; both are recorded.  Beside
them the readable price: c_readable.py and c_estimate.py (its header
excluded), coded the same way.  Hand-carried, not through the generator: an
estimate.  check_estimate.py compiles the forms behind b.py[:S2], drives
their main() and compares their estimate, lines and map with the copy's.

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/estimate/price_estimate.py

Writes build/stage3-revamp/estimate/c_estimate.min.py (the cheaper form),
c_estimate.min-keep.py, c_estimate.min-fold.py and price.json.  One process,
sequential: nine codings of c.py's size and two of c_readable.py's, about
3.5 and 9 s each.
"""
import ast
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'estimate')
SHEETS = os.path.join(BOOT, 'build', 'sheets', 'stage1')
sys.path.insert(0, os.path.join(BOOT, 'typed'))
import cm2_enc  # noqa: E402

ORDERS = (0, 1, 2, 3, 4, 6)
SPARE = {'upper': 1955, 'lower': 1958}
C_PATH = os.path.join(BOOT, 'stage3', 'c.py')
CR_PATH = os.path.join(BOOT, 'stage3', 'c_readable.py')
COPY = os.path.join(HERE, 'c_estimate.py')

# Scan.estimate as o, before phase (n), where the copy puts it
ESTIMATE = (
    '\tdef o(F):\n'
    '\t\tr=[I]*51\n'
    '\t\tfor(s,t,n,m)in((F.E,F.Q,F.W,F.H),(F.Q,F.E,F.H,F.W)):\n'
    '\t\t\ta,e=min(1500,n-2),min(1500,m-2)\n'
    '\t\t\tfor k in range(16):\n'
    '\t\t\t\tq=F.O+(n-a)//2*s+((m-e)//2+(2*k+1)*e//32)*t;v=F.L[q:q+a*s:s];g=[abs(x-y)for(x,y)in zip(v,v[1:])];'
    'u=D(g)/(A(g)or 1);g=[x-u for x in g]\n'
    '\t\t\t\tfor L in range(51):r[L]+=D(x*y for(x,y)in zip(g,g[L:]))\n'
    '\t\tif not r[0]:return\n'
    '\t\tr=[x/r[0]for x in r];s=[x+max(0,r[L-1]if L>2 else 0,r[L+1])for(L,x)in enumerate(r[:50])];'
    'o=[L for L in range(2,49)if r[L-1]<=r[L]>=r[L+1]]\n'
    '\t\tif not o:return\n'
    '\t\th=.4*max(s[L]for L in o)\n'
    '\t\tfor L in o:\n'
    '\t\t\tif s[L]>=h and all(max(s[int(k*L*.94):int(k*L*1.06)+2])>=h for k in(2,3)if k*L*1.06+1<=48):break\n'
    '\t\telse:return\n'
    '\t\th=.2*max(r[j]for j in o);p,a,e=L,0,0\n'
    '\t\tfor k in range(1,48//L+1):\n'
    '\t\t\tc=round(k*p)\n'
    '\t\t\tif c>48:break\n'
    '\t\t\tc=max((c-1,c,c+1),key=lambda j:r[j]if j<=48 else-9)\n'
    '\t\t\tif c<2:break\n'
    '\t\t\ty,x,w=r[c-1:c+2];g=y-2*x+w\n'
    '\t\t\tif g>=0 or x<h:break\n'
    '\t\t\ta+=k*k;e+=k*(c+.5*(y-w)/g);p=e/a\n'
    '\t\treturn p\n')

COMMON = [
    # Scan.estimate, new
    ('\tdef n(M,lat,ci,i,k,p):\n', ESTIMATE + '\tdef n(M,lat,ci,i,k,p):\n'),
    # Receiver.read_scan: the estimate and its line, the rungs nearest it first, the rung line
    ('\tdef v(B,p):\n'
     '\t\tF=p;G=Ae(F);N=H=C\n'
     '\t\tfor G.y in sorted((1.4*1.08**A for A in range(29)),reverse=c,key=lambda C:(G.m(G.H/2,G.W/2,C)or[[0]*4])[0][3]):\n'
     '\t\t\tfor(r,I)in enumerate(G.f()):\n'
     '\t\t\t\tN=I;H=B.s(G,I)\n'
     '\t\t\t\tif H or r:break\n'
     '\t\t\tif H:break\n',
     '\tdef v(B,Y):\n'
     "\t\tF=Y;G=Ae(F);N=H=C;Z=G.o();print('%s: pitch estimate %.2f px'%(F,Z)if Z else'%s: no pitch estimate'%F);Z=Z or 3.\n"
     '\t\tfor G.y in sorted((1.4*1.08**A for A in range(29)),key=lambda A:A/Z+Z/A):\n'
     '\t\t\tfor(r,I)in enumerate(G.f()):\n'
     '\t\t\t\tN=I;H=B.s(G,I)\n'
     '\t\t\t\tif H or r:break\n'
     '\t\t\tif H:break\n'
     "\t\t\tprint('%s: trial pitch %.2f px: no tile placed'%(F,G.y))\n"),
    # the lattice line: pitch, angle, turn
    ("\t\tprint('%s: cell lattice found, %d tiles placed, decoding'%(F,A(H)));R,E,M=B.T,B.S,''\n",
     "\t\tJ,K,L,X,S,T=I;V=(S*S+T*T)**.5;print('%s: cell lattice found, pitch %.3f px, "
     "angle %.1f deg, turn %d, %d tiles placed, decoding'%(F,(V+(L*L+X*X)**.5)/2,S/V*57.3,90*G.P,A(H)));"
     "R,E,M=B.T,B.S,''\n"),
    # the tile map, before the progress line is composed
    ("\t\tV='%s: page %d, turn %d,",
     "\t\tZ=E.B if E else{};Y=sorted({A//P for A in Z}|{R})\n"
     "\t\tfor W in range(0,A(Y),2):\n"
     "\t\t\tprint('\\n'+'   '.join('page %-19d'%A for A in Y[W:W+2]))\n"
     "\t\t\tfor T in range(p):print('   '.join(''.join('#'if A*P+T*O+X in Z else'o'if A==R and(T,X)in H "
     "else'.'for X in range(O))for A in Y[W:W+2]))\n"
     "\t\tV='%s: page %d, turn %d,"),
]

# sweep folded into track: the sweep's text, track's head
SWEEP = ('\tdef m(t,cy,cx,p):\n'
         '\t\tt.r(p);K=C\n'
         '\t\tfor A in range(-20,21):\n'
         '\t\t\tD,B=Af(A*.5);G=cy,cx,p*D,-p*B,p*B,p*D;J=t.n(G,0,0,8,1)\n'
         '\t\t\tif J and(K is C or J[0]>K[0][0]):K=J,G\n'
         '\t\treturn K\n')
TRACK_HEAD = ('\tdef U(t,cy,cx,p):\n'
              '\t\tL=t.m(cy,cx,p)\n')
FOLD_HEAD = ('\tdef U(t,cy,cx,p):\n'
             '\t\tt.r(p);L=C\n'
             '\t\tfor x in range(-20,21):\n'
             '\t\t\tD,B=Af(x*.5);G=cy,cx,p*D,-p*B,p*B,p*D;J=t.n(G,0,0,8,1)\n'
             '\t\t\tif J and(L is C or J[0]>L[0][0]):L=J,G\n')


# the breakdown (keep form, upper b.py): the estimate and the order alone, then with the lines
V_ONLY = (COMMON[1][0],
          '\tdef v(B,p):\n'
          '\t\tF=p;G=Ae(F);N=H=C;Z=G.o()or 3.\n'
          '\t\tfor G.y in sorted((1.4*1.08**A for A in range(29)),key=lambda A:A/Z+Z/A):\n'
          '\t\t\tfor(r,I)in enumerate(G.f()):\n'
          '\t\t\t\tN=I;H=B.s(G,I)\n'
          '\t\t\t\tif H or r:break\n'
          '\t\t\tif H:break\n')
STEPS = [('estimate and order only', [COMMON[0], V_ONLY]),
         ('+ the three lines', COMMON[:3]),
         ('+ the map (the keep form)', COMMON)]


def fold(src):
    """Drop m, put its sweep at track's head; track's local C (a lattice step) respelled S."""
    assert src.count(SWEEP) == 1 and src.count(TRACK_HEAD) == 1
    src = src.replace(SWEEP, '')
    i = src.index(TRACK_HEAD)
    j = src.index('\tdef e(M,lat,ci,r):\n')
    body = src[i + len(TRACK_HEAD):j]
    names = set(re.findall(r'\b[A-Za-z_]\w*\b', body))
    assert 'S' not in names and 'x' not in names, 'S or x taken in track'
    body = re.sub(r'\bC\b', 'S', body)
    return src[:i] + FOLD_HEAD + body + src[j:]


def carry(src, form, subs=COMMON):
    for a, b in subs:
        assert src.count(a) == 1, ('not once in c.py', a[:70])
        src = src.replace(a, b)
    if form == 'fold':
        src = fold(src)
    ast.parse(src)
    return src


def body(path):
    """The copy without its header comment (everything before the module docstring)."""
    t = open(path, 'rb').read()
    return t[t.index(b'"""'):]


def coded(label, data, case):
    primer = PRIMERS[case]
    t, w = time.process_time(), time.perf_counter()
    n = len(cm2_enc.encode(data, primer, ORDERS))
    row = dict(label=label, case=case, chars=len(data), cm2_bytes=n, cpu_s=round(time.process_time() - t, 2),
               wall_s=round(time.perf_counter() - w, 2))
    print(row, flush=True)
    return row


PRIMERS = {c: open(os.path.join(SHEETS, c, 'b.py'), 'rb').read() for c in ('upper', 'lower')}


def main():
    os.makedirs(OUT, exist_ok=True)
    t0, w0 = time.process_time(), time.perf_counter()
    C = open(C_PATH, encoding='utf-8').read()
    forms = {}
    for form in ('keep', 'fold'):
        t = carry(C, form)
        for case in ('upper', 'lower'):
            s2 = json.load(open(os.path.join(SHEETS, case, 'build.json')))['s2']
            compile(PRIMERS[case][:s2] + t.encode('utf-8'), 'c_estimate.min-' + form, 'exec')   # behind the prefix
        open(os.path.join(OUT, 'c_estimate.min-%s.py' % form), 'w', encoding='utf-8').write(t)
        forms[form] = t.encode('utf-8')
    rows = {}
    for case in ('upper', 'lower'):
        rows[case] = dict(c_py=coded('c.py', C.encode('utf-8'), case),
                          keep=coded('c.py + estimate, map, lines; sweep kept', forms['keep'], case),
                          fold=coded('c.py + estimate, map, lines; sweep folded', forms['fold'], case))
        for k in ('keep', 'fold'):
            r = rows[case][k]
            r['delta_chars'] = r['chars'] - rows[case]['c_py']['chars']
            r['delta_cm2'] = r['cm2_bytes'] - rows[case]['c_py']['cm2_bytes']
            r['spare_after'] = SPARE[case] - r['delta_cm2']
    steps, prev = [], rows['upper']['c_py']['cm2_bytes']
    for label, subs in STEPS:
        r = coded('step: ' + label, carry(C, 'keep', subs).encode('utf-8'), 'upper')
        steps.append(dict(step=label, chars=r['chars'], cm2_bytes=r['cm2_bytes'], step_cm2=r['cm2_bytes'] - prev,
                          from_c_py=r['cm2_bytes'] - rows['upper']['c_py']['cm2_bytes']))
        prev = r['cm2_bytes']
    up = rows['upper']
    chosen = 'fold' if up['fold']['cm2_bytes'] < up['keep']['cm2_bytes'] else 'keep'
    open(os.path.join(OUT, 'c_estimate.min.py'), 'wb').write(forms[chosen])
    readable = None
    if os.path.exists(COPY):
        CR, CE = open(CR_PATH, 'rb').read(), body(COPY)
        r0, r1 = coded('c_readable.py', CR, 'upper'), coded('c_estimate.py (header excluded)', CE, 'upper')
        readable = dict(c_readable=dict(bytes=r0['chars'], cm2_bytes=r0['cm2_bytes']),
                        c_estimate=dict(bytes=r1['chars'], cm2_bytes=r1['cm2_bytes']),
                        delta_bytes=r1['chars'] - r0['chars'], delta_cm2=r1['cm2_bytes'] - r0['cm2_bytes'],
                        copy_form='fold' if b'def sweep(' not in CE else 'keep')
    out = dict(made=time.strftime('%Y-%m-%d %H:%M'),
               method="hand-carried hunks into c.py's minified text, cm2_enc.encode under "
                      "build/sheets/stage1/{upper,lower}/b.py at the orders (0, 1, 2, 3, 4, 6); not through the "
                      "generator",
               orders=ORDERS, primers={c: 'build/sheets/stage1/%s/b.py (%d B)' % (c, len(p)) for c, p in PRIMERS.items()},
               spare_bytes=SPARE, c_py=dict(chars=len(C.encode()), cm2_upper=up['c_py']['cm2_bytes'],
                                            cm2_lower=rows['lower']['c_py']['cm2_bytes']),
               chosen=chosen, chosen_why='the fewer coded bytes under the upper b.py',
               forms={k: dict(chars=up[k]['chars'], delta_chars=up[k]['delta_chars'],
                              cm2_upper=up[k]['cm2_bytes'], delta_upper=up[k]['delta_cm2'],
                              spare_upper=up[k]['spare_after'],
                              cm2_lower=rows['lower'][k]['cm2_bytes'], delta_lower=rows['lower'][k]['delta_cm2'],
                              spare_lower=rows['lower'][k]['spare_after']) for k in ('keep', 'fold')},
               readable=readable, steps_upper_keep=steps,
               subs=[dict(old=a, new=b) for a, b in COMMON] + [dict(fold=dict(drop=SWEEP, old_head=TRACK_HEAD,
                                                                            new_head=FOLD_HEAD,
                                                                            track_local='C -> S'))],
               rows=rows, cpu_s=round(time.process_time() - t0, 2), wall_s=round(time.perf_counter() - w0, 2))
    json.dump(out, open(os.path.join(OUT, 'price.json'), 'w'), indent=1)
    for k in ('keep', 'fold'):
        f = out['forms'][k]
        print('%s: c.py %d -> %d B coded upper (%+d, spare %d), %d -> %d lower (%+d, spare %d)'
              % (k, out['c_py']['cm2_upper'], f['cm2_upper'], f['delta_upper'], f['spare_upper'],
                 out['c_py']['cm2_lower'], f['cm2_lower'], f['delta_lower'], f['spare_lower']))
    print('chosen:', chosen, '; readable', readable)


if __name__ == '__main__':
    main()
