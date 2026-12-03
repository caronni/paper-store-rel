"""STEP-TERMS-PLAN F3 (section 6, items 2 to 4; the tilted fixtures of section 8 as the bar):
the terms at window level on the stepped excerpts, each term handed in and taken away.

SLOW LANE (`skip_unless_slow_lane`).  Five fixtures of `_h3_sims_steps`, each read on its
EXCERPT (THE EXCERPTS: the base's page cut to its top-left tiles before the terms are laid,
`_h3_steps_support.steps_group(base, root, excerpt=True)`, from the render cache): steps-k-reg31
(D alone, regular, k = 3), steps-k-irr-d2 (D alone on the rows, irregular, every third line two
dots), steps-k-joints (S alone, lossy and doubling joints on both scan axes), steps-k-reg31-tilt
(D alone on a sheet tilted 4.5 mrad) and steps-color-ds-rot1-tilt (D and S on the colour base,
turned a quarter and tilted).  One survey region over the printed page (`REGION_MARGIN_PX`
inside the excerpt's edge) and its window plan at the native level give each excerpt four
windows of 200 cells, its 2 x 2 plan.  Each window goes through the production window pass
(`place_pass.run_window_pass`, the job as `place_sched.ring_pass_job` builds it, word stage, no
seed) four ways, the arms, the payload made by `place_sched.steps_payload` from a store holding
the fixture's PLANTED TRUTH as the capture's profile (its version-2 list as the fact,
`_h3_page_map_refs.list_steps`: native px by centre, region 0, the frames the payload expects,
and the region's cell size by the format's formula on the render's own cell where lines stand):
with both terms ("full"), with the list's lines alone ("D only"), with its joints alone ("S
only"), and with neither ("none", no profile: today's job).  Placement is judged alone (the
owner's answer of 2026-11-24, docs/reviews/step-terms-tests-2026-11-24/PLAN.md section 8): every
placed cell's centre, read through the reader's door (`page_map.pose_for` on the placement), is
held to the planted one, the fixture's clean device lattice (the list's
`page_affine_cells_to_px`, turned and tilted) moved by its own dot counts
(`_h3_page_map_refs.stepped_centres`) and then through its joints (the list's own rule,
`_h3_sims_steps_lists._through`); a cell whose centre a joint's band holds, within
`BAND_MARGIN_PX`, is set aside (a lossy band no scan px shows, a doubled one the scan shows
twice), and so is a cell off the excerpt's page.

The laws, per window (an arm's terms that its fixture carries are its EFFECTIVE terms):
* THE TERMS PLACE.  The arm whose effective terms are all the fixture carries places every
  window, its placement carries the slices of those terms (the print slice with k), its
  centres less their best affine over the window are within `TERMS_TOL_CELLS` (what is left of
  a term the mapping got wrong is a staircase, never affine), and every centre is within the
  fixture's bar: F3 (b)'s `CENTRE_TOL_CELLS` where lines stand, which give the pose its pitch
  (`page_steps.at_line_pitch`); on S alone, where no line corrects the fit's own pitch, the
  windows' affine is off by more, pinned (`S_ALONE_CENTRE_TOL_CELLS`, the ledger below).
* A TERM TAKEN AWAY MISSES.  An arm without a term its fixture carries either places nothing
  or misses by the step: its centres less their best affine reach `MISS_STEP_FRACTION` of the
  smallest step it dropped (one dot, 1/k cell; a joint, its px over the cell's), the staircase
  about its best line; and its placement carries no slice of the dropped term.

The pass runs once per effective set, a memo the build holds sound: an arm whose effective set
has run hands the pass the payloads of the arm that ran it, bit for bit (pickled), or `_arms`
fails (SUITE-AUDIT-2026-11 section 10.6, item 7, 2026-11-24: an id of its own until then, whose
"same payload" half `_kept` makes true by construction).  That a profile which changes
nothing for a window hands None, and what a payload holds, is `test_h3_place_terms`'
`TestUnits.test_the_payload_reads_its_region_and_is_none_where_the_file_changes_nothing`, fast.

The window pass on the K group's whole stepped pages (`test_h3_place_terms`' slow class until
2026-11-24) and the whole-page decodes with and without the payload that this module held until
then are replaced by these arms; the one stepped decode end to end is
`test_h3_e2e_sims.test_a_stepped_k_page_decodes_from_its_truth_file`.
"""

from __future__ import annotations

import pickle
import time
from types import SimpleNamespace

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.format.identity import resolve_format_ref
from holo.receiver.lib import page_map
from holo.receiver.plugins import intake, place, place_pass, place_sched, words
from holo.receiver.tests import _h3_page_map_refs as refs
from holo.receiver.tests import _h3_sims_steps as sims_steps
from holo.receiver.tests import _h3_steps_support as support
from holo.receiver.tests import _h3_support
from holo.receiver.tests._h3_place_stimuli import (BAND_MARGIN_PX, CENTRE_TOL_CELLS,
                                                   TERMS_TOL_CELLS)

# PIN LEDGER -- the measured (`assert_measured`) pins of this module:
# 2026-11-24 (the suite plan's step 7, at 69491f6f): `TestKJoints`' worst centre of the full
# arm over its four windows, cells to two places, 0.06 (measured 0.0597, 0.0616, 0.0281 and
# 0.0346; less their best affine at most 3e-5): on S alone the pose's pitch is the fit's own,
# no line in the window to take it from.  Every other assertion is a planted truth, a stated
# bound or an identity.

D, S = "D", "S"
#: The arms, by the terms each hands the pass from the fixture's planted list.
ARMS = {"full": frozenset({D, S}), "D only": frozenset({D}), "S only": frozenset({S}),
        "none": frozenset()}
#: The survey region's corner inside the excerpt's edge, native px: inside the printed page on
#: every base (K's border is 192 px, the colour base's 120).
REGION_MARGIN_PX = 180
#: A term taken away leaves a staircase of its step on the centres; about its best line the
#: staircase spans half the step either way.  Measured 2026-11-24: 0.69 to 1.8 of the
#: smallest dropped step (0.231 cell on steps-k-reg31 and its tilt without D, 0.462 on
#: steps-k-irr-d2's two-dot lines, 0.250 on steps-k-joints without S, 0.268 to 0.605 on the
#: colour fixture's three arms).
MISS_STEP_FRACTION = 0.5
#: The full arm's bar where the window holds no line (S alone): twice F3 (b)'s, the worst of
#: the four windows pinned beside it (the ledger).
S_ALONE_CENTRE_TOL_CELLS = 2 * CENTRE_TOL_CELLS


def _kept(truth: dict, terms: frozenset) -> dict:
    """The planted list with the terms not in `terms` taken out: D its lines, S its joints."""
    out = dict(truth)
    if D not in terms:
        out["rows"] = dict(truth["rows"], lines=[])
        out["cols"] = dict(truth["cols"], lines=[])
    if S not in terms:
        out["joints"] = dict(truth["joints"], lines=[])
        out["row_joints"] = dict(truth["row_joints"], lines=[])
    return out


def _planted_centres(truth: dict, page: np.ndarray):
    """Page cells' planted centres in the capture, native px by centre, and whether a joint's
    band holds each: the clean lattice moved by the fixture's dot counts, then through its
    joints by the list's rule (`_h3_sims_steps_lists._through`: a px at or past a joint's band
    lands its size earlier); a centre within `BAND_MARGIN_PX` of a band is the band's."""
    planted = truth["truth"]
    steps = sims_steps.PrintSteps(*(
        tuple(sims_steps.DotLine(int(c), int(d), int(s)) for c, d, s in planted["print_steps"][a])
        for a in ("rows", "cols")))
    before = refs.stepped_centres(truth, steps, (0, 0), page)
    out, band = before.copy(), np.zeros(page.shape[0], bool)
    for axis, name in enumerate(("rows", "cols")):
        coord = before[:, axis]
        for at, size in planted["scan_joints"][name]:
            low, high = at - abs(size) - 0.5, at - 0.5
            band |= (coord >= low - BAND_MARGIN_PX) & (coord <= high + BAND_MARGIN_PX)
            out[:, axis] -= size * (coord >= high)
    return out, band


def _judged(result, truth: dict, n_cells: int, scale) -> SimpleNamespace:
    """A pass's placement judged against the planted truth: its placed cells on the page (the
    audited ones), outside the bands, their error in cells, its worst, its median and its
    worst less the best affine over them; and the slices it carries."""
    placement = result.placement
    if placement is None:
        return SimpleNamespace(outcome=result.outcome, placed=False)
    extent = placement.window_id[3]
    shape = (extent[2] - extent[0], extent[3] - extent[1])
    frame = page_map.CellFrame.window_cells(placement.rot_k, shape, placement.page_origin_yx)
    local = np.asarray(placement.local_cells_yx, np.int64)
    page = frame.page_cells_of(local)
    on_page = np.all((page >= 0) & (page < n_cells), axis=1)
    local, page = local[on_page], page[on_page]
    reader = page_map.pose_for(placement, frame, scale)
    got = float(scale) * (page_map.to_pixels(reader, local.astype(np.float64)) + 0.5) - 0.5
    want, band = _planted_centres(truth, page)
    error_yx = ((got - want) / float(placement.pitch_px))[~band]
    design = np.c_[page[~band], np.ones(int((~band).sum()))]
    solution, *_ = np.linalg.lstsq(design, error_yx, rcond=None)
    error = np.hypot(*error_yx.T)
    print_steps = placement.print_steps
    return SimpleNamespace(
        outcome=result.outcome, placed=True, route=result.route, rot_k=placement.rot_k,
        origin=placement.page_origin_yx, mismatch=float(placement.quality),
        cells=int(error.size), in_band=int(band.sum()),
        worst=float(error.max()), median=float(np.median(error)),
        non_affine=float(np.hypot(*(error_yx - design @ solution).T).max()),
        k=print_steps[2] if print_steps else None,
        lines=[int(axis[0].size) for axis in print_steps[:2]] if print_steps else [0, 0],
        joints=([len(axis[0]) for axis in placement.scan_joints[:2]]
                if placement.scan_joints else [0, 0]))


def _smallest_steps(truth: dict) -> dict:
    """Each term's smallest step, cells: a line's dots over k, a joint's px over the cell's."""
    k = int(truth["k_dots"])
    cell_px = float(truth["pitch"]["rows"]["cell_px"])
    planted = truth["truth"]
    dots = [d for axis in planted["print_steps"].values() for _c, d, _s in axis]
    sizes = [abs(size) for axis in planted["scan_joints"].values() for _at, size in axis]
    return {D: min(dots) / k if dots else None, S: min(sizes) / cell_px if sizes else None}


def _arms(name: str, root) -> SimpleNamespace:
    """The fixture's excerpt, its four windows and the four arms through the window pass: per
    arm its effective terms and its windows judged, the pass run once per effective set and
    timed; an arm reusing a run hands the same payloads as the arm that ran it (pickled), the
    memo's soundness asserted here."""
    import tifffile

    fixture = sims_steps.FIXTURES_BY_NAME[name]
    base = sims_steps.BASES[fixture.base]
    outdir = support.steps_group(fixture.base, root, excerpt=True)
    truth = sims_steps.load_lines(outdir, name)
    image = tifffile.imread(outdir / fixture.tiff_name)
    row = resolve_format_ref(base.format_ref)
    reference = words.ReferenceField(row)
    level = max(intake.build_levels(base.dpi, row.pitch_in, image.shape[:2]),
                key=lambda candidate: candidate.ppc)
    assert level.scale == 1, level
    planes = ((image,) if image.ndim == 2
              else tuple(np.ascontiguousarray(image[..., c]) for c in range(3)))
    extent = (image.shape[0] - 2 * REGION_MARGIN_PX, image.shape[1] - 2 * REGION_MARGIN_PX)
    region = data.Region(
        capture_id="cap", region_index=0, origin_yx=(REGION_MARGIN_PX, REGION_MARGIN_PX),
        step_px=16, cells=np.ones((-(-extent[0] // 16), -(-extent[1] // 16)), bool),
        extent_px=extent, area_mm2=100.0, median_tensor_score=1.0)
    frame = place.region_frame(region, level, row.pitch_in, base.dpi,
                               intake.platen_backing(image))
    windows = place.window_plan(frame, level.index)
    n_cells = sims_steps.EXCERPT_TILES[fixture.base] * sims_steps.TILE_CELLS
    carried = frozenset(
        ({D} if truth["rows"]["lines"] or truth["cols"]["lines"] else set())
        | ({S} if truth["joints"]["lines"] or truth["row_joints"]["lines"] else set()))
    passes: dict[frozenset, tuple] = {}
    arms = {}
    for arm, terms in ARMS.items():
        profile = refs.list_steps(_kept(truth, terms), (region,))
        store = SimpleNamespace(capture_steps=lambda _capture_id, held=profile: held)
        payloads = tuple(place_sched.steps_payload(store, frame, window) for window in windows)
        pickled = tuple(map(pickle.dumps, payloads))
        effective = terms & carried
        if effective in passes:
            assert pickled == passes[effective][0], (
                f"{name}: the arm {arm!r} reuses the pass of {sorted(effective)} on payloads "
                f"that differ from the ones it ran on")
        else:
            started = time.perf_counter()
            results = tuple(place_pass.run_window_pass(place_pass.WindowPass(
                window=window, frame=frame, planes=planes, row=row, reference=reference,
                page_domain=(0,), stage=place.STAGE_WORD_CENTRE, wide=False,
                cold_flavour=None, cold_pages=(), seeds=(), tried_count=0, lattice_seed=None,
                patch_ordinal=0, steps=payload)) for window, payload in zip(windows, payloads))
            passes[effective] = (
                pickled,
                tuple(_judged(result, truth, n_cells, level.scale) for result in results),
                time.perf_counter() - started)
        _pickled, judged, seconds = passes[effective]
        arms[arm] = SimpleNamespace(terms=terms, effective=effective, judged=judged,
                                    seconds=seconds)
    return SimpleNamespace(name=name, k=base.k, carried=carried, steps=_smallest_steps(truth),
                           windows=tuple(window.extent_cells for window in windows), arms=arms)


def _report(arms, arm: str) -> str:
    rows = []
    for extent, judged in zip(arms.windows, arms.arms[arm].judged):
        if not judged.placed:
            rows.append(f"  {extent}: {judged.outcome}")
            continue
        rows.append(f"  {extent}: {judged.route} rot {judged.rot_k} at {judged.origin}, "
                    f"mismatch {judged.mismatch:.4f}, lines "
                    f"{judged.lines} joints {judged.joints}, {judged.cells} cells "
                    f"({judged.in_band} in a band), worst {judged.worst:.4f} median "
                    f"{judged.median:.4f}, less the best affine {judged.non_affine:.5f}")
    return (f"{arms.name} [{arm}] effective {sorted(arms.arms[arm].effective)}, "
            f"{arms.arms[arm].seconds:.1f} s\n" + "\n".join(rows))


@pytest.fixture(scope="class")
def arms(request, tmp_path_factory):
    """The class's fixture through the four arms, once per class."""
    _h3_support.skip_unless_slow_lane("the stepped excerpts' windows through placement")
    support.skip_without_producers()
    return _arms(request.cls.FIXTURE, tmp_path_factory.mktemp("excerpt"))


class _Arms:
    FIXTURE = ""
    #: The full arm's worst centre over the windows, cells to two places, where the fixture's
    #: bar is a measurement (S alone; the ledger).
    PINNED_WORST: float | None = None

    def test_with_its_terms_every_window_lands_on_the_planted_lattice(self, arms):
        """THE TERMS PLACE (the module's first law): every window placed, the slices of the
        fixture's terms carried, the centres less their best affine within the terms' bar and
        every centre within the fixture's."""
        full = arms.arms["full"]
        assert full.effective == arms.carried and arms.carried
        bar = CENTRE_TOL_CELLS if D in arms.carried else S_ALONE_CENTRE_TOL_CELLS
        print(_report(arms, "full"))
        for extent, judged in zip(arms.windows, full.judged):
            assert judged.placed, (extent, judged.outcome)
            assert (judged.k == arms.k and any(judged.lines)) == (D in arms.carried), (
                extent, judged)
            assert any(judged.joints) == (S in arms.carried), (extent, judged.joints)
            assert judged.non_affine <= TERMS_TOL_CELLS, (extent, judged.non_affine)
            assert judged.worst <= bar, (extent, judged.worst)
        if self.PINNED_WORST is not None:
            _h3_support.assert_measured(
                f"{arms.name}: the full arm's worst centre, cells, two places",
                round(max(judged.worst for judged in full.judged), 2), self.PINNED_WORST)

    def test_without_a_term_it_carries_a_window_misses_by_the_step(self, arms):
        """A TERM TAKEN AWAY MISSES: per arm lacking a carried term, each window places
        nothing, or its centres less their best affine reach `MISS_STEP_FRACTION` of the
        smallest dropped step, with no slice of the dropped term; at least one window places,
        so that the miss is measured."""
        missing = [arm for arm, held in arms.arms.items() if held.effective != arms.carried]
        assert missing
        for arm in missing:
            held = arms.arms[arm]
            dropped = arms.carried - held.effective
            step = min(arms.steps[term] for term in dropped)
            print(_report(arms, arm))
            assert any(judged.placed for judged in held.judged), arm
            for extent, judged in zip(arms.windows, held.judged):
                if not judged.placed:
                    continue
                assert judged.non_affine >= MISS_STEP_FRACTION * step, (
                    arm, extent, judged.non_affine, step)
                assert D not in dropped or not any(judged.lines), (arm, extent, judged.lines)
                assert S not in dropped or not any(judged.joints), (arm, extent, judged.joints)


class TestKReg31(_Arms):
    FIXTURE = "steps-k-reg31"


class TestKIrrD2(_Arms):
    FIXTURE = "steps-k-irr-d2"


class TestKJoints(_Arms):
    FIXTURE = "steps-k-joints"
    PINNED_WORST = 0.06


class TestKReg31Tilt(_Arms):
    FIXTURE = "steps-k-reg31-tilt"


class TestColourDsRot1Tilt(_Arms):
    FIXTURE = "steps-color-ds-rot1-tilt"
