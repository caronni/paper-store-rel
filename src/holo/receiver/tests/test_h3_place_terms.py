"""STEP-TERMS-PLAN F2 and F3 (section 6): the lattice placement looks for,
and the terms in placement.

F2, the lattice to look for.  Per scan axis the prior is the cell size the
sawtooth file gives the window's region (SAWTOOTH-SPLIT-2026-11-26 section
4, item 3; the format's formula, `sawtooth_file.mean_cell_px`) over the
level's scale, the window's pixels built at it, the fit's size tests and
gate per axis, the gate 3 % around it on an axis with a cell size and
today's 6 % around the declared pitch on one without
(`place_pass.lattice_prior`).  Pinned here: the rule and its early return;
the payload reads its frame's own region and is None where the file
changes nothing for the window; and on the K page's window the file's cell
size reaches the fit, whose gate holds it to 3 %.
That a window with no profile fits, samples and refines as before phase 1
to the bit is `test_h3_place_terms_identity`'s.

F3, the terms in placement.  The fitted pose carries the window's terms
(`page_steps.steps_in_window`): the candidate scan
(`page_map.candidate_points`, which routes them), the sampling and the
refinement read through it, and the placement carries the slices, the
print slice with k.  Pinned here: the candidate stack with terms is
`to_pixels(pose.moved(...))` to the bit; on planted stepped lattices at
k = 2 and 3, lines
and joints of both signs, every cell centre the production fit samples
lies within 0.05 cell of the planted truth but for the cells whose centre
a joint's band holds (a lossy band no scan px shows, a doubled one the
scan shows twice); on the loss print without joints the fit without the
terms takes F2's mean line; a profile the mapping cannot apply to the
pose (`page_steps.TermsRefused`, caught by name: any other error stays
one), and a pose whose lines' pitch the gate refuses, refuse the fit; and
the window pass settles such a window under its own reason,
`terms_refused` (the same window without the payload places, in
`test_h3_place_terms_identity`).  The
window pass on the rendered stepped pages,
each term handed in and taken away, is `test_h3_place_steps_fixtures`'
(the slow lane, on the excerpts).

The pose's pitch from the window's lines (`page_steps.line_pitch_scale`,
in `pose.fit_window_pose`): every planted case within 0.05 cell
(`PLANTED`: k2-joints, k2-loss and k3-joints), where the fit's own pitch
left 0.0995, 0.0262 and 0.1168 (those and the pose-consistent gauge on
that fit are measurements for F3's record, the comment after
`MEAN_PITCH_TOL`; the rendered stepped excerpts are
`test_h3_place_steps_fixtures`').  A profile that changes nothing for a
window hands its job no payload, and one with a joint alone near it hands
one (`TestUnits`), and a payload-free pass is the pass before phase 1 to
the bit (`test_h3_place_terms_identity`).

The tests sit in classes, one per chain under `--dist loadscope`: the
units and the planted lattices (one cached raster each).

The synthetic lattices are turned by 0.003 rad, not the generator's 0.012:
the retry arm's zoom searches 1.5 bins about the axis-aligned diagonal
(`pose._zoom_peak`), about 0.4 deg on a 1600 px crop at 8 px a cell, and at
0.012 rad it clips the angle (measured 2026-11-21: 0.0081 rad fitted, the
corner cells 0.53 cell off); that is the retry arm's reach, named in the
F2 report, not a property of the terms.
"""

from __future__ import annotations

import dataclasses
import functools
import math
from fractions import Fraction
from types import SimpleNamespace

import numpy as np
import pytest

from holo.receiver.format.identity import resolve_format_ref
from holo.receiver.lib import aperture, page_map, page_steps, page_terms, sawtooth_file
from holo.receiver.plugins import place_pass, place_sched, pose
from holo.receiver.tests import _h3_facts
from holo.receiver.tests import _h3_fixture_geometry as geo
from holo.receiver.tests import _h3_page_map_refs as refs
from holo.receiver.tests import _h3_place_stimuli as stimuli
from holo.receiver.tests import _h3_support
from holo.receiver.tests import _h3_step_raster as raster
from holo.receiver.tests._h3_place_stimuli import (CENTRE_TOL_CELLS, SYNTH_THETA,
                                                   TERMS_TOL_CELLS)

# PIN LEDGER -- the measured (`assert_measured`) pins of this module:
# 2026-11-21 (STEP-TERMS-PLAN F2, 1e62b4fa): `test_the_profile_gate_is_pinned`
# (PROFILE_PITCH_TOLERANCE, M0's 3 %).  Every other assertion is a comparison
# with frozen code, an identity or a planted truth.

SEED = 20261121
TINY_ROW = resolve_format_ref(stimuli.K_ROW_REF)
DOT_PX = raster.DOT_PX
SYNTH_NOISE = 4.0


# ===================================================== F2: the rule

def _synthetic(k, lines, joints=((), ()), n=None):
    """A stepped raster of the step detector's generator, one plane, and
    the window placement fits on it: its crop corner and cells."""
    n = n or (200 if k == 2 else 150)
    planes, truth = raster.render(n, k, lines[0], lines[1], joints[0],
                                joints[1], theta=SYNTH_THETA, n_planes=1,
                                noise=SYNTH_NOISE)
    luma = planes[0].astype(np.float32)
    corner = truth['m'] + 5 * k * DOT_PX
    return planes, truth, luma, (corner, corner), (n - 14, n - 14)


def _truth_cells(truth, k):
    """Per scan axis the cell size a file gives the planted raster: the
    format's formula on the device cell (k dots) over the printed extent,
    the cells' own dots (`truth['widths']`), where the mean cell is
    exactly the device cell less the lines' dots spread over the cells."""
    return tuple(sawtooth_file.mean_cell_px(
        float(k * DOT_PX), [SimpleNamespace(dots=d, sign=s) for _t, s, d in truth['lines'][a]],
        k, float(DOT_PX * sum(truth['widths'][a]))) for a in ('rows', 'cols'))


# ============================ the units: F2's rule, F3's payload, stack and device cell

class TestUnits:
    """F2's rule; F3's payload, the candidate stack with terms and the pose's pitch from the
    lines (the device cell)."""

    def test_the_profile_gate_is_pinned(self):
        _h3_support.assert_measured("PROFILE_PITCH_TOLERANCE",
                                    pose.PROFILE_PITCH_TOLERANCE, 0.03)

    def test_no_cell_size_changes_nothing(self):
        assert place_pass.lattice_prior(8.0, None, Fraction(1)) is None
        assert place_pass.lattice_prior(8.0, (None, None), Fraction(2)) is None

    def test_the_prior_is_the_file_s_cell_size_over_the_level_s_scale(self):
        """On an axis with the file's cell size (native px), that size over the level's scale
        and the 3 % gate; on the other, the declared pitch (level px) and the 6 % gate."""
        one = place_pass.lattice_prior(4.0, (7.9, 8.04), Fraction(2))
        assert one.pitch_yx == (7.9 / 2, 8.04 / 2)
        assert one.tolerance_yx == (pose.PROFILE_PITCH_TOLERANCE,) * 2
        half = place_pass.lattice_prior(4.0, (None, 5.97), Fraction(3, 2))
        assert half.pitch_yx == (4.0, 5.97 / 1.5)
        assert half.tolerance_yx == (pose.PITCH_TOLERANCE, pose.PROFILE_PITCH_TOLERANCE)

    def test_the_payload_reads_its_region_and_is_none_where_the_file_changes_nothing(self):
        """`place_sched.steps_payload`: the cell sizes the file gives the frame's own survey
        region (`page_steps.region_cell_px`, NaN read as none) and that region's lines and
        joints near the window; None where the region has no cell size and no line or joint
        is near, or the capture has no profile."""
        native, _truth, field = stimuli.k_page()
        job = stimuli.k_job(native, field)
        assert job.frame.region_index == 0
        other = (((0.0, 300.0), (900.0, 300.0)), 3, 1, 1)
        for profile in (None, stimuli.profile_steps(),
                        # a line of another survey region, a cell size of another region
                        stimuli.profile_steps(lines_y=[other]),
                        stimuli.profile_steps(cell_px=(6.1, 5.9), region=3)):
            store = SimpleNamespace(capture_steps=lambda _cid, p=profile: p)
            assert place_sched.steps_payload(store, job.frame, job.window) is None
        line = (((0.0, 300.0), (900.0, 301.0)), 0, 1, 1)
        store = SimpleNamespace(capture_steps=lambda _cid: stimuli.profile_steps(
            lines_y=[line, other], joints_x=[(250.5, 3.0)], cell_px=(4.4, None)))
        payload = place_sched.steps_payload(store, job.frame, job.window)
        assert payload.cell_dots == 2 and payload.cell_px_yx == (4.4, None)
        assert len(payload.lines.rows.polylines) == 1
        assert payload.lines.cols.joint_position_px.tolist() == [250.5]
        store = SimpleNamespace(capture_steps=lambda _cid: stimuli.profile_steps(
            cell_px=(None, 4.5)))
        alone = place_sched.steps_payload(store, job.frame, job.window)
        assert alone.cell_px_yx == (None, 4.5) and alone.lines.empty

    def test_a_joint_alone_near_a_window_gets_a_payload(self):
        """A window with a joint near it and no line or cell size still gets a payload: its
        fit's poses carry the joint (`page_steps.NearLines.empty` counts the joints)."""
        native, _truth, field = stimuli.k_page()
        job = stimuli.k_job(native, field)
        store = SimpleNamespace(capture_steps=lambda _cid: stimuli.profile_steps(
            joints_x=[(250.5, 3.0)]))
        payload = place_sched.steps_payload(store, job.frame, job.window)
        assert payload is not None and payload.cell_px_yx == (None, None)
        assert not payload.lines.empty and not payload.lines.cols.polylines
        assert payload.lines.cols.joint_position_px.tolist() == [250.5]

    def test_the_file_s_cell_size_reaches_the_fit_which_holds_it_within_3_percent(self):
        """The K page's window (3 native px a cell, the declared pitch) through the production
        pass with a payload whose cell size is the file's alone (no line near): the pixels the
        fit reads are built at `lattice_prior` of that size, and the lattice is accepted 2 % off
        the file's size and refused 4.5 % off it (the 3 % gate, where the declared pitch's 6 %
        would admit it).  That the same window without the payload places is
        `test_h3_place_terms_identity`'s (its `word` route, to the bit)."""
        native, _truth, field = stimuli.k_page()
        job = stimuli.k_job(native, field)
        assert job.frame.pitch_level_px * float(job.frame.scale) == 3.0
        for ratio, placed in ((1.02, True), (1.045, False)):
            store = SimpleNamespace(capture_steps=lambda _cid, r=ratio: stimuli.profile_steps(
                cell_px=(3.0 / r, 3.0 / r)))
            payload = place_sched.steps_payload(store, job.frame, job.window)
            assert payload is not None and payload.lines.empty
            stepped = dataclasses.replace(job, steps=payload)
            pixels, _crop_origin = place_pass._window_crop(stepped)
            assert pixels.lattice == place_pass.lattice_prior(
                job.frame.pitch_level_px, payload.cell_px_yx, job.frame.scale)
            assert pixels.lattice.tolerance_yx == (pose.PROFILE_PITCH_TOLERANCE,) * 2
            result = place_pass.run_window_pass(stepped)
            assert (result.outcome == "accepted") is placed, (ratio, result.outcome)
            assert (result.placement is not None) is placed

    def test_two_lines_in_one_cell_settle_the_window_as_terms_refused(self):
        """F's defect fixed (SAWTOOTH-SPLIT-2026-11-26 section 3): the K page's window through
        the production pass, its payload from prepare's own reader (`place_sched.steps_payload`)
        on a fact holding two lines of opposite sign at one cell's END (page cell 60, native y
        3 * 61 + 60.5 px), which the mapping refuses (`page_steps.TermsRefused`, two lines on
        one cell): the window settles under its own reason, `terms_refused`, with no placement,
        and its fit names that refusal; with one of the two lines it places carrying the line
        (without the payload it places: `test_h3_place_terms_identity`'s `word` route)."""
        native, _truth, field = stimuli.k_page()
        job = stimuli.k_job(native, field)
        region = SimpleNamespace(region_index=0, origin_yx=job.frame.origin_native_yx,
                                 extent_px=job.frame.survey_extent_px)
        oy, ox = job.frame.origin_native_yx
        y = 3.0 * 61 + stimuli.K_MARGIN_PX - 0.5
        line = [[float(ox), y], [float(ox + job.frame.survey_extent_px[1] - 1), y]]

        def outcome(signs):
            rows = _h3_facts.step_axis(polylines=[line] * len(signs), region=[0] * len(signs),
                                       dots=[1] * len(signs), sign=list(signs))
            fact = _h3_facts.steps_fact("cap", 3, (region,), rows, _h3_facts.step_axis())
            store = SimpleNamespace(capture_steps=lambda _cid: fact)
            payload = place_sched.steps_payload(store, job.frame, job.window)
            assert payload is not None and len(payload.lines.rows.polylines) == len(signs)
            stepped = dataclasses.replace(job, steps=payload)
            return stepped, place_pass.run_window_pass(stepped)

        stepped, refused = outcome((1, -1))
        assert refused.outcome == "terms_refused" and refused.placement is None
        assert [event.state for event in refused.events] == ["terms_refused"]
        assert stepped.lattice_seed is None
        pixels, _crop_origin = place_pass._window_crop(stepped)
        fit = pose.fit_window_pose(pixels, None)
        assert fit.segment is None
        assert fit.steps_refused == "assign_steps: two lines assigned to one cell"
        _stepped, one = outcome((1,))
        assert one.outcome == "accepted" and one.placement.print_steps[0][0].size == 1

    def test_the_candidate_stack_with_terms_is_every_moved_pose(self):
        """`candidate_points` routes the terms: each candidate of the stack is
        the moved pose, which keeps them, through `to_pixels`, to the bit; and
        the terms move the points (the stack without them differs)."""
        compared = 0
        for rot_k, scale in ((0, Fraction(1)), (1, Fraction(3, 2)),
                             (3, Fraction(4))):
            _placement, _frame, stepped = refs.planted(rot_k, scale)
            assert not stepped.terms.empty
            cells = geo.grid_cells((0, 0), refs.SHAPE)[::7]
            angles, phases = pose._refine_grids()
            pairs = refs.pairs(phases)
            stack = page_map.candidate_points(stepped, cells, angles, pairs)
            for a, angle in enumerate(angles):
                for p, (delta_y, delta_x) in enumerate(pairs):
                    one = page_map.to_pixels(stepped.moved(
                        float(angle), float(delta_y), float(delta_x)), cells)
                    assert refs.bits(stack[a, p]) == refs.bits(one), (a, p)
                    compared += 1
            bare = page_map.candidate_points(
                dataclasses.replace(stepped, terms=page_map.NO_TERMS), cells,
                angles, pairs)
            assert np.abs(stack - bare).max() > 0.5
        print(f"candidate_points with terms: {compared} candidates equal to the "
              f"moved poses through to_pixels by raw bytes")

    @pytest.mark.parametrize("reversed_axis", (False, True))
    @pytest.mark.parametrize("k", (2, 3))
    def test_the_device_cell_is_read_off_every_pair_of_lines(self, k, reversed_axis):
        """`page_terms.device_cell`: lines of both signs and of one and two
        dots, their ENDs where a pose of pitch f times the mean lattice's puts
        them (e = (u + D(u)) / ((1 + a) f) plus a constant, u the END's edge:
        t + 1 aligned, t reversed), give a device cell of 1 / ((1 + a) f) pose
        cells; and `page_steps.line_pitch_scale` turns it into the column
        factor (1 + a) times that, 1 / f, the pose's pitch made the lines'."""
        rng = np.random.default_rng((SEED, k, reversed_axis))
        cells = np.cumsum(rng.integers(9, 30, 9)).astype(np.int16)
        dots = rng.integers(1, k, cells.size).astype(np.int8)
        signs = rng.choice((1, -1), cells.size).astype(np.int8)
        step = 1.0 / k
        sigma = signs * dots.astype(np.float64) * step
        slope, off = page_terms.print_line(cells.astype(np.int64), sigma, 0, 240)
        edges = cells + (0.0 if reversed_axis else 1.0)
        device = edges + page_terms.print_d(edges - 0.5, cells.astype(np.int64),
                                            sigma)
        for f in (1.0, 1.001, 0.9985):
            ends = device / ((1.0 + slope) * f) + 3.25
            assigned = page_terms.Assigned(cells, dots, signs, ends)
            got = page_terms.device_cell(assigned, step, reversed_axis)
            assert math.isclose(got, 1.0 / ((1.0 + slope) * f), rel_tol=1e-12)
            found = SimpleNamespace(
                device_cells_yx=(got, None),
                pose=SimpleNamespace(terms=SimpleNamespace(
                    line_yx=((slope, off), (0.0, 0.0)))))
            scale = page_steps.line_pitch_scale(found)
            assert math.isclose(scale[0], 1.0 / f, rel_tol=1e-12)
            assert scale[1] == 1.0
        one = page_terms.Assigned(cells[:1], dots[:1], signs[:1], np.zeros(1))
        assert page_terms.device_cell(one, step, reversed_axis) is None
        assert page_steps.line_pitch_scale(None) is None
        assert page_steps.line_pitch_scale(SimpleNamespace(
            device_cells_yx=(None, None))) is None


# ------------------------------- F3 (b): a planted stepped lattice, sampled

#: The whole-cell offsets `_sampled_error` tries between the fit's local
#: cells and the planted page cells, per axis (measured 2026-11-24: (6, 5)
#: on every case, with the terms and without; the window's corner is the
#: page's cell 5, the lattice turned about the raster's centre), and the
#: stride of the sparse grid it judges them on (the whole grid until
#: 2026-11-24, the same offsets at 1/81 of the cost).
OFFSET_RANGE = range(3, 10)
OFFSET_STRIDE = 9


def _sampled_error(truth, pixels, fit, cells):
    """Per local cell, the fitted pose's sampled centre against the planted
    one, at the whole-cell offset that fits best (judged by the median on a
    sparse grid, every `OFFSET_STRIDE`-th cell an axis): its distance in
    cells, the error per axis in cells, and whether a joint's band holds
    it."""
    grid = np.stack(np.meshgrid(np.arange(cells[0]), np.arange(cells[1]),
                                indexing="ij"), -1).reshape(-1, 2)
    level = (page_map.to_pixels(fit.segment.pose, grid.astype(np.float64))
             - aperture.lookup_yx(np.zeros(2), pixels.aperture_px))
    pitch = fit.segment.pose.pitch_px
    sparse = np.flatnonzero((grid % OFFSET_STRIDE == 0).all(axis=1))

    def error_yx(offset, rows):
        source = stimuli.source_of(truth, grid[rows] + offset)
        return source, (stimuli.scanned(truth, source) - level[rows]) / pitch

    offset = min(((dy, dx) for dy in OFFSET_RANGE for dx in OFFSET_RANGE),
                 key=lambda at: np.median(np.hypot(*error_yx(at, sparse)[1].T)))
    source, error = error_yx(offset, slice(None))
    return np.hypot(*error.T), error, stimuli.in_a_band(truth, source)


#: (k, rows (gaps, sign), cols (gaps, sign), row joints (fractions of the
#: schedule, size px), column joints): both signs of lines at both k, a
#: loss schedule without joints, and joints lossy and doubling on both
#: axes.  The loss schedule carried no sign until 2026-11-26 and was fitted
#: under the loss hypothesis, which is its planted sign: the lattice and the
#: slices are the ones it had.
#: The two cases of the same lines without joints were folded into the
#: joints' on 2026-11-24 (the same lines plus joints, every cell outside the
#: bands still held to the bar).
#: One axis mixing a loss and a gain is not here: on it the spectrum
#: carries sidebands of the phase's square wave inside the 3 % gate, and
#: the lattice fit takes one (measured 2026-11-21, k = 3: 12.24 px against
#: a prior of 12.05 and the terms then misassigned; 11.81 against 11.87 and
#: the corners 0.37 cell off), which is F2's lattice and not F3's terms
#: (named in the F2/F3 report).
PLANTED = {
    "k2-loss": (2, ((20, 26), 1), ((21, 25), 1), ((), 0), ((), 0)),
    "k2-joints": (2, ((20, 26), 1), ((21, 25), -1), ((0.55,), -3),
                  ((0.3, 0.7), 3)),
    "k3-joints": (3, ((18, 24), 1), ((20, 26), -1), ((0.5,), 3),
                  ((0.35,), -3)),
}
#: The case F2's mean line is read on: the loss schedule, no joint.
MEAN_LINE_CASES = frozenset({"k2-loss"})
#: THE TERMS' BAR (`_h3_place_stimuli.TERMS_TOL_CELLS`) measured 2026-11-21
#: at 2.8e-4 cell at most on every case here.
#: F2's mean line: on the loss print the fit, without the terms, takes the
#: mean pitch `declared * (1 - s * sum d / (k L))`
#: within this (measured 2026-11-24: 0.09 % on both axes); the profile-free
#: fit takes the mirror line about the device pitch (8.1807 px against
#: 8.1885 there, STEP-TERMS-PLAN's F2 record), a measurement for F2's
#: record, not a law.
MEAN_PITCH_TOL = 0.003
#: The pose's pitch from the window's lines (`page_steps.line_pitch_scale`,
#: `page_steps.at_line_pitch` in `pose.fit_window_pose`, 2026-11-21) holds
#: every case to `CENTRE_TOL_CELLS` (0.0101, 0.0062 and 0.0227 cell on
#: k2-joints, k2-loss and k3-joints, measured 2026-11-24); the fit's own
#: pitch, F3 as first built, left 0.0995, 0.0262 and 0.1168, and the
#: pose-consistent gauge on that fit 0.0100, 0.0062 and 0.0228: F3's two
#: gauges, measured beside this test until 2026-11-24, measurements for
#: F3's record.
#: 2026-11-26 (SAWTOOTH-SPLIT step 3): the phase fit reads no correction
#: and the spectral annulus one centre, as before phase 1; the cases sit
#: at 0.0264, 0.0181 and 0.0237 cell (the joints' bands' cells left out,
#: 215, 0 and 249 of 34596, 34596 and 18496), inside the bar.


def _planted_case(name):
    k, rows, cols, jy, jx = PLANTED[name]
    n = 200 if k == 2 else 150
    lines = []
    for (gaps, sign), seed, first in ((rows, 5, 8), (cols, 6, 10)):
        lines.append([(t, sign, 1)
                      for t in raster.schedule(n, gaps, first, seed)])
    joints = tuple(raster.mid_joints(n, k, axis_lines, fractions, size)
                   if fractions else ()
                   for (fractions, size), axis_lines in ((jy, lines[0]),
                                                         (jx, lines[1])))
    return k, n, lines, joints


@functools.cache
def _planted(name):
    """A planted case's raster, built once per process: its case, truth,
    luma, window corner and cells, the lattice it is fitted under and the
    window's profile (the planted truth)."""
    k, n, lines, joints = _planted_case(name)
    _planes, truth, luma, origin, cells = _synthetic(k, lines, joints, n)
    near = stimuli.truth_lines(truth)
    lattice = place_pass.lattice_prior(float(k * DOT_PX), _truth_cells(truth, k),
                                       Fraction(1))
    profile = pose.WindowProfile(near, k, Fraction(1), (0, 0))
    return SimpleNamespace(k=k, n=n, joints=joints, truth=truth, luma=luma,
                           origin=origin, cells=cells, lattice=lattice,
                           profile=profile)


def _fitted(case, profile=True):
    """The production fit of a planted case under its lattice, its pixels
    built at it (`pose.window_pixels`, as `place_pass._window_crop` builds
    them), with the window's profile or without it."""
    pixels = pose.window_pixels(
        case.luma, np.ones(case.luma.shape, bool), case.origin, case.cells,
        case.lattice, 240.0, TINY_ROW,
        case.profile if profile else None)
    return pixels, pose.fit_window_pose(pixels)


def _non_affine(error_yx, cells, band):
    """The sampled error, cells per axis, less its least-squares affine over
    the cells outside the bands."""
    grid = np.stack(np.meshgrid(np.arange(cells[0]), np.arange(cells[1]),
                                indexing="ij"), -1).reshape(-1, 2)
    design = np.c_[grid, np.ones(grid.shape[0])]
    solution, *_ = np.linalg.lstsq(design[~band], error_yx[~band], rcond=None)
    return np.abs(error_yx - design @ solution)


class TestPlanted:
    """F3 (b) on planted stepped lattices: every sampled centre at its planted truth; F2's
    mean line; the fit's two refusals of the terms (audit gap 11)."""

    @pytest.mark.parametrize("name", sorted(PLANTED))
    def test_a_planted_stepped_lattice_is_sampled_at_its_centres(self, name):
        case = _planted(name)
        pixels, fit = _fitted(case)
        assert fit.segment is not None, fit.steps_refused
        slices = fit.segment.slices
        assert slices.print_steps[2] == case.k
        assert all(slices.print_steps[a][0].size for a in (0, 1))
        assert bool(slices.scan_joints) == any(case.joints)
        error, error_yx, band = _sampled_error(case.truth, pixels, fit,
                                               case.cells)
        terms = _non_affine(error_yx, case.cells, band)[~band].max()
        assert terms <= TERMS_TOL_CELLS, terms
        assert error[~band].max() <= CENTRE_TOL_CELLS, error[~band].max()
        # the same fit without the terms (F2 alone) misses the bar: the terms
        # are what places the cells
        bare_pixels, bare = _fitted(case, profile=False)
        bare_error, bare_yx, _band = _sampled_error(case.truth, bare_pixels,
                                                    bare, case.cells)
        assert bare_error.max() > 2 * CENTRE_TOL_CELLS
        assert _non_affine(bare_yx, case.cells, band)[~band].max() > 0.1
        if name in MEAN_LINE_CASES:
            # F2's mean line: the fit without the terms takes the mean pitch
            for axis, axis_name in enumerate(("rows", "cols")):
                signed = sum(s * d for _t, s, d in case.truth["lines"][axis_name])
                mean = case.k * DOT_PX * (1.0 - signed / (case.k * case.n))
                assert abs(bare.segment.pitch_yx_px[axis] / mean - 1.0) \
                    < MEAN_PITCH_TOL, (axis, bare.segment.pitch_yx_px)
        print(f"{name}: {error.size} centres, {int(band.sum())} in a joint's "
              f"band; off by at most {error[~band].max():.4f} cell (median "
              f"{np.median(error[~band]):.4f}), less the best affine "
              f"{terms:.5f}; without the terms {bare_error.max():.3f}")

    def test_a_profile_the_pose_cannot_read_refuses_the_fit(self, monkeypatch):
        """`pose.StepsRefused` (gap 11 a): the window's lines raise the
        mapping's refusal (`page_steps.TermsRefused`) in
        `page_steps.steps_in_window`, and the fit refuses with the reason,
        never a pose without the terms; any other error is not caught."""
        def refuse(*_args, **_kwargs):
            raise page_steps.TermsRefused("planted")

        monkeypatch.setattr(page_steps, "steps_in_window", refuse)
        _pixels, fit = _fitted(_planted("k2-loss"))
        assert fit.segment is None and fit.steps_refused == "planted"

        def broken(*_args, **_kwargs):
            raise ValueError("a programming error")

        monkeypatch.setattr(page_steps, "steps_in_window", broken)
        with pytest.raises(ValueError, match="a programming error"):
            _fitted(_planted("k2-loss"))

    def test_a_lines_pitch_off_the_gate_refuses_the_fit(self, monkeypatch):
        """The pose at its lines' pitch is judged by the fit's gate (gap 11
        b): a pitch 30 % off it refuses the fit, as the gate refuses any
        lattice (no `steps_refused`, so the window settles as
        `pose_refused`, never as the mapping's `terms_refused`)."""
        def off(found_pose, *_args):
            return dataclasses.replace(found_pose, jacobian_yx=tuple(
                tuple(1.3 * value for value in row)
                for row in found_pose.jacobian_yx))

        monkeypatch.setattr(page_steps, "at_line_pitch", off)
        _pixels, fit = _fitted(_planted("k2-loss"))
        assert fit.segment is None
        assert fit.steps_refused is None
