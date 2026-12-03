#!/bin/bash
# ex.sh LABEL CROP LINES [nojoints] [--ref FILE]
export OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
W=<tmp>
N=$1; shift
nice -n 10 env/bin/python scratch/typed-11-11/dots-2400/reinsert/verify-v2/vexact.py "$@" > $W/x-$N.json 2> $W/x-$N.err
echo "x $N rc=$?" >> $W/x.out
