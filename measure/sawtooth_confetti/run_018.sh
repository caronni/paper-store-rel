#!/bin/sh
# One run of experiment 018's confetti: run_018.sh NAME SCAN DPI
#   Variant h: the branch's HEAD deb93250 (no joint acceptance; the command's one way of working),
#   frozen by `git archive` under the session's scratchpad, --workers 8, with the legacy reference
#   L:c3-r0550@2240x1536 (k = 3: the K cell of 3 dots of experiment 018's job manifest).
# Writes under scratch/sawtooth-confetti/runs/NAME/h/ as run_one.sh does; the command's working
# folder (the scan's planes while it is read) is under scratch/sawtooth-confetti/tmp/.
set -eu
NAME=$1; SCAN=$2; DPI=$3
REF=L:c3-r0550@2240x1536
LIMIT_S=900
TREE=<tmp>
HERE="$(cd "$(dirname "$0")" && pwd)"
MAIN="$(dirname "$(git -C "$HERE" rev-parse --path-format=absolute --git-common-dir)")"
PY=${PY:-$MAIN/env/bin/python}
OUT="$MAIN/scratch/sawtooth-confetti/runs/$NAME/h"
WORK="$MAIN/scratch/sawtooth-confetti/tmp"
[ -e "$OUT/regions.json" ] && { echo "exists, not overwritten: $OUT" >&2; exit 2; }
mkdir -p "$OUT" "$WORK"
cd "$TREE"
echo "cd $TREE && TMPDIR=$WORK PYTHONPATH=src /usr/bin/time -l $PY -P $HERE/run.py --records $OUT/regions.json -- $SCAN --dpi $DPI --format $REF --out $OUT --workers 8" > "$OUT/command.txt"
TMPDIR=$WORK PYTHONPATH=src /usr/bin/time -l "$PY" -P "$HERE/run.py" --records "$OUT/regions.json" -- \
  "$SCAN" --dpi "$DPI" --format "$REF" --out "$OUT" --workers 8 > "$OUT/stdout.txt" 2> "$OUT/stderr.txt" &
TIMER=$!
# The track's bound: a run past fifteen minutes is stopped (its python, the child of time) and
# reported as such.
waited=0
while kill -0 "$TIMER" 2>/dev/null && [ "$waited" -lt "$LIMIT_S" ]; do sleep 5; waited=$((waited + 5)); done
if kill -0 "$TIMER" 2>/dev/null; then
  pkill -TERM -P "$TIMER" || true
  echo "stopped after $LIMIT_S s (the track's fifteen minutes)" >> "$OUT/stopped.txt"
fi
wait "$TIMER" && rc=0 || rc=$?
echo "exit $rc" >> "$OUT/stdout.txt"
