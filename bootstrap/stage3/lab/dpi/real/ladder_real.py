"""Card 5.8 on real scans, phase B2 step 1: the 22-rung trial-pitch ladder
(runs.ladder_one, unedited) on the flatbed scans of
build/stage3-revamp/dpi/real/truth.json.

runs.truth is replaced, at import (so in every spawned worker too), by this
catalogue: truth.json's images by name ({path, pitch_px, cls, size_hw, ...}).
Per scan, in its own worker process (Pool, maxtasksperchild=1): the whole
ladder_one with its wall (perf_counter) and process time (process_time) of
this process; ladder_one itself clocks every rung in wall time (time.time).

Records: build/stage3-revamp/dpi/real/runs/ladder.jsonl (one line per scan,
resumable: a scan with a line and no error is not run again).

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/real/ladder_real.py [--jobs 2] [--only a_1200,b_300]
"""
import argparse, json, os, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
DPI = os.path.dirname(HERE)
sys.path.insert(0, DPI)
import runs                                           # noqa: E402

BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi', 'real')
TRUTH = os.path.join(OUT, 'truth.json')
JSONL = os.path.join(OUT, 'runs', 'ladder.jsonl')
ORDER = ('a_1200', 'b_1200', 'a_600', 'b_600', 'd01_600', 'b_300', 'c_300')   # longest first


def catalogue():
    return {r['name']: r for r in json.load(open(TRUTH))['images']}


runs.truth = catalogue                                # the ladder looks its image up here


def job(name):
    try:
        w, c = time.perf_counter(), time.process_time()
        r = runs.ladder_one(name)
        r['job_wall_s'] = round(time.perf_counter() - w, 3)
        r['job_cpu_s'] = round(time.process_time() - c, 3)
        r['pid'] = os.getpid()
        return name, r
    except Exception:                                  # noqa: BLE001
        import traceback
        return name, dict(name=name, error=traceback.format_exc())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    names = [n for n in a.only.split(',') if n] or list(ORDER)
    os.makedirs(os.path.dirname(JSONL), exist_ok=True)
    done = set()
    if os.path.exists(JSONL):
        for ln in open(JSONL):
            r = json.loads(ln)
            if 'error' not in r:
                done.add(r['name'])
    todo = [n for n in names if n not in done]
    print('%d scans, %d to run on %d processes: %s' % (len(names), len(todo), a.jobs, ','.join(todo)), flush=True)
    t0 = time.perf_counter()
    with Pool(a.jobs, maxtasksperchild=1) as pool:
        for name, r in pool.imap_unordered(job, todo):
            with open(JSONL, 'a') as f:
                f.write(json.dumps(r) + '\n')
            if 'error' in r:
                print('[%7.1fs] %s ERROR\n%s' % (time.perf_counter() - t0, name, r['error']), flush=True)
                continue
            print('[%7.1fs] %s first cert rung %s (%s px), nearest %s cert %s, %d rungs certify, %d with lattice, '
                  'ladder %.1f s, to first %s s, cpu %.1f s' % (
                      time.perf_counter() - t0, name, r['first_cert_rung'], r['first_cert_pitch'], r['nearest_rung'],
                      r['nearest_rung_certified'], r['n_cert_rungs'], r['n_lattice_rungs'], r['ladder_s'],
                      r['stop_at_first_s'], r['job_cpu_s']), flush=True)
    print('done in %.1f s' % (time.perf_counter() - t0), flush=True)


if __name__ == '__main__':
    main()
