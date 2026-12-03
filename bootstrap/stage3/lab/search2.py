"""search2.py -- greedy coordinate descent over a program's bindings, scored by
the ideal code length under a.py's d() model (C mirror, ev.Handle).

Screening substitutes the binding's occurrence spans in the text directly (no
proof); the best-scoring candidate is then PROVED by names2.rename (scope-exact,
re-resolved) and, in window mode, confirmed by a FULL evaluation before it is
kept.  Window mode (monolith): the prefix up to the binding's first occurrence
is fed once (checkpoint), each candidate is scored on [first occurrence, last
occurrence + W) against the base text's same region, undoing after each try.
Ties keep the current name.

Swaps (run(swaps=True), the default; 2026-11-06): when no single rename was
kept for a binding b (letter x) and some better-scoring letters n were refused
as Unsound, the best few of them (SWAP_LETTERS) are paired with the bindings
c = (scope', n) whose resolution the rename would disturb (and that pass
`only`); the swap {b: n, c: x} is screened like a single rename (window mode:
the checkpoint at the smaller first occurrence, the region to the larger last
occurrence + W, both span sets substituted), the best improving one PROVED by
names2.rename and, in window mode, confirmed by a full evaluation.  With
swaps=False the search and its log are those of before.

Since 2026-11-08 (card 15 of PIPELINE-REVIEW-2026-11-08.md): this is the one
search2.py (r2reader/changeset/rw/search2.py, the copy from before the swaps,
is a shim importing this module), and Searcher(primer, maxbytes, ...,
orders=TUPLE) takes the order tuple explicitly: ev.Handle has no default.
Since 2026-11-09 Searcher.nfull (make_c.json's full_evals) is counted under
a lock: full() runs in the worker threads, and on the free-threaded Python
the unlocked += lost counts, so the number varied between runs of identical
inputs.  Nothing else changed."""
from __future__ import annotations
import keyword, time, threading
from typing import Callable
from concurrent.futures import ThreadPoolExecutor
import names2 as nm, ev

LOWER = [chr(c) for c in range(97, 123)]
UPPER = [chr(c) for c in range(65, 91)]
SWAP_LETTERS = 4                      # refused letters tried as swaps, per binding visit


def occ_spans(src):
    """binding -> list of (byte start, byte end) in src (frozen/builtin left out)."""
    occ, frozen, kws = nm.bindings(src)
    b = src.encode(); lines = b.split(b'\n')
    offs = [0]
    for L in lines: offs.append(offs[-1] + len(L) + 1)
    sp = nm._spans(lines, occ)
    out = {}
    for (node, kind, name, bd), (ln, c0, c1) in zip(occ, sp):
        if bd[0] == 'builtin' or bd in frozen: continue
        if kind == 'arg' and name in kws: continue
        out.setdefault(bd, []).append((offs[ln - 1] + c0, offs[ln - 1] + c1))
    return out


def subst_many(b: bytes, pairs: list[tuple[list[tuple[int, int]], bytes]]) -> bytes:
    """b with every span of every (spans, replacement) pair replaced (spans disjoint)."""
    edits = sorted((s, e, new) for spans, new in pairs for s, e in spans)
    parts, last = [], 0
    for s, e, new in edits:
        parts.append(b[last:s]); parts.append(new); last = e
    parts.append(b[last:])
    return b''.join(parts)


def subst(b: bytes, spans: list[tuple[int, int]], new: bytes) -> bytes:
    return subst_many(b, [(spans, new)])


def holders(cur: str, occ0: list, b: tuple, sp: list[tuple[int, int]], n: str,
            tab: dict[tuple, int]) -> list[tuple]:
    """the bindings named n whose resolution renaming b to n would disturb (or that
    share b's scope): the partners of a swap.  Textual substitution, then re-resolve."""
    t = subst(cur.encode(), sp, n.encode()).decode()
    try:
        occ1 = nm.bindings(t)[0]
    except SyntaxError:
        return []
    if len(occ1) != len(occ0): return []
    hs = set()
    if (b[0], n) in tab: hs.add((b[0], n))
    for (_, _, _, b0), (_, _, _, b1) in zip(occ0, occ1):
        if b0 == b:
            if b1 != (b[0], n) and b1[1] == n: hs.add(b1)
        elif b1 != b0 and b0[1] == n:
            hs.add(b0)
    return sorted(c for c in hs if c in tab and c != b)


class Searcher:
    def __init__(s, primer, maxbytes, workers=2, window=None, log=print, *, orders):
        s.primer = primer if isinstance(primer, bytes) else primer.encode()
        s.maxbytes, s.window, s.log = maxbytes, window, log
        s.orders = tuple(orders)              # the cm2 order tuple every handle scores at
        s.ex = ThreadPoolExecutor(workers); s.workers = workers
        s.tl = threading.local()
        s.nfull = s.ntry = 0
        s.nlock = threading.Lock()            # nfull is counted from the worker threads (2026-11-09: exact)

    def H(s):
        h = getattr(s.tl, 'h', None)
        if h is None: h = s.tl.h = ev.Handle(s.maxbytes, s.orders)
        return h

    def full(s, text):
        with s.nlock:                          # free-threaded Python: += from several threads loses counts
            s.nfull += 1
        return s.H().bits(text, s.primer)

    def screen_swaps(s, base: bytes, spans: dict[tuple, list[tuple[int, int]]], b: tuple,
                     refused: list[str], cur: str, tab: dict[tuple, int],
                     only: Callable[[tuple], bool] | None, best: float
                     ) -> list[tuple[float, str, tuple, float | None]]:
        """[(delta bits, n, c, full bits or None)] for the swaps {b: n, c: b[1]}, n in refused,
        best first; delta < 0 improves (full mode: delta against best, the full score carried)."""
        occ0 = nm.bindings(cur)[0]
        props = []
        for n in refused:
            for c in holders(cur, occ0, b, spans[b], n, tab):
                if c in spans and (only is None or only(c)): props.append((n, c))
        if not props: return []
        x = b[1].encode()
        def pairs(n, c): return [(spans[b], n.encode()), (spans[c], x)]
        if s.window is None:
            def sc(p):
                f = s.full(subst_many(base, pairs(*p)))
                return f - best, f
        else:
            W = s.window
            def sc(p):
                n, c = p
                sb = spans[b] + spans[c]
                a = min(u for u, _ in sb); z = max(v for _, v in sb)
                t = subst_many(base, pairs(n, c))
                dz = len(t) - len(base)
                h = s.H(); h.prefix(s.primer + base[:a])
                r0 = h.trybits(base[a:z + W])
                return h.trybits(t[a:z + dz + W]) - r0, None
        res = [(d, n, c, f) for ((d, f), (n, c)) in zip(s.ex.map(sc, props), props)]
        s.ntry += len(res)
        return sorted(res)

    def run(s, src, pool, sweeps=3, extra=(), only=None, cand_fn=None, swaps=True):
        cur = src; best = s.full(cur.encode()); start = best
        s.log(f'start {best:.1f} bits')
        for sw in range(sweeps):
            changed, swapped, t0 = 0, 0, time.time()
            tab = nm.table(cur)
            order = sorted(tab, key=lambda b: -tab[b])
            if only: order = [b for b in order if only(b)]
            # bindings are re-keyed after every accepted rename: walk by (scope, name) identity
            pending = list(order)
            while pending:
                b = pending.pop(0)
                spans = occ_spans(cur)
                if b not in spans: continue
                sp = spans[b]
                cands = cand_fn(b) if cand_fn else [n for n in list(pool) + list(extra)]
                cands = [n for n in dict.fromkeys(cands) if n != b[1] and not keyword.iskeyword(n)]
                base = cur.encode()
                if s.window is None:
                    def sc(n):
                        return s.full(subst(base, sp, n.encode()))
                    res = list(s.ex.map(lambda n: (sc(n), n), cands))
                    ref = best
                else:
                    a = min(x for x, _ in sp); z = max(y for _, y in sp)
                    W = s.window
                    # one checkpoint per worker thread: score in chunks per thread
                    chunks = [cands[i::s.workers] for i in range(s.workers)]
                    def work(ch):
                        h = s.H(); h.prefix(s.primer + base[:a])
                        r = [(h.trybits(base[a:z + W]), None)]
                        for n in ch:
                            t = subst(base, sp, n.encode())
                            dz = len(t) - len(base)
                            r.append((h.trybits(t[a:z + dz + W]), n))
                        return r
                    rr = list(s.ex.map(work, chunks))
                    ref = rr[0][0][0]
                    res = [x for r in rr for x in r[1:]]
                s.ntry += len(res)
                res.sort()
                kept, refused = False, []
                for sc_, n in res:
                    if sc_ >= ref - 1e-9: break
                    try:
                        out = nm.rename(cur, {b: n})
                    except nm.Unsound:
                        if len(refused) < SWAP_LETTERS: refused.append(n)
                        continue
                    except SyntaxError:
                        continue
                    if s.window is not None:
                        f = s.full(out.encode())
                        if f >= best - 1e-9: break
                        sc_ = f
                    best, cur = sc_, out; changed += 1; kept = True
                    break
                if not swaps or kept or not refused: continue
                tab_now = nm.table(cur)
                for d, n, c, f in s.screen_swaps(base, spans, b, refused, cur, tab_now, only, best):
                    if d >= -1e-9: break
                    try:
                        out = nm.rename(cur, {b: n, c: b[1]})
                    except (nm.Unsound, SyntaxError):
                        continue
                    if s.window is not None: f = s.full(out.encode())
                    if f >= best - 1e-9: break
                    best, cur = f, out; swapped += 1
                    nb, ncb = (b[0], n), (c[0], b[1])   # the two re-keyed identities
                    pending = [ncb if q == c else nb if q == b else q for q in pending]
                    break
            if swaps:
                s.log(f'sweep {sw + 1}: {best:.1f} bits ({best - start:+.1f}), {changed} changed, {swapped} swapped, {time.time() - t0:.0f} s, tries {s.ntry}')
            else:
                s.log(f'sweep {sw + 1}: {best:.1f} bits ({best - start:+.1f}), {changed} changed, {time.time() - t0:.0f} s, tries {s.ntry}')
            if not changed and not swapped: break
        return cur, best
