"""A scan's written file read back as a decode reads it (SAWTOOTH-TRUTH-
2026-11-27 section 3.9, the file checked against the call it was written
from): `read_back`.

At every placement of the scan the mapping's own assignment of the file's
lines to the window's cells runs (`assigned`: the lines `page_steps.
lines_near` hands the window's box, `place_sched.window_box`, read into the
window's local cells by `page_steps.steps_in_window` on the placement's
bare pose at its level), each stepped cell is turned into its page cell
index through the window's frame (`page_map.CellFrame.window_cells`), and
the lines so assigned are compared with the lines the call holds inside
the window, on its sighted indices alone.  A window AGREES where the two
are the same on both page axes, DIFFERS where they are not, and is REFUSED
where the assignment refuses the file there (or the window's region gives
no frame).  Nothing in the file changes.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from fractions import Fraction

import numpy as np

from holo.receiver import data
from holo.receiver.format.identity import FormatRow
from holo.receiver.lib import page_map, page_steps, sawtooth_file
from holo.receiver.lib.sawtooth_file import SawtoothFile
from holo.receiver.plugins import place, place_sched

from .scan import Scan
from .truth import lines as truth_lines
from .truth.pooled import PooledCall

#: The level's own raster for `page_steps.steps_in_window`: no crop origin
#: and an odd aperture width, whose lookup is the identity
#: (`aperture.lookup_yx`), so a native point lands in level px by centre,
#: the raster `page_map.pose_for`'s pose maps to.
LEVEL_RASTER: tuple[tuple[int, int], int] = ((0, 0), 1)

#: A line as compared: its page cell index, dots and sign.
Cell = tuple[int, int, int]


@dataclass(frozen=True)
class ReadBack:
    """The windows that agree, and those that differ and are refused, each
    named by its window and page with what differs or why."""

    agree: int
    differ: tuple[dict, ...]
    refused: tuple[dict, ...]

    def counts(self) -> dict[str, int]:
        return {"agree": int(self.agree), "differ": len(self.differ),
                "refused": len(self.refused)}


def window_shape(placement: data.Placement) -> tuple[int, int]:
    extent = placement.window_id[3]
    return (int(extent[2]) - int(extent[0]), int(extent[3]) - int(extent[1]))


def assigned(placement: data.Placement, fact: data.CaptureSteps,
             box_native: tuple[float, float, float, float],
             scale: Fraction) -> tuple:
    """The print slice the mapping's own assignment gives the placement's
    window from `fact`: the lines of the window's region `lines_near` its
    box `box_native` (native px), read into the window's local cells at the
    placement's affine at the level of scale `scale`, in the level's own
    raster.  A profile the mapping cannot apply raises
    `page_steps.TermsRefused`."""
    shape = window_shape(placement)
    own = page_map.CellFrame.window_cells(placement.rot_k, shape,
                                          placement.page_origin_yx)
    bare = page_map.pose_for(replace(placement, print_steps=(),
                                     scan_joints=()), own, scale)
    lines = page_steps.lines_near(fact, int(placement.region_index),
                                  box_native)
    return page_steps.steps_in_window(bare, lines, shape, int(fact.k),
                                      scale=scale,
                                      crop=LEVEL_RASTER).print_steps


def page_cells(placement: data.Placement,
               print_steps: tuple) -> dict[int, set[Cell]]:
    """A window's stepped cells as page cell indices, per page axis."""
    out: dict[int, set[Cell]] = {0: set(), 1: set()}
    if not print_steps:
        return out
    frame = page_map.CellFrame.window_cells(
        placement.rot_k, window_shape(placement), placement.page_origin_yx)
    for local, (cells, dots, signs) in enumerate(print_steps[:2]):
        page_axis = local if int(placement.rot_k) % 2 == 0 else 1 - local
        for cell, dot, sign in zip(np.asarray(cells).reshape(-1),
                                   np.asarray(dots).reshape(-1),
                                   np.asarray(signs).reshape(-1)):
            point = np.zeros((1, 2), np.int64)
            point[0, local] = int(cell)
            index = int(frame.page_cells_of(point)[0, page_axis])
            out[page_axis].add((index, int(dot), int(sign)))
    return out


def page_span(placement: data.Placement, page_axis: int,
              n_cells: int) -> tuple[int, int]:
    """The page cell indices a window's planned cells cover on one page
    axis, on the page."""
    height, width = window_shape(placement)
    frame = page_map.CellFrame.window_cells(
        placement.rot_k, (height, width), placement.page_origin_yx)
    corners = frame.page_cells_of(np.asarray([[0, 0], [height - 1,
                                                       width - 1]]))
    lo, hi = sorted(int(v) for v in corners[:, page_axis])
    return max(lo, 0), min(hi, int(n_cells) - 1)


def read_back(file: SawtoothFile, placements: Sequence[data.Placement],
              scan: Scan, row: FormatRow, call: PooledCall) -> ReadBack:
    """Every placement's window read back (the module doc)."""
    fact = sawtooth_file.to_fact(file)
    levels = {int(level.index): level for level in scan.capture.levels}
    regions = {int(region.region_index): region for region in scan.regions}
    axes = {(int(found.page), int(found.axis)): found for found in call.axes}
    agree, differ, refused = 0, [], []
    for placement in placements:
        level = levels[int(placement.level_index)]
        named = {"window": [int(placement.level_index),
                            int(placement.region_index),
                            *(int(v) for v in placement.window_id[3])],
                 "page": int(placement.page)}
        region = regions.get(int(placement.region_index))
        frame = None if region is None else place.region_frame(
            region, level, row.pitch_in, scan.capture.dpi,
            scan.capture.platen_backing)
        if frame is None:
            refused.append({**named, "why": "its region gives no frame"})
            continue
        box = place_sched.window_box(frame, placement.window_id[3])
        try:
            steps = assigned(placement, fact, box, level.scale)
        except page_steps.TermsRefused as exc:
            refused.append({**named, "why": str(exc)})
            continue
        found = page_cells(placement, steps)
        apart = {}
        for page_axis in (0, 1):
            call_axis = axes.get((int(placement.page), page_axis))
            if call_axis is None:
                continue
            state = np.asarray(call_axis.state)
            lo, hi = page_span(placement, page_axis, state.size)
            called = {(int(line.index), int(line.dots), int(line.sign))
                      for line in call_axis.lines
                      if lo <= int(line.index) <= hi}
            read = {cell for cell in found[page_axis]
                    if lo <= cell[0] <= hi
                    and state[cell[0]] != truth_lines.STATE_BLIND}
            if called != read:
                apart[sawtooth_file.AXES[page_axis]] = {
                    "called_not_assigned": sorted(called - read),
                    "assigned_not_called": sorted(read - called)}
        if apart:
            differ.append({**named, **apart})
        else:
            agree += 1
    return ReadBack(agree, tuple(differ), tuple(refused))
