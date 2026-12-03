"""The store's write half for the step terms (STEP-TERMS-PLAN sections 3, 4).

Split out of ``store_folds`` at its 1000-line seam, the way that module
was split out of ``store``: ``_StepsFolds`` is a base of ``_Folds``,
never instantiated, with no state of its own, and every cell it writes
is created by ``_Store.__init__``.  It holds:

- the fold of ``CaptureSteps`` (written once, an identical second fold
  accepted by value; terminal; it mints nothing, the windows being the
  survey's fold's);
- the check that a capture's fact and its survey name the same regions,
  which both folds make, whichever comes second (``steps_regions_agree``);
- the check that a ``--sawtooth`` file and a ``--resume`` snapshot go
  together, which the engine makes before either folds
  (``resume_agrees``).
"""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import numpy as np

from . import data

#: The fact's two analysis axes.
_AXES: tuple[str, ...] = ("rows", "cols")


def _arrays_equal(left: np.ndarray, right: np.ndarray) -> bool:
    """One array of a profile against another: dtype, shape and values,
    a NaN (an unknown the source does not carry) equal to a NaN."""
    left, right = np.asarray(left), np.asarray(right)
    return (left.dtype == right.dtype and left.shape == right.shape
            and np.array_equal(left, right,
                               equal_nan=left.dtype.kind == "f"))


#: The array fields of a `data.StepAxis`, every one compared by value.
_AXIS_ARRAYS: tuple[str, ...] = (
    "region", "dots", "sign", "joint_position_px", "joint_size_px")
#: The array fields of a `data.CaptureSteps`: its regions and cell sizes.
_REGION_ARRAYS: tuple[str, ...] = (
    "region_index", "region_origin_yx", "region_extent_px", "cell_px")


def profiles_equal(standing: data.CaptureSteps,
                   fact: data.CaptureSteps) -> bool:
    """Two profiles of one capture carry the same values: every scalar,
    the regions and their cell sizes, and on both axes every polyline and
    every array, by value."""
    if (standing.capture_id, standing.k) != (fact.capture_id, fact.k):
        return False
    if not all(_arrays_equal(getattr(standing, field), getattr(fact, field))
               for field in _REGION_ARRAYS):
        return False
    for name in _AXES:
        left, right = getattr(standing, name), getattr(fact, name)
        if len(left.polylines) != len(right.polylines) or not all(
                _arrays_equal(a, b)
                for a, b in zip(left.polylines, right.polylines)):
            return False
        if not all(_arrays_equal(getattr(left, field),
                                 getattr(right, field))
                   for field in _AXIS_ARRAYS):
            return False
    return True


def steps_regions_agree(steps: data.CaptureSteps | None,
                        survey: data.CaptureSurvey | None) -> None:
    """A capture's fact and its survey name the same regions, compared
    exactly: the same indices, and for each the same native corner and
    extent (the command that writes the file reads the receiver's own
    survey at the same declared values, so they agree by construction).
    With either absent there is nothing to compare; otherwise a moved, a
    missing or an extra region is the integrity error, naming the capture,
    the file's region and the survey's."""
    if steps is None or survey is None:
        return
    filed = {int(index): (tuple(int(v) for v in origin),
                          tuple(int(v) for v in extent))
             for index, origin, extent in zip(steps.region_index,
                                               steps.region_origin_yx,
                                               steps.region_extent_px)}
    surveyed = {int(region.region_index):
                (tuple(int(v) for v in region.origin_yx),
                 tuple(int(v) for v in region.extent_px))
                for region in survey.regions}
    for index in sorted(set(filed) | set(surveyed)):
        mine, theirs = filed.get(index), surveyed.get(index)
        if mine != theirs:
            raise data.IntegrityError(
                f"capture {steps.capture_id}: the sawtooth file's region "
                f"{index} ({_box(mine)}) is not the survey's "
                f"({_box(theirs)}): a file's regions are its capture's "
                f"survey's; measure the scan again with the decode's "
                f"declared values (sawtooth SCAN --dpi N --format REF)")


def resume_agrees(fact: data.CaptureSteps, file_path: Path,
                  capture: data.Capture, snapshot_path: Path,
                  facts: Sequence[object]) -> None:
    """A `--sawtooth` file's fact and the `--resume` snapshot's facts go
    together for its capture: the snapshot holds the same line list (by
    value, `profiles_equal`), or none and no placement of the capture (the
    snapshot `sawtooth --facts` writes).  Otherwise `ValueError`
    naming the file, the snapshot and the capture, with the remedy: a
    snapshot with another list would refuse at its fold, and placements
    fitted without a list would stand, uncorrected, beside the poses the
    file's lines correct."""
    capture_id = fact.capture_id
    standing = [held for held in facts
                if isinstance(held, data.CaptureSteps)
                and held.capture_id == capture_id]
    if standing:
        if not profiles_equal(standing[0], fact):
            raise ValueError(
                f"sawtooth file {file_path}: the snapshot {snapshot_path} "
                f"holds another line list for capture {capture_id} "
                f"({capture.path}): resume without --sawtooth to keep the "
                f"snapshot's list, or resume from the snapshot "
                f"'sawtooth --facts' writes, which holds none")
        return
    placed = sum(isinstance(held, data.Placement)
                 and held.capture_id == capture_id for held in facts)
    if placed:
        raise ValueError(
            f"sawtooth file {file_path}: the snapshot {snapshot_path} holds "
            f"{placed} placements of capture {capture_id} ({capture.path}) "
            f"fitted without a line list: decode afresh with the file, or "
            f"run 'sawtooth {capture.path} --dpi N --format REF --facts "
            f"{snapshot_path}', whose snapshot holds the windows and "
            f"certificates and no placement, then the next step it prints")


def _box(box: tuple[tuple[int, int], tuple[int, int]] | None) -> str:
    """A region's corner and extent for a message; 'none' where absent."""
    return ("none" if box is None
            else f"origin {list(box[0])}, extent {list(box[1])}")


class _StepsFolds:

    def _fold_capture_steps(
            self, fact: data.CaptureSteps) -> tuple[bool, tuple, str]:
        """Written once; it mints nothing.

        TERMINAL (`descriptor.TERMINAL_FACTS`): nobody reads it through a
        key.  A decode folds it at the start of the run, before any survey
        (`engine._Engine._fold_sawtooth`), and a snapshot writes it first,
        so every `place` prepare finds it standing; the windows are the
        survey's fold's, with a fact or without one.  The capture is
        looked up first, as the survey's fold does, so a profile of a
        capture the run does not declare raises naming its id; a survey
        already standing must name the fact's regions
        (`steps_regions_agree`, which the survey's fold calls too).
        """
        if fact.capture_id not in self._captures:
            raise KeyError(fact.capture_id)
        steps_regions_agree(fact, self._surveys.get(fact.capture_id))
        standing = self._capture_steps.get(fact.capture_id)
        if standing is not None:
            # An identical second fold is accepted by value and changes
            # nothing, as the certificate fold accepts one: a resume given
            # the same `--sawtooth` file folds the file's fact and then the
            # snapshot's copy of it.  A different one is the integrity
            # error.
            if profiles_equal(standing, fact):
                return False, (), "other"
            raise data.IntegrityError(
                f"a second CaptureSteps for capture {fact.capture_id} "
                f"differs from the standing one: the profile has one "
                f"writer and is written once")
        self._capture_steps[fact.capture_id] = fact
        return True, (), "other"
