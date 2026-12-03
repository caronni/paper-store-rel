"""Card 5.8: run E1 (pitch.edge_pitch) and E2 (pitch.spectral_pitch) on every image of truth.json.

    PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/estimates.py [--jobs 8] [--out estimates.json] [--only substr]

Writes build/stage3-revamp/dpi/<out> with per-image results, per-class summary,
and, for every image E1 misses by more than 4 %, its normalised edge
autocorrelation (rows and columns, lags 0..49) for diagnosis.
"""
import json, os, sys, time, statistics
from multiprocessing import Pool
from operator import mul
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitch as P
import e1min as E1MIN

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'build/stage3-revamp/dpi'))


def edge_scores(buf, off, W, H, bpp=1, lines=16, span=1500, top=48):
    """The same sums as edge_pitch, returned normalised (diagnosis only)."""
    row, out = W * bpp, []
    for horiz in (1, 0):
        n = min(span, (W if horiz else H) - 2)
        m = min(span, (H if horiz else W) - 2)
        a0 = ((W if horiz else H) - n) // 2
        b0 = ((H if horiz else W) - m) // 2
        acc = [0.0] * (top + 2)
        for k in range(lines):
            b = b0 + (2 * k + 1) * m // (2 * lines)
            v = (buf[off + b * row + a0 * bpp: off + b * row + (a0 + n) * bpp: bpp] if horiz else
                 buf[off + a0 * row + b * bpp: off + (a0 + n) * row + b * bpp: row])
            d = [abs(x - y) for x, y in zip(v, v[1:])]
            mu = sum(d) / len(d)
            d = [x - mu for x in d]
            for L in range(top + 2):
                acc[L] += sum(map(mul, d, d[L:]))
        out.append([round(a / acc[0], 4) if acc[0] > 0 else 0.0 for a in acc])
    return out


def err(p, t):
    return None if p is None else 100.0 * (p / t - 1)


def one(r):
    raw = open(r['path'], 'rb').read()
    W, H, maxv, off = P.header(raw)
    bpp = 2 if maxv > 255 else 1
    V = {}
    def run(key, **kw):
        t = time.time(); e = P.edge_pitch(raw, off, W, H, bpp, **kw); e['seconds'] = time.time() - t; V[key] = e
    run('E1v1', rule=lambda acc, top: P.peak(acc, top, v=1), merge=False)
    run('E1v2', rule=lambda acc, top: P.peak(acc, top, v=2), merge=False)
    run('E1v3', rule=lambda acc, top: P.peak(acc, top, v=3), merge=False)
    run('E1v4s', rule=lambda acc, top: P.peak(acc, top, v=4), merge=False)
    run('E1v4', rule=lambda acc, top: P.peak(acc, top, v=4))
    run('E1')
    run('E1c', rule=P.comb, merge=False)
    t = time.time(); V['E1min'] = dict(pitch=E1MIN.pitch(raw, off, W, H, bpp)); V['E1min']['seconds'] = time.time() - t
    if '--diag' in sys.argv:
        t = time.time(); e = P.edge_pitch4(raw, off, W, H, bpp); e['seconds'] = time.time() - t; V['E1d'] = e
        V['E1df'] = dict(e, pitch=e['pitch_f'])
    img = np.frombuffer(raw, np.uint8, W * H * bpp, off)
    img = (img[::2] if bpp == 2 else img).reshape(H, W)
    V['E2v1'] = P.spectral_pitch(img, dedupe=0.02)
    V['E2'] = P.spectral_pitch(img)
    tp = r['pitch_px']
    o = dict(name=r['name'], cls=r['cls'], truth_pitch=tp, size_hw=[H, W])
    for k, e in V.items():
        er = err(e['pitch'], tp)
        o[k] = dict(pitch=e['pitch'], err_pct=er, within4=er is not None and abs(er) <= 4,
                    within8=er is not None and abs(er) <= 8, seconds=round(e['seconds'], 4),
                    **{x: e[x] for x in ('rows', 'cols', 'dirs', 'rotation', 'strong', 'fallback') if x in e})
    if r.get('rotation_deg') is not None:
        o['truth_rotation'] = r['rotation_deg']
    if not o['E1']['within4']:
        o['E1']['acf_rows'], o['E1']['acf_cols'] = edge_scores(raw, off, W, H, bpp)
    del raw, img
    f = lambda x: ' None ' if x is None else f'{x:+6.2f}'
    print(f"{r['name']:28s} {tp:7.4f} " + ' '.join(f"{k} {f(o[k]['err_pct'])}" for k in V), flush=True)
    return o


KEYS = ('E1v1', 'E1v2', 'E1v3', 'E1v4s', 'E1v4', 'E1', 'E1min', 'E1c', 'E2v1', 'E2')


def summary(R):
    S = {}
    for c in sorted({o['cls'] for o in R}):
        rs = [o for o in R if o['cls'] == c]
        S[c] = {'n': len(rs)}
        for k in KEYS:
            num = [o for o in rs if o[k]['err_pct'] is not None]
            w = max(num, key=lambda o: abs(o[k]['err_pct'])) if num else None
            S[c][k] = dict(hit4=sum(o[k]['within4'] for o in rs), hit8=sum(o[k]['within8'] for o in rs),
                           no_estimate=[o['name'] for o in rs if o[k]['err_pct'] is None],
                           worst_err_pct=w[k]['err_pct'] if w else None, worst_image=w['name'] if w else None,
                           median_s=round(statistics.median(o[k]['seconds'] for o in rs), 4))
    return S


if __name__ == '__main__':
    a = sys.argv
    n = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 8
    out = a[a.index('--out') + 1] if '--out' in a else 'estimates.json'
    T = json.load(open(os.path.join(OUT, 'truth.json')))['images']
    if '--only' in a:
        T = [r for r in T if a[a.index('--only') + 1] in r['name']]
    t = time.time()
    with Pool(n, maxtasksperchild=8) as pool:
        R = pool.map(one, T, chunksize=1)
    S = summary(R)
    json.dump(dict(made=time.strftime('%Y-%m-%d %H:%M'), wall_s=round(time.time() - t, 1), workers=n,
                   summary=S, images=R), open(os.path.join(OUT, out), 'w'), indent=1)
    for c, s in S.items():
        print(f"{c:16s} n={s['n']:2d}  " + '  '.join(
            f"{k} {s[k]['hit4']}/{s[k]['hit8']} w{'-' if s[k]['worst_err_pct'] is None else format(s[k]['worst_err_pct'], '+.2f')} N{len(s[k]['no_estimate'])} {s[k]['median_s']}s"
            for k in KEYS))
    print(f'wall {time.time() - t:.1f} s')
