"""STEP-TERMS-PLAN F1's mapping (section 5): the terms in the pose.

`Pose.terms` carries a window's D (the print's dropped or repeated dot
lines, per local axis) and S (the scanner's joints, per raster axis), each
less its least-squares line over the window (`lib/page_terms`);
`to_pixels` applies them, `to_cells` inverts them, `pose_for` builds them
from a placement's two slices and `steps_in_window` (`lib/page_steps`)
reads a capture's profile into those slices.  Pinned here:

* the empty terms are today's `to_pixels` to the bit, against a frozen
  copy (`_h3_page_map_refs`, verbatim from 07ba1a6b), on
  random poses, cells, shifts, four turns and the ladder's scales;
* `to_cells(pose, to_pixels(pose, u)) == u` at every planned cell centre
  and at 10,000 random points per case, with planted S of both signs,
  four turns, three scales and both of a reader's frames, on every point
  the scan shows (a device point inside a lossy joint's band is in no scan
  px: it comes back past the band), and a pose carrying D refused;
* D's shape (continuous, increasing, half the dot at the thinned cell's
  centre, the whole dot after it), both gauges' zero mean, `moved`
  keeping the terms and the frames' agreement;
* the terms' refusals by class: `TermsRefused` at every site a file's
  content can reach, a plain `ValueError` where none can;
* `steps_in_window` recovering planted cells, signs, dots and joints
  through a known pose with a planted END bias, a window with joints and
  no line carrying the reader's terms (`pose_for`), and
  the K group's stepped fixtures' truth lists (`_h3_sims_steps_lists`, built
  from their schedules alone, no render, each equal to the fixture's frozen
  list by its hash) through the clean page affine with D's gauge folded in;
* `crop_frame` against `place_pass._level_origin_yx` at odd and even
  widths; and the source pins, on one parse of the production modules a
  process (`_h3_page_map_refs.swept`): no reader names the constructors or
  the terms (the affine-alone door `calibrate.scan_points_yx` names
  `from_native`, as before phase 1), no gate reads them, the mapping's
  modules alone hold their arithmetic; and, moved here from
  `test_h3_page_map_doors` on 2026-11-24, no reader calls an affine-alone
  door (the analyzer's override arm calls the K door) and each of the three
  doors reads through `pose_for`.
"""

from __future__ import annotations

import ast
import dataclasses
import hashlib
import inspect
import json
from fractions import Fraction

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.format.identity import resolve_format_ref
from holo.receiver.lib import page_map, page_steps, page_terms
from holo.receiver.plugins import place_pass, refine
from holo.receiver.tests import _h3_facts
from holo.receiver.tests import _h3_fixture_geometry as geo
from holo.receiver.tests import _h3_page_map_refs as refs
from holo.receiver.tests import _h3_sims_steps as sims_steps
from holo.receiver.tests._h3_page_map_refs import K_DOTS, SHAPE

# PIN LEDGER -- no measured (`assert_measured`) pins: every assertion is a
# comparison with frozen code, an algebraic identity or a planted truth.

SEED = 20261121
TURNS = (0, 1, 2, 3)
#: Three scales of the inverse (whole, the 600 dpi ladder's 3/2, a coarse
#: whole one); the identity runs over `refs.SCALES`, which adds 27/20.
INVERSE_SCALES = (Fraction(1), Fraction(3, 2), Fraction(4))
RANDOM_POINTS = 10_000
INVERSE_TOL_CELLS = 1e-9
#: A planted END bias, in cells, under which the assignment must hold
#: (the example window's worst residual was 0.49 cell, STEP-TERMS-PLAN
#: section 5), and one past half a cell, under which it must not.
END_BIAS_CELLS = 0.3
END_BIAS_PAST_CELLS = 0.6
#: float32 positions of the fact (`data.StepAxis`, 2^-9 px below 32768
#: px) and the device solve's tolerance: a joint comes back within this.
JOINT_TOL_PX = 5e-3
#: The crop `steps_in_window` reads in where the pose is at its level:
#: origin (0, 0) and an odd aperture, so the crop's lookup space is the
#: level's own px (`aperture.lookup_yx` returns them as they are).
LEVEL_CROP = ((0, 0), 1)


# ------------------------------------------- the identity with no terms

def _random_cells(rng, count):
    cells = rng.integers(-5, 205, (count, 2))
    return cells if rng.random() < 0.6 else cells.astype(np.float64) + 0.25


def test_to_pixels_with_no_terms_is_today_s_to_the_bit():
    """Four seeds of 100 random poses each (one id: under `--dist loadscope` a module is one
    chain, so seed chunks spread nothing)."""
    compared, turns, scales = 0, set(), set()
    for chunk in range(4):
        rng = np.random.default_rng((SEED, 10, chunk))
        for case in range(100):
            affine = refs.random_affine(rng)
            scale = refs.SCALES[case % len(refs.SCALES)]
            rot_k = case % 5
            frame = (page_map.CellFrame.page_cells(rng.integers(0, 300, 2))
                     if rot_k == 4 else page_map.CellFrame.window_cells(
                         rot_k, (int(rng.integers(8, 201)),
                                 int(rng.integers(8, 201))),
                         tuple(int(v) for v in rng.integers(0, 400, 2))))
            turns.add(rot_k)
            scales.add(scale)
            new = page_map.from_native(affine, scale, frame)
            old = refs.old_from_native(affine, scale, frame)
            assert refs.pose_bits(new) == refs.pose_bits(old)
            cells = _random_cells(rng, int(rng.integers(1, 500)))
            shift_cells = (None if rng.random() < 0.5
                           else rng.normal(0.0, 0.4, cells.shape))
            shift_px = (None if rng.random() < 0.5
                        else rng.normal(0.0, 2.0, cells.shape))
            got = page_map.to_pixels(new, cells, shift_cells, shift_px)
            want = refs.old_to_pixels(old, cells, shift_cells, shift_px)
            assert refs.pose_bits(got) == refs.pose_bits(want)
            compared += got.size // 2
    assert turns == {0, 1, 2, 3, 4} and scales == set(refs.SCALES)
    print(f"to_pixels identity: 400 poses, {compared} points equal by raw bytes")


def test_the_identity_sees_a_respelt_shift():
    """The negative: the cell shift moved into the origin, the form the
    candidate scan factors, differs from the mapping in last bits."""
    rng = np.random.default_rng((SEED, 11))
    pose = page_map.from_native(refs.random_affine(rng), Fraction(27, 20),
                                page_map.CellFrame.page_cells((0, 0)))
    cells = rng.integers(0, 200, (400, 2)).astype(np.float64)
    shift = rng.normal(0.0, 0.4, cells.shape)
    got = page_map.to_pixels(pose, cells, shift_cells=shift)
    respelt = (cells @ pose.matrix().T + np.asarray(pose.origin_yx)
               + shift @ pose.matrix().T)
    assert np.allclose(got, respelt, rtol=0.0, atol=1e-8)
    assert refs.pose_bits(got) != refs.pose_bits(respelt)


# 2026-11-27, SAWTOOTH-SPLIT step 6: from_level and from_native carry no terms keyword again.
def test_a_pose_s_terms_are_keyword_only_and_the_constructors_carry_none():
    """`Pose.terms` is keyword-only and never defaulted, so every pose says
    what it carries; `from_level` and `from_native` keep their signatures
    of 8efe4c74 and build the pose of an affine alone, carrying no terms,
    and take none."""
    terms = next(field for field in dataclasses.fields(page_map.Pose)
                 if field.name == "terms")
    assert terms.kw_only and terms.default is dataclasses.MISSING
    with pytest.raises(TypeError):
        page_map.Pose((0.0, 0.0), ((6.0, 0.0), (0.0, 6.0)), (0.0, 0.0), 0.0)
    assert list(inspect.signature(page_map.from_level).parameters) == [
        "level_terms", "frame"]
    assert list(inspect.signature(page_map.from_native).parameters) == [
        "native_affine", "scale", "frame"]
    native = (6.0, 0.0, 1.0, 0.0, 6.0, 2.0)
    corner = page_map.CellFrame.page_cells((0, 0))
    level = page_map.level_affine(native, Fraction(1))
    assert page_map.from_level(level, corner).terms is page_map.NO_TERMS
    assert page_map.from_native(native, Fraction(1),
                                corner).terms is page_map.NO_TERMS
    with pytest.raises(TypeError):
        page_map.from_level(level, corner, terms=page_map.NO_TERMS)


# --------------------------------------------- a planted window and its terms

def _probe_cells(rng, pose):
    """Every planned centre, points inside every stepped cell, and 10,000
    random points over the window and a cell beyond it."""
    centres = geo.grid_cells((0, 0), SHAPE).astype(np.float64)
    inside = []
    for axis, steps in enumerate(pose.terms.steps_yx):
        for t in steps.astype(np.float64):
            for fraction in (-0.45, -0.2, 0.0, 0.2, 0.45):
                point = np.full(2, 0.5 * SHAPE[1 - axis])
                point[axis] = t + fraction
                inside.append(point)
    random = np.stack((rng.uniform(-1.5, SHAPE[0] + 0.5, RANDOM_POINTS),
                       rng.uniform(-1.5, SHAPE[1] + 0.5, RANDOM_POINTS)), 1)
    return np.concatenate((centres, np.asarray(inside).reshape(-1, 2),
                           random))


#: The planted window with S alone: `to_cells` inverts the scanner's term
#: and the affine (its one reader, `steps_in_window`, reads the lines
#: through the joints alone).  The joints are `refs.PLANTED_JOINTS` a
#: third of a px on: with no D a planned centre's device point falls on a
#: planted joint's position to the last bits at turns 0 and 3, scale 3/2,
#: where float rounding of the scan puts it on either side of the seam.
NO_STEPS = ((), ())
OFF_CENTRE_JOINTS = tuple(tuple((at + 1.0 / 3.0, size) for at, size in axis)
                          for axis in refs.PLANTED_JOINTS)


@pytest.mark.parametrize("scale", INVERSE_SCALES, ids=str)
@pytest.mark.parametrize("rot_k", TURNS)
def test_to_cells_inverts_to_pixels_with_the_scanner_s_term(rot_k, scale):
    rng = np.random.default_rng((SEED, 12, rot_k, int(scale * 2)))
    placement, frame, pose = refs.planted(rot_k, scale, steps=NO_STEPS,
                                          joints=OFF_CENTRE_JOINTS)
    assert not pose.terms.empty
    assert not any(steps.size for steps in pose.terms.steps_yx)
    cells = _probe_cells(rng, pose)
    back = page_map.to_cells(pose, page_map.to_pixels(pose, cells))
    residual = np.abs(back - cells).max(axis=1)
    lost = refs.lost(pose, cells)
    assert lost.any()
    assert residual[~lost].max() <= INVERSE_TOL_CELLS, residual[~lost].max()
    print(f"to_cells inverse rot {rot_k} scale {scale}: {cells.shape[0]} "
          f"points, residual max {residual[~lost].max():.2e} cell, "
          f"{int(lost.sum())} in a lossy band")
    # a device point in a lossy band comes back past the band, not before
    assert np.all(residual[lost] > INVERSE_TOL_CELLS)
    # the K reader's frame: page cells from a corner, the same window
    corner = page_map.CellFrame.page_cells((280, 190))
    k_pose = page_map.pose_for(placement, corner, scale)
    page = frame.page_cells_of(geo.grid_cells((0, 0), SHAPE))
    local = geo.grid_cells((0, 0), SHAPE).astype(np.float64)
    from_page = page_map.to_pixels(k_pose, corner.cells_of(page).astype(
        np.float64))
    from_window = page_map.to_pixels(pose, local)
    assert np.abs(from_page - from_window).max() <= 1e-9
    k_back = page_map.to_cells(k_pose, from_page)
    k_lost = refs.lost(k_pose, corner.cells_of(page).astype(np.float64))
    assert np.abs(k_back - corner.cells_of(page))[~k_lost].max() <= \
        INVERSE_TOL_CELLS


def test_to_cells_refuses_a_pose_carrying_a_print_line():
    _placement, _frame, pose = refs.planted(0, Fraction(1), with_scan=False)
    with pytest.raises(ValueError, match="print line"):
        page_map.to_cells(pose, np.zeros((1, 2)))


# -------------------------------------------- D's shape and the gauges

def test_d_is_the_ramp_through_the_changed_cell():
    steps = np.asarray([12], np.int64)
    for sign in (1, -1):
        sigma = np.asarray([sign * 2 / 3])
        d = page_terms.print_d(np.asarray([10.0, 11.5, 12.0, 12.5, 13.0,
                                           40.0]), steps, sigma)
        assert np.allclose(d, [0.0, 0.0, -sigma[0] / 2, -sigma[0],
                               -sigma[0], -sigma[0]], rtol=0.0, atol=1e-15)


@pytest.mark.parametrize("rot_k", (0, 3))
def test_v_is_continuous_and_increasing_through_every_stepped_cell(rot_k):
    _placement, _frame, pose = refs.planted(rot_k, Fraction(1), with_scan=False)
    grid = np.linspace(-3.0, 125.0, 256_001)
    cells = np.stack((grid, np.clip(grid, -3.0, 92.0)), axis=1)
    v = cells + page_terms.print_shift(pose.terms, cells)
    rises = np.diff(v, axis=0)
    step = grid[1] - grid[0]
    # increasing everywhere, and no jump: a rise is the step times a
    # slope between 1 - 2/3 and 1 + 2/3 (d = 2 of k = 3) plus the gauge's
    for axis in (0, 1):
        moving = np.diff(cells[:, axis]) > 0
        assert np.all(rises[moving, axis] > 0.0)
        assert rises[moving, axis].max() <= step * (1 + 2 / 3 + 0.1)


@pytest.mark.parametrize("rot_k", TURNS)
def test_both_gauges_have_zero_mean_over_the_window(rot_k):
    _placement, _frame, pose = refs.planted(rot_k, Fraction(3, 2))
    centres = geo.grid_cells((0, 0), SHAPE).astype(np.float64)
    d_w = page_terms.print_shift(pose.terms, centres)
    assert np.abs(d_w.mean(axis=0)).max() <= 1e-12
    span = page_map.planned_span(dataclasses.replace(
        pose, terms=page_map.NO_TERMS), ((0, 0), SHAPE))
    for axis, (positions, sizes) in enumerate(pose.terms.joints):
        a, b = span[axis]
        slope, offset = pose.terms.joint_line_yx[axis]
        # the integral of S_w over [a, b], piece by piece
        edges = np.concatenate(([a], np.clip(positions, a, b), [b]))
        levels = -np.concatenate(([0.0], np.cumsum(sizes)))
        integral = float(np.sum(levels * np.diff(edges))) - (
            slope * (b * b - a * a) / 2.0 + offset * (b - a))
        assert abs(integral) / (b - a) <= 1e-9, (axis, integral)


def test_moved_keeps_the_terms_and_a_revision_keeps_the_slices():
    placement, _frame, pose = refs.planted(2, Fraction(1))
    assert pose.moved(0.1, 0.25, -0.5).terms is pose.terms
    revision = refine.Revision(True, refine.OUTCOME_ADOPTED,
                               (8.1, 0.3, 4001.0, -0.25, 8.1, 3001.0))
    revised = refine.revised_placement(placement, revision)
    assert revised.print_steps is placement.print_steps
    assert revised.scan_joints is placement.scan_joints


def test_pose_for_asks_for_k_where_a_print_slice_holds_dots():
    """k rides in the print slice (STEP-TERMS-PLAN F3): a slice that
    holds dots without it is refused, never guessed."""
    placement, frame, _pose = refs.planted(0, Fraction(1))
    without_k = dataclasses.replace(placement,
                                    print_steps=placement.print_steps[:2])
    with pytest.raises(ValueError, match="cell_dots"):
        page_map.pose_for(without_k, frame, Fraction(1))


def test_an_empty_slice_is_the_identity_and_today_s_pose():
    placement, frame, _pose = refs.planted(1, Fraction(2))
    empty = dataclasses.replace(
        placement, print_steps=tuple((np.zeros(0, np.int16),) * 3
                                     for _ in range(2)),
        scan_joints=tuple((np.zeros(0), np.zeros(0)) for _ in range(2)))
    for one in (empty, dataclasses.replace(placement, print_steps=(),
                                           scan_joints=())):
        pose = page_map.pose_for(one, frame, Fraction(2))
        assert pose.terms is page_map.NO_TERMS
        assert refs.pose_bits(pose) == refs.pose_bits(refs.old_from_native(
            placement.native_affine, Fraction(2), frame))


GOOD_TERMS = dict(steps_yx=((3,), ()), dots_yx=((1,), ()), signs_yx=((1,), ()),
                  step_cells=1 / 3, line_yx=((0.0, 0.0), (0.0, 0.0)),
                  joints=(((), ()), ((), ())),
                  joint_line_yx=((0.0, 0.0), (0.0, 0.0)))


@pytest.mark.parametrize("change", [
    dict(dots_yx=((3,), ())),
    dict(joints=(((5.0,), (0.0,)), ((), ()))),
    dict(joints=(((5.0,), (np.inf,)), ((), ()))),
    dict(joints=(((5.0, 3.0), (1.0, 1.0)), ((), ())))],
    ids=["dropped-k-dots", "joint-zero", "joint-not-finite", "joints-out-of-order"])
def test_terms_refuse_what_a_file_can_make_by_name(change):
    """What a file's content can make and the mapping cannot apply is `TermsRefused`, the one
    class placement refuses a fit by: a dropped line of k dots, a joint of size zero or not
    finite, joints out of order."""
    assert not page_terms.Terms(**GOOD_TERMS).empty
    with pytest.raises(page_terms.TermsRefused):
        page_terms.Terms(**{**GOOD_TERMS, **change})


@pytest.mark.parametrize("change", [
    dict(signs_yx=((0,), ())),
    dict(steps_yx=((3, 3), ()), dots_yx=((1, 1), ()), signs_yx=((1, 1), ())),
    dict(step_cells=0.0)], ids=["sign-zero", "repeated-cell", "step-zero"])
def test_terms_refuse_what_no_file_carries_as_a_programming_error(change):
    """What no file carries (a line with no sign, two lines handed on one cell, a step of 0)
    is a plain `ValueError`, never `TermsRefused`, so a fit never settles it as a refusal."""
    with pytest.raises(ValueError) as raised:
        page_terms.Terms(**{**GOOD_TERMS, **change})
    assert not isinstance(raised.value, page_terms.TermsRefused)


def test_seams_out_of_order_are_the_mapping_s_named_refusal():
    """Two joints whose seams do not increase (a loss of 3 px a px before a joint of 1 px):
    the scanner's inverse is undefined, `TermsRefused`."""
    terms = page_terms.Terms(**{**GOOD_TERMS, "joints": (((5.0, 6.0), (3.0, 1.0)),
                                                         ((), ()))})
    with pytest.raises(page_terms.TermsRefused, match="seams are not increasing"):
        page_terms.scan_inverse(terms, np.asarray([[4.0, 0.0]]))


def test_an_assignment_or_a_joint_solve_that_does_not_settle_is_the_named_refusal(
        monkeypatch):
    """`assign_steps` and `device_joints` past their bound raise `TermsRefused`: a dropped line
    whose END needs a second pass (it settles at the bound of the tree), and two joints whose
    fixed point needs a second step."""
    ends, dots, signs = np.asarray([10.4]), np.asarray([1]), np.asarray([1])
    page_terms.assign_steps(ends, dots, signs, 1 / 3, False, 0, 40)
    positions, sizes = np.asarray([180.0, 455.5]), np.asarray([3.0, -2.5])
    page_terms.device_joints(positions, sizes, (0.0, 900.0))
    monkeypatch.setattr(page_terms, "ASSIGN_MAX_PASSES", 1)
    monkeypatch.setattr(page_terms, "DEVICE_JOINT_MAX_STEPS", 1)
    with pytest.raises(page_terms.TermsRefused, match="did not settle in 1 passes"):
        page_terms.assign_steps(ends, dots, signs, 1 / 3, False, 0, 40)
    with pytest.raises(page_terms.TermsRefused, match="did not settle in 1 steps"):
        page_terms.device_joints(positions, sizes, (0.0, 900.0))


# ------------------------------------------------ the profile in a window

def _profile(pose: page_map.Pose, scale: Fraction, *, bias_cells: float,
             rng) -> data.CaptureSteps:
    """What a detector would write of the planted window: each line's END
    across the window through the pose WITH its terms, a planted END bias
    of up to `bias_cells` along the scan, into native px; each joint at
    its seam's scan position, native."""
    jac = pose.matrix()
    axes = {0: ([], [], []), 1: ([], [], [])}
    for local, (cells, dots, signs) in enumerate(zip(
            pose.terms.steps_yx, pose.terms.dots_yx, pose.terms.signs_yx)):
        scan_axis = int(np.argmax(np.abs(jac[:, local])))
        aligned = jac[scan_axis, local] > 0.0
        other = 1 - local
        across = np.linspace(-0.5, SHAPE[other] - 0.5, 9)
        for t, d, s in zip(cells, dots, signs):
            end = np.zeros((across.size, 2))
            end[:, local] = (t + 0.5) if aligned else (t - 0.5)
            end[:, other] = across
            level = page_map.to_pixels(pose, end)
            level[:, scan_axis] += (rng.uniform(-bias_cells, bias_cells)
                                    * abs(jac[scan_axis, local]))
            native = float(scale) * (level + 0.5) - 0.5
            axes[scan_axis][0].append(np.stack(
                (native[:, 1 - scan_axis], native[:, scan_axis]), axis=1))
            axes[scan_axis][1].append(int(d))
            axes[scan_axis][2].append(int(s))
    measured = []
    for axis in (0, 1):
        positions, sizes = pose.terms.joints[axis]
        seams = page_terms.scan_seams(positions, sizes,
                                      pose.terms.joint_line_yx[axis])
        after = np.where(sizes > 0, seams, seams + np.abs(sizes))
        polylines, dots, signs = axes[axis]
        measured.append(_h3_facts.step_axis(
            polylines=polylines, region=[0] * len(polylines), dots=dots, sign=signs,
            joint_position_px=float(scale) * (after + 0.5) - 0.5,
            joint_size_px=float(scale) * sizes))
    return _h3_facts.steps_fact("cap", K_DOTS, (), measured[0], measured[1])


def _assert_recovered(got: page_steps.WindowSteps, pose: page_map.Pose,
                      lines: data.CaptureSteps, label: str) -> None:
    """The planted cells, dots and signs come back; the joints come back as
    the profile gives them (native px, its own float32 numbers) and, in
    the pose's terms, at the planted device positions."""
    for axis, measured in enumerate((lines.rows, lines.cols)):
        cells, dots, signs = got.print_steps[axis]
        assert np.array_equal(cells, pose.terms.steps_yx[axis]), (label, axis)
        assert np.array_equal(dots, pose.terms.dots_yx[axis]), (label, axis)
        assert np.array_equal(signs, pose.terms.signs_yx[axis]), (label, axis)
        positions, sizes = got.scan_joints[axis]
        assert np.array_equal(positions, measured.joint_position_px.astype(np.float64))
        assert np.array_equal(sizes, measured.joint_size_px.astype(np.float64))
        device, device_sizes = got.pose.terms.joints[axis]
        want, want_sizes = pose.terms.joints[axis]
        assert np.abs(device - want).max(initial=0.0) <= JOINT_TOL_PX
        assert np.abs(device_sizes - want_sizes).max(initial=0.0) <= JOINT_TOL_PX


def _in_crop(bare: page_map.Pose, width: int):
    """`bare` (a pose at its level) in a filtered crop's lookup space at
    aperture `width`, as the fit holds it: the crop's origin, the pose,
    and the translation from the crop's px to the level's."""
    crop_origin = (int(bare.origin_yx[0]) - 40, int(bare.origin_yx[1]) - 33)
    shift = page_map.crop_frame(np.zeros((1, 2)), crop_origin, Fraction(1),
                                width)[0] + np.asarray(crop_origin)
    local = dataclasses.replace(bare, origin_yx=tuple(
        float(v) for v in np.asarray(bare.origin_yx) + shift - np.asarray(crop_origin)))
    return crop_origin, local, np.asarray(crop_origin, np.float64) - shift


@pytest.mark.parametrize("scale", INVERSE_SCALES, ids=str)
@pytest.mark.parametrize("rot_k", TURNS)
def test_steps_in_window_recovers_the_planted_slices(rot_k, scale):
    rng = np.random.default_rng((SEED, 13, rot_k, int(scale * 2)))
    _placement, _frame, pose = refs.planted(rot_k, scale)
    lines = _profile(pose, scale, bias_cells=END_BIAS_CELLS, rng=rng)
    bare = dataclasses.replace(pose, terms=page_map.NO_TERMS)
    got = page_steps.steps_in_window(bare, lines, SHAPE, K_DOTS, scale=scale,
                                     crop=LEVEL_CROP)
    _assert_recovered(got, pose, lines, f"rot {rot_k} scale {scale}")
    # the same through the filtered crop's lookup space, at an odd and an
    # even width: the pose the fit holds; the slices are the same numbers
    for width in (5, 6):
        crop_origin, local, to_level = _in_crop(bare, width)
        cropped = page_steps.steps_in_window(local, lines, SHAPE, K_DOTS,
                                             scale=scale,
                                             crop=(crop_origin, width))
        for axis in (0, 1):
            assert all(np.array_equal(a, b) for a, b in zip(
                cropped.print_steps[axis], got.print_steps[axis]))
            assert all(np.array_equal(a, b) for a, b in zip(
                cropped.scan_joints[axis], got.scan_joints[axis]))
            assert np.abs(cropped.pose.terms.joints[axis][0] + to_level[axis]
                          - got.pose.terms.joints[axis][0]).max() <= 1e-6


#: How far the reader's pose and the fit's may sit apart, px: the joints'
#: device positions are solved again in the reader's raster
#: (`page_terms.DEVICE_JOINT_TOLERANCE_PX`, 1e-11 px) and the two rasters
#: differ by a translation, in float64 on coordinates of thousands of px.
READER_TOL_PX = 1e-6


@pytest.mark.parametrize("scale", (Fraction(1), Fraction(3, 2)), ids=str)
@pytest.mark.parametrize("rot_k", TURNS)
def test_a_placement_s_joints_are_native_px_and_read_at_any_level(rot_k, scale):
    """THE JOINTS' FRAME (SAWTOOTH-SPLIT-2026-11-26 section 4): a placement
    carries the joints its window's fit read as the capture gives them,
    native px by centre, and `pose_for` takes them to any reader's level.
    The fit is `steps_in_window` on a planted window in a filtered crop
    (even aperture), and the placement written from its slices: at the
    placement's level `pose_for` gives the fit's pose, the two rasters
    apart by the crop's translation (`READER_TOL_PX`); at twice and half
    that scale it maps every planned cell to the same native px; and at
    each level the joints' scan images under the reader's gauge are the
    file's native numbers through the level rule, so a joint read as level
    px fails here at any scale but 1."""
    rng = np.random.default_rng((SEED, 17, rot_k, int(scale * 2)))
    placement, frame, pose = refs.planted(rot_k, scale)
    lines = _profile(pose, scale, bias_cells=0.0, rng=rng)
    crop_origin, local, to_level = _in_crop(
        dataclasses.replace(pose, terms=page_map.NO_TERMS), 6)
    fit = page_steps.steps_in_window(local, lines, SHAPE, K_DOTS, scale=scale,
                                     crop=(crop_origin, 6))
    written = dataclasses.replace(placement, print_steps=fit.print_steps,
                                  scan_joints=fit.scan_joints)
    cells = geo.grid_cells((0, 0), SHAPE).astype(np.float64)
    reader = page_map.pose_for(written, frame, scale)
    assert np.abs(page_map.to_pixels(reader, cells)
                  - (page_map.to_pixels(fit.pose, cells) + to_level)).max() <= READER_TOL_PX
    for axis in (0, 1):
        assert np.array_equal(reader.terms.steps_yx[axis], fit.pose.terms.steps_yx[axis])
        assert np.abs(reader.terms.joints[axis][0]
                      - (fit.pose.terms.joints[axis][0] + to_level[axis])).max() <= READER_TOL_PX
    native = float(scale) * (page_map.to_pixels(reader, cells) + 0.5) - 0.5
    bare = dataclasses.replace(written, scan_joints=())
    for other in (2 * scale, scale / 2):
        moved = page_map.pose_for(written, frame, other)
        at = float(other) * (page_map.to_pixels(moved, cells) + 0.5) - 0.5
        assert np.abs(at - native).max() <= READER_TOL_PX, (other, np.abs(at - native).max())
        without = float(other) * (page_map.to_pixels(page_map.pose_for(
            bare, frame, other), cells) + 0.5) - 0.5
        assert np.abs(without - native).max() > 1.0, "the joints move the cells"
        for axis in (0, 1):
            device, sizes = moved.terms.joints[axis]
            slope, offset = moved.terms.joint_line_yx[axis]
            scanned = (1.0 - slope) * device - offset - np.cumsum(sizes)
            filed = page_map.native_to_level(written.scan_joints[axis][0], other)
            assert np.abs(scanned - filed).max() <= READER_TOL_PX, (other, axis)
            assert np.array_equal(sizes, written.scan_joints[axis][1] / float(other))


@pytest.mark.parametrize("rot_k", (0, 1))
def test_a_window_with_joints_and_no_line_has_the_reader_s_terms(rot_k):
    """A window that holds joints and no line: the fit's pose (`steps_in_window`, at the
    placement's level in the level's own raster) and the reader's (`pose_for` on the placement
    written from its slices) carry equal terms, no step of a cell among them, as they map
    alike."""
    rng = np.random.default_rng((SEED, 19, rot_k))
    placement, frame, pose = refs.planted(rot_k, Fraction(1), steps=((), ()))
    assert not any(cells.size for cells in pose.terms.steps_yx)
    lines = _profile(pose, Fraction(1), bias_cells=0.0, rng=rng)
    bare = dataclasses.replace(pose, terms=page_map.NO_TERMS)
    fit = page_steps.steps_in_window(bare, lines, SHAPE, K_DOTS, scale=Fraction(1),
                                     crop=LEVEL_CROP)
    assert fit.print_steps == () and fit.scan_joints
    written = dataclasses.replace(placement, print_steps=fit.print_steps,
                                  scan_joints=fit.scan_joints)
    reader = page_map.pose_for(written, frame, Fraction(1))
    assert fit.pose.terms.step_cells == reader.terms.step_cells == 0.0
    assert fit.pose.terms == reader.terms


def test_steps_in_window_misassigns_past_half_a_cell():
    """The negative: an END off by more than half a cell lands a line on
    its neighbour, so the margin is the bound the plan puts on record."""
    rng = np.random.default_rng((SEED, 14))
    _placement, _frame, pose = refs.planted(0, Fraction(1), with_scan=False)
    lines = _profile(pose, Fraction(1), bias_cells=0.0, rng=rng)
    shifted = dataclasses.replace(lines, rows=dataclasses.replace(
        lines.rows, polylines=tuple(
            p + np.asarray((0.0, END_BIAS_PAST_CELLS * 8.0), np.float32)
            for p in lines.rows.polylines)))
    bare = dataclasses.replace(pose, terms=page_map.NO_TERMS)
    got = page_steps.steps_in_window(bare, shifted, SHAPE, K_DOTS,
                                     scale=Fraction(1), crop=LEVEL_CROP)
    assert not np.array_equal(got.print_steps[0][0], pose.terms.steps_yx[0])


def test_two_lines_on_one_cell_are_the_mapping_s_named_refusal():
    """A capture's lines the mapping cannot apply raise `TermsRefused`, the one class placement
    refuses a fit by (`plugins/pose._with_terms`): two lines of one axis at one END land on one
    cell; a sign other than +1 or -1, which no file carries, is a programming error and stays a
    plain `ValueError`."""
    rng = np.random.default_rng((SEED, 15))
    _placement, _frame, pose = refs.planted(0, Fraction(1), with_scan=False,
                                            steps=(((10, 1, 1), (40, 1, -1)), ()))
    lines = _profile(pose, Fraction(1), bias_cells=0.0, rng=rng)
    bare = dataclasses.replace(pose, terms=page_map.NO_TERMS)
    rows = lines.rows
    twice = dataclasses.replace(lines, rows=dataclasses.replace(
        rows, polylines=(rows.polylines[0], rows.polylines[0]), region=rows.region,
        dots=np.asarray([1, 1], np.int8), sign=np.asarray([1, -1], np.int8)))
    with pytest.raises(page_steps.TermsRefused, match="two lines assigned to one cell"):
        page_steps.steps_in_window(bare, twice, SHAPE, K_DOTS, scale=Fraction(1),
                                   crop=LEVEL_CROP)
    assert page_steps.TermsRefused is page_terms.TermsRefused
    assert issubclass(page_terms.TermsRefused, ValueError)
    unsigned = dataclasses.replace(lines, rows=dataclasses.replace(
        rows, sign=np.zeros_like(rows.sign)))
    with pytest.raises(ValueError, match="a sign is") as raised:
        page_steps.steps_in_window(bare, unsigned, SHAPE, K_DOTS, scale=Fraction(1),
                                   crop=LEVEL_CROP)
    assert not isinstance(raised.value, page_terms.TermsRefused)


# ------------------------------------------------ the stepped K fixtures

FIXTURE_NAMES = ("steps-k-reg31", "steps-k-gain-mixed", "steps-k-irr-d2")
#: Window origins (page cells) on the K page's 448 cells a side.
FIXTURE_WINDOWS = ((0, 0), (160, 160), (248, 120))
FIXTURE_SHAPE = (200, 200)


def _k_list(name: str) -> dict:
    """A K fixture's version-2 truth list from its schedule alone (`_h3_sims_steps_lists
    .line_list`): the page's cells from the base's format, the render's shape from the stepped
    dots (`render_k_dots`: the border, then the upsampling), no emit, no render and no TIFF.  The
    three fixtures here are unturned and carry no joint, so the capture is the render.  With the
    render's frozen hash and the fixture's `exercises` filled in as `make_steps` fills them, the
    list is the frozen `.lines.json` to the byte (`_h3_sims_steps.STEPS_SHA256`): the oracle the
    test reads is the fixture's own, held per commit without a render."""
    fixture = sims_steps.FIXTURES_BY_NAME[name]
    base = sims_steps.BASES[fixture.base]
    assert fixture.rot_k == 0 and fixture.joint_rows is None and fixture.joint_cols is None
    cells = resolve_format_ref(base.format_ref).cells_yx
    dots_hw = (cells[0] * base.k, cells[1] * base.k)
    steps = fixture.steps(*cells)
    render_hw = tuple(
        (dots_hw[axis] - sum(line.sign * line.dots for line in lines)
         + 2 * base.border_dots) * base.px_per_dot
        for axis, lines in enumerate((steps.rows, steps.cols)))
    truth = sims_steps.line_list(base, steps, sims_steps.ScanJoints(), 0, dots_hw, render_hw,
                                 render_hw, name, fixture.tiff_name,
                                 sims_steps.STEPS_SHA256[fixture.tiff_name])
    truth["exercises"] = fixture.exercises
    written = json.dumps(truth, indent=1, sort_keys=False) + "\n"
    assert (hashlib.sha256(written.encode()).hexdigest()
            == sims_steps.STEPS_SHA256[fixture.lines_name]), name
    return truth


def _mean_lattice_pose(truth: dict, name: str, origin: tuple[int, int]):
    """The window's pose as a perfect fit finds it: the clean page affine
    (`page_affine_cells_to_px`) with D's least-squares line over the
    window folded in, D taken from the fixture's own dot counts
    (`_h3_sims_steps.dot_counts`, independent of `lib/page_terms`)."""
    affine = np.asarray(truth["page_affine_cells_to_px"], np.float64)
    native = tuple(float(v) for v in affine.reshape(6))
    frame = page_map.CellFrame.window_cells(0, FIXTURE_SHAPE, origin)
    pose = page_map.from_native(native, Fraction(1), frame)
    k = int(truth["k_dots"])
    planted = truth["truth"]["print_steps"]
    steps = sims_steps.PrintSteps(*(
        tuple(sims_steps.DotLine(int(c), int(d), int(s))
              for c, d, s in planted[axis]) for axis in ("rows", "cols")))
    line = []
    for axis, lines in enumerate((steps.rows, steps.cols)):
        cum = np.concatenate(([0], np.cumsum(sims_steps.dot_counts(
            refs.PAGE_DOTS_BOUND, lines, k))))
        centres = np.arange(origin[axis], origin[axis] + FIXTURE_SHAPE[axis])
        d = (0.5 * (cum[centres * k] + cum[(centres + 1) * k]) / k
             - (centres + 0.5))
        line.append(np.polyfit(centres - origin[axis], d, 1))
    jac = pose.matrix()
    slope = np.diag([1.0 + line[0][0], 1.0 + line[1][0]])
    moved = jac @ np.asarray([line[0][1], line[1][1]])
    fitted = jac @ slope
    return dataclasses.replace(
        pose, origin_yx=tuple(float(v) for v in np.asarray(pose.origin_yx)
                              + moved),
        jacobian_yx=tuple(tuple(float(v) for v in row) for row in fitted)), steps


@pytest.mark.parametrize("name", FIXTURE_NAMES)
def test_steps_in_window_recovers_a_stepped_fixture_s_cells(name):
    truth = _k_list(name)
    lines = refs.list_steps(truth)
    for origin in FIXTURE_WINDOWS:
        pose, steps = _mean_lattice_pose(truth, name, origin)
        got = page_steps.steps_in_window(pose, lines, FIXTURE_SHAPE,
                                         int(truth["k_dots"]),
                                         scale=Fraction(1), crop=LEVEL_CROP)
        for axis, planted in enumerate((steps.rows, steps.cols)):
            inside = [line for line in planted
                      if origin[axis] <= line.cell
                      < origin[axis] + FIXTURE_SHAPE[axis]]
            cells, dots, signs = (got.print_steps[axis] if got.print_steps
                                  else (np.zeros(0),) * 3)
            assert cells.tolist() == [l.cell - origin[axis] for l in inside]
            assert dots.tolist() == [l.dots for l in inside]
            assert signs.tolist() == [l.sign for l in inside]
        # the pose with the slice's terms puts every planned centre where
        # the stepped print has it: the clean affine at the centre the
        # fixture's own dot counts give (D_w is D less its line, over 1 +
        # the line's slope, exactly; `lib/page_terms`)
        none = (np.zeros(0), np.zeros(0))
        print_steps = got.print_steps or ((np.zeros(0, np.int16),) * 3,) * 2
        terms = page_map.window_terms(pose, print_steps, (none, none),
                                      ((0, 0), FIXTURE_SHAPE),
                                      int(truth["k_dots"]))
        local = geo.grid_cells((0, 0), FIXTURE_SHAPE)
        stepped = dataclasses.replace(pose, terms=terms)
        got_px = page_map.to_pixels(stepped, local.astype(np.float64))
        want_px = refs.stepped_centres(truth, steps, origin, local)
        miss = float(np.abs(got_px - want_px).max())
        assert miss <= 1e-9, miss
        print(f"{name} window {origin}: centres off by {miss:.1e} px")


# ---------------------------------------------------------- the crop's frame

@pytest.mark.parametrize("scale", (Fraction(1), Fraction(2), Fraction(3, 2),
                                   Fraction(27, 20)), ids=str)
@pytest.mark.parametrize("width", (3, 4, 5, 6))
def test_crop_frame_inverts_what_level_origin_spells(width, scale):
    rng = np.random.default_rng((SEED, 16, width))
    native = rng.uniform(0.0, 28000.0, (200, 2))
    crop_origin = (int(rng.integers(0, 9000)), int(rng.integers(0, 9000)))
    local = page_map.crop_frame(native, crop_origin, scale, width)
    level = (native + 0.5) / float(scale) - 0.5
    for point, want in zip(local, level):
        got = place_pass._level_origin_yx(crop_origin, tuple(point), width)
        assert np.abs(np.asarray(got) - want).max() <= 1e-9
    plain = level - np.asarray(crop_origin, np.float64)
    assert np.array_equal(local, plain) == (width % 2 == 1)


# ------------------------------------------------------------ by source
# Four name pins and the readers' two door pins over the receiver's and the analyzer's
# production modules, on ONE parse a process (`_h3_page_map_refs.swept`, cached): each file's
# names, the attributes it reads and the functions it calls, taken in one walk of its tree.
# The door pins came from `test_h3_page_map_doors` on 2026-11-24 (the whole-lane review,
# R9 B5), so the doors' module no longer pays a parse of its own; `test_h3_page_map`'s I7 pins
# read the same parse, paid again only where that module lands on another worker.

#: The mapping's modules and the fit: the only ones that may name the
#: constructors and the terms.  The instruments and the tests are excused.
MAPPING = frozenset({"src/holo/receiver/lib/page_map.py",
                     "src/holo/receiver/lib/page_terms.py",
                     "src/holo/receiver/lib/page_steps.py"})
NAMING_ALLOWED = MAPPING | {"src/holo/receiver/plugins/pose.py"}
CONSTRUCTOR_NAMES = frozenset({"from_level", "from_native", "Terms",
                               "NO_TERMS"})
#: The terms' arithmetic, by name (`lib/page_terms`).
ARITHMETIC_NAMES = frozenset({"print_d", "print_shift",
                              "print_line", "scan_s", "scan_shift",
                              "scan_inverse", "scan_line", "scan_seams",
                              "device_joints", "assign_steps", "page_terms",
                              "window_terms"})
#: The affine-alone door, which reads an affine that stands for no
#: placement through `from_native`, as before phase 1: the one function
#: outside the mapping and the fit that names a constructor.
AFFINE_ALONE_DOOR = ("src/holo/receiver/plugins/calibrate.py",
                     "scan_points_yx")


def _naming(names: frozenset[str]) -> dict[str, set[str]]:
    return {path: set(source.names & names) for path, source in refs.swept().items()
            if source.names & names}


def _without(tree: ast.Module, name: str) -> ast.Module:
    """A module's tree less its top-level function `name`."""
    return ast.Module(body=[node for node in tree.body
                            if not (isinstance(node, ast.FunctionDef)
                                    and node.name == name)],
                      type_ignores=[])


def test_no_reader_names_the_constructors_or_the_terms():
    naming = _naming(CONSTRUCTOR_NAMES)
    assert "src/holo/receiver/lib/page_map.py" in naming
    module, door = AFFINE_ALONE_DOOR
    assert naming.get(module) == {"from_native"}, naming.get(module)
    rest = refs.source_facts(_without(refs.swept()[module].tree, door))
    assert not rest.names & CONSTRUCTOR_NAMES, "only the door names one"
    outside = {path: sorted(hit) for path, hit in naming.items()
               if path not in NAMING_ALLOWED | {module}}
    assert outside == {}, (
        "a reader builds its pose from its placement through "
        "page_map.pose_for, and names neither the constructors nor the "
        "terms")
    planted = ast.parse("pose = page_map.from_level(level, frame)\n"
                        "terms = page_map.NO_TERMS\n")
    assert refs.source_facts(planted).names & CONSTRUCTOR_NAMES == {"from_level",
                                                          "NO_TERMS"}


def test_only_the_mapping_names_the_terms_arithmetic_and_no_gate_reads_them():
    naming = _naming(ARITHMETIC_NAMES)
    assert set(naming) <= MAPPING, sorted(set(naming) - MAPPING)
    readers = sorted(path for path, source in refs.swept().items()
                     if "terms" in source.attributes)
    assert "src/holo/receiver/lib/page_map.py" in readers
    outside = [path for path in readers if path not in MAPPING]
    assert outside == [], (
        "a term value is never an admission condition (STEP-TERMS-PLAN "
        "invariant 3): no module outside the mapping reads `.terms`")


#: The affine-alone doors: an affine that stands for no placement.  No
#: reader of the receiver calls them, nor the analyzer (its affine
#: override reads through `calibrate.placement_points_yx`,
#: analyzer/sample.py); `scan_points_yx` serves the instruments
#: (measure/yask) and the tests; `refine.local_segment` was removed on
#: 2026-11-24 (production code exists for production only).
AFFINE_ALONE_DOORS = frozenset({"scan_points_yx"})
#: The analyzer's override arm, which reads its affine through the K door.
OVERRIDE_ARM = "analyzer/sample.py"


def _calls_of(tree: ast.AST, names: frozenset[str]) -> list[int]:
    return [node.lineno for node in ast.walk(tree)
            if isinstance(node, ast.Call) and refs.call_name(node) in names]


def test_no_reader_calls_an_affine_alone_door():
    """A placement's read carries its terms: the K doors a reader calls
    are `calibrate.placement_points_yx` and `refine.placement_segment`,
    in the receiver and in the analyzer, whose override arm calls the
    first.  The affine-alone forms are defined, and called by the
    instruments and the tests only."""
    swept = refs.swept()
    assert any(path.startswith("analyzer/") for path in swept)
    hits = {path: _calls_of(source.tree, AFFINE_ALONE_DOORS)
            for path, source in swept.items()
            if source.calls & AFFINE_ALONE_DOORS}
    assert hits == {}
    assert "placement_points_yx" in swept[OVERRIDE_ARM].calls
    planted = ast.parse("points = calibrate.scan_points_yx(p.native_affine,"
                        " s, cells)\n")
    assert refs.source_facts(planted).calls & AFFINE_ALONE_DOORS
    assert _calls_of(planted, AFFINE_ALONE_DOORS) == [1]


def test_each_door_reads_through_pose_for():
    """The three doors build their pose with `page_map.pose_for` and no
    other constructor (the sweep on names is
    `test_no_reader_names_the_constructors_or_the_terms` above)."""
    doors = (("src/holo/receiver/plugins/color_region.py", "map_window"),
             ("src/holo/receiver/plugins/calibrate.py", "placement_points_yx"),
             ("src/holo/receiver/plugins/refine.py", "placement_segment"))
    for module, name in doors:
        function = next(node for node in refs.swept()[module].tree.body
                        if isinstance(node, ast.FunctionDef)
                        and node.name == name)
        assert _calls_of(function, frozenset({"pose_for"})), (module, name)
