#!/bin/zsh
# A time-boxed, traced real decode of the receiver (holo3) from an exported
# tree (2026-11-27; the two decodes of measure/main_thread/README.md).
#
# WHAT IT STARTS. One `python -m holo.receiver decode` from TREE_DIR's src
# (PYTHONPATH=TREE_DIR/src), with the decode arguments given after the first
# four, with the scheduler trace armed (HOLO3_SCHED_TRACE=1, a dump every 120 s)
# and with --run-dir OUT_DIR/RUN_NAME and --out OUT_DIR/RUN_NAME.out.tar added.
# It runs in the background from the repository root (below), and every relative
# path, TREE_DIR, OUT_DIR, the scan and a --resume snapshot alike, is read from
# there, wherever the script is called from. The receiver appends .<pid> to the run
# folder, so the run's products land in OUT_DIR/RUN_NAME.<pid>/ and the trace in
# its sched-trace/.
#
# HOW IT STOPS IT. It looks every 5 s. If the decode is still running at
# BOUND_S seconds it writes the decode's resident memory (ps rss, in KB) to the
# log and sends ONE SIGINT: the receiver's orderly stop, which lets the jobs in
# flight finish, folds them in, and writes the final snapshot, the report and
# the trace's last dump. Only if the decode has still not exited 8 minutes after
# that does it send a second SIGINT, which makes the receiver drop the jobs
# still in flight (their facts stay out of the snapshot). It never kills.
#
# WHAT IT WRITES. The log OUT_DIR/RUN_NAME.log: the launch line (date, bound,
# tree), the decode arguments, the pid, the decode's stdout and stderr, the
# bound line with the memory if the bound was reached, and the exit line. The
# decode writes its run folder and its --out file. Nothing else is written; the
# tree, the scans and any --resume snapshot are only read.
#
# HOW IT IS RUN, from the repository root (until branch main-thread is merged
# this folder is in its worktree, <worktree>/measure/main_thread):
#   measure/main_thread/bounded_decode.sh RUN_NAME BOUND_S TREE_DIR OUT_DIR \
#       SCAN --dpi-force 2400 --format REF --max-pages 7 --workers 7 \
#       --diag 8023 --snapshot-every 0 [--resume FACTS]
# TREE_DIR holds an exported commit (git archive COMMIT src measure | tar -x -C
# TREE_DIR). OUT_DIR must exist and OUT_DIR/RUN_NAME.out.tar must not (the
# receiver refuses to overwrite it).
#
# THE REPOSITORY ROOT is the main checkout this script's git repository belongs
# to (its common git folder's parent), so it is the same from a worktree; set
# HOLO_REPO_ROOT to name another. The interpreter is ROOT/env/bin/python.
if [ $# -lt 4 ]; then
  echo "usage: $0 RUN_NAME BOUND_S TREE_DIR OUT_DIR DECODE_ARGS..." >&2
  exit 2
fi
run_name=$1; bound_s=$2; tree_dir=$3; out_dir=$4; shift 4
script_dir=${0:A:h}
if [ -n "$HOLO_REPO_ROOT" ]; then
  root=$HOLO_REPO_ROOT
else
  common=$(git -C $script_dir rev-parse --path-format=absolute --git-common-dir) || exit 2
  root=${common:h}
fi
cd $root || exit 2
out_dir=${out_dir:A}
tree_dir=${tree_dir:A}
log=$out_dir/$run_name.log
echo "launch $(date '+%Y-%m-%d %H:%M:%S') bound ${bound_s}s tree $tree_dir" > $log
echo "argv: $@" >> $log
HOLO3_SCHED_TRACE=1 HOLO3_SCHED_TRACE_EVERY_S=120 PYTHONPATH=$tree_dir/src \
  $root/env/bin/python -m holo.receiver decode "$@" \
  --run-dir $out_dir/$run_name --out $out_dir/$run_name.out.tar >> $log 2>&1 &
decode_pid=$!
echo "pid $decode_pid" >> $log
waited=0
while kill -0 $decode_pid 2>/dev/null && [ $waited -lt $bound_s ]; do sleep 5; waited=$((waited+5)); done
if kill -0 $decode_pid 2>/dev/null; then
  echo "bound reached $(date '+%H:%M:%S'): rss_kb $(ps -o rss= -p $decode_pid | tr -d ' '); SIGINT" >> $log
  kill -INT $decode_pid
  extra=0
  while kill -0 $decode_pid 2>/dev/null && [ $extra -lt 480 ]; do sleep 5; extra=$((extra+5)); done
  if kill -0 $decode_pid 2>/dev/null; then
    echo "still running 8 min after the stop $(date '+%H:%M:%S'): second SIGINT (in-flight jobs abandoned)" >> $log
    kill -INT $decode_pid
  fi
fi
wait $decode_pid
echo "exit $? at $(date '+%H:%M:%S')" >> $log
