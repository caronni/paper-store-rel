"""Card 5.8 on real scans, phase B2 step 2: the quick refusal ('N2+D16') and
the wide angle search ('wide') against the reader as it stands ('orig') on
the flatbed scans of build/stage3-revamp/dpi/real/truth.json.

Each job is [scan, variant]: round2/harness.variant(variant) loads
c_readable.py behind b.py[:S2] with the variant's exact text substitutions,
and harness.read_instrumented reads the scan once, at dpi = 200 x the
declared pitch (truth.json's pitch_px), in a fresh Receiver, recording wall
(perf_counter) and process time (process_time) of the read and its split
(coarse angle search, ring walk, first tile, place walk, decode), the dpi
passes, the lattice candidates, placed and certified.  One job per worker
process (Pool, maxtasksperchild=1).

  N2+D16  a dpi pass ends after two lattices placed nothing; a page's
          decoding ends once 16 tiles tried with none certified
  wide    the coarse angle search over -20..20 degrees (orig: -10..10)

Records: build/stage3-revamp/dpi/real/runs/variants.jsonl (one line per job,
resumable: a job with a line and no error is not run again).

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/real/variants_real.py [--jobs 1] [--only d01_600:orig,b_300:N2+D16]
"""
import argparse, json, os, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
DPI = os.path.dirname(HERE)
sys.path.insert(0, DPI)
sys.path.insert(0, os.path.join(DPI, 'round2'))
import harness as H                                   # noqa: E402

BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi', 'real')
TRUTH = os.path.join(OUT, 'truth.json')
JSONL = os.path.join(OUT, 'runs', 'variants.jsonl')
JOBS = (['d01_600', 'orig'], ['d01_600', 'N2+D16'], ['d01_600', 'wide'],
        ['b_600', 'orig'], ['b_600', 'N2+D16'],
        ['b_1200', 'orig'], ['b_1200', 'wide'],
        ['b_300', 'N2+D16'], ['c_300', 'N2+D16'], ['b_300', 'orig'], ['c_300', 'orig'])


def catalogue():
    return {r['name']: r for r in json.load(open(TRUTH))['images']}


def job(jb):
    scan, var = jb
    try:
        tr = catalogue()[scan]
        w, c = time.perf_counter(), time.process_time()
        m = H.variant(var)
        load = (round(time.perf_counter() - w, 3), round(time.process_time() - c, 3))
        rec, rx = H.read_instrumented(m, tr['path'], tr['pitch_px'])
        rec.update(scan=scan, variant=var, truth_pitch=tr['pitch_px'], cls=tr['cls'],
                   load_wall_s=load[0], load_cpu_s=load[1],
                   job_wall_s=round(time.perf_counter() - w, 3), job_cpu_s=round(time.process_time() - c, 3),
                   pid=os.getpid())
        rec['fallback'] = [ln for ln in rec['printed'] if 'trying' in ln]
        if rec['closed']:
            import hashlib
            p = bytes(rx.vol.payload)
            rec['payload'] = dict(bytes=len(p), sha256=hashlib.sha256(p).hexdigest())
        if rx.vol is not None:
            rec['volume_state'] = rx.vol.state()
        return jb, rec
    except Exception:                                  # noqa: BLE001
        import traceback
        return jb, dict(scan=scan, variant=var, _fail=traceback.format_exc())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=1)
    ap.add_argument('--only', default='', help='scan:variant,...')
    a = ap.parse_args()
    jobs = [j.split(':') for j in a.only.split(',') if j] or [list(j) for j in JOBS]
    os.makedirs(os.path.dirname(JSONL), exist_ok=True)
    done = set()
    if os.path.exists(JSONL):
        for ln in open(JSONL):
            r = json.loads(ln)
            if '_fail' not in r:
                done.add((r['scan'], r['variant']))
    todo = [j for j in jobs if tuple(j) not in done]
    print('%d jobs, %d to run on %d processes: %s' % (len(jobs), len(todo), a.jobs,
                                                       ' '.join(':'.join(j) for j in todo)), flush=True)
    t0 = time.perf_counter()
    with Pool(a.jobs, maxtasksperchild=1) as pool:
        for jb, r in pool.imap_unordered(job, todo):
            with open(JSONL, 'a') as f:
                f.write(json.dumps(r) + '\n')
            if '_fail' in r:
                print('[%7.1fs] %s ERROR\n%s' % (time.perf_counter() - t0, ':'.join(jb), r['_fail']), flush=True)
                continue
            print('[%7.1fs] %s placed %d certified %d, wall %.1f cpu %.1f, passes %d, candidates %d, split %s; %s' % (
                time.perf_counter() - t0, ':'.join(jb), r['placed'], r['certified'], r['wall'], r['cpu'],
                r['counts']['passes'], r['counts']['candidates'], json.dumps(r['cpu_split']), r['line']), flush=True)
    print('done in %.1f s' % (time.perf_counter() - t0), flush=True)


if __name__ == '__main__':
    main()
