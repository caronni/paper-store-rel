"""ldpc_replay.py -- can c.py regenerate r0547 from its seed instead of
carrying LDPC_TABLE?  Replays paperholo.ldpc._draw_h_blocks (restart 0) with
the pure-Python mirror paperholo.keystream_ref and records, per info column
block, how many drawn (rows, shifts) attempts were rejected before the
accepted one, and whether the accepted draw is the frozen
src/holo/core/ldpc/data/r0547.json's.  Read-only on the tree; writes
build/stage3-revamp/shape/ldpc_replay.json.

  cd bootstrap/.. && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/ldpc_replay.py
"""
import json
from pathlib import Path

from paperholo.keystream_ref import GeneratorRef, philox_key

BOOT = Path(__file__).resolve().parents[3]
ROOT = BOOT.parent
OUT = BOOT / "build" / "stage3-revamp" / "shape"
J = json.loads((ROOT / "src/holo/core/ldpc/data/r0547.json").read_text())
seed, label = b"ldpc-v1/r0547", b"eira-H/restart0"
key = philox_key(seed, label)
g = GeneratorRef(key)
m = 1856
pi = list(range(m))
for i in range(m - 1, 0, -1):
    j = g.integers(0, i + 1)
    pi[i], pi[j] = pi[j], pi[i]
pi_ok = pi == J["pi"]
cols = [(r, s) for r, s in zip(J["heavy_rows"], J["heavy_shifts"])] + \
       [(r, s) for r, s in zip(J["light_rows"], J["light_shifts"])]
skips, ok, unsorted_eq = [], True, []
for rows, shifts in cols:
    d, n = len(rows), 0
    while True:
        R = g.integers(0, 29, d)
        S = g.integers(0, 64, d)
        P = sorted(zip(R, S))
        if [p[0] for p in P] == list(rows) and [p[1] for p in P] == list(shifts):
            unsorted_eq.append(list(R) == list(rows))
            break
        n += 1
        if n > 10000:
            ok = False
            break
    skips.append(n)
    if not ok:
        break
rec = dict(seed=seed.decode(), label=label.decode(), philox_key_hex="%032x" % key, pi_matches_frozen=pi_ok,
           columns=len(cols), skips=skips, all_columns_found=ok, sum_skips=sum(skips), max_skip=max(skips),
           accepted_draw_already_sorted=sum(unsorted_eq))
(OUT / "ldpc_replay.json").write_text(json.dumps(rec, indent=1) + "\n")
print(json.dumps(rec))
