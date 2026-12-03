"""The truth reading and the pooled call on the simulated colour page with lines on both page
axes, two-dot lines and joints on both scan axes (`steps-color-ds-rot1`, k = 3, 1200 dpi, 6 px a
cell, turned a quarter on the scanner), and on its twin tilted 4.5 mrad
(`steps-color-ds-rot1-tilt`), SAWTOOTH-TRUTH-2026-11-27 section 4 step A.

Every cell of the page is known from its emit (the base's `page000_gt.npy`, a solid k x k block
a cell).  The tiles read are three whole tile columns and three whole tile rows, the first, the
middle and the last (`_tiles_read`): every cell row is crossed by `MIN_BANDS` bands read without
a break, so that the gap across a tile's edge is measured as any other, every cell column
likewise, and a band reaches from the page's first tile to its last, across which the tilted
page's drift is measured.  Each tile and plane is read (`truth.reading.read_tile`) from a start
grid taken from the page's own list (`_start_grid`: its clean lattice, turned and tilted, with
the planted lines on the dots and the joints on the scan, linearised over the tile) and shifted
by a seeded amount under half a dot on each axis, which the tile's lock has to take out, as it
takes out a placed window's error on a real page.  The tiles become bands and the bands are
pooled (`truth.pooled.pooled_call`), with every plane and with yellow alone (one certified plane
must be enough); the call is compared with the planted list, every planted line and joint
counted: a joint beyond the page's first or last read cell on its scan axis (one such: 4009.5 px
on scan y, past the last cell centre at 3918 px) is counted apart as BEYOND, since no truth
reaches it; one inside the page and not found is missed, whether the call sighted its place or
not.

The tilted page is told by place: every planted line at its cell with its dots and sign, every
planted joint at its position, nothing else.  The page turned a quarter and not tilted lies
square to the scanner, where a joint sits on one cell index in every band and a line and a joint
are told by their form (the brief, 3.3): every planted line at its cell, told by form, and every
planted joint, which cuts one cell and loses a whole number of dots (all of this page's joints
are 2 px, one dot at 2 px a dot), a line of those dots at the cell it cuts, which maps cells to
px as the joint does; nothing else; but for the two places the ledger below names, which are
pinned as they read.

PIN LEDGER -- one `assert_measured` pin a plane set, `SQUARE_MERGES` (what the call made, on the
square page, of the two planted joints that stand on or beside a planted row line).  2026-11-27:
first measured on main at d104768a, whose truth library is the INTERMEDIATE state of
SAWTOOTH-TRUTH step A committed as c792001f (the area render, the square rule told by form, no
size floor on joints, each band's own split of a line's load).  That state reads row line 228
and the joint at 1472.5 px on it as one joint of 3.5 px (yellow alone 3.6 px) at the joint's
place, and row line 538 and the joint at 3291.5 px two cells from it as one joint of 2.7 px at
3298.6 px, where the two put 4 px on four gaps; so neither line is called and the second joint
is not found at its place.  Before this pin both stood as strict expected failures that held
nothing.  A change that tells the two apart re-pins them here with its cause.

THE LEDGER of what the call gave on these pages, 2026-11-27, on the tiles above with the shifted
starts (each the same as from all 100 tiles and unshifted starts, but for the merged joint's
bands, 3 against 10, and the cell it is said to stand at, 577 against 537):
steps-color-ds-rot1-tilt, every plane and yellow alone: 21 of 21 row lines and 25 of 25 column
lines at their cells with their dots and sign, none told by form; the 4 scan-row joints and the
6 scan-column joints within 2.4 px of their seam and 0.14 px of their size, none told by form;
the joint at 4009.5 px beyond the page; nothing else; both axes told, 2.6 cells of drift.
steps-color-ds-rot1 (square), every plane and yellow alone: both axes untold (0.04 to 0.05 cells
of drift); 19 of 21 row lines and 25 of 25 column lines at their cells, all told by form; the 4
scan-row joints and 4 of the 6 scan-column joints written as one-dot lines at the cells they
cut; the two merges pinned above; nothing else.

Slow-gated (HOLO3_RUN_SLOW_TESTS=1): it reads the cached stepped colour group and no decode
runs.  The tiles are read on a pool of threads, as `--facts` maps them, as many as
there are tile-planes to read or cores to read them on.
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pytest

from holo.receiver.tests import _h3_sims, _h3_sims_steps, _h3_steps_support, _h3_support
from holo.receiver.tests import _h3_sims_steps_lists as lists
from holo.sawtooth.truth import reading
from holo.sawtooth.truth.lines import MIN_BANDS
from holo.sawtooth.truth.pooled import DRIFT_MIN_CELLS, PooledCall, pooled_call

#: The colour base: k, px a dot and its page in cells; a tile's side in cells.
K, PX_PER_DOT, CELLS, TILE = 3, 2, 640, lists.TILE_CELLS
CELL_PX = float(K * PX_PER_DOT)
#: A joint of the call stands within one cell of the planted seam: it is placed at the middle
#: of the deficit, the cut cell's centre in each band, which on a square page is the same cell
#: in every band.
TOLERANCE_PX = CELL_PX
#: The start's error a tile's lock takes out: a seeded shift of each tile's start on each scan
#: axis, under half a dot (1 px here), as a placed window's grid misses a tile (on page 7 of
#: e049 the lock moved it 1.5 px at the median, measure/e049_truth_lines).
START_SHIFT_PX, START_SHIFT_SEED = 0.7, 20261127
#: The plane sets called: every plane, and yellow alone.
PLANE_SETS = {"cmy": (0, 1, 2), "yellow": (2,)}
#: The page axis of the row lines and the scan axis of the scan-column joints (x).
ROW_AXIS, X_SCAN = 0, 1

#: The pin of the PIN LEDGER above: per plane set, the row lines not called, the joints called
#: at a planted joint (planted px, called px, called size px, told by form), the planted joints
#: not called, and the joints called at no planted joint (px, size px, told by form).
SQUARE_MERGES = {
    "cmy": {"row lines not called": [228, 538],
            "joints called at a planted joint": [(1472.5, 1470.5, 3.5, True)],
            "planted joints not called": [3291.5],
            "joints called at no planted joint": [(3298.6, 2.7, True)]},
    "yellow": {"row lines not called": [228, 538],
               "joints called at a planted joint": [(1472.5, 1470.5, 3.6, True)],
               "planted joints not called": [3291.5],
               "joints called at no planted joint": [(3298.6, 2.7, True)]},
}


def _tiles_read() -> list[tuple[int, int]]:
    """The tiles read (the module doc): every tile of `MIN_BANDS` tile columns and of as many
    tile rows, spread from the page's first tile to its last."""
    tiles = CELLS // TILE
    spread = {int(v) for v in np.linspace(0, tiles - 1, MIN_BANDS).round()}
    return [(ty, tx) for ty in range(tiles) for tx in range(tiles)
            if ty in spread or tx in spread]


def _cumulated(counts: np.ndarray) -> np.ndarray:
    """Where each index's start lands: the counts of the indices before it, summed."""
    return np.concatenate([[0], np.cumsum(counts)])


def _start_grid(listed: dict, r0: int, c0: int) -> np.ndarray:
    """The tile's grid from the page's own list: the clean lattice of the turned and tilted
    page (`page_affine_cells_to_px`), each cell edge moved by the planted lines on the dots
    before it and by the planted joints on the scan before it, linearised over the tile."""
    truth = listed["truth"]
    grid_r, grid_c = np.meshgrid(np.linspace(r0, r0 + TILE, 9), np.linspace(c0, c0 + TILE, 9),
                                 indexing="ij")
    cells = np.c_[grid_r.ravel(), grid_c.ravel()]
    dots = np.arange(CELLS * K + 1, dtype=np.float64)
    printed = np.zeros_like(cells)
    for axis, key in ((0, "rows"), (1, "cols")):
        lines = tuple(lists.DotLine(int(c), int(d), int(s))
                      for c, d, s in truth["print_steps"][key])
        printed[:, axis] = np.interp(cells[:, axis] * K, dots,
                                     _cumulated(lists.dot_counts(CELLS * K, lines, K))) / K
    affine = np.asarray(listed["page_affine_cells_to_px"], np.float64)
    points = np.c_[printed, np.ones(len(cells))] @ affine.T
    for scan, key in ((0, "rows"), (1, "cols")):
        joints = tuple(lists.Joint(int(at), int(size)) for at, size in truth["scan_joints"][key])
        if joints:
            # the turned page's length on this scan axis: the capture's, with the px lost put back
            source_px = int(listed["scan_shape_hw"][scan]) + sum(j.size_px for j in joints)
            cum = _cumulated(lists.joint_counts(source_px, joints))
            points[:, scan] = np.interp(points[:, scan] + 0.5, np.arange(cum.size), cum) - 0.5
    design = np.c_[cells, np.ones(len(cells))]
    solution, *_ = np.linalg.lstsq(design, points, rcond=None)
    return solution.T


def _page(name: str, root: Path) -> dict:
    _h3_support.skip_unless_slow_lane(f"the stepped colour page {name}")
    reason = _h3_sims.producer_unavailable_reason()
    if reason is not None:
        pytest.skip(reason)
    import tifffile

    outdir = _h3_steps_support.steps_group("color", root)
    capture = _h3_sims_steps.capture_steps(outdir, name)
    listed = _h3_sims_steps.load_lines(outdir, name)
    image = tifffile.imread(capture.tiff)
    planes = [np.ascontiguousarray(image[..., c]) for c in range(3)]
    packed = np.load(capture.emit_dir / "page000_gt.npy")
    cells = np.unpackbits(packed, axis=-1)[:, :CELLS * K, :CELLS * K][:, ::K, ::K]
    tiles = CELLS // TILE
    shifts = np.random.default_rng(START_SHIFT_SEED).uniform(
        -START_SHIFT_PX, START_SHIFT_PX, size=(tiles, tiles, 2))
    jobs = [(ty, tx, plane) for ty, tx in _tiles_read() for plane in range(3)]

    def read(job: tuple[int, int, int]) -> tuple[int, tuple[int, int], int, reading.TileReading]:
        ty, tx, plane = job
        known = cells[plane, ty * TILE:(ty + 1) * TILE, tx * TILE:(tx + 1) * TILE].astype(
            np.float64)
        start = _start_grid(listed, ty * TILE, tx * TILE)
        start[:, 2] += shifts[ty, tx]
        return 0, (ty, tx), plane, reading.read_tile(planes, [(plane,)], known,
                                                     (ty * TILE, tx * TILE), start)

    with ThreadPoolExecutor(min(len(jobs), os.process_cpu_count() or 1)) as pool:
        readings = list(pool.map(read, jobs))
    return {"listed": listed, "readings": readings}


@pytest.fixture(scope="module")
def square(tmp_path_factory: pytest.TempPathFactory) -> dict:
    return _page("steps-color-ds-rot1", tmp_path_factory.mktemp("truth-sims"))


@pytest.fixture(scope="module")
def tilted(tmp_path_factory: pytest.TempPathFactory) -> dict:
    return _page("steps-color-ds-rot1-tilt", tmp_path_factory.mktemp("truth-sims-tilt"))


def _planted(listed: dict) -> tuple[dict[int, list[tuple[int, int, int]]],
                                    dict[int, list[tuple[float, float]]]]:
    """The planted lines per page axis and joints per scan axis (position as read, size)."""
    steps = listed["truth"]["print_steps"]
    lines = {axis: [(int(c), int(d), int(s)) for c, d, s in steps[key]]
             for axis, key in ((0, "rows"), (1, "cols"))}
    joints = {0: [(float(j["y_px"]), float(j["loss_px"])) for j in listed["row_joints"]["lines"]],
              1: [(float(j["x_px"]), float(j["loss_px"])) for j in listed["joints"]["lines"]]}
    return lines, joints


def _cut_cell(series: list, axis: int, position_px: float) -> int | None:
    """The cell index of a page axis whose centre, the median over its bands, is nearest a scan
    position; None where no band reads one within a cell of it."""
    rows = np.stack([np.where(s.usable, s.centre_px, np.nan) for s in series if s.axis == axis])
    with np.errstate(all="ignore"):
        middle = np.nanmedian(rows, axis=0)
    finite = np.flatnonzero(np.isfinite(middle))
    if finite.size == 0:
        return None
    best = int(finite[np.argmin(np.abs(middle[finite] - position_px))])
    return best if abs(middle[best] - position_px) <= CELL_PX else None


def _summary(call: PooledCall, listed: dict, series: list) -> dict:
    """Every planted line and joint against the call, and what the call holds besides: a planted
    joint is FOUND by a joint of the call within `TOLERANCE_PX`, or WRITTEN AS A LINE by a line
    of its whole dots and sign at the cell it cuts, where the call told that line by its form;
    it is BEYOND where it stands outside the page's read cells on its scan axis, else
    MISSED."""
    lines, joints = _planted(listed)
    out: dict = {"axes": {}, "joints": {}}
    called = {found.axis: {(l.index, l.dots, l.sign): l for l in found.lines}
              for found in call.axes}
    used_lines: set[tuple[int, int, int, int]] = set()
    for found in call.axes:
        planted = set(lines[found.axis])
        at_cell = sorted(planted & set(called[found.axis]))
        used_lines |= {(found.axis,) + key for key in at_cell}
        out["axes"][found.axis] = {
            "told": found.told, "drift_cells": round(found.drift_cells, 2),
            "scan_axis": found.scan_axis, "at_cell": at_cell,
            "square_at_cell": sum(called[found.axis][key].square for key in at_cell),
            "missed": sorted(planted - set(called[found.axis]))}
    along = {found.scan_axis: found.axis for found in call.axes}
    for scan in call.scan_axes:
        entries = list(scan.joints)
        used: set[int] = set()
        found_rows, written, beyond, missed = [], [], [], []
        ends = [s.centre_px[s.usable] for s in series if s.scan_axis == scan.scan_axis]
        reach = (min(float(e.min()) for e in ends if e.size),
                 max(float(e.max()) for e in ends if e.size))
        for at, size in joints[scan.scan_axis]:
            near = [i for i, j in enumerate(entries)
                    if i not in used and abs(j.position_px - at) <= TOLERANCE_PX]
            if near:
                best = min(near, key=lambda i: abs(entries[i].position_px - at))
                used.add(best)
                j = entries[best]
                found_rows.append((at, round(j.position_px - at, 2), size, round(j.size_px, 2),
                                   j.square))
                continue
            axis = along.get(scan.scan_axis)
            cell = None if axis is None else _cut_cell(series, axis, at)
            dots = int(round(size / PX_PER_DOT))
            key = None if cell is None else (cell, abs(dots), 1 if dots > 0 else -1)
            line = None if key is None else called[axis].get(key)
            if line is not None and line.square and (axis,) + key not in used_lines:
                used_lines.add((axis,) + key)
                written.append((at, size, key))
            elif not reach[0] <= at <= reach[1]:
                beyond.append((at, size))
            else:
                missed.append((at, size))
        others = [(round(j.position_px, 1), round(j.size_px, 2), j.bands, j.square, j.cells)
                  for i, j in enumerate(entries) if i not in used]
        out["joints"][scan.scan_axis] = {
            "found": found_rows, "written_as_line": written, "beyond": beyond, "missed": missed,
            "others": others, "sighted_px": [(round(lo, 1), round(hi, 1))
                                             for lo, hi in scan.sighted_px]}
    for found in call.axes:
        out["axes"][found.axis]["false"] = sorted(
            key for key in called[found.axis] if (found.axis,) + key not in used_lines)
    return out


def _calls(page: dict) -> dict[str, dict]:
    """The summary of the pooled call of each plane set."""
    out = {}
    for label, planes in PLANE_SETS.items():
        chosen = [r for r in page["readings"] if r[2] in planes]
        series = reading.band_series(chosen, (CELLS, CELLS))
        out[label] = _summary(pooled_call(series, K, CELL_PX), page["listed"], series)
        print(label, json.dumps(out[label], default=str))
    return out


def _inside(listed: dict, scan_axis: int, summary: dict) -> list[float]:
    """The planted joints of a scan axis that stand inside the page's read cells."""
    beyond = {at for at, _size in summary["joints"][scan_axis]["beyond"]}
    return [at for at, _size in _planted(listed)[1][scan_axis] if at not in beyond]


def _merges(summary: dict) -> dict:
    """What `SQUARE_MERGES` pins, read from one call's summary."""
    rows, x_joints = summary["axes"][ROW_AXIS], summary["joints"][X_SCAN]
    return {"row lines not called": [cell for cell, _dots, _sign in rows["missed"]],
            "joints called at a planted joint": [
                (at, round(at + offset, 1), round(size_px, 1), square)
                for at, offset, _size, size_px, square in x_joints["found"]],
            "planted joints not called": [at for at, _size in x_joints["missed"]],
            "joints called at no planted joint": [
                (at, round(size_px, 1), square)
                for at, size_px, _bands, square, _cells in x_joints["others"]]}


def test_the_square_page_tells_every_line_and_one_dot_joint_by_its_form(square):
    """On a page square to the scanner no axis is told by place, every planted line the call
    makes is told by its form, and a joint that cuts a cell and loses one dot is written as a
    one-dot line at that cell; the two places where a joint stands on or beside a line are
    pinned (`SQUARE_MERGES`)."""
    for label, summary in _calls(square).items():
        for axis, part in summary["axes"].items():
            assert not part["told"] and part["drift_cells"] < DRIFT_MIN_CELLS, (label, axis, part)
            assert part["false"] == [], (label, axis, part)
            assert part["square_at_cell"] == len(part["at_cell"]), (label, axis, part)
        assert summary["axes"][1 - ROW_AXIS]["missed"] == [], (label, summary["axes"])
        _h3_support.assert_measured(f"{label}: the square page's line-and-joint merges",
                                    _merges(summary), SQUARE_MERGES[label])
        merged = set(SQUARE_MERGES[label]["planted joints not called"]) | {
            at for at, *_rest in SQUARE_MERGES[label]["joints called at a planted joint"]}
        for scan_axis, part in summary["joints"].items():
            written = [at for at, _size, (_cell, dots, _sign) in part["written_as_line"]
                       if dots == 1]
            expected = [at for at in _inside(square["listed"], scan_axis, summary)
                        if at not in merged]
            assert written == expected and len(written) == len(part["written_as_line"]), (
                label, scan_axis, part)
            if scan_axis != X_SCAN:
                assert part["found"] == part["missed"] == part["others"] == [], (
                    label, scan_axis, part)


def test_the_tilted_page_calls_every_planted_line_and_joint_by_where_it_stands(tilted):
    """On a tilted page both axes are told by place: every planted line at its cell with its
    dots and sign, every planted joint inside the page at its position, none told by form,
    nothing else, with every plane and with yellow alone."""
    for label, summary in _calls(tilted).items():
        for axis, part in summary["axes"].items():
            assert part["told"], (label, axis, part)
            assert part["missed"] == [] and part["false"] == [], (label, axis, part)
        for scan_axis, part in summary["joints"].items():
            assert part["missed"] == [] and part["others"] == [], (label, scan_axis, part)
            assert part["written_as_line"] == [], (label, scan_axis, part)
            assert not any(square for *_rest, square in part["found"]), (label, part["found"])
