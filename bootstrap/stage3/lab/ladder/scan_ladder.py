"""Card 5.8, 2026-11-04, B1: the scan tests of the ladder's harness copy.

lab/ladder/c_ladder.py (c_readable.py with the ruled change: no dpi, the
ladder of trial pitches LADDER_P0 x 1.08^k, k < LADDER_K, in the order of the
coarse sweep at the page's centre, N2 and D16) is loaded as b.py writes c.py:
the chain build's build/sheets/stage1/upper/b.py[:S2] in front, then the
copy, one namespace (as lab/dpi/runs.py load_ns does for c_readable.py).
c_readable.py is not touched.  Each image is read by one fresh Receiver
through the copy's own read_scan(name), no dpi given; the namespace only is
instrumented (lab/dpi/round2/harness.py's way): Scan.__init__, Scan.sweep,
Scan.find_lattice (one record per rung tried), Scan.track (one record per
start point), Scan.first_tile, Receiver.place_page, Receiver.decode_tile.
Every segment carries wall time (perf_counter) and process time
(time.process_time, this worker process only).

The sweeps made before the first find_lattice are the ranker's (read_scan's
sort key, one per rung at the page's centre); the later ones are the lock's
first step inside track.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/ladder/scan_ladder.py [--jobs 3] [--only A,B] [--redo]

Records: build/stage3-revamp/ladder/runs/scan.jsonl (one JSON line per
image, appended; a name already recorded is skipped unless --redo); the
worker's per-rung lines on stderr.  Images are read only, never written.
"""
import argparse
import contextlib
import io
import json
import math
import os
import re
import sys
import time
import traceback
import types
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
COPY = os.path.join(HERE, 'c_ladder.py')
CHAIN = os.path.join(BOOT, 'build', 'sheets', 'stage1', 'upper')
DPI = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi')
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'ladder')
RUNS = os.path.join(OUT, 'runs')
JSONL = os.path.join(RUNS, 'scan.jsonl')

REAL = ['a_1200', 'a_600', 'b_600', 'c_600', 'd01_600', 'd05_600', 'b_300', 'c_300', 'b_1200']
RENDERS = ['plain_1200', 'plain_600', 'plain_300', 'plain_400', 'area_300', 'area_400',
           'rotated_1200_+10', 'scaled_1200_0.95', 'scaled_1200_1.05', 'crop_1200_half_centre',
           'crop_1200_quarter_centre', 'cropsweep_600_25mm', 'blursweep_600_b1.3',
           'blursweep_600_b1.4', 'arch_p0', 'arch40_p0']


def images():
    """name -> (kind, truth record), from the real round's and the first
    and second rounds' truth.json."""
    out = {}
    for r in json.load(open(os.path.join(DPI, 'real', 'truth.json')))['images']:
        out[r['name']] = ('real', r)
    for p in (os.path.join(DPI, 'truth.json'), os.path.join(DPI, 'round2', 'truth.json')):
        for r in json.load(open(p))['images']:
            out.setdefault(r['name'], ('render', r))
    return out


def load_ns():
    s2 = json.load(open(os.path.join(CHAIN, 'build.json')))['s2']
    pre = open(os.path.join(CHAIN, 'b.py'), 'rb').read()[:s2]
    m = types.ModuleType('c_ladder_scan')
    m.__file__ = COPY
    exec(compile(pre + open(COPY, 'rb').read(), COPY, 'exec'), m.__dict__)
    return m


class Clock:
    def __init__(self):
        self.w, self.c = time.perf_counter(), time.process_time()

    def lap(self):
        return time.perf_counter() - self.w, time.process_time() - self.c


def geom(lat):
    oy, ox, ay, ax, by, bx = lat
    la, lb = math.hypot(ay, ax), math.hypot(by, bx)
    return dict(la=round(la, 5), lb=round(lb, 5), pitch=round((la + lb) / 2, 5),
                angle_deg=round(math.degrees(math.atan2(-ax, ay)), 4),
                ortho_cos=round((ay * by + ax * bx) / (la * lb), 5))


def instrument(m, rec, name, log):
    S, Rx = m.Scan, m.Receiver
    o_init, o_sweep, o_find, o_track = S.__init__, S.sweep, S.find_lattice, S.track
    o_first, o_place, o_decode = S.first_tile, Rx.place_page, Rx.decode_tile
    P0, K = m.LADDER_P0, m.LADDER_K
    acc = dict(sweep_rank=[0.0, 0.0], sweep_lock=[0.0, 0.0], track=[0.0, 0.0], first_tile=[0.0, 0.0],
               place=[0.0, 0.0], decode=[0.0, 0.0], init=[0.0, 0.0])
    rec['acc'] = acc
    rec['rank'] = []
    rec['rungs'] = []
    rec['decode'] = []

    def add(key, w, c):
        acc[key][0] += w
        acc[key][1] += c

    def rung_of(p):
        return int(round(math.log(p / P0) / math.log(1.08)))

    def init(self, nm):
        k = Clock()
        o_init(self, nm)
        add('init', *k.lap())

    def sweep(self, cy, cx, p):
        k = Clock()
        best = o_sweep(self, cy, cx, p)
        w, c = k.lap()
        if not rec['rungs']:                    # before the first rung: the ranker's key
            add('sweep_rank', w, c)
            row = dict(k=rung_of(p), p=round(p, 5), cy=round(cy, 1), cx=round(cx, 1),
                       wall=round(w, 4), cpu=round(c, 4))
            if best:
                r, lat = best
                row.update(score=r[3], var=r[0], di=round(r[1], 4), dj=round(r[2], 4),
                           angle_deg=round(math.degrees(math.atan2(lat[4], lat[5])), 2))
            else:
                row.update(score=None)
            rec['rank'].append(row)
        else:
            add('sweep_lock', w, c)
            st = rec['rungs'][-1]['tracks']
            if st:
                st[-1]['sweep_wall'] = round(w, 4)
                st[-1]['sweep_cpu'] = round(c, 4)
                st[-1]['sweep_score'] = best[0][3] if best else None
        return best

    def find_lattice(self):
        rec['rungs'].append(dict(k=rung_of(self.pitch), p=round(self.pitch, 5), tracks=[], places=[]))
        yield from o_find(self)

    def track(self, cy, cx, p):
        cur = rec['rungs'][-1]
        cur['tracks'].append(dict(cy=round(cy, 1), cx=round(cx, 1)))
        k = Clock()
        lat = o_track(self, cy, cx, p)
        w, c = k.lap()
        add('track', w, c)
        t = cur['tracks'][-1]
        t.update(wall=round(w, 4), cpu=round(c, 4), lattice=lat is not None)
        if lat:
            t.update(geom(lat))
        return lat

    def first_tile(self, lat, ci, cj):
        k = Clock()
        hit = o_first(self, lat, ci, cj)
        w, c = k.lap()
        add('first_tile', w, c)
        rec['_blocks'].append(dict(ci=ci, cj=cj, wall=round(w, 3), cpu=round(c, 3), hit=hit is not None,
                                   **(dict(word_err=hit[0], rot=hit[1], counter=hit[4]) if hit else {})))
        return hit

    def place_page(self, sc, lat):
        rec['_blocks'] = []
        k = Clock()
        placed = o_place(self, sc, lat)
        w, c = k.lap()
        add('place', w, c)
        cur = rec['rungs'][-1]
        row = dict(track=len(cur['tracks']) - 1, wall=round(w, 3), cpu=round(c, 3),
                   placed=len(placed) if placed else 0, blocks=rec['_blocks'], **geom(lat))
        cur['places'].append(row)
        log('%s rung k=%d p=%.3f lattice %s pitch %.4f placed %d (%.1fs cpu)' % (
            name, cur['k'], cur['p'], len(cur['places']), row['pitch'], row['placed'], c))
        return placed

    def decode_tile(self, sc, lat, tile, dd, counter):
        k = Clock()
        r = o_decode(self, sc, lat, tile, dd, counter)
        w, c = k.lap()
        add('decode', w, c)
        rec['decode'].append(bool(r))
        return r

    S.__init__, S.sweep, S.find_lattice, S.track, S.first_tile = init, sweep, find_lattice, track, first_tile
    Rx.place_page, Rx.decode_tile = place_page, decode_tile


def ranked_order(rank, K):
    """read_scan's order, recomputed from the recorded scores: the rungs
    descending by score (None: 0), stable."""
    sc = {r['k']: (r['score'] if r['score'] is not None else 0) for r in rank}
    return sorted(range(K), reverse=True, key=lambda k: sc[k])


def read_one(name):
    kind, tr = images()[name]
    truth = tr.get('pitch_px')
    m = load_ns()
    K, P0 = m.LADDER_K, m.LADDER_P0
    rungs_px = [P0 * 1.08 ** k for k in range(K)]

    def log(s):
        print('[%s] %s' % (time.strftime('%H:%M:%S'), s), file=sys.stderr, flush=True)

    rec = {}
    instrument(m, rec, name, log)
    rx = m.Receiver()
    out = io.StringIO()
    log('%s start (%s, truth pitch %s, %s)' % (name, kind, truth, tr.get('size_hw')))
    k = Clock()
    err = None
    try:
        with contextlib.redirect_stdout(out):
            line = rx.read_scan(tr['path'])
    except Exception:          # noqa: BLE001
        line, err = None, traceback.format_exc()
    wall, cpu = k.lap()
    printed = out.getvalue().splitlines()
    acc = rec['acc']
    rank = sorted(rec['rank'], key=lambda r: r['k'])
    order = ranked_order(rank, K) if len(rank) == K else None
    tried = [r['k'] for r in rec['rungs']]
    res = dict(name=name, kind=kind, cls=tr.get('cls'), path=tr['path'], size_hw=tr.get('size_hw'),
               truth_pitch=truth, ladder=dict(P0=P0, K=K, rungs_px=[round(p, 5) for p in rungs_px]),
               line=line, printed=printed, error=err,
               wall_s=round(wall, 3), cpu_s=round(cpu, 3),
               times={key: dict(wall=round(v[0], 3), cpu=round(v[1], 3)) for key, v in acc.items()},
               rank=rank, ranked_order=order, tried=tried, rungs=[])
    res['order_matches_tried'] = order is not None and order[:len(tried)] == tried
    if truth:
        nearest = min(range(K), key=lambda j: abs(math.log(rungs_px[j] / truth)))
        res.update(nearest_rung=nearest, nearest_rung_pitch=round(rungs_px[nearest], 5),
                   nearest_rank=order.index(nearest) if order else None)
    placing = None
    for i, r in enumerate(rec['rungs']):
        tw = sum(t.get('wall', 0) for t in r['tracks']) + sum(p['wall'] for p in r['places'])
        tc = sum(t.get('cpu', 0) for t in r['tracks']) + sum(p['cpu'] for p in r['places'])
        found = sum(t.get('lattice', False) for t in r['tracks'])
        nothing = sum(1 for p in r['places'] if not p['placed'])
        placed_here = any(p['placed'] for p in r['places'])
        ending = ('placed' if placed_here else 'N2' if nothing >= 2 else
                  'exhausted' if len(r['tracks']) == 9 else 'other')
        row = dict(order=i, k=r['k'], p=r['p'], tracks=len(r['tracks']), lattices_found=found,
                   lattices_placed_nothing=nothing, n2=ending == 'N2', ending=ending,
                   wall=round(tw, 3), cpu=round(tc, 3), track_list=r['tracks'], places=r['places'])
        res['rungs'].append(row)
        if placed_here and placing is None:
            placing = row
    res['n2_events'] = sum(r['n2'] for r in res['rungs'])
    res['rungs_tried'] = len(res['rungs'])
    if placing:
        pl = [p for p in placing['places'] if p['placed']][0]
        res['placing'] = dict(k=placing['k'], trial_pitch=placing['p'], order=placing['order'],
                              la=pl['la'], lb=pl['lb'], pitch=pl['pitch'], angle_deg=pl['angle_deg'],
                              ortho_cos=pl['ortho_cos'],
                              pitch_err_pct=round(100 * (pl['pitch'] / truth - 1), 3) if truth else None)
        before = res['rungs'][:placing['order']]
        res['before_placing'] = dict(rungs=len(before), wall=round(sum(r['wall'] for r in before), 3),
                                     cpu=round(sum(r['cpu'] for r in before), 3))
    else:
        res['placing'] = None
    m_ = re.search(r'tiles placed (\d+)/(\d+), decoded (\d+), certified (\d+)', line or '')
    res['placed'] = int(m_.group(1)) if m_ else 0
    res['decoded'] = int(m_.group(3)) if m_ else 0
    res['certified'] = int(m_.group(4)) if m_ else 0
    ms = re.search(r'symbols held (\d+) / needed (\d+); (\w+)', line or '')
    res['state'] = ms.group(3) if ms else None
    mp = re.search(r': page (\d+), turn (\d+)', line or '')
    if mp:
        res.update(page=int(mp.group(1)), turn=int(mp.group(2)))
    res['decode_calls'] = len(rec['decode'])
    res['d16'] = (res['decoded'] == 16 and res['certified'] == 0 and res['placed'] > 16)
    res['sweep'] = dict(wall=round(acc['sweep_rank'][0] + acc['sweep_lock'][0], 3),
                        cpu=round(acc['sweep_rank'][1] + acc['sweep_lock'][1], 3),
                        rank_wall=round(acc['sweep_rank'][0], 3), rank_cpu=round(acc['sweep_rank'][1], 3),
                        lock_wall=round(acc['sweep_lock'][0], 3), lock_cpu=round(acc['sweep_lock'][1], 3))
    res['lock'] = dict(wall=round(acc['track'][0], 3), cpu=round(acc['track'][1], 3))
    res['decode_s'] = dict(wall=round(acc['decode'][0], 3), cpu=round(acc['decode'][1], 3))
    v = rx.vol
    if v is not None:
        res['volume_state'] = v.state()
    log('%s done: %s (%.1f s wall, %.1f s cpu)' % (name, line, wall, cpu))
    return res


def _wrap(name):
    t = Clock()
    try:
        r = read_one(name)
    except Exception:          # noqa: BLE001
        r = dict(name=name, error=traceback.format_exc())
    w, c = t.lap()
    r['job_wall_s'], r['job_cpu_s'] = round(w, 3), round(c, 3)
    r['pid'] = os.getpid()
    r['finished'] = time.strftime('%Y-%m-%d %H:%M:%S')
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--only', default='')
    ap.add_argument('--redo', action='store_true')
    a = ap.parse_args()
    names = [n for n in a.only.split(',') if n] if a.only else REAL + RENDERS
    known = images()
    for n in names:
        assert n in known, n
    os.makedirs(RUNS, exist_ok=True)
    done = set()
    if os.path.exists(JSONL) and not a.redo:
        for ln in open(JSONL):
            r = json.loads(ln)
            if not r.get('error') or r.get('line') is not None:
                done.add(r['name'])
    todo = [n for n in names if n not in done]
    print('%d images, %d recorded, %d to read on %d processes' % (len(names), len(names) - len(todo),
                                                                  len(todo), a.jobs), flush=True)
    t0 = time.perf_counter()
    with Pool(a.jobs, maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(_wrap, todo):
            with open(JSONL, 'a') as f:
                f.write(json.dumps(r) + '\n')
            print('[%8.1fs] %s: %s' % (time.perf_counter() - t0, r['name'], r.get('line') or r.get('error')),
                  flush=True)
    print('all done in %.1f s' % (time.perf_counter() - t0), flush=True)


if __name__ == '__main__':
    main()
