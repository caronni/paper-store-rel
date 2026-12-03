"""Card 5.8, 2026-11-04: the scan-free checks of the ladder's harness copy,
lab/ladder/c_ladder.py (c_readable.py with the ruled change: the dpi out, the
ladder of trial pitches in the order of the coarse sweep at the page's
centre, the quick refusal N2 and D16).  Nothing of stage3/ is edited;
make_c.py and unit_c.py are imported as modules (neither writes at import).

  (a) compile  the copy behind the chain build's b.py[:S2] (as lab/dpi/runs.py
               load_ns), one namespace; the constants, the rungs, the
               signatures, and no dpi left in the code (names, arguments,
               attributes, strings other than docstrings) but ENGINE_DPI;
  (b) confine  the diff c_readable.py -> the copy (its header excluded), hunk
               by hunk with make_c.py's diff_hunks/spans/owner: every changed
               line in the module docstring, a comment or blank line, the two
               new constants, or Scan.__init__, Scan.find_lattice, Scan.track,
               the new Scan.sweep, Receiver.read_scan, main; with those
               dropped, the trees ast-identical; then the landing: make_c's
               revamp() (check g) run in this process, patched as proposed
               (REVAMP_CHANGED gains the Scan functions, REVAMP_NEW_MODULE the
               constants, gone_module_lines takes the names), on today's
               c_readable.py (must give its 21 hunks) and on the copy (gives
               REVAMP_HUNKS after landing), its records written here, not in
               build/stage3/;
  (c) synthetic main() of the copy (and of the hand-minified c_ladder.min.py
               when price_ladder.py has made it) driven with a stand-in
               Receiver whose read_scan takes the file only, as unit_c.py's
               'synthetic' does: d.py and d.ata byte-exact, the close and
               instruction lines, the new prompt, the second scan never read;
  (d) ranker   a synthetic page (numpy: random cells at a known pitch and
               angle, area-sampled, a PGM of a few hundred pixels): every
               rung scored by the sweep as read_scan's key does, the time, the
               rank of the rung nearest the pitch; the lock at the top rung;
               then read_scan itself with its lattice search, placement and
               decoding stubbed (the sweeps cached): it tries the rungs in the
               score order, N2 tries two lattices a rung, the ladder stops at
               the first rung that places, D16 stops a page at 16 tried and
               none certified but not when one of the 16 certifies; the
               minified form's sweep equals the copy's on two rungs.

    cd WORKTREE && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/ladder/check_ladder.py

Writes build/stage3-revamp/ladder/check.json (and synthetic/, g/, the PGM).
One process; about 40 s, nearly all of it the 29 sweeps of (d).
"""
import ast
import contextlib
import hashlib
import inspect
import io
import json
import os
import shutil
import sys
import time
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STAGE3 = HERE.parent.parent
BOOT = STAGE3.parent
OUT = BOOT / 'build' / 'stage3-revamp' / 'ladder'
CHAIN = BOOT / 'build' / 'sheets' / 'stage1' / 'upper'
COPY = HERE / 'c_ladder.py'
READABLE = STAGE3 / 'c_readable.py'
MIN = OUT / 'c_ladder.min.py'
sys.path.insert(0, str(STAGE3))
import make_c as M  # noqa: E402
import unit_c as U  # noqa: E402

CHANGED = {'Scan.__init__', 'Scan.find_lattice', 'Scan.track', 'Scan.sweep', 'Receiver.read_scan', 'main'}
NEW_MODULE = ('LADDER_P0', 'LADDER_K')
RESULTS = {}


def rec(key, row):
    RESULTS[key] = row
    print(key, json.dumps(row), flush=True)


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
    m = load(COPY, 'c_ladder')
    rungs = [m.LADDER_P0 * 1.08 ** k for k in range(m.LADDER_K)]
    sig = {f: list(inspect.signature(getattr(c, f.split('.')[1])).parameters)
           for f, c in (('Scan.__init__', m.Scan), ('Receiver.read_scan', m.Receiver), ('Scan.sweep', m.Scan),
                        ('Scan.track', m.Scan), ('Scan.find_lattice', m.Scan))}
    tree = ast.parse(body(COPY.read_text()))
    docs = {id(n.body[0].value) for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body
            and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    dpi = []
    for n in ast.walk(tree):
        s = (n.id if isinstance(n, ast.Name) else n.arg if isinstance(n, ast.arg) else
             n.attr if isinstance(n, ast.Attribute) else
             n.value if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs else '')
        if 'dpi' in s.lower() and s != 'ENGINE_DPI':
            dpi.append((n.lineno, s[:60]))
    row = dict(compiled=True, LADDER_P0=m.LADDER_P0, LADDER_K=m.LADDER_K, rungs=len(rungs),
               first=round(rungs[0], 4), last=round(rungs[-1], 4), ratio=1.08,
               dpi_c3=[round(600 * p / 3) for p in (rungs[0], rungs[-1])], signatures=sig, dpi_in_code=dpi)
    row['ok'] = (m.LADDER_P0 == 1.4 and m.LADDER_K == 29 and not dpi and sig['Scan.__init__'] == ['self', 'name']
                 and sig['Receiver.read_scan'] == ['self', 'name'] and sig['Scan.sweep'] == ['self', 'cy', 'cx', 'p'])
    rec('a_compile', row)
    return m


# ------------------------------------------------------------------ (b)
def module_lines(tree, names):
    out = set()
    for st in tree.body:
        if not isinstance(st, (ast.FunctionDef, ast.ClassDef)) and any(
                isinstance(x, ast.Name) and x.id in names for x in ast.walk(st)):
            out |= set(range(st.lineno, st.end_lineno + 1))
    return out


def check_confined():
    a, b = READABLE.read_text(), body(COPY.read_text())
    diff, hunks = M.diff_hunks(a, b, 'bootstrap/stage3/c_readable.py', 'bootstrap/stage3/lab/ladder/c_ladder.py')
    (HERE / 'c_ladder.diff').write_text(''.join(diff))
    ta, tb = ast.parse(a), ast.parse(b)
    da, db = M.module_doc_lines(ta), M.module_doc_lines(tb)
    sa, sb = M.spans(ta), M.spans(tb)
    new_lines = module_lines(tb, NEW_MODULE)
    la, lb = a.splitlines(), b.splitlines()

    def where(side, line):
        t = (la if side == 'old' else lb)[line - 1].strip()
        if not t or t.startswith('#'):
            return 'comment'
        d = da if side == 'old' else db
        if d[0] <= line <= d[1]:
            return 'docstring'
        if side == 'new' and line in new_lines:
            return 'module: ' + '/'.join(NEW_MODULE)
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
    tb.body = [st for st in tb.body if not (st.lineno in new_lines and st.end_lineno in new_lines)]
    gone = M.drop_functions(ta, CHANGED), M.drop_functions(tb, CHANGED)
    identical = ast.dump(ta) == ast.dump(tb)
    code = [r for r in rows if set(r['where']) - {'docstring', 'comment'}]
    rec('b_confined', dict(hunks=len(hunks), code_hunks=len(code), docstring_or_comment_hunks=len(hunks) - len(code),
                           lines_minus=sum(r['minus'] for r in rows), lines_plus=sum(r['plus'] for r in rows),
                           hunks_by_place=by, functions_dropped=dict(readable=gone[0], copy=gone[1]),
                           ast_identical_otherwise=identical, per_hunk=rows, ok=identical))
    landing()


# The proposed make_c.py change, as exact substitutions on its source (each once).
GML = [('def gone_module_lines(tree):', 'def gone_module_lines(tree, names=REVAMP_GONE_MODULE):'),
       ('x.id in REVAMP_GONE_MODULE for x in ast.walk(st)', 'x.id in names for x in ast.walk(st)')]
REV = [('    gone_lines, gone_n = gone_module_lines(ta)\n',
        '    gone_lines, gone_n = gone_module_lines(ta)\n'
        '    new_lines, _ = gone_module_lines(tb, REVAMP_NEW_MODULE)\n'),
       ('            return "module: " + "/".join(REVAMP_GONE_MODULE)\n',
        '            return "module: " + "/".join(REVAMP_GONE_MODULE)\n'
        '        if side == "new" and line in new_lines:\n'
        '            return "module: " + "/".join(REVAMP_NEW_MODULE)\n'),
       ('    ta.body = [st for st in ta.body if not (st.lineno in gone_lines and st.end_lineno in gone_lines)]\n',
        '    ta.body = [st for st in ta.body if not (st.lineno in gone_lines and st.end_lineno in gone_lines)]\n'
        '    tb.body = [st for st in tb.body if not (st.lineno in new_lines and st.end_lineno in new_lines)]\n')]


def patched(fn, subs):
    src = inspect.getsource(fn)
    for a, b in subs:
        assert src.count(a) == 1, (fn.__name__, a)
        src = src.replace(a, b)
    exec(compile(src, M.__file__ + ':patched', 'exec'), M.__dict__)


def landing():
    """make_c's (g) as it would run after landing, in this process, records under OUT/g."""
    anchor = M.ANCHOR.read_text()
    assert M.sha(anchor) == M.ANCHOR_SHA
    saved = {k: getattr(M, k) for k in ('SOURCE', 'BUILD', 'REVAMP_CHANGED', 'REVAMP_HUNKS', 'gone_module_lines',
                                        'revamp')}
    g = OUT / 'g'
    g.mkdir(parents=True, exist_ok=True)
    stripped = g / 'c_ladder.body.py'
    stripped.write_text(body(COPY.read_text()))
    rows = {}
    try:
        patched(M.gone_module_lines, GML)
        patched(M.revamp, REV)
        M.REVAMP_NEW_MODULE = NEW_MODULE
        M.REVAMP_CHANGED = set(saved['REVAMP_CHANGED']) | CHANGED
        for tag, src in (('today', READABLE), ('copy', stripped)):
            M.SOURCE, M.BUILD = src, g / tag
            M.BUILD.mkdir(exist_ok=True)
            M.REVAMP_HUNKS = saved['REVAMP_HUNKS'] if tag == 'today' else None
            n0 = len(M.LOG)
            M.revamp(anchor)
            r = json.loads((M.BUILD / 'provenance-revamp.json').read_text())
            rows[tag] = dict(source=str(src.relative_to(BOOT)), hunks=len(r['hunks']), hunks_by_place=r['hunks_by_place'],
                             log=M.LOG[n0:])
    finally:
        for k, v in saved.items():
            setattr(M, k, v)
    rec('b_landing', dict(revamp_changed_add=sorted(CHANGED - saved['REVAMP_CHANGED']),
                          revamp_new_module=list(NEW_MODULE), revamp_hunks_today=rows['today']['hunks'],
                          revamp_hunks_after=rows['copy']['hunks'], runs=rows,
                          make_c_subs=dict(gone_module_lines=GML, revamp=REV),
                          ok=rows['today']['hunks'] == saved['REVAMP_HUNKS']))


# ------------------------------------------------------------------ (c)
def drive(mod, rx, mainname, payload, work, A):
    """unit_c.drive with a read_scan of the file only."""
    g = lambda n: A.get(n, n)  # noqa: E731
    v = type('V', (), {})()
    for k, val in (('scans', ['fake']), ('payload', payload)):
        setattr(v, g(k), val)
    calls = []

    def init(self):
        setattr(self, g('vol'), None)

    def read_scan(self, name):
        calls.append(name)
        setattr(self, g('vol'), v)
        return 'fake scan read'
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


def check_synthetic(m):
    pay = U.synthetic_payload()
    forms = [('c_ladder.py', COPY, m, {})]
    if MIN.exists():
        amap = json.loads((BOOT / 'build' / 'stage3' / 'make_c.json').read_text())['m3']['map']
        forms.append(('c_ladder.min.py', MIN, load(MIN, 'c_ladder_min'), amap))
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
                   prompt=text.startswith('scan (PGM file; empty line ends): '), scans_read=calls, messages=lines[:4])
        row['ok'] = (row['d_py_ok'] and row['d_ata_ok'] and files == ['d.ata', 'd.py'] and row['close_line']
                     and row['instruction'] and row['prompt'] and calls == ['fake'])
        rec('c_synthetic_' + label, row)


# ------------------------------------------------------------------ (d)
PITCH, ANGLE, SIZE = 4.5, 3.0, 256


def synthetic_page():
    """Random cells of PITCH pixels turned by ANGLE degrees, each pixel the mean of 4 x 4 samples."""
    rng = np.random.default_rng(20261104)
    cells = rng.integers(0, 2, (200, 200))
    sub = 4
    y, x = np.mgrid[0:SIZE * sub, 0:SIZE * sub]
    y, x = (y + 0.5) / sub - SIZE / 2, (x + 0.5) / sub - SIZE / 2
    c, s = np.cos(np.radians(ANGLE)), np.sin(np.radians(ANGLE))
    i = np.floor((c * y + s * x) / PITCH).astype(int) + 100
    j = np.floor((-s * y + c * x) / PITCH).astype(int) + 100
    ink = cells[i, j].reshape(SIZE, sub, SIZE, sub).mean(axis=(1, 3))
    img = (225 - 190 * ink + rng.normal(0, 6, ink.shape)).clip(0, 255).astype(np.uint8)
    path = OUT / 'ranker-smoke.pgm'
    path.write_bytes(b'P5\n# card 5.8 ladder smoke page\n%d %d\n255\n' % (SIZE, SIZE) + img.tobytes())
    return path


def check_ranker(m):
    path = synthetic_page()
    rungs = [m.LADDER_P0 * 1.08 ** k for k in range(m.LADDER_K)]
    sc = m.Scan(str(path))
    cache, real = {}, m.Scan.sweep
    scores, secs = [], []
    t0 = time.process_time()
    for p in rungs:                                   # read_scan's key, spelled out
        t = time.process_time()
        r = cache[(sc.H / 2, sc.W / 2, p)] = real(sc, sc.H / 2, sc.W / 2, p)
        secs.append(round(time.process_time() - t, 3))
        scores.append((r or [[0] * 4])[0][3])
    total = time.process_time() - t0
    order = sorted(range(len(rungs)), key=lambda k: scores[k], reverse=True)
    near = min(range(len(rungs)), key=lambda k: abs(np.log(rungs[k] / PITCH)))
    rank = order.index(near) + 1
    t = time.process_time()
    sc.pitch = rungs[order[0]]
    lat = sc.track(sc.H / 2, sc.W / 2, sc.pitch)
    lock = None if lat is None else dict(
        pitch=round(float(np.hypot(lat[2], lat[3]) + np.hypot(lat[4], lat[5])) / 2, 4),
        angle=round(float(np.degrees(np.arctan2(lat[4], lat[5]))), 3), s=round(time.process_time() - t, 2))
    rec('d_ranker', dict(image=str(path.relative_to(BOOT)), size=SIZE, pitch=PITCH, angle=ANGLE,
                         nearest_rung=near, nearest_pitch=round(rungs[near], 4), rank_of_nearest=rank,
                         top=order[0], top_pitch=round(rungs[order[0]], 4), top3=order[:3],
                         scores=[round(s, 4) for s in scores], score_nearest_over_top=round(scores[near] / scores[order[0]], 4),
                         sweep_cpu_s=secs, sweep_cpu_s_total=round(total, 2), under_one_second=total < 1,
                         lock_at_top_rung=lock, ok=rank <= 2))

    # read_scan itself, its search, placement and decoding stubbed; the sweeps from the cache
    def sweep(self, cy, cx, p):
        self.aperture(p)
        return cache[(cy, cx, p)]
    log = []

    def find_lattice(self):
        for n in range(3):
            log.append(('lattice', round(self.pitch, 4), n))
            yield ('lat', n)

    def run(place_at=None, ntiles=0, cert=()):
        log.clear()
        rx = m.Receiver()

        def place_page(sc_, lat):
            log.append(('place', round(sc_.pitch, 4), lat[1]))
            if place_at is not None and abs(sc_.pitch - rungs[place_at]) < 1e-9 and lat[1] == 1:
                sc_.rot, rx.page = 0, 0
                return {(k // m.TILES_X, k % m.TILES_X): (0, 0) for k in range(ntiles)}
            return None

        def decode_tile(sc_, lat, tile, dd, counter):
            log.append(('decode', counter))
            return (counter & 1, 0) if counter in cert else None
        rx.place_page, rx.decode_tile = place_page, decode_tile
        with contextlib.redirect_stdout(io.StringIO()) as o:
            line = rx.read_scan(str(path))
        return line, list(log), o.getvalue()
    saved = m.Scan.sweep, m.Scan.find_lattice
    m.Scan.sweep, m.Scan.find_lattice = sweep, find_lattice
    try:
        line0, log0, _ = run()                           # nothing places: every rung, two lattices each
        tried = [p for kind, p, *_ in log0 if kind == 'lattice' and _[0] == 0]
        per_rung = {p: sum(1 for x in log0 if x[0] == 'place' and x[1] == p) for p in tried}
        want = [round(rungs[k], 4) for k in order]
        third = order[2]                                 # places on the third rung tried, at its second lattice
        line1, log1, out1 = run(place_at=third, ntiles=20)
        rungs1 = list(dict.fromkeys(x[1] for x in log1 if x[0] == 'lattice'))
        dec1 = sum(1 for x in log1 if x[0] == 'decode')
        line2, log2, _ = run(place_at=third, ntiles=20, cert={15})   # the 16th tile tried certifies
        dec2 = sum(1 for x in log2 if x[0] == 'decode')
    finally:
        m.Scan.sweep, m.Scan.find_lattice = saved
    row = dict(order_is_score_order=tried == want, rungs_tried=len(tried),
               places_per_rung=sorted(set(per_rung.values())), no_lattice_line=None,
               nothing_placed_line=line0, stop_rungs=len(rungs1), stop_at_score_rank=3,
               d16_none_certified=dict(decoded=dec1, line=line1, progress=out1.strip()),
               d16_16th_certifies=dict(decoded=dec2, line=line2))
    # no lattice at any rung
    m.Scan.sweep, m.Scan.find_lattice = sweep, lambda self: iter(())
    try:
        row['no_lattice_line'] = m.Receiver().read_scan(str(path))
    finally:
        m.Scan.sweep, m.Scan.find_lattice = saved
    row['ok'] = (row['order_is_score_order'] and len(tried) == len(rungs) and row['places_per_rung'] == [2]
                 and row['stop_rungs'] == 3 and dec1 == 16 and dec2 == 20
                 and row['no_lattice_line'].endswith('no cell lattice found (one page, whole?)')
                 and 'no tile address found' in line0 and 'decoded 16, certified 0' in line1
                 and 'decoded 20, certified 1' in line2)
    rec('d_read_scan_logic', row)
    if MIN.exists():                                     # the minified sweep (u) against the copy's
        mm = load(MIN, 'c_ladder_min')
        g = mm.Ab(str(path))
        same = []
        for k in (near, 0):
            a, b = cache[(sc.H / 2, sc.W / 2, rungs[k])], g.u(g.H / 2, g.W / 2, rungs[k])
            same.append(a == b)
        rec('d_min_sweep', dict(rungs=[near, 0], equal=same, ok=all(same)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    t = time.time()
    m = check_compile()
    check_confined()
    check_synthetic(m)
    check_ranker(m)
    ok = all(r.get('ok') for r in RESULTS.values())
    RESULTS['_'] = dict(all_ok=ok, wall_s=round(time.time() - t, 1), cpu_s=round(time.process_time(), 1),
                        copy=dict(bytes=len(COPY.read_bytes()), body_bytes=len(body(COPY.read_text()).encode()),
                                  sha256=hashlib.sha256(COPY.read_bytes()).hexdigest()),
                        readable_sha256=hashlib.sha256(READABLE.read_bytes()).hexdigest())
    (OUT / 'check.json').write_text(json.dumps(RESULTS, indent=1) + '\n')
    print('ALL OK' if ok else 'FAILURES', RESULTS['_'])
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
