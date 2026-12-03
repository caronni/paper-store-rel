# Needs the tree before 2026-11-26 (b838511a): profile.py and inject.py are pointers since; today ./confetti.py sawtooth (--list, --facts), SAWTOOTH-SPLIT-2026-11-26.
"""residue.py: STEP-TERMS-PLAN F7, the residue on lines of a receiver run, read from its record.

    PYTHONPATH=<the run's src tree>:. env/bin/python -m measure.e049_steps_residue.residue RUN_DIR \\
        --lab LINES.json --out OUT_DIR [--page 6]

Reads a run folder (`facts.npz` with its `CaptureSteps` and `Placement`s, `events.jsonl`) and the
lab's line list of the page, and writes `OUT_DIR/residue.json` (every number) and
`OUT_DIR/residue.md` (the tables the README quotes).  Nothing is decoded, no pixel is read.

1. The profile against the lab (`profile.py`): the fact scored with `score_steps`.
2. The slices against the lab, per window (`slices.py`).
3. The residue on lines: unplaced windows and uncertified tile-planes against the profile's errors
   (`residue_lines.py`, `residue_tiles.py`).
4. The 2 px level's unplaced windows (`residue_lines.py`).
5. The pilots' estimator: not run, it reads the scan (README, part 5).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np

from measure.e049_steps_residue import profile, record, residue_lines, residue_tiles, slices
from measure.e049_steps_residue.report import markdown

#: The page the e049 page-7 record places on (its Placements' `page`; the receiver counts from 0).
DEFAULT_PAGE = 6


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o


def run(run_dir: Path, lab_path: Path, out_dir: Path, page: int, root: Path) -> dict:
    t0 = time.time()
    lab = record.read_lab(lab_path)
    rec = record.read_run(run_dir, lab)
    import holo.receiver as receiver
    pages = sorted({int(p.page) for p in rec.placements})
    if pages and pages != [page]:
        raise ValueError(f'the record places on pages {pages}, not only page {page}')
    part1, _full = profile.score_all(rec.steps, lab, root)
    part1['self_check'] = self_check(lab, root)
    errs = profile.physical_errors(part1['errors'])
    part2 = slices.compare(rec, lab, part1['errors'],
                           np.asarray(rec.steps.cols.joint_position_px, np.float64), lab.joints_x_px)
    part3w = residue_lines.windows_part(rec, lab, errs)
    part3t = residue_tiles.tiles_part(rec, lab, errs, part2['windows'], page)
    part4 = residue_lines.level0_part(rec, lab, errs)
    out = {'inputs': {'run_dir': str(run_dir), 'facts_sha256': sha256(run_dir / 'facts.npz'),
                      'events_sha256': sha256(run_dir / 'events.jsonl'), 'argv': rec.argv, 'tree': rec.tree,
                      'lab': str(lab_path), 'lab_sha256': sha256(lab_path), 'page': page,
                      'holo_read_from': str(Path(receiver.__file__).parent),
                      'capture': rec.capture_id, 'levels_ppc': rec.levels_ppc,
                      'facts': len(rec.facts), 'placements': len(rec.placements),
                      'certificates': len(rec.certificates), 'planned_windows': len(rec.windows),
                      'placed_windows': sum(w.placed for w in rec.windows.values())},
           'part1_profile': part1, 'part2_slices': part2, 'part3_windows': part3w,
           'part3_tiles': part3t, 'part4_level0': part4,
           'part5_pilots': {'run': False, 'why': 'b_pilots.py samples the scan\'s pixels (the pilots\' '
                            'densities at each window\'s affine centres); the record holds no pilot sample'}}
    out['elapsed_s'] = time.time() - t0
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'residue.json').write_text(json.dumps(jsonable(out), indent=1))
    (out_dir / 'residue.md').write_text(markdown(out))
    return out


def self_check(lab: record.LabTruth, root: Path) -> dict:
    """The lab's own list made into the fact (`measure/e049_placement_control/inject.lab_steps`, by
    centre, nothing converted) and scored through part 1: every lab item found at place, the axis
    constant zero to float32 storage, no error."""
    from measure.e049_placement_control import inject
    steps = inject.lab_steps(lab.raw, 'lab-self-check', 'lab-v1')
    got, _full = profile.score_all(steps, lab, root)
    rows = {}
    for name, v in got['scores'].items():
        rows[name] = {ax: {k: v[ax][k] for k in ('found', 'found_at_place', 'missed', 'false', 'axis_constant_px')}
                      | {'joints_found': v[ax]['joints']['found'], 'joints_missed': v[ax]['joints']['missed']}
                      for ax in ('rows', 'cols')}
    return {'scores': rows, 'physical_errors': got['physical_errors']}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run_dir', type=Path)
    ap.add_argument('--lab', type=Path, required=True, help='the lab\'s v1 line list of the page')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--page', type=int, default=DEFAULT_PAGE)
    ap.add_argument('--root', type=Path, default=Path('.'),
                    help='the worktree root, for the record\'s port scores (scratch/e049-score/)')
    a = ap.parse_args(argv)
    out = run(a.run_dir, a.lab, a.out, a.page, a.root)
    print(f"wrote {a.out / 'residue.json'} and {a.out / 'residue.md'} in {out['elapsed_s']:.1f} s")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
