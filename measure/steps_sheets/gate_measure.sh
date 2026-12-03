#!/bin/bash
# measure/steps_sheets/gate_measure.sh: a copy of scratch/steps-sheets/gate-measure.sh, the script the orchestrator ran
# on 2026-11-23 (its output in scratch/steps-sheets/logs/gate-measure.out); the tree exported first, as RUN.md gives.
# the gate's measurement (the owner's go of 2026-11-23, "measure that out"): the gated dry run on every capture
# into dry-42f04866, then the decode chain on the three sheets that lost most, from the export of 42f04866.
cd "$(cd "$(dirname "$0")" && pwd)/../.." || exit 2
export SRC=scratch/steps-sheets/trees/src-42f04866/src TAG=42f04866
DRY_ROOT=dry-42f04866 JOBS=3 measure/steps_sheets/dry.sh
echo "$(date -u +%FT%TZ) gated dry run done" >> scratch/steps-sheets/logs/chain.log
CAP_MIN=12 measure/steps_sheets/chain.sh ab-k-e048-strips-2400 ab-cmy-e048-cuts-2400 e049-1200-p3-twin
