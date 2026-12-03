#!/bin/sh
# M0: the four lattice arms on the forty stored windows of page 7 (STEP-TERMS-PLAN section 6).
# Two processes (windows 0-19 and 20-39), one thread each, logs and window records under
# scratch/e049-lattice-arms/.  Windows already written are skipped (delete one to redo it).
# Then the aggregate: measure/e049_lattice_arms/results.json and table.md.
set -e
TREE=$(cd "$(dirname "$0")/../.." && pwd)
MAIN="$(dirname "$(git -C "$TREE" rev-parse --path-format=absolute --git-common-dir)")"
PY=${PY:-$MAIN/env/bin/python}
OUT="$TREE/scratch/e049-lattice-arms"
mkdir -p "$OUT/logs" "$OUT/windows"
cd "$TREE"
# the receiver's code from a snapshot of the committed tree (other builders edit the shared one)
SNAP="$OUT/src_head"
if [ ! -d "$SNAP/src/holo" ]; then mkdir -p "$SNAP" && git archive HEAD src/holo | tar -x -C "$SNAP"; fi
git rev-parse HEAD > "$OUT/logs/head.txt"
export ARMS_SRC="$SNAP/src"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH="$ARMS_SRC:."
date '+start %F %T' > "$OUT/logs/run.txt"
/usr/bin/time -l $PY measure/e049_lattice_arms/window_arms.py 0 20 > "$OUT/logs/a.txt" 2>&1 &
A=$!
/usr/bin/time -l $PY measure/e049_lattice_arms/window_arms.py 20 40 > "$OUT/logs/b.txt" 2>&1 &
B=$!
wait $A; wait $B
date '+end %F %T' >> "$OUT/logs/run.txt"
$PY measure/e049_lattice_arms/aggregate.py >> "$OUT/logs/run.txt" 2>&1
date '+aggregated %F %T' >> "$OUT/logs/run.txt"
# the diagnostic beside arm (4): the annulus centre by zoom alone
date '+diag start %F %T' >> "$OUT/logs/run.txt"
$PY measure/e049_lattice_arms/diag_zoom.py 0 20 > "$OUT/logs/diag_a.txt" 2>&1 &
A=$!
$PY measure/e049_lattice_arms/diag_zoom.py 20 40 > "$OUT/logs/diag_b.txt" 2>&1 &
B=$!
wait $A; wait $B
date '+diag end %F %T' >> "$OUT/logs/run.txt"
$PY measure/e049_lattice_arms/aggregate.py > "$OUT/logs/aggregate.txt" 2>&1
