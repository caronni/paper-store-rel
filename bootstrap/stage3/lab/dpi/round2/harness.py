"""Card 5.8, second round: the shared harness of the anatomy and angle runs.

Not run by itself.  It loads bootstrap/stage3/c_readable.py as b.py writes
c.py (the chain build's b.py[:S2] in front, one namespace: the first round's
runs.load_ns), optionally with exact text substitutions (each asserted to
occur exactly once) for the variants: the wider angle search, the refusal
rules.  instrument() wraps, in that namespace only, Scan.find_lattice (one
record per dpi pass), Scan.track (one record per lattice candidate: the
coarse angle search is the time spent in phase() at cell (0, 0), the ring
walk the rest), Scan.first_tile (per block: time, hit, the pad matches = the
printed_word calls made inside it), Receiver.place_page (time, placed) and
Receiver.decode_tile (time, certified, in order).  Every segment carries wall
time (perf_counter) and process time (time.process_time, this process only).
"""
import contextlib
import io
import json
import math
import os
import sys
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
sys.path.insert(0, LAB)
import runs as R1          # noqa: E402  (the first round's harness: paths, load_ns, truth)

BOOT = R1.BOOT
OUT1 = R1.OUT
OUT = os.path.join(OUT1, 'round2')
RUNS = os.path.join(OUT, 'runs')
LOGS = os.path.join(OUT, 'logs')
MAT = os.path.join(OUT, 'material')
for d in (OUT, RUNS, LOGS, MAT):
    os.makedirs(d, exist_ok=True)


def truth():
    """The first round's truth.json and proto_truth.json, plus round 2's material."""
    T = {r['name']: r for r in json.load(open(os.path.join(OUT1, 'truth.json')))['images']}
    p = os.path.join(OUT1, 'proto_truth.json')
    if os.path.exists(p):
        T.update({r['name']: r for r in json.load(open(p))['images']})
    p = os.path.join(OUT, 'truth.json')
    if os.path.exists(p):
        T.update({r['name']: r for r in json.load(open(p))['images']})
    return T


# --------------------------------------------------------------- variants
WIDE = [('for t in range(-20, 21):                  # -10 .. 10 degrees, 0.5 apart',
         'for t in range(-40, 41):                  # -20 .. 20 degrees, 0.5 apart')]

# The refusal rules (refusal.py says which were tried and why).
#   N<k>: a dpi pass ends once k lattices have placed nothing (the k-th is still tried)
#   D<k>: a page's decoding ends once its first k tiles tried all failed
def rule_N(k):
    return [('            for lat in sc.find_lattice():           # until a lattice places a tile\n'
             '                found = lat\n'
             '                placed = self.place_page(sc, lat)\n'
             '                if placed:\n'
             '                    break\n',
             '            for n, lat in enumerate(sc.find_lattice()):           # until a lattice places a tile\n'
             '                found = lat\n'
             '                placed = self.place_page(sc, lat)\n'
             '                if placed or n >= %d:\n'
             '                    break\n' % (k - 1))]


def rule_D(k):
    return [('        for tile, dd in placed.items():\n',
             '        for tile, dd in placed.items():\n'
             '            if tried >= %d > certified:\n'
             '                break\n' % k)]


RULES = {'N1': rule_N(1), 'N2': rule_N(2), 'N3': rule_N(3), 'D16': rule_D(16)}


def load_variant(subs=(), tag='orig'):
    """c_readable.py behind b.py[:S2], with the substitutions applied."""
    s2 = json.load(open(os.path.join(R1.CHAIN, 'build.json')))['s2']
    pre = open(os.path.join(R1.CHAIN, 'b.py'), 'rb').read()[:s2]
    src = open(R1.C_READABLE, encoding='utf-8').read()
    for a, b in subs:
        assert src.count(a) == 1, ('substitution does not occur once', tag, a[:60])
        src = src.replace(a, b)
    m = types.ModuleType('c_readable_' + tag)
    m.__file__ = R1.C_READABLE
    exec(compile(pre + src.encode('utf-8'), R1.C_READABLE + ':' + tag, 'exec'), m.__dict__)
    return m


def variant(name):
    subs = []
    for part in name.split('+'):
        if part == 'orig':
            continue
        subs += WIDE if part == 'wide' else RULES[part]
    return load_variant(subs, name)


# ------------------------------------------------------------ instruments
class Clock:
    def __init__(self):
        self.w, self.c = time.perf_counter(), time.process_time()

    def lap(self):
        return round(time.perf_counter() - self.w, 4), round(time.process_time() - self.c, 4)


def lat_geom(lat):
    oy, ox, ay, ax, by, bx = lat
    la, lb = math.hypot(ay, ax), math.hypot(by, bx)
    return dict(la=round(la, 5), lb=round(lb, 5), angle_deg=round(math.degrees(math.atan2(-ax, ay)), 4),
                ortho_cos=round((ay * by + ax * bx) / (la * lb), 5))


def instrument(m, rec):
    """Wrap the namespace's methods; the records go into rec (a dict)."""
    S, Rx = m.Scan, m.Receiver
    o_find, o_track, o_phase, o_first = S.find_lattice, S.track, S.phase, S.first_tile
    o_place_page, o_decode, o_pw = Rx.place_page, Rx.decode_tile, m.printed_word
    st = {'coarse': [0.0, 0.0], 'in_first': False, 'pw': 0}
    rec.setdefault('passes', [])
    rec.setdefault('decode', [])

    def find_lattice(self):
        rec['passes'].append({'pitch': round(self.pitch, 5), 'cands': []})
        yield from o_find(self)

    def phase(self, lat, ci, cj, n, step):
        if ci == 0 and cj == 0:
            w, c = time.perf_counter(), time.process_time()
            r = o_phase(self, lat, ci, cj, n, step)
            st['coarse'][0] += time.perf_counter() - w
            st['coarse'][1] += time.process_time() - c
            return r
        return o_phase(self, lat, ci, cj, n, step)

    def track(self, cy, cx, p):
        st['coarse'] = [0.0, 0.0]
        k = Clock()
        lat = o_track(self, cy, cx, p)
        w, c = k.lap()
        cand = {'cy': round(cy, 1), 'cx': round(cx, 1), 'p': round(p, 4), 'wall': w, 'cpu': c,
                'coarse_wall': round(st['coarse'][0], 4), 'coarse_cpu': round(st['coarse'][1], 4),
                'walk_cpu': round(c - st['coarse'][1], 4), 'accepted': lat is not None}
        if lat:
            cand.update(lat_geom(lat))
        rec['passes'][-1]['cands'].append(cand)
        return lat

    def printed_word(counter):
        if st['in_first']:
            st['pw'] += 1
        return o_pw(counter)

    def first_tile(self, lat, ci, cj):
        st['in_first'], st['pw'] = True, 0
        k = Clock()
        try:
            hit = o_first(self, lat, ci, cj)
        finally:
            st['in_first'] = False
        w, c = k.lap()
        b = {'ci': ci, 'cj': cj, 'wall': w, 'cpu': c, 'pad_matches': st['pw'], 'hit': hit is not None}
        if hit:
            b.update(word_err=hit[0], rot=hit[1], counter=hit[4])
        st['blocks'].append(b)
        return hit

    def place_page(self, sc, lat):
        st['blocks'] = []
        k = Clock()
        placed = o_place_page(self, sc, lat)
        w, c = k.lap()
        ft_c = sum(b['cpu'] for b in st['blocks'])
        ft_w = sum(b['wall'] for b in st['blocks'])
        pp = {'wall': w, 'cpu': c, 'first_tile_cpu': round(ft_c, 4), 'first_tile_wall': round(ft_w, 4),
              'walk_cpu': round(c - ft_c, 4), 'blocks': st['blocks'], 'n_blocks': len(st['blocks']),
              'address_matches': sum(b['hit'] for b in st['blocks']),
              'pad_matches': sum(b['pad_matches'] for b in st['blocks']),
              'placed': len(placed) if placed else 0}
        cands = rec['passes'][-1]['cands']
        cands[-1]['place'] = pp
        return placed

    def decode_tile(self, sc, lat, tile, dd, counter):
        k = Clock()
        r = o_decode(self, sc, lat, tile, dd, counter)
        w, c = k.lap()
        rec['decode'].append([tile[0], tile[1], bool(r), w, c])
        return r

    S.find_lattice, S.track, S.phase, S.first_tile = find_lattice, track, phase, first_tile
    Rx.place_page, Rx.decode_tile = place_page, decode_tile
    m.printed_word = printed_word


def read_instrumented(m, path, pitch, rx=None):
    """One read_scan at dpi = 200 x pitch through an instrumented namespace."""
    rec = {'path': path, 'seed_pitch': pitch, 'dpi': round(200 * pitch, 4)}
    instrument(m, rec)
    rx = rx or m.Receiver()
    out = io.StringIO()
    k = Clock()
    try:
        with contextlib.redirect_stdout(out):
            line = rx.read_scan(path, 200 * pitch)
        exc = None
    except Exception as e:     # noqa: BLE001
        line, exc = None, '%s: %s' % (type(e).__name__, e)
    rec['wall'], rec['cpu'] = k.lap()
    rec.update(line=line, error=exc, printed=out.getvalue().splitlines())
    summarise(rec, rx)
    return rec, rx


def summarise(rec, rx=None):
    import re
    line = rec.get('line') or ''
    mm = re.search(r'tiles placed (\d+)/(\d+), decoded (\d+), certified (\d+)', line)
    rec['placed'], rec['decoded'], rec['certified'] = ((int(mm.group(1)), int(mm.group(3)), int(mm.group(4)))
                                                       if mm else (0, 0, 0))
    rec['closed'] = bool(rx is not None and rx.vol is not None and rx.vol.payload is not None)
    if rec['closed']:
        import hashlib
        p = bytes(rx.vol.payload)
        rec['payload_is_record'] = len(p) == R1.RECORD_LEN and hashlib.sha256(p).hexdigest() == R1.RECORD_SHA
    cands = [c for P in rec['passes'] for c in P['cands']]
    pp = [c['place'] for c in cands if 'place' in c]
    rec['counts'] = dict(
        passes=len(rec['passes']), candidates=len(cands), lattices=sum(c['accepted'] for c in cands),
        first_tile_searches=sum(p['n_blocks'] for p in pp), address_matches=sum(p['address_matches'] for p in pp),
        pad_matches=sum(p['pad_matches'] for p in pp), lattices_placing=sum(1 for p in pp if p['placed']),
        tiles_decoded=len(rec['decode']), tiles_certified=sum(1 for d in rec['decode'] if d[2]))
    rec['cpu_split'] = dict(
        coarse=round(sum(c['coarse_cpu'] for c in cands), 2),
        walk=round(sum(c['walk_cpu'] for c in cands), 2),
        track=round(sum(c['cpu'] for c in cands), 2),
        first_tile=round(sum(p['first_tile_cpu'] for p in pp), 2),
        place_walk=round(sum(p['walk_cpu'] for p in pp), 2),
        decode=round(sum(d[4] for d in rec['decode']), 2))
    rec['cpu_split']['other'] = round(rec['cpu'] - sum(rec['cpu_split'][k] for k in
                                                       ('track', 'first_tile', 'place_walk', 'decode')), 2)


# ------------------------------------------------------- one-tile measure
def one_tile(m, path, pitch):
    """The ladder's measure at one trial pitch: the first lattice
    find_lattice yields, the first tile over the nine blocks, that tile
    placed and decoded (runs.ladder_one's steps for one rung)."""
    k = Clock()
    sc = m.Scan(path, 200 * pitch)
    sc.pitch = pitch
    rx = m.Receiver()
    row = {'pitch': pitch}
    ncand = [0]
    o_track = sc.track

    def track(cy, cx, p):
        ncand[0] += 1
        return o_track(cy, cx, p)
    sc.track = track
    lat = None
    for lat in sc.find_lattice():
        break
    row['lattice'] = lat is not None
    row['candidates_to_lattice'] = ncand[0]
    row['t_lattice_wall'], row['t_lattice_cpu'] = k.lap()
    row['certified'] = False
    if lat:
        row.update(lat_geom(lat))
        hit = None
        for bi, (ci, cj) in enumerate(R1.BLOCKS):
            hit = sc.first_tile(lat, ci, cj)
            if hit:
                break
        row['tile_found'] = hit is not None
        if hit:
            err, rot, ai, aj, counter = hit
            row.update(block=bi, word_err=err, rot=rot, counter=counter)
            sc.rot, sc.anchor = rot, (ai, aj)
            rx.page, local = divmod(counter, m.TILES_PER_PAGE)
            sc.t0 = divmod(local, m.TILES_X)
            dd = sc.place(lat, sc.t0, (0, 0), m.printed_word(counter))
            r = dd is not None and rx.decode_tile(sc, lat, sc.t0, dd, counter)
            row['tile_placed'] = dd is not None
            row['certified'] = bool(r)
    row['wall'], row['cpu'] = k.lap()
    return row


# ------------------------------------------------------------------ pools
def run_pool(fn, jobs, outfile, n, log=None):
    """Resumable: a job already in outfile is skipped.  One process per job."""
    from multiprocessing import Pool
    done = set()
    if os.path.exists(outfile):
        for ln in open(outfile):
            done.add(json.dumps(json.loads(ln)['_job']))
    todo = [j for j in jobs if json.dumps(j) not in done]
    print('%d jobs, %d done, %d to run on %d processes' % (len(jobs), len(jobs) - len(todo), len(todo), n),
          flush=True)
    t0 = time.time()
    with Pool(n, maxtasksperchild=1) as pool:
        for job, r in pool.imap_unordered(_wrap, [(fn, j) for j in todo]):
            r['_job'] = job
            with open(outfile, 'a') as f:
                f.write(json.dumps(r) + '\n')
            print('[%7.1fs] %s done: %s' % (time.time() - t0, json.dumps(job), r.get('_brief', '')), flush=True)


def _wrap(arg):
    fn, job = arg
    try:
        return job, fn(job)
    except Exception:     # noqa: BLE001
        import traceback
        return job, dict(error=traceback.format_exc())
