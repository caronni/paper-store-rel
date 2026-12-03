#!/bin/sh
# One run: run_one.sh VARIANT NAME SCAN DPI FORMAT
#   VARIANT a = main 19fd75c4 (before the joints' change), b = the branch today (--workers 8),
#   c = (b) with the joint acceptance switched off in the process (run.py --no-acceptance).
# Writes under scratch/sawtooth-confetti/runs/NAME/VARIANT/: the command's file, the detector's
# per-region records, the command's stdout/stderr and /usr/bin/time -l's report.
set -eu
V=$1; NAME=$2; SCAN=$3; DPI=$4; REF=$5
PAD=<tmp>
HERE="$(cd "$(dirname "$0")" && pwd)"
MAIN="$(dirname "$(git -C "$HERE" rev-parse --path-format=absolute --git-common-dir)")"
PY=${PY:-$MAIN/env/bin/python}
OUT="$MAIN/scratch/sawtooth-confetti/runs/$NAME/$V"
mkdir -p "$OUT"
case $V in
  a) TREE=$PAD/main-tree; EXTRA=""; FLAGS="";;
  b) TREE=$PAD/head-tree; EXTRA=""; FLAGS="--workers 8";;
  c) TREE=$PAD/head-tree; EXTRA="--no-acceptance"; FLAGS="--workers 8";;
  *) echo "variant a, b or c" >&2; exit 2;;
esac
cd "$TREE"
echo "cd $TREE && PYTHONPATH=src /usr/bin/time -l $PY -P $HERE/run.py --records $OUT/regions.json $EXTRA -- $SCAN --dpi $DPI --format $REF --out $OUT $FLAGS" > "$OUT/command.txt"
PYTHONPATH=src /usr/bin/time -l "$PY" -P "$HERE/run.py" --records "$OUT/regions.json" $EXTRA -- \
  "$SCAN" --dpi "$DPI" --format "$REF" --out "$OUT" $FLAGS > "$OUT/stdout.txt" 2> "$OUT/stderr.txt" && rc=0 || rc=$?
echo "exit $rc" >> "$OUT/stdout.txt"
