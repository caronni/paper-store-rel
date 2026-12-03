#!/bin/bash
# The lab's check step on the blind twins: for each scan named (2400-7, 1200-3, ...) the evaluation
# list (eval_lines.py) and reinsert_lines_v2.py --step check, which lays the ground truth over the
# scan and the blind twin and writes SCAN.blind.tiff.check.json (the grid before and after, the
# step at the former lines and joints, the raw cell error per plane).  The evaluation reads the
# truth; the repair did not.  From the repo root, in the background with a log:
#   measure/e049_blind_steps/run_check.sh 2400-7 ... > scratch/e049-blind/logs/run_check.log 2>&1 &
set -u
cd "$(dirname "$0")/../.." || exit 1
OUT=scratch/e049-blind; LAB_LINES=scratch/e049/runs/machine-1
GT=bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol
PY=env/bin/python; export PYTHONPATH=src:. OMP_NUM_THREADS=1
WORKERS=${WORKERS:-3}
for job in "$@"; do
  dpi=${job%-*}; n=${job#*-}; name="stage5-cmy8-${dpi}-p${n}"
  if [ "$job" = "2400-7" ]; then lab="scratch/typed-11-11/dots-2400/reinsert/lines-p7.json"; else lab="${LAB_LINES}/${name}-reinserted.lines.json"; fi
  gt=$(printf "%s/page%03d_gt.npy" "$GT" $((n - 1)))
  echo "== $job $(date '+%F %T') gt $gt"
  $PY measure/e049_blind_steps/eval_lines.py --blind-lines "$OUT/${name}.blind.lines.json" --lab-lines "$lab" --compare "$OUT/${name}.compare.json" --out "$OUT/${name}.blind.eval.lines.json"; echo "   eval rc=$?"
  /usr/bin/time -l $PY experiments/049-stage5-cmy8-dropped-lines/reinsert/reinsert_lines_v2.py --step check --scan "scratch/typed-11-11/${name}.tiff" --gt "$gt" --out "$OUT/${name}.blind.tiff" --lines "$OUT/${name}.blind.eval.lines.json" --workers $WORKERS > "$OUT/logs/check-${dpi}-p${n}.log" 2>&1; echo "   check rc=$?"
  echo "== $job done $(date '+%F %T')"
done
