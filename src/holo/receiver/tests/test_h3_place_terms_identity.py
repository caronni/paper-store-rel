"""With no payload, placement is the receiver's before phase 1 to the bit.

The functions phase 1 changed and that are not 8efe4c74's text again are
frozen below from 8efe4c74 (BASE, `git show 8efe4c74:PATH`):
`pose.window_pixels`, `pose.fit_window_pose`, `place_pass._window_crop`
and `place_pass.run_window_pass`.  What they call and is BASE's text again
(`pose._fit_phase`, `pose.lattice_reciprocal`,
`place.predict_from_page_affine`, `place.pass_budget_hypotheses`,
`words.stage_a`) is called live, as are the sampling, the refinement and
the audit, whose arithmetic with no terms is held to the bit in
`test_h3_page_map_terms` (`to_pixels`) and `test_h3_page_map_moves` (the
candidate scan).  The window's pixels, its fit, its sampling and its
refinements, and every array the samplers are handed (recorded at
`scipy.ndimage.map_coordinates` by `_h3_page_map_refs.sampled`, the raster
by its bytes since the two runs build their pixels apart), are compared by
raw bytes with what the tree gives a window that reads no profile: on the
planted lattice, whose old side freezes the candidate scan as well
(`_h3_page_map_refs.OLD_SCAN`; until 2026-11-27 `test_h3_page_map_moves`
ran the same pipeline with the scan alone frozen), and the seeded small
window of `test_h3_plugins_pose` (as `_h3_place_stimuli` copies them), and
the window pass on `test_h3_place_exact_scale`'s K page by its words
(whose placement carries the one spelling of empty slices, `()`), by the
chain from an anchor holding the page's true map, by the cold correlation,
and refused (its page outside the domain).  The method is
`test_h3_page_map_moves`'.
"""

from __future__ import annotations

import dataclasses
import math

import numpy as np
import pytest
from scipy import ndimage

from holo.receiver.format.identity import resolve_format_ref
from holo.receiver.lib import aperture, page_map
from holo.receiver import data
from holo.receiver.plugins import place, place_pass, pose, words
from holo.receiver.plugins import place_pass as pp
from holo.receiver.tests import _h3_page_map_refs as refs
from holo.receiver.tests import _h3_place_stimuli as stimuli

# PIN LEDGER -- no measured (`assert_measured`) pins: every assertion is a
# comparison with the frozen old code.

TINY_ROW = resolve_format_ref(stimuli.K_ROW_REF)


# Frozen from 8efe4c74 (plugins/pose.py 295-317 and 499-565,
# plugins/place_pass.py 118-145 and 253-434, docstrings and comments
# dropped): the module prefixes are added, a `Pose` names its terms
# (`page_map.NO_TERMS`, the field has no default), and each frozen function
# calls its frozen neighbours.

def _base_window_pixels(luma, support, origin_yx, shape_yx_cells,
                        pitch_prior, backing, row):
    mask = np.asarray(support, bool)
    if not mask.any():
        return None
    filled = np.where(mask, luma, np.float32(backing)).astype(
        np.float32, copy=False)
    width = aperture.width_px(pitch_prior)
    filtered = np.asarray(
        ndimage.uniform_filter(filled, size=width, mode="nearest"))
    return pose.WindowPixels(
        (int(origin_yx[0]), int(origin_yx[1])),
        (int(shape_yx_cells[0]), int(shape_yx_cells[1])),
        filled, filtered, mask.astype(np.float32), float(backing),
        float(pitch_prior), width, row)


def _base_fit_window_pose(pixels, lattice_seed=None):
    wy, wx = pixels.origin_yx
    cells_y, cells_x = pixels.shape_yx_cells
    prior = pixels.pitch_prior
    py1 = min(pixels.filled.shape[0], wy + int(round(cells_y * prior)))
    px1 = min(pixels.filled.shape[1], wx + int(round(cells_x * prior)))
    image = pixels.filled[wy:py1, wx:px1]
    if min(image.shape, default=0) < 4 * prior:
        return pose.WindowFit(None, lattice_seed)
    cap = pose.SPECTRAL_PX
    cy = (image.shape[0] - min(image.shape[0], cap)) // 2
    cx = (image.shape[1] - min(image.shape[1], cap)) // 2
    spectral = image[cy:cy + cap, cx:cx + cap]
    seed_rows = (None if lattice_seed is None
                 else np.asarray(lattice_seed, np.float64).reshape(2, 2))

    def gated(frequencies):
        if frequencies is None:
            return None
        jacobian = pose.jacobian_from_reciprocal(frequencies)
        pitch_y, pitch_x, angle, orthogonal = pose.pose_metrics(jacobian)
        if (abs(pitch_y / prior - 1.0) > pose.PITCH_TOLERANCE
                or abs(pitch_x / prior - 1.0) > pose.PITCH_TOLERANCE
                or abs(orthogonal) > pose.SHEAR_TOLERANCE_DEG
                or float(np.linalg.det(jacobian)) <= 0.0):
            return None
        return frequencies, jacobian, pitch_y, pitch_x, angle, orthogonal

    fitted = None
    conditioned = True
    if min(spectral.shape) >= pose.MIN_SPECTRAL_PERIODS * prior:
        fitted = gated(pose.lattice_reciprocal(spectral, prior))
        conditioned = False
        if fitted is None:
            retry_prior = (
                seed_rows if seed_rows is not None
                else np.array(
                    [[1.0 / prior, 0.0], [0.0, 1.0 / prior]], np.float64))
            conditioned = seed_rows is not None
            fitted = gated(pose.lattice_reciprocal(
                spectral, prior, prior_f=retry_prior))
    else:
        fitted = gated(seed_rows)
    if fitted is None:
        return pose.WindowFit(None, lattice_seed)
    frequencies, jacobian, pitch_y, pitch_x, angle, orthogonal = fitted
    measured = (None if conditioned
                else np.asarray(frequencies, np.float64).copy())
    seed = (lattice_seed if lattice_seed is not None
            else np.asarray(frequencies, np.float64).copy())
    phase = pose._fit_phase(pixels, jacobian)
    if phase is None:
        return pose.WindowFit(None, seed, measured)
    phase_yx, contrast = phase
    origin = (np.array([wy, wx], np.float64)
              + jacobian @ np.asarray(phase_yx))
    fitted_pose = page_map.Pose(
        (float(origin[0]), float(origin[1])),
        ((float(jacobian[0, 0]), float(jacobian[0, 1])),
         (float(jacobian[1, 0]), float(jacobian[1, 1]))),
        phase_yx,
        angle, terms=page_map.NO_TERMS)
    return pose.WindowFit(
        pose.PoseSegment(fitted_pose, (cells_y, cells_x), 0, contrast,
                         (pitch_y, pitch_x), orthogonal),
        seed, measured)


def _base_window_crop(job):
    frame = job.frame
    cy0, cx0, cy1, cx1 = job.window.extent_cells
    cells = (cy1 - cy0, cx1 - cx0)
    pitch = frame.pitch_level_px
    wy = frame.origin_level_yx[0] + int(round(cy0 * pitch))
    wx = frame.origin_level_yx[1] + int(round(cx0 * pitch))
    halo = int(math.ceil(pose.HALO_CELLS * pitch))
    py1 = wy + int(round(cells[0] * pitch))
    px1 = wx + int(round(cells[1] * pitch))
    plane_shape = job.planes[0].shape
    y0 = max(0, wy - halo)
    y1 = min(int(plane_shape[0]), py1 + halo)
    x0 = max(0, wx - halo)
    x1 = min(int(plane_shape[1]), px1 + halo)
    if y1 <= y0 or x1 <= x0:
        return None
    planes = (job.planes[:1] if job.row.family in words.ADDRESSING_ON_R
              else job.planes)
    luma = pp._crop_luma(planes, y0, y1, x0, x1)
    support = pp.support_pixels(frame, y0, y1, x0, x1)
    pixels = _base_window_pixels(
        luma, support, (wy - y0, wx - x0), cells, pitch, frame.backing,
        job.row)
    if pixels is None:
        return None
    return pixels, (y0, x0)


def _base_run_window_pass(job):
    frame = job.frame
    extent = job.window.extent_cells
    seeds = job.seeds
    will_word = (not seeds) and job.stage is not None
    if not seeds and not will_word and not job.cold_pages:
        if job.cold_flavour is not None:
            return pp._settled(job, f"cold_refused_{job.cold_flavour}",
                               wide_spent=job.wide,
                               cold_spent=job.cold_flavour)
        return pp._settled(job, "nothing_to_try", wide_spent=job.wide)
    budget_hypotheses = pp.pass_budget_hypotheses(job.tried_count,
                                                  len(seeds))
    floor = pp.min_support_for(budget_hypotheses)
    crop = _base_window_crop(job)
    if crop is None:
        return pp._settled(job, "insufficient_support")
    pixels, crop_origin = crop
    seed_rows = (None if job.lattice_seed is None
                 else np.asarray(job.lattice_seed,
                                 np.float64).reshape(2, 2))
    fit = _base_fit_window_pose(pixels, seed_rows)
    seed_fact = pp._seed_fact(job, fit)
    if fit.segment is None:
        return pp._settled(job, "pose_refused", seed_fact=seed_fact)
    sample = pose.sample_segment(pixels, fit.segment)
    if (sample is None
            or int(sample.mask.sum()) < pp.E022_SUPPORT_FLOOR_SITES):
        return pp._settled(job, "insufficient_support", seed_fact=seed_fact)
    core = pose.address_core(sample.mask)
    memo = pose.ScoreMemo(job.reference)
    tried_now = ()
    stage_spent = None
    cold_spent = None
    address = None
    route = None
    word_candidate = None
    mismatch = 0.0
    hypotheses = budget_hypotheses
    audit_floor = floor
    if seeds:
        tried_now = tuple(seed.candidate_id for seed in seeds)
        for seed in seeds:
            rot_k, predicted = pp.predict_from_page_affine(
                seed.affine, sample.segment.pose.matrix(),
                pp._level_origin_yx(crop_origin,
                                    sample.segment.pose.origin_yx,
                                    pixels.aperture_px),
                pixels.shape_yx_cells, frame.scale)
            outcome = pp.local_search(
                memo, sample.evidence, sample.bits, core, seed.page,
                rot_k, predicted, floor, budget_hypotheses)
            if outcome.accepted and outcome.best is not None:
                address = (seed.page, rot_k, outcome.best.origin_yx)
                route = pp.ROUTE_CHAIN
                mismatch = outcome.best.search_mismatch
                break
    if address is None and will_word and job.stage is not None:
        result = words.stage_a(sample.bits, core, job.row, job.stage)
        stage_spent = job.stage
        hypotheses = result.hypotheses
        if result.reason != "attempt_budget_exceeded":
            admitted = pp.word_address(
                memo, sample.evidence, sample.bits, core,
                result.candidates, job.page_domain, floor)
            if admitted is not None:
                word_candidate, mismatch = admitted
                address = (word_candidate.page, word_candidate.rot_k,
                           word_candidate.page_origin_yx)
                route = pp.ROUTE_WORD
    if address is None and job.cold_pages:
        tried_now = tried_now + tuple(
            pp.cold_tried_id(page, job.cold_flavour or "")
            for page in job.cold_pages)
        cold_spent = job.cold_flavour
        declared = pp.cold.hypothesis_count(
            (pp.WINDOW_CELLS, pp.WINDOW_CELLS), job.row.cells_yx,
            job.cold_h_pages)
        cold_floor = pp.min_support_for(declared)
        outcome = pp.cold.correlate_patch(
            sample.evidence, sample.bits, core, job.reference,
            job.cold_pages, declared, cold_floor, memo,
            pp.GATE_SEARCH_TRUE, pp.GATE_VALIDATION_TRUE,
            pp.GATE_RIVAL_DECOY, pp.GATE_MINIMUM_GAP,
            pp.NEIGHBOR_RADIUS_CELLS)
        hypotheses = outcome.hypotheses
        if outcome.accepted and outcome.best is not None:
            address = (outcome.best.page, outcome.best.rot_k,
                       outcome.best.origin_yx)
            route = pp.ROUTE_COLD
            mismatch = outcome.best.search_mismatch
            audit_floor = cold_floor
    if address is None:
        if cold_spent is not None:
            reason = f"cold_refused_{cold_spent}"
        elif seeds:
            reason = "wide_refused" if job.wide else "consult_refused"
        else:
            reason = f"no_word_candidate_{stage_spent}"
        return pp._settled(job, reason, seed_fact=seed_fact,
                           tried_now=tried_now, stage_spent=stage_spent,
                           wide_spent=job.wide, cold_spent=cold_spent,
                           hypotheses=hypotheses)
    page, rot_k, origin_yx = address
    refined = pose.refine_patch_pose(
        pixels, sample, job.reference, page, origin_yx, rot_k)
    if (refined is not None
            and int(refined.sample.mask.sum())
            >= pp.E022_SUPPORT_FLOOR_SITES):
        sample = refined.sample
        core = pose.address_core(refined.sample.mask)
    audited, refused, _kept, _residual = pose.audit_segment(
        sample, core, job.reference, page, origin_yx, rot_k, audit_floor)
    if refused:
        return pp._settled(job, "straddle_audit_refused",
                           seed_fact=seed_fact, tried_now=tried_now,
                           stage_spent=stage_spent, wide_spent=job.wide,
                           cold_spent=cold_spent, hypotheses=hypotheses)
    final_pose = sample.segment.pose
    native = pp.to_native(
        dataclasses.replace(final_pose, origin_yx=pp._level_origin_yx(
            crop_origin, final_pose.origin_yx, pixels.aperture_px)),
        frame.scale,
        pp.CellFrame.window_cells(rot_k, pixels.shape_yx_cells, origin_yx))
    pitch_native = pp.native_pitch_px(native)
    local_cells = pp.local_cells_of(audited)
    placement = data.Placement(
        window_id=job.window.window_id,
        capture_id=frame.capture_id,
        level_index=frame.level_index,
        region_index=frame.region_index,
        patch_ordinal=job.patch_ordinal,
        page=int(page),
        rot_k=int(rot_k),
        page_origin_yx=(int(origin_yx[0]), int(origin_yx[1])),
        native_affine=native,
        pitch_px=pitch_native,
        route=str(route),
        local_cells_yx=local_cells,
        quality=float(mismatch))
    local_shape = (int(np.asarray(audited).shape[0]),
                   int(np.asarray(audited).shape[1]))
    event = data.PoseCommitted(
        capture=frame.capture_id,
        level_index=frame.level_index,
        region_index=frame.region_index,
        extent_cells=extent,
        page=int(page),
        route=str(route),
        mismatch=float(mismatch),
        accepted=True,
        page_origin_yx=(int(origin_yx[0]), int(origin_yx[1])),
        rot_k=int(rot_k),
        pitch_px=pitch_native,
        native_affine=native,
        shape_yx=local_shape)
    pass_events = [event]
    try:
        if route == pp.ROUTE_WORD and word_candidate is not None:
            pass_events.append(data.WordOutcome(
                page=int(word_candidate.page),
                ty=int(word_candidate.tile_yx[0]),
                tx=int(word_candidate.tile_yx[1]),
                errors=int(word_candidate.errors),
                sites=int(word_candidate.visible)))
        coverage = pp._address_coverage(placement, local_shape, job.row)
        if coverage is not None:
            pass_events.append(coverage)
    except Exception:
        pass
    return pp.WindowPassResult(
        "accepted", route, placement, seed_fact, tried_now, stage_spent,
        job.wide, cold_spent, hypotheses, tuple(pass_events))


def _downstream(pixels, fit, field, jacobian):
    sample = pose.sample_segment(pixels, fit.segment)
    origin = refs.first_cell(fit.segment.pose.origin_yx, jacobian,
                             stimuli.LATTICE_ORIGIN_YX)
    refined = tuple(pose.refine_patch_pose(pixels, sample, field, 0, origin,
                                           rot_k) for rot_k in (0, 1, 2, 3))
    knocked = pose.sample_segment(pixels, dataclasses.replace(
        fit.segment, pose=fit.segment.pose.moved(*refs.KNOCKED_OFF)))
    pulled = pose.refine_patch_pose(pixels, knocked, field, 0, origin, 0)
    return pixels, fit, sample, refined, knocked, pulled


@pytest.fixture(scope="module")
def planted():
    """`test_h3_plugins_pose`'s planted lattice, inked with the reference
    page's bits where it has sites, so the refinement has sites to read, as
    the luma and support it is built from
    (`_h3_place_stimuli.planted_lattice`)."""
    return stimuli.planted_lattice()


def _fitted(*args, seed=None):
    """The tree's fit of a window that reads no profile: its pixels at the
    declared pitch, then the fit, as `place_pass._window_crop` and
    `run_window_pass` build them."""
    pixels = pose.window_pixels(*args)
    return pixels, pose.fit_window_pose(pixels, seed)


def test_no_profile_fits_and_refines_the_planted_window_as_before(
        planted, monkeypatch):
    """Pixels, fit, sample and refine at all four turns, and refine a
    knocked-off pose at the true turn, every sampler call and every result
    compared with the tree before phase 1, whose window pixels, fit and
    batched candidate scan are frozen (the scan as it stood before its move
    into the mapping, 7353bf87); the knocked-off pose's refinement
    adopts."""
    luma, support, jacobian, field = planted
    args = (luma, support, stimuli.WINDOW_ORIGIN_YX, stimuli.WINDOW_CELLS_YX,
            stimuli.LATTICE_PITCH_PX, 231.0, TINY_ROW)

    def old():
        pixels = _base_window_pixels(*args)
        return _downstream(pixels, _base_fit_window_pose(pixels), field,
                           jacobian)

    def new():
        return _downstream(*_fitted(*args), field, jacobian)

    calls, result = refs.assert_same_runs(
        refs.sampled(monkeypatch, old, refs.OLD_SCAN),
        refs.sampled(monkeypatch, new))
    calls = len(calls)
    assert calls > 128 and result[-1] is not None
    print(f"the planted window, no profile: {calls} sampler calls equal by "
          f"raw bytes, the pixels, the fit and the refinements too")


def test_no_profile_fits_a_seeded_small_window_as_before(planted,
                                                         monkeypatch):
    luma, support, jacobian, _field = planted
    args = (luma, support, stimuli.WINDOW_ORIGIN_YX, (10, 10),
            stimuli.LATTICE_PITCH_PX, 231.0, TINY_ROW)
    seed = np.linalg.inv(jacobian * 1.004)

    def old():
        pixels = _base_window_pixels(*args)
        return pixels, _base_fit_window_pose(pixels, seed)

    calls, _result = refs.assert_same_runs(
        refs.sampled(monkeypatch, old),
        refs.sampled(monkeypatch, lambda: _fitted(*args, seed=seed)))
    assert len(calls) == 128


def _exact(value):
    """`_h3_page_map_refs.bits`, and bytes (an `AddressCoverage` row's mask) by value."""
    if isinstance(value, bytes):
        return ("bytes", value)
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return (type(value).__name__,
                tuple((field.name, _exact(getattr(value, field.name)))
                      for field in dataclasses.fields(value)))
    if isinstance(value, (tuple, list)):
        return (type(value).__name__, tuple(_exact(item) for item in value))
    return refs.bits(value)


#: The K page's window by each route the pass has, and refused.
PASS_ROUTES = ("word", "chain", "cold", "refused")


@pytest.mark.parametrize("route", PASS_ROUTES)
def test_no_profile_runs_the_window_pass_as_before(route, monkeypatch):
    native, truth, field = stimuli.k_page()
    job = stimuli.k_job(native, field)
    assert job.steps is None
    job = {"word": job,
           "chain": dataclasses.replace(
               job, stage=None,
               seeds=(place.Seed("anchor", 0, 1.0, truth),)),
           "cold": dataclasses.replace(job, stage=None, cold_pages=(0,),
                                       cold_flavour="live", cold_h_pages=1),
           "refused": dataclasses.replace(job, page_domain=(1,))}[route]
    calls, result = refs.assert_same_runs(
        refs.sampled(monkeypatch, lambda: _base_run_window_pass(job)),
        refs.sampled(monkeypatch, lambda: place_pass.run_window_pass(job)),
        read=_exact)
    assert len(calls) > 128
    if route == "refused":
        assert result.outcome == "no_word_candidate_word_centre"
    else:
        assert result.outcome == "accepted"
        assert result.route == {"word": place.ROUTE_WORD,
                                "chain": place.ROUTE_CHAIN,
                                "cold": place.ROUTE_COLD}[route]
        assert isinstance(result.placement, data.Placement)
    if route == "word":
        # the one spelling of empty slices, the field's default, which
        # the frozen run takes
        assert result.placement.print_steps == () == result.placement.scan_joints
    print(f"{route}: {len(calls)} sampler calls equal by raw bytes, the "
          f"result too ({result.outcome}, {result.hypotheses} hypotheses)")
