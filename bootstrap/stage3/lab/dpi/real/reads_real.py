"""Card 5.8 on real scans, phase B1: the reader as it stands on the flatbed
scans of build/stage3-revamp/dpi/real/truth.json (truth_real.py), seeded as
phase A's seeds.json says (seeds_real.py).

Every job is one fresh Receiver fed one scan through read_scan, in its own
worker process (Pool, maxtasksperchild=1), measured by round2/rf_harness.read
(per dpi pass: tracks, lattices, first-tile blocks and hits, placements; wall
and process time; the progress line parsed) and, wrapped around it in the
namespace only, Scan.track (every lattice candidate: the pass's dpi, start,
trial pitch, the lattice's la/lb/angle or None, wall) and Receiver.place_page
(every lattice handed to it: la/lb/angle/skew, tiles placed, turn, wall).
Nothing of c_readable.py is edited.

Jobs [kind, scan]:
  declared    runs.load_ns() (the reader as it stands, dpi retry kept) at the
              scan's declared dpi (300 / 600 / 1200; print a's 96.3 % is left
              to the reader's 4 % trial factors), all 20 scans
  e1seed      rf_harness.load(retry=False) (the given dpi only), dpi = 200 x
              E1's pitch from seeds.json, every scan where E1 gave one
  troughseed  the same with the trough's pitch
  default     runs.load_ns() given no dpi: read_scan(path, 1200) as c.py's
              main does; the 12 d pages, the 600 dpi page-03 scans, both 300s
Ordered longest first (1200 dpi and the 300s first).

Record: build/stage3-revamp/dpi/real/runs/reads.jsonl (one line per job,
key '_job', resumable: done jobs are skipped).

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/real/reads_real.py [--jobs 3] [--only declared:b_300,...] [--kinds declared,...]
"""
import argparse, json, math, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
DPI = os.path.dirname(HERE)
sys.path.insert(0, DPI)
sys.path.insert(0, os.path.join(DPI, 'round2'))
import runs                                           # noqa: E402
import rf_harness as RF                               # noqa: E402

OUT = os.path.join(runs.OUT, 'real')
RUNS = os.path.join(OUT, 'runs')
LOGS = os.path.join(OUT, 'logs')
JSONL = os.path.join(RUNS, 'reads.jsonl')
KINDS = ('declared', 'e1seed', 'troughseed', 'default')


def truth():
    return {r['name']: r for r in json.load(open(os.path.join(OUT, 'truth.json')))['images']}


def seeds():
    return json.load(open(os.path.join(OUT, 'seeds.json')))['scans']


def geom(lat):
    oy, ox, ay, ax, by, bx = lat
    la, lb = math.hypot(ay, ax), math.hypot(by, bx)
    return dict(la=round(la, 5), lb=round(lb, 5), pitch=round((la + lb) / 2, 5),
                angle_deg=round(math.degrees(math.atan2(by, bx)), 4),
                skew_deg=round(90 - math.degrees(math.acos(max(-1, min(1, (ay * by + ax * bx) / (la * lb))))), 4),
                origin=[round(oy, 1), round(ox, 1)])


def read_job(job):
    kind, name = job
    tr = truth()[name]
    if kind in ('declared', 'default'):
        ns = runs.load_ns()
        ns.VARIANT = dict(retry=True, floor=3, loader='runs.load_ns')
        dpi = float(tr['dpi']) if kind == 'declared' else 1200.0
        seed = None
    else:
        ns = RF.load(retry=False)
        est = seeds()[name]['est']['E1' if kind == 'e1seed' else 'trough']
        seed = est.get('pitch') if est else None
        if not seed:
            return dict(name=name, kind=kind, skipped='no seed pitch', summary='skipped')
        dpi = 200.0 * seed
    S, Rx = ns.Scan, ns.Receiver
    o_track, o_place = S.track, Rx.place_page
    cands, pages = [], []
    clk = [time.perf_counter(), time.process_time()]

    def track(self, cy, cx, p):
        t = time.perf_counter()
        lat = o_track(self, cy, cx, p)
        c = dict(pass_dpi=round(200 * self.pitch, 3), cy=round(cy), cx=round(cx), p=round(p, 4),
                 s=round(time.perf_counter() - t, 2), at=round(time.perf_counter() - clk[0], 1))
        if lat:
            c.update(geom(lat))
        cands.append(c)
        return lat

    def place_page(self, sc, lat):
        t, tp = time.perf_counter(), time.process_time()
        r = o_place(self, sc, lat)
        pp = dict(pass_dpi=round(200 * sc.pitch, 3), placed=len(r) if r else 0,
                  s=round(time.perf_counter() - t, 2), proc_s=round(time.process_time() - tp, 2), **geom(lat))
        if r:
            pp.update(turn=90 * sc.rot, page=self.page, t0=list(sc.t0))
        pages.append(pp)
        return r

    S.track, Rx.place_page = track, place_page
    rx = Rx()
    w0, p0 = time.perf_counter(), time.process_time()
    try:
        rec = RF.read(ns, rx, tr['path'], dpi)
    finally:
        S.track, Rx.place_page = o_track, o_place
    wall, proc = time.perf_counter() - w0, time.process_time() - p0
    placing = [p for p in pages if p['placed']]
    rec.update(name=name, kind=kind, print=tr['print'], dpi_scan=tr['dpi'], truth_pitch=tr['pitch_px'],
               seed_pitch=seed, dpi_given=round(dpi, 3), wall_total_s=round(wall, 2), proc_total_s=round(proc, 2),
               candidates=cands, n_candidates=len(cands), n_cand_lattices=sum(1 for c in cands if 'la' in c),
               place_pages=pages, lattice=placing[-1] if placing else None,
               dpi_passes=[dict(dpi=p['dpi'], wall_s=p['wall_s'], proc_s=p['proc_s'], tracks=p['tracks'],
                                lattices=p['lattices'], placed_max=p['placed_max']) for p in rec['passes']])
    for p in rec['passes']:              # hit_list holds a lattice per hit: keep it, it is small
        p.pop('start', None), p.pop('end', None)
    v = rx.vol
    rec['volume'] = None if v is None else dict(state=v.state(), K=v.K, held=len(v.symbols),
                                                dropped=rx.dropped, scans=list(v.scans))
    rec['loose'] = len(rx.loose)
    lat = rec['lattice']
    rec['summary'] = '%s %s dpi %.1f: placed %s certified %s, %s, %.1f s wall %.1f s proc%s' % (
        kind, name, dpi, rec.get('placed'), rec.get('certified'), rec.get('outcome', rec.get('error')),
        wall, proc, '' if not lat else ', la/lb %.4f/%.4f angle %.3f turn %s' % (
            lat['la'], lat['lb'], lat['angle_deg'], lat.get('turn')))
    return rec


def jobs_all():
    T = truth()
    S = seeds()
    out = []
    for name in T:
        out.append(['declared', name])
        for kind, key in (('e1seed', 'E1'), ('troughseed', 'trough')):
            e = S[name]['est'].get(key)
            if e and e.get('pitch'):
                out.append([kind, name])
        if T[name]['print'] == 'd' or T[name]['dpi'] in (300, 600) and T[name]['print'] in 'abc':
            out.append(['default', name])

    def cost(j):                          # longest first
        kind, name = j
        d = T[name]['dpi']
        big = 0 if d == 1200 else 1 if d == 300 else 2
        k = {'troughseed': 0, 'default': 1, 'declared': 2, 'e1seed': 3}[kind]
        return (big, k, name)
    return sorted(out, key=cost)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--only', default='', help='kind:name,...')
    ap.add_argument('--kinds', default=','.join(KINDS))
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    os.makedirs(RUNS, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    jobs = [j for j in jobs_all() if j[0] in a.kinds.split(',')]
    if a.only:
        want = [x.split(':') for x in a.only.split(',') if x]
        jobs = [j for j in jobs if j in want]
    if a.list:
        for j in jobs:
            print(j)
        return
    t = time.perf_counter()
    RF.run_pool(read_job, jobs, JSONL, a.jobs)
    print('all done in %.1f s' % (time.perf_counter() - t), flush=True)


if __name__ == '__main__':
    main()
