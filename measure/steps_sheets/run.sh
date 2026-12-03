#!/bin/bash
# measure/steps_sheets/run.sh: one capped receiver decode of one sheet of measure/steps_sheets/captures.py,
# from an EXPORTED src tree so that edits in flight cannot enter the run (the owner's go of 2026-11-23:
# "then go, and measure our current state out on all manner of sheets"). The precedent's runner
# generalised (measure/e049_placement_control/run.sh, measure/e049_colour_head_qual/run.sh): the format,
# the dpi flags, --max-pages, the extra flags and the captures come from captures.py by entry name.
# Capped at CAP_MIN minutes (SIGINT, then SIGKILL after a drain of DRAIN_S seconds; on SIGINT the receiver
# writes report.json, events.jsonl and facts.npz as they stand); a sheet that finishes earlier ends by itself.
# Before the decode it checks each capture's size and recorded sha256 (refusing a mismatch) and waits while
# a receiver decode or an analyzer pass it did not start is running (one heavy pool at a time), unless
# WAIT=0 is given on the owner's word. Usage, from the worktree root:
#
#   SRC=scratch/steps-sheets/trees/src-5bab6779/src TAG=5bab6779 measure/steps_sheets/run.sh NAME
#
# Writes only under scratch/steps-sheets/: the run dir runs/NAME-TAG.<pid>/ (the receiver adds the pid),
# the payload runs/out-NAME-TAG.tar, the decode's log logs/run-NAME-TAG.log, the control log logs/control.log.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT" || exit 2
MAIN="$(dirname "$(git -C "$ROOT" rev-parse --path-format=absolute --git-common-dir)")"
PY=${PY:-$MAIN/env/bin/python}
OUT="$ROOT/scratch/steps-sheets"
CAP_MIN="${CAP_MIN:-40}"
DRAIN_S="${DRAIN_S:-180}"
WORKERS="${WORKERS:-8}"
SRC="${SRC:?SRC=<exported src tree> is required}"
TAG="${TAG:?TAG=<word> is required}"
NAME="${1:?usage: run.sh NAME (captures.py names)}"
mkdir -p "$OUT/logs" "$OUT/runs"
CONTROL="$OUT/logs/control.log"
note() { echo "$(date -u +%FT%TZ) $*" | tee -a "$CONTROL"; }

SHELLVARS="$(python3 "$ROOT/measure/steps_sheets/captures.py" shell "$NAME")" || { note "refuse $NAME: no such entry"; exit 2; }
eval "$SHELLVARS"

# A receiver decode or an analyzer pass this script did not start (the signatures of the precedent).
foreign() {
    ps -axo pid,command | grep -E 'holo/receiver/__main__|holo\.receiver decode|confetti3\.py decode|-m analyzer|analyzer/__main__' \
        | grep -v grep | grep -v -E "^ *$$ " || true
}
wait_free() {
    local busy
    if [ "${WAIT:-1}" = "0" ]; then note "not waiting (WAIT=0, the owner's word): $(foreign | head -1 | cut -c1-120)"; return 0; fi
    busy="$(foreign)"
    while [ -n "$busy" ]; do
        note "waiting: another heavy pass is running: $(echo "$busy" | head -1 | cut -c1-160)"
        sleep 60; busy="$(foreign)"
    done
}

run="$NAME-$TAG"; base="$OUT/runs/$run"; log="$OUT/logs/run-$run.log"
if compgen -G "$base.*" > /dev/null; then note "skip $run: $(ls -d "$base".* | head -1) exists"; exit 0; fi
if [ ! -d "$SRC/holo/receiver" ]; then note "refuse $run: $SRC holds no holo/receiver"; exit 2; fi

shas=""
for i in "${!CAPS[@]}"; do
    c="${CAPS[$i]}"
    if [ ! -f "$c" ]; then note "refuse $run: capture $c missing"; exit 2; fi
    b=$(stat -f %z "$c")
    if [ "$b" != "${CAP_BYTES[$i]}" ]; then note "refuse $run: capture $c is $b B, the record says ${CAP_BYTES[$i]}"; exit 2; fi
    s=$(shasum -a 256 "$c" | cut -d' ' -f1)
    want="${CAP_SHA[$i]}"
    if [ "$want" != "-" ] && [ "${s#"$want"}" = "$s" ]; then note "refuse $run: capture $c sha256 $s, the record says $want"; exit 2; fi
    shas="$shas $(basename "$c")=$s"
done

wait_free
srctree="$(cat "$SRC/../AB-COMMIT" 2>/dev/null || echo "$SRC")"
note "start $run format $FORMAT ${DPI[*]} max-pages $MAXP ${EXTRA[*]:-} cap ${CAP_MIN} min workers $WORKERS src $SRC ($srctree) captures$shas"
# GIT_CEILING_DIRECTORIES: the export sits inside the worktree, so without it the run's tree file would
# describe the worktree's HEAD, whatever it is by then; the export's commit is AB-COMMIT, copied to src-tree.
GIT_CEILING_DIRECTORIES="$OUT/trees" PYTHONPATH="$SRC":. "$PY" -P -m holo.receiver decode "${CAPS[@]}" "${DPI[@]}" \
    --format "$FORMAT" --max-pages "$MAXP" ${EXTRA[@]+"${EXTRA[@]}"} --workers "$WORKERS" --diag 8023 \
    --run-dir "$base" --out "$OUT/runs/out-$run.tar" > "$log" 2>&1 &
pid=$!; start=$(date +%s)
note "pid $run $pid run dir $base.$pid"
while kill -0 "$pid" 2>/dev/null; do
    now=$(date +%s)
    if [ $((now - start)) -ge $((CAP_MIN * 60)) ]; then
        note "cap $run: SIGINT after ${CAP_MIN} min"
        kill -INT "$pid"
        for i in $(seq 1 "$DRAIN_S"); do kill -0 "$pid" 2>/dev/null || break; sleep 1; done
        if kill -0 "$pid" 2>/dev/null; then note "cap $run: SIGKILL after a ${DRAIN_S} s drain"; kill -KILL "$pid"; fi
        break
    fi
    sleep 10
done
wait "$pid"; rc=$?
[ -d "$base.$pid" ] && echo "$srctree" > "$base.$pid/src-tree"
note "end $run rc=$rc wall $(( $(date +%s) - start )) s status: $(grep -E '^(VERIFIED|NOT RECOVERED|RECOVERED)' "$log" | tail -1)"
exit 0
