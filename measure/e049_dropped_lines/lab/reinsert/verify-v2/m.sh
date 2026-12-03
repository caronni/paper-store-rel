#!/bin/bash
# m.sh NAME DPI PAGE TRUTH TILES [--img ...]: one vmeas run in the background-friendly way
export OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
W=<tmp>
N=$1; D=$2; P=$3; TR=$4; TI=$5; shift 5
nice -n 10 env/bin/python scratch/typed-11-11/dots-2400/reinsert/verify-v2/vmeas.py $W/m-$N.json --dpi $D --page $P --truth $TR --tiles "$TI" "$@" > $W/m-$N.log 2>&1
echo "m $N rc=$?" >> $W/m.out
