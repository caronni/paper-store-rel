"""from_windows.py: the sawtooth command's truth reading (`holo.sawtooth.truth`) run on one scan
and one decode snapshot from the decode's own placed windows, and scored against the lab's list.

    PYTHONPATH=src:. env/bin/python -m measure.e049_truth_lines.from_windows SCAN \
        --dpi-force 2400 --format REF --facts FACTS --out DIR \
        [--reference LIST] [--sawtooth FILE] [--page N] [--threads N] [--tiles R0:R1,C0:C1]

WHAT IT RUNS, for the scan and the snapshot:
1. The scan opened as the sawtooth command opens it (`holo.sawtooth.scan.open_scan`, its planes
   in a temporary folder under DIR that is removed at the end) and the snapshot read by the
   receiver's reader (`holo.receiver.snapshot.read`).  The snapshot's placements of this scan
   (by capture id; refused by name where it holds none) and every certificate on the pages they
   stand on, gathered by this script's own `gather`.
2. Per certified tile and plane: the tile's printed cells of that plane from the receiver's
   `plugins.field_tiers.certified_template` (tile (ty, tx) is page cell rows 64 ty .. and
   columns 64 tx ..; a cmy8 certificate's stream is its plane), the owner among this scan's
   placements (`truth.reading.tile_owners`, each placement with its level's px per cell), its
   start grid (`truth.reading.start_grid`) and the reading (`truth.reading.read_tile`), on a
   pool of threads, one tile with its planes a task; a reading that raises is counted with its
   reason.  `--tiles` reads only the tiles of the given tile rows and columns.
3. The band series (`truth.reading.band_series`) and the pooled call (`truth.pooled.pooled_call`)
   with the format's k and the scan's declared cell size.

THE START FROM PLACED WINDOWS, per tile-plane read: the lock's move of the grid from the start
grid at the tile's middle cell (page cell 64 ty + 32, 64 tx + 32), in native px (the length of
the move) and in cells of the start grid's pitch, and the change of the 2 x 2 in percent (the
largest change of an entry over the start's largest entry, the measure the reading's own
`PITCH_CHANGE_MAX` guards); REFUSED where the block fit never took (its residual NaN: the
affine stayed the start's plus the first shift), a lower bound of the lock's refusals, since a
fit the `PITCH_CHANGE_MAX` guard refuses on a later round keeps the earlier round's finite
residual; POOR where the score is under `TILE_SCORE_MIN`; and the certified tile-planes with no
placement of this scan over them.

THE SCORE against the lab's list (`file_vs_lab.reference_axis`: printer lines are its lines with
wandering false, their 'index' the page's cell index on that axis; joints its wandering lines,
each at the median of its points' along coordinate).  The list is one page's: the page scored
is `--page`, or the one page the read tiles stand on (refused where they stand on more), and a
page whose rows do not run along scan y is refused, since the list's joints are named as the
file's are, by scan axis, and its lines by page axis.  Lines BY CELL INDEX, per page axis, one
to one: AT INDEX where a called line stands at the reference index; else ONE OFF where a called
line stands at the index - 1 (early) or + 1 (late) that no reference line holds and no other
reference took, the earlier first; else MISSED, split by the index's state: BLIND or SIGHTED
with no line; a missed index where a called joint stands on that axis (one of `Joint.cells`) is
said beside it, with whether that joint was told by its form (`Joint.square`), the one place a
line can be taken for a joint.  A called line left over is FALSE: one off a reference line
already held, or at no reference line within one cell.  The lines told by their form
(`Line.square`) are counted.  Dots and sign compared on every line at index or one off (the
reference's from its step_px and w_px_per_dot, as `file_vs_lab` reads them).  Joints BY SCAN
POSITION, per scan axis ('rows' joints at a scan row, 'cols' at a scan column), paired within
`file_vs_lab.JOINT_TOL_PX` nearest first, one to one, for the reason that module states: FOUND
(the call's size against the list's step_px), MISSED (whether its position lies in a sighted
stretch of the call), FALSE (each with its position, size and bands); found and false each say
how many were told by form.  Beside it, with `--sawtooth`, the blind detector's file scored by
`file_vs_lab.score`, after the file is held to the snapshot's `CaptureSteps` of this scan
(`store_folds_steps.profiles_equal`, by this script's own `check_file`), so that it is the file
the decode ran under; refused by name where the snapshot holds none or another.

WRITES under DIR: result.json (every number of the table and the lists; the sha256 of the
truth modules read at the start; the call per axis and
scan axis; the start's distributions; the counts), readings.npz (every tile reading: page, tile,
plane, owner's level and window, start and locked affine, score, residual, and per page axis its
scan axis and per cell its centre, quality and usable flag), table.txt.  No
clock enters what is computed (wall time is taken around the steps and reported), no randomness.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
import tempfile
import time
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import partial
from typing import Any

import numpy as np

from measure.e049_truth_lines import file_vs_lab

TILE_CELLS: int = 64
DEFAULT_THREADS: int = 8
AXIS_NAMES: tuple[str, ...] = ('rows', 'cols')


# ------------------------------------------------------------------ the inputs
def parse_tiles(spec: str | None) -> tuple[range, range] | None:
    """'R0:R1,C0:C1' as the tile rows and columns to read (half open); None reads every tile."""
    if spec is None:
        return None
    try:
        rows, cols = (part.split(':') for part in spec.split(','))
        out = (range(int(rows[0]), int(rows[1])), range(int(cols[0]), int(cols[1])))
    except (ValueError, IndexError):
        raise ValueError(f"--tiles {spec!r}: expected R0:R1,C0:C1") from None
    if not len(out[0]) or not len(out[1]):
        raise ValueError(f"--tiles {spec!r}: an empty range")
    return out


def selected(tile_yx: tuple[int, int], tiles: tuple[range, range] | None) -> bool:
    return tiles is None or (tile_yx[0] in tiles[0] and tile_yx[1] in tiles[1])


def gather(facts: Sequence[object], capture_id: str, facts_name: str
           ) -> tuple[tuple[Any, ...], dict[tuple[int, int, int, str], Any]]:
    """This scan's placements and every certificate on the pages they stand on, refused by name
    where the snapshot holds no placement of the scan or no certificate there."""
    from holo.receiver import data
    placements = tuple(f for f in facts if isinstance(f, data.Placement)
                       and getattr(f, 'capture_id', None) == capture_id)
    if not placements:
        raise ValueError(f"{facts_name}: no placement of this scan (capture {capture_id})")
    pages = sorted({int(p.page) for p in placements})
    certificates = {(int(f.page), int(f.ty), int(f.tx), str(f.stream_id)): f for f in facts
                    if isinstance(f, data.Certificate) and int(f.page) in pages}
    if not certificates:
        raise ValueError(f"{facts_name}: no certificate on the pages {pages} this scan's "
                         f"placements stand on")
    return placements, certificates


def check_file(facts: Sequence[object], file_fact: Any, capture_id: str, facts_name: str,
               file_name: str) -> None:
    """The sawtooth file is the one the decode ran under: its fact (`sawtooth_file.to_fact`)
    equals the snapshot's `CaptureSteps` of this scan; refused by name where there is none or
    another."""
    from holo.receiver import data, store_folds_steps
    standing = [f for f in facts if isinstance(f, data.CaptureSteps) and f.capture_id == capture_id]
    if not standing:
        raise ValueError(f"{facts_name}: no CaptureSteps of this scan (capture {capture_id}): the "
                         f"decode ran under no sawtooth file, so {file_name} is not its file")
    if not store_folds_steps.profiles_equal(file_fact, standing[0]):
        raise ValueError(f"the sawtooth file {file_name} is not the CaptureSteps {facts_name} "
                         f"holds for this scan: give the file the decode was run with")


def scored_page(pages: Sequence[int], wanted: int | None) -> int:
    """The one page the list is scored on: `wanted`, which the read tiles must stand on, or the
    one page they stand on."""
    if wanted is not None:
        if wanted not in pages:
            raise ValueError(f"--page {wanted}: no tile read on it (pages {sorted(pages)})")
        return int(wanted)
    if len(set(pages)) != 1:
        raise ValueError(f"the read tiles stand on pages {sorted(set(pages))}; the list is one "
                         f"page's: name it with --page")
    return int(next(iter(pages)))


def owners(placements: Sequence[Any], ppc: Sequence[float], page_cells_yx: tuple[int, int]
           ) -> dict[tuple[int, int, int], int]:
    """Per (page, ty, tx) the owner's index into `placements`: `truth.reading.tile_owners` on each
    page's placements, each with its level's px per cell; a tile no placement covers is absent."""
    from holo.sawtooth.truth.reading import tile_owners
    out: dict[tuple[int, int, int], int] = {}
    for page in sorted({int(p.page) for p in placements}):
        members = [i for i, p in enumerate(placements) if int(p.page) == page]
        found = tile_owners([(placements[i], float(ppc[i])) for i in members], page_cells_yx)
        out.update({(page, int(ty), int(tx)): members[index] for (ty, tx), index in found.items()})
    return out


# ------------------------------------------------------------------ the reading
@dataclass(frozen=True)
class Job:
    """One certified tile and plane to read: its address, its owner (index, level, px per
    cell) and its start grid."""

    page: int
    tile_yx: tuple[int, int]
    plane: int
    owner: int
    level: int
    ppc: float
    start: np.ndarray


@dataclass(frozen=True)
class Outcome:
    job: Job
    reading: Any | None
    failure: str | None


def known_of(row: Any, geometry: Any, job: Job, certificates: Mapping, memo: dict
             ) -> np.ndarray | None:
    """The tile's printed cells of the job's plane as (1, 64, 64), 1 ink, 0 none, NaN unknown
    (`field_tiers.certified_template`); None where it gives no template."""
    from holo.receiver.plugins import field_tiers
    template = field_tiers.certified_template(row, geometry, job.page, job.tile_yx, job.plane,
                                              certificates, memo)
    if template is None:
        return None
    cells = np.asarray(template.page_cells_yx, np.int64)
    known = np.full((TILE_CELLS, TILE_CELLS), np.nan)
    known[cells[:, 0] - TILE_CELLS * job.tile_yx[0],
          cells[:, 1] - TILE_CELLS * job.tile_yx[1]] = np.asarray(template.bits, np.float64)
    return known[None]


def read_tile_jobs(jobs: Sequence[Job], planes: Sequence[np.ndarray], channels: Mapping[int, tuple[int, ...]],
                   row: Any, geometry: Any, certificates: Mapping) -> list[Outcome]:
    """One tile's jobs (its planes), read one after the other; a failure is said, never raised."""
    from holo.sawtooth.truth.reading import read_tile
    memo: dict = {}
    out = []
    for job in jobs:
        try:
            known = known_of(row, geometry, job, certificates, memo)
            if known is None:
                out.append(Outcome(job, None, 'no certified template'))
                continue
            origin = (TILE_CELLS * job.tile_yx[0], TILE_CELLS * job.tile_yx[1])
            out.append(Outcome(job, read_tile(planes, [channels[job.plane]], known, origin,
                                              job.start), None))
        except Exception as exc:  # noqa: BLE001 - a tile's failure is counted with its reason
            out.append(Outcome(job, None, f'{type(exc).__name__}: {exc}'))
    return out


def start_move(start: np.ndarray, locked: np.ndarray, tile_yx: tuple[int, int]
               ) -> tuple[np.ndarray, float, float]:
    """The lock's move from the start grid at the tile's middle cell: (dy, dx) px, the move in
    cells of the start's pitch, the 2 x 2's change in percent (module doc)."""
    from holo.receiver.lib.page_map import pitch_of
    middle = np.array([TILE_CELLS * tile_yx[0] + TILE_CELLS / 2,
                       TILE_CELLS * tile_yx[1] + TILE_CELLS / 2])
    move = (locked[:, :2] @ middle + locked[:, 2]) - (start[:, :2] @ middle + start[:, 2])
    change = float(np.abs(locked[:, :2] - start[:, :2]).max() / np.abs(start[:, :2]).max())
    return move, float(np.hypot(*move) / pitch_of(start[:, :2])), 100.0 * change


def spread(values: Sequence[float]) -> dict[str, float | int | None]:
    v = np.asarray([x for x in values if np.isfinite(x)], np.float64)
    if not v.size:
        return dict(n=0, median=None, p95=None, max=None)
    return dict(n=int(v.size), median=round(float(np.median(v)), 4),
                p95=round(float(np.percentile(v, 95)), 4), max=round(float(v.max()), 4))


# ------------------------------------------------------------------ the score
def reference_of(listed: Mapping) -> dict[str, dict[str, Any]]:
    """Per page axis name the list's printer lines {index: (dots, sign)} and its joints."""
    out = {}
    for name in AXIS_NAMES:
        ref = file_vs_lab.reference_axis(dict(listed), name)
        out[name] = dict(lines={int(p['index']): (p['dots'], p['sign']) for p in ref['printers']},
                         joints=[dict(index=int(j['index']), position_px=float(j['along_px']),
                                      step_px=j['step_px']) for j in ref['joints']])
    return out


def score_lines(axis_call: Any, ref_lines: Mapping[int, tuple[int | None, int | None]],
                joint_cells: Mapping[int, bool]) -> dict[str, Any]:
    """One page axis' called lines against the reference's printer lines (module doc);
    `joint_cells` maps each cell index of this axis where a called joint stands to whether a
    joint there was told by its form."""
    from holo.sawtooth.truth.lines import STATE_BLIND, STATE_LINE, STATE_NONE
    called = {int(line.index): line for line in axis_call.lines}
    state = np.asarray(axis_call.state)
    refs = sorted(ref_lines)
    at = [q for q in refs if q in called]
    used = set(at)
    one_off: list[dict[str, int]] = []
    missed: dict[str, list[int]] = dict(blind=[], sighted_none=[])
    at_joint: list[dict[str, Any]] = []
    for q in refs:
        if q in called:
            continue
        near = [c for c in (q - 1, q + 1) if c in called and c not in used and c not in ref_lines]
        if near:
            one_off.append(dict(index=q, called=near[0], cells=near[0] - q))
            used.add(near[0])
            continue
        missed['blind' if state[q] == STATE_BLIND else 'sighted_none'].append(q)
        if q in joint_cells:
            at_joint.append(dict(index=q, by_form=bool(joint_cells[q])))
    false = []
    for c in sorted(set(called) - used):
        line = called[c]
        nearest = min(refs, key=lambda q: abs(q - c), default=None)
        false.append(dict(index=c, dots=int(line.dots), sign=int(line.sign),
                          mean_dots=round(float(line.mean_dots), 4), se_dots=round(float(line.se_dots), 4),
                          bands=int(line.bands), nearest_reference=nearest,
                          why=('one off a line already held' if nearest is not None
                               and abs(nearest - c) <= 1 else 'at no reference line within one cell')))
    differ = []
    for q, c in [(q, q) for q in at] + [(e['index'], e['called']) for e in one_off]:
        mine = (int(called[c].dots), int(called[c].sign))
        theirs = ref_lines[q]
        if theirs[0] is not None and mine != tuple(theirs):
            differ.append(dict(index=q, called=c, call=list(mine), reference=list(theirs)))
    return dict(
        told=bool(axis_call.told), reference=len(refs), called=len(called),
        called_by_form=sum(1 for line in axis_call.lines if line.square), at_index=len(at),
        one_off=len(one_off), missed=sum(len(v) for v in missed.values()),
        missed_split={k: len(v) for k, v in missed.items()}, missed_at_joint=len(at_joint),
        missed_at_joint_by_form=sum(1 for e in at_joint if e['by_form']), false=len(false),
        dots_or_sign_differ=len(differ),
        states=dict(sighted_line=int((state == STATE_LINE).sum()),
                    sighted_none=int((state == STATE_NONE).sum()),
                    blind=int((state == STATE_BLIND).sum())),
        one_off_lines=one_off, missed_indices=missed, missed_at_joint_list=at_joint,
        false_lines=false, differ=differ)


def score_joints(joints: Sequence[Any], sighted_px: Sequence[tuple[float, float]],
                 ref_joints: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """One scan axis' joints against the reference's, by position (module doc)."""
    tol = file_vs_lab.JOINT_TOL_PX
    pairs = sorted((abs(j.position_px - r['position_px']), a, b) for a, j in enumerate(joints)
                   for b, r in enumerate(ref_joints) if abs(j.position_px - r['position_px']) <= tol)
    held: dict[int, int] = {}
    taken: set[int] = set()
    for _d, a, b in pairs:
        if a not in held and b not in taken:
            held[a] = b
            taken.add(b)

    def sighted(x: float) -> bool:
        return any(lo <= x <= hi for lo, hi in sighted_px)
    found = [dict(index=ref_joints[b]['index'], reference_px=round(ref_joints[b]['position_px'], 2),
                  call_px=round(float(joints[a].position_px), 2),
                  offset_px=round(float(joints[a].position_px - ref_joints[b]['position_px']), 2),
                  size_px=round(float(joints[a].size_px), 3), reference_step_px=ref_joints[b]['step_px'],
                  size_minus_step_px=(None if ref_joints[b]['step_px'] is None else
                                      round(float(joints[a].size_px) - ref_joints[b]['step_px'], 3)),
                  bands=int(joints[a].bands), by_form=bool(joints[a].square))
             for a, b in sorted(held.items(), key=lambda t: ref_joints[t[1]]['index'])]
    missed = [dict(index=r['index'], reference_px=round(r['position_px'], 2),
                   sighted=sighted(r['position_px']))
              for b, r in enumerate(ref_joints) if b not in taken]
    false = [dict(position_px=round(float(j.position_px), 2), size_px=round(float(j.size_px), 3),
                  size_dots=round(float(j.size_dots), 3), se_px=round(float(j.se_px), 3),
                  bands=int(j.bands), by_form=bool(j.square))
             for a, j in enumerate(joints) if a not in held]
    return dict(reference=len(ref_joints), called=len(joints), found=len(found),
                found_by_form=sum(1 for f in found if f['by_form']), missed=len(missed),
                missed_sighted=sum(1 for m in missed if m['sighted']), false=len(false),
                false_by_form=sum(1 for f in false if f['by_form']),
                found_list=found, missed_list=missed, false_list=false)


def score_call(call: Any, reference: Mapping[str, Mapping[str, Any]], page: int) -> dict[str, Any]:
    """The pooled call of `page` against the reference: lines per page axis, joints per scan
    axis (scan axis 0 against the list's 'rows' joints, 1 against its 'cols'); refused where a
    page axis of `page` does not run along the scan axis of its name (module doc)."""
    joint_cells: dict[int, dict[int, bool]] = {0: {}, 1: {}}
    for scan in call.scan_axes:
        for joint in scan.joints:
            for pg, axis, cell in joint.cells:
                if pg == page:
                    mine = joint_cells[int(axis)]
                    mine[int(cell)] = mine.get(int(cell), False) or bool(joint.square)
    lines = {}
    for axis_call in call.axes:
        if axis_call.page == page:
            name = AXIS_NAMES[axis_call.axis]
            if axis_call.scan_axis != axis_call.axis:
                raise ValueError(f"page {page}: its {name} run along scan axis "
                                 f"{axis_call.scan_axis}; the list's joints are by scan axis and "
                                 f"its lines by page axis, which this score holds to be one")
            lines[name] = score_lines(axis_call, reference[name]['lines'], joint_cells[axis_call.axis])
    joints = {}
    for scan in call.scan_axes:
        name = AXIS_NAMES[scan.scan_axis]
        joints[name] = score_joints(scan.joints, scan.sighted_px, reference[name]['joints'])
    for name in AXIS_NAMES:
        joints.setdefault(name, score_joints((), (), reference[name]['joints']))
    return dict(lines=lines, joints=joints)


def blind_score(path: pathlib.Path, reference_path: pathlib.Path) -> dict[str, Any]:
    """The file the decode ran under, scored by `file_vs_lab.score`: its totals and joints."""
    result = file_vs_lab.score(path, reference_path)
    return dict(file=str(path), totals=result['totals'],
                joints={a: result['joints'][a]['counts'] for a in AXIS_NAMES},
                full=result)


# ------------------------------------------------------------------ the record
def call_json(call: Any) -> dict[str, Any]:
    from holo.sawtooth.truth.lines import STATE_BLIND, STATE_LINE, STATE_NONE
    axes = []
    for a in call.axes:
        state = np.asarray(a.state)
        axes.append(dict(
            page=a.page, axis=AXIS_NAMES[a.axis], scan_axis=a.scan_axis, told=bool(a.told),
            drift_cells=round(float(a.drift_cells), 4),
            noise_dots={str(p): round(float(v), 5) for p, v in a.noise_dots.items()},
            counts=dict(line=int((state == STATE_LINE).sum()), none=int((state == STATE_NONE).sum()),
                        blind=int((state == STATE_BLIND).sum())),
            lines=[dict(index=int(x.index), dots=int(x.dots), sign=int(x.sign),
                        mean_dots=round(float(x.mean_dots), 4), se_dots=round(float(x.se_dots), 4),
                        bands=int(x.bands), square=bool(x.square)) for x in a.lines]))
    scans = [dict(scan_axis=s.scan_axis,
                  sighted_px=[[round(float(lo), 1), round(float(hi), 1)] for lo, hi in s.sighted_px],
                  joints=[dict(position_px=round(float(j.position_px), 2), size_px=round(float(j.size_px), 3),
                               size_dots=round(float(j.size_dots), 3), se_dots=round(float(j.se_dots), 4),
                               se_px=round(float(j.se_px), 3), bands=int(j.bands), square=bool(j.square),
                               cells=[list(c) for c in j.cells])
                          for j in s.joints]) for s in call.scan_axes]
    return dict(rounds=call.rounds, axes=axes, scan_axes=scans)


def table(new: Mapping[str, Any], blind: Mapping[str, Any] | None) -> str:
    """The one table: the new reading beside the blind detector's file."""
    out = ['lines   source        ref  at-index  one-off  missed(blind/sighted-none; at a joint/by form)  '
           'false  dots/sign-differ  told  by form']
    for name in AXIS_NAMES:
        s = new['lines'].get(name)
        if s is not None:
            m = s['missed_split']
            split = f"({m['blind']}/{m['sighted_none']}; {s['missed_at_joint']}/{s['missed_at_joint_by_form']})"
            out.append(f"{name:<7} new reading  {s['reference']:>4}  {s['at_index']:>8}  {s['one_off']:>7}  "
                       f"{s['missed']:>6} {split:<39}{s['false']:>5}  {s['dots_or_sign_differ']:>16}  "
                       f"{'yes' if s['told'] else 'no':>4}  {s['called_by_form']:>7}")
        if blind is not None:
            t = blind['totals'][name]
            out.append(f"{name:<7} blind file   {t['reference_lines']:>4}  {t['at_cell']:>8}  "
                       f"{t['one_off']:>7}  {t['missed']:>6} {'(-)':<39}{t['false']:>5}  "
                       f"{t['dots_or_sign_differ']:>16}     -        -   (+{t['at_joint']} at a joint, "
                       f"{t['duplicates']} duplicates)")
    out.append('joints  source        ref  found(by form)  missed(sighted)  false(by form)')
    for name in AXIS_NAMES:
        j = new['joints'][name]
        out.append(f"{name:<7} new reading  {j['reference']:>4}  {j['found']:>5} ({j['found_by_form']})"
                   f"{'':>6}{j['missed']:>6} ({j['missed_sighted']}){'':>6}{j['false']:>5} ({j['false_by_form']})")
        if blind is not None:
            b = blind['joints'][name]
            out.append(f"{name:<7} blind file   {b['reference']:>4}  {b['found']:>5} (-){'':>6}"
                       f"{b['missed']:>6} (-){'':>6}{b['false']:>5} (-)")
    return '\n'.join(out)


def readings_arrays(outcomes: Sequence[Outcome], placements: Sequence[Any]) -> dict[str, np.ndarray]:
    read = [o for o in outcomes if o.reading is not None]

    def axis(name: str, field: str) -> np.ndarray:
        return np.stack([getattr(getattr(o.reading, name), field) for o in read]) if read else np.zeros((0, 64))
    moves = [start_move(o.job.start, o.reading.affine, o.job.tile_yx) for o in read]
    return dict(
        page=np.asarray([o.job.page for o in read], np.int16),
        tile_yx=np.asarray([o.job.tile_yx for o in read], np.int16).reshape(-1, 2),
        plane=np.asarray([o.job.plane for o in read], np.int8),
        owner_level=np.asarray([o.job.level for o in read], np.int16),
        owner_ppc=np.asarray([o.job.ppc for o in read], np.float64),
        owner_window=np.asarray([[placements[o.job.owner].window_id[1], placements[o.job.owner].window_id[2],
                                  *placements[o.job.owner].window_id[3]] for o in read],
                                np.int64).reshape(-1, 6),
        start_affine=np.asarray([o.job.start for o in read], np.float64).reshape(-1, 2, 3),
        affine=np.asarray([o.reading.affine for o in read], np.float64).reshape(-1, 2, 3),
        score=np.asarray([o.reading.score for o in read], np.float64),
        block_rms_px=np.asarray([o.reading.block_rms_px for o in read], np.float64),
        move_px=np.asarray([m[0] for m in moves], np.float64).reshape(-1, 2),
        move_cells=np.asarray([m[1] for m in moves], np.float64),
        jacobian_change_pct=np.asarray([m[2] for m in moves], np.float64),
        rows_scan_axis=np.asarray([o.reading.rows.scan_axis for o in read], np.int8),
        cols_scan_axis=np.asarray([o.reading.cols.scan_axis for o in read], np.int8),
        **{f'{name}_{field}': axis(name, field) for name in AXIS_NAMES
           for field in ('centre_px', 'quality', 'usable')})


# ------------------------------------------------------------------ the run
def run(scan_path: pathlib.Path, dpi: float, format_ref: str, facts_path: pathlib.Path,
        out_dir: pathlib.Path, reference_path: pathlib.Path, sawtooth_path: pathlib.Path | None,
        threads: int, tiles: tuple[range, range] | None, page: int | None = None) -> dict[str, Any]:
    from holo.receiver import snapshot
    from holo.receiver.format import identity
    from holo.receiver.format.identity import Family
    from holo.receiver.lib import sawtooth_file
    from holo.sawtooth.scan import open_scan
    from holo.sawtooth.truth.pooled import pooled_call
    from holo.sawtooth.truth.reading import TILE_SCORE_MIN, band_series, channels_of, start_grid
    from holo.sawtooth import truth
    sources = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
               for path in sorted(pathlib.Path(truth.__file__).parent.glob('*.py'))}
    out_dir.mkdir(parents=True, exist_ok=True)
    if (out_dir / 'result.json').exists():
        raise ValueError(f"refusing to overwrite {out_dir / 'result.json'}")
    wall: dict[str, float] = {}
    row = identity.resolve_format_ref(format_ref)
    geometry = identity.build_site_geometry(row)
    streams = [s.stream_id for s in row.streams]
    facts = snapshot.read(facts_path)
    page_cells = (int(row.tiles_yx[0]) * TILE_CELLS, int(row.tiles_yx[1]) * TILE_CELLS)
    with tempfile.TemporaryDirectory(prefix='scan-', dir=out_dir) as work:
        t0 = time.perf_counter()
        scan = open_scan(scan_path, dpi, True, format_ref, pathlib.Path(work))
        wall['open_scan_s'] = time.perf_counter() - t0
        t0 = time.perf_counter()
        placements, certificates = gather(facts, scan.capture.capture_id, facts_path.name)
        if sawtooth_path is not None:
            check_file(facts, sawtooth_file.to_fact(sawtooth_file.read(sawtooth_path)),
                       scan.capture.capture_id, facts_path.name, sawtooth_path.name)
        levels = {int(level.index): level for level in scan.capture.levels}
        ppc = [float(levels[int(p.level_index)].ppc) for p in placements]
        planes = scan.planes()
        channels = {i: channels_of(len(planes), i, row.family == Family.K) for i in range(len(streams))}
        wanted = sorted(key for key in certificates if selected(key[1:3], tiles))
        owner_of = owners(placements, ppc, page_cells)
        no_owner, by_tile = [], {}
        for page, ty, tx, stream in wanted:
            owner = owner_of.get((page, ty, tx))
            if owner is None:
                no_owner.append([page, ty, tx, stream])
                continue
            by_tile.setdefault((page, ty, tx), []).append(Job(
                page=page, tile_yx=(ty, tx), plane=streams.index(stream), owner=owner,
                level=int(placements[owner].level_index), ppc=ppc[owner],
                start=start_grid(placements[owner])))
        wall['gather_owners_s'] = time.perf_counter() - t0
        t0 = time.perf_counter()
        with ThreadPoolExecutor(max_workers=threads) as pool:
            parts = list(pool.map(partial(read_tile_jobs, planes=planes, channels=channels, row=row,
                                          geometry=geometry, certificates=certificates),
                                  by_tile.values()))
        outcomes = [o for part in parts for o in part]
        wall['reading_s'] = time.perf_counter() - t0
        capture_id = scan.capture.capture_id
        declared_px, k = float(scan.declared_px), int(scan.k)
        del planes, scan
    read = [o for o in outcomes if o.reading is not None]
    t0 = time.perf_counter()
    series = band_series([(o.job.page, o.job.tile_yx, o.job.plane, o.reading) for o in read], page_cells)
    call = pooled_call(series, k, declared_px)
    wall['call_s'] = time.perf_counter() - t0
    listed = json.loads(reference_path.read_text())
    reference = reference_of(listed)
    scored = scored_page(sorted({o.job.page for o in read}), page)
    scores = {str(scored): score_call(call, reference, scored)}
    blind = None if sawtooth_path is None else blind_score(sawtooth_path, reference_path)
    counts: dict[str, dict[str, int]] = {}
    for o in outcomes:
        c = counts.setdefault(streams[o.job.plane], dict(read=0, poor=0, refused=0, failed=0))
        if o.reading is None:
            c['failed'] += 1
        else:
            c['read'] += 1
            c['poor'] += int(o.reading.score < TILE_SCORE_MIN)
            c['refused'] += int(not np.isfinite(o.reading.block_rms_px))
    for _pg, _ty, _tx, stream in no_owner:
        counts.setdefault(stream, dict(read=0, poor=0, refused=0, failed=0))
        counts[stream]['no_owner'] = counts[stream].get('no_owner', 0) + 1
    moves = [start_move(o.job.start, o.reading.affine, o.job.tile_yx) for o in read]
    start = {}
    for level in sorted({o.job.level for o in read}):
        mine = [i for i, o in enumerate(read) if o.job.level == level]
        start[str(level)] = dict(
            tile_planes=len(mine), ppc=read[mine[0]].job.ppc,
            move_px=spread([float(np.hypot(*moves[i][0])) for i in mine]),
            move_cells=spread([moves[i][1] for i in mine]),
            jacobian_change_pct=spread([moves[i][2] for i in mine]),
            refused=sum(1 for i in mine if not np.isfinite(read[i].reading.block_rms_px)),
            poor=sum(1 for i in mine if read[i].reading.score < TILE_SCORE_MIN))
    text = '\n\n'.join(f'page {pg}\n' + table(scores[pg], blind) for pg in scores)
    result = dict(
        scan=str(scan_path), capture_id=capture_id, facts=str(facts_path), format=format_ref,
        reference=str(reference_path), sawtooth=None if sawtooth_path is None else str(sawtooth_path),
        tiles=None if tiles is None else [[tiles[0].start, tiles[0].stop], [tiles[1].start, tiles[1].stop]],
        truth_sources_sha256=sources, k=k, declared_cell_px=declared_px, threads=threads, placements=len(placements),
        certified_tile_planes=len(wanted), no_owner=len(no_owner), no_owner_list=no_owner,
        counts=counts, failures=[dict(page=o.job.page, tile_yx=list(o.job.tile_yx),
                                      plane=streams[o.job.plane], reason=o.failure)
                                 for o in outcomes if o.reading is None],
        start_from_windows=start, call=call_json(call), score=scores,
        blind_file=None if blind is None else {key: blind[key] for key in ('file', 'totals', 'joints')},
        blind_file_score=None if blind is None else blind['full'],
        wall_s={key: round(value, 2) for key, value in wall.items()}, table=text)
    np.savez_compressed(out_dir / 'readings.npz', **readings_arrays(outcomes, placements))
    (out_dir / 'table.txt').write_text(text + '\n')
    (out_dir / 'result.json').write_text(json.dumps(result, indent=1) + '\n')
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('scan', type=pathlib.Path)
    parser.add_argument('--dpi-force', type=float, required=True)
    parser.add_argument('--format', required=True)
    parser.add_argument('--facts', type=pathlib.Path, required=True)
    parser.add_argument('--out', type=pathlib.Path, required=True)
    parser.add_argument('--reference', type=pathlib.Path, default=None)
    parser.add_argument('--sawtooth', type=pathlib.Path, default=None)
    parser.add_argument('--page', type=int, default=None)
    parser.add_argument('--threads', type=int, default=DEFAULT_THREADS)
    parser.add_argument('--tiles', default=None)
    args = parser.parse_args(argv)
    from measure.e049_truth_lines import inputs
    result = run(args.scan, args.dpi_force, args.format, args.facts, args.out,
                 args.reference or inputs.REFERENCE, args.sawtooth, args.threads, parse_tiles(args.tiles),
                 args.page)
    print(result['table'])
    print(f"tile-planes: {result['certified_tile_planes']} certified, {result['no_owner']} without an owner; "
          f"by plane {json.dumps(result['counts'])}")
    print(f"start from windows: {json.dumps(result['start_from_windows'])}")
    print(f"wall: {json.dumps(result['wall_s'])}")
    print(f"wrote {args.out}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
