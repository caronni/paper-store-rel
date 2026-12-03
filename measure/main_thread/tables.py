"""Every number of measure/main_thread/README.md, printed from the files (2026-11-27).

Read only: it opens the files it is given and writes nothing. Standard library
only (git is called for `tree`, read only). Run from the repository root
(until branch main-thread is merged this folder is in its worktree,
<worktree>/measure/main_thread):

    env/bin/python measure/main_thread/tables.py run RUN_DIR [--log LOG] [--top N]
    env/bin/python measure/main_thread/tables.py engine RUN_DIR [--at-workers N]
    env/bin/python measure/main_thread/tables.py marks EVENTS_A EVENTS_B [--step CPU_S]
    env/bin/python measure/main_thread/tables.py parity OLD.json NEW.json
    env/bin/python measure/main_thread/tables.py lanes FILE [FILE ...]
    env/bin/python measure/main_thread/tables.py tree TREE_DIR COMMIT [--repo DIR]

run     one decode's run folder: its argv and tree files; from report.json the
        last status, the replayed facts and the status block; from the log (if
        given) the stop, the memory at the bound and the exit; from
        events.jsonl the jobs, the job cpu, the certificates by row and by
        stream and the poses committed; from sched-trace/summary.json the wall,
        the workers, the occupancy, the engine thread's exclusive categories,
        its busy time with and without the tracer's bucket, its CPU, the work
        meter (the done check's four entries), the folds by type of fact, the
        tile rows' prepare and the callback table sorted by seconds. The
        rows' table gives each row's share of the run's job cpu.
engine  one traced run folder: how full the workers were and what is left on
        the engine thread. From sched-trace/timeline.jsonl, the samples later
        than the intake plus 5 s, by how many jobs were in flight after the
        refill; from sched-trace/fires.jsonl the worker slots held (the sum
        of each fire's wall_s, its submit to the end of its merge, over
        (wall - intake) x workers), the job cpu over the same and the held
        time not on a core, then the same spans time-weighted: the share of
        time with every slot held and where the empty slot seconds lie
        (before the first job, after the last merge, between); from
        sched-trace/summary.json the engine thread's busy seconds a job,
        the mean job cpu, their ratio (busy seconds per second of job cpu),
        the busy share of the wall after the intake, the one-off costs
        inside the busy figure (the start before the first timeline row,
        the snapshot at the stop, the tracer's bucket) and, with
        --at-workers N, that ratio times N as an ESTIMATE, with and without
        the one-off costs; then every exclusive category, the engine
        thread's remaining work by seconds, the births category with the
        callbacks inside it and the census's births and re-births.
marks   two events.jsonl files side by side at equal job cpu: at each mark,
        the jobs, the certificates (certified tile outcomes) by stream and the
        poses committed, read at the first job whose completion takes the
        cumulative job cpu to the mark or past it.
parity  two outputs of done_parity.py: whether they are byte-identical and
        equal as data, and the counts in each.
lanes   the result line of each test-lane output (for a lanes log of several
        sections, each section's name, switch, exit and result line).
tree    whether an exported tree's files under src and measure are those of a
        commit: each file's git blob hash against `git ls-tree -r COMMIT`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any, Iterator

#: The four rows whose cut `prepare` built on the engine thread before
#: 2026-11-27 (MAIN-THREAD-2026-11-27 section 4.4).
TILE_ROWS: tuple[str, ...] = ("tiles.scan", "tiles.union", "tiles.retry",
                              "tiles.cond")
#: The work meter's names for the done check asked per window
#: (measure/sched_trace/RUN.md, "Schema 2", `work`).
DONE_METER: tuple[str, ...] = ("done_hold", "done_judge", "done_probe",
                               "done_grid_next")
#: Of those, the ones whose sum is the engine thread's time in the pose-free
#: done check of an unplaced window (RUN.md: every probe is made inside a
#: judging in a decode, so `done_probe` is not added).
DONE_SUM: tuple[str, ...] = ("done_hold", "done_judge", "done_grid_next")
#: A pytest result line.
RESULT_LINE = re.compile(r"^\d[\d,]* (passed|failed|error)")
#: The log lines that say how a bounded decode ended.
LOG_END = re.compile(r"^(bound reached|still running|operator:|stop requested|"
                     r"NOT RECOVERED|RECOVERED|VERIFIED|exit \d+ at|launch |"
                     r"CONTRADICTION|survey: WARNING)")


def _load(path: Path) -> Any:
    return json.loads(path.read_text())


def _events(path: Path) -> Iterator[dict]:
    with open(path) as stream:
        for line in stream:
            line = line.strip()
            if line:
                yield json.loads(line)


def _ms(seconds: float, calls: int) -> float:
    return 1000.0 * seconds / calls if calls else 0.0


def _table(header: tuple[str, ...], rows: list[tuple[object, ...]]) -> None:
    print("| " + " | ".join(header) + " |")
    print("|" + "|".join("---" for _ in header) + "|")
    for row in rows:
        print("| " + " | ".join(str(cell) for cell in row) + " |")
    print()


# --------------------------------------------------------------------- run


def _print_files(run_dir: Path) -> None:
    print(f"## {run_dir}\n")
    for name in ("argv", "tree"):
        path = run_dir / name
        if path.is_file():
            lines = path.read_text().splitlines()
            for line in lines:
                print(f"{name}: {line}")
            if name == "tree" and len(lines) == 1 and "=" in lines[0]:
                print("tree: (no commit line: the run's tree was not a git "
                      "checkout)")
    print()


def _print_report(run_dir: Path) -> None:
    path = run_dir / "report.json"
    if not path.is_file():
        print("report.json: missing\n")
        return
    report = _load(path)
    done = report.get("run_done") or {}
    print(f"report.json run_done: status {done.get('status')}, certified "
          f"{done.get('certified')}, payload {done.get('payload_sha256')}")
    replayed = report.get("replayed")
    if replayed:
        facts = ", ".join(f"{kind} {count}" for kind, count in
                          replayed.get("facts", []))
        print(f"report.json replayed: certified {replayed.get('certified')}; "
              f"facts {facts}")
    else:
        print("report.json replayed: none (a run from nothing)")
    for capture in report.get("capture_facts", []):
        placements = capture.get("placements") or {}
        print(f"report.json capture {str(capture.get('capture'))[:12]}: "
              f"regions {len(capture.get('regions') or [])}, placements by "
              f"region {placements}, live windows "
              f"{capture.get('live_windows')}")
    print(f"report.json contradictions {report.get('contradictions')}, "
          f"fold errors {report.get('fold_errors')}, sawtooth "
          f"{report.get('sawtooth')}")
    print("report.json status block:")
    for row in report.get("rows", []):
        print(f"    {row}")
    print()


def _print_log(log: Path) -> None:
    print(f"log {log}:")
    for line in log.read_text().splitlines():
        if LOG_END.match(line):
            print(f"    {line}")
    print()


def _print_events(run_dir: Path) -> None:
    path = run_dir / "events.jsonl"
    if not path.is_file():
        print("events.jsonl: missing\n")
        return
    jobs = 0
    cpu_s = 0.0
    jobs_by_row: Counter[str] = Counter()
    cpu_by_row: Counter[str] = Counter()
    certs_by_row: Counter[str] = Counter()
    certs_by_stream: Counter[str] = Counter()
    kinds: Counter[str] = Counter()
    for event in _events(path):
        kind = str(event.get("type"))
        kinds[kind] += 1
        if kind == "JobDone":
            jobs += 1
            cpu_s += float(event["cpu_s"])
            row = str(event["plugin"])
            jobs_by_row[row] += 1
            cpu_by_row[row] += float(event["cpu_s"])
            certs_by_row[row] += int(event.get("n_certificates") or 0)
        elif kind == "TileOutcome" and event.get("result") == "certified":
            certs_by_stream[str(event["stream_id"])] += 1
    print(f"events.jsonl: jobs {jobs}, job cpu {cpu_s:.1f} s, certified tile "
          f"outcomes {sum(certs_by_stream.values())} "
          f"(C {certs_by_stream['C']}, M {certs_by_stream['M']}, "
          f"Y {certs_by_stream['Y']}), poses committed "
          f"{kinds['PoseCommitted']}, surveys done {kinds['SurveyDone']}, "
          f"snapshot replayed {kinds['SnapshotReplayed']}\n")
    _table(("row", "jobs", "job cpu s", "share of job cpu", "certificates"),
           [(row, jobs_by_row[row], f"{cpu_by_row[row]:.1f}",
             f"{cpu_by_row[row] / cpu_s:.3f}" if cpu_s else "-",
             certs_by_row[row]) for row in sorted(jobs_by_row)])


def _print_summary(run_dir: Path, top: int) -> None:
    path = run_dir / "sched-trace" / "summary.json"
    if not path.is_file():
        print("sched-trace/summary.json: missing (an untraced run)\n")
        return
    summary = _load(path)
    wall_s = float(summary["wall_s"])
    print(f"summary: schema {summary.get('schema')}, wall {wall_s:.1f} s, "
          f"workers {summary['workers']}, job cpu "
          f"{summary['job_cpu_s']:.1f} s, occupancy (job cpu / (wall x "
          f"workers)) {summary['worker_utilisation']:.3f}, fires "
          f"{summary['fires']}, wakes {summary['wakes']}, gil_enabled "
          f"{summary.get('runtime', {}).get('gil_enabled')}")
    busy = float(summary["main_thread_busy_s"])
    print(f"engine thread: busy {busy:.1f} s, busy without the tracer's "
          f"bucket {summary['main_thread_busy_without_tracer_s']:.1f} s, CPU "
          f"{summary['engine_thread_cpu_s']:.1f} s; peak RSS "
          f"{summary['heap']['rss_mb']:.1f} MB\n")
    categories = sorted(summary["main_thread_s"].items(),
                        key=lambda item: -item[1])
    _table(("engine thread, exclusive", "s", "share of wall"),
           [(name, f"{seconds:.2f}", f"{seconds / wall_s:.3f}")
            for name, seconds in categories])
    work = summary.get("work", {})
    rows = [(name, work[name]["calls"], f"{work[name]['wall_s']:.3f}",
             f"{_ms(work[name]['wall_s'], work[name]['calls']):.3f}")
            for name in DONE_METER if name in work]
    rows += [(name, entry["calls"], f"{entry['wall_s']:.3f}",
              f"{_ms(entry['wall_s'], entry['calls']):.3f}")
             for name, entry in sorted(work.items()) if name not in DONE_METER]
    _table(("work meter", "calls", "s", "ms a call"), rows)
    done_s = sum(float(work[name]["wall_s"]) for name in DONE_SUM
                 if name in work)
    stage = summary["callbacks"].get("place", {}).get("stage", {})
    print(f"done check, hold + judge + grid_next: {done_s:.3f} s (charged "
          f"wherever it ran: the place row's stage, the Placement fold, the "
          f"Certificate fold); the place row's stage: "
          f"{float(stage.get('cpu_s', 0.0)):.3f} s in {stage.get('calls', 0)} "
          f"calls\n")
    folds = sorted(summary.get("folds_by_type", {}).items(),
                   key=lambda item: -item[1]["wall_s"])
    _table(("fold, by fact type (inclusive)", "calls", "s", "ms a call"),
           [(kind, entry["calls"], f"{entry['wall_s']:.3f}",
             f"{_ms(entry['wall_s'], entry['calls']):.3f}")
            for kind, entry in folds])
    callbacks = summary["callbacks"]
    prepare_rows = []
    for row in TILE_ROWS:
        entry = callbacks.get(row, {}).get("prepare", {})
        calls = int(entry.get("calls", 0))
        seconds = float(entry.get("cpu_s", 0.0))
        prepare_rows.append((row, calls, f"{seconds:.3f}",
                             f"{_ms(seconds, calls):.3f}"))
    _table(("tile row, prepare", "calls", "s", "ms a call"), prepare_rows)
    flat = sorted(((float(entry["cpu_s"]), int(entry["calls"]), row, name)
                   for row, by_name in callbacks.items()
                   for name, entry in by_name.items()), reverse=True)
    _table(("callback (inclusive)", "calls", "s", "ms a call"),
           [(f"{row}/{name}", calls, f"{seconds:.3f}",
             f"{_ms(seconds, calls):.3f}")
            for seconds, calls, row, name in flat[:top]])


def cmd_run(args: argparse.Namespace) -> None:
    run_dir = Path(args.run_dir)
    _print_files(run_dir)
    _print_report(run_dir)
    if args.log:
        _print_log(Path(args.log))
    _print_events(run_dir)
    _print_summary(run_dir, args.top)


# ------------------------------------------------------------------ engine

#: Samples of the timeline taken this long after the intake ended are the
#: ones counted: the cut the lead used by hand (LEAD-NOTE-2), kept so the
#: figures reproduce his. A timeline row is written at most every 2 s, and
#: only right after a fill (`sched_trace.sample`, TIMELINE_EVERY_S), and a
#: loop turn comes only when a job completes, so the share is a count taken
#: at refill moments, not a share of time; `_print_held_over_time` gives the
#: time-weighted figure from the fires.
SETTLE_S: float = 5.0
#: The three read callbacks that weigh in the births category on a page
#: decoded from nothing (a row's declared keys, made at each birth and
#: re-birth of its bookmark: `engine._births`).
BIRTH_READS: tuple[str, ...] = ("tiles.local", "tiles.planek", "tiles.swim")


def _callback(summary: dict, row: str, name: str) -> tuple[int, float]:
    entry = summary["callbacks"].get(row, {}).get(name, {})
    return int(entry.get("calls", 0)), float(entry.get("cpu_s", 0.0))


def _fold_s(summary: dict, kind: str) -> tuple[int, float]:
    entry = summary.get("folds_by_type", {}).get(kind, {})
    return int(entry.get("calls", 0)), float(entry.get("wall_s", 0.0))


def _print_inflight(trace: Path, intake_s: float, workers: int) -> None:
    samples = [row for row in _events(trace / "timeline.jsonl")
               if float(row["wall_s"]) > intake_s + SETTLE_S]
    count = len(samples)
    if not count:
        print("timeline.jsonl: no sample after the intake\n")
        return
    by_inflight: Counter[int] = Counter(int(row["inflight"])
                                        for row in samples)
    full = by_inflight[workers]
    one_fewer = by_inflight[workers - 1]
    fewer = sum(n for k, n in by_inflight.items() if k < workers - 1)
    mean = sum(int(row["inflight"]) for row in samples) / count
    print(f"timeline.jsonl, in flight after the refill, the {count} samples "
          f"later than the intake ({intake_s:.2f} s) plus {SETTLE_S:.0f} s: "
          f"all {workers} {100 * full / count:.1f} % ({full}), "
          f"{workers - 1} {100 * one_fewer / count:.1f} % ({one_fewer}), "
          f"fewer {100 * fewer / count:.1f} % ({fewer}); mean {mean:.3f}; "
          f"by count in flight {dict(sorted(by_inflight.items()))}")


def _print_slots(trace: Path, wall_s: float, intake_s: float,
                 workers: int) -> None:
    fires = 0
    held_s = 0.0
    cpu_s = 0.0
    for row in _events(trace / "fires.jsonl"):
        fires += 1
        held_s += float(row["wall_s"])
        cpu_s += float(row["cpu_s"])
    slots_s = (wall_s - intake_s) * workers
    print(f"fires.jsonl, {fires} fires; slot seconds (wall {wall_s:.3f} - "
          f"intake {intake_s:.3f}) x {workers} workers = {slots_s:.1f} s: "
          f"worker slots held (sum of wall_s, submit to the end of the "
          f"merge) {held_s:.1f} s = {100 * held_s / slots_s:.1f} %; job cpu "
          f"(sum of cpu_s) {cpu_s:.1f} s = {100 * cpu_s / slots_s:.1f} %; "
          f"held but not on a core {held_s - cpu_s:.1f} s = "
          f"{100 * (held_s - cpu_s) / held_s:.1f} % of the held time\n")


def _print_held_over_time(trace: Path, wall_s: float, intake_s: float,
                          workers: int) -> None:
    """Time-weighted: how many slots were held, from every fire's span
    (its submit to the end of its merge), between the intake's end and the
    end of the run; and where the empty slot seconds lie."""
    fires = sorted(((float(row["wall_started_s"]), float(row["wall_ended_s"]),
                     str(row["plugin"]))
                    for row in _events(trace / "fires.jsonl")))
    if not fires:
        print("fires.jsonl: no fire\n")
        return
    edges: list[tuple[float, int]] = []
    for start, end, _plugin in fires:
        edges.append((start, 1))
        edges.append((end, -1))
    edges.sort()
    seconds_at: Counter[int] = Counter()
    held = 0
    at = intake_s
    for when, step in edges:
        if when > at:
            seconds_at[held] += when - at
            at = when
        held += step
    if wall_s > at:
        seconds_at[held] += wall_s - at
    span_s = wall_s - intake_s
    empty_s = sum((workers - min(k, workers)) * s
                  for k, s in seconds_at.items())
    first_start = fires[0][0]
    last_end = max(end for _start, end, _plugin in fires)
    before_s = (first_start - intake_s) * workers
    after_s = (wall_s - last_end) * workers
    second_start = fires[1][0] if len(fires) > 1 else wall_s
    print(f"fires.jsonl, time-weighted over the {span_s:.1f} s from the "
          f"intake's end to the run's end: all {workers} slots held "
          f"{100 * seconds_at[workers] / span_s:.1f} % of the time; seconds "
          f"by slots held "
          f"{ {k: round(s, 1) for k, s in sorted(seconds_at.items())} }")
    print(f"empty slot seconds {empty_s:.1f}: before the first job "
          f"(intake end {intake_s:.3f} s to the first submit "
          f"{first_start:.3f} s) {before_s:.1f}; after the last job's merge "
          f"({last_end:.3f} s to the end {wall_s:.3f} s) {after_s:.1f}; "
          f"between them {empty_s - before_s - after_s:.1f}. The first job "
          f"({fires[0][2]}) ran {second_start - first_start:.3f} s before "
          f"the second was submitted\n")


def _print_cost_a_job(trace: Path, summary: dict, wall_s: float,
                      intake_s: float, at_workers: int | None) -> None:
    busy_s = float(summary["main_thread_busy_s"])
    fires = int(summary["fires"])
    workers = int(summary["workers"])
    job_cpu_s = float(summary["job_cpu_s"])
    cats = summary["main_thread_s"]
    tracer_s = float(cats.get("tracer", 0.0))
    snapshot_s = float(cats.get("snapshot", 0.0))
    first = next(_events(trace / "timeline.jsonl"), None)
    start_s = float(first["main_thread_busy_s"]) if first else 0.0
    start_push_s = float(first["main_thread_s"]["push"]) if first else 0.0
    start_wall_s = float(first["wall_s"]) if first else 0.0
    ratio = busy_s / job_cpu_s
    print(f"summary.json: engine thread busy {busy_s:.1f} s over {fires} "
          f"jobs = {1000 * busy_s / fires:.2f} ms a job; mean job cpu "
          f"{job_cpu_s:.1f} / {fires} = {job_cpu_s / fires:.3f} s; the engine "
          f"thread's busy seconds per second of job cpu (busy / the sum of "
          f"the jobs' cpu) {100 * ratio:.2f} %")
    print(f"measured: the engine thread busy {busy_s:.1f} s of the "
          f"{wall_s - intake_s:.1f} s after the intake = "
          f"{100 * busy_s / (wall_s - intake_s):.2f} %; the same arithmetic "
          f"as the estimate, at this run's {workers} workers, gives "
          f"{100 * ratio * workers:.2f} %")
    print(f"one-off costs inside the busy figure: at the first timeline row "
          f"({start_wall_s:.3f} s, after the first fill) the engine thread "
          f"had been busy {start_s:.3f} s ({start_push_s:.3f} s of it in "
          f"push); the snapshot at the stop {snapshot_s:.3f} s; the tracer's "
          f"own bucket {tracer_s:.3f} s")
    rest_s = busy_s - start_s - snapshot_s
    if at_workers is not None:
        print(f"ESTIMATE, not a measurement: at {at_workers} workers the "
              f"engine thread would be busy {100 * ratio * at_workers:.0f} % "
              f"of the time ({100 * ratio:.2f} % x {at_workers}), ASSUMING "
              f"the same mix of jobs and that the engine thread and the "
              f"workers speed up alike on the other machine; the "
              f"arithmetic also takes each worker to run job cpu every "
              f"second, and spreads the one-off costs over the jobs")
        print(f"the same ESTIMATE without the start before the first row and "
              f"the snapshot at the stop ({rest_s:.1f} s): "
              f"{100 * rest_s / job_cpu_s:.2f} % x {at_workers} = "
              f"{100 * rest_s / job_cpu_s * at_workers:.1f} %; without the "
              f"tracer's bucket as well ({rest_s - tracer_s:.1f} s): "
              f"{100 * (rest_s - tracer_s) / job_cpu_s * at_workers:.1f} %")
    print()


def _print_categories(summary: dict) -> None:
    cats = summary["main_thread_s"]
    rows = sorted(((name, float(s)) for name, s in cats.items()
                   if name not in ("wait", "intake")),
                  key=lambda item: -item[1])
    print("the engine thread's exclusive categories that make the busy "
          "figure, by seconds: " + ", ".join(f"{name} {s:.3f}"
                                             for name, s in rows) +
          f"; sum {sum(s for _name, s in rows):.3f}\n")


def _print_left(summary: dict) -> None:
    cats = summary["main_thread_s"]
    work = summary.get("work", {})
    stage = _callback(summary, "place", "stage")
    prepare = _callback(summary, "place", "prepare")
    outcome = _fold_s(summary, "PlaceOutcome")
    refine = _callback(summary, "refine.color", "prepare")
    done_s = sum(float(work[name]["wall_s"]) for name in DONE_SUM
                 if name in work)
    rows: list[tuple[object, ...]] = [
        ("place/stage (callback, inclusive)", stage[0], f"{stage[1]:.3f}"),
        ("place/prepare (callback, inclusive)", prepare[0],
         f"{prepare[1]:.3f}"),
        ("PlaceOutcome fold (inclusive)", outcome[0], f"{outcome[1]:.3f}"),
        ("births (exclusive category)", "", f"{float(cats['births']):.3f}"),
        ("snapshot (exclusive category)", "",
         f"{float(cats['snapshot']):.3f}"),
        ("intake (exclusive category, outside the busy total)", "",
         f"{float(cats['intake']):.3f}"),
        ("fold (exclusive category) less the PlaceOutcome fold", "",
         f"{float(cats['fold']) - outcome[1]:.3f}"),
        ("refine.color/prepare (callback, inclusive)", refine[0],
         f"{refine[1]:.3f}"),
        ("done check: done_hold + done_judge + done_grid_next (work meter)",
         "", f"{done_s:.3f}"),
    ]
    print(f"engine thread busy {float(summary['main_thread_busy_s']):.3f} s "
          f"(every category but wait and intake). What is left on it, by "
          f"seconds; the callback, fold and work figures are inclusive and "
          f"overlap the exclusive categories, so the rows do not sum; the "
          f"trace does not split the place row's stage, and part of the "
          f"done check's seconds sit inside it:\n")
    _table(("what", "calls", "s"), rows)
    print(f"the place row together (stage + prepare + PlaceOutcome fold): "
          f"{stage[1] + prepare[1] + outcome[1]:.3f} s, the stage's share of "
          f"the done check included\n")


def _print_births(summary: dict) -> None:
    births_s = float(summary["main_thread_s"]["births"])
    census = summary.get("census", {})
    rows = []
    for row in BIRTH_READS:
        calls, seconds = _callback(summary, row, "reads")
        book = census.get(row, {})
        rows.append((f"{row}/reads", calls, f"{seconds:.3f}",
                     f"{_ms(seconds, calls):.3f}", book.get("births", ""),
                     book.get("rebirths", "")))
    _table(("births: callback", "calls", "s", "ms a call",
            "census births", "census re-births"), rows)
    reads_s = sum(float(by_name["reads"]["cpu_s"])
                  for by_name in summary["callbacks"].values()
                  if "reads" in by_name)
    subjects_s = sum(float(by_name["subjects_of"]["cpu_s"])
                     for by_name in summary["callbacks"].values()
                     if "subjects_of" in by_name)
    print(f"births {births_s:.3f} s; every row's reads callbacks "
          f"{reads_s:.3f} s and subjects_of callbacks {subjects_s:.3f} s; "
          f"the rest of the category, {births_s - reads_s - subjects_s:.3f} "
          f"s, the trace does not split\n")


def cmd_engine(args: argparse.Namespace) -> None:
    run_dir = Path(args.run_dir)
    trace = run_dir / "sched-trace"
    summary = _load(trace / "summary.json")
    wall_s = float(summary["wall_s"])
    workers = int(summary["workers"])
    intake_s = float(summary["main_thread_s"]["intake"])
    print(f"## {run_dir}\n")
    _print_inflight(trace, intake_s, workers)
    _print_slots(trace, wall_s, intake_s, workers)
    _print_held_over_time(trace, wall_s, intake_s, workers)
    _print_cost_a_job(trace, summary, wall_s, intake_s, args.at_workers)
    _print_categories(summary)
    _print_left(summary)
    _print_births(summary)


# ------------------------------------------------------------------- marks


def _marks_of(path: Path, step_s: float) -> tuple[list[tuple[float, int, Counter[str], int]], tuple[float, int, Counter[str], int]]:
    """Per mark (step_s, 2 step_s, ...): (cpu at the reading, jobs, certified
    by stream, poses committed); and the same at the end of the file."""
    cpu_s = 0.0
    jobs = 0
    poses = 0
    certs: Counter[str] = Counter()
    rows: list[tuple[float, int, Counter[str], int]] = []
    next_mark = step_s
    for event in _events(path):
        kind = event.get("type")
        if kind == "TileOutcome" and event.get("result") == "certified":
            certs[str(event["stream_id"])] += 1
        elif kind == "PoseCommitted":
            poses += 1
        elif kind == "JobDone":
            jobs += 1
            cpu_s += float(event["cpu_s"])
            while cpu_s >= next_mark:
                rows.append((cpu_s, jobs, Counter(certs), poses))
                next_mark += step_s
    return rows, (cpu_s, jobs, Counter(certs), poses)


def _cmy(certs: Counter[str]) -> str:
    return (f"{sum(certs.values())} ({certs['C']} / {certs['M']} / "
            f"{certs['Y']})")


def cmd_marks(args: argparse.Namespace) -> None:
    step_s = float(args.step)
    rows_a, end_a = _marks_of(Path(args.events_a), step_s)
    rows_b, end_b = _marks_of(Path(args.events_b), step_s)
    print(f"A: {args.events_a}\nB: {args.events_b}\n")
    print("certificates as total (C / M / Y); read at the first job whose "
          "completion takes the cumulative job cpu to the mark or past it\n")
    table = []
    for index in range(min(len(rows_a), len(rows_b))):
        mark = step_s * (index + 1)
        cpu_a, jobs_a, certs_a, poses_a = rows_a[index]
        cpu_b, jobs_b, certs_b, poses_b = rows_b[index]
        table.append((f"{mark:.0f}", jobs_a, _cmy(certs_a), poses_a,
                      jobs_b, _cmy(certs_b), poses_b))
    for label, end in (("end of A", end_a), ("end of B", end_b)):
        cpu_s, jobs, certs, poses = end
        if label == "end of A":
            table.append((f"{label} ({cpu_s:.1f})", jobs, _cmy(certs), poses,
                          "", "", ""))
        else:
            table.append((f"{label} ({cpu_s:.1f})", "", "", "", jobs,
                          _cmy(certs), poses))
    _table(("job cpu s", "A jobs", "A certificates", "A poses", "B jobs",
            "B certificates", "B poses"), table)


# ------------------------------------------------------------------ parity


def _parity_counts(data: dict) -> dict[str, object]:
    rows = data["rows"]
    unplaced = [row for row in rows if not row[4]]
    marked = [row[6] for row in unplaced if row[6] is not None]
    return {
        "windows": data["windows"], "placed": data["placed"],
        "unplaced": len(unplaced),
        "unplaced judged done": sum(1 for row in unplaced if row[5]),
        "placed judged done": sum(1 for row in rows if row[4] and row[5]),
        "unplaced with marks": len(marked),
        "their supported cells": sum(int(mark[0]) for mark in marked),
        "their marked cells": sum(int(mark[1]) for mark in marked),
        "certificates": data["certificates"],
        "done tiles by page": [grid[1] for grid in data["grids"]],
    }


def cmd_parity(args: argparse.Namespace) -> None:
    path_a, path_b = Path(args.old), Path(args.new)
    bytes_a, bytes_b = path_a.read_bytes(), path_b.read_bytes()
    data_a, data_b = json.loads(bytes_a), json.loads(bytes_b)
    print(f"old: {path_a} sha256 {hashlib.sha256(bytes_a).hexdigest()[:16]}")
    print(f"new: {path_b} sha256 {hashlib.sha256(bytes_b).hexdigest()[:16]}")
    print(f"byte-identical: {bytes_a == bytes_b}; equal as data: "
          f"{data_a == data_b}")
    if data_a != data_b:
        differing = sum(1 for row_a, row_b in zip(data_a["rows"],
                                                  data_b["rows"])
                        if row_a != row_b)
        print(f"windows whose row differs: {differing} (of "
              f"{min(len(data_a['rows']), len(data_b['rows']))} compared)")
    print()
    counts_a, counts_b = _parity_counts(data_a), _parity_counts(data_b)
    _table(("count", "old", "new"),
           [(name, counts_a[name], counts_b[name]) for name in counts_a])


# ------------------------------------------------------------------- lanes


def cmd_lanes(args: argparse.Namespace) -> None:
    for name in args.files:
        path = Path(name)
        lines = path.read_text().splitlines()
        if any(line.startswith("=== ") for line in lines):
            section = ""
            exit_line = ""
            for line in lines:
                if line.startswith("=== "):
                    section = line[4:]
                    exit_line = ""
                elif line.startswith("exit "):
                    exit_line = line
                elif RESULT_LINE.match(line):
                    print(f"{path.name}: {section} | {exit_line} | {line}")
            continue
        results = [line for line in lines if RESULT_LINE.match(line)]
        print(f"{path.name}: {results[-1] if results else '(no result line)'}")
        kinds = _failure_kinds(lines)
        for (kind, run_dirs), count in sorted(kinds.items(),
                                              key=lambda item: -item[1]):
            where = f"; run dir named: {', '.join(run_dirs)}" if run_dirs \
                else ""
            print(f"    {count} failed with: {kind}{where}")


#: The header of one failure's report in pytest's output.
FAILURE_HEADER = re.compile(r"^_{3,} (test\S*) _{3,}$")
#: A run dir named in a failure's text.
RUN_DIR_LINE = re.compile(r"run dir: (\S+)")


def _failure_kinds(lines: list[str]) -> Counter[tuple[str, tuple[str, ...]]]:
    """Per failure report, its first error line (to the first '(' or ';')
    and the run dirs its text names, counted."""
    kinds: Counter[tuple[str, tuple[str, ...]]] = Counter()
    block: list[str] | None = None
    for line in lines + ["_____ test_end_of_output _____"]:
        if FAILURE_HEADER.match(line) or line.startswith("=" * 10):
            if block is not None:
                errors = [text for text in block if text.startswith("E ")]
                if errors:
                    first = re.split(r"[(;]", errors[0][1:].strip())[0]
                    dirs = tuple(sorted({match.group(1) for text in errors
                                         for match in
                                         [RUN_DIR_LINE.search(text)]
                                         if match}))
                    first = re.sub(r"under /\S+", "under <a session's "
                                   "folder>", first.strip())
                    told = " ".join(errors)
                    if "operator: signal" in told:
                        ending = re.search(r"NOT RECOVERED[^\n]*?(\d+) "
                                           r"certificates", told)
                        first += (" [the decode's text: stopped by a signal"
                                  + (f", {ending.group(1)} certificates"
                                     if ending else "") + "]")
                    kinds[(first, dirs)] += 1
            block = [] if FAILURE_HEADER.match(line) else None
        elif block is not None:
            block.append(line)
    return kinds


# -------------------------------------------------------------------- tree


def _blob_sha1(path: Path) -> str:
    content = path.read_bytes()
    header = f"blob {len(content)}\0".encode()
    return hashlib.sha1(header + content).hexdigest()


def cmd_tree(args: argparse.Namespace) -> None:
    tree = Path(args.tree_dir)
    paths = ("src", "measure")
    listing = subprocess.run(
        ["git", "-C", args.repo, "ls-tree", "-r", args.commit, "--", *paths],
        capture_output=True, text=True, check=True).stdout
    committed: dict[str, str] = {}
    for line in listing.splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob" and mode != "120000":
            committed[name] = sha
    exported: dict[str, str] = {}
    for top in paths:
        for path in sorted((tree / top).rglob("*")):
            if path.is_file() and not path.is_symlink() \
                    and "__pycache__" not in path.parts:
                exported[str(path.relative_to(tree))] = _blob_sha1(path)
    same = sum(1 for name, sha in exported.items()
               if committed.get(name) == sha)
    differ = sorted(name for name, sha in exported.items()
                    if name in committed and committed[name] != sha)
    only_tree = sorted(set(exported) - set(committed))
    only_commit = sorted(set(committed) - set(exported))
    print(f"{tree} against {args.commit} (src, measure; __pycache__ "
          f"skipped): {same} files equal, {len(differ)} differ, "
          f"{len(only_tree)} only in the tree, {len(only_commit)} only in "
          f"the commit")
    for label, names in (("differ", differ), ("only in the tree", only_tree),
                         ("only in the commit", only_commit)):
        for name in names[:20]:
            print(f"    {label}: {name}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="one decode's run folder")
    run.add_argument("run_dir")
    run.add_argument("--log", default=None, help="the decode's log")
    run.add_argument("--top", type=int, default=25,
                     help="callback rows printed (default 25)")
    run.set_defaults(func=cmd_run)
    engine = sub.add_parser("engine", help="how full the workers were and "
                            "what is left on the engine thread")
    engine.add_argument("run_dir")
    engine.add_argument("--at-workers", type=int, default=None,
                        help="print the engine thread's busy share at this "
                        "many workers, as an estimate")
    engine.set_defaults(func=cmd_engine)
    marks = sub.add_parser("marks", help="two events.jsonl at equal job cpu")
    marks.add_argument("events_a")
    marks.add_argument("events_b")
    marks.add_argument("--step", type=float, default=1000.0,
                       help="job cpu between marks, s (default 1000)")
    marks.set_defaults(func=cmd_marks)
    parity = sub.add_parser("parity", help="two done_parity.py outputs")
    parity.add_argument("old")
    parity.add_argument("new")
    parity.set_defaults(func=cmd_parity)
    lanes = sub.add_parser("lanes", help="test-lane outputs")
    lanes.add_argument("files", nargs="+")
    lanes.set_defaults(func=cmd_lanes)
    tree = sub.add_parser("tree", help="an exported tree against a commit")
    tree.add_argument("tree_dir")
    tree.add_argument("commit")
    tree.add_argument("--repo", default=".",
                      help="the git repository (default: here)")
    tree.set_defaults(func=cmd_tree)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
