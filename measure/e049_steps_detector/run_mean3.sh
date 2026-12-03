#!/bin/bash
# The mean-of-three reference: measure/e049_blind_steps/blind.py as it stands since d405514a (the
# combined lattice referenced to the circular mean of the three channels' phases), the invocation
# of run_all.sh's detector step without --dump (no pickle), at --workers 4, into OUTDIR.
# For each job (2400-7, 1200-3, ...) the untouched scan, read only.  Run from the worktree root:
#   measure/e049_steps_detector/run_mean3.sh OUTDIR 2400-7 ... > scratch/e049-steps-detector/logs/mean3-LABEL.log 2>&1
set -u
cd "$(dirname "$0")/../.." || exit 1
OUT=$1; shift
mkdir -p "$OUT" scratch/e049-steps-detector/logs
MAIN="$(dirname "$(git -C "$PWD" rev-parse --path-format=absolute --git-common-dir)")"
PY=${PY:-$MAIN/env/bin/python}
export PYTHONPATH=src:. OMP_NUM_THREADS=1
for job in "$@"; do
  dpi=${job%-*}; n=${job#*-}
  name="stage5-cmy8-${dpi}-p${n}"
  scan="$MAIN/scratch/typed-11-11/${name}.tiff"
  echo "== $job $(date '+%F %T') scan $scan"
  /usr/bin/time -l $PY measure/e049_blind_steps/blind.py --scan "$scan" --outdir "$OUT" --workers 4 \
      > "scratch/e049-steps-detector/logs/blind-$(basename "$OUT")-${dpi}-p${n}.log" 2>&1; echo "   blind rc=$?"
  echo "== $job done $(date '+%F %T')"
done
