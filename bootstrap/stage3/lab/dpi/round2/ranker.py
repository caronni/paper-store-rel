"""Card 5.8, round 2 (b): the reader's phase score as a coarse ranker of pitches.

What find_lattice scores before it calls track's ring walk, replicated
exactly (c_readable.py, Scan.find_lattice and the first loop of Scan.track):
for each of the nine start points (H fy, W fx) in find_lattice's order, each
trial pitch p = rung x (1, 0.96, 1.04) with Scan.aperture(p) (box ap =
max(2, round(0.7 p)), read every step = max(1, ap // 4) pixels), each of the
41 angles t x 0.5 degrees, t = -20..20 (cos_sin of the reader), the lattice
(cy, cx, p c, -p s, p s, p c) is scored by Scan.phase(lat, 0, 0, 8, 1): over
the 8 x 8 sub-cell offsets, the variance of the 17 x 17 box sums, None where
an offset has fewer than 20 boxes on the image; its score is the best
offset's variance (r[0]), its contrast best/worst (r[3]); track takes the
angle with the largest r[0] and walks on only when its r[3] > 1.2.

The rung's score here is the largest r[0] over starts, factors and angles
(raw), and the same with each r[0] divided by the square of the number of
pixels a box reads, ceil(ap / step)^2, before the maximum (per sample: the
variance of the box's mean pixel, comparable across apertures).

Modes:
  score   numpy replica of the scores on every image of truth.json, at the
          22 rungs (runs.RUNGS) and at the true pitch; one JSON line per image
          to round2/ranker_scores.jsonl (resumable); process time per rung.
  py      the reader's own Scan.phase in pure Python (c_readable.py behind
          b.py, runs.load_ns()) on the images given, every rung and the true
          pitch; one JSON line per (image, pitch) to round2/ranker_py.jsonl:
          the same scores, and the process time a rung costs in c.py's Python.
  collect ranker.json: per image the rank of the rung nearest the truth (raw
          and per sample), the ranks of the rungs nearest p/2, p/3, 2p, 3p, 4p,
          the numpy-vs-Python agreement, the process times, and on the ladder
          records (runs/ladder.jsonl) the rungs tried and seconds to the first
          certified rung in ladder order and in ranked order.

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/ranker.py score [--jobs 1]
    ... ranker.py py --only plain_1200,cropsweep_600_10mm [--rungs 0,5,11]
    ... ranker.py collect
"""
import json, math, os, statistics, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import runs                                          # noqa: E402  (the first round's harness)

OUT = os.path.join(runs.OUT, 'round2')
SCORES = os.path.join(OUT, 'ranker_scores.jsonl')
PYREC = os.path.join(OUT, 'ranker_py.jsonl')
BRIEF = ('plain', 'scaled', 'rotated', 'cropped', 'blurred/noisy', 'perspective', 'warp', 'simulated scans')
ANGLES = range(-20, 21)


def header(raw):
    fields, at = [], 2
    while len(fields) < 3:
        while raw[at] in b' \t\r\n':
            at += 1
        if raw[at] == 35:
            while raw[at] not in b'\r\n':
                at += 1
            continue
        s = at
        while raw[at] not in b' \t\r\n':
            at += 1
        fields.append(int(raw[s:at]))
    return fields[0], fields[1], fields[2], at + 1


def aperture(p):
    ap = max(2, round(0.7 * p))
    return ap, max(1, ap // 4)


# ------------------------------------------------------------------ numpy replica
class Replica:
    def __init__(self, path, cos_sin):
        import numpy as np
        self.np = np
        raw = open(path, 'rb').read()
        W, H, maxv, off = header(raw)
        bpp = 2 if maxv > 255 else 1
        a = np.frombuffer(raw, np.uint8, W * H * bpp, off).reshape(H, W * bpp)
        self.img = a[:, ::bpp] if bpp == 2 else a          # 16 bit: the high (first) byte
        self.H, self.W = H, W
        self.cs = [cos_sin(t * 0.5) for t in ANGLES]
        ar = np.arange(-8, 9)
        # ci + i + a / 8 - 0.5 with ci = 0, as phase computes it: ((i + a/8) - 0.5)
        self.FI = ((ar[None, None, :, None] + (np.arange(8) / 8)[:, None, None, None]) - 0.5)   # (8,1,17,1)
        self.FJ = ((ar[None, None, None, :] + (np.arange(8) / 8)[None, :, None, None]) - 0.5)   # (1,8,1,17)

    def sweep(self, cy, cx, p):
        """phase(lat, 0, 0, 8, 1) for the 41 angles: list of None or (r0, r3)."""
        np = self.np
        ap, st = aperture(p)
        out = []
        Y, X = [], []
        for c, s in self.cs:
            oy, ox, ay, ax, by, bx = cy, cx, p * c, -p * s, p * s, p * c
            Y.append((oy + self.FI * ay) + self.FJ * by)
            X.append((ox + self.FI * ax) + self.FJ * bx)
        Y = np.trunc(np.stack(Y) - ap / 2 + 0.5).astype(np.int64)      # (41, 8, 8, 17, 17)
        X = np.trunc(np.stack(X) - ap / 2 + 0.5).astype(np.int64)
        ok = (Y >= 0) & (X >= 0) & (Y + ap <= self.H) & (X + ap <= self.W)
        n = ok.sum(axis=(3, 4))                                        # (41, 8, 8)
        if not ok.any():
            return [None] * len(self.cs)
        y0, y1 = int(Y[ok].min()), int(Y[ok].max())
        x0, x1 = int(X[ok].min()), int(X[ok].max())
        crop = self.img[y0:y1 + ap, x0:x1 + ap].astype(np.int64)
        ny, nx = y1 - y0 + 1, x1 - x0 + 1
        S = np.zeros((ny, nx), np.int64)
        for r in range(0, ap, st):
            for q in range(0, ap, st):
                S += crop[r:r + ny, q:q + nx]
        B = S[np.clip(Y - y0, 0, ny - 1), np.clip(X - x0, 0, nx - 1)]
        B = np.where(ok, B, 0)
        tot = B.sum(axis=(3, 4))
        nn = np.maximum(n, 1)
        mean = tot / nn
        dev = np.where(ok, (B - mean[..., None, None]) ** 2, 0.0)
        V = dev.sum(axis=(3, 4)) / nn                                  # (41, 8, 8)
        for k in range(len(self.cs)):
            if (n[k] < 20).any():
                out.append(None)
                continue
            best, worst = float(V[k].max()), float(V[k].min())
            out.append((best, best / max(worst, 1e-9)))
        return out

    def score(self, pitch):
        """The rung's scores over find_lattice's starts and factors."""
        best = bestn = None
        per = []
        for si, (fy, fx) in enumerate(runs.STARTS):
            cy, cx = self.H * fy, self.W * fx
            for f in runs.FACTORS:
                p = pitch * f
                ap, st = aperture(p)
                ns = len(range(0, ap, st)) ** 2
                sw = self.sweep(cy, cx, p)
                tb = None                     # track's choice: the first angle with the largest r0
                for k, r in enumerate(sw):
                    if r and (tb is None or r[0] > tb[0]):
                        tb = (r[0], r[1], ANGLES[k] * 0.5)
                if tb is None:
                    per.append(None)
                    continue
                per.append([tb[0], tb[1], tb[2]])
                cand = (tb[0], si, f, tb[2], tb[1])
                if best is None or cand[0] > best[0]:
                    best = cand
                candn = (tb[0] / ns ** 2, si, f, tb[2], tb[1])
                if bestn is None or candn[0] > bestn[0]:
                    bestn = candn
        if best is None:
            return dict(raw=None, per_sample=None, per=per)
        gate = sum(1 for x in per if x and x[1] > 1.2)
        return dict(raw=best[0], per_sample=bestn[0], at=dict(start=best[1], factor=best[2], angle=best[3], contrast=round(best[4], 5)),
                    at_per_sample=dict(start=bestn[1], factor=bestn[2], angle=bestn[3], contrast=round(bestn[4], 5)),
                    passes_gate=gate, per=per)


def score_one(name):
    ns = runs.load_ns()
    tr = runs.truth()[name]
    t = time.process_time(); w = time.time()
    R = Replica(tr['path'], ns.cos_sin)
    load = (round(time.process_time() - t, 3), round(time.time() - w, 3))
    rows = []
    for k, p in list(enumerate(runs.RUNGS)) + [('truth', tr['pitch_px'])]:
        t = time.process_time(); w = time.time()
        s = R.score(p)
        s.update(rung=k, pitch=p, cpu_s=round(time.process_time() - t, 3), wall_s=round(time.time() - w, 3))
        rows.append(s)
    print('%s done, %.1f s cpu' % (name, sum(r['cpu_s'] for r in rows)), file=sys.stderr, flush=True)
    return dict(name=name, cls=tr['cls'], truth_pitch=tr['pitch_px'], load_cpu_s=load[0], load_wall_s=load[1], rows=rows)


# ------------------------------------------------------------------ pure Python, the reader's own phase
def py_one(job):
    name, k = job
    ns = runs.load_ns()
    tr = runs.truth()[name]
    p0 = tr['pitch_px'] if k == 'truth' else runs.RUNGS[k]
    sc = ns.Scan(tr['path'], 200 * p0)
    sc.pitch = p0                                        # exactly the rung (the dpi round trip may differ in the last bit)
    t = time.process_time(); w = time.time()
    best, per = None, []
    for si, (fy, fx) in enumerate(runs.STARTS):          # find_lattice's loops, track's first loop
        cy, cx = sc.H * fy, sc.W * fx
        for f in runs.FACTORS:
            p = sc.pitch * f
            sc.aperture(p)
            tb = None
            for tt in ANGLES:
                c, s = ns.cos_sin(tt * 0.5)
                lat = (cy, cx, p * c, -p * s, p * s, p * c)
                r = sc.phase(lat, 0, 0, 8, 1)
                if r and (tb is None or r[0] > tb[0]):
                    tb = (r[0], r[3], tt * 0.5)
            per.append(None if tb is None else [tb[0], tb[1], tb[2]])
            if tb and (best is None or tb[0] > best[0]):
                best = (tb[0], si, f, tb[2])
    cpu, wall = time.process_time() - t, time.time() - w
    print('%s %s %.1f s cpu' % (name, k, cpu), file=sys.stderr, flush=True)
    return dict(name=name, rung=k, pitch=p0, raw=None if best is None else best[0],
                at=None if best is None else dict(start=best[1], factor=best[2], angle=best[3]),
                per=per, cpu_s=round(cpu, 3), wall_s=round(wall, 3))


def _wrap(arg):
    fn, job = arg
    try:
        return job, fn(job)
    except Exception:                                      # noqa: BLE001
        import traceback
        return job, dict(error=traceback.format_exc())


def run_pool(fn, jobs, outfile, n):
    os.makedirs(OUT, exist_ok=True)
    done = set()
    if os.path.exists(outfile):
        for ln in open(outfile):
            r = json.loads(ln)
            if 'error' not in r:
                done.add(json.dumps(r['_job']))
    todo = [j for j in jobs if json.dumps(j) not in done]
    print('%d jobs, %d to run on %d processes' % (len(jobs), len(todo), n), flush=True)
    t0 = time.time()
    with Pool(n, maxtasksperchild=1) as pool:
        for job, r in pool.imap_unordered(_wrap, [(fn, j) for j in todo]):
            r['_job'] = job
            with open(outfile, 'a') as f:
                f.write(json.dumps(r) + '\n')
            print('[%7.1fs] %s done%s' % (time.time() - t0, json.dumps(job), ' ERROR' if 'error' in r else ''), flush=True)


# ------------------------------------------------------------------ collect
def load_jsonl(p):
    return [json.loads(ln) for ln in open(p)] if os.path.exists(p) else []


def nearest(p):
    k = min(range(len(runs.RUNGS)), key=lambda k: abs(math.log(runs.RUNGS[k] / p)))
    return k if abs(math.log(runs.RUNGS[k] / p)) <= math.log(1.04) + 1e-12 else None


def ranks(scores):
    """1-based rank of each rung by descending score; None scores last."""
    order = sorted(range(len(scores)), key=lambda k: (scores[k] is None, -(scores[k] or 0)))
    rk = [0] * len(scores)
    for i, k in enumerate(order):
        rk[k] = i + 1
    return rk, order


def _start0(x, norm):
    """The score of find_lattice's first start point and factor 1 alone (its first sweep)."""
    v = x['per'][0] if x.get('per') else None
    if v is None:
        return None
    ap, st = aperture(x['pitch'])
    return v[0] / len(range(0, ap, st)) ** 4 if norm else v[0]


def _contrast(x, first=False):
    """phase's best/worst (r[3]) at the angle track takes; the largest over the 27 sweeps, or the first sweep's."""
    v = [y[1] for y in (x.get('per') or [])[:1 if first else None] if y]
    return max(v) if v else None


KEYS = {'raw': lambda x: x['raw'], 'per_sample': lambda x: x['per_sample'],
        'start0_f1_raw': lambda x: _start0(x, False), 'start0_f1_per_sample': lambda x: _start0(x, True),
        'contrast': _contrast, 'start0_f1_contrast': lambda x: _contrast(x, True)}


def collect():
    T = runs.truth()
    S = {r['name']: r for r in load_jsonl(SCORES) if 'error' not in r}
    PY = [r for r in load_jsonl(PYREC) if 'error' not in r]
    LAD = {r['name']: r for r in load_jsonl(os.path.join(runs.RUNS, 'ladder.jsonl')) if 'name' in r}
    images = {}
    rel = {'p/3': 1 / 3, 'p/2': 1 / 2, '2p': 2, '3p': 3, '4p': 4}
    for name, r in sorted(S.items()):
        tp = r['truth_pitch']
        rows = [x for x in r['rows'] if x['rung'] != 'truth']
        tru = next(x for x in r['rows'] if x['rung'] == 'truth')
        k0 = nearest(tp)
        o = dict(cls=r['cls'], truth_pitch=tp, nearest_rung=k0,
                 nearest_rung_pitch=None if k0 is None else round(runs.RUNGS[k0], 4))
        for key in KEYS:
            sc = [KEYS[key](x) for x in rows]
            rk, order = ranks(sc)
            top = order[0] if sc[order[0]] is not None else None
            d = dict(rank_of_nearest=None if k0 is None else rk[k0],
                     top=top, top_pitch_over_truth=None if top is None else round(runs.RUNGS[top] / tp, 4),
                     top3=[k for k in order[:3]],
                     related={lab: (lambda kk: None if kk is None else dict(rung=kk, rank=rk[kk]))(nearest(tp * m))
                              for lab, m in rel.items()},
                     truth_score_over_top=None if top is None or KEYS[key](tru) is None else round(KEYS[key](tru) / sc[top], 4),
                     truth_beats_all_rungs=None if KEYS[key](tru) is None else all(s is None or KEYS[key](tru) >= s for s in sc),
                     scores=[None if s is None else round(s, 6) for s in sc])
            d['class'] = (None if k0 is None else 'first' if rk[k0] == 1 else 'top 3' if rk[k0] <= 3 else 'lower')
            o[key] = d
        o['numpy_cpu_s_per_rung'] = [x['cpu_s'] for x in rows]
        o['numpy_cpu_s_22'] = round(sum(x['cpu_s'] for x in rows), 2)
        o['top_contrast'] = [None if x.get('at') is None else x['at']['contrast'] for x in rows]
        o['passes_gate'] = [x.get('passes_gate') for x in rows]
        L = LAD.get(name)
        if L and k0 is not None:
            tt = [x.get('t_total') for x in L['rungs']]
            cert = [x['certified'] for x in L['rungs']]
            def walk(order):
                s, n = 0.0, 0
                for k in order:
                    n += 1
                    if tt[k] is None:
                        return None
                    s += tt[k]
                    if cert[k]:
                        return dict(rungs_tried=n, ladder_s=round(s, 2), rung=k)
                return dict(rungs_tried=n, ladder_s=round(s, 2), rung=None)
            o['ladder'] = dict(order_ascending=walk(range(22)),
                               order_ranked_raw=walk(ranks([x['raw'] for x in rows])[1]),
                               order_ranked_per_sample=walk(ranks([x['per_sample'] for x in rows])[1]),
                               order_ranked_contrast=walk(ranks([KEYS['contrast'](x) for x in rows])[1]),
                               order_ranked_start0_contrast=walk(ranks([KEYS['start0_f1_contrast'](x) for x in rows])[1]),
                               first_cert_rung=L['first_cert_rung'], cert_rungs=L['cert_rungs'],
                               ladder_s=L['ladder_s'], stop_at_first_s=L['stop_at_first_s'])
        images[name] = o
    # per class
    order = list(BRIEF) + sorted({o['cls'] for o in images.values()} - set(BRIEF))
    groups = [(c, [n for n, o in images.items() if o['cls'] == c]) for c in order]
    groups += [("the brief's 89", [n for n, o in images.items() if o['cls'] in BRIEF]), ('all', list(images))]
    summ = {}
    for c, ns_ in groups:
        d = dict(n=len(ns_), no_nearest_rung=[n for n in ns_ if images[n]['nearest_rung'] is None])
        for key in KEYS:
            cl = [images[n][key]['class'] for n in ns_ if images[n]['nearest_rung'] is not None]
            d[key] = dict(first=cl.count('first'), top3=cl.count('first') + cl.count('top 3'), lower=cl.count('lower'),
                          lower_images={n: dict(rank=images[n][key]['rank_of_nearest'],
                                                top_over_truth=images[n][key]['top_pitch_over_truth'])
                                        for n in ns_ if images[n][key]['class'] == 'lower'},
                          related_rank_median={lab: (lambda v: statistics.median(v) if v else None)(
                              [images[n][key]['related'][lab]['rank'] for n in ns_ if images[n][key]['related'][lab]])
                              for lab in rel},
                          related_n={lab: sum(1 for n in ns_ if images[n][key]['related'][lab]) for lab in rel},
                          related_rank1={lab: sum(1 for n in ns_ if images[n][key]['related'][lab]
                                                  and images[n][key]['related'][lab]['rank'] == 1) for lab in rel})
        summ[c] = d
    changed = [n for n, o in images.items() if o['nearest_rung'] is not None and o['raw']['rank_of_nearest'] != o['per_sample']['rank_of_nearest']]
    # numpy vs pure Python
    agree = []
    for p in PY:
        r = S.get(p['name'])
        if not r:
            continue
        x = next(x for x in r['rows'] if x['rung'] == p['rung'])
        rel_err = None if p['raw'] is None or x['raw'] is None else abs(x['raw'] / p['raw'] - 1)
        per_ok = all((a is None and b is None) or (a is not None and b is not None and abs(a[0] / b[0] - 1) < 1e-9
                                                     and a[2] == b[2])
                     for a, b in zip(x['per'], p['per']))
        agree.append(dict(name=p['name'], rung=p['rung'], pitch=round(p['pitch'], 4), py_raw=p['raw'], np_raw=x['raw'],
                          rel_err=rel_err, same_none=(p['raw'] is None) == (x['raw'] is None),
                          all_27_best_angles_and_scores_agree=per_ok, py_cpu_s=p['cpu_s'], py_wall_s=p['wall_s'],
                          np_cpu_s=x['cpu_s']))
    py_full = {}
    for n in sorted({a['name'] for a in agree}):
        aa = [a for a in agree if a['name'] == n and a['rung'] != 'truth']
        if len(aa) == 22:
            py_full[n] = dict(py_cpu_s_22_rungs=round(sum(a['py_cpu_s'] for a in aa), 1),
                              py_wall_s_22_rungs=round(sum(a['py_wall_s'] for a in aa), 1),
                              py_cpu_s_per_rung_median=round(statistics.median(a['py_cpu_s'] for a in aa), 2),
                              py_cpu_s_per_rung=[a['py_cpu_s'] for a in sorted(aa, key=lambda a: a['rung'])])
    rec = dict(made=time.strftime('%Y-%m-%d %H:%M'), method=__doc__.split('Modes:')[0].strip(),
               rungs=[round(p, 4) for p in runs.RUNGS], starts=runs.STARTS, factors=runs.FACTORS,
               normalisation='per sample: r0 / ceil(ap/step)^4 (the variance of the box mean pixel)',
               keys=dict(raw='the brief: best r0 over 9 starts x 3 factors x 41 angles', per_sample='the same, each r0 per sample',
                         start0_f1_raw='find_lattice\'s first sweep alone (start (0.5, 0.5), factor 1): one sweep a rung',
                         start0_f1_per_sample='the same, per sample',
                         contrast='not the brief\'s normalisation, an extra: phase\'s best/worst variance r[3] at the angle track takes, largest over the 27 sweeps (scale-free; track gates it at 1.2)',
                         start0_f1_contrast='the same, the first sweep alone'),
               rank_class='first / top 3 / lower: the rank of the rung nearest the truth (within 4 %) among the 22',
               summary=summ, rank_changed_by_normalisation=changed,
               numpy_vs_python=agree, python_cost=py_full,
               numpy_cpu_s_per_rung_median=statistics.median(c for o in images.values() for c in o['numpy_cpu_s_per_rung']),
               images=images)
    if 'plain_1200' in images and 'plain_1200' in py_full:
        o = images['plain_1200']
        rec['plain_1200'] = dict(rank_cpu_s_pure_python=py_full['plain_1200']['py_cpu_s_22_rungs'],
                                 ladder_s=o['ladder']['ladder_s'], stop_at_first_s=o['ladder']['stop_at_first_s'],
                                 ladder=o['ladder'], note='ladder times are the first round\'s wall times under shared load',
                                 start0_rank_cpu_s_derived=round(py_full['plain_1200']['py_cpu_s_22_rungs'] / 27, 1),
                                 start0_note='derived, not timed: one sweep of the 27 a rung, the 22 rungs\' pure-Python time / 27')
    json.dump(rec, open(os.path.join(OUT, 'ranker.json'), 'w'), indent=1)
    for c, d in summ.items():
        print('%-18s n=%3d nonear %d  ' % (c, d['n'], len(d['no_nearest_rung'])) + '  '.join(
            '%s %d/%d/%d' % (k, d[k]['first'], d[k]['top3'], d[k]['lower']) for k in KEYS))
    print('changed by normalisation:', changed)
    print('python cost:', {k: {x: v for x, v in d.items() if x != 'py_cpu_s_per_rung'} for k, d in py_full.items()})


def main():
    a = sys.argv
    what = a[1]
    n = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 1
    T = runs.truth()
    names = sorted(T, key=lambda x: -T[x]['size_hw'][0] * T[x]['size_hw'][1])
    if '--only' in a:
        names = a[a.index('--only') + 1].split(',')
    if what == 'score':
        run_pool(score_one, names, SCORES, n)
    elif what == 'py':
        rr = (list(range(22)) + ['truth']) if '--rungs' not in a else [
            x if x == 'truth' else int(x) for x in a[a.index('--rungs') + 1].split(',')]
        run_pool(py_one, [[nm, k] for nm in names for k in rr], PYREC, n)
    elif what == 'collect':
        collect()


if __name__ == '__main__':
    main()
