"""The step facts (STEP-TERMS-PLAN section 3): one capture's step profile.

Split out of ``data`` at its 1000-line seam (2026-11-21), the way
``store_folds_steps`` was split out of ``store_folds``: ``data`` re-exports
every name here, so ``data.CaptureSteps`` and ``data.StepAxis`` are the
spellings the store, the snapshot, the descriptor and the rows keep using.
This module imports nothing from ``data`` (no cycle).  It holds:

- ``StepAxis``, one analysis axis of a profile, a snapshot class by name;
- ``CaptureSteps``, the fact itself, what a ``--sawtooth`` file gives the
  mapping (``lib/sawtooth_file.to_fact``);
- ``StepsMeasured`` and its ``StepsAxisMark``, the event a folded
  ``--sawtooth`` file appends beside the fact for pane A
  (``lib/sawtooth_file.to_event``), in ``data.Event``.

``Placement.print_steps`` and ``Placement.scan_joints``, the terms a pose
was fitted with, stay in ``data`` with the placement.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class StepAxis:
    """One analysis axis of a `CaptureSteps`: `rows` (lines that step scan
    y, joints at a fixed scan ROW) or `cols` (scan x, joints at a fixed
    scan COLUMN), what the mapping reads and nothing else.  Every position
    is NATIVE PX BY CENTRE, as the sawtooth file carries it
    (`lib/sawtooth_file`); a line's cross coordinate is a px index.
    float32 holds a native px to 2^-9 px below 32768 px (A4 at 2400 dpi is
    28,064 px high), far under the detector's per-line MAD of 0.25 px
    (STEP-TERMS-PLAN section 1); readers coerce before arithmetic."""

    #: One float32 (n_i, 2) polyline per line, `[cross, along]` (rows:
    #: [x, y], the line at scan column x lies at scan row y; cols: [y, x]),
    #: at the END of the thinned (for a gain the fattened) cell.
    polylines: tuple[np.ndarray, ...]
    #: int16 per line: its survey region's index, 0 or more.
    region: np.ndarray
    #: int8 per line: its size in dots (1 or more; k per cell, from the
    #: format).
    dots: np.ndarray
    #: int8 per line: +1 dropped, -1 repeated.
    sign: np.ndarray
    #: float32 per joint: its position along the axis, the first px after
    #: the band, and its signed size (+ px lost, - px doubled).
    joint_position_px: np.ndarray
    joint_size_px: np.ndarray


@dataclass(frozen=True)
class CaptureSteps:
    """One capture's step profile (STEP-TERMS-PLAN section 3), as its
    sawtooth file gives it: the print's dropped or repeated dot lines (D,
    in px, not yet in cells) and the scanner's joints (S) before any pose,
    the file's regions, and per region and analysis axis the cell size the
    window fit looks for.  One writer, written once (an identical re-fold
    accepted, a different one an integrity error); durable, folded ahead
    of the surveys; it mints nothing, the windows being the survey's, whose
    regions the file's are (`store_folds_steps`)."""

    capture_id: str
    #: Dots per cell along an axis, from the file (`declared.cell_dots`),
    #: held to the format's (`color_sites.cell_dots_of`) where the engine
    #: folds it (`engine._Engine._fold_sawtooth`).
    k: int
    #: Per region of the file, in its order: int16 (R,) its survey index;
    #: int64 (R, 2) its native corner (y, x) and its extent (h, w), px.
    region_index: np.ndarray
    region_origin_yx: np.ndarray
    region_extent_px: np.ndarray
    #: float64 (R, 2): per region the cell size the window fit looks for on
    #: `rows` (along scan y) and `cols` (along scan x), native px; NaN where
    #: the file gives none (no line stands on that axis of that region).
    cell_px: np.ndarray
    rows: StepAxis
    cols: StepAxis


@dataclass(frozen=True)
class StepsAxisMark:
    """One analysis axis of a `StepsMeasured` event: what pane A draws and
    says of it, values only (DIAG-DESIGN section 0).  Every position is
    native px by centre, as in the fact.  `measured` and `reason` are the
    axis's word over the file's regions (measured where any region is;
    the reason names each region that is not).  `regions` holds per region
    of the file, in its order, `(region index, measured, reason, verdict,
    device_px, cell_px)` as the file gives them (`device_px` and `cell_px`
    None where the file gives none).  `lines_yx` are the fact's own
    polylines turned to `(y, x)` columns (the rows axis stores `[x, y]`,
    the cols axis `[y, x]`), read-only views, never copies; `line_sign`
    +1 dropped, -1 repeated, `line_region` the survey region, both
    parallel to `lines_yx`.  `joints` are `(position px, signed size px)`,
    positive lost and negative doubled: on `rows` at a fixed scan ROW, on
    `cols` at a fixed scan COLUMN."""

    axis: str
    measured: bool
    reason: str
    regions: tuple[tuple[int, bool, str, str, float | None, float | None],
                   ...]
    lines_yx: tuple[np.ndarray, ...]
    line_sign: tuple[int, ...]
    line_region: tuple[int, ...]
    joints: tuple[tuple[float, float], ...]


@dataclass(frozen=True)
class StepsMeasured:
    """The event beside a `CaptureSteps` (2026-11-22, the owner's go: "the
    result on pane A"): the engine appends it as it folds a `--sawtooth`
    file's fact (`lib/sawtooth_file.to_event`), so pane A draws the file's
    lines and joints on the capture.
    The fact is unchanged and stays the record; the event carries what the
    file says of the capture's `measured` and `reason` (which the fact does
    not keep), k, and per analysis axis a `StepsAxisMark`.  The journal
    records each array as shape and dtype only (`diag/report._jsonable`)."""

    capture: str
    measured: bool
    reason: str
    k: int
    rows: StepsAxisMark
    cols: StepsAxisMark
