#!/bin/sh
# Every run of the measurement, one at a time (the 6a run under b came first, alone).
H="$(cd "$(dirname "$0")" && pwd)"
MAIN="$(dirname "$(git -C "$H" rev-parse --path-format=absolute --git-common-dir)")"
C="$MAIN/scratch/sawtooth-confetti/captures"
K=<tmp>
J=L:c2-cmy8-r0547@53x37
for v in b a c; do
  [ -f "$MAIN/scratch/sawtooth-confetti/runs/J-6a/$v/regions.json" ] || sh $H/run_one.sh $v J-6a $C/J-confetti-canon-2400rgb-6a.tiff 2400 $J
  sh $H/run_one.sh $v J-3a $C/J-confetti-canon-2400rgb-3a.tiff 2400 $J
  sh $H/run_one.sh $v J-whole-a $C/J-whole-canon-2400rgb-a.tiff 2400 $J
  sh $H/run_one.sh $v sim-color-confetti $K/steps-color/sim-steps-color-confetti-1200dpi.tiff 1200 c3-cmy8-r0550x0550x0547@10x10
  sh $H/run_one.sh $v sim-p-confetti $K/steps-p/sim-steps-p-confetti-1200dpi.tiff 1200 c2-cmy8-r0550-p300@10x10
done
