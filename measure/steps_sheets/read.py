# Needs the tree before 2026-11-26 (b838511a): the steps row left the receiver; today ./confetti.py sawtooth, SAWTOOTH-SPLIT-2026-11-26. With --facts: the fact's line kinds and joint signs.
"""measure/steps_sheets/read.py: one run dir read off its record, read only (2026-11-23).

For a run dir, from events.jsonl (one pass) and, with --facts, facts.npz:
- the StepsMeasured event per capture: per axis measured, reason, the regions' device pitches,
  the lines by kind and sign and by region, the joints (count, by kind and sign, positions, sizes);
  with --facts the CaptureSteps fact per capture, its counts by kind and sign beside the event's;
- the steps job's cpu per capture (JobDone plugin 'steps');
- the certificates by stream at placement marks (100, 200, 300, 453, 600, 798, 1000, 1200) and at
  the end (the cap or the close), with the cumulative job cpu there; certificates counted as the
  precedent counts them (every certified TileOutcome, measure/e049_colour_head_qual/compare.py),
  first certifications of a (page, ty, tx, stream) beside them at the end;
- jobs, cpu and certificates by plugin (the JobDone sums);
- the run's status (RunDone, report.json's run_done, the decode log's last status line).

`at_cpu(run_dir, marks)` gives the certificates by stream at equal cumulative cpu (the precedent's
at_cpu.py); `at_cpu_flips(record_dir, marks)` the same, totals only, for a record that keeps only
flips.tsv (e042's steered run, measure/e042_sheet_i_steered/), at the flips at or under each mark.

usage: PYTHONPATH=<exported src>:. python measure/steps_sheets/read.py RUN_DIR [--log DECODE_LOG]
           [--facts] [--out JSON] [--cpu-marks 1000,2000,...]
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sys

MARKS = (100, 200, 300, 453, 600, 798, 1000, 1200)
STATUS_PREFIXES = ("VERIFIED", "NOT RECOVERED", "RECOVERED")


def _axis(mark: dict) -> dict:
    kinds = mark.get("line_kind") or []
    signs = mark.get("line_sign") or []
    regions = mark.get("line_region") or []
    joints = mark.get("joints") or []
    by = collections.Counter(f"{k}/{s:+d}" for k, s in zip(kinds, signs))
    jby = collections.Counter(f"{j[3]}/{int(j[2]):+d}" for j in joints)
    lens = [int(a["shape"][0]) if isinstance(a, dict) and a.get("shape") else None
            for a in (mark.get("lines_yx") or [])]
    return dict(measured=bool(mark.get("measured")), reason=str(mark.get("reason", "")),
                pitch_px=[[int(r), float(p)] for r, p in (mark.get("pitch_px") or [])],
                lines=len(kinds), lines_by_kind_sign=dict(sorted(by.items())),
                lines_by_region=dict(sorted(collections.Counter(str(r) for r in regions).items())),
                line_points=lens,
                joints=len(joints), joints_by_kind_sign=dict(sorted(jby.items())),
                joint_position_px=[round(float(j[0]), 1) for j in joints],
                joint_size_px=[round(float(j[1]), 2) for j in joints])


def _steps_event(e: dict) -> dict:
    return dict(capture=e.get("capture"), measured=bool(e.get("measured")), reason=e.get("reason"),
                k=e.get("k"), rows=_axis(e.get("rows") or {}), cols=_axis(e.get("cols") or {}))


def read_events(run: pathlib.Path) -> dict:
    placed = 0
    certs = collections.Counter()
    first = set()
    repeats = 0
    cum = 0.0
    at = {}
    plugins = collections.defaultdict(lambda: [0, 0.0, 0])
    steps_cpu = []
    steps = []
    captures = []
    run_done = None
    switched = 0
    for line in open(run / "events.jsonl"):
        e = json.loads(line)
        t = e.get("type")
        if t == "PoseCommitted":
            placed += 1
            if placed in MARKS:
                at[placed] = dict(certs=dict(certs), cpu_s=round(cum, 1))
        elif t == "TileOutcome" and e.get("result") == "certified":
            certs[e["stream_id"]] += 1
            key = (e["page"], e["ty"], e["tx"], e["stream_id"])
            if key in first:
                repeats += 1
            first.add(key)
        elif t == "JobDone":
            cpu = float(e["cpu_s"])
            cum += cpu
            p = plugins[e["plugin"]]
            p[0] += 1; p[1] += cpu; p[2] += int(e.get("n_certificates") or 0)
            if e["plugin"] == "steps":
                steps_cpu.append(dict(subject=e.get("subject"), cpu_s=round(cpu, 2), cum_cpu_s=round(cum, 1),
                                      placements_before=placed))
        elif t == "StepsMeasured":
            steps.append(_steps_event(e))
        elif t == "CaptureOpen":
            captures.append(dict(capture=e.get("capture"), ordinal=e.get("ordinal"), dpi=e.get("dpi"),
                                 shape_yx=e.get("shape_yx")))
        elif t == "RunDone":
            run_done = {k: e.get(k) for k in ("status", "certified", "payload_sha256", "n_bytes")}
        elif t == "PluginSwitched":
            switched += 1
    ordinal = {c["capture"]: c["ordinal"] for c in captures}
    for s in steps:
        s["ordinal"] = ordinal.get(s["capture"])
    return dict(placements=placed, certs=dict(certs), certs_total=sum(certs.values()),
                unique_certs=len(first), repeat_certs=repeats, cpu_s=round(cum, 1), at_placements=at,
                plugins={k: dict(jobs=v[0], cpu_s=round(v[1], 1), certs=v[2],
                                 share=round(v[1] / cum, 4) if cum else None)
                         for k, v in sorted(plugins.items())},
                steps_jobs=steps_cpu, steps_cpu_s=round(sum(x["cpu_s"] for x in steps_cpu), 1),
                steps=steps, captures=captures, run_done=run_done, operator_switches=switched)


def _fact_axis(ax) -> dict:
    import numpy as np
    from holo.receiver.data_steps import STEP_KINDS
    kinds = [STEP_KINDS[int(k)] for k in np.asarray(ax.kind)]
    signs = [int(s) for s in np.asarray(ax.sign)]
    jk = [STEP_KINDS[int(k)] for k in np.asarray(ax.joint_kind)]
    js = [int(s) for s in np.asarray(ax.joint_sign)]
    return dict(measured=bool(ax.measured), reason=str(ax.reason), lines=len(ax.polylines),
                lines_by_kind_sign=dict(sorted(collections.Counter(f"{k}/{s:+d}" for k, s in zip(kinds, signs)).items())),
                joints=len(jk),
                joints_by_kind_sign=dict(sorted(collections.Counter(f"{k}/{s:+d}" for k, s in zip(jk, js)).items())),
                dots=sorted(collections.Counter(int(d) for d in np.asarray(ax.dots)).items()))


def read_facts(run: pathlib.Path) -> list[dict] | str:
    try:
        from holo.receiver import snapshot
    except Exception as exc:  # the export's src is not on the path
        return f"facts not read: {exc!r}"
    out = []
    for f in snapshot.read(run / "facts.npz"):
        if type(f).__name__ == "CaptureSteps":
            out.append(dict(capture=f.capture_id, measured=bool(f.measured), reason=str(f.reason), k=int(f.k),
                            rows=_fact_axis(f.rows), cols=_fact_axis(f.cols)))
    return out


def status_line(log: pathlib.Path | None) -> str | None:
    if log is None or not log.is_file():
        return None
    last = None
    for line in open(log, errors="replace"):
        if line.startswith(STATUS_PREFIXES):
            last = line.strip()
    return last


def read(run: pathlib.Path, log: pathlib.Path | None = None, facts: bool = False) -> dict:
    run = pathlib.Path(run)
    rec = dict(run_dir=str(run), name=run.name)
    for f in ("argv", "tree", "src-tree"):
        p = run / f
        rec[f.replace("-", "_")] = p.read_text().strip() if p.is_file() else None
    argv = (rec["argv"] or "").split()
    rec["workers"] = int(argv[argv.index("--workers") + 1]) if "--workers" in argv else None
    rec.update(read_events(run))
    rp = run / "report.json"
    if rp.is_file():
        r = json.loads(rp.read_text())
        rec["report_run_done"] = r.get("run_done")
        rec["report_plane_certs"] = r.get("plane_certs")
        rec["report_steps"] = [dict(capture=c.get("capture"), steps=c.get("steps")) for c in r.get("capture_facts") or []]
    rec["status_line"] = status_line(log)
    if facts:
        rec["facts_steps"] = read_facts(run)
    return rec


def at_cpu(run: pathlib.Path, marks) -> list[dict]:
    """The certificates by stream and the placements at each cumulative-cpu mark, and at the end."""
    placed = 0; certs = collections.Counter(); cum = 0.0; todo = sorted(float(m) for m in marks); out = []
    for line in open(pathlib.Path(run) / "events.jsonl"):
        e = json.loads(line); t = e.get("type")
        if t == "PoseCommitted":
            placed += 1
        elif t == "TileOutcome" and e.get("result") == "certified":
            certs[e["stream_id"]] += 1
        elif t == "JobDone":
            cum += float(e["cpu_s"])
            while todo and cum >= todo[0]:
                out.append(dict(cpu_s=todo.pop(0), placements=placed, certs=dict(certs), total=sum(certs.values())))
    out.append(dict(cpu_s=round(cum, 1), end=True, placements=placed, certs=dict(certs), total=sum(certs.values())))
    return out


def at_cpu_flips(record: pathlib.Path, marks) -> list[dict]:
    """For a record with flips.tsv only: the certificates at the last flip at or under each mark."""
    rows = []
    for line in open(pathlib.Path(record) / "flips.tsv"):
        f = line.rstrip("\n").split("\t")
        if len(f) >= 6 and f[0].isdigit() and f[1] != "row":
            try:
                rows.append((float(f[3]), int(f[4]), f[1]))
            except ValueError:
                break
        elif rows and not (f and f[0].isdigit()):
            break
    out = []
    for m in sorted(float(x) for x in marks):
        below = [r for r in rows if r[0] <= m]
        if below:
            out.append(dict(cpu_s=m, at_flip_cpu_s=below[-1][0], total=below[-1][1], cause=below[-1][2]))
    if rows:
        out.append(dict(cpu_s=rows[-1][0], end=True, total=rows[-1][1], cause=rows[-1][2]))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=pathlib.Path)
    ap.add_argument("--log", type=pathlib.Path)
    ap.add_argument("--facts", action="store_true")
    ap.add_argument("--out", type=pathlib.Path)
    ap.add_argument("--cpu-marks")
    a = ap.parse_args()
    rec = read(a.run_dir, a.log, a.facts)
    if a.cpu_marks:
        rec["at_cpu"] = at_cpu(a.run_dir, [float(x) for x in a.cpu_marks.split(",")])
    text = json.dumps(rec, indent=1, default=str)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text + "\n")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
