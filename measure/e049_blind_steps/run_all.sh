#!/bin/bash
# The batch of measure/e049_blind_steps: for each scan named on the command line (2400-7, 1200-3, ...)
# the blind detector, the interpolating repair, and the comparison with the lab's line list and
# repaired twin.  Run from the repo root, in the background, with a log:
#   measure/e049_blind_steps/run_all.sh 2400-7 2400-1 ... > scratch/e049-blind/logs/run_all.log 2>&1 &
# Reads scratch/typed-11-11/ (the scans and the lab's twins) and scratch/e049/runs/machine-1/ (the lab's
# line lists); writes only under scratch/e049-blind/.  Nothing of the receiver runs.
set -u
cd "$(dirname "$0")/../.." || exit 1
OUT=scratch/e049-blind
LAB_LINES=scratch/e049/runs/machine-1
mkdir -p "$OUT/logs"
PY="env/bin/python"
export PYTHONPATH=src:. OMP_NUM_THREADS=1
for job in "$@"; do
  dpi=${job%-*}; n=${job#*-}
  name="stage5-cmy8-${dpi}-p${n}"
  scan="scratch/typed-11-11/${name}.tiff"
  twin="scratch/typed-11-11/${name}-reinserted.tiff"
  if [ "$job" = "2400-7" ]; then lab="scratch/typed-11-11/dots-2400/reinsert/lines-p7.json"; else lab="${LAB_LINES}/${name}-reinserted.lines.json"; fi
  # the joints' reference columns: the lab's v2 lists of the other pages at the same resolution (the same scanner),
  # the median x of each joint k over them; the v1 list of 2400-p7 places a joint at a wandering cell index instead
  ref=$($PY - "$dpi" "$n" <<'PYEOF'
import json, sys, numpy as np
dpi, n = sys.argv[1], sys.argv[2]
xs = []
for k in range(1, 8):
    if str(k) == n: continue
    try:
        J = json.load(open(f'scratch/e049/runs/machine-1/stage5-cmy8-{dpi}-p{k}-reinserted.lines.json'))['joints']['lines']
        xs.append([j['x_px'] for j in J])
    except Exception:
        pass
m = min(len(x) for x in xs) if xs else 0
print(','.join(f'{np.median([x[i] for x in xs]):.3f}' for i in range(m)))
PYEOF
)
  echo "== $job $(date '+%F %T') scan $scan"
  /usr/bin/time -l $PY measure/e049_blind_steps/blind.py --scan "$scan" --outdir "$OUT" --dump > "$OUT/logs/blind-${dpi}-p${n}.log" 2>&1; echo "   blind rc=$?"
  /usr/bin/time -l $PY measure/e049_blind_steps/repair.py --scan "$scan" --lines "$OUT/${name}.blind.lines.json" --out "$OUT/${name}.blind.tiff" --workers 8 > "$OUT/logs/repair-${dpi}-p${n}.log" 2>&1; echo "   repair rc=$?"
  /usr/bin/time -l $PY measure/e049_blind_steps/compare.py --blind-lines "$OUT/${name}.blind.lines.json" --lab-lines "$lab" --blind-tiff "$OUT/${name}.blind.tiff" --lab-tiff "$twin" --lab-joints-ref "$ref" --out "$OUT/${name}.compare.json" > "$OUT/logs/compare-${dpi}-p${n}.log" 2>&1; echo "   compare rc=$?"
  echo "== $job done $(date '+%F %T')"
done
