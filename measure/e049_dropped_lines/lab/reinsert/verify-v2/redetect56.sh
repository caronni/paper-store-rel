#!/bin/bash
# v2 detect on p5 and p6 (2400 dpi) from the batch's tiles caches (read only); waits for the control chain first
export PYTHONPATH=src:. OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
W=<tmp>
G=bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol
P=scratch/typed-11-11/dots-2400/reinsert/pages
cd <repo>
while ! grep -q "ctl-h7b-shift5" $W/m.out; do sleep 5; done
for n in 5 6; do
  nice -n 10 env/bin/python scratch/typed-11-11/dots-2400/reinsert/reinsert_lines_v2.py --step detect --scan scratch/typed-11-11/stage5-cmy8-2400-p$n.tiff --gt $G/page00$(($n-1))_gt.npy --out $W/p$n-2400.tiff --lines $W/lines-2400-p$n-a.json --tiles-cache $P/tiles-2400-p$n.npz --workers 1 > $W/detect-2400-p$n-a.log 2>&1
  echo "done p$n rc=$?" >> $W/redetect.out
done
