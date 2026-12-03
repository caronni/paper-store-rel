# Needs the tree before 2026-11-26 (b838511a): the steps row left the receiver; today ./confetti.py sawtooth, SAWTOOTH-SPLIT-2026-11-26. `check`: the fact's and the event's line kinds and joint signs.
"""measure/steps_sheets/dryrun.py: the steps row's own path on a capture, no decode (2026-11-23).

Since 2026-11-26 `one` is a pointer to `./confetti.py sawtooth` (the row left the receiver,
SAWTOOTH-SPLIT step 2b); `jobs` and `check` read what the dry runs before that date wrote.  What
follows is the record of `one` as it ran.

The owner's correction of 2026-11-23, an hour into the chain of decodes: "why does this experiment
even need to go beyond the steps workers? why the full decodes? why even run the receiver at all?"
So per capture of a captures.py entry, exactly the receiver's path up to and including the steps
row, as libraries, in one process:

1. INGEST as the engine does (`plugins/intake.ingest_capture`): the capture id is the file's sha256,
   the native raster is loaded and its planes copied to u8 .npy memmaps (r, g, b of a colour
   capture, g of a grey one), the platen backing and the ladder of levels are computed with the
   intake's own functions.  The sub-native levels are NOT decimated: neither the survey nor the
   steps row reads them (both read `survey.native_view`, the native level only).  The planes are
   written under the capture's dry dir and deleted at the end (--keep-planes keeps them).
2. SURVEY (`plugins/survey.survey_capture`, the survey job's call): the CaptureSurvey with its
   regions and the events, the SurveyDone among them (the regions' marks and the score preview).
3. STEPS (`plugins/steps.steps_job`, called as `prepare_steps` builds its job): k is
   `color_sites.cell_dots_of(row)`, the declared pitch `steps.declared_pitch_px(capture,
   row.pitch_in)`.  The detector's per-region profiles are OBSERVED, not recomputed: a recorder
   around `step_terms.measure_profile` keeps what each call returns and returns it unchanged, so
   the per-region findings (each line's stats, each joint's contributing regions) come from the
   very profiles the job turned into its fact and event.
4. PANE A (`diag.panes.render_pane(model, 'capture', ordinal)`) from a model folded over RunOpen,
   the CaptureOpen, the survey's events and the StepsMeasured event.

Writes scratch/steps-sheets/dry/<entry>/<capture12>/: event.json (the StepsMeasured event, arrays
as lists), journal.json (the same event as events.jsonl records it: arrays as shape and dtype),
survey.json, findings.json (per axis and region; the merged joints with their regions; cost),
pane-A.png (full size); and measure/steps_sheets/panes/dry-<entry>-<capture12>.png (450 px wide).

usage (worktree root, PYTHONPATH=<exported src>:.):
    dryrun.py one ENTRY INDEX [--keep-planes]   one capture (INDEX in the entry's capture order)
    dryrun.py jobs [ENTRY ...]                  ENTRY INDEX BYTES lines, largest last
    dryrun.py check ENTRY RUN_DIR               the dry event against the decode's StepsMeasured
                                                (events.jsonl) and CaptureSteps (facts.npz)
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import captures  # noqa: E402

#: the output root; DRY_ROOT names another folder beside it (the gated run of 2026-11-23: dry-42f04866)
DRY = ROOT / "scratch" / "steps-sheets" / os.environ.get("DRY_ROOT", "dry")


# ---------------------------------------------------------------- one
def one(entry: str, index: int, keep_planes: bool = False) -> int:
    """The `steps` row's path on one capture left the receiver on 2026-11-26 (SAWTOOTH-SPLIT step
    2b): the same intake, survey and measurement run as `./confetti.py sawtooth`, which writes the
    capture's file.  This subcommand's text, which the dry roots under scratch/steps-sheets/ were
    written by, is its version before that date in the repository's history."""
    print(one.__doc__, file=sys.stderr)
    return 2


# ---------------------------------------------------------------- check
def check(entry: str, run_dir: pathlib.Path) -> int:
    """The dry event of every capture of ENTRY against the decode's: the journal form equal key for
    key (lines' kinds, signs, regions, polyline shapes, joints, pitches, reasons), and the fact's
    polylines and joints value for value against facts.npz's CaptureSteps."""
    from holo.receiver import snapshot
    rec = {}
    for line in open(run_dir / "events.jsonl"):
        if '"StepsMeasured"' in line:
            e = json.loads(line)
            rec[e["capture"]] = e
    facts = {f.capture_id: f for f in snapshot.read(run_dir / "facts.npz")
             if type(f).__name__ == "CaptureSteps"}
    bad = 0
    results = []
    for c in captures.BY_NAME[entry]["captures"]:
        dirs = [d for d in (DRY / entry).iterdir() if d.is_dir() and not d.name.startswith("_")
                and json.loads((d / "findings.json").read_text())["path"] == c["path"]]
        if not dirs:
            print(f"{entry} {c['path']}: no dry run"); bad += 1; continue
        d = dirs[0]
        mine = json.loads((d / "journal.json").read_text())
        full = json.loads((d / "event.json").read_text())
        cap = mine["capture"]
        theirs = rec.get(cap)
        if theirs is None:
            print(f"{entry} {cap[:12]}: no StepsMeasured in the decode"); bad += 1; continue
        same = mine == theirs
        diffs = [k for k in set(mine) | set(theirs) if mine.get(k) != theirs.get(k)]
        if not same:
            for ax in ("rows", "cols"):
                a, b = mine.get(ax, {}), theirs.get(ax, {})
                diffs += [f"{ax}.{k}" for k in set(a) | set(b) if a.get(k) != b.get(k)]
        f = facts.get(cap)
        fact_same = f is not None
        counts = {}
        for ax in ("rows", "cols"):
            fa = getattr(f, ax) if f is not None else None
            ev = full[ax]
            if fa is None:
                break
            polys = [np.asarray(p, np.float32) for p in fa.polylines]
            mine_polys = [np.asarray(p, np.float32)[:, ::-1] if ax == "rows" else np.asarray(p, np.float32)
                          for p in ev["lines_yx"]]
            ok = (len(polys) == len(mine_polys) and all(p.shape == q.shape and np.array_equal(p, q)
                                                       for p, q in zip(polys, mine_polys)))
            jf = [(float(p), float(s), int(g)) for p, s, g in zip(fa.joint_position_px, fa.joint_size_px, fa.joint_sign)]
            jm = [(float(j[0]), float(j[1]), int(j[2])) for j in ev["joints"]]
            ok = ok and jf == jm
            fact_same = fact_same and ok
            counts[ax] = dict(dry_lines=len(ev["line_kind"]), dry_joints=len(ev["joints"]),
                              decode_lines=len(theirs[ax]["line_kind"]), decode_joints=len(theirs[ax]["joints"]),
                              fact_lines=len(polys), fact_joints=len(jf))
            print(f"{entry} {cap[:12]} {ax}: dry {len(ev['line_kind'])} lines {len(ev['joints'])} joints; "
                  f"decode {len(theirs[ax]['line_kind'])} lines {len(theirs[ax]['joints'])} joints; "
                  f"fact {len(polys)} lines {len(jf)} joints")
        print(f"{entry} {cap[:12]}: journal form {'EQUAL' if same else 'DIFFERS ' + str(sorted(diffs))}; "
              f"fact polylines and joints {'EQUAL' if fact_same else 'DIFFER'}")
        bad += (not same) + (not fact_same)
        results.append(dict(capture=cap, journal_equal=bool(same), fact_equal=bool(fact_same),
                            differs=sorted(diffs), counts=counts))
    (DRY / entry / "check.json").write_text(json.dumps(dict(entry=entry, run_dir=str(run_dir),
                                                            captures=results), indent=1))
    return 1 if bad else 0


def jobs(names) -> int:
    rows = []
    for n in names or [s["name"] for s in captures.SHEETS]:
        for i, c in enumerate(captures.BY_NAME[n]["captures"]):
            rows.append((c["bytes"], n, i))
    for b, n, i in sorted(rows):
        print(n, i, b)
    return 0


def main(argv) -> int:
    if argv and argv[0] == "one":
        return one(argv[1], int(argv[2]), "--keep-planes" in argv)
    if argv and argv[0] == "check":
        return check(argv[1], pathlib.Path(argv[2]))
    if argv and argv[0] == "jobs":
        return jobs(argv[1:])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
