#!/bin/bash
# Verifier: v2 detect from the existing tiles caches (read only), into the verifier's work folder.
# p7 2400 twice (determinism), then p1 (180 deg, untested by the builder), p3 (+10 mrad), 1200 p4.
export PYTHONPATH=src:. OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
W=<tmp>
G=bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol
P=scratch/typed-11-11/dots-2400/reinsert/pages
V2=scratch/typed-11-11/dots-2400/reinsert/reinsert_lines_v2.py
cd <repo>
for x in "2400 7 a <tmp>" "2400 7 b <tmp>" "2400 1 a $P/tiles-2400-p1.npz" "2400 3 a $P/tiles-2400-p3.npz" "2400 4 a $P/tiles-2400-p4.npz" "2400 2 a $P/tiles-2400-p2.npz" "1200 4 a $P/tiles-1200-p4.npz" "1200 7 a $P/tiles-1200-p7.npz"; do set -- $x
  ls -la $4 > /dev/null || continue
  /usr/bin/time -l env/bin/python $V2 --step detect --scan scratch/typed-11-11/stage5-cmy8-$1-p$2.tiff --gt $G/page00$(($2-1))_gt.npy --out $W/p$2-$1.tiff --lines $W/lines-$1-p$2-$3.json --tiles-cache $4 --workers 1 > $W/detect-$1-p$2-$3.log 2>&1
  echo "done $1 p$2 $3 rc=$?" >> $W/redetect.out
done
echo ALL DONE >> $W/redetect.out
