"""STEP-TERMS-PLAN F0b: every reader's door onto `page_map.pose_for`, to
the bit.

The readers built their poses themselves until 2026-11-21: the colour
window (`color_region.region_window`) through `page_map.from_level`, K's
sample points (`calibrate.scan_points_yx`) and K's refinement
(`refine.local_segment`) through `page_map.from_native`.  Now each builds
it from its placement through `page_map.pose_for` (the placement's
affine and its two slices, empty until STEP-TERMS-PLAN F3), the K doors
as `calibrate.placement_points_yx` and `refine.placement_segment`, the
affine-alone forms kept for an affine that stands for no placement.

The method is F0's (`test_h3_page_map_moves`): the OLD code is kept as a
frozen reference (`_h3_page_map_refs`), copied verbatim from the tree before the change
(commit 07ba1a6b: `lib/page_map.py`'s four-field `Pose` with its
`points` and `moved`, `cell_points`, `from_level`, `from_native` and
`to_pixels`; `color_region.region_window`; `calibrate.scan_points_yx`;
`refine.local_segment`), and every pose, every point and every array the
new code hands `map_coordinates` is compared with it to the bit: arrays
by dtype, shape and raw bytes, floats by their IEEE bytes.  The fixtures
are random placements over the four turns and the ladder's scales, K's
synthetic printed window of `test_h3_plugins_calibrate_refine` (its one
spelling is in `_h3_page_map_refs`; read, and refined on that module's
two-entry candidate grid: the wiring needs two candidates, not the search
box, which that module pins) and the colour
base arm on noise planes.  Each comparison has a planted negative that
moves only last bits or the frame, which must be seen.  `level_affine` and
`CellFrame` are the live ones: this change does not touch them.

The doors on a placement WITH slices (SUITE-AUDIT-2026-11 10.3 gap 5):
the colour window, K's segment and K's refinement's base pose each read
the placement's planted D and S through `pose_for` at their own frame and
level, at two turns and two scales, each with a guard that the slices move
the read by more than a tenth of a cell.

The doors' two source pins (no reader calls an affine-alone door, each door
reads through `pose_for`) moved to `test_h3_page_map_terms`' by-source block
on 2026-11-24 (the whole-lane review, R9 B5), so that the mapping's name and
door pins read the one parse a process in one module.
"""

from __future__ import annotations

import dataclasses
from fractions import Fraction
from types import SimpleNamespace

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.format import identity
from holo.receiver.format.identity import resolve_format_ref
from holo.receiver.lib import page_map
from holo.receiver.lib.geometry import TILE_CELLS
from holo.receiver.plugins import calibrate, color_region, refine
from holo.receiver.plugins import color_region_anchor as anchor
from holo.receiver.tests import _h3_fixture_geometry as geo
from holo.receiver.tests import _h3_page_map_refs as refs

# PIN LEDGER -- this module has no measured (`assert_measured`) pins:
# every assertion is a comparison with the frozen old code.

SEED = 20261121
TURNS = (0, 1, 2, 3)
CASES = 400
#: The doors' identity's random placements (one seed chunk of the four it ran as).
DOOR_CASES = 100
COLOR_ROW = "c3-cmy8-r0550x0550x0547@10x10"


def _no_terms(*poses) -> None:
    for one in poses:
        assert one.terms is page_map.NO_TERMS


def _old_placement_points(placement, frame, page_cells_yx, offsets_px=None):
    return refs.old_scan_points_yx(placement.native_affine, frame,
                                   page_cells_yx, offsets_px)


def _old_placement_segment(placement, source_per_output, page_cells_yx):
    return refs.old_local_segment(placement.native_affine, source_per_output,
                                  page_cells_yx)


#: The tree before the change: the frozen doors and the frozen
#: cell-to-pixel function, patched in.
OLD_TREE = ((page_map, "to_pixels", refs.old_to_pixels),
            (color_region, "region_window", refs.old_region_window),
            (calibrate, "placement_points_yx", _old_placement_points),
            (refine, "placement_segment", _old_placement_segment))


#: What the sampled comparisons covered, printed at the end of each test.
COVERED = {"calls": 0, "coordinates": 0}


def _assert_same_run(monkeypatch, run) -> tuple:
    """`run()` under the old tree and the live one, recorded by
    `_h3_page_map_refs.sampled` (the raster by its bytes at every call: the
    readers cut and filter their crops inside the run, so the object is new
    each time): every sampler call and the result equal to the bit.  The
    live run's (calls, result)."""
    after = refs.assert_same_runs(refs.sampled(monkeypatch, run, OLD_TREE),
                                  refs.sampled(monkeypatch, run),
                                  read=refs.pose_bits)
    COVERED["calls"] += len(after[0])
    COVERED["coordinates"] += sum(int(np.asarray(call[1]).size) // 2
                                  for call in after[0])
    return after


# ------------------------------------------------------ random placements

def _random_placement(rng: np.random.Generator) -> data.Placement:
    height, width = (int(rng.integers(8, 201)), int(rng.integers(8, 201)))
    y0, x0 = int(rng.integers(0, 400)), int(rng.integers(0, 400))
    level = int(rng.integers(0, 4))
    wid = ("cap", level, 0, (y0, x0, y0 + height, x0 + width))
    local = geo.grid_cells((0, 0), (height, width))
    keep = rng.random(local.shape[0]) < 0.6
    return geo.window_placement(wid, refs.random_affine(rng), local[keep],
                                rot_k=int(rng.integers(4)))


def _store(row, placement: data.Placement, scale: Fraction):
    return SimpleNamespace(
        row=row, placement=lambda wid: placement,
        level=lambda capture_id, level_index: SimpleNamespace(scale=scale))


def _random_case(rng):
    placement = _random_placement(rng)
    scale = refs.SCALES[int(rng.integers(len(refs.SCALES)))]
    return placement, scale


# --------------------------------------------------- the three doors' poses

def test_each_door_s_pose_is_today_s_on_random_placements():
    """The colour window's pose, K's sample points' pose and K's
    refinement's pose from `pose_for` equal the old door's, field by
    field to the bit, and carry `NO_TERMS`; the points too.  One id at
    the first of the four seed chunks it ran as until 2026-11-24 (under
    `--dist loadscope` a module is one chain, so chunks spread nothing)."""
    rng = np.random.default_rng((SEED, 1, 0))
    row = resolve_format_ref(COLOR_ROW)
    for _case in range(DOOR_CASES):
        placement, scale = _random_case(rng)
        store = _store(row, placement, scale)
        new = color_region.region_window(store, placement.window_id)
        old = refs.old_region_window(store, placement.window_id)
        assert refs.pose_bits(new) == refs.pose_bits(old)
        _no_terms(new.pose)
        page = rng.integers(0, 500, (int(rng.integers(1, 300)), 2))
        frame = page_map.CellFrame.page_cells((0, 0))
        k_pose = page_map.pose_for(placement, frame, scale)
        assert refs.pose_bits(k_pose) == refs.pose_bits(refs.old_from_native(
            tuple(placement.native_affine), scale, frame))
        offsets = (None if rng.random() < 0.5
                   else rng.normal(0.0, 1.5, page.shape))
        old_points = refs.old_scan_points_yx(placement.native_affine, scale,
                                             page, offsets)
        assert refs.pose_bits(calibrate.placement_points_yx(
            placement, scale, page, offsets)) == refs.pose_bits(old_points)
        assert refs.pose_bits(calibrate.scan_points_yx(
            placement.native_affine, scale, page, offsets)) == refs.pose_bits(
                old_points)
        segment = refine.placement_segment(placement, scale, page)
        assert refs.pose_bits(segment) == refs.pose_bits(refs.old_local_segment(
            placement.native_affine, scale, page))
        _no_terms(k_pose, segment[0])


def test_moved_is_today_s_move():
    """`Pose.moved` against the frozen one; that it keeps the terms is
    `test_h3_page_map_terms`' (on real terms, not `NO_TERMS`)."""
    rng = np.random.default_rng((SEED, 3))
    for _case in range(CASES):
        placement, scale = _random_case(rng)
        frame = page_map.CellFrame.page_cells((0, 0))
        new = page_map.pose_for(placement, frame, scale)
        old = refs.old_from_native(tuple(placement.native_affine), scale,
                                   frame)
        move = (float(rng.uniform(-0.3, 0.3)), float(rng.uniform(-1, 1)),
                float(rng.uniform(-1, 1)))
        assert refs.pose_bits(new.moved(*move)) == refs.pose_bits(
            old.moved(*move))


def test_the_negatives_see_a_last_bit_and_a_frame():
    """The comparison is not blind: the pose one ulp off, the half cell
    taken before the product (calibrate's spelling before step 1b) and
    the wrong frame each fail it."""
    rng = np.random.default_rng((SEED, 4))
    placement, scale = _random_placement(rng), Fraction(27, 20)
    frame = page_map.CellFrame.page_cells((0, 0))
    pose = page_map.pose_for(placement, frame, scale)
    nudged = dataclasses.replace(pose, origin_yx=(
        float(np.nextafter(pose.origin_yx[0], np.inf)), pose.origin_yx[1]))
    assert refs.pose_bits(nudged) != refs.pose_bits(pose)
    page = rng.integers(0, 500, (64, 2)).astype(np.float64)
    level = page_map.level_affine(placement.native_affine, scale)
    respelt = (page + 0.5) @ level[:, :2].T + level[:, 2]
    got = page_map.to_pixels(pose, page)
    assert np.allclose(respelt, got, rtol=0.0, atol=1e-6)
    assert refs.pose_bits(respelt) != refs.pose_bits(got)
    # a quarter turn of the reader's frame (rot 0 would be the page frame
    # itself, which differs only in a -0.0)
    turned = page_map.pose_for(placement, page_map.CellFrame.window_cells(
        1, (8, 8), (0, 0)), scale)
    assert refs.pose_bits(turned) != refs.pose_bits(pose)


# ------------------------------------------------ the readers, sampled

@pytest.fixture(scope="module")
def k_fixture():
    row = resolve_format_ref(refs.K_FOSSIL)
    geometry = identity.build_site_geometry(row)
    return row, geometry, calibrate.build_site_lookup(geometry)


def test_k_s_read_hands_the_sampler_today_s_points(k_fixture, monkeypatch):
    """`calibrate.calibrate_window` and `resample_window` on K's printed
    window, at four turns and two scales (`test_h3_plugins_calibrate_
    refine`'s synthetic page), every sampler call and the evidence."""
    row, geometry, lookup = k_fixture
    shape = (48, 48)
    calls = 0
    for rot_k in TURNS:
        for scale in (Fraction(1), Fraction(3, 2)):
            local = geo.grid_cells((0, 0), shape)
            placement = dataclasses.replace(
                refs.k_placement(rot_k, (0, 0) + shape, local), rot_k=rot_k)
            cells = calibrate.window_page_cells(placement, shape,
                                                row.cells_yx)
            points = refs.old_scan_points_yx(placement.native_affine, scale,
                                         cells)
            rng = np.random.default_rng((SEED, 5, rot_k))
            plane = rng.normal(150.0, 50.0, (
                int(points[:, 0].max()) + 40,
                int(points[:, 1].max()) + 40)).astype(np.float32)

            def run():
                evidence = calibrate.calibrate_window(
                    (plane,), placement, shape, row, lookup,
                    refs.K_SAMPLE_PITCH_PX / float(scale), scale)
                again = calibrate.resample_window(
                    (plane,), placement, evidence, row, lookup,
                    refs.K_SAMPLE_PITCH_PX / float(scale), scale)
                return evidence, again

            calls += len(_assert_same_run(monkeypatch, run)[0])
    assert calls >= 2 * len(TURNS)
    print(f"K read: {COVERED}")


@pytest.fixture(scope="module")
def k_print(k_fixture):
    """`test_h3_plugins_calibrate_refine`'s print shifted by a quarter cell
    off its placement: (placement, evidence, plane, printed)."""
    row, geometry, lookup = k_fixture
    return refs.k_shifted_print(row, geometry, lookup, refs.K_FIT_SHIFT_CELLS)


def _two_entry_grid(monkeypatch) -> None:
    """Refine's candidates cut to the pose and the print's own shift, with
    no fine grid (`test_h3_plugins_calibrate_refine`'s device): the doors'
    wiring in milliseconds, the adoption still reached."""
    monkeypatch.setattr(refine, "candidate_grid", lambda: (
        (0.0, 0.0, 0.0), (0.0, refs.K_FIT_SHIFT_CELLS, 0.0)))
    monkeypatch.setattr(refine, "fine_grid", lambda best: ())


def _k_refine(placement, evidence, plane, printed,
              source_per_output=Fraction(1)):
    return refine.refine_window(placement, evidence, plane, (0, 0),
                                refs.K_FIT_PAPER, source_per_output, printed,
                                aperture_px=refs.K_RAW_PLANE_WIDTH_PX)


def test_k_s_refinement_hands_the_sampler_today_s_points(k_print,
                                                         monkeypatch):
    """`refine.refine_window` on the shifted print, on the two-entry grid:
    every sampler call (the baseline and each candidate at least) and the
    revision, which adopts the print's shift."""
    _two_entry_grid(monkeypatch)
    calls, revision = _assert_same_run(monkeypatch, lambda: _k_refine(*k_print))
    assert len(calls) >= 3
    assert revision.adopted is True and revision.du_cells == refs.K_FIT_SHIFT_CELLS
    print(f"K refinement: {COVERED}")


def test_the_colour_base_arm_hands_the_sampler_today_s_points(monkeypatch):
    """`color_region.base_features` on the window `region_window` builds
    from a store, at four turns and the ladder's scales, and the colour
    refinement's sampler on moved poses of it."""
    row = resolve_format_ref(COLOR_ROW)
    rng = np.random.default_rng((SEED, 6))
    planes = tuple(rng.uniform(20.0, 240.0, (900, 900)).astype(np.float32)
                   for _plane in range(3))
    calls = 0
    for rot_k in TURNS:
        for scale in (Fraction(1), Fraction(2), Fraction(3, 2),
                      Fraction(27, 20)):
            shape = (24, 40)
            pitch = 9.0
            native = (pitch, 0.2, 300.0, -0.15, pitch * 1.01, 280.0)
            wid = ("cap", 0, 0, (64, 64, 64 + shape[0], 64 + shape[1]))
            placement = geo.window_placement(
                wid, native, geo.grid_cells((0, 0), shape), rot_k=rot_k)
            store = _store(row, placement, scale)

            def run():
                window = color_region.region_window(store, wid)
                base = color_region.base_features(
                    planes, window, window.scan_points_yx,
                    pitch / float(scale), 1.0)
                moved = window.pose.moved(0.05, 0.25, -0.125)
                local = np.asarray(window.local_cells_yx, np.float64)
                y0, x0, raw = anchor.native_crop(
                    planes, anchor.window_points(window.shape_yx_cells,
                                                 window.pose), 12)
                read = anchor.sample_rgb(raw, y0, x0, page_map.to_pixels(
                    moved, local))
                return window, base, read

            calls += len(_assert_same_run(monkeypatch, run)[0])
    assert calls > 0
    print(f"colour: {COVERED}")


def _planted_points(placement, frame, page_cells_yx, offsets_px=None):
    """K's points with the half cell taken before the product, the
    spelling `calibrate.scan_points_yx` had before MAPPING-PLAN step 1b:
    the same numbers but for last bits."""
    level = page_map.level_affine(placement.native_affine, frame)
    points = ((np.asarray(page_cells_yx, np.float64) + 0.5)
              @ level[:, :2].T + level[:, 2])
    return points if offsets_px is None else points + offsets_px


def _planted_window(store, wid):
    """The colour window with its first scan point one ulp late."""
    window = _REAL_REGION_WINDOW(store, wid)
    points = np.array(window.scan_points_yx, copy=True)
    points[0, 0] = np.nextafter(points[0, 0], np.inf)
    return dataclasses.replace(window, scan_points_yx=points)


def _planted_segment(placement, source_per_output, page_cells_yx):
    pose, local = _REAL_SEGMENT(placement, source_per_output, page_cells_yx)
    return pose.moved(0.0, 1e-12, 0.0), local


_REAL_REGION_WINDOW = color_region.region_window
_REAL_SEGMENT = refine.placement_segment


def test_the_sampled_comparisons_see_a_planted_respelling(k_fixture, k_print,
                                                          monkeypatch):
    """Each reader's comparison catches a door that moves only last bits:
    K's points with the half cell before the product, the colour window's
    first scan point one ulp late, K's refinement pose moved by 1e-12
    cell.  The planted run against the live tree (the live tree equal to the
    old one is the three tests above), K's refinement on the two-entry
    grid."""
    row, _geometry, lookup = k_fixture
    placement, _evidence, plane, _printed = k_print
    shape = (TILE_CELLS, TILE_CELLS)
    _two_entry_grid(monkeypatch)

    def k_read():
        return calibrate.calibrate_window(
            (plane,), placement, shape, row, lookup, refs.K_SAMPLE_PITCH_PX,
            Fraction(1))

    def k_refine():
        return _k_refine(*k_print)

    color_row = resolve_format_ref(COLOR_ROW)
    planes = tuple(np.random.default_rng((SEED, 7, plane_index)).uniform(
        20.0, 240.0, (700, 700)).astype(np.float32) for plane_index in range(3))
    wid = ("cap", 0, 0, (64, 64, 88, 104))
    colour_placement = geo.window_placement(
        wid, (9.0, 0.2, 300.0, -0.15, 9.09, 280.0),
        geo.grid_cells((0, 0), (24, 40)), rot_k=1)
    store = _store(color_row, colour_placement, Fraction(3, 2))

    def colour():
        window = color_region.region_window(store, wid)
        return window, color_region.base_features(
            planes, window, window.scan_points_yx, 6.0, 1.0)

    for run, plant in ((k_read, (calibrate, "placement_points_yx",
                                 _planted_points)),
                       (k_refine, (refine, "placement_segment",
                                   _planted_segment)),
                       (colour, (color_region, "region_window",
                                 _planted_window))):
        with pytest.raises(AssertionError, match="the runs differ"):
            refs.assert_same_runs(refs.sampled(monkeypatch, run),
                                  refs.sampled(monkeypatch, run, (plant,)),
                                  read=refs.pose_bits)


# ------------------------------ the doors on a placement with slices (gap 5)

#: SUITE-AUDIT-2026-11 10.3 gap 5: the doors on planted D and S, at two
#: turns and at a whole scale and the 600 dpi ladder's 3/2.
SLICED_CASES = tuple((rot_k, scale) for rot_k in (0, 1)
                     for scale in (Fraction(1), Fraction(3, 2)))
#: The least a slice must move a door's read somewhere, in cells, so that a
#: door that drops the slice (or reads it in the wrong frame) is seen.
SLICE_GUARD_CELLS = 0.1
#: Planted D and S on the K print's 64-cell window (`_h3_page_map_refs
#: .slices`, k = 3): two lines on each local axis, both signs and d = 2;
#: one joint on each raster axis, px into the window's span at native.
K_STEPS = (((12, 1, 1), (40, 2, -1)), ((20, 1, -1), (47, 1, 1)))
K_JOINTS = (((150.0, 3.0),), ((260.0, -2.5),))


def _cells_apart(points, other, pose) -> float:
    return float(np.abs(np.asarray(points) - np.asarray(other)).max()
                 / page_map.pitch_of(pose.matrix()))


def test_the_colour_window_reads_the_placement_s_slices():
    """`color_region.region_window` on a placement with planted D and S
    (`_h3_page_map_refs.planted`): its pose is `pose_for`'s at the window's
    own frame and level, the geometry to the bit and the terms the slices'
    (never `NO_TERMS`), and its scan points are that pose's to the bit.  The
    guard: the frozen window on the bare affine reads some cell more than
    `SLICE_GUARD_CELLS` away from the planted pose."""
    row = resolve_format_ref(COLOR_ROW)
    for rot_k, scale in SLICED_CASES:
        placement, _frame, pose = refs.planted(rot_k, scale)
        store = _store(row, placement, scale)
        bare = refs.old_region_window(store, placement.window_id)
        assert _cells_apart(bare.scan_points_yx, page_map.to_pixels(
            pose, bare.local_cells_yx), pose) > SLICE_GUARD_CELLS
        window = color_region.region_window(store, placement.window_id)
        assert window.pose.terms is not page_map.NO_TERMS, (rot_k, scale)
        assert window.pose.terms == pose.terms, (rot_k, scale)
        assert refs.pose_bits(window.pose) == refs.pose_bits(pose)
        assert refs.pose_bits(window.scan_points_yx) == refs.pose_bits(
            page_map.to_pixels(pose, window.local_cells_yx))


def test_k_s_segment_reads_the_placement_s_slices():
    """`refine.placement_segment` on a placement with planted D and S, for
    page cells whose corner is neither the page's nor the window's: its pose
    carries the slices' terms, its cells are local to that corner, and it
    puts every cell where the window's own pose puts it, to 1e-9 px.  The
    guard: the frozen segment on the bare affine misses some cell by more
    than `SLICE_GUARD_CELLS`."""
    local = geo.grid_cells((37, 11), (40, 50))
    for rot_k, scale in SLICED_CASES:
        placement, frame, pose = refs.planted(rot_k, scale)
        page = frame.page_cells_of(local)
        corner = page.min(axis=0)
        assert tuple(corner) != tuple(placement.page_origin_yx) and corner.all()
        want = page_map.to_pixels(pose, local.astype(np.float64))
        old_pose, old_local = refs.old_local_segment(placement.native_affine,
                                                     scale, page)
        assert _cells_apart(refs.old_to_pixels(old_pose, old_local.astype(
            np.float64)), want, pose) > SLICE_GUARD_CELLS
        segment, segment_local = refine.placement_segment(placement, scale,
                                                          page)
        assert segment.terms is not page_map.NO_TERMS, (rot_k, scale)
        assert np.array_equal(segment_local, page - corner)
        got = page_map.to_pixels(segment, segment_local.astype(np.float64))
        assert np.abs(got - want).max() <= 1e-9, (rot_k, scale)


class _BaseRead(Exception):
    """Raised by the recording sampler at the refinement's first read."""


def test_k_s_refinement_starts_from_the_placement_s_slices(k_print,
                                                           monkeypatch):
    """`refine.refine_window` on the shifted print's placement carrying
    planted D and S (`K_STEPS`, `K_JOINTS`; two turns, two scales): the pose
    its first read samples, the baseline before any candidate, is
    `pose_for`'s on the placement at the page frame of the evidence's corner,
    the geometry to the bit and the terms the slices' (never `NO_TERMS`), at
    the cells local to that corner.  The read stops there (a sentinel), so
    no candidate is scored.  The guard: the slices move the base pose's read
    of some cell by more than `SLICE_GUARD_CELLS`."""
    placement, evidence, plane, printed = k_print
    cells = np.asarray(evidence.page_cells_yx, np.int64)
    corner = page_map.CellFrame.page_cells(cells.min(axis=0))
    shape = (TILE_CELLS, TILE_CELLS)
    seen = []

    def first_read(_luma, _crop, _backing, pose, local, *_rest, **_options):
        seen.append((pose, np.array(local, copy=True)))
        raise _BaseRead

    monkeypatch.setattr(refine, "sample_at", first_read)
    for rot_k, scale in SLICED_CASES:
        turned = dataclasses.replace(placement, rot_k=rot_k)
        own = page_map.CellFrame.window_cells(rot_k, shape,
                                              turned.page_origin_yx)
        span = page_map.planned_span(page_map.pose_for(turned, own, scale),
                                     ((0, 0), shape))
        print_steps, scan_joints = refs.slices(K_STEPS, K_JOINTS, span=span,
                                               scale=scale)
        sliced = dataclasses.replace(turned, print_steps=print_steps,
                                     scan_joints=scan_joints)
        seen.clear()
        with pytest.raises(_BaseRead):
            _k_refine(sliced, evidence, plane, printed, scale)
        ((pose, local),) = seen
        want = page_map.pose_for(sliced, corner, scale)
        bare = page_map.pose_for(turned, corner, scale)
        assert _cells_apart(page_map.to_pixels(want, local), page_map.to_pixels(
            bare, local), want) > SLICE_GUARD_CELLS
        assert pose.terms is not page_map.NO_TERMS, (rot_k, scale)
        assert pose.terms == want.terms, (rot_k, scale)
        assert refs.pose_bits(pose) == refs.pose_bits(want), (rot_k, scale)
        assert np.array_equal(local, cells - cells.min(axis=0))


# ------------------------------- the analyzer's override arm (its mechanism)
# `calibrate.placement_points_yx` on a placement copy carrying the override
# affine; the analyzer's own arm is not imported here.

def test_the_override_arm_reads_the_placement_s_terms():
    """The override affine through `pose_for` on a placement copy that
    carries it: with no slice, today's points to the bit (the affine-alone
    door); with the placement's slices, the override's points moved by its
    terms exactly as the placement's own read moves."""
    cells = geo.grid_cells((300, 200), refs.SHAPE)[::37].astype(
        np.float64)
    for rot_k in TURNS:
        for with_scan in (True, False):
            placement, _frame, _pose = refs.planted(
                rot_k, Fraction(1), with_scan=with_scan)
            override = tuple(np.asarray(page_map.level_affine(
                placement.native_affine, Fraction(1))).ravel()
                + np.asarray((1e-3, -2e-3, 0.7, 2e-3, 1e-3, -0.4)))
            bare = dataclasses.replace(placement, print_steps=(),
                                       scan_joints=())
            alone = calibrate.scan_points_yx(override, 1, cells)
            got_bare = calibrate.placement_points_yx(
                dataclasses.replace(bare, native_affine=override), 1, cells)
            assert refs.bits(got_bare) == refs.bits(alone)
            got = calibrate.placement_points_yx(
                dataclasses.replace(placement, native_affine=override), 1,
                cells)
            assert np.abs(got - alone).max() > 0.5
            if with_scan:
                continue
            # D alone moves the points by the same cells under either
            # affine (S's joints sit at fixed px, so the 0.7 px move puts
            # a point near one on its other side; left out here)
            own = calibrate.placement_points_yx(placement, 1, cells)
            own_alone = calibrate.scan_points_yx(placement.native_affine, 1,
                                                 cells)
            assert np.abs((got - alone) - (own - own_alone)).max() < 0.05
