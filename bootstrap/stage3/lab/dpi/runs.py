"""Card 5.8 runs: the trial-pitch ladder (E3), the lock from a seed, and the
decode to the volume, on the material of build/stage3-revamp/dpi/.

c_readable.py is run as b.py writes it: the chain build's slice
build/sheets/stage1/upper/b.py[:S2] in front, then the text, one namespace
(as stage3/unit_c.py does).  Scan and Receiver are driven directly; nothing
of c_readable.py is edited.  One image per worker process.

  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/dpi/runs.py ladder [--jobs 8] [--only A,B] [--skip-big]
  ... runs.py seed [--jobs 8] [--only ...]       read_scan with the truth seed and the E1 seed
  ... runs.py collect                             lock.json and decode.json from the JSONL records

Records (one JSON line per image, appended, resumable) go to
build/stage3-revamp/dpi/runs/{ladder,seed}.jsonl; logs to .../dpi/logs/.
"""
import argparse, contextlib, hashlib, io, json, math, os, subprocess, sys, time, types
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(BOOT, 'build', 'stage3-revamp', 'dpi')
RUNS = os.path.join(OUT, 'runs')
LOGS = os.path.join(OUT, 'logs')
CHAIN = os.path.join(BOOT, 'build', 'sheets', 'stage1', 'upper')
C_READABLE = os.path.join(BOOT, 'stage3', 'c_readable.py')
PDF = os.path.join(BOOT, 'build', 'stage4', 'sheets', 'stage4-release-pages.pdf')
GS = '/opt/homebrew/bin/gs'
RECORD_SHA = '3f96e5811d9d2dcd08777ee845aad363a8d221cb3d827e71e24b287a1a3738bd'
RECORD_LEN = 201522
RUNGS = [2.5 * 1.08 ** k for k in range(22)]          # 2.500 .. 12.584 px, 8 % apart
STARTS = ((0.5, 0.5), (0.35, 0.5), (0.65, 0.5), (0.5, 0.3), (0.5, 0.7),
          (0.3, 0.3), (0.7, 0.7), (0.3, 0.7), (0.7, 0.3))   # find_lattice's, in its order
FACTORS = (1, 0.96, 1.04)
BLOCKS = ((-96, -96), (-300, -96), (108, -96), (-96, -300), (-96, 108),
          (-500, -96), (308, -96), (-96, -500), (-96, 308))  # place_page's, in its order


def load_ns():
    s2 = json.load(open(os.path.join(CHAIN, 'build.json')))['s2']
    pre = open(os.path.join(CHAIN, 'b.py'), 'rb').read()[:s2]
    m = types.ModuleType('c_readable_harness')
    m.__file__ = C_READABLE
    exec(compile(pre + open(C_READABLE, 'rb').read(), C_READABLE, 'exec'), m.__dict__)
    return m


def truth():
    return {r['name']: r for r in json.load(open(os.path.join(OUT, 'truth.json')))['images']}


def estimates():
    return {r['name']: r for r in json.load(open(os.path.join(OUT, 'estimates.json')))['images']}


def page2_of(name):
    """The second page for a two-page decode, or None."""
    if name in ('arch_p0', 'arch40_p0'):
        return truth()[name.replace('_p0', '_p1')]['path']
    if name == 'plain_1200':
        p = os.path.join(OUT, 'base', 'r1200_p2.pgm')
        if not os.path.exists(p):
            tmp = p + '.tmp'
            subprocess.run([GS, '-q', '-dNOPAUSE', '-dBATCH', '-sDEVICE=pgmraw', '-r1200',
                            '-dFirstPage=2', '-dLastPage=2', '-sOutputFile=' + tmp, PDF], check=True)
            os.replace(tmp, p)
        return p
    return None


def lat_geom(lat):
    oy, ox, ay, ax, by, bx = lat
    la, lb = math.hypot(ay, ax), math.hypot(by, bx)
    return dict(step_i=la, step_j=lb, pitch=(la + lb) / 2,
                angle_deg=math.degrees(math.atan2(by, bx)),
                skew_deg=90 - math.degrees(math.acos(max(-1, min(1, (ay * by + ax * bx) / (la * lb))))),
                origin=(oy, ox))


# ------------------------------------------------------------------ ladder
def ladder_one(name):
    ns = load_ns()
    tr = truth()[name]
    t0 = time.time()
    sc = ns.Scan(tr['path'], 200 * RUNGS[0])
    t_read = time.time() - t0
    rx = ns.Receiver()
    calls = []
    real_track = sc.track

    def track(cy, cx, p):
        t = time.time()
        r = real_track(cy, cx, p)
        calls.append((cy, cx, p, r is not None, time.time() - t))
        return r
    sc.track = track
    rows = []
    for k, p in enumerate(RUNGS):
        calls.clear()
        sc.pitch = p
        ta = time.time()
        lat = None
        for lat in sc.find_lattice():
            break
        tl = time.time() - ta
        row = dict(rung=k, trial_pitch=round(p, 4), lattice=lat is not None, tracks=len(calls),
                   t_lattice=round(tl, 3), track_s=[round(c[4], 3) for c in calls])
        if lat is not None:
            idx = len(calls) - 1
            row.update(start=STARTS[idx // 3], factor=FACTORS[idx % 3],
                       **{k2: (round(v, 5) if isinstance(v, float) else [round(x, 2) for x in v])
                          for k2, v in lat_geom(lat).items()})
            row['pitch_err_pct'] = round(100 * (row['pitch'] / tr['pitch_px'] - 1), 3)
            tb = time.time()
            hit = None
            for bi, (ci, cj) in enumerate(BLOCKS):
                hit = sc.first_tile(lat, ci, cj)
                if hit:
                    break
            row['t_first_tile'] = round(time.time() - tb, 3)
            row['tile_found'] = hit is not None
            row['tile_at_start'] = hit is not None and bi == 0
            if hit:
                err, rot, ai, aj, counter = hit
                row.update(block=bi, word_err=err, rot=rot, counter=counter)
                sc.rot, sc.anchor = rot, (ai, aj)
                rx.page, local = divmod(counter, ns.TILES_PER_PAGE)
                sc.t0 = divmod(local, ns.TILES_X)
                tc = time.time()
                dd = sc.place(lat, sc.t0, (0, 0), ns.printed_word(counter))
                r = dd is not None and rx.decode_tile(sc, lat, sc.t0, dd, counter)
                row['t_certify'] = round(time.time() - tc, 3)
                row['tile_placed'] = dd is not None
                row['certified'] = bool(r)
            else:
                row['certified'] = False
        else:
            row['certified'] = False
        row['t_total'] = round(time.time() - ta, 3)
        rows.append(row)
        print('%s rung %d p=%.3f lattice=%s cert=%s %.1fs' % (name, k, p, row['lattice'], row['certified'],
                                                              row['t_total']), file=sys.stderr, flush=True)
    del sc
    ok = [r['rung'] for r in rows if r['certified']]
    first = ok[0] if ok else None
    nearest = min(range(len(RUNGS)), key=lambda k: abs(math.log(RUNGS[k] / tr['pitch_px'])))
    return dict(name=name, cls=tr['cls'], truth_pitch=tr['pitch_px'], t_read=round(t_read, 2),
                nearest_rung=nearest, nearest_rung_pitch=round(RUNGS[nearest], 4),
                nearest_rung_certified=rows[nearest]['certified'],
                first_cert_rung=first, first_cert_pitch=None if first is None else round(RUNGS[first], 4),
                n_cert_rungs=len(ok), cert_rungs=ok,
                n_lattice_rungs=sum(r['lattice'] for r in rows),
                ladder_s=round(sum(r['t_total'] for r in rows), 2),
                stop_at_first_s=None if first is None else round(sum(r['t_total'] for r in rows[:first + 1]), 2),
                rungs=rows)


# -------------------------------------------------------------------- seed
def read_one(ns, rx, path, dpi):
    timer = {}
    real = rx.place_page

    def place_page(sc, lat):
        t = time.time()
        r = real(sc, lat)
        timer.setdefault('place_s', []).append(round(time.time() - t, 2))
        return r
    rx.place_page = place_page
    out = io.StringIO()
    t = time.time()
    try:
        with contextlib.redirect_stdout(out):
            line = rx.read_scan(path, dpi)
        exc = None
    except Exception as e:     # noqa: BLE001  (main() catches OSError/ValueError/IndexError)
        line, exc = None, '%s: %s' % (type(e).__name__, e)
    dt = time.time() - t
    del rx.place_page
    printed = out.getvalue().splitlines()
    rec = dict(dpi=round(dpi, 3), seconds=round(dt, 1), line=line, printed=printed, error=exc,
               fallback=[ln for ln in printed if 'trying' in ln], place_s=timer.get('place_s', []))
    if line:
        import re
        m = re.search(r'tiles placed (\d+)/(\d+), decoded (\d+), certified (\d+)', line)
        if m:
            rec.update(placed=int(m.group(1)), decoded=int(m.group(3)), certified=int(m.group(4)))
        m = re.search(r'symbols held (\d+) / needed (\d+); (\w+)', line)
        if m:
            rec.update(held=int(m.group(1)), needed=int(m.group(2)), state=m.group(3))
        m = re.search(r': page (\d+), turn (\d+)', line)
        if m:
            rec.update(page=int(m.group(1)), turn=int(m.group(2)))
    rec.setdefault('placed', 0)
    rec.setdefault('certified', 0)
    v = rx.vol
    if v is not None and v.payload is not None:
        p = bytes(v.payload)
        rec['payload'] = dict(bytes=len(p), sha256=hashlib.sha256(p).hexdigest(),
                              is_record=len(p) == RECORD_LEN and hashlib.sha256(p).hexdigest() == RECORD_SHA)
    return rec


def seed_one(job):
    name, which = job
    ns = load_ns()
    tr = truth()[name]
    res = dict(name=name, cls=tr['cls'], which=which, truth_pitch=tr['pitch_px'])
    if which == 'truth':
        pitch = tr['pitch_px']
    else:
        pitch = (estimates().get(name, {}).get('E1') or {}).get('pitch')
        if not pitch:
            res.update(seed_pitch=None, skipped='E1 gave no estimate')
            return res
    res['seed_pitch'] = pitch
    rx = ns.Receiver()
    res['page1'] = read_one(ns, rx, tr['path'], 200 * pitch)
    if which == 'truth':
        closed1 = 'payload' in res['page1']
        res['closed_from'] = 'page 1' if closed1 else None
        p2 = page2_of(name)
        if p2 and not closed1:
            res['page2_path'] = p2
            res['page2'] = read_one(ns, rx, p2, 200 * pitch)
            if 'payload' in res['page2']:
                res['closed_from'] = 'pages 1 and 2'
        if rx.vol is not None:
            res['volume_state'] = rx.vol.state()
            res['K'] = rx.vol.K
    return res


# ----------------------------------------------------------------- driving
BIG = 200e6


def size_of(tr):
    h, w = tr['size_hw']
    return h * w


def run_pool(fn, jobs, outfile, n):
    os.makedirs(RUNS, exist_ok=True)
    done = set()
    if os.path.exists(outfile):
        for ln in open(outfile):
            r = json.loads(ln)
            done.add(json.dumps(r['_job']))
    todo = [j for j in jobs if json.dumps(j) not in done]
    print('%d jobs, %d done, %d to run on %d processes' % (len(jobs), len(jobs) - len(todo), len(todo), n),
          flush=True)
    t0 = time.time()
    with Pool(n, maxtasksperchild=1) as pool:
        for job, r in pool.imap_unordered(_wrap, [(fn, j) for j in todo]):
            r['_job'] = job
            with open(outfile, 'a') as f:
                f.write(json.dumps(r) + '\n')
            print('[%7.1fs] %s done' % (time.time() - t0, json.dumps(job)), flush=True)


def _wrap(arg):
    fn, job = arg
    try:
        return job, fn(job)
    except Exception as e:     # noqa: BLE001
        import traceback
        return job, dict(error=traceback.format_exc(), job=job)


def ladder_job(name):
    return ladder_one(name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what', choices=('ladder', 'seed', 'collect', 'probe'))
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--only', default='')
    ap.add_argument('--which', default='truth,e1')
    a = ap.parse_args()
    T = truth()
    names = sorted(T, key=lambda n: -size_of(T[n]))          # big first: the long poles start early
    if a.only:
        names = [n for n in a.only.split(',') if n]
    if a.what == 'ladder':
        run_pool(ladder_job, names, os.path.join(RUNS, 'ladder.jsonl'), a.jobs)
    elif a.what == 'seed':
        jobs = [[n, w] for w in a.which.split(',') for n in names]
        run_pool(seed_one, jobs, os.path.join(RUNS, 'seed.jsonl'), a.jobs)
    elif a.what == 'probe':
        print(json.dumps(ladder_one(names[0]), indent=1))


if __name__ == '__main__':
    main()
