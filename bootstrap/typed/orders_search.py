"""orders_search.py -- the cm2 order tuple of a text, searched (2026-11-03).

Orders 0..3 are fixed; every ascending subset of the pool's orders above 3 is
scored in ideal bits with cm2x (evx.Text.bits, exact counts and weights, keys
up to 64 bytes).  When the pool above 3 holds more than E orders (default 17,
2^17 = 131,072 tuples), stage 1 is exhaustive over the lowest E and stage 2
starts from stage 1's top 32 tuples a forward pass over the remaining higher
orders: at each step every remaining order is tried, the one that lowers the
ideal bits most is added, until none helps.  Stage 3 alternates: the best
tuple's higher orders held, the lower E exhaustive again with them, the
forward pass again from that run's top 32, until the best tuple repeats.  Then the top 50 of everything
scored, the top 20 re-priced exactly with typed/cm2_enc.encode (in parallel),
the baselines re-priced, and at the optimum the ideal cost of dropping each of
0, 1, 2, 3.

Usage (from the worktree root):
  PYTHONPATH=src:. env/bin/python bootstrap/typed/orders_search.py TEXT [options]
    TEXT          b, c or d (the texts of orders_pool.py, with their primers and
                  pools from pool.json), or a path; a missing input (the
                  chain build for b and c, build/stage4/d.py for d, pool.json)
                  stops the run with exit 1 naming the build and the tool that
                  makes it (2026-11-09)
    --from N      the text starts at byte N of the path (paths only)
    --primer P    a primer path, or none (paths only; default none)
    --primer-strip  strip the primer (as a.py does with itself)
    --pool LIST   the pool, e.g. 0-24 or 0,1,2,3,5,8 (default: pool.json for b/c/d,
                  else orders_pool's rule on the text)
    --exhaustive E  the exhaustive width above 3 (default 17)
    --procs N     worker processes (default 8)
    --out PATH    the JSON (default build/typed/orders/search-TEXT.json);
                  the markdown beside it (.md) and stage 1's scores (.f64,
                  float64 ideal bits indexed by the subset mask over the
                  exhaustive orders, bit i = the i-th lowest order above 3)
    --estimate    measure the per-tuple cost and print the estimate, then stop
    --order-cost B  the bytes the objective adds per order of a tuple
                  (default 0: the coded size alone); stage4/orders_d.py
                  passes 1, the payload header's byte per order (2026-11-09)
    --r2          the text is the R2 payload (c.py under b.py): the report
                  gives the gain in R2 blocks (the default for TEXT c)
    --report PATH  read a search's JSON back and print its report: the
                  objective of --order-cost re-ranked from the record (the
                  re-priced tuples exactly, stage 1's every subset in ideal
                  bits from the .f64 beside it, the forward pass's steps)
                  and, with --r2 or TEXT c, the R2 blocks; runs no search
                  and writes nothing (2026-11-09)

The objective (2026-11-09, card 22 of bootstrap/PIPELINE-REVIEW-2026-11-08.md,
finding S9): every ranking (stage 1's top 50, the forward pass's step and
its stop, stage 3, the choice among the re-priced) is by the coded size
plus B bytes per order, ties to the lower ideal of the same; at B = 0 it is
the size alone and the run is the one before.  The R2 blocks (the same card;
the owner's ruling of 2026-11-08 evening: "c.py gets the default, but ask if
the difference would be more than 1-2 tiles"): for the R2 payload the report
gives the blocks the chain's tuple and the optimum need (r2/gen.py's
blocks_needed of the coded integer, the one count the chain prints; 208 bits
of payload a block, the reader's 128-bit margin; by the count rule from the
bits when read back from a record) and one line: a gain above
R2_ASK_ABOVE_BLOCKS (2) blocks is a question for the owner, at or below it
no change.  The tool never writes c.py or any tuple: c.py codes at the
chain's default.

Each process holds one evx.Text handle for the whole run; the subsets are
dealt in chunks of 2,048 masks (imap_unordered), and each chunk returns its
scores."""
import hashlib
import heapq
import json
import math
import os
import random
import sys
import time
from array import array
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)   # bootstrap/
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import cli                       # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused)
import evx                       # noqa: E402
import cm2_enc                   # noqa: E402
import orders_pool               # noqa: E402

OUTDIR = os.path.join(ROOT, 'build', 'typed', 'orders')
FIXED = (0, 1, 2, 3)
CHAIN = (0, 1, 2, 3, 4, 6)
HEADER = (0, 1, 2, 3, 5, 8, 13, 16)
TODAY = {'b': CHAIN, 'c': CHAIN, 'd': HEADER}
CHUNK = 2048
TOPK, REPRICE, STARTS = 50, 20, 32
R2_ASK_ABOVE_BLOCKS = 2   # the owner, 2026-11-08 evening (card 22): a c.py gain above 1-2 R2 blocks is his question

_T = None   # the worker's handle
_LOW = None


def _init(text, primer, kmax, low):
    global _T, _LOW
    _T = evx.Text(text, primer, kmax)
    _LOW = low


def tup(mask, low, extra=()):
    """extra: orders above every order of low (ascending stays ascending)"""
    return FIXED + tuple(o for i, o in enumerate(low) if mask >> i & 1) + tuple(extra)


def _chunk(r):
    a, b, extra = r
    out = array('d', bytes(8 * (b - a)))
    for m in range(a, b):
        out[m - a] = _T.bits(tup(m, _LOW, extra))
    return a, out


def objective(orders, size, cost):
    """The objective of a tuple in the unit of size: size + cost per order (card 22, 2026-11-09: d.py's
    payload header spends 1 B on each order, so stage4/orders_d.py passes cost 1 with sizes in bytes)."""
    return size + cost * len(orders)


def exhaustive(P, low, extra=(), cost=0):
    """Every subset of low with FIXED and extra: (the ideal bits by mask, the TOPK by the objective at cost
    bytes per order, as (tuple, ideal bits))."""
    n = 2 ** len(low)
    scores = array('d', bytes(8 * n))
    for a, arr in P.imap_unordered(_chunk, [(a, min(a + CHUNK, n), tuple(extra)) for a in range(0, n, CHUNK)]):
        scores[a:a + len(arr)] = arr
    if cost:
        pen, base = 8 * cost, len(FIXED) + len(extra)
        order = sorted(range(n), key=lambda m: scores[m] + pen * (base + bin(m).count('1')))
    else:
        order = sorted(range(n), key=scores.__getitem__)
    return scores, [(tup(m, low, extra), scores[m]) for m in order[:TOPK]]


def forward(P, starts, high, cost=0):
    res = P.map(_forward, [(t, high, cost) for t in starts])
    n, runs, seen_all = 0, [], {}
    for start, path, seen in res:
        n += len(seen)
        seen_all.update(seen)
        runs.append(dict(start=start, start_ideal_bytes=path[0][1] / 8,
                         path=[dict(orders=t, ideal_bytes=v / 8) for t, v in path[1:]],
                         end=path[-1][0], end_ideal_bytes=path[-1][1] / 8))
    return n, runs, seen_all


def _score(t):
    return t, _T.bits(t)


def _forward(args):
    """args (start, the candidate orders[, cost]): add the order that lowers the objective (ideal bits plus
    8 cost bits per order) most, until none lowers it; the path and the seen tuples carry the ideal bits."""
    start, cand = args[0], args[1]
    pen = 8 * (args[2] if len(args) > 2 else 0)
    cur = tuple(start)
    cv = _T.bits(start)
    cb = cv + pen * len(cur)
    path, seen = [(cur, cv)], {cur: cv}
    rem = list(cand)
    while rem:
        best = None
        for o in rem:
            t = tuple(sorted(cur + (o,)))
            v = _T.bits(t)
            seen[t] = v
            f = v + pen * len(t)
            if best is None or f < best[1]:
                best = (o, f, t, v)
        if best[1] >= cb:
            break
        cur, cb = best[2], best[1]
        rem.remove(best[0])
        path.append((cur, best[3]))
    return start, path, seen


def _exact(args):
    text, primer, t = args
    t0 = time.time()
    x = cm2_enc.encode_int(text, primer, t)
    return t, (x.bit_length() + 7) // 8, x.bit_length(), time.time() - t0, x


def _gen():
    """r2/gen.py (R2-FORMAT v2), imported on first use: the block size and the count the chain uses."""
    r2 = os.path.join(ROOT, 'r2')
    if r2 not in sys.path:
        sys.path.append(r2)
    import gen   # noqa: E402
    return gen


def r2_blocks(P=None, bits=None):
    """The R2 blocks a payload needs: r2/gen.py's blocks_needed of the coded integer P (the count the
    chain's pages print, pages.json's blocks_needed), or, from a record that kept only the bit count, the
    count rule ceil((bits + 128) / 208) (gen.blocks_needed_formula; equal to blocks_needed except for a P
    just below a power of two)."""
    gen = _gen()
    if P is not None:
        return gen.blocks_needed(P)
    return gen.blocks_needed_formula(1 << (bits - 1))


def r2_gain(today_bits, opt_bits, today_blocks, opt_blocks, ask_above=R2_ASK_ABOVE_BLOCKS, how='blocks_needed'):
    """The R2 report (card 22): the optimum's gain over the chain's default in bits, in blocks of payload
    (r2/gen.py's MODULUS_BITS, 208 bits a block) and in the blocks the pages need; above ask_above blocks
    needed it is a question for the owner, at or below it no change.  The tuple is never changed here."""
    block_bits = _gen().MODULUS_BITS
    gained = today_blocks - opt_blocks
    ask = gained > ask_above
    gain_bits = today_bits - opt_bits
    line = (f"R2: the chain's tuple needs {today_blocks} blocks, the optimum {opt_blocks} ({how}); gain "
            f"{gained} blocks ({gain_bits} bits, {gain_bits / block_bits:.3f} of a {block_bits}-bit block): "
            + (f"above {ask_above} blocks, a question for the owner" if ask else
               f"not above {ask_above} blocks, no change (c.py codes at the chain's default)"))
    return dict(block_payload_bits=block_bits, guard_bits=_gen().GUARD_BITS, count=how, today_blocks=today_blocks,
                optimum_blocks=opt_blocks, gain_bits=gain_bits, gain_block_fraction=gain_bits / block_bits,
                blocks_gained=gained, ask_above_blocks=ask_above, ask_owner=ask, line=line)


def rerank(rep, cost, scores_file=None):
    """A search's record re-ranked by the objective at cost bytes per order, without a run: the re-priced
    tuples by exact bytes (ties: the lower ideal), stage 1's every subset by ideal bytes from its .f64 when
    the file is there, and the forward pass's largest ideal gain from one added order (a higher order pays
    its cost only above it)."""
    rp = sorted(rep['repriced'], key=lambda r: (objective(r['orders'], r['exact_bytes'], cost),
                                                 objective(r['orders'], r['ideal_bytes'], cost)))
    out = dict(order_cost_bytes=cost, repriced_best=dict(orders=list(rp[0]['orders']),
               exact_bytes=rp[0]['exact_bytes'],
               objective_bytes=objective(rp[0]['orders'], rp[0]['exact_bytes'], cost),
               ideal_objective_bytes=objective(rp[0]['orders'], rp[0]['ideal_bytes'], cost)),
               repriced=[dict(orders=list(r['orders']), exact_bytes=r['exact_bytes'],
                              objective_bytes=objective(r['orders'], r['exact_bytes'], cost)) for r in rp[:5]])
    opt = rep['optimum']
    out['recorded_optimum'] = dict(orders=list(opt['orders']), exact_bytes=opt['exact_bytes'],
                                   objective_bytes=objective(opt['orders'], opt['exact_bytes'], cost))
    f = scores_file or rep.get('scores_file')
    if f and os.path.isfile(f):
        sc = array('d')
        with open(f, 'rb') as fh:
            sc.frombytes(fh.read())
        low = rep['exhaustive_orders']
        if len(sc) == 2 ** len(low):
            m = min(range(len(sc)), key=lambda m: sc[m] / 8 + cost * (len(FIXED) + bin(m).count('1')))
            t = tup(m, low)
            out['stage1_best'] = dict(orders=list(t), ideal_bytes=sc[m] / 8,
                                      ideal_objective_bytes=objective(t, sc[m] / 8, cost), file=f)
    steps = []
    for r in (rep.get('stage2') or {}).get('runs', []):
        prev = r['start_ideal_bytes']
        for p in r['path']:
            steps.append(prev - p['ideal_bytes'])
            prev = p['ideal_bytes']
    if steps:
        out['forward_largest_step_gain_bytes'] = max(steps)
        out['forward_steps'] = len(steps)
    return out


def report(rep, cost, r2, scores_file=None):
    """--report: the lines added to the record's report (rep is not changed): the objective re-ranked at
    cost, the R2 blocks by the count rule when r2."""
    L = []
    if cost:
        rr = rerank(rep, cost, scores_file)
        b, o = rr['repriced_best'], rr['recorded_optimum']
        L.append(f"Objective at {cost} B per order, from the record: the re-priced best {tuple(b['orders'])} "
                 f"{b['exact_bytes']} B + {len(b['orders'])} = {b['objective_bytes']} B (ideal "
                 f"{b['ideal_objective_bytes']:.3f}); the recorded optimum {tuple(o['orders'])} {o['exact_bytes']} B + "
                 f"{len(o['orders'])} = {o['objective_bytes']} B.")
        if 'stage1_best' in rr:
            s = rr['stage1_best']
            L.append(f"Stage 1, every subset of {rep['exhaustive_orders'][0]}..{rep['exhaustive_orders'][-1]} "
                     f"(the .f64): the best by the objective {tuple(s['orders'])} ideal {s['ideal_bytes']:.3f} B + "
                     f"{len(s['orders'])} = {s['ideal_objective_bytes']:.3f} B.")
        if 'forward_largest_step_gain_bytes' in rr:
            g = rr['forward_largest_step_gain_bytes']
            L.append(f"The forward pass's {rr['forward_steps']} recorded steps: the largest ideal gain of one added "
                     f"order {g:.3f} B, " + ("under" if g < cost else "not under") + f" the {cost} B it costs.")
    if r2 and 'r2' not in rep:
        t = (rep.get('baselines') or {}).get('chain')
        o = rep['optimum']
        if t:
            L.append(r2_gain(t['exact_bits'], o['exact_bits'], r2_blocks(bits=t['exact_bits']),
                             r2_blocks(bits=o['exact_bits']), how='the count rule from the recorded bits')['line'])
    return L


def parse_pool(s):
    out = []
    for part in s.split(','):
        if '-' in part:
            a, b = part.split('-')
            out += range(int(a), int(b) + 1)
        else:
            out.append(int(part))
    return sorted(set(out))


def flags():
    p = cli.parser(__doc__)
    p.add_argument('text', metavar='TEXT', help='b, c or d, or a path')
    p.add_argument('--from', dest='start', metavar='N', default='0', help='paths only, default %(default)s')
    p.add_argument('--primer', metavar='P', default='none', help='paths only, default %(default)s')
    p.add_argument('--primer-strip', action='store_true', help='strip the primer')
    p.add_argument('--pool', metavar='LIST', help='e.g. 0-24 or 0,1,2,3,5,8')
    p.add_argument('--exhaustive', metavar='E', default='17', help='default %(default)s')
    p.add_argument('--procs', metavar='N', default='8', help='default %(default)s')
    p.add_argument('--out', metavar='PATH', help='default build/typed/orders/search-TEXT.json')
    p.add_argument('--estimate', action='store_true', help='print the estimate, then stop')
    p.add_argument('--order-cost', metavar='B', default='0', help='bytes per order in the objective, default %(default)s')
    p.add_argument('--r2', action='store_true', help='the text is the R2 payload: the gain in R2 blocks (default for c)')
    p.add_argument('--report', metavar='PATH', help="a search's JSON: its report re-read, no search, nothing written")
    return p


def sha(b):
    return hashlib.sha256(b).hexdigest()


def named_text(name: str) -> dict:
    """orders_pool's text NAME (b, c or d) and only that one; a missing or stale
    build is a SystemExit naming it and the tool that makes it (2026-11-09: a
    FileNotFoundError on build/stage4/d.py before, even for b or c)."""
    try:
        return orders_pool.texts((name,))[name]
    except (orders_pool.Missing, orders_pool.paths.Stale, ValueError) as e:
        raise SystemExit(f"orders_search: text {name}: {e}") from None


def main():
    a = cli.parse(flags())   # orders_d.search() sets sys.argv for this call
    name = a.text
    E = int(a.exhaustive)
    procs = int(a.procs)
    cost = int(a.order_cost)
    want_r2 = a.r2 or name == 'c'
    if a.report:
        rep = json.load(open(a.report))
        sf = os.path.splitext(a.report)[0] + '.f64'
        lines = report(rep, cost, want_r2, sf if os.path.isfile(sf) else None)
        print(summary(rep), end='')
        print('\n'.join(lines))
        return
    if name in ('b', 'c', 'd'):
        t = named_text(name)
        text, primer, tdesc, pdesc = t['text'], t['primer'], t['text_path'], t['primer_path']
        pjp = os.path.join(OUTDIR, 'pool.json')
        if os.path.isfile(pjp):
            pool = json.load(open(pjp))[name]['pool']
        elif a.pool:
            pool = None                       # --pool below
        else:
            raise SystemExit(f"orders_search: {os.path.relpath(pjp, ROOT)} is missing: the pools of b, c and d; "
                             "typed/orders_pool.py writes it (or pass --pool)")
        tag = name
    else:
        text = open(name, 'rb').read()[int(a.start):]
        pp = a.primer
        primer = b'' if pp == 'none' else open(pp, 'rb').read()
        if a.primer_strip:
            primer = primer.strip()
        tdesc, pdesc = f"{name}[{a.start}:]", (None if pp == 'none' else pp)
        pool = None
        tag = os.path.splitext(os.path.basename(name))[0]
    if a.pool:
        pool = parse_pool(a.pool)
    if pool is None:
        rows = orders_pool.table(text, primer)
        pool = list(range(0, max([k for k, _, f in rows if f >= orders_pool.RULE], default=3) + 1))
    assert set(FIXED) <= set(pool)
    above = [o for o in pool if o > 3]
    low, high = above[:E], above[E:]
    kmax = max(pool)
    out = a.out if a.out is not None else os.path.join(OUTDIR, f'search-{tag}.json')
    log = print
    log(f"text {tdesc}: {len(text)} B, primer {pdesc}: {len(primer)} B; pool {pool[0]}..{pool[-1]} "
        f"({len(pool)} orders); exhaustive over {low} ({2 ** len(low)} tuples)"
        + (f", forward over {high}" if high else ''))

    # the estimate: the per-tuple cost on 300 random subsets, one process, warmed
    _init(text, primer, kmax, low)
    rng = random.Random(1)
    sample = [rng.randrange(2 ** len(low)) for _ in range(300)]
    for m in sample[:60]:
        _T.bits(tup(m, low))
    t0 = time.time()
    for m in sample:
        _T.bits(tup(m, low))
    per = (time.time() - t0) / len(sample)
    est1 = 2 ** len(low) * per / procs
    est2 = STARTS * (len(high) * (len(high) + 1) / 2) * per / procs if high else 0
    log(f"per tuple {1000 * per:.3f} ms (one process, warmed); estimate stage 1 {est1:.0f} s, "
        f"stage 2 <= {est2:.0f} s" + (f", stage 3 <= 4 x {est1 + est2:.0f} s" if high else '')
        + f" on {procs} processes (+ the warm-up of each process)")
    if a.estimate:
        return
    rep = dict(text=tdesc, primer=pdesc, text_bytes=len(text), primer_bytes=len(primer),
               text_sha256=sha(text), primer_sha256=sha(primer), pool=pool, fixed=list(FIXED),
               exhaustive_orders=low, forward_orders=high, procs=procs, per_tuple_ms=1000 * per,
               estimate_s=dict(stage1=est1, stage2_max=est2))
    if cost:
        rep['order_cost_bytes'] = cost
        rep['objective'] = (f'the coded size plus {cost} B per order (card 22, 2026-11-09), ties to the lower '
                            f'ideal of the same')
    pen = 8 * cost

    T0 = time.time()
    with Pool(procs, _init, (text, primer, kmax, low)) as P:
        scores, top1 = exhaustive(P, low, (), cost)
        w1 = time.time() - T0
        log(f"stage 1: {len(scores)} tuples in {w1:.1f} s; best {top1[0][0]} {top1[0][1] / 8:.3f} B")
        rep['stage1'] = dict(tuples=len(scores), wall_s=w1,
                             top=[dict(orders=t, ideal_bytes=v / 8) for t, v in top1])
        allsc = {t: v for t, v in top1}
        if high:
            T1 = time.time()
            n2, fw, seen = forward(P, [t for t, _ in top1[:STARTS]], high, cost)
            allsc.update(seen)
            w2 = time.time() - T1
            best2 = min(fw, key=lambda r: objective(r['end'], r['end_ideal_bytes'], cost))
            log(f"stage 2: {STARTS} starts, {n2} tuples scored in {w2:.1f} s; best {best2['end']} "
                f"{best2['end_ideal_bytes']:.3f} B")
            rep['stage2'] = dict(starts=STARTS, tuples=n2, wall_s=w2, rule='greedy forward: add the remaining '
                                 'order that lowers the ideal bits most, until none helps', runs=fw)
            # stage 3, the alternation: the best tuple's higher orders held, the lower ones
            # exhaustive again with them, the forward pass again from that run's top 32;
            # until the best tuple repeats (at most 4 rounds)
            rounds, cur = [], tuple(best2['end'])
            for _ in range(4):
                H = tuple(o for o in cur if o in high)
                if not H:
                    break
                T3 = time.time()
                _, top3 = exhaustive(P, low, H, cost)
                allsc.update(top3)
                n3, fw3, seen3 = forward(P, [t for t, _ in top3[:STARTS]], [o for o in high if o not in H], cost)
                allsc.update(seen3)
                b3 = min(fw3, key=lambda r: objective(r['end'], r['end_ideal_bytes'], cost))
                rounds.append(dict(held=H, exhaustive_tuples=2 ** len(low), exhaustive_best=top3[0][0],
                                   exhaustive_best_ideal_bytes=top3[0][1] / 8, forward_tuples=n3,
                                   best=b3['end'], best_ideal_bytes=b3['end_ideal_bytes'], wall_s=time.time() - T3))
                log(f"stage 3: held {H}: exhaustive best {top3[0][0]} {top3[0][1] / 8:.3f} B, after the "
                    f"forward pass {b3['end']} {b3['end_ideal_bytes']:.3f} B ({time.time() - T3:.1f} s)")
                if tuple(b3['end']) == cur:
                    break
                cur = tuple(b3['end'])
            rep['stage3'] = dict(rule="hold the best tuple's orders above the exhaustive range, the exhaustive "
                                 "range again with them, the forward pass from its top 32; until the best repeats",
                                 rounds=rounds)
        top = sorted(allsc.items(), key=lambda kv: kv[1] + pen * len(kv[0]))[:TOPK]
        best = top[0][0]
        rep['top'] = [dict(orders=t, ideal_bytes=v / 8) for t, v in top]
        # baselines and drops (ideal), in the main process's handle
        bases = {'chain': CHAIN, 'header': HEADER}
        rep['drop'] = []
        for o in FIXED:
            t = tuple(x for x in best if x != o)
            v = _T.bits(t)
            rep['drop'].append(dict(order=o, orders=t, ideal_bytes=v / 8, cost_bytes=(v - top[0][1]) / 8 - cost))
        log("drop at the optimum: " + ", ".join(f"{d['order']}: {d['cost_bytes']:+.1f} B" for d in rep['drop']))
        # exact re-pricing
        T2 = time.time()
        jobs = [t for t, _ in top[:REPRICE]] + [b for b in bases.values() if b not in dict(top[:REPRICE])]
        ex = P.map(_exact, [(text, primer, t) for t in jobs])
        w3 = time.time() - T2
    exd = {t: (n, nbits, dt) for t, n, nbits, dt, _ in ex}
    xs = {t: x for t, _, _, _, x in ex}
    rep['repriced'] = []
    for i, (t, v) in enumerate(top[:REPRICE]):
        n, nbits, dt = exd[t]
        rep['repriced'].append(dict(rank_ideal=i + 1, orders=t, ideal_bytes=v / 8, exact_bytes=n, exact_bits=nbits,
                                    glyphs=math.ceil(nbits / 5), encode_s=dt))
        if cost:
            rep['repriced'][-1]['objective_bytes'] = objective(t, n, cost)
    rep['repriced'].sort(key=lambda r: (objective(r['orders'], r['exact_bytes'], cost),
                                        objective(r['orders'], r['ideal_bytes'], cost)))
    rep['baselines'] = {}
    for k, b in bases.items():
        n, nbits, dt = exd[b]
        rep['baselines'][k] = dict(orders=b, ideal_bytes=_T.bits(b) / 8, exact_bytes=n, exact_bits=nbits,
                                   glyphs=math.ceil(nbits / 5))
        if cost:
            rep['baselines'][k]['objective_bytes'] = objective(b, n, cost)
    opt = rep['repriced'][0]
    today = TODAY.get(tag)
    if today:
        tb = rep['baselines']['chain' if today == CHAIN else 'header']
        rep['today'] = dict(orders=today, exact_bytes=tb['exact_bytes'], exact_bits=tb['exact_bits'],
                            gain_bytes=tb['exact_bytes'] - opt['exact_bytes'],
                            gain_bits=tb['exact_bits'] - opt['exact_bits'])
        if cost:
            rep['today']['objective_bytes'] = tb['objective_bytes']
            rep['today']['gain_objective_bytes'] = tb['objective_bytes'] - opt['objective_bytes']
    if want_r2:
        tb = rep['baselines']['chain']
        rep['r2'] = r2_gain(tb['exact_bits'], opt['exact_bits'], r2_blocks(P=xs[CHAIN]),
                            r2_blocks(P=xs[tuple(opt['orders'])]))
    rep['optimum'] = opt
    rep['wall_s'] = dict(total=time.time() - T0, reprice=w3)
    rep['scores_file'] = os.path.splitext(out)[0] + '.f64'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(rep['scores_file'], 'wb') as f:
        scores.tofile(f)
    json.dump(rep, open(out, 'w'), indent=1)
    md = summary(rep)
    open(os.path.splitext(out)[0] + '.md', 'w').write(md)
    print(md)
    log(f"wrote {out}, {os.path.splitext(out)[0] + '.md'}, {rep['scores_file']}")


def summary(r):
    L = [f"# cm2 orders: {r['text']}", '',
         f"{r['text_bytes']} B under {r['primer'] or 'no primer'} ({r['primer_bytes']} B); "
         f"text sha256 {r['text_sha256'][:16]}. Pool {r['pool'][0]}..{r['pool'][-1]}, 0..3 fixed; "
         f"stage 1 exhaustive over {r['exhaustive_orders'][0]}..{r['exhaustive_orders'][-1]} "
         f"({r['stage1']['tuples']} tuples, {r['stage1']['wall_s']:.1f} s on {r['procs']} processes, "
         f"{r['per_tuple_ms']:.3f} ms per tuple)"
         + (f"; stage 2 greedy forward over {r['forward_orders'][0]}..{r['forward_orders'][-1]} from the top "
            f"{r['stage2']['starts']} ({r['stage2']['tuples']} tuples, {r['stage2']['wall_s']:.1f} s)"
            if 'stage2' in r else '') + '.', '',
         f"**Optimum (exact): {tuple(r['optimum']['orders'])} = {r['optimum']['exact_bytes']} B "
         f"({r['optimum']['exact_bits']} bits, ideal {r['optimum']['ideal_bytes']:.3f} B).**"]
    if 'today' in r:
        L.append(f"Today {tuple(r['today']['orders'])}: {r['today']['exact_bytes']} B; gain "
                 f"{r['today']['gain_bytes']} B ({r['today']['gain_bits']} bits).")
    if r.get('order_cost_bytes'):
        L.append(f"Objective: {r['objective']}; the optimum {r['optimum']['objective_bytes']} B"
                 + (f", today's {r['today']['objective_bytes']} B (gain {r['today']['gain_objective_bytes']} B)"
                    if 'today' in r and 'objective_bytes' in r['today'] else '') + '.')
    if 'r2' in r:
        L.append(r['r2']['line'])
    L += ['', '| rank (ideal) | orders | ideal B | exact B | exact bits |', '|---|---|---|---|---|']
    for x in r['repriced']:
        L.append(f"| {x['rank_ideal']} | {tuple(x['orders'])} | {x['ideal_bytes']:.3f} | {x['exact_bytes']} | "
                 f"{x['exact_bits']} |")
    L += ['', 'Baselines: ' + '; '.join(f"{k} {tuple(v['orders'])} ideal {v['ideal_bytes']:.3f} B, exact "
                                       f"{v['exact_bytes']} B" for k, v in r['baselines'].items()),
          '', 'Dropping one of 0..3 at the ideal optimum: ' + ', '.join(
              f"{d['order']}: {d['cost_bytes']:+.1f} B" for d in r['drop']), '']
    if 'stage2' in r:
        s1 = r['stage1']['top'][0]
        L.append(f"Stage 1 best {tuple(s1['orders'])} {s1['ideal_bytes']:.3f} B; stage 2 best "
                 f"{tuple(min(r['stage2']['runs'], key=lambda x: x['end_ideal_bytes'])['end'])} "
                 f"{min(x['end_ideal_bytes'] for x in r['stage2']['runs']):.3f} B; starts that took a higher order: "
                 f"{sum(1 for x in r['stage2']['runs'] if x['path'])} of {r['stage2']['starts']}.")
    for x in r.get('stage3', {}).get('rounds', []):
        L.append(f"Stage 3, held {tuple(x['held'])}: the exhaustive range's best {tuple(x['exhaustive_best'])} "
                 f"{x['exhaustive_best_ideal_bytes']:.3f} B; after the forward pass {tuple(x['best'])} "
                 f"{x['best_ideal_bytes']:.3f} B ({x['wall_s']:.1f} s).")
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    main()
