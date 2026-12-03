"""Card 5.8 on real scans, phase A: the pitch seeds and the phase ranker on
the flatbed scans of build/stage3-revamp/dpi/real/truth.json (truth_real.py).

Per scan, in its own worker process (Pool, maxtasksperchild=1), the file read
once, and for every estimator its result, wall (perf_counter) and process
time (time.process_time):
  E1        pitch.edge_pitch (merge=True, peak v=3), the reported E1
  e1min     e1min.pitch, E1's compact readable form
  e1mini    e1mini.P, hand-minified
  trough    round2/trough_readable.trough_pitch -> (pitch, confidence)
  troughmin round2/trough_mini.T
  E2        pitch.spectral_pitch (numpy), the image array built outside its clock
the error in % against truth's pitch_px, within 4 % / 8 %, and where the
estimate is a multiple or a fraction (2x, 3x, 0.5x, 1/3x within 4 %); whether
the readable and minified forms agree exactly (E1 == e1min == e1mini,
trough == troughmin).

The phase ranker: round2/ranker.Replica (the numpy replica of find_lattice's
first scores) on the 22 rungs runs.RUNGS and at the true pitch, scored by
ranker.KEYS; ranker.ranks()/nearest() give the rank of the rung nearest the
truth (within 4 %, else None: the 300 dpi scans' 1.5 px is below rung 0) and
of the rungs nearest p/3, p/2, 2p, 3p, 4p.

Records: build/stage3-revamp/dpi/real/seeds.jsonl (one line per scan,
resumable) and seeds.json (per scan plus a summary).

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/real/seeds_real.py [--jobs 4] [--only a_600,b_300]
    ... seeds_real.py collect
"""
import argparse, json, math, os, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
DPI = os.path.dirname(HERE)
sys.path.insert(0, DPI)
sys.path.insert(0, os.path.join(DPI, 'round2'))
import runs                                           # noqa: E402
import pitch as PT                                    # noqa: E402
import e1min                                          # noqa: E402
import e1mini                                         # noqa: E402
import trough_readable                                # noqa: E402
import trough_mini                                    # noqa: E402
import ranker                                         # noqa: E402

BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi', 'real')
TRUTH = os.path.join(OUT, 'truth.json')
JSONL = os.path.join(OUT, 'seeds.jsonl')
SEEDS = os.path.join(OUT, 'seeds.json')
EST = ('E1', 'e1min', 'e1mini', 'trough', 'troughmin', 'E2')
REL = {'1/3x': 1 / 3, '0.5x': 0.5, '2x': 2.0, '3x': 3.0, '4x': 4.0}


def truth():
    return {r['name']: r for r in json.load(open(TRUTH))['images']}


def clocked(fn, *a, **k):
    w, c = time.perf_counter(), time.process_time()
    r = fn(*a, **k)
    return r, round(time.perf_counter() - w, 4), round(time.process_time() - c, 4)


def judge(p, truth_p):
    if p is None:
        return dict(pitch=None, err_pct=None, within4=False, within8=False, relation=None)
    q = p / truth_p
    rel = next((lab for lab, m in REL.items() if abs(q / m - 1) <= 0.04), None)
    return dict(pitch=p, err_pct=round(100 * (q - 1), 3), within4=abs(q - 1) <= 0.04,
                within8=abs(q - 1) <= 0.08, ratio=round(q, 4), relation=rel)


def seed_one(name):
    import numpy as np
    tr = truth()[name]
    tp = tr['pitch_px']
    raw = open(tr['path'], 'rb').read()
    W, H, maxv, off = PT.header(raw)
    bpp = 2 if maxv > 255 else 1
    out = dict(name=name, print=tr['print'], dpi=tr['dpi'], truth_pitch=tp, size_hw=[H, W])
    est = {}
    r, w, c = clocked(PT.edge_pitch, raw, off, W, H, bpp)
    est['E1'] = dict(judge(r['pitch'], tp), wall_s=w, cpu_s=c)
    r, w, c = clocked(e1min.pitch, raw, off, W, H, bpp)
    est['e1min'] = dict(judge(r, tp), wall_s=w, cpu_s=c)
    r, w, c = clocked(e1mini.P, raw, off, W, H, bpp)
    est['e1mini'] = dict(judge(r, tp), wall_s=w, cpu_s=c)
    r, w, c = clocked(trough_readable.trough_pitch, raw, off, W, H, bpp)
    est['trough'] = dict(judge(None if r is None else r[0], tp), confidence=None if r is None else r[1], wall_s=w, cpu_s=c)
    tr_raw = r
    r, w, c = clocked(trough_mini.T, raw, off, W, H, bpp)
    est['troughmin'] = dict(judge(None if r is None else r[0], tp), confidence=None if r is None else r[1], wall_s=w, cpu_s=c)
    out['agree'] = dict(e1_forms_exact=est['E1']['pitch'] == est['e1min']['pitch'] == est['e1mini']['pitch'],
                        trough_forms_exact=tr_raw == r)
    lw, lc = time.perf_counter(), time.process_time()
    img = np.frombuffer(raw, np.uint8, W * H * bpp, off)
    img = (img[::2] if bpp == 2 else img).reshape(H, W)
    load = (round(time.perf_counter() - lw, 4), round(time.process_time() - lc, 4))
    r, w, c = clocked(PT.spectral_pitch, img)
    est['E2'] = dict(judge(r['pitch'], tp), rotation=r.get('rotation'), contrast=r.get('contrast'),
                     fallback=r.get('fallback'), strong=r.get('strong'), wall_s=w, cpu_s=c,
                     array_wall_s=load[0], array_cpu_s=load[1])
    out['est'] = est
    del img, raw
    # the phase ranker
    ns = runs.load_ns()
    w0, c0 = time.perf_counter(), time.process_time()
    R = ranker.Replica(tr['path'], ns.cos_sin)
    rows = []
    for k, p in list(enumerate(runs.RUNGS)) + [('truth', tp)]:
        w, c = time.perf_counter(), time.process_time()
        s = R.score(p)
        s.update(rung=k, pitch=p, cpu_s=round(time.process_time() - c, 3), wall_s=round(time.perf_counter() - w, 3))
        rows.append(s)
    out['ranker_rows'] = rows
    out['ranker_wall_s'] = round(time.perf_counter() - w0, 3)
    out['ranker_cpu_s'] = round(time.process_time() - c0, 3)
    out['ranker'] = rank_summary(tp, rows)
    return out


def rank_summary(tp, rows):
    rr = [x for x in rows if x['rung'] != 'truth']
    tru = next(x for x in rows if x['rung'] == 'truth')
    k0 = ranker.nearest(tp)
    o = dict(nearest_rung=k0, nearest_rung_pitch=None if k0 is None else round(runs.RUNGS[k0], 4),
             note=None if k0 is not None else 'truth %.4g px has no rung within 4 %% (rung 0 = 2.5 px)' % tp)
    for key in ('raw', 'per_sample', 'contrast'):
        f = ranker.KEYS[key]
        sc = [f(x) for x in rr]
        rk, order = ranker.ranks(sc)
        top = order[0] if sc[order[0]] is not None else None
        rel = {}
        for lab, m in (('p/3', 1 / 3), ('p/2', 0.5), ('2p', 2), ('3p', 3), ('4p', 4)):
            kk = ranker.nearest(tp * m)
            rel[lab] = None if kk is None else dict(rung=kk, rung_pitch=round(runs.RUNGS[kk], 4), rank=rk[kk])
        ts = f(tru)
        o[key] = dict(rank_of_nearest=None if k0 is None else rk[k0], top=top,
                      top_pitch=None if top is None else round(runs.RUNGS[top], 4),
                      top_pitch_over_truth=None if top is None else round(runs.RUNGS[top] / tp, 4),
                      top3=order[:3], related=rel,
                      truth_score_over_top=None if top is None or ts is None else round(ts / sc[top], 4),
                      scores=[None if s is None else round(s, 6) for s in sc])
    return o


def _wrap(name):
    try:
        w, c = time.perf_counter(), time.process_time()
        r = seed_one(name)
        r['job_wall_s'] = round(time.perf_counter() - w, 3)
        r['job_cpu_s'] = round(time.process_time() - c, 3)
        return name, r
    except Exception:                                  # noqa: BLE001
        import traceback
        return name, dict(name=name, error=traceback.format_exc())


def load_jsonl():
    return [json.loads(l) for l in open(JSONL)] if os.path.exists(JSONL) else []


def run(names, n):
    done = {r['name'] for r in load_jsonl() if 'error' not in r}
    todo = [x for x in names if x not in done]
    # the big images first, so the pool's tail is short
    todo.sort(key=lambda x: -truth()[x]['bytes'])
    print('%d scans, %d to run on %d processes' % (len(names), len(todo), n), flush=True)
    t0 = time.perf_counter()
    with Pool(n, maxtasksperchild=1) as pool:
        for name, r in pool.imap_unordered(_wrap, todo):
            with open(JSONL, 'a') as f:
                f.write(json.dumps(r) + '\n')
            if 'error' in r:
                print('[%7.1fs] %s ERROR\n%s' % (time.perf_counter() - t0, name, r['error']), flush=True)
                continue
            e = r['est']
            print('[%7.1fs] %-8s truth %.4g  ' % (time.perf_counter() - t0, name, r['truth_pitch'])
                  + '  '.join('%s %s' % (k, '-' if e[k]['pitch'] is None else '%.4g(%+.1f%%)' % (e[k]['pitch'], e[k]['err_pct'])) for k in EST)
                  + '  rank raw %s ps %s  %.1f s' % (r['ranker']['raw']['rank_of_nearest'], r['ranker']['per_sample']['rank_of_nearest'], r['job_wall_s']),
                  flush=True)


def collect():
    T = truth()
    R = {}
    for r in load_jsonl():
        if 'error' not in r:
            R[r['name']] = r
    order = [n for n in T if n in R]
    per = {}
    for n in order:
        r = dict(R[n])
        r.pop('ranker_rows', None)
        per[n] = r
    summ = dict(by_print={}, by_dpi={}, all={})
    for e in EST:
        for grp, key in (('by_print', 'print'), ('by_dpi', 'dpi')):
            for v in sorted({T[n][key] for n in order}, key=str):
                ns_ = [n for n in order if T[n][key] == v]
                d = summ[grp].setdefault(str(v), dict(n=len(ns_)))
                d[e] = dict(within4=sum(R[n]['est'][e]['within4'] for n in ns_),
                            within8=sum(R[n]['est'][e]['within8'] for n in ns_),
                            multiples=sorted({R[n]['est'][e]['relation'] for n in ns_} - {None}))
        summ['all'][e] = dict(n=len(order), within4=sum(R[n]['est'][e]['within4'] for n in order),
                              within8=sum(R[n]['est'][e]['within8'] for n in order),
                              none=sum(R[n]['est'][e]['pitch'] is None for n in order),
                              median_cpu_s=sorted(R[n]['est'][e]['cpu_s'] for n in order)[len(order) // 2])
    summ['forms_agree'] = dict(e1=all(R[n]['agree']['e1_forms_exact'] for n in order),
                               trough=all(R[n]['agree']['trough_forms_exact'] for n in order))
    summ['ranker'] = {k: {cls: sum(1 for n in order if (R[n]['ranker'][k]['rank_of_nearest'] or 0) == 1) if cls == 'first' else
                          sum(1 for n in order if R[n]['ranker'][k]['rank_of_nearest'] is not None and R[n]['ranker'][k]['rank_of_nearest'] <= 3) if cls == 'top3' else
                          sum(1 for n in order if R[n]['ranker'][k]['rank_of_nearest'] is None)
                          for cls in ('first', 'top3', 'no_rung')} for k in ('raw', 'per_sample', 'contrast')}
    rec = dict(made=time.strftime('%Y-%m-%d %H:%M:%S'), truth=TRUTH, jsonl=JSONL, rungs=[round(x, 4) for x in runs.RUNGS],
               estimators=dict(E1='pitch.edge_pitch', e1min='e1min.pitch', e1mini='e1mini.P',
                               trough='round2/trough_readable.trough_pitch', troughmin='round2/trough_mini.T',
                               E2='pitch.spectral_pitch'),
               relation='the estimate over the truth within 4 % of 1/3, 1/2, 2, 3 or 4',
               missing=[n for n in T if n not in R], summary=summ, scans=per)
    json.dump(rec, open(SEEDS, 'w'), indent=1)
    print('wrote', SEEDS, '%d scans, missing %s' % (len(order), rec['missing']))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', nargs='?', default='run', choices=('run', 'collect'))
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--only')
    a = ap.parse_args()
    if a.mode == 'run':
        names = a.only.split(',') if a.only else list(truth())
        run(names, a.jobs)
    collect()


if __name__ == '__main__':
    main()
