#!/bin/bash
# measure/e049_placement_control/run.sh: the control of experiment 049 that was never run
# (experiments/049-stage5-cmy8-dropped-lines.md section 049.13), on the owner's go of 2026-11-20:
# today's tree on the untouched page 7 at 2400 dpi, then on its blind-repaired twin, each fresh,
# one after the other, each capped at CAP_MIN minutes (SIGINT, then SIGKILL after a drain of
# DRAIN_S seconds; on SIGINT the receiver writes report.json, events.jsonl and facts.npz as they
# stand). Before each decode it waits while a receiver decode or an analyzer pass it did not start
# is running (one heavy pool at a time), unless WAIT=0 is given on the owner's word. Everything it
# writes goes under scratch/e049-placement/ of the tree it runs in. Usage, from the tree's root, in
# the background with its log:
#
#   measure/e049_placement_control/run.sh > scratch/e049-placement/logs/run.log 2>&1 &
#
# RESUME=<facts.npz> (STEP-TERMS-PLAN F1) resumes the untouched page 7 from that snapshot, the one
# measure/e049_placement_control/inject.py wrote with a step profile in it (inject.py is a pointer
# since 2026-11-26: the profile reaches a decode as a --sawtooth file, and that snapshot, whose
# CaptureSteps has the phase-1 columns, loads only in the tree before 2026-11-26), under the run name
# p7-unrepaired-2400-$RESUME_TAG (default "resumed"); the blind twin is not decoded then, because the
# snapshot names the untouched capture and a resume declaring another capture would crash on the fold.
#
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT" || exit 2
MAIN="$(dirname "$(git -C "$ROOT" rev-parse --path-format=absolute --git-common-dir)")"
PY=${PY:-$MAIN/env/bin/python}
OUT="$ROOT/scratch/e049-placement"
CAP_MIN="${CAP_MIN:-90}"
DRAIN_S="${DRAIN_S:-180}"
WORKERS="${WORKERS:-8}"
FORMAT=1i300-cmy8-r0775x0850x0700-p120-v1@52x36
UNREPAIRED=${UNREPAIRED:-$MAIN/scratch/typed-11-11/stage5-cmy8-2400-p7.tiff}
BLIND=${BLIND:-$MAIN/scratch/e049-blind/stage5-cmy8-2400-p7.blind.tiff}
RESUME="${RESUME:-}"
RESUME_TAG="${RESUME_TAG:-resumed}"
# SRC=<dir> runs the receiver from that src tree instead of the worktree's (an exported copy of a
# commit, so that edits in flight cannot enter a run); TAG=<word> names the run p7-unrepaired-2400-TAG;
# ONLY_UNREPAIRED=1 skips the blind twin (STEP-TERMS-PLAN, the first decode with the receiver's own
# profile, the owner's go of 2026-11-21).
SRC="${SRC:-src}"
TAG="${TAG:-}"
ONLY_UNREPAIRED="${ONLY_UNREPAIRED:-0}"
mkdir -p "$OUT/logs"
CONTROL="$OUT/logs/control.log"

note() { echo "$(date -u +%FT%TZ) $*" | tee -a "$CONTROL"; }

# A receiver decode or an analyzer pass this script did not start (the harness of
# measure/mapping_ab reads the same signatures).
foreign() {
    ps -axo pid,command | grep -E 'holo/receiver/__main__|holo\.receiver decode|confetti3\.py decode|-m analyzer|analyzer/__main__' \
        | grep -v grep | grep -v -E "^ *$$ " || true
}

wait_free() {
    local busy
    if [ "${WAIT:-1}" = "0" ]; then
        note "not waiting (WAIT=0, the owner's word): $(foreign | head -1 | cut -c1-120)"
        return 0
    fi
    busy="$(foreign)"
    while [ -n "$busy" ]; do
        note "waiting: another heavy pass is running: $(echo "$busy" | head -1 | cut -c1-160)"
        sleep 60
        busy="$(foreign)"
    done
}

run_one() {
    local name=$1 capture=$2 dpi=$3
    local dir="$OUT/run-$name" log="$OUT/logs/run-$name.log"
    if [ -e "$dir" ]; then note "skip $name: $dir exists"; return 0; fi
    wait_free
    local sha resumed=""
    sha=$(shasum -a 256 "$capture" | cut -d' ' -f1)
    if [ -n "$RESUME" ]; then resumed=" resume $RESUME sha256 $(shasum -a 256 "$RESUME" | cut -d' ' -f1)"; fi
    note "start $name capture $capture sha256 $sha$resumed cap ${CAP_MIN} min workers $WORKERS tree $(git describe --long --always 2>/dev/null) src $SRC"
    PYTHONPATH="$SRC":. "$PY" -P -m holo.receiver decode --format "$FORMAT" --workers "$WORKERS" --diag 8023 \
        --max-pages 7 --dpi-force "$dpi" --run-dir "$dir" --out "$OUT/out-$name.tar" \
        ${RESUME:+--resume "$RESUME"} "$capture" > "$log" 2>&1 &
    local pid=$! start now
    start=$(date +%s)
    while kill -0 "$pid" 2>/dev/null; do
        now=$(date +%s)
        if [ $((now - start)) -ge $((CAP_MIN * 60)) ]; then
            note "cap $name: SIGINT after ${CAP_MIN} min"
            kill -INT "$pid"
            local i
            for i in $(seq 1 "$DRAIN_S"); do kill -0 "$pid" 2>/dev/null || break; sleep 1; done
            if kill -0 "$pid" 2>/dev/null; then note "cap $name: SIGKILL after a ${DRAIN_S} s drain"; kill -KILL "$pid"; fi
            break
        fi
        sleep 10
    done
    wait "$pid"
    local rc=$?
    note "end $name rc=$rc wall $((($(date +%s) - start) / 60)) min"
}

if [ -n "$RESUME" ]; then
    if [ ! -f "$RESUME" ]; then note "RESUME=$RESUME is no file"; exit 2; fi
    run_one "p7-unrepaired-2400-$RESUME_TAG" "$UNREPAIRED" 2400
else
    run_one "p7-unrepaired-2400${TAG:+-$TAG}" "$UNREPAIRED" 2400
    if [ "$ONLY_UNREPAIRED" != "1" ]; then run_one "p7-blind-2400${TAG:+-$TAG}" "$BLIND" 2400; fi
fi
note "done"
touch "$OUT/DONE"
