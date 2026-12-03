"""One pitch of a 2 x 2 (MAPPING-PLAN section 2.3 item 13).

The pitch of a 2 x 2 that takes cells to pixels is the mean of the
lengths of its two columns, and `page_map.pitch_of` is the only place
that says so.  A pose's pitch (`Pose.pitch_px`, level px per cell) is that
function of the pose's 2 x 2 and is not stored.  A placement's pitch
(`Placement.pitch_px`, native px per cell) is stored, because the
snapshot, the analyzer, the events and the instruments read it, and it
is written only as `page_map.native_pitch_px` of the native affine: at
birth (`place_pass.run_window_pass`, held on the rendered K page in
test_h3_aperture_centre's placement-truth test since 2026-11-24) and at
every revision (`refine.revised_placement`, which the store's fold of
either refinement's outcome calls), held here.  Before this, a
revision kept the pitch the placement was born with: the negative
control below plants a revised affine with a visibly different pitch
and holds the store to the new one.
"""

from __future__ import annotations

import dataclasses
from fractions import Fraction

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.format.identity import (build_site_geometry,
                                           resolve_format_ref)
from holo.receiver.lib import page_map
from holo.receiver.plugins import calibrate, color_refine, color_region, refine
from holo.receiver.tests import _h3_facts
from holo.receiver.tests import _h3_field_support as fx
# Since 2026-11-24 this module imports no test module (the whole-lane
# review): the store builders are `_h3_field_support`'s, the shifted K
# print `_h3_page_map_refs`'.
from holo.receiver.tests._h3_page_map_refs import (
    K_FIT_PAPER, K_FIT_SHIFT_CELLS, K_FOSSIL, K_RAW_PLANE_WIDTH_PX,
    k_shifted_print)

TURNS = (0, 1, 2, 3)
#: A native affine with a turn, unequal column lengths and a shear.
SHEARED_AFFINE = (6.02, 0.31, 40.25, -0.27, 5.97, 33.5)
SCALES = (Fraction(1), Fraction(3, 2), Fraction(2), Fraction(3))
WINDOW_SHAPE_CELLS = (23, 31)
PAGE_ORIGIN_CELLS_YX = (64, 128)
#: The planted revision: the standing affine with a shear and a scale of
#: a few per cent, far past last bits.
PLANTED_SHEAR = np.asarray(((1.04, 0.05), (0.0, 1.02)), np.float64)


def test_the_pitch_of_a_2x2_is_the_mean_of_its_column_lengths():
    """Columns (3, 4) and (5, 12): lengths 5 and 13, pitch 9, exactly;
    the rows' lengths (5.83 and 12.65) would not give it."""
    assert page_map.pitch_of(np.asarray(((3.0, 5.0), (4.0, 12.0)))) == 9.0
    assert page_map.native_pitch_px((3.0, 5.0, 17.0, 4.0, 12.0, -2.0)) == 9.0


def test_a_pose_stores_no_pitch():
    names = {field.name for field in dataclasses.fields(page_map.Pose)}
    assert "pitch_px" not in names


@pytest.mark.parametrize("scale", SCALES, ids=str)
@pytest.mark.parametrize("rot_k", TURNS)
def test_a_pose_s_pitch_is_the_pitch_of_its_2x2(rot_k, scale):
    """From the native affine at a level, and moved by a refinement's
    candidate: the pose's pitch is `pitch_of` its 2 x 2 to the bit."""
    frame = page_map.CellFrame.window_cells(rot_k, WINDOW_SHAPE_CELLS,
                                            PAGE_ORIGIN_CELLS_YX)
    pose = page_map.from_native(SHEARED_AFFINE, scale, frame)
    moved = pose.moved(0.137, 0.25, -0.375)
    for one in (pose, moved):
        assert one.pitch_px == page_map.pitch_of(one.matrix())
    assert pose.pitch_px == pytest.approx(
        page_map.native_pitch_px(SHEARED_AFFINE) / float(scale), rel=1e-14)


#: A turn the K search reaches (a coarse step of 0.15 degrees and its
#: fine steps around it) at which the revised affine of the shifted
#: print has a pitch one ulp below the born one, so a store that kept
#: the birth pitch fails the test below.
K_TURN_DEG = 0.3


def test_a_k_refinement_revises_the_pitch_with_the_affine(monkeypatch):
    """A real K refinement (`test_h3_plugins_calibrate_refine`'s shifted
    print, `_h3_page_map_refs.k_shifted_print`, on the K fossil's row,
    site geometry and lookup; a two-entry grid whose second entry carries
    a turn), folded
    through the store as a `RefineOutcome`: the standing placement holds
    the pitch of its revised affine, which differs from the born pitch
    in the last bit."""
    monkeypatch.setattr(
        refine, "candidate_grid",
        lambda: ((0.0, 0.0, 0.0), (K_TURN_DEG, K_FIT_SHIFT_CELLS, 0.0)))
    monkeypatch.setattr(refine, "fine_grid", lambda best: ())
    k_row = resolve_format_ref(K_FOSSIL)
    k_geometry = build_site_geometry(k_row)
    lookup = calibrate.build_site_lookup(k_geometry)
    placement, evidence, plane, printed = k_shifted_print(
        k_row, k_geometry, lookup, K_FIT_SHIFT_CELLS)
    placement = dataclasses.replace(
        placement,
        pitch_px=page_map.native_pitch_px(placement.native_affine))
    revision = refine.refine_window(placement, evidence, plane, (0, 0),
                                    K_FIT_PAPER, Fraction(1), printed,
                                    aperture_px=K_RAW_PLANE_WIDTH_PX)
    assert revision.adopted is True
    assert revision.dtheta_deg == K_TURN_DEG
    revised_pitch = page_map.native_pitch_px(revision.affine)
    assert revised_pitch != placement.pitch_px
    store = fx.field_engine(K_FOSSIL)
    store._levels[(placement.capture_id, placement.level_index)] = (
        _h3_facts.capture().levels[0])
    store._fold(placement)
    store._fold(refine.RefineOutcome(placement.window_id, revision))
    standing = store.placement(placement.window_id)
    assert standing.native_affine == revision.affine
    assert standing.route == data.ROUTE_REFINE
    assert standing.pitch_px == revised_pitch, (
        f"stored {standing.pitch_px!r}, born {placement.pitch_px!r}, the "
        f"revised affine's {revised_pitch!r}")


def _colour_store() -> object:
    """`_h3_field_support`'s placed colour window, whose render carries
    a field the standing pose does not: the colour refinement adopts."""
    return fx.placed_store(fx.tile_certificates(0, 0))


def _fold_revision(store: object, affine: tuple[float, ...]) -> None:
    store._fold(refine.RefineOutcome(fx.WID, refine.Revision(
        True, refine.OUTCOME_ADOPTED, affine)))


def test_a_colour_refinement_revises_the_pitch_with_the_affine():
    """A real colour refinement, its job as the row prepares it, folded
    through the store: the standing placement holds the pitch of the
    revised affine."""
    store = _colour_store()
    born = store.placement(fx.WID)
    assert born.pitch_px == page_map.native_pitch_px(born.native_affine)
    job = color_refine.prepare_color_refine(
        store, fx.WID,
        color_refine._color_refine_stage(store, fx.WID))
    assert job is not None
    outcome = job().facts[0]
    assert outcome.revision.adopted is True
    store._fold(outcome)
    standing = store.placement(fx.WID)
    assert standing.native_affine == outcome.revision.affine
    assert standing.route == data.ROUTE_REFINE
    assert standing.pitch_px == page_map.native_pitch_px(
        standing.native_affine)


#: One turn: the writer stores `native_pitch_px` of whatever affine it
#: gets, so further turns differ only in value (test diet of
#: 2026-11-24, SUITE-AUDIT-2026-11 R2 F15).
@pytest.mark.parametrize("dtheta_deg", (0.137,))
def test_a_colour_revision_turned_by_its_own_affine_writer_keeps_one_pitch(
        dtheta_deg):
    """The colour refinement's own affine writer on a turned candidate,
    which moves a pitch by last bits at most: the store still holds the
    pitch of exactly the affine it stands at."""
    store = _colour_store()
    placement = store.placement(fx.WID)
    window = color_region.region_window(store, fx.WID)
    affine = color_refine.revised_native_affine(
        window.pose.moved(dtheta_deg, 0.0625, -0.125), 0,
        window.shape_yx_cells, placement.page_origin_yx, Fraction(1))
    _fold_revision(store, affine)
    standing = store.placement(fx.WID)
    assert standing.native_affine == affine
    assert standing.pitch_px == page_map.native_pitch_px(affine)


def test_a_planted_revision_with_another_pitch_is_stored_with_it():
    """Negative control: a revised affine with a shear and a scale of a
    few per cent.  The store's fold must hold the new pitch; the tree
    before this fix kept the pitch the placement was born with."""
    store = _colour_store()
    born = store.placement(fx.WID)
    matrix = np.asarray(born.native_affine, np.float64).reshape(2, 3)
    matrix[:, :2] = matrix[:, :2] @ PLANTED_SHEAR
    planted = tuple(float(term) for term in matrix.ravel())
    _fold_revision(store, planted)
    standing = store.placement(fx.WID)
    assert standing.native_affine == planted
    assert abs(page_map.native_pitch_px(planted) - born.pitch_px) > 0.05
    assert standing.pitch_px == page_map.native_pitch_px(planted), (
        f"stored {standing.pitch_px!r}, born {born.pitch_px!r}, the "
        f"revised affine's {page_map.native_pitch_px(planted)!r}")
