#!/bin/bash
# measure/steps_sheets/chain.sh: every sheet of captures.py, cheapest first, one decode at a time, each
# through run.sh (capped at CAP_MIN, 40 by default). The order: the ab lane's five cases; the 1200 dpi
# twins p3 and p7; the 1200 dpi untouched p3 and p7; the 2400-p7 twin; the 2400-p7 untouched; e042's
# sheet I, e046's three-width sheet, e044's sheets A and B (each only if captures.py holds it).
# A start and an end line per run and the literal line 'chain-done' at the end go to logs/chain.log.
# Usage, from the worktree root, in the background with its log:
#
#   SRC=scratch/steps-sheets/trees/src-5bab6779/src TAG=5bab6779 \
#       nohup measure/steps_sheets/chain.sh >> scratch/steps-sheets/logs/chain.out 2>&1 &
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT" || exit 2
: "${SRC:?SRC=<exported src tree> is required}" "${TAG:?TAG=<word> is required}"
export SRC TAG
LOG="$ROOT/scratch/steps-sheets/logs/chain.log"
mkdir -p "$(dirname "$LOG")"
ORDER="ab-k-stage4-540 ab-k-stage4-600 ab-k-e048-strips-2400 ab-cmy-e048-cuts-600 ab-cmy-e048-cuts-2400
e049-1200-p3-twin e049-1200-p7-twin e049-1200-p3 e049-1200-p7 e049-2400-p7-twin e049-2400-p7
e042-sheet-i e046-three-width e044-sheet-a e044-sheet-b"
[ $# -gt 0 ] && ORDER="$*"   # an explicit order on the command line (the gated runs of 2026-11-23)
HAVE="$(python3 "$ROOT/measure/steps_sheets/captures.py" names)"
echo "$(date -u +%FT%TZ) chain-start src $SRC tag $TAG cap ${CAP_MIN:-40} min pid $$" >> "$LOG"
for name in $ORDER; do
    if ! echo "$HAVE" | grep -qx "$name"; then echo "$(date -u +%FT%TZ) absent $name (not in captures.py)" >> "$LOG"; continue; fi
    echo "$(date -u +%FT%TZ) start $name" >> "$LOG"
    t0=$(date +%s)
    "$ROOT/measure/steps_sheets/run.sh" "$name"
    echo "$(date -u +%FT%TZ) end $name rc=$? wall $(( $(date +%s) - t0 )) s" >> "$LOG"
done
echo "chain-done" >> "$LOG"
