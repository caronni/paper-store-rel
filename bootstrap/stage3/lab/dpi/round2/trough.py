"""Card 5.8, round 2 (a): the signed-gradient trough and the confidences.

Measures, on the 123 images of build/stage3-revamp/dpi/truth.json:
  - the trough (trough_readable.trough_pitch) and its hand-minified form
    (trough_mini.T): pitch, confidence, error against the truth, process time
    (time.process_time() in the worker); whether the two forms agree exactly;
  - the diagnosis of each trough: the lag of the first deep trough, the
    autocorrelation there and at 2, 3, 4 cells, which multiples the
    refinement took, and for every miss its autocorrelation (lags 0..57);
  - E1's confidence: the edge estimate's autocorrelation (pitch.edge_pitch's
    merged sums, recomputed here and checked against pitch.peak and
    estimates.json's E1 pitch), the lag its rule chose, and the z-score of
    that peak, (r[L] - mean) / sd over the lags 2..48;
  - for both estimators, the threshold on the confidence that best separates
    hits (within 4 % of the truth) from misses: false accepts and false
    rejects at every threshold, the best, and the lowest with no false accept.

Records: build/stage3-revamp/dpi/round2/trough.json and confidence.json.

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/trough.py [--jobs 2]
"""
import json, math, os, statistics, sys, time
from multiprocessing import Pool
from operator import mul

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import pitch as PM                                   # noqa: E402  (the first round's estimators)
import trough_readable, trough_mini                 # noqa: E402

BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
DPI = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi')
OUT = os.path.join(DPI, 'round2')
BRIEF = ('plain', 'scaled', 'rotated', 'cropped', 'blurred/noisy', 'perspective', 'warp', 'simulated scans')
TOP = 56


def signed_acf(buf, off, W, H, bpp, top=TOP):
    """trough_pitch's sums, normalised (the diagnosis only)."""
    row = W * bpp
    acc = [0] * (top + 2)
    for s, t, n, m in ((bpp, row, W, H), (row, bpp, H, W)):
        a, b = min(1500, n - 2), min(1500, m - 2)
        for k in range(16):
            q = off + (n - a) // 2 * s + ((m - b) // 2 + (2 * k + 1) * b // 32) * t
            v = buf[q:q + a * s:s]
            d = [x - y for x, y in zip(v[1:], v)]
            for L in range(top + 2):
                acc[L] += sum(map(int.__mul__, d, d[L:]))
    return [x / acc[0] for x in acc] if acc[0] > 0 else None


def trough_diag(r, top=TOP):
    low = min(r[1:top + 1])
    L = next((L for L in range(1, top + 1) if r[L - 1] >= r[L] <= r[L + 1] and r[L] <= low / 2), None)
    if L is None:
        return dict(lag=None)
    den = r[L - 1] - 2 * r[L] + r[L + 1]
    p1 = L + (max(-0.5, min(0.5, 0.5 * (r[L - 1] - r[L + 1]) / den)) if den > 0 else 0)
    mult = {}
    for k in (2, 3, 4):
        c = round(k * p1)
        if c >= top:
            break
        c = min((c - 1, c, c + 1), key=lambda j: r[j])
        mult[k] = dict(lag=c, r=round(r[c], 4), ratio_to_first=round(r[c] / r[L], 4),
                       local_min=r[c - 1] >= r[c] <= r[c + 1], taken=r[c - 1] >= r[c] <= r[c + 1] and r[c] <= r[L] / 4)
    return dict(lag=L, r_lag=round(r[L], 4), deepest=round(low, 4), first_alone=p1, multiples=mult)


def e1_acc(buf, off, W, H, bpp, lines=16, span=1500, top=48):
    """pitch.edge_pitch's merged sums (copied: edge_pitch does not return them)."""
    row = W * bpp
    acc = [0.0] * (top + 3)
    for horiz in (1, 0):
        n = min(span, (W if horiz else H) - 2)
        m = min(span, (H if horiz else W) - 2)
        a0 = ((W if horiz else H) - n) // 2
        b0 = ((H if horiz else W) - m) // 2
        for k in range(lines):
            b = b0 + (2 * k + 1) * m // (2 * lines)
            if horiz:
                v = buf[off + b * row + a0 * bpp: off + b * row + (a0 + n) * bpp: bpp]
            else:
                v = buf[off + a0 * row + b * bpp: off + (a0 + n) * row + b * bpp: row]
            d = [abs(x - y) for x, y in zip(v, v[1:])]
            mu = sum(d) / len(d)
            d = [x - mu for x in d]
            for L in range(top + 3):
                acc[L] += sum(map(mul, d, d[L:]))
    return acc


def e1_choice(acc, top=48, tol=0.06, high=0.4):
    """The integer lag pitch.peak (v=3) chooses before its refinement, or None."""
    if acc[0] <= 0:
        return None, None
    r = [a / acc[0] for a in acc]
    s = [r[L] + max(0, r[L - 1] if L > 2 else 0, r[L + 1]) if L else r[0] for L in range(top + 2)]
    loc = [L for L in range(2, top + 1) if r[L] >= r[L - 1] and r[L] >= r[L + 1]]
    if not loc:
        return None, r
    hi = high * max(s[L] for L in loc)
    for L in loc:
        if s[L] < hi:
            continue
        if all(max(s[j] for j in range(int(k * L * (1 - tol)), int(k * L * (1 + tol)) + 2)) >= hi
               for k in (2, 3) if k * L * (1 + tol) + 1 <= top):
            return L, r
    return None, r


def zscore(r, L, lo, hi, sign):
    xs = r[lo:hi + 1]
    mu = sum(xs) / len(xs)
    sd = (sum((x - mu) ** 2 for x in xs) / len(xs)) ** 0.5
    return sign * (r[L] - mu) / max(sd, 1e-9)


def err(p, t):
    return None if p is None else 100.0 * (p / t - 1)


def reason(o, tr):
    """A label for a miss, from the ratio of the estimate to the truth and the transform."""
    p = o['pitch']
    if p is None:
        return 'no trough'
    q = p / tr['pitch_px']
    for k in (2, 3, 4):
        if abs(q / k - 1) < 0.06:
            return 'multiple: %d cells' % k
        if abs(q * k - 1) < 0.06:
            return 'fraction: 1/%d cell' % k
    rot = tr.get('rotation_deg') or 0
    if rot:
        a = abs(rot) % 90
        a = min(a, 90 - a)
        c = 1 / math.cos(math.radians(a))
        if abs(q / c - 1) < 0.03:
            return 'angle: reads p / cos(%.1f deg) = %.4f p' % (a, c)
    if (tr.get('blur_sigma_px') or 0) > 0 and q > 1:
        return 'blur: trough moved outward (sigma %.2f of the pitch)' % (tr['blur_sigma_px'] / tr['pitch_px'])
    return 'other: %.3f of the pitch' % q


def one(tr):
    raw = open(tr['path'], 'rb').read()
    W, H, maxv, off = PM.header(raw)
    z = 2 if maxv > 255 else 1
    o = dict(name=tr['name'], cls=tr['cls'], truth_pitch=tr['pitch_px'], size_hw=[H, W])
    t = time.process_time(); w = time.time()
    a = trough_readable.trough_pitch(raw, off, W, H, z)
    o['readable_cpu_s'], o['readable_wall_s'] = round(time.process_time() - t, 4), round(time.time() - w, 4)
    t = time.process_time(); w = time.time()
    b = trough_mini.T(raw, off, W, H, z)
    o['mini_cpu_s'], o['mini_wall_s'] = round(time.process_time() - t, 4), round(time.time() - w, 4)
    o['mini_same'] = a == b
    o['pitch'], o['confidence'] = (a if a else (None, None))
    o['err_pct'] = err(o['pitch'], tr['pitch_px'])
    o['within4'] = o['err_pct'] is not None and abs(o['err_pct']) <= 4
    r = signed_acf(raw, off, W, H, z)
    o['diag'] = trough_diag(r) if r else dict(lag=None)
    if not o['within4']:
        o['reason'] = reason(o, tr)
        o['acf'] = [round(x, 4) for x in r] if r else None
    # E1 and its confidence
    t = time.process_time(); w = time.time()
    acc = e1_acc(raw, off, W, H, z)
    p1 = PM.peak(acc, 48)
    L, re = e1_choice(acc)
    e1 = dict(pitch=p1, lag=L, cpu_s=round(time.process_time() - t, 4), wall_s=round(time.time() - w, 4))
    e1['confidence'] = None if L is None else zscore(re, L, 2, 48, 1)
    e1['err_pct'] = err(p1, tr['pitch_px'])
    e1['within4'] = e1['err_pct'] is not None and abs(e1['err_pct']) <= 4
    if not e1['within4']:
        e1['reason'] = reason(dict(pitch=p1), tr)
    o['E1'] = e1
    del raw
    print('%-28s %7.4f trough %s conf %s  E1 %s conf %s  %.3fs' % (
        tr['name'], tr['pitch_px'], None if o['err_pct'] is None else '%+7.2f%%' % o['err_pct'],
        None if o['confidence'] is None else '%5.2f' % o['confidence'],
        None if e1['err_pct'] is None else '%+7.2f%%' % e1['err_pct'],
        None if e1['confidence'] is None else '%5.2f' % e1['confidence'], o['readable_cpu_s']), flush=True)
    return o


def separation(rows, names=None):
    """rows: (confidence or None, hit).  Accept when confidence >= t."""
    ts = sorted({c for c, _ in rows if c is not None})
    nh = sum(h for _, h in rows)
    best, curve = None, []
    for t in ts + [float('inf')]:
        fa = sum(1 for c, h in rows if c is not None and c >= t and not h)
        fr = sum(1 for c, h in rows if h and (c is None or c < t))
        curve.append(dict(threshold=None if t == float('inf') else round(t, 4), false_accepts=fa, false_rejects=fr))
        if best is None or (fa + fr, fa) < (best['false_accepts'] + best['false_rejects'], best['false_accepts']):
            best = curve[-1]
    zero_fa = next(c for c in curve if c['false_accepts'] == 0)
    if names:
        t = next(t for t in ts + [float('inf')] if (None if t == float('inf') else round(t, 4)) == best['threshold'])
        best = dict(best, threshold_exact=t,
                    false_accept_names=[n for n, (c, h) in zip(names, rows) if c is not None and c >= t and not h],
                    false_reject_names=[n for n, (c, h) in zip(names, rows) if h and (c is None or c < t)])
    hits = [c for c, h in rows if h and c is not None]
    miss = [c for c, h in rows if not h and c is not None]
    return dict(n=len(rows), hits=nh, misses=len(rows) - nh,
                misses_without_estimate=sum(1 for c, h in rows if c is None and not h),
                best=best, lowest_with_no_false_accept=zero_fa,
                separable=best['false_accepts'] + best['false_rejects'] == 0,
                hit_conf_min=min(hits) if hits else None, miss_conf_max=max(miss) if miss else None,
                hit_conf_range=[round(min(hits), 3), round(max(hits), 3)] if hits else None,
                miss_conf_range=[round(min(miss), 3), round(max(miss), 3)] if miss else None,
                curve=curve)


def summarise(R, key):
    """Per class: within 4 %, errors where it hits, process time."""
    get = (lambda o: o) if key == 'trough' else (lambda o: o['E1'])
    cpu = 'readable_cpu_s' if key == 'trough' else 'cpu_s'
    order = list(BRIEF) + sorted({o['cls'] for o in R} - set(BRIEF))
    S = {}
    groups = [(c, [o for o in R if o['cls'] == c]) for c in order]
    groups += [("the brief's 89", [o for o in R if o['cls'] in BRIEF]), ('all 123', R)]
    for c, rs in groups:
        hit = [get(o) for o in rs if get(o)['within4']]
        S[c] = dict(n=len(rs), within4=len(hit),
                    hit_abs_err_median_pct=round(statistics.median(abs(h['err_pct']) for h in hit), 4) if hit else None,
                    hit_abs_err_max_pct=round(max(abs(h['err_pct']) for h in hit), 4) if hit else None,
                    cpu_s_median=round(statistics.median(get(o)[cpu] for o in rs), 4),
                    cpu_s_max=round(max(get(o)[cpu] for o in rs), 4),
                    misses={o['name']: dict(err_pct=None if get(o)['err_pct'] is None else round(get(o)['err_pct'], 3),
                                            reason=get(o).get('reason'),
                                            confidence=None if get(o)['confidence'] is None else round(get(o)['confidence'], 3))
                            for o in rs if not get(o)['within4']})
    return S


def main():
    a = sys.argv
    n = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 2
    os.makedirs(OUT, exist_ok=True)
    T = json.load(open(os.path.join(DPI, 'truth.json')))['images']
    E = {o['name']: o for o in json.load(open(os.path.join(DPI, 'estimates.json')))['images']}
    T = sorted(T, key=lambda r: -r['size_hw'][0] * r['size_hw'][1])
    t0, c0 = time.time(), time.process_time()
    with Pool(n, maxtasksperchild=8) as pool:
        R = pool.map(one, T, chunksize=1)
    wall = time.time() - t0
    R.sort(key=lambda o: o['name'])
    for o in R:                                       # E1 recomputed here = the first round's E1
        e = E[o['name']]['E1']['pitch']
        o['E1']['matches_estimates_json'] = (e is None and o['E1']['pitch'] is None) or (
            e is not None and o['E1']['pitch'] is not None and abs(e / o['E1']['pitch'] - 1) < 1e-12)
    worker_cpu = sum(o['readable_cpu_s'] + o['mini_cpu_s'] + o['E1']['cpu_s'] for o in R)
    St, Se = summarise(R, 'trough'), summarise(R, 'E1')
    taken = {k: sum(1 for o in R if (o['diag'].get('multiples') or {}).get(k, {}).get('taken')) for k in (2, 3, 4)}
    ratios = {k: [o['diag']['multiples'][k]['ratio_to_first'] for o in R
                  if (o['diag'].get('multiples') or {}).get(k)] for k in (2, 3, 4)}
    rec = dict(made=time.strftime('%Y-%m-%d %H:%M'), workers=n, wall_s=round(wall, 1),
               worker_process_s_sum=round(worker_cpu, 2), top_lag=TOP,
               rule=trough_readable.trough_pitch.__doc__,
               readable_bytes=len(open(os.path.join(HERE, 'trough_readable.py'), 'rb').read().split(b'def trough_pitch', 1)[1]) + 4,
               mini_bytes=len(open(os.path.join(HERE, 'trough_mini.py'), 'rb').read()),
               mini_same_on=sum(o['mini_same'] for o in R), n=len(R),
               e1_matches_estimates_json=sum(o['E1']['matches_estimates_json'] for o in R),
               multiples_taken=taken,
               multiples_ratio_to_first={k: dict(n=len(v), median=statistics.median(v) if v else None,
                                                 min=min(v) if v else None, max=max(v) if v else None)
                                         for k, v in ratios.items()},
               cpu_s_median=dict(readable=statistics.median(o['readable_cpu_s'] for o in R),
                                 mini=statistics.median(o['mini_cpu_s'] for o in R),
                                 E1=statistics.median(o['E1']['cpu_s'] for o in R)),
               summary=dict(trough=St, E1=Se), images=R)
    json.dump(rec, open(os.path.join(OUT, 'trough.json'), 'w'), indent=1)
    conf = dict(made=rec['made'], definition=dict(
        trough='(mean - r[L]) / sd of the signed autocorrelation r over the lags 1..56, L the trough lag',
        E1='(r[L] - mean) / sd of E1\'s normalised autocorrelation r over the lags 2..48, L the lag its rule chose'),
        hit='within 4 % of truth.json pitch_px', accept='confidence >= threshold; no estimate = rejected',
        trough=separation([(o['confidence'], o['within4']) for o in R], [o['name'] for o in R]),
        E1=separation([(o['E1']['confidence'], o['E1']['within4']) for o in R], [o['name'] for o in R]),
        per_image={o['name']: dict(cls=o['cls'], trough=[o['confidence'], o['within4']],
                                   E1=[o['E1']['confidence'], o['E1']['within4']]) for o in R})
    json.dump(conf, open(os.path.join(OUT, 'confidence.json'), 'w'), indent=1)
    for c, s in St.items():
        print('%-18s n=%3d trough %3d  E1 %3d   trough med|err| %s  cpu %s' % (
            c, s['n'], s['within4'], Se[c]['within4'], s['hit_abs_err_median_pct'], s['cpu_s_median']))
    for k in ('trough', 'E1'):
        s = conf[k]
        print(k, 'best', s['best'], 'zeroFA', s['lowest_with_no_false_accept'], 'hits', s['hit_conf_range'],
              'misses', s['miss_conf_range'])
    print('mini same on %d/%d; E1 matches estimates.json on %d; multiples taken %s; wall %.1f s' % (
        rec['mini_same_on'], len(R), rec['e1_matches_estimates_json'], taken, wall))


if __name__ == '__main__':
    main()
