"""probe.py SCAN PITCH LABEL: what c.py's lock and first-tile search see on
one scan at one trial pitch (2026-11-08; the lab copy of the scratchpad
probe, paths relative to the worktree, c_readable.py loaded without the
chain's prefix).  Run: `env/bin/python bootstrap/stage3/lab/first_tile/probe.py
SCAN.pgm 2.709 vec`.  Loads bootstrap/stage3/c_readable.py (the
source of record of the minified c.py), main() left out, and then, step by step with every number printed:

  1. Scan.track at the nine seed points read_scan uses (verbose copy: the
     coarse sweep's best contrast, the ring walk's points, the fit's pitch,
     angle and squareness, and why a candidate is refused);
  2. for the first lattice found, the hard-read 192 x 192 block at each of
     place_page's nine offsets, as first_tile reads it, and then an ORACLE:
     the site reads of every candidate position and rotation against the
     printed address word of every tile of pages 0 and 1 (numpy), so the
     best match is known whether or not it passes first_tile's exact pads,
     exact 18 counter bits and <= 13 errors;
  3. from the oracle's best tile: c.py's own place() on that tile (the
     mismatch count at the best residual, gate 20), then place_page's
     breadth-first walk with place_tile over the page, and decode_tile on the
     first 16 placed tiles, as read_scan would.
"""
import sys
import time
import types
from pathlib import Path

import numpy as np

ROOT = str(Path(__file__).resolve().parents[4])          # the worktree root
C_READABLE = ROOT + '/bootstrap/stage3/c_readable.py'


def load_ns():
    """c_readable.py's namespace: the module run without its trailing main()
    (the interactive loop, the one place the inherited d() is used)."""
    src = open(C_READABLE, 'rb').read()
    src = src[:src.rindex(b'\nmain()')] + b'\n'
    m = types.ModuleType('c_probe')
    m.__file__ = C_READABLE
    exec(compile(src, C_READABLE, 'exec'), m.__dict__)
    return m


def track_verbose(ns, sc, z, p, tag):
    """Scan.track, line for line, with its intermediate numbers printed."""
    sc.aperture(p)
    best = ()
    for t in range(-20, 21):
        si = p * 1j ** (-t / 180)
        lat = (z, si, 1j * si)
        r = sc.phase(lat, 0, 0)
        if r and (not best or r[0] > best[0][0]):
            best = (r, lat, t)
    if not best:
        print(f'  {tag}: sweep: phase() None at every angle (too little on the image)')
        return None
    (v, di, dj, ratio), (o, si, sj), t = best
    print(f'  {tag}: sweep best at {t / 2:+.1f} deg: variance {v:.0f}, phase ({di:+.2f}, {dj:+.2f}) cell, best/worst {ratio:.2f}'
          + ('' if ratio > 1.2 else '  -> REFUSED (ratio <= 1.2)'))
    if ratio <= 1.2:
        return None
    o = o + di * si + dj * sj
    pts = [(0, 0, o)]
    lat = (o, si, sj)
    D, misses = 4, 0
    rings = []
    while D < 4000 and misses < 2:
        n = len(pts)
        for ui, uj in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            for side in (0, 0.25, -0.25, 0.5, -0.5):
                i, j = round(D * (ui - uj * side)), round(D * (uj + ui * side))
                r = sc.phase(lat, i, j)
                if r and r[3] > 1.2 and abs(r[1]) < 0.35 and abs(r[2]) < 0.35:
                    pts += [(i, j, o + (i + r[1]) * si + (j + r[2]) * sj)]
                    break
        rings.append((D, len(pts) - n))
        misses = misses + 1 if len(pts) == n else 0
        o, si, sj = lat = ns.fit_lattice(pts, lat)
        D *= 2
    kept = [q for q in pts for e in [o + q[0] * si + q[1] * sj - q[2]]
            if e.real ** 2 + e.imag ** 2 < (0.3 * p) ** 2]
    o, si, sj = lat = ns.fit_lattice(kept, lat)
    la, lb = abs(si), abs(sj)
    sq = abs((si * sj.conjugate()).real) / (la * lb)
    ok = (len(kept) >= 12 and abs(la / p - 1) < 0.06 and abs(lb / p - 1) < 0.06 and sq < 0.035)
    print(f'  {tag}: rings (radius, points) {rings}; {len(pts)} points, {len(kept)} within 0.3 cell; '
          f'fit |si| {la:.4f} |sj| {lb:.4f} px ({la / p - 1:+.2%}, {lb / p - 1:+.2%} of trial), '
          f'angle {sj.real / lb * 57.3:+.2f} deg, cos(si,sj) {sq:.4f} -> {"LATTICE" if ok else "refused"}')
    if ok:
        sc.aperture((la + lb) / 2)
        return lat
    return None


def oracle_block(ns, sc, lat, ci, cj):
    """first_tile's hard read of the 192 x 192 block at (ci, cj), then every
    (rotation, R, C) against every tile word of pages 0 and 1."""
    N, T = 192, ns.TILE
    vals = [[sc.at(lat, ci + i, cj + j) for j in range(N)] for i in range(N)]
    seen = sorted(v for row in vals for v in row if v is not None)
    if len(seen) < N * N // 2:
        return None, f'block ({ci},{cj}): {len(seen)} of {N * N} cells on the image -> first_tile gives up'
    thr = (seen[len(seen) // 10] + seen[len(seen) * 9 // 10]) / 2
    g = np.array([[2 if v is None else int(v < thr) for v in row] for row in vals], dtype=np.int8)
    ink = (g == 1).mean()
    words = np.array([ns.printed_word(c) for c in range(2 * ns.TILES_PER_PAGE)], dtype=np.float32)  # 1680 x 100
    best = None
    pad_exact = 0
    per_tile = {}
    for k in range(4):
        (m00, m01), (m10, m11), (t0, t1) = ns.ROT[k]
        off = [(t0 + m00 * u + m01 * v, t1 + m10 * u + m11 * v) for u, v in ns.SITES]
        G = np.stack([g[y:y + 128, x:x + 128] for y, x in off], axis=-1).reshape(-1, 100)   # 16384 x 100
        pads = np.array([ns.WORD_SCRAMBLE[i] for i in range(95, 100)])
        pad_exact += int((G[:, 95:] == pads).all(1).sum())
        A = (G == 1).astype(np.float32)
        B = (G == 0).astype(np.float32)
        none = (G == 2).sum(1).astype(np.float32)
        E = A @ (1 - words).T + B @ words.T + none[:, None]              # 16384 x 1680 errors
        flat = int(E.argmin())
        pos, counter = divmod(flat, E.shape[1])
        err = int(E[pos, counter])
        if best is None or err < best[0]:
            best = (err, k, pos // 128, pos % 128, counter)
        # the best position of every tile word in this block
        emin = E.min(0)
        for c in np.where(emin < 30)[0]:
            if c not in per_tile or emin[c] < per_tile[c][0]:
                pos = int(E[:, c].argmin())
                per_tile[int(c)] = (int(emin[c]), k, pos // 128, pos % 128)
    err, k, R, C, counter = best
    # the 23 bits first_tile needs exact: pads 95..99 and counter bits 77..94
    (m00, m01), (m10, m11), (t0, t1) = ns.ROT[k]
    off = [(t0 + m00 * u + m01 * v, t1 + m10 * u + m11 * v) for u, v in ns.SITES]
    w = ns.printed_word(counter)
    reads = [int(g[R + y, C + x]) for y, x in off]
    exact_err = sum(reads[i] != w[i] for i in range(77, 100))
    line = (f'block ({ci:+d},{cj:+d}): thr {thr:.0f}, ink {ink:.2f}; pad-exact candidates {pad_exact} of 65536; '
            f'ORACLE best: {err} of 100 wrong at rot {k} R {R} C {C} -> page {counter // ns.TILES_PER_PAGE} '
            f'tile {divmod(counter % ns.TILES_PER_PAGE, ns.TILES_X)}; of the 23 bits first_tile needs exact, {exact_err} wrong'
            + (f'  [first_tile would take it]' if err <= ns.WORD_T and exact_err == 0 else '  [first_tile cannot]'))
    tiles = sorted(per_tile.items(), key=lambda kv: kv[1][0])[:12]
    line += '\n      tiles seen (err, rot, R, C): ' + ', '.join(
        f'p{c // ns.TILES_PER_PAGE}{divmod(c % ns.TILES_PER_PAGE, ns.TILES_X)}:{e}' for c, (e, k, R, C) in tiles)
    return best, line


def place_verbose(ns, sc, lat, tile, word):
    """Scan.place, with the mismatch count at each net printed."""
    out = []
    for span, stp in ((2, 0.25), (5, 0.5)):
        best = sc.score(lat, tile, word, [(a * stp, b * stp) for a in range(-span, span + 1)
                                           for b in range(-span, span + 1)])
        if best is None:
            out.append(f'net {stp}: off the image')
            return None, out
        for h in (stp / 2, stp / 4):
            c = best[1]
            best = sc.score(lat, tile, word, ((c[0] - h, c[1]), (c[0] + h, c[1]),
                                              (c[0], c[1] - h), (c[0], c[1] + h)), best)
        dd, reads = best[1:]
        ink = [m for m, w in zip(reads, word) if w]
        paper = [m for m, w in zip(reads, word) if not w]
        thr = (sum(ink) / len(ink) + sum(paper) / len(paper)) / 2
        mis = sum((m < thr) != w for m, w in zip(reads, word))
        sep = (sum(paper) / len(paper) - sum(ink) / len(ink))
        out.append(f'net {stp}: residual ({dd[0]:+.3f}, {dd[1]:+.3f}) cell, {mis} of 100 sites wrong (gate {ns.GATE_MISMATCH}), paper-ink {sep:.0f}')
        if mis <= ns.GATE_MISMATCH:
            return dd, out
    return None, out


def main():
    path, pitch, label = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    t0 = time.time()
    ns = load_ns()
    sc = ns.Scan(path)
    print(f'[{label}] {path}: {sc.W} x {sc.H}, trial pitch {pitch} px')
    est = sc.estimate()
    print(f'[{label}] edge estimate: {est}')
    print(f'[{label}] 1. the lock at the nine seeds')
    lats = []
    for fy, fx in ((0.5, 0.5), (0.35, 0.5), (0.65, 0.5), (0.5, 0.3), (0.5, 0.7), (0.3, 0.3), (0.7, 0.7), (0.3, 0.7), (0.7, 0.3)):
        z = sc.H * fy + 1j * sc.W * fx
        lat = track_verbose(ns, sc, z, pitch, f'seed ({fy},{fx}) px ({z.real:.0f},{z.imag:.0f})')
        if lat:
            lats.append(((fy, fx), lat))
    print(f'[{label}] {len(lats)} lattices of 9 seeds, {time.time() - t0:.0f} s')
    if not lats:
        return
    for which, ((fy, fx), lat) in enumerate(lats[:2]):       # read_scan tries the first two
        o, si, sj = lat
        sc.aperture((abs(si) + abs(sj)) / 2)
        print(f'[{label}] 2. first_tile blocks on lattice {which} (seed ({fy},{fx})): origin ({o.real:.1f},{o.imag:.1f}), '
              f'|si| {abs(si):.4f} |sj| {abs(sj):.4f}, aperture {sc.ap} px step {sc.step}')
        found = None
        for ci, cj in ((-96, -96), (-300, -96), (108, -96), (-96, -300), (-96, 108),
                       (-500, -96), (308, -96), (-96, -500), (-96, 308)):
            best, line = oracle_block(ns, sc, lat, ci, cj)
            print('   ' + line, flush=True)
            if best and (found is None or best[0] < found[0][0]):
                found = (best, ci, cj)
            hit = sc.first_tile(lat, ci, cj)
            print(f'      first_tile itself: {hit}', flush=True)
        if not found:
            continue
        (err, k, R, C, counter), ci, cj = found
        print(f'[{label}] 3. from the oracle\'s best tile (err {err}, block ({ci},{cj}), rot {k}, R {R}, C {C}, counter {counter}):')
        sc.rot, sc.anchor = k, [ci + R, cj + C]
        rx = ns.Receiver()
        rx.page, local = divmod(counter, ns.TILES_PER_PAGE)
        sc.t0 = divmod(local, ns.TILES_X)
        word = ns.printed_word(counter)
        dd, lines = place_verbose(ns, sc, lat, sc.t0, word)
        for l in lines:
            print('   place() on that tile: ' + l)
        t1 = time.time()
        placed, failed, queue = {}, [], [sc.t0]
        for tile in queue:
            if not rx.place_tile(sc, lat, tile, placed):
                failed += [tile]
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                t = (tile[0] + dy, tile[1] + dx)
                if 0 <= t[0] < ns.TILES_Y and 0 <= t[1] < ns.TILES_X and t not in queue:
                    queue += [t]
        for tile in failed:
            rx.place_tile(sc, lat, tile, placed)
        print(f'   place_page walk: {len(placed)} of {ns.TILES_PER_PAGE} tiles placed in {time.time() - t1:.0f} s')
        for y in range(ns.TILES_Y):
            print('      ' + ''.join('o' if (y, x) in placed else '.' for x in range(ns.TILES_X)))
        t2 = time.time()
        tried = certified = 0
        for tile, d in placed.items():
            if tried == 16:
                break
            tried += 1
            c = rx.page * ns.TILES_PER_PAGE + tile[0] * ns.TILES_X + tile[1]
            r = rx.decode_tile(sc, tile, d, c, placed, lat)
            certified += bool(r)
        print(f'   decode_tile on the first {tried} placed: {certified} certified, {time.time() - t2:.0f} s')
        break
    print(f'[{label}] done, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
