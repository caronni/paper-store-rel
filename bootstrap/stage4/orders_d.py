"""orders_d.py -- the cm2 orders for d.py, the stage-4 packer's front end to the
order search (the ruling of 2026-11-03: the payload header carries the
orders; the owner, the same day: the exhaustive search, not the greedy
elimination, which misses).

THE SEARCH (the default): the pool read off d.py by typed/orders_pool.py's
rule (every order 0..K, K the largest k <= 40 at which 0.5 % or more of
d.py's positions have a k-byte context seen earlier; orders_pool.table),
then typed/orders_search.py run on d.py cold over that pool (imported and
driven through its main(), its code not copied): 0..3 fixed; every
ascending subset of the pool's lowest E orders above 3 (default 17) scored
in ideal bits with typed/evx.py, exact integer counts; the higher orders
added by a greedy forward pass from the top 32, then the alternation (the
best tuple's higher orders held, the lower E exhaustive again, the forward
pass again) until the best repeats; the top 20 re-priced exactly with
typed/cm2_enc.encode on a pool of workers.  The winner is the re-priced
tuple with the least objective (below; choose()).  The search's own record
lands beside orders.json (orders-search.json, .md, .f64).

THE CHOICE AND ITS TIES (since 2026-11-09, choose(); the owner's ruling of
2026-11-08 evening, "stage 4 always the optimum": a tie is not an
improvement).  Among the re-priced tuples (the candidates) the least
objective is found; the incumbent is the tuple of the record in --out
(build/stage4/orders.json) when it is among the candidates.  A tuple
replaces the incumbent only on a strictly smaller objective; when the
incumbent ties the least objective, it stays, so a rerun at an identical
size packs the same payload bytes and the same stage-4 pages.  Without an
incumbent (no record, or its tuple not among the candidates), the tied
tuples go to the fewer orders, then the lower ideal.  orders_search.py's
own optimum (ties to the lower ideal of the objective) stays in its record;
orders.json's 'choice' names the incumbent, the least objective and why
the winner won.  Before 2026-11-09 the tie went to the lower ideal: under
the objective at 1 B per order the record's 9-order winner of 2026-11-08,
(0, 1, 2, 3, 5, 8, 12, 16, 35), and the 8-order (0, 1, 2, 3, 5, 8, 12, 16)
tie at 3,913 B, and that rule would have re-packed the payload with the
8-order tuple at an identical size.

THE OBJECTIVE (since 2026-11-09, card 22 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding S9): the payload's header
spends 1 byte on each order (pack_d.LAYOUT), so the objective is the cm2
bytes of d.py plus --order-cost bytes per order, default 1
(HEADER_BYTES_PER_ORDER), in every ranking of the search
(orders_search.py --order-cost) and in the elimination: a tuple with fewer
orders and a slightly larger cm2 block can win.  --order-cost 0 is the
objective before 2026-11-09 (the cm2 bytes alone), for the records of
2026-11-03 and 2026-11-08.  The owner's ruling of 2026-11-08 evening: stage
4 takes the optimum always, without asking; e2e_d.py all runs this step
before pack_d.py, which packs orders.json's tuple, so the next pack adopts
it with no hand step.  --dry-run reads d.py and the pool and prints the
search's command line, the objective and, from the orders-search.json on
disk, the tuple the record gives under it (orders_search.rerank); it runs
no search and writes nothing; since 2026-11-09 it also prints what choose()
would decide on that record's candidates against orders.json's tuple
(kept, or replaced and why).

THE ELIMINATION (--greedy, for the record): the owner's backward
elimination of 2026-11-02: start from all of the orders 0..32; encode d.py
cold with every candidate that has one order dropped, on a pool of 8
workers; drop the order whose removal helps most (on a tie, the lowest
order); stop when every removal costs (a removal that leaves the size equal
is taken); the path with the sizes and the per-order deltas, the removals
of 2 B or less marked inconsequential.  At --order-cost 0 it finds (0, 1,
2, 3, 5, 8, 13, 16) on this d.py, 4 B above the search's winner (2026-11-03).

THE RECORD, build/stage4/orders.json: orders (the winner, ascending),
cm2_bytes (d.py cold at them, cm2_enc.encode re-run here), since
2026-11-09 order_cost_bytes, objective_bytes (cm2_bytes plus that per
order) and objective (absent from a record made before), d_py (path,
bytes, sha256 of the d.py it ran on; pack_d refuses a record whose sha256 is
not the d.py it packs), method ('search' or 'greedy'), start (the orders
the method starts from: the pool, or 0..32), rule, workers, wall_s, python;
the search adds 'search' (the pool and its rule, the exhaustive and the
forward orders, the stages' tuple counts and walls, the top tuples with
ideal and exact bytes, the baselines, the drops of 0..3, the search file)
and since 2026-11-09 'choice' (choose(): the rule, the incumbent, the
least objective, the tuples tied at it, the winner and why; the
elimination, --greedy, writes its own winner and no choice);
the elimination adds 'path' (one row per tuple: orders, size, the order
dropped to reach it, deltas_when_dropped and inconsequential_le_2B, the
deltas in the objective; objective_bytes per row since 2026-11-09).

  PYTHONPATH=src:. env/bin/python bootstrap/stage4/orders_d.py [--d PATH] [--out PATH]
      [--workers N] [--exhaustive E] [--pool LIST] [--greedy] [--order-cost B] [--dry-run]
The search takes about 40 s on 8 processes for this d.py (ESTIMATE, the
owner's brief of 2026-11-03). MEASURED: 67.4 s on 2026-11-08, 24.5 s on
2026-11-09 (the cold run, build/stage4/stage4.json's orders step). The elimination about 3 min (MEASURED
2026-11-03, 180 to 188 s).
"""
import hashlib
import json
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'bootstrap', 'typed'))
sys.path.insert(0, os.path.join(ROOT, 'bootstrap'))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import cm2_enc        # noqa: E402
import orders_pool    # noqa: E402
import orders_search  # noqa: E402

OUT = os.path.join(ROOT, 'bootstrap', 'build', 'stage4')
START = tuple(range(33))
INCONSEQUENTIAL = 2
EXHAUSTIVE = 17
HEADER_BYTES_PER_ORDER = 1   # pack_d.LAYOUT: 1 byte n, then n bytes of orders (the ruling of 2026-11-03)
OBJECTIVE = ('the cm2 bytes of d.py cold plus %d B per order (the payload header carries each order in one '
             'byte; card 22 of PIPELINE-REVIEW-2026-11-08.md, 2026-11-09)')
POOL_RULE = ('every order 0..K, K the largest k in 1..%d at which %.1f %% or more of d.py\'s positions have a '
             'k-byte context seen earlier (typed/orders_pool.py, table and RULE)'
             % (orders_pool.KMAX, 100 * orders_pool.RULE))
RULE_SEARCH = ('typed/orders_search.py on d.py cold, no primer, over the pool read off d.py: 0..3 fixed, every ascending '
               'subset of the lowest %s orders above 3 scored in ideal bits (typed/evx.py, exact counts), the higher '
               'orders added by a greedy forward pass from the top 32 and the alternation after, the top 20 re-priced '
               'exactly with typed/cm2_enc.encode; the winner the fewest exact bytes (ties: since 2026-11-09 by '
               'choose(), CHOICE_RULE; the lower ideal before)')
RULE_COST = ('; since 2026-11-09 every ranking by the objective, %s, the winner the least of it (ties by '
             'choose(), CHOICE_RULE)')
CHOICE_RULE = ('since 2026-11-09 (the owner, 2026-11-08 evening: stage 4 always the optimum; a tie is no '
               'improvement): a re-priced tuple replaces the incumbent (the tuple of orders.json, when it is among '
               'the candidates) only on a strictly smaller objective; on a tie the incumbent stays; without an '
               'incumbent the tied tuples go to the fewer orders, then the lower ideal')
RULE = ('backward elimination from the orders 0..32: d.py cold, no primer, every one-order removal tried, the one that '
        'helps most dropped (ties: the lowest order), stop when every removal costs')
TEXT = b''


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--d', metavar='PATH', default=os.path.join(OUT, 'd.py'), help='default %(default)s')
    p.add_argument('--out', metavar='PATH', default=os.path.join(OUT, 'orders.json'), help='default %(default)s')
    p.add_argument('--workers', default='8', help='default %(default)s')
    p.add_argument('--exhaustive', metavar='E', default=str(EXHAUSTIVE), help='default %(default)s')
    p.add_argument('--pool', metavar='LIST', help="e.g. 0-24 or 0,1,2,3,5,8; default pool_of the text")
    p.add_argument('--greedy', action='store_true', help='the elimination, for the record')
    p.add_argument('--order-cost', metavar='B', default=str(HEADER_BYTES_PER_ORDER),
                   help='bytes per order in the objective (0: the cm2 bytes alone, before 2026-11-09); default %(default)s')
    p.add_argument('--dry-run', action='store_true', help='print what the search would run and what the record gives; '
                   'no search, nothing written')
    return p


def init(text):
    global TEXT
    TEXT = text


def size(orders):
    return len(cm2_enc.encode(TEXT, b'', tuple(orders)))


def pool_of(text):
    """The pool read off text cold by orders_pool's rule: (the orders 0..K, the table's rows)."""
    rows = orders_pool.table(text, b'')
    return list(range(max([k for k, _, f in rows if f >= orders_pool.RULE], default=3) + 1)), rows


def search_argv(path, pool, exhaustive, workers, out, cost):
    """orders_search.py's command line for d.py at path (the cost flag only when it is not 0, so cost 0 is
    the command line before 2026-11-09)."""
    return (['orders_search.py', path, '--pool', ','.join(map(str, pool)), '--exhaustive', str(exhaustive),
             '--procs', str(workers), '--out', out] + (['--order-cost', str(cost)] if cost else []))


def choose(rows, cost=HEADER_BYTES_PER_ORDER, incumbent=None):
    """The winner among the re-priced rows (orders, exact_bytes, ideal_bytes) by CHOICE_RULE: the least
    objective; on a tie the incumbent (a tuple, kept only when it is among rows), else the fewer orders,
    then the lower ideal.  -> (the row, the record's 'choice' block)."""
    f = lambda r: objective(r['orders'], r['exact_bytes'], cost)  # noqa: E731
    least = min(f(r) for r in rows)
    tied = [r for r in rows if f(r) == least]
    inc = tuple(incumbent) if incumbent else None
    inc_row = next((r for r in rows if tuple(r['orders']) == inc), None) if inc else None
    if inc_row is not None and f(inc_row) == least:
        win, why = inc_row, 'kept: the incumbent ties the least objective (%d B), a tie is no improvement' % least
    else:
        win = min(tied, key=lambda r: (len(r['orders']), r['ideal_bytes']))
        if inc_row is not None:
            why = 'replaced: %s at %d B, strictly under the incumbent\'s %d B' % (tuple(win['orders']), least,
                                                                                 f(inc_row))
        else:
            why = (('no incumbent among the candidates (%s)' % (inc,) if inc else 'no incumbent') +
                   ': the least objective %d B, %d tuple(s) at it, the fewer orders, then the lower ideal' %
                   (least, len(tied)))
    return win, {'rule': CHOICE_RULE, 'incumbent': list(inc) if inc else None,
                 'incumbent_among_candidates': inc_row is not None, 'order_cost_bytes': cost,
                 'least_objective_bytes': least, 'tied': [list(r['orders']) for r in tied],
                 'winner': list(win['orders']), 'why': why}


def incumbent_of(out):
    """The tuple of the record at out (orders.json), or None when there is none."""
    try:
        with open(out) as f:
            o = json.load(f).get('orders')
    except (OSError, ValueError, AttributeError):
        return None
    return tuple(o) if o else None


def search(path, workers=8, exhaustive=EXHAUSTIVE, pool=None, out=None, cost=HEADER_BYTES_PER_ORDER, incumbent=None):
    """orders_search.py's run on the file at path, cold, over pool (default: pool_of the text), written to out
    (default: orders-search.json beside orders.json), ranked by the objective at cost bytes per order, the
    winner by choose() against incumbent (since 2026-11-09); (the winner, its exact bytes, the search block
    with its 'choice', the report)."""
    text = open(path, 'rb').read()
    rows = None
    if pool is None:
        pool, rows = pool_of(text)
    out = out or os.path.join(OUT, 'orders-search.json')
    argv = sys.argv
    sys.argv = search_argv(path, pool, exhaustive, workers, out, cost)
    try:
        orders_search.main()
    finally:
        sys.argv = argv
    rep = json.load(open(out))
    assert rep['text_sha256'] == hashlib.sha256(text).hexdigest() and rep['primer_bytes'] == 0
    assert rep.get('order_cost_bytes', 0) == cost, ('orders_d: the search ran at another order cost', rep.get('order_cost_bytes'))
    opt, choice = choose(rep['repriced'], cost, incumbent)
    choice['search_optimum'] = list(rep['optimum']['orders'])
    block = {'pool': pool, 'pool_rule': POOL_RULE,
             'pool_table': None if rows is None else [{'k': k, 'fraction': round(f, 6)} for k, _, f in rows],
             'exhaustive_width': exhaustive, 'exhaustive_orders': rep['exhaustive_orders'],
             'forward_orders': rep['forward_orders'],
             'stage1': {k: rep['stage1'][k] for k in ('tuples', 'wall_s')},
             'stage2': {k: rep['stage2'][k] for k in ('starts', 'tuples', 'wall_s')} if 'stage2' in rep else None,
             'stage3': [{k: r[k] for k in ('held', 'best', 'best_ideal_bytes', 'wall_s')}
                        for r in rep.get('stage3', {}).get('rounds', [])],
             'top': [{k: r[k] for k in ('orders', 'rank_ideal', 'ideal_bytes', 'exact_bytes', 'objective_bytes') if k in r}
                     for r in rep['repriced']],
             'top_ideal': rep['top'][0], 'baselines': rep['baselines'], 'drop': rep['drop'],
             'wall_s': rep['wall_s'], 'per_tuple_ms': rep['per_tuple_ms'], 'file': out, 'choice': choice}
    return tuple(opt['orders']), opt['exact_bytes'], block, rep


def objective(orders, cm2_bytes, cost=HEADER_BYTES_PER_ORDER):
    """The objective in bytes: cm2_bytes + cost per order (orders_search.objective; the header's byte per order)."""
    return orders_search.objective(orders, cm2_bytes, cost)


def greedy(text, workers=8, log=print, cost=0):
    """(winner, its cm2 size, path) by the elimination's rule above, the removals judged by the objective at
    cost bytes per order (cost 0: the cm2 bytes alone, the elimination of 2026-11-02)."""
    cur = list(START)
    with Pool(workers, initializer=init, initargs=(text,)) as pool:
        s = pool.apply(size, (cur,))
        f = objective(cur, s, cost)
        path = [{'orders': cur[:], 'size': s}]
        if cost:
            path[-1]['objective_bytes'] = f
        log('orders_d: start %d orders: %d B' % (len(cur), s))
        while len(cur) > 1:
            cands = [[o for o in cur if o != drop] for drop in cur]
            sizes = pool.map(size, cands, chunksize=1)
            # (the objective without it, the order dropped, the cm2 size without it); one order fewer each
            table = sorted((objective(c, n, cost), o, n) for c, n, o in zip(cands, sizes, cur))
            deltas = {o: g - f for g, o, _ in table}
            path[-1].update({'deltas_when_dropped': deltas,
                             'inconsequential_le_2B': [o for g, o, _ in table if g - f <= INCONSEQUENTIAL]})
            best_g, best_o, best_n = table[0]
            log('orders_d: %d orders, %d B: drop -> %s' % (len(cur), s, deltas))
            if best_g > f:
                log('orders_d: stop: every removal costs; best removal +%d (%d)' % (best_g - f, best_o))
                break
            cur.remove(best_o)
            s, f = best_n, best_g
            path.append({'orders': cur[:], 'size': s, 'dropped': best_o})
            if cost:
                path[-1]['objective_bytes'] = f
            log('orders_d:   dropped %d -> %d orders, %d B' % (best_o, len(cur), s))
    return tuple(cur), s, path


def dry_run(dpy, out, workers, exhaustive, pool, cost, log=print):
    """--dry-run: what the search would run, and what the record on disk gives under the objective; no search,
    nothing written.  -> the lines printed."""
    text = open(dpy, 'rb').read()
    if pool is None:
        pool, _ = pool_of(text)
    sj = os.path.join(os.path.dirname(out), 'orders-search.json')
    L = ['orders_d --dry-run: d.py %s (%s B, sha256 %s)' % (dpy, format(len(text), ','), hashlib.sha256(text).hexdigest()[:16]),
         'orders_d --dry-run: objective: ' + OBJECTIVE % cost,
         'orders_d --dry-run: would run ' + ' '.join(search_argv(dpy, pool, exhaustive, workers, sj, cost)),
         'orders_d --dry-run: would write %s and %s (.md, .f64 beside it); then pack_d.py packs its tuple' % (out, sj)]
    try:
        cur = json.load(open(out))
    except (OSError, ValueError):
        cur = None
    if cur:
        same = (cur.get('d_py') or {}).get('sha256') == hashlib.sha256(text).hexdigest()
        L.append('orders_d --dry-run: %s now: %s, cm2 %s B, order cost %s B (%s), %s' % (
            out, tuple(cur.get('orders') or ()), cur.get('cm2_bytes'), cur.get('order_cost_bytes', 0),
            'made under this objective' if cur.get('order_cost_bytes', 0) == cost else 'made under another objective',
            'of this d.py' if same else 'of another d.py'))
    try:
        rep = json.load(open(sj))
    except (OSError, ValueError):
        rep = None
    if rep and rep.get('text_sha256') == hashlib.sha256(text).hexdigest():
        rr = orders_search.rerank(rep, cost, os.path.splitext(sj)[0] + '.f64')
        b, o = rr['repriced_best'], rr['recorded_optimum']
        L.append('orders_d --dry-run: the record %s under the objective: the re-priced best by the lower ideal on a '
                 'tie (orders_search.rerank) %s, %d B + %d = %d B (ideal %.3f B); its own optimum %s, %d B + %d = %d B' % (
                     sj, tuple(b['orders']), b['exact_bytes'], len(b['orders']) * cost, b['objective_bytes'],
                     b['ideal_objective_bytes'], tuple(o['orders']), o['exact_bytes'], len(o['orders']) * cost,
                     o['objective_bytes']))
        inc = tuple(cur.get('orders') or ()) if cur else None
        win, ch = choose(rep['repriced'], cost, inc)
        L.append('orders_d --dry-run: the choice on the record\'s %d candidates against %s\'s tuple %s: %s; the '
                 'winner %s (%s)' % (len(rep['repriced']), os.path.basename(out), inc, ch['why'],
                                     tuple(win['orders']), CHOICE_RULE))
        if 'stage1_best' in rr:
            s = rr['stage1_best']
            L.append('orders_d --dry-run: stage 1 of the record, every subset of %d..%d: the best %s, ideal %.3f B, '
                     'objective %.3f B' % (rep['exhaustive_orders'][0], rep['exhaustive_orders'][-1],
                                           tuple(s['orders']), s['ideal_bytes'], s['ideal_objective_bytes']))
        if 'forward_largest_step_gain_bytes' in rr:
            L.append('orders_d --dry-run: the record\'s forward pass: %d steps, the largest ideal gain of one order '
                     '%.3f B' % (rr['forward_steps'], rr['forward_largest_step_gain_bytes']))
    elif rep:
        L.append('orders_d --dry-run: %s is of another d.py; the record gives nothing' % sj)
    for x in L:
        log(x)
    return L


def main():
    a = cli.parse(flags())
    dpy = os.path.abspath(a.d)
    out = os.path.abspath(a.out)
    workers = int(a.workers)
    cost = int(a.order_cost)
    if a.dry_run:
        dry_run(dpy, out, workers, int(a.exhaustive), orders_search.parse_pool(a.pool) if a.pool else None, cost,
                lambda m: print(m, flush=True))
        return
    text = open(dpy, 'rb').read()
    t0 = time.time()
    if a.greedy:
        win, s, path = greedy(text, workers, lambda m: print(m, flush=True), cost)
        more = {'method': 'greedy', 'start': list(START), 'rule': RULE + (RULE_COST % (OBJECTIVE % cost) if cost else ''),
                'inconsequential': 'a removal of %d B or less' % INCONSEQUENTIAL, 'path': path}
    else:
        exhaustive = int(a.exhaustive)
        pool = orders_search.parse_pool(a.pool) if a.pool else None
        win, s, block, _ = search(dpy, workers, exhaustive, pool,
                                  os.path.join(os.path.dirname(out), 'orders-search.json'), cost,
                                  incumbent_of(out))     # read before orders.json is rewritten (since 2026-11-09)
        more = {'method': 'search', 'start': block['pool'],
                'rule': RULE_SEARCH % exhaustive + (RULE_COST % (OBJECTIVE % cost) if cost else ''), 'search': block,
                'choice': block.pop('choice')}
    assert list(win) == sorted(set(win)) and 0 < len(win) < 256 and max(win) < 256
    exact = len(cm2_enc.encode(text, b'', win))
    assert exact == s, 'orders_d: d.py cold at %s is %d B, the method said %d B' % (win, exact, s)
    rec = dict({'orders': list(win), 'cm2_bytes': s,
                'd_py': {'path': dpy, 'bytes': len(text), 'sha256': hashlib.sha256(text).hexdigest()}},
               workers=workers, **more)
    if cost:
        rec.update(order_cost_bytes=cost, objective_bytes=objective(win, s, cost), objective=OBJECTIVE % cost)
    rec.update(wall_s=round(time.time() - t0, 1), python=sys.version.split()[0])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w') as f:
        f.write(json.dumps(rec, indent=1) + '\n')
    print('orders_d: %s: the orders %s, d.py cold %s B%s; wall %s s; %s' % (
        rec['method'], ', '.join(map(str, win)), format(s, ','),
        ' (objective %s B at %d B per order)' % (format(rec['objective_bytes'], ','), cost) if cost else '',
        rec['wall_s'], out), flush=True)


if __name__ == '__main__':
    main()
