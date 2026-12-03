#!/bin/bash
# measure/e049_truth_lines/run_all.sh: the variants one after another (one heavy pool at a time),
# each with its own log under OUT/logs/, then the score and the tables. Run from the tree's root,
# in the background with its log:
#
#   measure/e049_truth_lines/run_all.sh [NAME ...] > scratch/e049-truth-lines/logs/run_all.log 2>&1 &
#
# Without names: check, then V0 V1 V2c V2m V2y V3c V3m V3y V1asis. A variant whose tiles cache exists is
# skipped (a variant is measured once; remove its folder to measure it again). WORKERS (default 8).
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT" || exit 2
MAIN="$(dirname "$(git -C "$ROOT" rev-parse --path-format=absolute --git-common-dir)")"
PY=${PY:-$MAIN/env/bin/python}
OUT="$MAIN/scratch/e049-truth-lines"
WORKERS="${WORKERS:-8}"
export PYTHONPATH=src:.
mkdir -p "$OUT/logs"
NAMES=("$@")
if [ ${#NAMES[@]} -eq 0 ]; then
  echo "$(date '+%F %T') check"
  /usr/bin/time -l "$PY" -m measure.e049_truth_lines.run check > "$OUT/logs/check.log" 2>&1 || exit 1
  NAMES=(V0 V1 V2c V2m V2y V3c V3m V3y V1asis)
fi
for N in "${NAMES[@]}"; do
  if [ -e "$OUT/variants/$N/tiles.npz" ]; then
    echo "$(date '+%F %T') $N: tiles cache exists, skipped"; continue
  fi
  echo "$(date '+%F %T') $N: start"
  /usr/bin/time -l "$PY" -m measure.e049_truth_lines.run variant "$N" --workers "$WORKERS" > "$OUT/logs/$N.log" 2>&1
  echo "$(date '+%F %T') $N: exit $?"
done
echo "$(date '+%F %T') score"
/usr/bin/time -l "$PY" -m measure.e049_truth_lines.run score > "$OUT/logs/score.log" 2>&1
echo "$(date '+%F %T') score: exit $?"
"$PY" -m measure.e049_truth_lines.run tables > "$OUT/logs/tables.log" 2>&1
echo "$(date '+%F %T') tables: exit $?"
