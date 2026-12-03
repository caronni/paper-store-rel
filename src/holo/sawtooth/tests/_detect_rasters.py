"""The detector's measured builds of the planted step rasters (`_h3_step_raster`, the receiver's
shared generator, imported in package form).

The cached builds (`fixture`, `steep`, `dot_joints`, `joints_only`, `quarter_joints` and its
`quarter_joints_profile`, `unblurred`) are the detector tests' rasters with their profiles;
`lru_cache` holds them per process, so a raster's riders belong in one test class.  Each
measured build also keeps what the detector computed on the way (`records`): every axis's pass-1
record (`_axis.suspect_axis`) and its whole analysis (`_axis.analyse_axis`), deep copies taken as
`measure_profile` ran, so a test that needs either reads it without a second detector run.
`same` compares two such records by value; `line_errors` matches a profile's lines to the planted
ones.  The generator's names are re-exported, so a test reads the raster through this one module.
Importing this module builds nothing.
"""
from __future__ import annotations

import copy
import functools
from unittest import mock

import numpy as np

from holo.receiver.tests._h3_step_raster import (DOT_PX, THETA, joint_map, mid_joints, render,
                                                 schedule, true_end, widths)
from holo.sawtooth import detect as st
from holo.sawtooth.detect import _axis, _profile

__all__ = ("DOT_PX", "THETA", "STEEP_THETA", "joint_map", "mid_joints", "render", "schedule",
           "true_end", "widths", "line_errors", "same", "fixture_spec", "fixture", "steep",
           "dot_joints", "records", "joints_only", "quarter_joints", "quarter_joints_profile",
           "unblurred")

#: A 4 px cell (dots of 2 px, k = 2) turned 15 mrad: a pass-1 band of 256 px drifts 0.96 cell, so
#: the straight projection loses the line (the axis was refused, contrast 6.3 and 6.6 against 10,
#: before the pass-1 shear; scratch/e049-steps-det/exp_synth.py, 2026-11-21).
STEEP_THETA = 0.015


def line_errors(prof, truth, axis, end_shift_cells=0.0):
    """each found line matched to its nearest planted line: (planted t, median END error px)."""
    A = prof.axis(axis)
    p = A.device_pitch_segments_px
    out = []
    for ln in A.lines:
        # a band's centre is a px index; the truth's frame is px edges
        cross = ln.polyline[:, 0] + 0.5
        cands = [(abs(np.median(ln.polyline[:, 1])
                      - np.median([true_end(truth, axis, t, c) for c in cross])), t)
                 for t, _, _ in truth['lines'][axis]]
        _, t = min(cands)
        ends = np.array([true_end(truth, axis, t, c) for c in cross])
        err = float(np.median(ln.polyline[:, 1] - ends))
        out.append((t, err - end_shift_cells * p))
    return out


# ----------------------------------------------------------------------------- the cached rasters
def same(left, right) -> bool:
    """Two detector records by value: dicts, lists and tuples item by item, numpy arrays and NaNs
    included."""
    if isinstance(left, dict):
        return (isinstance(right, dict) and left.keys() == right.keys()
                and all(same(left[key], right[key]) for key in left))
    if isinstance(left, (list, tuple)):
        return (type(left) is type(right) and len(left) == len(right)
                and all(same(a, b) for a, b in zip(left, right)))
    if isinstance(left, np.ndarray) or isinstance(right, np.ndarray):
        return np.array_equal(np.asarray(left), np.asarray(right), equal_nan=True)
    if isinstance(left, float) and isinstance(right, float):
        return left == right or (np.isnan(left) and np.isnan(right))
    return left == right


def _measured(planes, k):
    """`measure_profile(planes, k)` with what it computed on the way: ({axis: pass-1 record},
    {axis: analyse_axis's result}), deep copies taken as each call returned (`axis_profile` moves
    a record's positions by a region's origin, so the copy is the record as analysed)."""
    pass1, analysed = {}, {}
    suspect, analyse = _axis.suspect_axis, _profile.analyse_axis

    def suspected(planes_, axis, k_, *args, **kwargs):
        rec = suspect(planes_, axis, k_, *args, **kwargs)
        pass1[axis] = copy.deepcopy(rec)
        return rec

    def analysed_axis(planes_, axis, k_, **kwargs):
        R = analyse(planes_, axis, k_, **kwargs)
        analysed[axis] = copy.deepcopy(R)
        return R
    with mock.patch.object(_axis, 'suspect_axis', suspected), \
            mock.patch.object(_profile, 'analyse_axis', analysed_axis):
        prof = st.measure_profile(planes, k)
    return prof, (pass1, analysed)


def fixture_spec(name):
    """The planted rasters.  k = 2 at 200 cells: the rows' doubling joint (3 px of an 8 px cell,
    read modulo the cell as a 5 px loss, near a dot's 4) is read as a dropped line at 120, 128,
    136, 144, 160, 168, 176 or 192 cells on one raster or the other, and on both as a joint at
    184 and 200 (2026-11-24): the size stays.  k = 3 at 120 cells, nine lines an axis, every
    line's content read (at 110 the last row line's cell test has two segments inside the
    raster, under SIGN_MIN_SEGMENTS; 150 cells until 2026-11-24).  The k = 3 rasters carry about
    eight pass-2 bands across, too few for a strong track (STRONG_MIN_ENDS ten), so a gated read
    of them is 'unconfirmed'.  The clean raster one plane of 120 cells (three of 200 until
    then).  k3_loss's columns carry every third line two dots, the widths' gain of one
    against the content's loss (2026-11-24)."""
    k = 3 if name.startswith('k3') else 2
    n = 120 if k == 3 or name == 'clean' else 200
    sign = -1 if 'gain' in name else 1
    rows = [(t, sign, 1) for t in schedule(n, (9, 17), 8, 5)]      # irregular gaps of 9 to 17
    cols = [(t, sign, 1) for t in schedule(n, (13, 13), 10, 6)]    # a regular period of 13
    if name == 'clean':
        rows, cols = [], []
    if name == 'k3_loss':
        cols = [(t, 1, 2 if i % 3 == 2 else 1) for i, (t, _, _) in enumerate(cols)]
    joints_x = joints_y = ()
    if k == 2 and name != 'clean':
        joints_x = mid_joints(n, k, cols, (0.3, 0.7), 3)    # lossy, 3 px of 8, aperiodic
        joints_y = mid_joints(n, k, rows, (0.55,), -3)      # doubling, 3 px
    planes = 3 if name == 'k2_loss' else 1
    return dict(n_cells=n, k=k, lines_y=rows, lines_x=cols, joints_y=joints_y, joints_x=joints_x,
                n_planes=planes)


@functools.lru_cache(maxsize=None)
def _fixture(name):
    spec = fixture_spec(name)
    planes, truth = render(**spec)
    prof, recs = _measured(planes, spec['k'])
    return planes, truth, prof, recs


def fixture(name):
    return _fixture(name)[:3]


@functools.lru_cache(maxsize=None)
def _steep():
    n, k = 220, 2
    rows = [(t, 1, 1) for t in schedule(n, (13, 13), 8, 5)]
    cols = [(t, 1, 1) for t in schedule(n, (13, 13), 10, 6)]
    planes, truth = render(n, k, rows, cols, theta=STEEP_THETA, n_planes=1, dot_px=2)
    return (truth,) + _measured(planes, k)


def steep():
    """220 cells of 4 px (k = 2, dots of 2 px), a line every 13 cells on both axes, turned
    `STEEP_THETA`, one plane."""
    return _steep()[:2]


@functools.lru_cache(maxsize=None)
def _dot_joints():
    n, k = 300, 3
    cols = [(t, 1, 1) for t in schedule(n, (11, 11), 8, 6)]
    edges = np.cumsum(widths(n, k, cols)) * 2 + 6 * k * 2
    ts = [t for t, _, _ in cols]
    jx = [(int(0.5 * (edges[ts[i]] + edges[ts[i + 1]])) + 3, 2) for i in (5, 15)]
    planes, truth = render(n, k, (), cols, joints_x=jx, theta=0.0045, n_planes=1, dot_px=2)
    return (truth,) + _measured(planes, k)


def dot_joints():
    """k = 3, dots of 2 px (6 px cells), a column line every 11 cells (27, so the displacement
    field comes from the strong tracks), turned 4.5 mrad, two lossy column joints of one dot (2 px)
    in the middle of two gaps: before the frame from the END slope both were written as dropped
    lines (29 lines, no joint; scratch/e049-steps-det/exp_synth.py, 2026-11-21)."""
    return _dot_joints()[:2]


def records(name):
    """The pass-1 records and the analyses (`_measured`) of a cached raster: a `fixture` name,
    'steep', 'dot_joints' or 'quarter_joints'."""
    if name == 'steep':
        return _steep()[2]
    if name == 'dot_joints':
        return _dot_joints()[2]
    if name == 'quarter_joints':
        return _quarter_joints_measured()[1]
    return _fixture(name)[3]


@functools.lru_cache(maxsize=None)
def joints_only():
    """k = 2, 128 cells of 8 px (1120 px), turned `THETA`, one plane, no line: one joint of half a
    cell on each scan axis, a doubling on the rows and a loss on the columns, with
    pass 1's verdicts on both axes (`_axis.suspect_axis`).  A joint moves the plain line by its
    share of the axis: these read a shift of 0.0083 (2026-11-24); at 96 cells (864 px) the same
    joints read 0.0107, a schedule, which the strong-track barrier then refuses ('unconfirmed', no
    strong dropped track); at 160 cells 0.0067 (the rendered S-only fixtures 0.0028 to 0.0048,
    `_params`, "the schedule gate")."""
    n, k = 128, 2
    planes, truth = render(n, k, joints_y=[(550, -4)], joints_x=[(570, 4)], n_planes=1)
    return planes, truth, {axis: _axis.suspect_axis(planes, axis, k) for axis in st.AXES}


@functools.lru_cache(maxsize=None)
def quarter_joints():
    """`joints_only`'s raster with joints of a quarter cell, 2 px of 8, a doubling on the rows and
    a loss on the columns: no line and no schedule on either axis, and a step no whole number of
    dots, so pass 2 reads each as a scan-frame joint (a whole-dot joint, `joints_only`'s 4 px, is
    read as a dropped line, which the gate then drops with the lines: 2026-11-27)."""
    return render(128, 2, joints_y=[(550, -2)], joints_x=[(570, 2)], n_planes=1)


@functools.lru_cache(maxsize=None)
def _quarter_joints_measured() -> tuple[st.StepProfile, tuple[dict, dict]]:
    return _measured(quarter_joints()[0], 2)


def quarter_joints_profile() -> st.StepProfile:
    """`quarter_joints`' ungated profile (`measure_profile` at k = 2), measured once; its pass-1
    records and analyses are `records('quarter_joints')`."""
    return _quarter_joints_measured()[0]


@functools.lru_cache(maxsize=None)
def unblurred():
    """k = 2, 110 cells of 8 px, untilted, no blur and no noise, one plane: a column line every 13
    cells and two column joints, a loss of 5 px at 500 and a doubling of 3 px at 700, each read
    modulo the cell as a loss of 5 px, so the doubling band is 3 px, inside one uniform cell: the
    content copies itself at that lag beside the joints to the last bit (`_sign`'s module doc,
    the axis-aligned noise-free case).  The column axis analysed alone, with its content read."""
    n, k = 110, 2
    cols = [(t, 1, 1) for t in schedule(n, (13, 13), 10, 6)]
    planes, truth = render(n, k, (), cols, joints_x=[(500, 5), (700, -3)], theta=0.0,
                           n_planes=1, blur=0.0, noise=0.0)
    R = _axis.analyse_axis(planes, 'cols', k)
    return planes, truth, _profile.axis_profile(R, 'cols', k, planes[0].shape[1], (0, 0), planes)
