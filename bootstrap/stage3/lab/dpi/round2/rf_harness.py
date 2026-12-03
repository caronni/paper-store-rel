"""Card 5.8, second round, refusals and footprint: the harness (not run by itself).

load(retry=True, floor=3) loads bootstrap/stage3/c_readable.py as the chain
does (the first round's runs.load_ns: b.py[:S2] in front, one namespace),
optionally changed by exact text substitutions, each asserted to occur once:
  retry=False  read_scan's second search at the usual resolutions removed
               (its order is the given dpi only);
  floor=N      place_page's floor of three placed tiles set to N.
read(ns, rx, path, dpi) runs Receiver.read_scan once, unchanged, with
counters wrapped around Scan.track, Scan.first_tile, Receiver.place_page and
Receiver.decode_tile in that namespace only, and returns per dpi pass the
tracks, lattices (place_page calls), first-tile blocks and hits, the
placements, decodes, certified tiles, wall and process time
(time.process_time, this process), with the progress line parsed as the
first round's runs.read_one does.
"""
import contextlib, hashlib, io, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
sys.path.insert(0, LAB)
import runs as R1  # noqa: E402

OUT = os.path.join(R1.OUT, 'round2')
RUNS = os.path.join(OUT, 'runs')
LOGS = os.path.join(OUT, 'logs')
for _d in (RUNS, LOGS):
    os.makedirs(_d, exist_ok=True)

RETRY_OLD = 'for r in (600, 1200, 2400) if r != dpi)]'
RETRY_NEW = 'for r in () if r != dpi)]'
FLOOR_OLD = '            if len(placed) >= 3:\n'


def load(retry=True, floor=3):
    import types
    s2 = json.load(open(os.path.join(R1.CHAIN, 'build.json')))['s2']
    pre = open(os.path.join(R1.CHAIN, 'b.py'), 'rb').read()[:s2]
    src = open(R1.C_READABLE).read()
    if not retry:
        assert src.count(RETRY_OLD) == 1
        src = src.replace(RETRY_OLD, RETRY_NEW)
    if floor != 3:
        assert src.count(FLOOR_OLD) == 1
        src = src.replace(FLOOR_OLD, '            if len(placed) >= %d:\n' % floor)
    m = types.ModuleType('c_readable_rf')
    m.__file__ = R1.C_READABLE
    exec(compile(pre + src.encode(), R1.C_READABLE, 'exec'), m.__dict__)
    m.VARIANT = dict(retry=retry, floor=floor)
    return m


def truth():
    T = {r['name']: r for r in json.load(open(os.path.join(R1.OUT, 'truth.json')))['images']}
    p = os.path.join(OUT, 'truth.json')
    if os.path.exists(p):
        T.update({r['name']: r for r in json.load(open(p))['images']})
    p = os.path.join(OUT, 'truth_rf.json')        # rf_material.py's own copy
    if os.path.exists(p):
        T.update({r['name']: r for r in json.load(open(p))['images']})
    return T


class _Clock:
    def __init__(self):
        self.w0, self.p0 = time.time(), time.process_time()

    def now(self):
        return round(time.time() - self.w0, 2), round(time.process_time() - self.p0, 2)


def read(ns, rx, path, dpi):
    """One read_scan, instrumented; returns a dict (see the module docstring)."""
    clk = _Clock()
    passes = [dict(dpi=round(dpi, 3), tracks=0, lattices=0, blocks=0, hits=0, place=[], start=clk.now())]
    cur = lambda: passes[-1]   # noqa: E731
    S, Rx = ns.Scan, ns.Receiver
    real = dict(track=S.track, first_tile=S.first_tile, place_page=Rx.place_page, decode_tile=Rx.decode_tile)
    dec = dict(n=0, cert=0)

    def track(self, cy, cx, p):
        cur()['tracks'] += 1
        return real['track'](self, cy, cx, p)

    def first_tile(self, lat, ci, cj):
        cur()['blocks'] += 1
        h = real['first_tile'](self, lat, ci, cj)
        if h:
            cur()['hits'] += 1
            cur().setdefault('hit_list', []).append(dict(err=h[0], rot=h[1], counter=h[4], lattice=lat_geom(lat)))
        return h

    def place_page(self, sc, lat):
        cur()['lattices'] += 1
        r = real['place_page'](self, sc, lat)
        cur()['place'].append(0 if not r else len(r))
        return r

    def decode_tile(self, sc, lat, tile, dd, counter):
        dec['n'] += 1
        r = real['decode_tile'](self, sc, lat, tile, dd, counter)
        dec['cert'] += bool(r)
        return r

    class Out(io.TextIOBase):
        def __init__(self):
            self.lines = []

        def write(self, s):
            for ln in s.splitlines():
                if ln.strip():
                    self.lines.append((clk.now(), ln))
                    if 'trying' in ln:
                        m = re.search(r'trying (\d+) dpi', ln)
                        passes[-1]['end'] = clk.now()
                        passes.append(dict(dpi=int(m.group(1)), tracks=0, lattices=0, blocks=0, hits=0, place=[],
                                           start=clk.now()))
            return len(s)

    S.track, S.first_tile, Rx.place_page, Rx.decode_tile = track, first_tile, place_page, decode_tile
    out = Out()
    try:
        with contextlib.redirect_stdout(out):
            line = rx.read_scan(path, dpi)
        exc = None
    except Exception as e:     # noqa: BLE001
        line, exc = None, '%s: %s' % (type(e).__name__, e)
    finally:
        S.track, S.first_tile, Rx.place_page, Rx.decode_tile = (real['track'], real['first_tile'],
                                                                 real['place_page'], real['decode_tile'])
    wall, proc = clk.now()
    passes[-1].setdefault('end', (wall, proc))
    for ps in passes:
        ps['wall_s'] = round(ps['end'][0] - ps['start'][0], 2)
        ps['proc_s'] = round(ps['end'][1] - ps['start'][1], 2)
        ps['placed_max'] = max(ps['place'], default=0)
        ps['lattices_placing'] = sum(1 for x in ps['place'] if x)
    rec = dict(seed_dpi=round(dpi, 3), seed_pitch=round(dpi / 200, 5), variant=ns.VARIANT, wall_s=wall, proc_s=proc,
               line=line, error=exc, printed=[ln for _, ln in out.lines], passes=passes,
               tracks=sum(p['tracks'] for p in passes), lattices=sum(p['lattices'] for p in passes),
               blocks=sum(p['blocks'] for p in passes), address_hits=sum(p['hits'] for p in passes),
               decode_calls=dec['n'], decode_certified=dec['cert'])
    rec['placed'] = rec['certified'] = 0
    if line:
        m = re.search(r'tiles placed (\d+)/(\d+), decoded (\d+), certified (\d+)', line)
        if m:
            rec.update(placed=int(m.group(1)), decoded=int(m.group(3)), certified=int(m.group(4)))
        m = re.search(r'symbols held (\d+) / needed (\d+); (\w+)', line)
        if m:
            rec.update(held=int(m.group(1)), needed=int(m.group(2)), state=m.group(3))
        m = re.search(r': page (\d+), turn (\d+)', line)
        if m:
            rec.update(page=int(m.group(1)), turn=int(m.group(2)))
        rec['outcome'] = ('no lattice' if 'no cell lattice found' in line else
                          'no address' if 'no tile address found' in line else 'placed')
    v = rx.vol
    if v is not None and v.payload is not None:
        p = bytes(v.payload)
        rec['payload'] = dict(bytes=len(p), sha256=hashlib.sha256(p).hexdigest(),
                              is_record=len(p) == R1.RECORD_LEN and hashlib.sha256(p).hexdigest() == R1.RECORD_SHA)
    rec['closed'] = 'payload' in rec
    return rec


def lat_geom(lat):
    g = R1.lat_geom(lat)
    return {k: (round(v, 4) if isinstance(v, float) else [round(x, 1) for x in v]) for k, v in g.items()}


def run_pool(fn, jobs, outfile, n):
    """Run fn(job) for every job not yet in outfile (JSONL, key '_job'), n processes, one job a process."""
    from multiprocessing import Pool
    done = set()
    if os.path.exists(outfile):
        for ln in open(outfile):
            r = json.loads(ln)
            if 'traceback' not in r:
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
            print('[%7.1fs] %s done: %s' % (time.time() - t0, json.dumps(job), r.get('summary', '')), flush=True)


def _wrap(arg):
    fn, job = arg
    try:
        return job, fn(job)
    except Exception:     # noqa: BLE001
        import traceback
        return job, dict(traceback=traceback.format_exc())
