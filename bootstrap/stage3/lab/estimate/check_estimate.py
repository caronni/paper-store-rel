"""The owner's order of 2026-11-04 (the estimate in front, the tile map, the
progress lines): the scan-free checks of the harness copy
lab/estimate/c_estimate.py, as lab/ladder/check_ladder.py checked the ladder's.
Nothing of stage3/ is edited; make_c.py and unit_c.py are imported as modules
(neither writes at import), lab/dpi/e1min.py as the estimate's reference.

  (a) compile  the copy behind the chain build's b.py[:S2] (as lab/dpi/runs.py
               load_ns), one namespace; the constants and the signatures;
               neither d nor b bound (make_c's check, on the copy and on the
               hand-minified form price_estimate.py made);
  (b) confine  the diff c_readable.py -> the copy (its header excluded), hunk by
               hunk with make_c.py's diff_hunks/spans/owner: every changed line
               in the module docstring, a comment or blank line, or one of
               CHANGED (Scan.estimate new, Scan.sweep's docstring,
               Receiver.read_scan); with those dropped, the trees
               ast-identical; then the landing: make_c's revamp() (step (g))
               run in this process with REVAMP_CHANGED | CHANGED, on today's
               c_readable.py (must give its 35 hunks) and on the copy (gives
               REVAMP_HUNKS after landing), its records written here;
  (c) synthetic main() of the copy and of the minified form driven with a
               stand-in Receiver whose read_scan(self, name) prints the new
               lines and a map before it closes the volume, as unit_c.py's
               'synthetic' does: d.py and d.ata byte-exact, the close and
               instruction lines, the prompt, the second scan never read;
  (d) estimate on ranker-smoke.pgm (the ladder's, 256 px, 4.5 px at 3 degrees)
               and synthetic pages made here (1,600 px at 3.0 px and 2
               degrees, 8 and 16 bit; 1,600 px at 6.0 px; noise alone; a flat blank page):
               Scan.estimate against lab/dpi/e1min.pitch (equal), the minified
               form's against the copy's (equal), the process time, the rung
               nearest and the first rungs of the walk; then the pages that
               crashed the unguarded form (the review of 2026-11-04): the
               3.0 px pages cut to a third of their bytes and pages of 1 to 3
               pixels a side, the estimate raising nothing (copy and minified
               form equal) where lab/dpi/e1min.pitch raises; the copy's rung
               order p / e + e / p against the reference max(p / e, e / p) on
               a 0.0005 px grid of estimates from 1 to 16 px, on every rung
               and on every geometric and arithmetic midpoint (equal but for
               exact ties of the two forms);
  (e) read_scan on those pages, its lattice search, placement and decoding
               stubbed (the estimate real): the rungs in the order of their
               ratio to the estimate (from 3.0 with none), two lattices a rung,
               one 'no tile placed' line a failed rung, the lattice line's
               pitch, angle and turn (the angle by its sine, by / |b| * 57.3,
               against the true angle over -10 .. 10 degrees), D16, the final line parsed by the
               harnesses' patterns, no other line holding both 'tiles placed'
               and ': page ' nor 'volume complete'; and the map on a stand-in
               volume with counters held on pages 0, 1 and 2 and a placed set on
               page 1: the exact text against the sketch's own rendering and
               the three states counted; the same runs on the minified form,
               its printed text equal to the copy's.

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/estimate/check_estimate.py

Writes build/stage3-revamp/estimate/check.json (and synthetic/, g/, pages/).
One process; about a minute.
"""
import ast
import contextlib
import hashlib
import inspect
import io
import json
import math
import os
import re
import shutil
import sys
import time
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STAGE3 = HERE.parent.parent
BOOT = STAGE3.parent
OUT = BOOT / 'build' / 'stage3-revamp' / 'estimate'
CHAIN = BOOT / 'build' / 'sheets' / 'stage1' / 'upper'
COPY = HERE / 'c_estimate.py'
READABLE = STAGE3 / 'c_readable.py'
MIN = OUT / 'c_estimate.min.py'
SMOKE = BOOT / 'build' / 'stage3-revamp' / 'ladder' / 'ranker-smoke.pgm'
sys.path.insert(0, str(STAGE3))
sys.path.insert(0, str(STAGE3 / 'lab' / 'dpi'))
import make_c as M  # noqa: E402
import unit_c as U  # noqa: E402
import e1min  # noqa: E402

CHANGED = {'Scan.estimate', 'Scan.sweep', 'Receiver.read_scan'}
AMAP = json.loads((BOOT / 'build' / 'stage3' / 'make_c.json').read_text())['m3']['map']
MIN_NAMES = dict(AMAP, estimate='o', Scan='Ae', Receiver='Aj')   # the hand form's spelling (price_estimate.py)
RESULTS = {}


def rec(key, row):
    RESULTS[key] = row
    print(key, json.dumps(row)[:600], flush=True)


def body(text):
    """The copy without its header comment (everything before the module docstring)."""
    return text[text.index('"""'):]


def load(path, tag):
    s2 = json.load(open(CHAIN / 'build.json'))['s2']
    pre = (CHAIN / 'b.py').read_bytes()[:s2]
    m = types.ModuleType(tag)
    m.__file__ = str(path)
    exec(compile(pre + Path(path).read_bytes(), str(path), 'exec'), m.__dict__)
    return m


# ------------------------------------------------------------------ (a)
def check_compile():
    m = load(COPY, 'c_estimate')
    sig = {f: list(inspect.signature(getattr(c, f.split('.')[1])).parameters)
           for f, c in (('Scan.estimate', m.Scan), ('Receiver.read_scan', m.Receiver), ('Scan.sweep', m.Scan),
                        ('Scan.track', m.Scan), ('Scan.__init__', m.Scan))}
    unbound = dict(copy=M.inherited_bindings(body(COPY.read_text()))[0])
    if MIN.exists():
        unbound['min'] = M.inherited_bindings(MIN.read_text())[0]
    row = dict(compiled=True, LADDER_P0=m.LADDER_P0, LADDER_K=m.LADDER_K, TILES=(m.TILES_Y, m.TILES_X),
               signatures=sig, d_or_b_bound={k: [str(x) for x in v] for k, v in unbound.items()},
               min_compiled=MIN.exists())
    row['ok'] = (m.LADDER_P0 == 1.4 and m.LADDER_K == 29 and sig['Scan.estimate'] == ['self']
                 and sig['Receiver.read_scan'] == ['self', 'name'] and not any(unbound.values()))
    rec('a_compile', row)
    return m


# ------------------------------------------------------------------ (b)
def check_confined():
    a, b = READABLE.read_text(), body(COPY.read_text())
    diff, hunks = M.diff_hunks(a, b, 'bootstrap/stage3/c_readable.py', 'bootstrap/stage3/lab/estimate/c_estimate.py')
    (HERE / 'c_estimate.diff').write_text(''.join(diff))
    ta, tb = ast.parse(a), ast.parse(b)
    da, db = M.module_doc_lines(ta), M.module_doc_lines(tb)
    sa, sb = M.spans(ta), M.spans(tb)
    la, lb = a.splitlines(), b.splitlines()

    def where(side, line):
        t = (la if side == 'old' else lb)[line - 1].strip()
        if not t or t.startswith('#'):
            return 'comment'
        d = da if side == 'old' else db
        if d[0] <= line <= d[1]:
            return 'docstring'
        f = M.owner(sa if side == 'old' else sb, line)
        return f if f in CHANGED else None

    by, rows = {}, []
    for h in hunks:
        (o0, oc), (n0, nc) = h['old'], h['new']
        tags = [where('old', o0 + k) for k in range(oc)] + [where('new', n0 + k) for k in range(nc)]
        assert all(tags), (h['head'], h['minus'][:3], h['plus'][:3])
        for t in sorted(set(tags)):
            by[t] = by.get(t, 0) + 1
        rows.append(dict(head=h['head'], minus=len(h['minus']), plus=len(h['plus']), where=sorted(set(tags))))
    for t in (ta, tb):
        t.body = t.body[1:]
    gone = M.drop_functions(ta, CHANGED), M.drop_functions(tb, CHANGED)
    identical = ast.dump(ta) == ast.dump(tb)
    code = [r for r in rows if set(r['where']) - {'docstring', 'comment'}]
    rec('b_confined', dict(hunks=len(hunks), code_hunks=len(code), docstring_or_comment_hunks=len(hunks) - len(code),
                           lines_minus=sum(r['minus'] for r in rows), lines_plus=sum(r['plus'] for r in rows),
                           hunks_by_place=by, functions_dropped=dict(readable=gone[0], copy=gone[1]),
                           ast_identical_otherwise=identical, per_hunk=rows, ok=identical))
    landing()


def landing():
    """make_c's (g) as it would run after landing, in this process, records under OUT/g."""
    anchor = M.ANCHOR.read_text()
    assert M.sha(anchor) == M.ANCHOR_SHA
    saved = {k: getattr(M, k) for k in ('SOURCE', 'BUILD', 'REVAMP_CHANGED', 'REVAMP_HUNKS')}
    g = OUT / 'g'
    g.mkdir(parents=True, exist_ok=True)
    stripped = g / 'c_estimate.body.py'
    stripped.write_text(body(COPY.read_text()))
    rows = {}
    try:
        M.REVAMP_CHANGED = set(saved['REVAMP_CHANGED']) | CHANGED
        for tag, src in (('today', READABLE), ('copy', stripped)):
            M.SOURCE, M.BUILD = src, g / tag
            M.BUILD.mkdir(exist_ok=True)
            M.REVAMP_HUNKS = saved['REVAMP_HUNKS'] if tag == 'today' else None
            n0 = len(M.LOG)
            M.revamp(anchor)
            r = json.loads((M.BUILD / 'provenance-revamp.json').read_text())
            rows[tag] = dict(source=str(src.relative_to(BOOT)), hunks=len(r['hunks']),
                             hunks_by_place=r['hunks_by_place'], log=M.LOG[n0:])
    finally:
        for k, v in saved.items():
            setattr(M, k, v)
    rec('b_landing', dict(revamp_changed_add=sorted(CHANGED - saved['REVAMP_CHANGED']),
                          revamp_new_module=list(M.REVAMP_NEW_MODULE), revamp_new_module_change='none',
                          revamp_hunks_today=rows['today']['hunks'], revamp_hunks_after=rows['copy']['hunks'],
                          runs=rows, ok=rows['today']['hunks'] == saved['REVAMP_HUNKS']))


# ------------------------------------------------------------------ (c)
STAND_IN_LINES = ['fake: pitch estimate 3.02 px', 'fake: trial pitch 2.80 px: no tile placed',
                  'fake: cell lattice found, pitch 3.020 px, angle 2.5 deg, turn 90, 840 tiles placed, decoding',
                  '', 'page 0                   ', '#' * 24, 'o' * 24, '.' * 24]


def drive(mod, rx, mainname, payload, work, A):
    """unit_c.drive with a read_scan(self, name) that prints the new lines and a map first."""
    g = lambda n: A.get(n, n)  # noqa: E731
    v = type('V', (), {})()
    for k, val in (('scans', ['fake']), ('payload', payload)):
        setattr(v, g(k), val)
    calls = []

    def init(self):
        setattr(self, g('vol'), None)

    def read_scan(self, name):
        calls.append(name)
        for ln in STAND_IN_LINES:
            print(ln)
        setattr(self, g('vol'), v)
        return 'fake: page 0, turn 90, tiles placed 840/840, decoded 840, certified 840; symbols held 840 / needed 766; done'
    fake = type('FakeRx', (), {'__init__': init, g('read_scan'): read_scan})
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    old_rx, old_in, cwd = getattr(mod, rx), sys.stdin, os.getcwd()
    setattr(mod, rx, fake)
    sys.stdin = io.StringIO('fake\nsecond\n\n')
    out = io.StringIO()
    try:
        os.chdir(work)
        with contextlib.redirect_stdout(out):
            getattr(mod, mainname)()
    finally:
        os.chdir(cwd)
        setattr(mod, rx, old_rx)
        sys.stdin = old_in
    return out.getvalue(), calls


def check_synthetic(m, mm):
    pay = U.synthetic_payload()
    forms = [('c_estimate.py', COPY, m, {})]
    if mm is not None:
        forms.append(('c_estimate.min.py', MIN, mm, AMAP))
    for label, path, mod, amap in forms:
        rx, mn = U.names_of(path, amap)
        work = OUT / 'synthetic' / label.replace('.', '_')
        text, calls = drive(mod, rx, mn, pay, work, amap)
        got = {n: (work / n).read_bytes() if (work / n).exists() else None for n in ('d.py', 'd.ata')}
        files = sorted(q.name for q in work.iterdir())
        sha = hashlib.sha256(pay).hexdigest()
        lines = text.splitlines()
        row = dict(form=label, receiver_class=rx, main=mn, payload_bytes=len(pay),
                   d_py_ok=got['d.py'] == U.SYN_D_PY, d_ata_ok=got['d.ata'] == U.SYN_D_ATA, files=files,
                   close_line=any(('%d bytes' % len(pay)) in ln and sha in ln for ln in lines),
                   instruction=any('python3 d.py' in ln for ln in lines),
                   prompt=text.startswith('scan (PGM file; empty line ends): '), scans_read=calls,
                   stand_in_lines_through=all(ln in text for ln in STAND_IN_LINES),   # the first follows the prompt
                   messages=lines[:3] + lines[-3:])
        row['ok'] = (row['d_py_ok'] and row['d_ata_ok'] and files == ['d.ata', 'd.py'] and row['close_line']
                     and row['instruction'] and row['prompt'] and calls == ['fake'] and row['stand_in_lines_through'])
        rec('c_synthetic_' + label, row)


# ------------------------------------------------------------------ (d)
def make_page(path, size, pitch, angle, bpp=1, sub=2, seed=20261104, blank=False):
    """Random cells of PITCH pixels turned by ANGLE degrees, each pixel the mean of sub x sub samples;
    blank 'noise': no cells, the noise only; 'flat': one grey, no noise."""
    rng = np.random.default_rng(seed)
    if blank:
        ink = np.zeros((size, size))
    else:
        n = int(size * 1.5 / pitch) + 4
        cells = rng.integers(0, 2, (n, n))
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        ink = np.zeros((size, size))
        for r0 in range(0, size, 200):                       # in bands, to keep the arrays small
            h = min(200, size - r0)
            y, x = np.mgrid[0:h * sub, 0:size * sub]
            y, x = (y + 0.5) / sub + r0 - size / 2, (x + 0.5) / sub - size / 2
            i = np.floor((c * y + s * x) / pitch).astype(int) + n // 2
            j = np.floor((-s * y + c * x) / pitch).astype(int) + n // 2
            ink[r0:r0 + h] = cells[i, j].reshape(h, sub, size, sub).mean(axis=(1, 3))
    img = (225 - 190 * ink + (0 if blank == 'flat' else rng.normal(0, 6, ink.shape))).clip(0, 255)
    if bpp == 2:
        data, maxv = (img * 257).astype('>u2').tobytes(), 65535
    else:
        data, maxv = img.astype(np.uint8).tobytes(), 255
    path.write_bytes(b'P5\n# estimate check page\n%d %d\n%d\n' % (size, size, maxv) + data)
    return path


def pages():
    P = OUT / 'pages'
    P.mkdir(parents=True, exist_ok=True)
    out = [dict(name='ranker-smoke', path=SMOKE, pitch=4.5, angle=3.0, bpp=1, size=256)]
    for name, pitch, angle, bpp, blank in (('p3.0-a2-8bit', 3.0, 2.0, 1, False), ('p3.0-a2-16bit', 3.0, 2.0, 2, False),
                                           ('p6.0-a-4', 6.0, -4.0, 1, False), ('noise', None, 0.0, 1, 'noise'),
                                           ('blank', None, 0.0, 1, 'flat')):
        path = P / (name + '.pgm')
        make_page(path, 1600, pitch or 3.0, angle, bpp, blank=blank)
        out.append(dict(name=name, path=path, pitch=pitch, angle=angle, bpp=bpp, size=1600))
    return out


def walk(m, est):
    e = est or 3.0
    return sorted((m.LADDER_P0 * 1.08 ** k for k in range(m.LADDER_K)), key=lambda p: max(p / e, e / p))


def check_estimate(m, mm, imgs):
    rows, ok = [], True
    for im in imgs:
        sc = m.Scan(str(im['path']))
        t = time.process_time()
        w = time.perf_counter()
        est = sc.estimate()
        cpu, wall = time.process_time() - t, time.perf_counter() - w
        raw = Path(im['path']).read_bytes()
        ref = e1min.pitch(raw, sc.off, sc.W, sc.H, sc.bpp)
        mest = None
        if mm is not None:
            g = getattr(mm, MIN_NAMES['Scan'])(str(im['path']))
            mest = getattr(g, MIN_NAMES['estimate'])()
        rungs = [m.LADDER_P0 * 1.08 ** k for k in range(m.LADDER_K)]
        order = walk(m, est)
        k_of = {p: k for k, p in enumerate(rungs)}
        near_truth = None if im['pitch'] is None else min(range(len(rungs)),
                                                         key=lambda k: abs(math.log(rungs[k] / im['pitch'])))
        row = dict(image=im['name'], size=im['size'], bpp=sc.bpp, truth_pitch=im['pitch'], angle=im['angle'],
                   estimate=est, e1min=ref, equal_e1min=est == ref, min_form=mest,
                   equal_min=(mest == est) if mm is not None else None,
                   error_pct=None if not (est and im['pitch']) else round(100 * (est / im['pitch'] - 1), 3),
                   cpu_s=round(cpu, 4), wall_s=round(wall, 4),
                   walk_first_k=[k_of[p] for p in order[:6]], walk_first_px=[round(p, 4) for p in order[:6]],
                   rung_nearest_truth=near_truth,
                   rank_in_walk_of_nearest=None if near_truth is None else order.index(rungs[near_truth]) + 1)
        row['ok'] = (row['equal_e1min'] and row['equal_min'] in (True, None)
                     and (est is None if im['name'] == 'blank' else est is not None))
        ok = ok and row['ok']
        rows.append(row)
        rec('d_estimate_' + im['name'], row)
    return rows


def check_robust(m, mm, imgs):
    """The estimate on cut and tiny files: it must raise nothing (main catches only OSError, ValueError and
    IndexError, and a raise there loses the volume); e1min, the unguarded reference, raises ZeroDivisionError."""
    P = OUT / 'pages'
    rows, ok = [], True
    cases = []
    for name in ('p3.0-a2-8bit', 'p3.0-a2-16bit'):
        src = next(i for i in imgs if i['name'] == name)['path']
        raw = Path(src).read_bytes()
        path = P / (name + '-cut3.pgm')
        path.write_bytes(raw[:len(raw) // 3])
        cases.append((name + '-cut3', path))
    rng = np.random.default_rng(20261104)
    for h, w in ((1, 1), (2, 2), (3, 3), (3, 40), (40, 3)):
        path = P / ('tiny-%dx%d.pgm' % (h, w))
        path.write_bytes(b'P5\n%d %d\n255\n' % (w, h) + rng.integers(0, 256, h * w).astype(np.uint8).tobytes())
        cases.append(('tiny-%dx%d' % (h, w), path))
    for name, path in cases:
        row = dict(image=name, bytes=len(Path(path).read_bytes()))
        sc = m.Scan(str(path))
        try:
            row['estimate'] = sc.estimate()
            row['raised'] = None
        except Exception as e:                       # noqa: BLE001 -- the point of the check
            row['estimate'], row['raised'] = None, repr(e)
        if mm is not None:
            g = getattr(mm, MIN_NAMES['Scan'])(str(path))
            try:
                row['min_form'] = getattr(g, MIN_NAMES['estimate'])()
                row['min_raised'] = None
            except Exception as e:                   # noqa: BLE001
                row['min_form'], row['min_raised'] = None, repr(e)
        try:
            row['e1min'] = e1min.pitch(Path(path).read_bytes(), sc.off, sc.W, sc.H, sc.bpp)
            row['e1min_raised'] = None
        except Exception as e:                       # noqa: BLE001
            row['e1min'], row['e1min_raised'] = None, repr(e)
        row['ok'] = row['raised'] is None and (mm is None or (row['min_raised'] is None
                                                              and row['min_form'] == row['estimate']))
        ok = ok and row['ok']
        rows.append(row)
    rec('d_estimate_robust', dict(rows=rows, ok=ok))


def check_walk_key(m):
    """The copy's rung order (p / e + e / p, as read_scan spells it) against the reference max(p / e, e / p)."""
    R = [m.LADDER_P0 * 1.08 ** k for k in range(m.LADDER_K)]
    sets = dict(grid=[1.0 + i * 0.0005 for i in range(30001)], rung=list(R),
                gmid=[math.sqrt(a * b) for a, b in zip(R, R[1:])], amid=[(a + b) / 2 for a, b in zip(R, R[1:])])
    out = {}
    for label, es in sets.items():
        differ, worst = 0, 0.0
        for e in es:
            a = sorted(R, key=lambda p: max(p / e, e / p))
            b = sorted(R, key=lambda p: p / e + e / p)
            if a != b:
                differ += 1
                worst = max(worst, max(abs(abs(math.log(x / e)) - abs(math.log(y / e))) for x, y in zip(a, b)))
        out[label] = dict(estimates=len(es), orders_differ=differ, worst_log_distance_gap=worst)
    ok = (out['grid']['orders_differ'] == 0 and out['amid']['orders_differ'] == 0
          and all(v['worst_log_distance_gap'] < 1e-12 for v in out.values()))
    rec('d_walk_key', dict(out, note='a difference is a swap of two rungs at the same distance (exact ties: an '
                                    'estimate on a rung or on a geometric midpoint)', ok=ok))


def check_angle_form():
    """The lattice line's angle, by / |b| * 57.3 printed %.1f, against the true angle over -10 .. 10 degrees."""
    worst, wrong = 0.0, 0
    n = 0
    for i in range(-1000, 1001):
        t = i / 100
        _, _, ay, ax, by, bx = lattice(3.0, t)
        a = by / (by * by + bx * bx) ** 0.5 * 57.3
        worst = max(worst, abs(a - t))
        wrong += ('%.1f' % a) != ('%.1f' % t)
        n += 1
    rec('e_angle_form', dict(angles=n, step_deg=0.01, max_abs_err_deg=round(worst, 5), printed_differ=wrong,
                             ok=worst < 0.06))


# ------------------------------------------------------------------ (e)
FINAL = re.compile(r'tiles placed (\d+)/(\d+), decoded (\d+), certified (\d+)')
PAGE = re.compile(r': page (\d+), turn (\d+)')


def ref_map(held, page, placed, TY, TX, TPP):
    """The orchestrator's sketch, rendered here as the reference."""
    out = []
    pages_ = sorted({c // TPP for c in held} | {page})
    for k in range(0, len(pages_), 2):
        out.append('\n' + '   '.join('page %-19d' % p for p in pages_[k:k + 2]))
        for y in range(TY):
            out.append('   '.join(''.join('#' if p * TPP + y * TX + x in held
                                          else 'o' if p == page and (y, x) in placed else '.'
                                          for x in range(TX)) for p in pages_[k:k + 2]))
    return '\n'.join(out) + '\n'


def lattice(pitch, angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return (100.0, 100.0, pitch * c, -pitch * s, pitch * s, pitch * c)


class Stubs:
    """read_scan's lattice search, placement, decoding and volume, stubbed, for one module form."""

    def __init__(self, mod, names):
        self.m, self.n = mod, (lambda k: names.get(k, k))
        self.Scan, self.Rx = getattr(mod, names.get('Scan', 'Scan')), getattr(mod, names.get('Receiver', 'Receiver'))
        self.log = []

    def run(self, path, place_at=None, ntiles=0, cert=(), held=None, page=1, rot=1, lat=None, nlat=3):
        g, m, log = self.n, self.m, self.log
        log.clear()
        TX, TY = m.TILES_X if hasattr(m, 'TILES_X') else m.O, m.TILES_Y if hasattr(m, 'TILES_Y') else m.p
        TPP = TX * TY
        lat = lat or lattice(3.02, 2.5)

        def find_lattice(sc):
            for k in range(nlat):
                log.append(('lattice', getattr(sc, g('pitch')), k))
                yield lat[:5] + (lat[5] + 1e-12 * k,)
        rx = self.Rx()
        vol = None
        if held is not None:
            vol = types.SimpleNamespace()
            for k, v in (('symbols', dict(held)), ('payload', None), ('scans', [])):
                setattr(vol, g(k), v)
            setattr(vol, g('begin'), lambda name: getattr(vol, g('scans')).append(name))
            setattr(vol, g('state'), lambda: 'symbols held %d / needed %d; more' % (len(getattr(vol, g('symbols'))), 1000))
            setattr(rx, g('vol'), vol)
            setattr(rx, g('enter'), lambda c, bit, sym: getattr(vol, g('symbols')).__setitem__(c, sym))
        placed_tiles = {}

        def place_page(sc_, lat_):
            log.append(('place', getattr(sc_, g('pitch')), lat_[5]))
            if place_at is not None and abs(getattr(sc_, g('pitch')) - place_at) < 1e-9 and lat_[5] > lat[5]:
                setattr(sc_, g('rot'), rot)
                setattr(rx, g('page'), page)
                placed_tiles.clear()
                placed_tiles.update({(k // TX, k % TX): (0, 0) for k in ntiles})
                return dict(placed_tiles)
            return None

        def decode_tile(sc_, lat_, tile, dd, counter):
            log.append(('decode', counter))
            return (0, counter) if counter in cert else None
        setattr(rx, g('place_page'), place_page)
        setattr(rx, g('decode_tile'), decode_tile)
        saved = getattr(self.Scan, g('find_lattice'))
        setattr(self.Scan, g('find_lattice'), find_lattice)
        try:
            with contextlib.redirect_stdout(io.StringIO()) as o:
                line = getattr(rx, g('read_scan'))(str(path))
        finally:
            setattr(self.Scan, g('find_lattice'), saved)
        held_after = dict(getattr(vol, g('symbols'))) if vol is not None else {}
        return dict(line=line, printed=o.getvalue(), log=list(log), placed=placed_tiles, held=held_after,
                    TX=TX, TY=TY, TPP=TPP)


def check_read_scan(m, mm, imgs):
    forms = [('copy', m, {})] + ([('min', mm, MIN_NAMES)] if mm is not None else [])
    TX, TY = m.TILES_X, m.TILES_Y
    TPP = TX * TY
    page3 = next(i for i in imgs if i['name'] == 'p3.0-a2-8bit')
    blank = next(i for i in imgs if i['name'] == 'blank')
    texts = {}
    for label, mod, names in forms:
        S = Stubs(mod, names)
        est = m.Scan(str(page3['path'])).estimate()
        order = walk(m, est)
        # 1. nothing places: every rung in the walk's order, two lattices each, one line a rung
        r0 = S.run(page3['path'])
        tried = [x[1] for x in r0['log'] if x[0] == 'lattice' and x[2] == 0]
        per_rung = {p: sum(1 for x in r0['log'] if x[0] == 'place' and x[1] == p) for p in tried}
        lines0 = r0['printed'].splitlines()
        rung_lines = [ln for ln in lines0 if ln.endswith(': no tile placed')]
        want_rung_lines = ['%s: trial pitch %.2f px: no tile placed' % (page3['path'], p) for p in order]
        # 2. places at the walk's third rung, second lattice; the map on a stand-in volume
        third = order[2]
        held0 = {0 * TPP + k: k for k in (0, 1, 2, 25, 300)}                         # page 0
        held0.update({1 * TPP + k: k for k in (0, 5, 48, 49, 839)})                  # page 1, read before
        held0.update({2 * TPP + k: k for k in (10, 11, 12)})                         # page 2
        ntiles = list(range(0, 120)) + [839, 838]                                    # placed on page 1
        cert = {TPP + k for k in (3, 4, 50, 51, 52, 838)}                            # certified on this scan
        r1 = S.run(page3['path'], place_at=third, ntiles=ntiles, cert=cert, held=held0, page=1, rot=1)
        lines1 = r1['printed'].splitlines()
        lat = lattice(3.02, 2.5)
        want_lat_line = ('%s: cell lattice found, pitch %.3f px, angle %.1f deg, turn %d, %d tiles placed, decoding'
                         % (page3['path'], 3.02, 2.5, 90, len(ntiles)))
        i0 = r1['printed'].index('\npage ')
        map_text = r1['printed'][i0:]
        ref = ref_map(r1['held'], 1, r1['placed'], TY, TX, TPP)
        cells = re.sub(r'[^#o.]', '', ''.join(ln for ln in map_text.splitlines() if not ln.startswith('page')))
        fm, pm = FINAL.search(r1['line']), PAGE.search(r1['line'])
        # 3. D16: placed, none of 16 certifies; the 16th certifies
        r2 = S.run(page3['path'], place_at=order[0], ntiles=list(range(40)), cert=set(), held={}, page=0, rot=0)
        r3 = S.run(page3['path'], place_at=order[0], ntiles=list(range(40)), cert={15}, held={}, page=0, rot=0)
        dec2 = sum(1 for x in r2['log'] if x[0] == 'decode')
        dec3 = sum(1 for x in r3['log'] if x[0] == 'decode')
        # 4. a blank page: no estimate, the walk from 3.0
        r4 = S.run(blank['path'])
        tried4 = [x[1] for x in r4['log'] if x[0] == 'lattice' and x[2] == 0]
        everything = [ln for r in (r0, r1, r2, r3, r4) for ln in r['printed'].splitlines()]
        both = [ln for ln in everything if 'tiles placed' in ln and ': page ' in ln]
        row = dict(
            form=label, estimate=est,
            walk_order_ok=tried == order, rungs_tried=len(tried), lattices_per_rung=sorted(set(per_rung.values())),
            estimate_line=lines0[0], rung_lines=len(rung_lines), rung_lines_exact=rung_lines == want_rung_lines,
            nothing_placed_return=r0['line'],
            stop_after_rungs=len(dict.fromkeys(x[1] for x in r1['log'] if x[0] == 'lattice')),
            lattice_line=next((ln for ln in lines1 if 'cell lattice found' in ln), None),
            lattice_line_exact=want_lat_line in lines1,
            map_equals_sketch=map_text == ref, map_lines=len(map_text.splitlines()),
            map_blocks=map_text.count('\npage '), map_states={c: cells.count(c) for c in '#o.'},
            map_header_lines=[ln for ln in map_text.splitlines() if ln.startswith('page')],
            final_line=r1['line'], final_parsed=fm.groups() if fm else None, page_turn=pm.groups() if pm else None,
            d16_none_certified=dict(decoded=dec2, line=r2['line']), d16_16th_certifies=dict(decoded=dec3, line=r3['line']),
            blank_line=r4['printed'].splitlines()[0], blank_walk_ok=tried4 == walk(m, None),
            lines_with_both=both, volume_complete_lines=[ln for ln in everything if 'volume complete' in ln])
        held_after = r1['held']
        want_states = {'#': len(held_after),
                       'o': sum(1 for t in r1['placed'] if TPP + t[0] * TX + t[1] not in held_after),
                       '.': 0}
        want_states['.'] = 3 * TPP - want_states['#'] - want_states['o']          # pages 0, 1 and 2 shown
        row['map_states_expected'] = want_states
        row['ok'] = (row['walk_order_ok'] and len(tried) == 29 and row['lattices_per_rung'] == [2]
                     and lines0[0] == '%s: pitch estimate %.2f px' % (page3['path'], est)
                     and row['rung_lines'] == 29 and row['rung_lines_exact']
                     and 'no tile address found' in r0['line'] and row['stop_after_rungs'] == 3
                     and row['lattice_line_exact'] and row['map_equals_sketch'] and row['map_blocks'] == 2
                     and row['map_states'] == want_states and row['final_parsed'] is not None
                     and row['page_turn'] == ('1', '90') and dec2 == 16 and dec3 == 40
                     and 'decoded 16, certified 0' in r2['line'] and 'decoded 40, certified 1' in r3['line']
                     and row['blank_line'] == '%s: no pitch estimate' % blank['path'] and row['blank_walk_ok']
                     and not both and not row['volume_complete_lines'])
        texts[label] = [r['printed'] + '\n' + str(r['line']) for r in (r0, r1, r2, r3, r4)]
        if label == 'copy':
            (OUT / 'map-smoke.txt').write_text(map_text)
        rec('e_read_scan_' + label, row)
    if 'min' in texts:
        rec('e_min_equals_copy', dict(runs=5, equal=[a == b for a, b in zip(texts['copy'], texts['min'])],
                                      ok=texts['copy'] == texts['min']))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    w0, t0 = time.perf_counter(), time.process_time()
    m = check_compile()
    mm = load(MIN, 'c_estimate_min') if MIN.exists() else None
    check_confined()
    check_synthetic(m, mm)
    imgs = pages()
    check_estimate(m, mm, imgs)
    check_robust(m, mm, imgs)
    check_walk_key(m)
    check_angle_form()
    check_read_scan(m, mm, imgs)
    ok = all(r.get('ok') for r in RESULTS.values())
    RESULTS['_'] = dict(all_ok=ok, wall_s=round(time.perf_counter() - w0, 1), cpu_s=round(time.process_time() - t0, 1),
                        copy=dict(bytes=len(COPY.read_bytes()), body_bytes=len(body(COPY.read_text()).encode()),
                                  sha256=hashlib.sha256(COPY.read_bytes()).hexdigest(),
                                  body_sha256=hashlib.sha256(body(COPY.read_text()).encode()).hexdigest()),
                        readable_sha256=hashlib.sha256(READABLE.read_bytes()).hexdigest(),
                        min=None if mm is None else dict(bytes=len(MIN.read_bytes()),
                                                         sha256=hashlib.sha256(MIN.read_bytes()).hexdigest()))
    (OUT / 'check.json').write_text(json.dumps(RESULTS, indent=1, default=str) + '\n')
    print('ALL OK' if ok else 'FAILURES', RESULTS['_'])
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
