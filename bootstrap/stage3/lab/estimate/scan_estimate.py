"""2026-11-04, B1 of the estimate: the scan tests of lab/estimate/c_estimate.py.

lab/estimate/c_estimate.py (c_readable.py with the three changes the owner
ordered on 2026-11-04: the edge estimate in front of the ladder, the rungs
walked outward from it by p / e + e / p; the progress lines; the tile map
after each capture) is loaded as b.py writes c.py: the chain build's
build/sheets/stage1/upper/b.py[:S2] in front, then the copy, one namespace
(lab/ladder/scan_ladder.py's way, adapted from it).  c_readable.py is not
touched.  Each image is read by one fresh Receiver through the copy's own
read_scan(name), no dpi given; the namespace only is instrumented:
Scan.__init__, Scan.estimate (its value and cost), Scan.sweep (every sweep is
now the lock's first step, inside track), Scan.find_lattice (one record per
rung tried; the time spent inside the generator is the rung's search cost),
Scan.track (one record per start point), Scan.first_tile,
Receiver.place_page (charged to the rung it ran on), Receiver.decode_tile.
Every segment carries wall time (perf_counter) and process time
(time.process_time, this worker process only).  stdout is captured line by
line with the wall second each line was completed (the progress lines' gaps).

Beside the images, one job '__pair__' feeds the real scans d01_600 (page 0)
then d05_600 (page 4) to ONE Receiver and keeps every line printed, so the
map's two-page block is seen on real pages.

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/estimate/scan_estimate.py [--jobs 3] [--only A,B] [--redo] [--no-pair]

Records: build/stage3-revamp/estimate/runs/scan.jsonl (one JSON line per
image or pair, appended; a name already recorded is skipped unless --redo);
the worker's per-rung lines on stderr.  Images are read only, never written.
Order: longest first, by the ladder copy's process seconds in
build/stage3-revamp/ladder/scan.json (the pair after the first two).
"""
import argparse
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
COPY = os.path.join(HERE, 'c_estimate.py')
CHAIN = os.path.join(BOOT, 'build', 'sheets', 'stage1', 'upper')
DPI = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi')
LADDER = os.path.join(BOOT, 'build', 'stage3-revamp', 'ladder')
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'estimate')
RUNS = os.path.join(OUT, 'runs')
JSONL = os.path.join(RUNS, 'scan.jsonl')
PAIR = ['d01_600', 'd05_600']
PAIR_NAME = '__pair__'

sys.path.insert(0, os.path.join(HERE, '..', 'ladder'))
from scan_ladder import REAL, RENDERS, images  # noqa: E402  (the same 25 images)


def load_ns():
    s2 = json.load(open(os.path.join(CHAIN, 'build.json')))['s2']
    pre = open(os.path.join(CHAIN, 'b.py'), 'rb').read()[:s2]
    m = types.ModuleType('c_estimate_scan')
    m.__file__ = COPY
    exec(compile(pre + open(COPY, 'rb').read(), COPY, 'exec'), m.__dict__)
    return m


class Clock:
    def __init__(self):
        self.w, self.c = time.perf_counter(), time.process_time()

    def lap(self):
        return time.perf_counter() - self.w, time.process_time() - self.c


class Lines:
    """A stdout stand-in: each completed line with the wall second (since
    t0) and the process second it was completed at."""

    def __init__(self):
        self.t0, self.c0 = time.perf_counter(), time.process_time()
        self.buf, self.lines = '', []

    def write(self, s):
        self.buf += s
        while '\n' in self.buf:
            ln, self.buf = self.buf.split('\n', 1)
            self.lines.append((round(time.perf_counter() - self.t0, 3),
                               round(time.process_time() - self.c0, 3), ln))
        return len(s)

    def flush(self):
        pass


def geom(lat):
    oy, ox, ay, ax, by, bx = lat
    la, lb = math.hypot(ay, ax), math.hypot(by, bx)
    return dict(la=round(la, 5), lb=round(lb, 5), pitch=round((la + lb) / 2, 5),
                angle_deg=round(math.degrees(math.atan2(-ax, ay)), 4),     # scan_ladder's
                angle_b_deg=round(math.degrees(math.asin(max(-1, min(1, by / lb)))), 4),  # the line's
                ortho_cos=round((ay * by + ax * bx) / (la * lb), 5))


def instrument(m, rec, name, log):
    S, Rx = m.Scan, m.Receiver
    o_init, o_est, o_sweep, o_find, o_track = S.__init__, S.estimate, S.sweep, S.find_lattice, S.track
    o_first, o_place, o_decode = S.first_tile, Rx.place_page, Rx.decode_tile
    P0 = m.LADDER_P0
    acc = dict(init=[0.0, 0.0], estimate=[0.0, 0.0], sweep=[0.0, 0.0], track=[0.0, 0.0],
               first_tile=[0.0, 0.0], place=[0.0, 0.0], decode=[0.0, 0.0])
    rec['acc'] = acc
    rec['rungs'] = []
    rec['decode'] = []
    rec['estimates'] = []

    def add(key, w, c):
        acc[key][0] += w
        acc[key][1] += c

    def rung_of(p):
        return int(round(math.log(p / P0) / math.log(1.08)))

    def init(self, nm):
        k = Clock()
        o_init(self, nm)
        add('init', *k.lap())

    def estimate(self):
        k = Clock()
        e = o_est(self)
        w, c = k.lap()
        add('estimate', w, c)
        rec['estimates'].append(dict(value=e, wall=round(w, 4), cpu=round(c, 4)))
        log('%s estimate %s (%.2fs cpu)' % (name, None if e is None else '%.4f' % e, c))
        return e

    def sweep(self, cy, cx, p):
        k = Clock()
        best = o_sweep(self, cy, cx, p)
        w, c = k.lap()
        add('sweep', w, c)
        if rec['rungs'] and rec['rungs'][-1]['tracks']:
            t = rec['rungs'][-1]['tracks'][-1]
            t['sweep_wall'], t['sweep_cpu'] = round(w, 4), round(c, 4)
            t['sweep_score'] = best[0][3] if best else None
        return best

    def find_lattice(self):
        cur = dict(k=rung_of(self.pitch), p=round(self.pitch, 5), tracks=[], places=[],
                   gen_wall=0.0, gen_cpu=0.0)
        rec['rungs'].append(cur)
        g = o_find(self)
        while True:
            k = Clock()
            try:
                lat = next(g)
            except StopIteration:
                w, c = k.lap()
                cur['gen_wall'] += w
                cur['gen_cpu'] += c
                return
            w, c = k.lap()
            cur['gen_wall'] += w
            cur['gen_cpu'] += c
            yield lat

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

    S.__init__, S.estimate, S.sweep, S.find_lattice, S.track = init, estimate, sweep, find_lattice, track
    S.first_tile = first_tile
    Rx.place_page, Rx.decode_tile = place_page, decode_tile


def walk_order(est, K, P0):
    """read_scan's order: the rungs by p / e + e / p, e = est or 3.0, stable."""
    e = est or 3.0
    return sorted(range(K), key=lambda k: (P0 * 1.08 ** k) / e + e / (P0 * 1.08 ** k))


def split_map(printed):
    """The map lines of one capture's printed output: everything after the
    'cell lattice found' line; per page its rows and counts."""
    at = next((i for i, ln in enumerate(printed) if 'cell lattice found' in ln), None)
    if at is None:
        return None, {}
    text = printed[at + 1:]
    pages, block = {}, None
    for ln in text:
        if ln.startswith('page '):
            block = [int(x) for x in re.findall(r'page (\d+)', ln)]
            for p in block:
                pages[p] = []
        elif block and ln:
            parts = ln.split('   ')
            for p, row in zip(block, parts):
                pages[p].append(row)
    counts = {str(p): dict(rows=len(rows), cols=sorted({len(r) for r in rows}),
                           held=sum(r.count('#') for r in rows), placed_not_held=sum(r.count('o') for r in rows),
                           empty=sum(r.count('.') for r in rows)) for p, rows in pages.items()}
    return text, counts


def check_lines(printed, line):
    """The harness rules: no printed line holds both 'tiles placed' and
    ': page ', nor 'volume complete'; the returned line parses."""
    bad = [ln for ln in printed if ('tiles placed' in ln and ': page ' in ln) or 'volume complete' in ln]
    ok = bool(re.search(r'tiles placed (\d+)/(\d+), decoded .* certified', line or '')) and \
        bool(re.search(r': page (\d+), turn (\d+)', line or ''))
    return dict(printed_violations=bad, final_line_parses=ok)


def read_one(name, rx=None, m=None, rec=None, log=None):
    kind, tr = images()[name]
    truth = tr.get('pitch_px')
    fresh = rx is None
    if fresh:
        m = load_ns()

        def log(s):
            print('[%s] %s' % (time.strftime('%H:%M:%S'), s), file=sys.stderr, flush=True)

        rec = {}
        instrument(m, rec, name, log)
        rx = m.Receiver()
    else:                                         # the pair: a fresh record on the same Receiver
        rec.clear()
        rec.update(acc={k: [0.0, 0.0] for k in ('init', 'estimate', 'sweep', 'track', 'first_tile',
                                                 'place', 'decode')},
                   rungs=[], decode=[], estimates=[])
    K, P0 = m.LADDER_K, m.LADDER_P0
    rungs_px = [P0 * 1.08 ** k for k in range(K)]
    out = Lines()
    log('%s start (%s, truth pitch %s, %s)' % (name, kind, truth, tr.get('size_hw')))
    k = Clock()
    err = None
    old = sys.stdout
    sys.stdout = out
    try:
        line = rx.read_scan(tr['path'])
    except Exception:          # noqa: BLE001
        line, err = None, traceback.format_exc()
    finally:
        sys.stdout = old
    wall, cpu = k.lap()
    printed_t = out.lines + ([(round(wall, 3), round(cpu, 3), out.buf)] if out.buf else [])
    printed = [x[2] for x in printed_t]
    acc = rec['acc']
    est = rec['estimates'][0]['value'] if rec['estimates'] else None
    order = walk_order(est, K, P0)
    tried = [r['k'] for r in rec['rungs']]
    res = dict(name=name, kind=kind, cls=tr.get('cls'), path=tr['path'], size_hw=tr.get('size_hw'),
               truth_pitch=truth, ladder=dict(P0=P0, K=K, rungs_px=[round(p, 5) for p in rungs_px]),
               line=line, printed=printed, printed_at=[[a, b] for a, b, _ in printed_t], error=err,
               wall_s=round(wall, 3), cpu_s=round(cpu, 3),
               times={key: dict(wall=round(v[0], 3), cpu=round(v[1], 3)) for key, v in acc.items()},
               estimate=dict(value=None if est is None else round(est, 5),
                             wall=rec['estimates'][0]['wall'] if rec['estimates'] else None,
                             cpu=rec['estimates'][0]['cpu'] if rec['estimates'] else None,
                             calls=len(rec['estimates'])),
               walk_order=order, tried=tried, rungs=[])
    res['order_matches_tried'] = order[:len(tried)] == tried
    e = est or 3.0
    res['estimate']['rung'] = min(range(K), key=lambda j: rungs_px[j] / e + e / rungs_px[j])
    if truth:
        nearest = min(range(K), key=lambda j: abs(math.log(rungs_px[j] / truth)))
        res.update(nearest_rung=nearest, nearest_rung_pitch=round(rungs_px[nearest], 5),
                   nearest_rank=order.index(nearest))
        if est is not None:
            res['estimate'].update(err_pct=round(100 * (est / truth - 1), 3), ratio=round(est / truth, 4),
                                   rung_steps_off=round(math.log(est / truth) / math.log(1.08), 3))
    placing = None
    for i, r in enumerate(rec['rungs']):
        tw = r['gen_wall'] + sum(p['wall'] for p in r['places'])
        tc = r['gen_cpu'] + sum(p['cpu'] for p in r['places'])
        found = sum(t.get('lattice', False) for t in r['tracks'])
        nothing = sum(1 for p in r['places'] if not p['placed'])
        placed_here = any(p['placed'] for p in r['places'])
        ending = ('placed' if placed_here else 'N2' if nothing >= 2 else
                  'exhausted' if len(r['tracks']) == 9 else 'other')
        row = dict(order=i, k=r['k'], p=r['p'], tracks=len(r['tracks']), lattices_found=found,
                   lattices_placed_nothing=nothing, n2=ending == 'N2', ending=ending,
                   wall=round(tw, 3), cpu=round(tc, 3), search_wall=round(r['gen_wall'], 3),
                   search_cpu=round(r['gen_cpu'], 3), track_list=r['tracks'], places=r['places'])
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
        res['before_placing'] = dict(rungs=len(before), ks=[r['k'] for r in before],
                                     wall=round(sum(r['wall'] for r in before), 3),
                                     cpu=round(sum(r['cpu'] for r in before), 3))
    else:
        res['placing'] = None
        res['before_placing'] = dict(rungs=len(res['rungs']), ks=tried,
                                     wall=round(sum(r['wall'] for r in res['rungs']), 3),
                                     cpu=round(sum(r['cpu'] for r in res['rungs']), 3), none_placed=True)
    m_ = re.search(r'tiles placed (\d+)/(\d+), decoded (\d+), certified (\d+)', line or '')
    res['placed'] = int(m_.group(1)) if m_ else 0
    res['decoded'] = int(m_.group(3)) if m_ else 0
    res['certified'] = int(m_.group(4)) if m_ else 0
    ms = re.search(r'symbols held (\d+) / needed (\d+); (\w+)', line or '')
    res['state'] = ms.group(3) if ms else None
    mp = re.search(r': page (\d+), turn (\d+)', line or '')
    if mp:
        res.update(page=int(mp.group(1)), turn=int(mp.group(2)))
    ml = next((re.search(r'cell lattice found, pitch ([\d.]+) px, angle (-?[\d.]+) deg, turn (\d+), (\d+) tiles',
                         ln) for ln in printed if 'cell lattice found' in ln), None)
    if ml:
        res['lattice_line'] = dict(pitch=float(ml.group(1)), angle_deg=float(ml.group(2)), turn=int(ml.group(3)),
                                   placed=int(ml.group(4)))
    res['decode_calls'] = len(rec['decode'])
    res['d16'] = (res['decoded'] == 16 and res['certified'] == 0 and res['placed'] > 16)
    res['sweep'] = dict(wall=round(acc['sweep'][0], 3), cpu=round(acc['sweep'][1], 3))
    res['lock'] = dict(wall=round(acc['track'][0], 3), cpu=round(acc['track'][1], 3))
    res['decode_s'] = dict(wall=round(acc['decode'][0], 3), cpu=round(acc['decode'][1], 3))
    map_text, map_counts = split_map(printed)
    res['map'] = map_text
    res['map_counts'] = map_counts
    res['rules'] = check_lines(printed, line)
    v = rx.vol
    if v is not None:
        res['volume_state'] = v.state()
        res['volume_held_by_page'] = {str(p): sum(1 for c in v.symbols if c // m.TILES_PER_PAGE == p)
                                      for p in sorted({c // m.TILES_PER_PAGE for c in v.symbols})}
    log('%s done: %s (%.1f s wall, %.1f s cpu)' % (name, line, wall, cpu))
    return res


def read_pair():
    m = load_ns()

    def log(s):
        print('[%s] %s' % (time.strftime('%H:%M:%S'), s), file=sys.stderr, flush=True)

    rec = {}
    instrument(m, rec, PAIR_NAME, log)
    rx = m.Receiver()
    scans = [read_one(n, rx=rx, m=m, rec=rec, log=log) for n in PAIR]
    return dict(name=PAIR_NAME, kind='pair', scans=scans,
                line=scans[-1]['line'], wall_s=round(sum(s['wall_s'] for s in scans), 3),
                cpu_s=round(sum(s['cpu_s'] for s in scans), 3),
                volume_state=rx.vol.state() if rx.vol else None)


def _wrap(name):
    t = Clock()
    try:
        r = read_pair() if name == PAIR_NAME else read_one(name)
    except Exception:          # noqa: BLE001
        r = dict(name=name, error=traceback.format_exc())
    w, c = t.lap()
    r['job_wall_s'], r['job_cpu_s'] = round(w, 3), round(c, 3)
    r['pid'] = os.getpid()
    r['finished'] = time.strftime('%Y-%m-%d %H:%M:%S')
    return r


def longest_first(names):
    cost = {}
    try:
        for r in json.load(open(os.path.join(LADDER, 'scan.json')))['images']:
            cost[r['name']] = r['cpu_s']
    except OSError:
        pass
    return sorted(names, key=lambda n: -cost.get(n, 0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--only', default='')
    ap.add_argument('--redo', action='store_true')
    ap.add_argument('--no-pair', action='store_true')
    a = ap.parse_args()
    names = [n for n in a.only.split(',') if n] if a.only else longest_first(REAL + RENDERS)
    known = images()
    for n in names:
        assert n == PAIR_NAME or n in known, n
    if not a.only and not a.no_pair:
        names.insert(min(2, len(names)), PAIR_NAME)
    os.makedirs(RUNS, exist_ok=True)
    done = set()
    if os.path.exists(JSONL) and not a.redo:
        for ln in open(JSONL):
            r = json.loads(ln)
            if not r.get('error') or r.get('line') is not None:
                done.add(r['name'])
    todo = [n for n in names if n not in done]
    print('%d jobs, %d recorded, %d to read on %d processes: %s' % (
        len(names), len(names) - len(todo), len(todo), a.jobs, ', '.join(todo)), flush=True)
    t0, c0 = time.perf_counter(), time.process_time()
    with Pool(a.jobs, maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(_wrap, todo):
            with open(JSONL, 'a') as f:
                f.write(json.dumps(r) + '\n')
            print('[%8.1fs] %s: %s (%.1f s wall, %.1f s cpu)' % (
                time.perf_counter() - t0, r['name'], r.get('line') or r.get('error'),
                r.get('job_wall_s', 0), r.get('job_cpu_s', 0)), flush=True)
    print('all done in %.1f s wall (parent process time %.1f s)' % (
        time.perf_counter() - t0, time.process_time() - c0), flush=True)


if __name__ == '__main__':
    main()
