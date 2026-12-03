"""The detector's synthetic stimuli, shared by the sawtooth tool's test modules (with the
detector from the receiver's `_h3_steps_support` on 2026-11-26, so that no test module imports
another's fixtures).

Plain functions, never fixtures.  What is here:

* `axis_with_joints`, `region_profile`, `rule_line`, `rule_profile`: synthetic profiles of the
  detector's shape;
* `gate_raster()`: the planted raster the measurement and the command read in the fast lane
  (`_h3_step_raster.render`, cached per process), and `gate_tiff(path)`, the same raster as a
  scan the command opens (`GATE_FORMAT`).

Importing this module builds nothing.
"""
from __future__ import annotations

import dataclasses
import functools
from pathlib import Path

import numpy as np

from holo.receiver.tests import _h3_step_raster as raster
from holo.sawtooth import detect
from holo.sawtooth.detect import _profile

#: `gate_raster`'s two column joints (native px, the loss in px): the middles of the gaps at 0.3
#: and 0.7 of its column schedule, one each side of `GATE_RASTER_SPLIT_X`.
GATE_RASTER_JOINTS_X: tuple[tuple[int, int], ...] = ((291, 1), (541, 1))
GATE_RASTER_SPLIT_X: int = 409
GATE_RASTER_DOT_PX: int = 2
#: A grey format of `gate_raster`'s cell: k = 2 dots of 1/600 in, a 4 px cell at 1200 dpi.
GATE_FORMAT: str = "c2-k-r0700@53x37"


@functools.lru_cache(maxsize=None)
def gate_raster() -> tuple[np.ndarray, dict]:
    """k = 2, 200 cells of 4 px (dots of `GATE_RASTER_DOT_PX`, so the format's 1/300 in at 1200
    dpi), turned 4.5 mrad, one plane, 818 px a side: a row line at gaps of 9 to 17 cells, a column
    line every 13 cells and two lossy column joints of 1 px (`GATE_RASTER_JOINTS_X`).  Cut at
    `GATE_RASTER_SPLIT_X` into two regions of 409 px a side across, each reads a schedule on both
    axes and its own one column joint; the rows, 409 px long, carry no strong dropped track
    (measured 2026-11-24, `test_measure`'s PIN LEDGER).  Returns the plane and the truth."""
    n, k = 200, 2
    rows = [(t, 1, 1) for t in raster.schedule(n, (9, 17), 8, 5)]
    cols = [(t, 1, 1) for t in raster.schedule(n, (13, 13), 10, 6)]
    (plane,), truth = raster.render(n, k, rows, cols, joints_x=list(GATE_RASTER_JOINTS_X),
                                    theta=0.0045, n_planes=1, dot_px=GATE_RASTER_DOT_PX)
    plane.flags.writeable = False
    return plane, truth


def gate_tiff(path: Path) -> Path:
    """`gate_raster`'s plane written as a grey TIFF at `path` (the survey reads one region of it,
    (20, 20) to (796, 796), at 1100 to 1200 dpi declared; 2026-11-26)."""
    import tifffile

    tifffile.imwrite(path, np.asarray(gate_raster()[0]))
    return path


def axis_with_joints(axis: str, pitch: float, joints: tuple,
                     field_px: tuple[float, float] = (float("nan"), float("nan")),
                     ) -> _profile.AxisProfile:
    """A measured axis profile at `pitch` holding `(position, sign, bands)` joints, no line, its
    field along the axis `field_px` (not read by default, so it covers no position:
    `measure.covers`)."""
    def joint(position, sign, bands):
        return _profile.Joint(
            axis=axis, position_px=position, position_mad_px=0.1, size_px=2.0, size_sd_px=0.1,
            width_px=2, size_if_doubled_px=2.0 - pitch, sign=sign, sign_reader="content",
            origin="scan frame", kind=detect.KIND_JOINT, confidence=0.9,
            polyline=np.zeros((0, 2)), stats=dict(bands=bands))
    empty = _profile._empty_axis(axis, "", ())
    return dataclasses.replace(empty, measured=True, reason="", device_pitch_px=pitch,
                               field_px=tuple(float(v) for v in field_px),
                               joints=tuple(joint(*row) for row in joints))


def region_profile(rows: _profile.AxisProfile, cols: _profile.AxisProfile,
                   measured: bool = True) -> _profile.StepProfile:
    """A region's k = 2 profile of 512 px a side from its two axes."""
    return _profile.StepProfile(k=2, shape_hw=(512, 512), origin_yx=(0, 0), n_planes=1,
                                measured=measured, reason="", rows=rows, cols=cols)


def rule_line(sign: int, reader: str, residue: int = 1, along: float = 100.0,
              axis: str = "rows", k: int = 2) -> _profile.StepLine:
    """One detector line across 0 to 500 px, its END at `along` (px edge) rising 1 px, read
    `sign` by `reader`, a cell of 8 px."""
    points = np.asarray([[0.0, along], [500.0, along + 1.0]])
    return _profile.StepLine(
        axis=axis, polyline=points, polyline_raw=points + 0.25, residue=residue,
        dots=residue if sign >= 0 else k - residue, sign=sign, sign_reader=reader, kind="line",
        confidence=0.9, step_px=4.0, step_sd_px=0.2, pitch_px=8.0,
        stats=dict(end_reading="gain" if sign < 0 else "loss"))


def rule_profile(lines, k: int = 2, pitch: float = 8.0) -> _profile.StepProfile:
    """A k-dot profile of 4096 px a side whose rows hold `lines`, both axes measured at
    `pitch`."""
    empty = _profile._empty_axis("cols", "", ())
    rows = dataclasses.replace(_profile._empty_axis("rows", "", ()), measured=True,
                               device_pitch_px=pitch, lines=tuple(lines))
    return _profile.StepProfile(k=k, shape_hw=(4096, 4096), origin_yx=(0, 0), n_planes=1,
                                measured=True, reason="", rows=rows,
                                cols=dataclasses.replace(empty, measured=True,
                                                         device_pitch_px=pitch))
