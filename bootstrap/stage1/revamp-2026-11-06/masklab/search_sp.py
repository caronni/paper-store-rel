"""Greedy (best-improvement: replace/insert/delete/swap) per spelling, cost =
ideal bits (Fam) + 300/64 bits per char of the tuple's entries. Deterministic."""
import sys
import time
from common import *
from spell import entry_chars

case, sp, NB = sys.argv[1], sys.argv[2], int(sys.argv[3])
data, pr, _ = inputs(case)
subs = list(range(2 ** NB))
F = fam.Fam(data, pr, [bitsel_mask(s) for s in subs], 'cm2', threads=10)
CB = 300 / 64


def cost(seq):
    return F.bits([(s, w) for w, s in enumerate(seq)], 1, 1) + CB * entry_chars(sp, seq)


cur = [0, 1, 3, 7, 15, 63]
best = cost(cur)
t0 = time.time()
while True:
    n = len(cur)
    cands = [cur[:i] + [s] + cur[i + 1:] for i in range(n) for s in subs if s not in cur]
    cands += [cur[:i] + [s] + cur[i:] for i in range(n + 1) for s in subs if s not in cur]
    cands += [cur[:i] + cur[i + 1:] for i in range(n)]
    cands += [cur[:i] + [cur[i + 1], cur[i]] + cur[i + 2:] for i in range(n - 1)]
    sc = min((cost(c), c) for c in cands)
    if sc[0] >= best - 1e-9:
        break
    best, cur = sc
    print('step', cur, round(best, 1), round(time.time() - t0), 's', flush=True)
print('FINAL', case, sp, NB, cur, round(best, 1))
