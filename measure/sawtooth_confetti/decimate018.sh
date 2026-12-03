#!/bin/sh
# The two experiment-018 captures decimated to 1600 dpi by experiment 018's own rule and tool
# (experiments/018-confetti-c3-play/decimate_scan.py, of the frozen tree: a 3 x 3 box mean, rounded
# to u8; 4800 / 3 = 1600 dpi, an 8 px cell at k = 3), each decimation's sha256 logged.
set -eu
TREE=<tmp>
HERE="$(cd "$(dirname "$0")" && pwd)"
MAIN="$(dirname "$(git -C "$HERE" rev-parse --path-format=absolute --git-common-dir)")"
C="$MAIN/scratch/sawtooth-confetti/captures"
PY=${PY:-$MAIN/env/bin/python}
for stem in e018-confetti-canon-4800grey-1 e018-confetti-canon-4800grey-1-2ndtake; do
  out=$C/$stem-dec3-1600.tiff
  [ -e "$out" ] && { echo "exists, not overwritten: $out"; continue; }
  "$PY" -I "$TREE/experiments/018-confetti-c3-play/decimate_scan.py" "$C/$stem.tiff" "$out" --factor 3
  echo "sha256 $(shasum -a 256 "$out" | cut -d' ' -f1) $(basename "$out")"
done
