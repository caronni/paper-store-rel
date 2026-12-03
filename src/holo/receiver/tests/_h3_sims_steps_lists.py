"""The line lists and the confetti platen of the STEPPED stimuli
(STEP-TERMS-PLAN section 8), and the terms they are written from: D's dot
lines and S's joints as data, how often each dot and px appears, and the
version-2 truth list of a stepped capture (`line_list`, with a tilted
line's polyline, `_tilted_points`) and of a confetti platen
(`confetti_platen`).

Split out of ``_h3_sims_steps`` at its 1000-line cap (2026-11-21), the
pure line-list machinery on one side of the seam and the stimuli that
render on the other: this module renders nothing and reads no generator
(numpy and ``_h3_sims_field``'s confetti layout only), and
``_h3_sims_steps`` lays these terms on its renders (`step_coverage`,
`apply_joints`), writes the lists beside them and re-exports every name
the tests read through it.  The model, the matrix and the list's form are
``_h3_sims_steps``' module docstring.  ``_h3_fixture_build._cache_key``
hashes this module's source with the other stimulus modules.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from ._h3_sims_field import (CONFETTI_CUTS, CONFETTI_GUTTER_PX,
                             confetti_rotations)

if TYPE_CHECKING:
    from ._h3_sims_steps import StepBase

SOURCE_DIGEST = hashlib.sha256(
    Path(__file__).resolve().read_bytes()).hexdigest()

LINE_LIST_VERSION = 2
#: The tile of every base's format, cells a side (`pilots.TILE_CELLS`); the
#: confetti cuts run on its boundaries.
TILE_CELLS = 64


# ------------------------------------------------------------- the terms
@dataclass(frozen=True)
class DotLine:
    """One line of D on one page axis: the cell `cell` it changed, by
    `dots` dots, `sign` +1 dropped (the cell keeps k - d) or -1 repeated
    (the cell holds k + d)."""
    cell: int
    dots: int = 1
    sign: int = 1


@dataclass(frozen=True)
class PrintSteps:
    """D: the lines across the page's dot rows (`rows`, page axis 0) and
    across its dot columns (`cols`, page axis 1), each sorted by cell."""
    rows: tuple[DotLine, ...] = ()
    cols: tuple[DotLine, ...] = ()

    @property
    def empty(self) -> bool:
        return not self.rows and not self.cols


@dataclass(frozen=True)
class Joint:
    """One joint of S on one scan axis: `at_px` the first px after the band
    in the image the joints are laid on, `size_px` + lost or - doubled."""
    at_px: int
    size_px: int


@dataclass(frozen=True)
class ScanJoints:
    """S: whole scan rows (`rows`, capture axis 0) and scan columns (`cols`,
    capture axis 1) deleted or repeated, each sorted by position."""
    rows: tuple[Joint, ...] = ()
    cols: tuple[Joint, ...] = ()

    @property
    def empty(self) -> bool:
        return not self.rows and not self.cols


def dot_counts(n_dots: int, lines: tuple[DotLine, ...], k: int) -> np.ndarray:
    """How often each clean dot index along one axis is printed: 1, 0 for
    the last d dots of a thinned cell, 2 for the last d of a fattened one."""
    counts = np.ones(int(n_dots), np.int64)
    last = -1
    for line in lines:
        if line.sign not in (1, -1):
            raise ValueError(f"{line}: sign is +1 (dropped) or -1 (repeated)")
        if not 1 <= line.dots <= k - 1:
            raise ValueError(f"{line}: d is 1 to k - 1 = {k - 1} dots")
        if line.cell <= last:
            raise ValueError(f"{line}: lines are sorted, one per cell")
        end = (line.cell + 1) * k
        if line.cell < 0 or end > n_dots:
            raise ValueError(f"{line}: cell outside {n_dots // k} cells")
        counts[end - line.dots:end] = 1 - line.sign
        last = line.cell
    return counts


def joint_counts(n_px: int, joints: tuple[Joint, ...]) -> np.ndarray:
    """How often each px along one scan axis appears in the capture."""
    counts = np.ones(int(n_px), np.int64)
    floor = 0
    for joint in joints:
        size = int(joint.size_px)
        start = int(joint.at_px) - abs(size)
        if size == 0 or start < floor or joint.at_px >= n_px:
            raise ValueError(f"{joint}: joints are non-zero, sorted, apart "
                             f"and inside {n_px} px")
        counts[start:joint.at_px] = 0 if size > 0 else 2
        floor = int(joint.at_px)
    return counts


def joint_index(n_px: int, joints: tuple[Joint, ...]) -> np.ndarray:
    """The source px of each capture px along one scan axis: a lossy band
    skipped, a doubled band read twice as a block (two sensor segments
    overlapping see the same strip), so x >= X lands at x - l."""
    joint_counts(n_px, joints)
    pieces, start = [], 0
    for joint in joints:
        band = int(joint.at_px) - abs(int(joint.size_px))
        pieces.append(np.arange(start, band))
        if joint.size_px < 0:
            pieces.append(np.tile(np.arange(band, joint.at_px), 2))
        start = int(joint.at_px)
    pieces.append(np.arange(start, n_px))
    return np.concatenate(pieces).astype(np.int64)


def _cumulative(counts: np.ndarray) -> np.ndarray:
    return np.concatenate([[0], np.cumsum(counts)])


# ---------------------------------------------- the tilt, in the list
#: A tilted line's point spacing, capture px: linear between points, the
#: polyline leaves the line by at most theta * 32 / 4 px where it crosses a
#: lossy band (0.036 px at TILT_MRAD; inf.).
TILT_POINT_STEP_PX = 32


def _through(coord: float, joints: tuple[Joint, ...]) -> float | None:
    """A coordinate (px by centre) of the image S is laid on, in the
    capture: inside a lossy band the edge the band leaves; inside a doubled
    band, shown twice, None; at a band's edges `_edge_through`'s."""
    shift = 0
    for joint in joints:
        size = int(joint.size_px)
        lo, hi = joint.at_px - abs(size) - 0.5, joint.at_px - 0.5
        if coord <= lo:
            break
        if coord < hi:
            return None if size < 0 else lo - shift
        shift += size
    return coord - shift


def _tilted_points(end: float, scan: int, turned_hw: tuple[int, int],
                   capture_hw: tuple[int, int], tilt_mrad: float,
                   joints: ScanJoints) -> list[list[float]]:
    """The line at `end` along scan axis `scan` of the turned render, as
    the capture shows it after the tilt and S: [cross, along] at every
    TILT_POINT_STEP_PX capture px of the cross axis and its last, each read
    at its source px.  Tilted, the line is rows y = cy + (end - cy) / cos +
    tan (x - cx), columns x = cx + (end - cx) / cos - tan (y - cy)."""
    theta = tilt_mrad * 1e-3
    centre = ((turned_hw[0] - 1) / 2, (turned_hw[1] - 1) / 2)
    slope = math.tan(theta) * (1 if scan == 0 else -1)
    along_j, cross_j = (joints.rows, joints.cols)[::1 if scan == 0 else -1]
    n_cross = int(capture_hw[1 - scan])
    cross = np.unique(np.r_[np.arange(0, n_cross, TILT_POINT_STEP_PX),
                            n_cross - 1])
    source = (joint_index(int(turned_hw[1 - scan]), cross_j)[cross]
              if cross_j else cross)
    points = []
    for at, src in zip(cross.tolist(), source.tolist(), strict=True):
        along = _through(centre[scan] + (end - centre[scan]) / math.cos(theta)
                         + slope * (src - centre[1 - scan]), along_j)
        if along is not None:
            points.append([float(at), float(along)])
    return points


# --------------------------------------------------------- the line list
def _turn_axis(page_axis: int, rot_k: int,
               shape_hw: tuple[int, int]) -> tuple[int, int, float]:
    """Where a coordinate along rot0 axis `page_axis` lands after `rot_k`
    numpy quarter turns: (scan axis, a, b) with pos' = a pos + b."""
    axis, a, b = page_axis, 1, 0.0
    height, width = int(shape_hw[0]), int(shape_hw[1])
    for _ in range(rot_k % 4):
        # np.rot90 once: new[i, j] = old[j, W - 1 - i]
        if axis == 0:
            axis = 1
        else:
            axis, a, b = 0, -a, (width - 1) - b
        height, width = width, height
    return axis, a, b


def _edge_through(edge: float, cum: np.ndarray | None,
                  joints: tuple[Joint, ...] = ()) -> float:
    """An edge between px (a - 1, a), a = edge + 1/2, after S on its axis:
    the edge before the first surviving px at or past a (`cum` counts the
    capture px whose source lies before each px).  An edge inside a doubled
    band is printed twice and has no one place: refused."""
    if cum is None:
        return float(edge)
    a = int(round(edge + 0.5))
    for joint in joints:
        if joint.size_px < 0 and joint.at_px + joint.size_px < a < joint.at_px:
            raise ValueError(f"an edge at {edge} lies inside the doubled "
                             f"band of {joint}")
    a = min(max(a, 0), cum.size - 1)
    return float(cum[a]) - 0.5


def _joint_rows(joints: tuple[Joint, ...], cum: np.ndarray,
                key: str) -> list[dict]:
    out = []
    for index, joint in enumerate(joints):
        first = int(cum[joint.at_px])
        out.append({"id": f"J{key[0]}{index}", "k": index,
                    f"{key}_px": first - 0.5, "first_px": first,
                    f"{key}_clean_px": int(joint.at_px),
                    "loss_px": int(joint.size_px),
                    "width_px": int(joint.size_px),
                    "sign": 1 if joint.size_px > 0 else -1})
    return out


def _cell_edges(lines: tuple[DotLine, ...], n_dots: int, k: int,
                origin_px: int, px_per_dot: int) -> list[tuple[float, float]]:
    """Each line's changed cell as its two px edges in the rot0 render."""
    cum = _cumulative(dot_counts(n_dots, lines, k))
    return [(origin_px + cum[line.cell * k] * px_per_dot - 0.5,
             origin_px + cum[(line.cell + 1) * k] * px_per_dot - 0.5)
            for line in lines]


def _printer_line(line: DotLine, page_axis: str, ordinal: int,
                  position: float, extent: tuple[float, float],
                  scan_axis: str, px_per_dot: int, k: int) -> dict:
    # rows: [x, y] at the extent's two x; cols: [y, x] at its two y
    lo, hi = extent
    points = [[lo, position], [hi, position]]
    return {"id": f"{page_axis[0]}{ordinal}", "index": int(line.cell),
            "page_axis": page_axis, "dots": int(line.dots),
            "sign": int(line.sign),
            "step_px": float(line.sign * line.dots * px_per_dot),
            "cell_px": float(k * px_per_dot), "points": points}


def _conventions() -> dict:
    return {
        "px": "capture px (y, x), integer = pixel centre",
        "rows.points": "[x, y]: the row line at scan column x lies at scan "
                       "row y",
        "cols.points": "[y, x]: the column line at scan row y lies at scan "
                       "column x",
        "position": "the END of the changed cell along the scan axis in scan "
                    "order (the edge after it); a px whose centre is at or "
                    "past it belongs after the step; on an axis the turn "
                    "flips, the page-order start of that cell",
        "index": "the changed cell's index along its page axis in the clean "
                 "page (page_axis rows: page cell row)",
        "sign": "+1 a dropped line (the cell keeps k - dots dots), -1 a "
                "repeated one (the cell holds k + dots)",
        "step_px": "sign * dots * w_px_per_dot: cells after the line sit "
                   "step_px earlier than the lattice before it continued",
        "joints.lines.x_px": "the edge before first_px, the first capture "
                             "px after the band; x_clean_px that px before "
                             "S; loss_px = width_px signed, + px lost, - "
                             "px doubled",
        "row_joints": "the same on the scan rows (y_px, y_clean_px); not "
                      "read by compare.py",
        "page_affine_cells_to_px": "the clean device lattice of the turned "
                                   "page, cell edges; neither D nor S is in "
                                   "it",
    }


def _page_affine(rot_k: int, shape_hw: tuple[int, int], origin_px: int,
                 cell_px: int) -> list[list[float]]:
    """(y, x) = A (cell_row, cell_col, 1) of the clean lattice, turned."""
    ay, ay_a, ay_b = _turn_axis(0, rot_k, shape_hw)
    ax, ax_a, ax_b = _turn_axis(1, rot_k, shape_hw)
    affine = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
    for scan, a, b, column in ((ay, ay_a, ay_b, 0), (ax, ax_a, ax_b, 1)):
        affine[scan][column] = float(a * cell_px)
        affine[scan][2] = float(a * (origin_px - 0.5) + b)
    return affine


def _list_frame(base: StepBase, name: str, source: str, rot_k: int | None,
                tiff_name: str, tiff_sha256: str | None,
                shape_hw: tuple[int, int], affine: list[list[float]],
                axes: dict[str, list[dict]], col_joints: list[dict],
                row_joints: list[dict], truth: dict) -> dict:
    """The version-2 list both builders write (module docstring)."""
    ppd, k = float(base.px_per_dot), base.k
    return {
        "version": LINE_LIST_VERSION,
        "source": f"holo.receiver.tests._h3_sims_steps ({source})",
        "fixture": name, "base": base.name, "format_ref": base.format_ref,
        "dpi": base.dpi, "rot_k": rot_k, "k_dots": k, "scan": tiff_name,
        "scan_sha256": tiff_sha256,
        "scan_shape_hw": [int(shape_hw[0]), int(shape_hw[1])],
        "conventions": _conventions(), "page_affine_cells_to_px": affine,
        "pitch": {ax: {"cell_px": k * ppd, "w_px_per_dot": ppd}
                  for ax in ("rows", "cols")},
        **{ax: {"family": "printer", "count": len(axes[ax]),
                "w_px_per_dot": ppd, "lines": axes[ax]}
           for ax in ("rows", "cols")},
        "joints": {"family": "scanner", "axis": "cols",
                   "count": len(col_joints), "lines": col_joints},
        "row_joints": {"family": "scanner", "axis": "rows",
                       "count": len(row_joints), "lines": row_joints},
        "unclassified": [], "truth": truth}


def line_list(base: StepBase, steps: PrintSteps, joints: ScanJoints,
              rot_k: int, clean_dots_hw: tuple[int, int],
              rot0_shape_hw: tuple[int, int],
              capture_shape_hw: tuple[int, int], name: str,
              tiff_name: str, tiff_sha256: str,
              tilt_mrad: float = 0.0) -> dict:
    """The version-2 truth list of one stepped capture (module docstring);
    a tilted one's lines are `_tilted_points`."""
    k, ppd = base.k, base.px_per_dot
    turned_hw = (_turned_len(rot0_shape_hw, rot_k, 0),
                 _turned_len(rot0_shape_hw, rot_k, 1))
    origin = base.border_dots * ppd
    cum_scan = {0: _cumulative(joint_counts(_turned_len(rot0_shape_hw,
                                                        rot_k, 0),
                                            joints.rows))
                if joints.rows else None,
                1: _cumulative(joint_counts(_turned_len(rot0_shape_hw,
                                                        rot_k, 1),
                                            joints.cols))
                if joints.cols else None}
    height, width = int(capture_shape_hw[0]), int(capture_shape_hw[1])
    axes: dict[str, list[dict]] = {"rows": [], "cols": []}
    for page_axis, lines, n_dots in (("rows", steps.rows, clean_dots_hw[0]),
                                     ("cols", steps.cols, clean_dots_hw[1])):
        if not lines:
            continue
        scan, a, b = _turn_axis(0 if page_axis == "rows" else 1, rot_k,
                                rot0_shape_hw)
        scan_key = "rows" if scan == 0 else "cols"
        extent = (0.0, float(width - 1)) if scan == 0 else (
            0.0, float(height - 1))
        for ordinal, (line, (lo, hi)) in enumerate(zip(
                lines, _cell_edges(lines, n_dots, k, origin, ppd),
                strict=True)):
            end = max(a * lo + b, a * hi + b)
            position = (0.0 if tilt_mrad else _edge_through(
                end, cum_scan[scan], (joints.rows, joints.cols)[scan]))
            row = _printer_line(line, page_axis, ordinal, position, extent,
                                scan_key, ppd, k)
            if tilt_mrad:
                row["points"] = _tilted_points(end, scan, turned_hw,
                                               (height, width), tilt_mrad,
                                               joints)
            axes[scan_key].append(row)
    for key in axes:
        axes[key].sort(key=lambda row: row["points"][0][1])
    col_joints = (_joint_rows(joints.cols, cum_scan[1], "x")
                  if joints.cols else [])
    row_joints = (_joint_rows(joints.rows, cum_scan[0], "y")
                  if joints.rows else [])
    affine = np.asarray(_page_affine(rot_k, rot0_shape_hw, origin, k * ppd))
    if tilt_mrad:
        # the lattice tilted with the page (`tilt_image`'s R about c)
        cos, sin = math.cos(tilt_mrad * 1e-3), math.sin(tilt_mrad * 1e-3)
        turn, centre = np.array([[cos, sin], [-sin, cos]]), np.array(
            [(turned_hw[0] - 1) / 2, (turned_hw[1] - 1) / 2])
        affine = np.column_stack([turn @ affine[:, :2],
                                  centre + turn @ (affine[:, 2] - centre)])
    lst = _list_frame(
        base, name, "stepped simulation", int(rot_k), tiff_name, tiff_sha256,
        (height, width), affine.tolist(), axes, col_joints, row_joints,
        _truth(steps, joints))
    if tilt_mrad:
        lst["tilt_mrad"] = float(tilt_mrad)
        lst["conventions"].update(
            tilt_mrad="the sheet's tilt (`tilt_image`): a point q of the "
                      "turned render lands at c + R (q - c), R = [[cos, "
                      "sin], [-sin, cos]] on (y, x), c its centre px",
            points="a tilted line's polyline, linear between its points: "
                   "a point every TILT_POINT_STEP_PX capture px of the "
                   "cross axis, none where the END lies in a doubled band",
            page_affine_cells_to_px="the clean device lattice of the "
                                    "turned page, tilted; neither D nor S "
                                    "is in it")
    return lst


def _turned_len(rot0_shape_hw: tuple[int, int], rot_k: int, axis: int) -> int:
    shape = rot0_shape_hw if rot_k % 2 == 0 else rot0_shape_hw[::-1]
    return int(shape[axis])


def _truth(steps: PrintSteps, joints: ScanJoints) -> dict:
    return {"print_steps": {ax: [[l.cell, l.dots, l.sign]
                                 for l in getattr(steps, ax)]
                            for ax in ("rows", "cols")},
            "print_steps_columns": ["cell", "dots", "sign"],
            "scan_joints": {ax: [[j.at_px, j.size_px]
                                 for j in getattr(joints, ax)]
                            for ax in ("rows", "cols")},
            "scan_joints_columns": ["at_px (before S)", "size_px"]}


# ------------------------------------------------------------- confetti
def tile_cuts_px(lines: tuple[DotLine, ...], n_dots: int, k: int,
                 origin_px: int, px_per_dot: int,
                 cuts: int = CONFETTI_CUTS) -> list[int]:
    """The px where the stepped page's tile boundaries fall along one axis:
    the page's first px, every `cuts`-th part's first px, its end."""
    n_tiles = n_dots // (k * TILE_CELLS)
    if n_tiles % cuts:
        raise ValueError(f"{n_tiles} tiles do not cut into {cuts}")
    cum = _cumulative(dot_counts(n_dots, lines, k))
    return [int(origin_px + cum[part * (n_tiles // cuts) * TILE_CELLS * k]
                * px_per_dot) for part in range(cuts + 1)]


def confetti_platen(base: StepBase, rot0: np.ndarray, steps: PrintSteps,
                    clean_dots_hw: tuple[int, int], name: str,
                    tiff_name: str) -> tuple[np.ndarray, dict]:
    """The stepped render cut into quadrant scraps on its STEPPED tile
    boundaries, each pasted turned (`confetti_rotations`) with a paper
    gutter, and its line list: one segment per line per scrap."""
    k, ppd = base.k, base.px_per_dot
    origin = base.border_dots * ppd
    for lines, n_dots in ((steps.rows, clean_dots_hw[0]),
                          (steps.cols, clean_dots_hw[1])):
        n_tiles = n_dots // (k * TILE_CELLS)
        cut_cells = {part * (n_tiles // CONFETTI_CUTS) * TILE_CELLS - 1
                     for part in range(1, CONFETTI_CUTS)}
        if any(line.cell in cut_cells for line in lines):
            raise ValueError("a changed cell ends on a cut")
    ys = tile_cuts_px(steps.rows, clean_dots_hw[0], k, origin, ppd)
    xs = tile_cuts_px(steps.cols, clean_dots_hw[1], k, origin, ppd)
    rotations = confetti_rotations()
    scraps = []
    for quadrant, rot_k in enumerate(rotations):
        qy, qx = divmod(quadrant, CONFETTI_CUTS)
        scraps.append((qy, qx, rot_k, rot0[ys[qy]:ys[qy + 1],
                                           xs[qx]:xs[qx + 1]]))
    slot = max(max(s[3].shape[:2]) for s in scraps)
    gutter = CONFETTI_GUTTER_PX
    span = CONFETTI_CUTS * slot + (CONFETTI_CUTS + 1) * gutter
    platen = np.empty((span, span) + rot0.shape[2:], rot0.dtype)
    platen[...] = rot0[0, 0]
    axes: dict[str, list[dict]] = {"rows": [], "cols": []}
    edges = {"rows": _cell_edges(steps.rows, clean_dots_hw[0], k, origin, ppd)
             if steps.rows else [],
             "cols": _cell_edges(steps.cols, clean_dots_hw[1], k, origin, ppd)
             if steps.cols else []}
    for quadrant, (qy, qx, rot_k, scrap) in enumerate(scraps):
        turned = np.rot90(scrap, rot_k, axes=(0, 1))
        y0 = gutter + qy * (slot + gutter)
        x0 = gutter + qx * (slot + gutter)
        platen[y0:y0 + turned.shape[0], x0:x0 + turned.shape[1]] = turned
        for page_axis, lines, lo_px in (("rows", steps.rows, ys[qy]),
                                        ("cols", steps.cols, xs[qx])):
            hi_px = (ys[qy + 1] if page_axis == "rows" else xs[qx + 1])
            scan, a, b = _turn_axis(0 if page_axis == "rows" else 1, rot_k,
                                    scrap.shape[:2])
            key = "rows" if scan == 0 else "cols"
            offset = y0 if scan == 0 else x0
            extent = ((x0, x0 + turned.shape[1] - 1) if scan == 0
                      else (y0, y0 + turned.shape[0] - 1))
            for ordinal, (line, (lo, hi)) in enumerate(zip(
                    lines, edges[page_axis], strict=True)):
                # the scrap's px [lo_px, hi_px) have edges lo_px - 1/2 to
                # hi_px - 1/2: a cell is in the scrap when both its are
                if lo < lo_px - 0.5 or hi > hi_px - 0.5:
                    continue
                local = (lo - lo_px, hi - lo_px)
                end = max(a * local[0] + b, a * local[1] + b) + offset
                row = _printer_line(line, page_axis, ordinal, float(end),
                                    (float(extent[0]), float(extent[1])),
                                    key, ppd, k)
                row["id"] = f"q{quadrant}{row['id']}"
                row["scrap"] = quadrant
                row["scrap_rot_k"] = int(rot_k)
                axes[key].append(row)
    for key in axes:
        axes[key].sort(key=lambda row: (row["points"][0][1],
                                        row["points"][0][0]))
    lst = _list_frame(base, name, "stepped confetti", None, tiff_name, None,
                      (span, span), [[float(k * ppd), 0.0, 0.0],
                                     [0.0, float(k * ppd), 0.0]],
                      axes, [], [], _truth(steps, ScanJoints()))
    lst["conventions"].update(
        segments="a confetti line is a segment over its scrap (points at "
                 "the scrap's two ends); compare.py extends it beyond them",
        page_affine_cells_to_px="a placeholder diagonal: the platen holds "
                                "one lattice per scrap")
    lst["scraps"] = [{"quadrant": q, "rot_k": int(r),
                      "cut_y_px": [ys[qy], ys[qy + 1]],
                      "cut_x_px": [xs[qx], xs[qx + 1]],
                      "platen_yx": [gutter + qy * (slot + gutter),
                                    gutter + qx * (slot + gutter)]}
                     for q, (qy, qx, r, _s) in enumerate(scraps)]
    return platen, lst
