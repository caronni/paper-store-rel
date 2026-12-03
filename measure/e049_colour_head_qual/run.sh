#!/bin/bash
# measure/e049_colour_head_qual/run.sh: one qualification decode of the colour head's growth rule
# (the owner's go of 2026-11-22, "go for your plan, with all measurements and runs"), from an
# EXPORTED src tree so that edits in flight cannot enter the run, capped at CAP_MIN minutes
# (SIGINT, then SIGKILL after a drain of DRAIN_S seconds; on SIGINT the receiver writes
# report.json, events.jsonl and facts.npz as they stand). The runner is the control's
# (measure/e049_placement_control/run.sh on branch claude/placement-sawtooth-ea6003), one run
# per call. Usage, from the worktree root, in the background with its log:
#
#   SRC=scratch/e049-qual/trees/<tree> TAG=<word> measure/e049_colour_head_qual/run.sh <name> <capture.tiff> \
#       > scratch/e049-qual/logs/run-<name>.log 2>&1 &
#
# Writes under scratch/e049-qual/ only. Waits while another receiver decode or analyzer pass is
# running, unless WAIT=0 (the owner's word).
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT" || exit 2
MAIN="$(dirname "$(git -C "$ROOT" rev-parse --path-format=absolute --git-common-dir)")"
PY=${PY:-$MAIN/env/bin/python}
OUT="$ROOT/scratch/e049-qual"
CAP_MIN="${CAP_MIN:-40}"
DRAIN_S="${DRAIN_S:-180}"
WORKERS="${WORKERS:-8}"
FORMAT=1i300-cmy8-r0775x0850x0700-p120-v1@52x36
SRC="${SRC:?SRC=<exported src tree> is required}"
TAG="${TAG:?TAG=<word> is required}"
NAME="${1:?name}"; CAPTURE="${2:?capture}"
mkdir -p "$OUT/logs"
CONTROL="$OUT/logs/control.log"
note() { echo "$(date -u +%FT%TZ) $*" | tee -a "$CONTROL"; }
foreign() {
    ps -axo pid,command | grep -E 'holo/receiver/__main__|holo\.receiver decode|confetti3\.py decode|-m analyzer|analyzer/__main__' \
        | grep -v grep | grep -v -E "^ *$$ " || true
}
wait_free() {
    local busy
    if [ "${WAIT:-1}" = "0" ]; then note "not waiting (WAIT=0): $(foreign | head -1 | cut -c1-120)"; return 0; fi
    busy="$(foreign)"
    while [ -n "$busy" ]; do
        note "waiting: another heavy pass is running: $(echo "$busy" | head -1 | cut -c1-160)"
        sleep 60; busy="$(foreign)"
    done
}
dir="$OUT/run-$NAME-$TAG"; log="$OUT/logs/run-$NAME-$TAG.log"
if [ -e "$dir" ]; then note "skip $NAME-$TAG: $dir exists"; exit 0; fi
wait_free
sha=$(shasum -a 256 "$CAPTURE" | cut -d' ' -f1)
note "start $NAME-$TAG capture $CAPTURE sha256 $sha cap ${CAP_MIN} min workers $WORKERS src $SRC ($(cat "$SRC/../../TREES.txt" 2>/dev/null | grep "^$(basename "$SRC")" || basename "$SRC"))"
PYTHONPATH="$SRC":. "$PY" -P -m holo.receiver decode --format "$FORMAT" --workers "$WORKERS" --diag 8023 \
    --max-pages 7 --dpi-force 2400 --run-dir "$dir" --out "$OUT/out-$NAME-$TAG.tar" "$CAPTURE" > "$log" 2>&1 &
pid=$!; start=$(date +%s)
while kill -0 "$pid" 2>/dev/null; do
    now=$(date +%s)
    if [ $((now - start)) -ge $((CAP_MIN * 60)) ]; then
        note "cap $NAME-$TAG: SIGINT after ${CAP_MIN} min"
        kill -INT "$pid"
        for i in $(seq 1 "$DRAIN_S"); do kill -0 "$pid" 2>/dev/null || break; sleep 1; done
        if kill -0 "$pid" 2>/dev/null; then note "cap $NAME-$TAG: SIGKILL after a ${DRAIN_S} s drain"; kill -KILL "$pid"; fi
        break
    fi
    sleep 10
done
wait "$pid"; rc=$?
note "end $NAME-$TAG rc=$rc wall $((($(date +%s) - start) / 60)) min"
