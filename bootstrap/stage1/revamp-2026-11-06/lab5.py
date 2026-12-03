"""lab5: the two order scans read back and cross-evaluated on the all-applied
a.py: the data sheet's typed total and the R2 payload's bytes under the
chain's tuple, b's optimum and c's optimum.  Usage: lab5.py lab2.py lab4.py"""
import json
import math
import sys
import time
from array import array

exec(open(sys.argv[1]).read().split('masks = json.load')[0])
L4 = open(sys.argv[2]).read()
exec(L4[:L4.index('t, r = build_full(text, D_NEW)')].replace("ORDERS = sys.argv[2] if len(sys.argv) > 2 else '0,1,2,3,4,6'", "ORDERS = '0,1,2,3,4,6'"))
TEXT0 = text          # the all-applied a.py at (0,1,2,3,4,6)
D0 = D_NEW
CPY = (WT / 'stage3/c.py').read_bytes()
B_NEW = open('orders/b_new.py', 'rb').read()

jb = json.load(open('orders/search-b-new.json'))
jc = json.load(open('orders/search-c-new.json'))


def tup_text(t):
    return '(' + ','.join(map(str, t)) + ')'


def a_with(t):
    """the all-applied a.py with the tuple t inline, and its d() text."""
    d = D0.replace('for q in(0,1,2,3,4,6)]', f'for q in{tup_text(t)}]')
    e = len(d) + 1
    a = TEXT0.replace(D0, d).replace(f'c[:{len(D0) + 1}]', f'c[:{e}]')
    assert a.count(f'c[:{e}]') == 1
    return a, d


def typed_total(t):
    a, d = a_with(t)
    _, r = build_full(a, d)
    return r


def r2_bytes(t):
    _, d = a_with(t)
    b_new = (d + '\n').encode() + READER
    x = encode(trace_fn(d)(CPY, b_new))
    return (x.bit_length() + 7) // 8


# ---- b: re-rank the exhaustive table by the typed total with the inline tuple's cost
ex = jb['exhaustive_orders']
f64 = array('d')
f64.frombytes(open(jb['scores_file'] if jb['scores_file'].startswith('/') else 'orders/search-b-new.f64', 'rb').read())
assert len(f64) == 1 << len(ex), (len(f64), len(ex))
base_chars = len(TEXT0) - TEXT0.count('\n')


def est(mask):
    t = (0, 1, 2, 3) + tuple(o for i, o in enumerate(ex) if mask >> i & 1)
    bits = f64[mask]
    G = math.ceil(math.ceil(bits) / 5)
    C = math.ceil(G / 60)
    return base_chars + len(tup_text(t)) - len('(0,1,2,3,4,6)') + G + 4 * C, t, bits


rows = sorted(est(m) for m in range(len(f64)))
print("== b: the reader under the new a.py; exhaustive over", ex[0], "..", ex[-1], f"({len(f64):,} tuples); ideal bits re-ranked by the typed total")
print("   scan's own optimum (bytes):", jb['optimum']['orders'], jb['optimum']['exact_bytes'], 'B; baselines', {k: v.get('exact_bytes') for k, v in jb.get('baselines', {}).items()})
print("   top 8 by the estimated typed total (chars of the inline tuple counted):")
for tot, t, bits in rows[:8]:
    print(f"     {tot}  {t}  ideal {bits:.1f} bits")
tb = rows[0][1]

# ---- c: the scan's optimum in bytes
tc = tuple(jc['optimum']['orders'])
print("\n== c: c.py under the new b.py; pool", jc['pool'][0], "..", jc['pool'][-1], "; optimum", tc, jc['optimum']['exact_bytes'], 'B; baselines', {k: v.get('exact_bytes') for k, v in jc.get('baselines', {}).items()})
print("   top 5:", [(tuple(r['orders']), r.get('exact_bytes')) for r in jc['repriced'][:5]])
print("   dropping one of 0..3 at the optimum (ideal B):", jc.get('drop'))

# ---- the cross table, exact
print("\n== exact cross-evaluation on the all-applied a.py")
print(f"{'tuple':40} {'data sheet typed':>17} {'glyphs/lines':>13} {'R2 payload B':>13}")
for name, t in (("chain (0,1,2,3,4,6)", (0, 1, 2, 3, 4, 6)), ("b's optimum " + tup_text(tb), tb), ("c's optimum " + tup_text(tc), tc)):
    r = typed_total(t)
    rb = r2_bytes(t)
    print(f"{name:40} {r['total']:>17} {str(r['glyphs']) + '/' + str(r['data_lines']):>13} {rb:>13}   (rt {r['rt']})")
