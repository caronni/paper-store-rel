#!/bin/bash
# Needs the tree before 2026-11-26 (b838511a): the steps row left the receiver; today ./confetti.py sawtooth, SAWTOOTH-SPLIT-2026-11-26. dryrun.py one is a pointer since.
# measure/steps_sheets/dry.sh: dryrun.py one over captures, at most JOBS at once, smallest first (2026-11-23).
# The jobs are `dryrun.py jobs [ENTRY ...]`'s lines (entry, index, bytes; largest last). Each capture's log is
# scratch/steps-sheets/dry/logs/<entry>-<index>.log; dry.log gets a start and an end line per capture.
# Usage, from the worktree root:  SRC=scratch/steps-sheets/trees/src-5bab6779/src measure/steps_sheets/dry.sh [ENTRY ...]
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT" || exit 2
MAIN="$(dirname "$(git -C "$ROOT" rev-parse --path-format=absolute --git-common-dir)")"
PY=${PY:-$MAIN/env/bin/python}
SRC="${SRC:?SRC=<exported src tree> is required}"
JOBS="${JOBS:-3}"
export DRY_ROOT="${DRY_ROOT:-dry}"
LOGS="$ROOT/scratch/steps-sheets/$DRY_ROOT/logs"
mkdir -p "$LOGS"
export PYTHONPATH="$SRC:."
note() { echo "$(date -u +%FT%TZ) $*" >> "$LOGS/dry.log"; }
one() {
    local name=$1 i=$2
    note "start $name $i"
    "$PY" -u measure/steps_sheets/dryrun.py one "$name" "$i" > "$LOGS/$name-$i.log" 2>&1
    note "end $name $i rc=$? $(tail -1 "$LOGS/$name-$i.log" | cut -c1-200)"
}
while read -r name i _bytes; do
    while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do sleep 2; done
    one "$name" "$i" &
done < <("$PY" measure/steps_sheets/dryrun.py jobs "$@")
wait
note "dry-done $*"
