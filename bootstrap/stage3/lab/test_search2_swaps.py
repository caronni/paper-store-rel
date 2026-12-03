"""test_search2_swaps.py -- search2.Searcher's swap moves (run(swaps=True)), fast.

1. ev.Handle works (cm2h.c built on demand) and its checkpoint is consistent with full bits.
2. From a searched assignment, exchanging the letters of two bindings of one scope (with
   candidates restricted to the letters that scope holds, so every single rename is refused
   as Unsound) is not undone by swaps=False and is undone by swaps=True, full and window mode.
3. run(swaps=False) is byte-identical (text, score, log) to the algorithm before swaps,
   kept below as orig_run.

Run: env/bin/python -m pytest -p no:xdist bootstrap/stage3/lab/test_search2_swaps.py"""
from __future__ import annotations
import itertools, keyword, math, re, sys, time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ev  # noqa: E402
import names2 as nm  # noqa: E402
import search2 as S  # noqa: E402

MAXB = 20000
WORKERS = 2
ORDERS = (0, 1, 2, 3, 4, 6)   # ev's default until 2026-11-08 (card 15), passed explicitly since
PROG = '''def checksum(data, seed):
    total = seed
    for index in range(len(data)):
        total = (total * 31 + data[index]) % 65521
    return total


def split_rows(text, width):
    rows = []
    start = 0
    while start < len(text):
        rows.append(text[start:start + width])
        start += width
    return rows


def histogram(values, buckets):
    counts = [0] * buckets
    for value in values:
        slot = value % buckets
        counts[slot] += 1
    return counts


def merge(left, right):
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    return out + left[i:] + right[j:]


def main(text):
    rows = split_rows(text, 16)
    sums = [checksum(row.encode(), 7) for row in rows]
    print(histogram(sums, 8), merge(sorted(sums), sorted(sums[::2])))
'''
PRIMER = '''def f(a, b):
    n = a
    for i in range(len(b)):
        n = (n * 7 + b[i]) % 251
    return n
def g(s, w):
    r = []
    k = 0
    while k < len(s):
        r.append(s[k:k + w])
        k += w
    return r
'''
POOL = list('abijknrsw')
WINDOWS = (None, 120)


def only(b: tuple) -> bool:
    return b[0] != 0


def searcher(window: int | None, log=lambda m: None) -> S.Searcher:
    return S.Searcher(PRIMER, MAXB, workers=WORKERS, window=window, log=log, orders=ORDERS)


# ---- the algorithm before swaps (search2.py as of 7ff6b74d), verbatim but for `se` ----
def orig_subst(b: bytes, spans: list[tuple[int, int]], new: bytes) -> bytes:
    parts, last = [], 0
    for s, e in sorted(spans):
        parts.append(b[last:s]); parts.append(new); last = e
    parts.append(b[last:])
    return b''.join(parts)


def orig_run(s: S.Searcher, src: str, pool, sweeps=3, extra=(), only=None, cand_fn=None):
    cur = src; best = s.full(cur.encode()); start = best
    s.log(f'start {best:.1f} bits')
    for sw in range(sweeps):
        changed, t0 = 0, time.time()
        tab = nm.table(cur)
        order = sorted(tab, key=lambda b: -tab[b])
        if only: order = [b for b in order if only(b)]
        pending = list(order)
        while pending:
            b = pending.pop(0)
            spans = S.occ_spans(cur)
            if b not in spans: continue
            sp = spans[b]
            cands = cand_fn(b) if cand_fn else [n for n in list(pool) + list(extra)]
            cands = [n for n in dict.fromkeys(cands) if n != b[1] and not keyword.iskeyword(n)]
            base = cur.encode()
            if s.window is None:
                def sc(n):
                    return s.full(orig_subst(base, sp, n.encode()))
                res = list(s.ex.map(lambda n: (sc(n), n), cands))
                ref = best
            else:
                a = min(x for x, _ in sp); z = max(y for _, y in sp)
                W = s.window
                chunks = [cands[i::s.workers] for i in range(s.workers)]
                def work(ch):
                    h = s.H(); h.prefix(s.primer + base[:a])
                    r = [(h.trybits(base[a:z + W]), None)]
                    for n in ch:
                        t = orig_subst(base, sp, n.encode())
                        dz = len(t) - len(base)
                        r.append((h.trybits(t[a:z + dz + W]), n))
                    return r
                rr = list(s.ex.map(work, chunks))
                ref = rr[0][0][0]
                res = [x for r in rr for x in r[1:]]
            s.ntry += len(res)
            res.sort()
            for sc_, n in res:
                if sc_ >= ref - 1e-9: break
                try:
                    out = nm.rename(cur, {b: n})
                except (nm.Unsound, SyntaxError):
                    continue
                if s.window is not None:
                    f = s.full(out.encode())
                    if f >= best - 1e-9: break
                    sc_ = f
                best, cur = sc_, out; changed += 1
                break
        s.log(f'sweep {sw + 1}: {best:.1f} bits ({best - start:+.1f}), {changed} changed, {time.time() - t0:.0f} s, tries {s.ntry}')
        if not changed: break
    return cur, best


def test_ev_handle() -> None:
    h = ev.Handle(MAXB, ORDERS)
    p, t = PRIMER.encode(), PROG.encode()
    f = h.bits(t, p)
    assert math.isfinite(f) and 0 < f < 8 * len(t)
    assert h.bits(t, p) == f
    k = 300
    h.prefix(p + t[:k])
    r = h.trybits(t[k:])
    assert h.trybits(t[k:]) == r                    # trybits undoes back to the checkpoint
    assert abs(h.bits(t[:k], p) + r - f) < 1e-6


@pytest.fixture(scope='module')
def reference() -> dict:
    """window -> (searched text, its bits): the good assignment, single renames from PROG."""
    return {w: searcher(w).run(PROG, POOL, sweeps=4, only=only, swaps=False) for w in WINDOWS}


def exchanged(ref: str) -> tuple[str, tuple, tuple]:
    """ref with the letters of the two bindings of one function scope exchanged whose
    exchange costs the most bits (a deterministic choice)."""
    se = searcher(None); tab = nm.table(ref); worst = []
    for sc in sorted({b[0] for b in tab if b[0]}):
        for p, q in itertools.combinations(sorted(b for b in tab if b[0] == sc), 2):
            try:
                t = nm.rename(ref, {p: q[1], q: p[1]})
            except nm.Unsound:
                continue
            worst.append((se.full(t.encode()), p, q, t))
    worst.sort()
    _, p, q, t = worst[-1]
    return t, p, q


@pytest.mark.parametrize('window', WINDOWS)
def test_swap_recovers_exchange(window: int | None, reference: dict) -> None:
    ref, ref_bits = reference[window]
    t, p, q = exchanged(ref)
    held: dict[int, list[str]] = {}
    for b in nm.table(ref): held.setdefault(b[0], []).append(b[1])
    def cand_fn(b: tuple) -> list[str]:            # only the letters b's own scope holds:
        return sorted(held.get(b[0], []))          # every single rename is refused
    se0 = searcher(window)
    t_bits = se0.full(t.encode())
    assert t_bits > ref_bits + 10, (p, q, t_bits, ref_bits)
    out0, b0 = se0.run(t, POOL, sweeps=4, only=only, cand_fn=cand_fn, swaps=False)
    assert out0 == t and b0 == t_bits             # nothing reachable by single renames
    logs: list[str] = []
    out1, b1 = searcher(window, logs.append).run(t, POOL, sweeps=4, only=only, cand_fn=cand_fn,
                                                  swaps=True)
    assert b1 <= ref_bits + 1e-6, (b1, ref_bits, logs)
    assert nm.strip_names(out1) == nm.strip_names(PROG)
    assert ' swapped,' in logs[1] and ' 0 swapped,' not in logs[1], logs
    print(f'window {window}: exchanged {p} <-> {q}: {t_bits:.2f} bits; swaps=False {b0:.2f}; '
          f'swaps=True {b1:.2f}; reference {ref_bits:.2f}; log {logs}')


@pytest.mark.parametrize('window', WINDOWS)
def test_no_swaps_byte_identical(window: int | None, reference: dict) -> None:
    ref, _ = reference[window]
    t, _, _ = exchanged(ref)
    for src in (PROG, t):
        la: list[str] = []; lb: list[str] = []
        a = orig_run(searcher(window, la.append), src, POOL, sweeps=4, only=only)
        b = searcher(window, lb.append).run(src, POOL, sweeps=4, only=only, swaps=False)
        assert a == b
        strip = lambda L: [re.sub(r', \d+ s, tries ', ', _ s, tries ', x) for x in L]   # the seconds
        assert strip(la) == strip(lb) and len(la) >= 2


def test_subst_many_matches_subst() -> None:
    b = PROG.encode(); sp = S.occ_spans(PROG)
    for k in sp:
        assert S.subst(b, sp[k], b'Zq') == orig_subst(b, sp[k], b'Zq')
