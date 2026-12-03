#!/bin/bash
# mkcrops.sh DPI PAGE LINES PREFIX "name tv0 tv1 tu0 tu1" ...: plan and write v2 crops of cell boxes
W=<tmp>
D=$1; P=$2; L=$3; PF=$4; shift 4
cd scratch/typed-11-11/dots-2400/reinsert/verify-v2
for b in "$@"; do set -- $b
  PYTHONDONTWRITEBYTECODE=1 env/bin/python plan.py $L box $2 $3 $4 $5 > $W/plan-$PF$1.txt
  C=$(grep CROP $W/plan-$PF$1.txt | cut -d= -f2); echo "$PF$1 $C"
  ./crop.sh $D $P $L $PF$1-v2 $C | tail -1
done
