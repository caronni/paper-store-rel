"""verify_cm2x.py -- cm2x.c against cm2h.c (orders <= 16) and the exact encoder
typed/cm2_enc.py (orders > 16), and its speed against cm2h.c (2026-11-03).
Writes build/typed/orders/verify_cm2x.json.
Usage: PYTHONPATH=src:. python bootstrap/typed/verify_cm2x.py [--seed 1]"""
import json
import os
import random
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)   # bootstrap/
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'stage3', 'lab'))   # ev.py, the old scorer
import ev            # noqa: E402
import evx           # noqa: E402
import cm2_enc       # noqa: E402
from orders_pool import texts   # noqa: E402

OUT = os.path.join(ROOT, 'build', 'typed', 'orders', 'verify_cm2x.json')


def rnd_tuple(rng, lo, hi, fixed=(0, 1, 2, 3), kmin=1, kmax=6):
    k = rng.randint(kmin, kmax)
    return tuple(sorted(set(fixed) | set(rng.sample(range(lo, hi + 1), k))))


def exact(args):
    name, orders = args
    t = texts()[name]
    t0 = time.time()
    n = len(cm2_enc.encode(t['text'], t['primer'], orders))
    return name, orders, n, time.time() - t0


def main():
    seed = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 1
    rng = random.Random(seed)
    T = texts()
    X = {k: evx.Text(v['text'], v['primer'], 40) for k, v in T.items()}
    rep = dict(seed=seed)
    # 1. orders <= 16 against cm2h: 50 random ascending tuples (30 on d, 10 on b, 10 on c),
    #    plus 20 tuples that drop some of 0..3 or are not ascending (d)
    low, worst = [], 0.0
    jobs = [('d', rnd_tuple(rng, 4, 16)) for _ in range(30)] + [('b', rnd_tuple(rng, 4, 16)) for _ in range(10)] \
        + [('c', rnd_tuple(rng, 4, 16)) for _ in range(10)]
    odd = []
    for _ in range(20):
        o = list(rnd_tuple(rng, 0, 16, fixed=(), kmin=2, kmax=8))
        rng.shuffle(o)
        odd.append(('d', tuple(o)))
    for name, o in jobs + odd:
        t = T[name]
        h = ev.Handle(len(t['text']) + len(t['primer']) + 64, o)
        a = h.bits(t['text'], t['primer'])
        b = X[name].bits(o)
        c = X[name].bits_direct(o)
        e = X[name].bits_exactsum(o)
        r = abs(a - b) / a
        worst = max(worst, r)
        low.append(dict(text=name, orders=o, cm2h=a, cm2x=b, cm2x_exactsum=e, cm2x_direct=c, rel=r,
                        identical=(a == e == c)))
        del h
    rep['le16'] = dict(n=len(low), n_ascending=len(jobs), n_other=len(odd), worst_rel=worst,
                       all_identical=all(x['identical'] for x in low), rows=low)
    print(f"orders <= 16: {len(low)} tuples ({len(jobs)} ascending, {len(odd)} shuffled/partial), "
          f"cm2x.bits worst relative difference {worst:.3g}; bits_exactsum and bits_direct bit-identical to cm2h: "
          f"{rep['le16']['all_identical']}")
    # 2. orders in 17..32 against the exact encoder: 16 on d, 2 on b, 2 on c
    hi = [('d', rnd_tuple(rng, 17, 32, fixed=(0, 1, 2, 3) + tuple(rng.sample(range(4, 17), rng.randint(0, 4))),
                          kmax=4)) for _ in range(16)]
    hi += [('b', rnd_tuple(rng, 17, 32, kmax=3)) for _ in range(2)] + [('c', rnd_tuple(rng, 17, 32, kmax=3)) for _ in range(2)]
    with Pool(8) as p:
        ex = p.map(exact, hi)
    rows, wd = [], 0.0
    for (name, o, n, dt) in ex:
        b = X[name].bits(o)
        c = X[name].bits_direct(o)
        rows.append(dict(text=name, orders=o, exact=n, ideal_bytes=b / 8,
                         direct_equal=(c == X[name].bits_exactsum(o) and abs(b - c) / c < 1e-12),
                         diff=n - b / 8, encode_s=round(dt, 2)))
        wd = max(wd, abs(n - b / 8))
    rep['gt16'] = dict(n=len(rows), worst_abs_diff_bytes=wd, all_direct_equal=all(r['direct_equal'] for r in rows),
                       rows=rows)
    print(f"orders 17..32: {len(rows)} tuples, worst |exact - ideal/8| {wd:.3f} B, "
          f"exactsum == direct and bits within 1e-12: {rep['gt16']['all_direct_equal']}")
    for r in rows:
        print(f"  {r['text']} {r['orders']}: exact {r['exact']} ideal {r['ideal_bytes']:.3f} diff {r['diff']:+.3f}")
    # 3. speed on c.py under b.py
    t = T['c']
    sp = []
    for o in [(0, 1, 2, 3, 4, 6), (0, 1, 2, 3, 5, 8, 13, 16), tuple(range(17))]:
        h = ev.Handle(len(t['text']) + len(t['primer']) + 64, o)
        h.bits(t['text'], t['primer'])
        n = 3
        t0 = time.time()
        for _ in range(n):
            a = h.bits(t['text'], t['primer'])
        th = (time.time() - t0) / n
        del h
        xt = evx.Text(t['text'], t['primer'], 40)
        t0 = time.time()
        b0 = xt.bits(o)
        cold = time.time() - t0
        n2 = 50
        t0 = time.time()
        for _ in range(n2):
            b = xt.bits(o)
        tx = (time.time() - t0) / n2
        t0 = time.time()
        c = xt.bits_direct(o)
        td = time.time() - t0
        sp.append(dict(orders=o, cm2h_s=th, cm2x_s=tx, cm2x_first_s=cold, cm2x_direct_s=td, speedup=th / tx,
                       equal=(a == c == xt.bits_exactsum(o) and abs(a - b) / a < 1e-12 and b == b0)))
        print(f"  c.py at {o}: cm2h {1000 * th:.1f} ms, cm2x {1000 * tx:.2f} ms (x{th / tx:.0f}; first call with the "
              f"build {1000 * cold:.1f} ms), cm2x direct {1000 * td:.1f} ms, equal {sp[-1]['equal']}")
    rep['speed_c'] = sp
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(rep, open(OUT, 'w'), indent=1)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
