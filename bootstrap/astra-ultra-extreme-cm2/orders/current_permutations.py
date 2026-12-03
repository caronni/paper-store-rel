"""Read-only permutation search on an explicit optimizer tree's current texts.

All permutations of the incumbent tuple use their own rebuilt primer. The
best --exact approximate fixed-point candidates plus the incumbent are priced
with the real line fixed point and adaptive decoder; print-key ties retain
the incumbent. Unlike permutations.py, this uses current, not initial, texts.
"""
import argparse, ast, hashlib, itertools, json, math, sys, time
from pathlib import Path
sys.dont_write_bytecode = True

from search import choose, git_value


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tree', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--start')
    ap.add_argument('--exact', type=int, default=20)
    a = ap.parse_args()
    if a.exact < 1:
        ap.error('--exact must be positive')
    tree = a.tree.resolve()
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    sys.path[:0] = [str(tree/'stage1'), str(tree/'typed'), str(tree)]
    import make_typed as M
    import evx, gen, objective
    t0 = time.time()
    start = tuple(map(int, a.start.split(','))) if a.start else tuple(M.T.FRONTIER[0])
    if len(set(start)) != len(start):
        ap.error('incumbent tuple must have distinct entries')
    if len(start) > 8:
        ap.error('bounded permutation driver supports at most eight orders')
    spec = M.load_spec('upper', str(tree/'stage1/frozen_upper.json'))
    reader = M.reader_text(str(tree/'r2reader/reader_lite_v1.py'))
    calls = [n for n in ast.walk(ast.parse(reader)) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Name) and n.func.id == 'd']
    assert len(calls) == 1 and len(calls[0].args) == 2, 'shared reader requires one two-argument d() call'
    bundle = (tree/'stage3/c.py').read_bytes()
    alpha = M.T.ALPHABETS['upper']
    inputs = [tree/'stage1/template.py', tree/'stage1/frozen_upper.json',
              tree/'r2reader/reader_lite_v1.py', tree/'stage3/c.py',
              tree/'typed/cm2_enc.py', tree/'typed/cm2x.c', Path(M.__file__),
              Path(evx.__file__), Path(gen.__file__), Path(objective.__file__)]
    paths = {(str(p.resolve().relative_to(tree)) if p.resolve().is_relative_to(tree)
              else str(p.resolve())): p.resolve() for p in inputs}
    before = {name: digest(p) for name, p in paths.items()}

    def bake(o):
        build = M.builder(spec, o)
        s0, s1 = build(1, 1, 'xxxx')[2]
        rr, s2 = M.with_slice(reader, s1-s0)
        return build, rr, s2

    def exact(o):
        build, rr, s2 = bake(o)
        try:
            p = M.pack(rr, build, alpha, o)
        except M.NoFixedPoint:
            return dict(orders=o, no_fixed_point=True)
        pr = M.primer_of(p['prog'])
        bp = (p['prog'][p['slice'][0]:p['slice'][1]]+rr).encode()
        d = M.defs(p['prog'])['d']
        assert d(p['x'], pr) == rr.encode()
        z = M.cm2_enc.encode(bundle, bp, o)
        assert d(int.from_bytes(z), bp) == bundle
        row = dict(orders=o, typed_total=M.cost(p), apy_chars=M.chars(p['prog']),
                   exact_bits=p['x'].bit_length(), glyphs=len(M.b32(p['x'], alpha)),
                   lines=p['C'], reader_bytes=len(rr.encode()), s2=s2,
                   r2_bytes=len(z), r2_bits=int.from_bytes(z).bit_length(),
                   r2_pages=gen.n_pages(len(z)), roundtrip=True,
                   apy_sha256=hashlib.sha256(pr).hexdigest(),
                   reader_sha256=hashlib.sha256(rr.encode()).hexdigest(),
                   bpy_sha256=hashlib.sha256(bp).hexdigest(),
                   r2_sha256=hashlib.sha256(z).hexdigest())
        try:
            _, row['r2_blocks'] = gen.gate_payload(z)
            row['gate'] = row['r2_pages'] <= M.R2_PAGES_BOUND
        except gen.PayloadRefused as error:
            row.update(gate=False, gate_reason=str(error))
        return row, p, rr, bp

    initial = exact(start)
    if not isinstance(initial, tuple):
        raise SystemExit(f'Incumbent {start} has no exact line fixed point.')
    initrow, initp, initrr, initbp = initial
    trip = M.cm2_enc.model(initrr.encode(), M.primer_of(initp['prog']), start)
    expected = sum(-math.log2((p1 if y else p0)/(p0+p1)) for y, p0, p1 in trip)
    assert abs(evx.Text(initrr.encode(), M.primer_of(initp['prog']), max(start)).bits(start)-expected) < 1e-7
    screen = []
    for o in itertools.permutations(start):
        build, rr, s2 = bake(o)
        raw = rr.encode()
        code = M.check(0, rr, alpha)
        lines = initp['C']
        seen = []
        for _ in range(4):
            prog, _, _ = build(len(raw), lines, code)
            bits = evx.Text(raw, M.primer_of(prog), max(o)).bits(o)
            seen.append((lines, bits, M.chars(prog)))
            nextlines = max(1, math.ceil((bits+2)/300))
            if nextlines == lines or any(c == nextlines for c, _, _ in seen):
                break
            lines = nextlines
        lines, bits, chars = min(seen, key=lambda q: q[1]/5*(1+4/60)+q[2])
        screen.append(dict(orders=o, smooth=chars+bits/5*(1+4/60),
                           ideal_bits=bits, apy_chars=chars, lines=lines, s2=s2))
    candidates = [tuple(r['orders']) for r in sorted(screen, key=lambda r: (r['smooth'], r['orders']))[:a.exact]]
    if start not in candidates:
        candidates.append(start)
    priced, objects = [], {start: initial}
    for o in candidates:
        result = objects.get(o) or exact(o)
        if isinstance(result, tuple):
            row = result[0]
            objects[o] = result
        else:
            row = result
        priced.append(row)
        print('exact permutation', row, flush=True)
    winner, proxy, choice = choose(priced, initrow, objective)
    changed = {name: dict(before=before[name], after=digest(p))
               for name, p in paths.items() if digest(p) != before[name]}
    record = dict(tree=str(tree), start=start, initial=initrow,
                  runtime=dict(command=[sys.executable, *sys.argv], python=sys.version,
                               git_head=git_value(tree, 'rev-parse', 'HEAD'),
                               git_tracked_status=git_value(tree, 'status', '--porcelain', '--untracked-files=no'),
                               driver_sha256=digest(Path(__file__)),
                               selection_helper_sha256=digest(Path(__file__).with_name('search.py'))),
                  scope=dict(permutations=len(screen), exact=a.exact,
                             actual_primer=True, approximate_fixedpoint_rounds=4,
                             installation=False, objective=objective.RULE),
                  sources=before, screen=screen, repriced=priced, winner=winner,
                  proxy_winner=proxy, choice=choice, input_changes=changed,
                  seconds=time.time()-t0)
    (out/'result.json').write_text(json.dumps(record, indent=2)+'\n')
    if changed:
        raise SystemExit('Inputs changed during search; result invalid, rerun after stabilization.')
    _, p, rr, bp = objects[tuple(winner['orders'])]
    (out/'a.py').write_text(p['prog']+'\n')
    (out/'b.py').write_bytes(bp)
    (out/'data.txt').write_text('\n'.join(p['dl'])+'\n')
    print('PERMUTATION WINNER', winner, 'seconds', round(time.time()-t0, 2), flush=True)


if __name__ == '__main__':
    main()
