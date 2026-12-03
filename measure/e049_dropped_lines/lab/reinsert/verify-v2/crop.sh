#!/bin/bash
# crop.sh DPI PAGE LINES OUTNAME CROP [extra v2 apply flags]: a v2 output crop into the verifier's work folder
export PYTHONPATH=src:. OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
W=<tmp>
G=bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol
cd <repo>
D=$1; P=$2; L=$3; N=$4; C=$5; shift 5
nice -n 10 env/bin/python scratch/typed-11-11/dots-2400/reinsert/reinsert_lines_v2.py --step apply --workers 2 \
  --scan scratch/typed-11-11/stage5-cmy8-$D-p$P.tiff --gt $G/page00$(($P-1))_gt.npy --lines $L --out $W/$N.tiff --crop $C "$@" 2>&1 | grep -v '  apply:'
