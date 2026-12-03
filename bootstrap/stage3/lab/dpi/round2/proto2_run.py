"""Card 5.8, second round, the incremental local lattice: the four variants
against today's reader, and page 2 for the warps.

Drives the first round's lab/dpi/proto_run.py (its run_job, its measure: tiles
placed, certified at the volume's close, certified over every placed tile, the
volume closed) without editing it; this module only extends it, in each worker:
  readers   orig (c_readable.py), proto (c_incremental.py, radius 3), protor2
            (c_incremental_r2.py, radius 2) and the guard, protoguard
            (round2/c_incremental_guard.py, radius 3) and protoguardr2
            (round2/c_incremental_guard_r2.py, radius 2);
  jobs      arch_p0 (page 1 of the archive scan alone) and the two-page jobs
            warp_1200_a8+p2, warp_1200_a16+p2, warpn_1200_a2_n8+p2,
            persp_600_k8_v8+p2 (page 2 from round2/material_p2.py);
  times     the process time (time.process_time() in the worker) of the whole
            job, of each read_scan and of the decodes of the all-placed pass,
            beside proto_run's wall times;
  check     part (a): in the run (proto, warpn_1200_a2_n8) every decode_tile
            records which lattice each of its tile_llrs calls sampled with,
            and every tile placed by the global lattice (dd[2] is the found
            lattice) is decoded again by c_readable.py's own decode_tile with
            the global lattice and its residual, and the two results compared
            (the check's own process time is kept out of the reported times).
Logs and per-run records go to build/stage3-revamp/dpi/round2/logs/ll2/
(<reader>__<job>.json and .log, proto_run's form plus the times and check).

  cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/round2/proto2_run.py \
      [--part b,d] [--readers ...] [--only JOB,...] [--jobs 2]
  --part t --readers R,... --only JOB,...   runs exactly those (a test)
"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import proto_run as P  # noqa: E402

R2 = os.path.join(P.OUT, 'round2')
LOGS2 = os.path.join(R2, 'logs', 'll2')
P.LOGS = LOGS2                                   # the first round's logs stay as they are
P.READERS['protoguard'] = os.path.join(HERE, 'c_incremental_guard.py')
P.READERS['protoguardr2'] = os.path.join(HERE, 'c_incremental_guard_r2.py')
P.TRUTH.update({r['name']: r for r in json.load(open(os.path.join(R2, 'll2_truth.json')))['images']})
P.JOBS['arch_p0'] = ['arch_p0']
P2 = ['warp_1200_a8', 'warp_1200_a16', 'warpn_1200_a2_n8', 'persp_600_k8_v8']
for n in P2:
    P.JOBS[n + '+p2'] = [n, 'p2_' + n]

PART_B = ['warpn_1200_a2_n8', 'warpn_1200_a4_n4', 'warpn_1200_a2_n4', 'persp_600_k8_v8', 'persp_1200_k16',
          'persp_1200_k24', 'plain_1200', 'arch_p0', 'rotated_1200_+10']
READERS_B = ['orig', 'proto', 'protor2', 'protoguard', 'protoguardr2']
PART_D = [n + '+p2' for n in P2]
READERS_D = ['orig', 'proto']
CHECK = {('proto', 'warpn_1200_a2_n8')}
# the first round's wall times (proto.json), to start the longest first
EST = {'persp_1200_k24': 1045, 'warpn_1200_a2_n8': 400, 'persp_600_k8_v8': 300, 'persp_1200_k16': 270,
       'warpn_1200_a2_n4': 170, 'warpn_1200_a4_n4': 150, 'plain_1200': 100, 'arch_p0': 110,
       'rotated_1200_+10': 85, 'warp_1200_a8+p2': 560, 'warp_1200_a16+p2': 400,
       'warpn_1200_a2_n8+p2': 800, 'persp_600_k8_v8+p2': 600}

ST = {}
_load = P.load


def load(reader):
    ns = _load(reader)
    Rc, Sc = ns['Receiver'], ns['Scan']
    o_read, o_dec, o_llr = Rc.read_scan, Rc.decode_tile, Sc.tile_llrs
    calls = []
    k = time.process_time()
    orig_dec = _load('orig')['Receiver'].decode_tile if ST['check'] else None
    ST['check_s'] += time.process_time() - k

    def read_scan(self, name, dpi):
        ST['extra'].append(0.0)
        ST['in_read'] = True
        c, k = time.process_time(), ST['check_s']
        try:
            return o_read(self, name, dpi)
        finally:
            ST['in_read'] = False
            ST['read'].append(time.process_time() - c - (ST['check_s'] - k))

    def tile_llrs(self, lat, tile, dd, word):
        calls.append(lat)
        return o_llr(self, lat, tile, dd, word)

    def decode_tile(self, sc, lat, tile, dd, counter):
        c = time.process_time()
        calls.clear()
        r = o_dec(self, sc, lat, tile, dd, counter)
        if ST['check'] and reader != 'orig':
            k = time.process_time()
            own = len(calls) > 0 and all(L is dd[2] for L in calls)
            g = dd[2] is lat
            row = ST['rows'].setdefault('global' if g else 'local', dict(decoded=0, sampled_own=0, sampled_global=0,
                                                                         certified=0, agree_with_c_readable=0))
            row['decoded'] += 1
            row['sampled_own'] += own
            row['sampled_global'] += all(L is lat for L in calls)
            row['certified'] += bool(r)
            if g:                        # c_readable.py's own decode_tile, global lattice and residual
                calls.clear()
                r0 = orig_dec(self, sc, lat, tile, dd[:2], counter)
                row['agree_with_c_readable'] += (bool(r0) == bool(r)) and (not r or tuple(r0) == tuple(r))
            ST['check_s'] += time.process_time() - k
        if not ST['in_read']:
            ST['extra'][-1] += time.process_time() - c
        return r

    Rc.read_scan, Rc.decode_tile = read_scan, decode_tile
    if ST['check'] and reader != 'orig':
        Sc.tile_llrs = tile_llrs
    return ns


P.load = load


def task(args):
    reader, job = args
    ST.clear()
    ST.update(read=[], extra=[], in_read=False, check=(reader, job) in CHECK, check_s=0.0, rows={})
    c, t = time.process_time(), time.time()
    line = P.run_job(args)
    proc, wall = time.process_time() - c - ST['check_s'], time.time() - t
    path = os.path.join(LOGS2, '%s__%s.json' % (reader, job))
    rec = json.load(open(path))
    rec.update(process_s=round(proc, 2), wall_s_task=round(wall, 2), pid=os.getpid(),
               load_avg_end=os.getloadavg())
    for s, r, e in zip(rec['scans'], ST['read'], ST['extra']):
        s['process_s_read'] = round(r, 2)
        s['process_s_all_placed_extra'] = round(e, 2)
    if ST['check']:
        rec['check_a'] = dict(rows=ST['rows'], check_process_s=round(ST['check_s'], 2),
                              what='decode_tile per tile: sampled_own = every tile_llrs call used dd[2], '
                                   'sampled_global = every call used the found (global) lattice; for the '
                                   'tiles placed by the global lattice, agree_with_c_readable = c_readable.py\'s '
                                   'decode_tile(sc, global lattice, tile, (di, dj)) gave the same result')
    json.dump(rec, open(path, 'w'), indent=1)
    return '%s proc %.0fs wall %.0fs' % (line, proc, wall)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--part', default='b,d')
    ap.add_argument('--readers', default='')
    ap.add_argument('--only', default='')
    ap.add_argument('--jobs', type=int, default=2)
    a = ap.parse_args()
    os.makedirs(LOGS2, exist_ok=True)
    work = []
    for part in a.part.split(','):
        if part == 't':                  # a test: the jobs and readers given
            work += [(r, j) for j in a.only.split(',') for r in a.readers.split(',')]
            continue
        jobs, readers = {'b': (PART_B, READERS_B), 'd': (PART_D, READERS_D)}[part]
        if a.only:
            jobs = [j for j in jobs if j in a.only.split(',')]
        if a.readers:
            readers = [r for r in readers if r in a.readers.split(',')]
        work += [(r, j) for j in jobs for r in readers]
    work.sort(key=lambda w: -EST.get(w[1], 100) * (1.5 if 'guard' in w[0] else 1))
    print('%d runs on %d processes' % (len(work), a.jobs), flush=True)
    t = time.time()
    with Pool(a.jobs, maxtasksperchild=1) as pool:
        for line in pool.imap_unordered(task, work):
            print('%7.1fs %s' % (time.time() - t, line), flush=True)
    print('done in %.1f s' % (time.time() - t), flush=True)


if __name__ == '__main__':
    main()
