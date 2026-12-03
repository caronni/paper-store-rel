"""The three builds the GAPS-2026-09-03 measurement earned.

1. The starved-branch fallback (DESIGN §4.7 amended): the two-population
   split may never zero a tile.
2. The neighbourhood context `local5` (RULING 2026-09-03): a fitted model
   takes a 5x5-tile neighbourhood, shrunk toward the footprint's own fit
   by label count and gated on the footprint's own held-out labels.
3. The re-roll (GAPS §7): after the SELECTED arm's ladder fails, the
   remaining arms' already-computed evidence gets its own L0/L1.

Section 0 holds the pins of the C-parity measurement itself
(`analyzer/sweeps/c_parity_gap.py`), folded in from the retired
test_analyzer_gaps.py (2026-11-24): the two-population split of DESIGN
§4.7 can starve the branch that holds the ENTIRE target tile, and the
pass's knob bag reaches the arm (`branches`, the field2 fit's workers).

Section 6 holds the GAPS review's seam pins (the call binds against
`known_frame`'s real signature, the context fits take no truth, the
neighbourhood excludes its centre, the memo keys carry the certificate
token), folded in from the retired test_analyzer_gaps_review.py
(2026-11-24).

Truth appears here only as the SCORE of a synthetic frame the test itself
built; nothing under test reads it.
"""

from __future__ import annotations

import ast
import inspect
import textwrap
from dataclasses import replace as dc_replace

import numpy as np
import pytest

from holo.receiver.lib import ldpc
from holo.receiver.plugins import calibrate as calibrate_plugin

from analyzer import arms as arms_mod
from analyzer import calibrate as cal
from analyzer import combine as combine_mod
from analyzer import controls as ctl
from analyzer import fixedpoint as fp
from analyzer import frame as frame_mod
from analyzer import unmix
from analyzer.types import (AnalyzerConfig, Evidence, KnownFrame,
                            LaneFootprint, Ledger, LedgerRow, LocalContext,
                            TileFootprint, VERDICT_CERTIFIED)

from ._shared_worlds import (FakeInputs, plane_field, reroll_world,
                             stub_evidence)
from ._synthetic import R0850, build_frame, row_of


# ----------------------------------------- 0. the C-parity measurement

def _halo_clean_frame(tile_cells: int = 300, halo_cells: int = 900,
                      *, plane: int = 0, seed: int = 5):
    """A footprint whose halo is fully cleanable and whose tile is not.

    That is sheet H's (0, 34, 34, C): every neighbour certified in all
    three planes, the target's own Y sibling missing.  The tile's cells
    are then the WHOLE `other` branch and carry no proven label.
    """
    rng = np.random.default_rng(seed)
    n = tile_cells + halo_cells
    side = int(np.ceil(np.sqrt(n)))
    cells = np.stack(np.meshgrid(np.arange(side), np.arange(side),
                                 indexing="ij"), axis=-1).reshape(-1, 2)[:n]
    in_tile = np.zeros(n, bool)
    in_tile[:tile_cells] = True
    bits = rng.integers(0, 2, (n, 3), dtype=np.uint8)
    known = np.zeros((n, 3), bool)
    known[~in_tile, :] = True             # the halo is proven in all planes
    siblings = ~in_tile                   # so only the halo is cleanable
    frame = KnownFrame(
        bits=bits, known=known, furniture=np.zeros(n, bool),
        metadata_cell=None, regressors=known.all(axis=1),
        labels=known[:, plane], siblings=siblings, n_discriminating=0,
        furniture_kind=None, target=(0, 34, 34, "C"), detail={})
    footprint = TileFootprint(page=0, ty=34, tx=34, halo_cells=16,
                              page_cells_yx=cells, in_tile=in_tile,
                              cargo=in_tile, page_shape_cells_yx=(side, side))
    lfp = LaneFootprint(lane=("cap", 0), tile=footprint,
                        observed=np.ones(n, bool),
                        owner_index=np.zeros(n, np.int32),
                        points_yx=np.zeros((n, 2)))
    return frame, lfp, cells, in_tile


def test_the_branch_split_can_erase_the_whole_target_tile():
    """The DEFECT, with the amendment of DESIGN §4.7 switched off.

    `starved_fallback` is the amendment (2026-09-03) and is now the
    default, so this pin — which describes what the unamended split does —
    asks for the unamended behaviour explicitly; the amendment stays a
    CHOICE.  That the fallback repairs it is
    `test_the_default_prices_the_tile_the_split_used_to_erase` below.
    Carries the assertion `test_analyzer_calibrate.py::
    test_calibrate_refuses_a_starved_branch_with_zero_llr` made about the
    old default: a branch below `pava`'s floors prices nothing.
    """
    frame, lfp, cells, in_tile = _halo_clean_frame()
    folds = cal.split_folds(cells, 4)
    rng = np.random.default_rng(11)
    score = np.asarray(frame.bits[:, 0], np.float64) + rng.normal(
        0.0, 0.3, cells.shape[0])
    llr, detail = cal.calibrate(score, frame, 0, lfp, folds,
                                branches="subtract", ctx_mode="none",
                                starved_fallback=False)
    other = detail["branches"][cal.BRANCH_OTHER]
    assert other["n_cells"] == int(np.count_nonzero(in_tile))
    assert other["n_fit_0"] == 0 and other["n_fit_1"] == 0
    assert not other["accepted"]
    assert other["reason"] == "search_class_starved"
    assert detail["branch_fallback"] is None
    # every cargo cell of the target tile is erased, though the score is good
    assert np.all(llr[in_tile] == 0.0)
    assert np.any(llr[~in_tile] != 0.0)


def test_the_pooled_map_prices_the_tile_the_split_erased():
    frame, lfp, cells, in_tile = _halo_clean_frame()
    folds = cal.split_folds(cells, 4)
    rng = np.random.default_rng(11)
    score = np.asarray(frame.bits[:, 0], np.float64) + rng.normal(
        0.0, 0.3, cells.shape[0])
    pooled, detail = cal.calibrate(score, frame, 0, lfp, folds,
                                   branches="pooled", ctx_mode="none")
    assert set(detail["branches"]) == {cal.BRANCH_ALL}
    assert np.count_nonzero(pooled[in_tile]) == int(np.count_nonzero(in_tile))
    agree = np.mean((pooled[in_tile] > 0)
                    == (frame.bits[in_tile, 0] > 0))
    assert agree > 0.9


def test_the_branches_knob_reaches_the_arm_and_defaults_to_pooled():
    """`config.knobs` is merged last, so a measurement can set `branches`.

    The default moved on 2026-09-03 from "the unmix mode" (the §4.7 split)
    to `cal.DEFAULT_BRANCHES` = pooled, on the gate in
    `analyzer/GAPS-2026-09-03.md` §8; the KNOB is unchanged and still
    reaches the arm, which is what this pins.
    """
    class _Inputs:
        plane_fields: dict = {}

    key = (0, 34, 34, "C")
    default = fp._knobs_for(_Inputs(), AnalyzerConfig(), key, None)
    assert "branches" not in default
    asked = fp._knobs_for(_Inputs(), AnalyzerConfig(knobs={"branches":
                                                           "pooled"}),
                          key, None)
    assert asked["branches"] == "pooled"


def test_the_pass_s_worker_count_reaches_the_field2_fit():
    """PAGE-FIELD-PLAN A2: `field2`'s lazy pooled fit threads per LANE,
    and the first key that asks for a `field2` arm holds every other
    worker behind it for minutes (Y, 22 lanes) while it runs serially.
    The pass's own worker count is therefore the fit's, unless the knob
    bag names one — the knobs are merged last, so an operator still
    wins."""
    class _Inputs:
        plane_fields: dict = {}

    key = (0, 34, 34, "C")
    default = fp._knobs_for(_Inputs(), AnalyzerConfig(workers=8), key, None)
    assert default["field2_fit_workers"] == 8
    asked = fp._knobs_for(
        _Inputs(), AnalyzerConfig(workers=8,
                                  knobs={"field2_fit_workers": 2}),
        key, None)
    assert asked["field2_fit_workers"] == 2


# ------------------------------------------------- 1. the starved branch

def _score_for(frame, cells, *, seed: int = 11) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return np.asarray(frame.bits[:, 0], np.float64) + rng.normal(
        0.0, 0.3, cells.shape[0])


def test_the_default_prices_the_tile_the_split_used_to_erase():
    """DESIGN §4.7 amended: a starved branch is pooled, never erased."""
    frame, lfp, cells, in_tile = _halo_clean_frame()
    folds = cal.split_folds(cells, 4)
    llr, detail = cal.calibrate(_score_for(frame, cells), frame, 0, lfp,
                                folds, branches="subtract", ctx_mode="none")
    other = detail["branches"][cal.BRANCH_OTHER]
    assert not other["accepted"]              # the branch still refuses
    fallback = detail["branch_fallback"]
    assert fallback is not None and fallback["accepted"]
    assert fallback["n_cells"] == int(np.count_nonzero(in_tile))
    # ... and the tile is priced, not zeroed
    assert np.count_nonzero(llr[in_tile]) == int(np.count_nonzero(in_tile))
    agree = np.mean((llr[in_tile] > 0) == (frame.bits[in_tile, 0] > 0))
    assert agree > 0.9


def test_the_fallback_leaves_an_accepted_branch_exactly_alone():
    """It only ever fills what would have been zero."""
    frame, lfp, cells, _in_tile = _halo_clean_frame()
    folds = cal.split_folds(cells, 4)
    score = _score_for(frame, cells)
    off, _ = cal.calibrate(score, frame, 0, lfp, folds, branches="subtract",
                           ctx_mode="none", starved_fallback=False)
    on, detail = cal.calibrate(score, frame, 0, lfp, folds,
                               branches="subtract", ctx_mode="none",
                               starved_fallback=True)
    covered_before = off != 0.0
    assert np.array_equal(on[covered_before], off[covered_before])
    assert np.any(on[~covered_before] != 0.0)
    assert detail["n_calibrated"] > 0


def test_the_fallback_refuses_too_when_the_union_has_no_labels():
    """No labels anywhere is still a refusal, not a fabricated map."""
    frame, lfp, cells, in_tile = _halo_clean_frame()
    blind = dc_replace(frame, known=np.zeros_like(frame.known))
    folds = cal.split_folds(cells, 4)
    llr, detail = cal.calibrate(_score_for(frame, cells), blind, 0, lfp,
                                folds, branches="subtract", ctx_mode="none")
    assert detail["branch_fallback"]["accepted"] is False
    assert detail["branch_fallback"]["reason"] == "search_class_starved"
    assert np.all(llr == 0.0)
    del in_tile


# --------------------------------------------- 2. the local5 context

def _ctx_frame(n: int = 4000, *, seed: int = 3, bin_effect: bool = True):
    """A flat footprint with dense labels and a real per-bin effect."""
    rng = np.random.default_rng(seed)
    side = int(np.ceil(np.sqrt(n)))
    cells = np.stack(np.meshgrid(np.arange(side), np.arange(side),
                                 indexing="ij"), axis=-1).reshape(-1, 2)[:n]
    bins = (np.arange(n) % calibrate_plugin.N_CONTEXT_BINS).astype(np.int8)
    shift = (np.linspace(-1.5, 1.5, calibrate_plugin.N_CONTEXT_BINS)
             if bin_effect else
             np.zeros(calibrate_plugin.N_CONTEXT_BINS))
    probability = 1.0 / (1.0 + np.exp(-shift[bins]))
    values = (rng.random(n) < probability).astype(np.uint8)
    bits = np.zeros((n, 3), np.uint8)
    bits[:, 0] = values
    known = np.ones((n, 3), bool)
    frame = KnownFrame(
        bits=bits, known=known, furniture=np.zeros(n, bool),
        metadata_cell=None, regressors=known.all(axis=1),
        labels=known[:, 0], siblings=np.ones(n, bool), n_discriminating=0,
        furniture_kind=None, target=(0, 1, 1, "C"), detail={})
    footprint = TileFootprint(page=0, ty=1, tx=1, halo_cells=16,
                              page_cells_yx=cells,
                              in_tile=np.ones(n, bool),
                              cargo=np.ones(n, bool),
                              page_shape_cells_yx=(side, side))
    lfp = LaneFootprint(lane=("cap", 0), tile=footprint,
                        observed=np.ones(n, bool),
                        owner_index=np.zeros(n, np.int32),
                        points_yx=np.zeros((n, 2)))
    llr = np.zeros(n, np.float64)             # no context knowledge at all
    return frame, lfp, cells, bins, llr


def _local(offsets, bin_labels, *, adopted: bool = True) -> LocalContext:
    return LocalContext(
        lane=("cap", 0), page=0, stream_id="C", target_tile_yx=(1, 1),
        radius_tiles=2, offsets=tuple(float(v) for v in offsets),
        bin_labels=tuple(int(v) for v in bin_labels), adopted=bool(adopted),
        reason="adopted" if adopted else "validation_gate_failed",
        baseline_logloss=1.0, candidate_logloss=0.9,
        tiles=((0, 0),), n_tiles_read=1, n_fit_labels=1000,
        n_validation_labels=500)


def test_local5_shrinks_toward_the_footprint_by_label_count():
    frame, lfp, cells, bins, llr = _ctx_frame()
    folds = cal.split_folds(cells, 7)
    n_bins = calibrate_plugin.N_CONTEXT_BINS
    labels = np.zeros(n_bins, np.int64)
    labels[n_bins // 2:] = 10 ** 6            # the neighbourhood dominates
    local = _local(np.full(n_bins, 2.0), labels)
    _out, detail = cal._apply_local_context(
        llr, bins, frame, 0, folds, np.ones(llr.size, bool), local)
    weights = np.asarray(detail["ctx_blend_weights"], np.float64)
    assert weights.size == n_bins
    assert np.all(weights[:n_bins // 2] == 0.0)     # no neighbourhood labels
    assert np.all(weights[n_bins // 2:] > 0.99)     # ~all neighbourhood


def test_local5_applies_an_adopted_blend_and_says_so():
    frame, lfp, cells, bins, llr = _ctx_frame()
    folds = cal.split_folds(cells, 7)
    n_bins = calibrate_plugin.N_CONTEXT_BINS
    truth = np.linspace(-1.5, 1.5, n_bins)     # the effect the data has
    local = _local(truth, np.full(n_bins, 10 ** 6))
    out, detail = cal._apply_local_context(
        llr, bins, frame, 0, folds, np.ones(llr.size, bool), local)
    assert detail["ctx_adopted"] is True
    assert detail["ctx_reason"] == "local5_blend"
    assert np.allclose(np.asarray(detail["ctx_offsets"]), truth, atol=1e-3)
    assert np.allclose(out, np.clip(truth[bins.astype(np.int64)],
                                    -ldpc.LLR_CLIP, ldpc.LLR_CLIP),
                       atol=1e-3)


def test_local5_without_a_neighbourhood_is_exactly_production():
    frame, lfp, cells, _bins, _llr = _ctx_frame()
    folds = cal.split_folds(cells, 7)
    score = np.asarray(frame.bits[:, 0], np.float64) + \
        np.random.default_rng(2).normal(0.0, 0.5, cells.shape[0])
    production, left = cal.calibrate(score, frame, 0, lfp, folds,
                                     branches="pooled",
                                     ctx_mode="production")
    local, right = cal.calibrate(score, frame, 0, lfp, folds,
                                 branches="pooled", ctx_mode="local5",
                                 local_context=None)
    assert np.array_equal(production, local)
    assert left["ctx_adopted"] == right["ctx_adopted"]
    assert right["ctx_scope"] == "local5"
    assert right["ctx_local_reason"] == "no_local_context"


def test_local5_refuses_a_blend_that_loses_on_the_held_out_labels():
    frame, lfp, cells, bins, llr = _ctx_frame()
    folds = cal.split_folds(cells, 7)
    n_bins = calibrate_plugin.N_CONTEXT_BINS
    # offsets pointing the WRONG way, with every label behind them
    wrong = -np.linspace(-1.5, 1.5, n_bins) * 4.0
    local = _local(wrong, np.full(n_bins, 10 ** 6))
    _out, detail = cal._apply_local_context(
        llr, bins, frame, 0, folds, np.ones(llr.size, bool), local)
    assert detail["ctx_blend_adopted"] is False
    assert detail["ctx_reason"].startswith("local5_refused")
    # what stands is the footprint's own correction
    assert detail["ctx_adopted"] == detail["ctx_footprint_adopted"]


# ------------------------------------------------------- 3. the re-roll

def _ev(arm: str, lane, *, key=(0, 12, 7, "C"), n: int = 8) -> Evidence:
    return Evidence(key=key, lane=lane, arm=arm,
                    llr_sequential=np.zeros(n), observed=np.ones(n, bool),
                    blind={})


def test_reroll_sets_skips_what_the_selection_already_ran():
    lanes = [("cap-a", 0), ("cap-b", 0)]
    candidates = {lane: [_ev("subtract+offset", lane), _ev("head+offset",
                                                           lane)]
                  for lane in lanes}
    selected = [_ev("subtract+offset", lane) for lane in lanes]
    sets = combine_mod.reroll_sets(candidates, selected)
    assert [arm for arm, _items in sets] == ["head+offset"]
    assert len(sets[0][1]) == 2
    # deterministic
    assert sets == combine_mod.reroll_sets(candidates, selected)


def test_reroll_sets_offers_a_mixed_selection_every_pure_arm():
    lanes = [("cap-a", 0), ("cap-b", 0)]
    candidates = {lane: [_ev("subtract+offset", lane), _ev("head+offset",
                                                           lane)]
                  for lane in lanes}
    selected = [_ev("subtract+offset", lanes[0]), _ev("head+offset",
                                                      lanes[1])]
    sets = combine_mod.reroll_sets(candidates, selected)
    assert [arm for arm, _items in sets] == ["subtract+offset",
                                             "head+offset"]


def test_reroll_sets_keeps_an_arm_only_some_lanes_have():
    lanes = [("cap-a", 0), ("cap-b", 0)]
    candidates = {lanes[0]: [_ev("subtract+offset", lanes[0]),
                             _ev("subtract+word", lanes[0])],
                  lanes[1]: [_ev("subtract+offset", lanes[1])]}
    selected = [_ev("subtract+offset", lane) for lane in lanes]
    sets = combine_mod.reroll_sets(candidates, selected)
    assert [arm for arm, _items in sets] == ["subtract+word"]
    assert len(sets[0][1]) == 1


def test_a_reroll_certifies_what_the_selected_arm_could_not(monkeypatch):
    inputs, built = reroll_world(monkeypatch)
    config = AnalyzerConfig(arms=("subtract+offset", "head+offset"),
                            rules=("sum",), rungs=("L0",),
                            reroll=True, all_rules=False)
    out = fp.blind_key(inputs, {}, built.key, config, fp.shared_exposure())
    assert out.get("user_bits") is not None
    assert out["certifying_arm"] == "reroll:head+offset"
    assert out["certifying_rule"] == "sum|reroll:head+offset"
    assert out["reroll"]["arms"] == ["head+offset"]
    assert np.array_equal(np.asarray(out["user_bits"], np.uint8),
                          np.asarray(built.user, np.uint8))


def test_without_the_reroll_the_same_tile_stays_open(monkeypatch):
    inputs, built = reroll_world(monkeypatch)
    config = AnalyzerConfig(arms=("subtract+offset", "head+offset"),
                            rules=("sum",), rungs=("L0",),
                            reroll=False, all_rules=False)
    out = fp.blind_key(inputs, {}, built.key, config, fp.shared_exposure())
    assert out.get("user_bits") is None
    assert "reroll" not in out


def test_the_selected_arm_still_names_itself_when_it_wins(monkeypatch):
    inputs, built = reroll_world(monkeypatch, good_arm="subtract+offset")
    config = AnalyzerConfig(arms=("subtract+offset", "head+offset"),
                            rules=("sum",), rungs=("L0",),
                            reroll=True, all_rules=False)
    out = fp.blind_key(inputs, {}, built.key, config, fp.shared_exposure())
    assert out.get("user_bits") is not None
    assert out["certifying_arm"] == "subtract+offset"
    assert "reroll" not in out                 # nothing to re-roll: it won


class _NoCertificates:
    """A stand-in run: the parity check reads `certificates` and nothing
    else off `inputs` once `fp.run` is faked out."""

    certificates: dict = {}


def test_parity_sample_turns_the_reroll_off(monkeypatch):
    """A parity number measures ONE configuration's attempts (GAPS §7)."""
    seen: list = []

    def fake_run(_inputs, _targets, config, **_kwargs):
        seen.append(config)
        return Ledger(header={}, rows=[])

    monkeypatch.setattr(ctl.fp, "run", fake_run)
    rows = [LedgerRow(page=0, ty=ty, tx=0, stream_id="C", esi=ty,
                      covered=True, certified_by_production=True,
                      source="scan", band="live", band_any="live",
                      neighbours_certified=8, siblings_certified=("M",),
                      known_cells_in_halo=100, n_discriminating_labels=13,
                      production_attempts={}, metadata_known=True)
            for ty in range(4)]
    ctl.parity_sample(_NoCertificates(), rows, AnalyzerConfig(),
                      n_per_stream=2)
    assert seen and all(config.reroll is False for config in seen)
    assert AnalyzerConfig().reroll is True     # ... and ON everywhere else


def test_a_reroll_certificate_is_gated_like_any_other(monkeypatch):
    """Syndrome + CRC, and the exposure is charged (DESIGN §0)."""
    inputs, built = reroll_world(monkeypatch)
    exposure = fp.shared_exposure()
    config = AnalyzerConfig(arms=("subtract+offset", "head+offset"),
                            rules=("sum",), rungs=("L0",),
                            reroll=True, all_rules=False)
    out = fp.blind_key(inputs, {}, built.key, config, exposure)
    assert exposure.distinct >= 1
    hit = [item for batch in out["rungs"].values() for item in batch
           if item.verdict == VERDICT_CERTIFIED]
    assert hit and all(item.syndrome_ok for item in hit)


# ------------------------- 3b. the collapsed-field economy (A2/finding 3)

def _collapsing_field_world(monkeypatch, *, collapses: bool):
    """One lane, four arms, and a `field` arm that collapses or does not.

    `evidence_for` is stubbed to report what `register` would: a field
    that reads zero over the footprint renames the row
    (`register_arm_effective`) and samples the committed pose, so the
    row IS the arm it names.  The stub counts its calls, which is what
    the economy is measured in.
    """
    built = build_frame(R0850, key=(0, 12, 7, "C"), seed=5)
    row = row_of(R0850)
    inputs = FakeInputs(row, frame_mod.geometry_of(row))
    values = np.zeros(int(row.payload_cells), np.float64)
    calls: list[str] = []

    def blind_of(arm: str) -> dict:
        blind = {"arm": arm, "register_arm": arms_mod.parse_arm(arm)[1],
                 "offset_evaluations": 26}
        tail = arms_mod.parse_arm(arm)[1]
        if tail in arms_mod.FIELD_COLLAPSE and collapses:
            blind.update({
                "field_applied": False,
                "field_reason": "field_reads_zero_here",
                "register_arm_effective": arms_mod.FIELD_COLLAPSE[tail]})
        return blind

    stub_evidence(monkeypatch, lambda _arm: values, blind_of=blind_of,
                  on_call=lambda arm, _knobs: calls.append(arm))
    return inputs, built, calls


#: the battery's own order: the twins come before the `field` arms, which
#: is what makes the economy reachable at all
_FIELD_BATTERY = ("subtract+offset", "subtract+committed", "subtract+field",
                  "subtract+field+offset")


def test_a_collapsed_field_arm_reuses_the_row_it_collapsed_onto(monkeypatch):
    """PAGE-FIELD-PLAN finding 3: on unmeasured territory the production
    field reads zero, `subtract+field` IS `subtract+committed` and
    `subtract+field+offset` IS `subtract+offset` — and the second of the
    two is the battery's most expensive arm, a whole 2-D grid.  One
    evaluation says the field collapsed; the rest take the rows already
    computed, under their own names, and say where they came from."""
    inputs, built, calls = _collapsing_field_world(monkeypatch,
                                                   collapses=True)
    config = AnalyzerConfig(arms=_FIELD_BATTERY, rules=("sum",),
                            rungs=("L0",), reroll=False)
    out = fp.blind_key(inputs, {}, built.key, config, fp.shared_exposure())

    assert calls == ["subtract+offset", "subtract+committed",
                     "subtract+field"]          # the grid search is saved
    assert out["reused_arms"] == 1
    reused = out["evidence"][(("cap-a", 0), "subtract+field+offset")]
    assert reused["arm"] == "subtract+field+offset"
    assert reused["register_arm"] == "field+offset"
    assert reused["register_arm_effective"] == "offset"
    assert reused["field_reason"] == "field_reads_zero_here"
    assert reused["reused_from_arm"] == "subtract+offset"
    # the candidate set is unchanged: every battery arm still has a row
    assert set(arm for _lane, arm in out["evidence"]) == set(_FIELD_BATTERY)
    assert out["selected"][("cap-a", 0)]["n_candidates"] == len(_FIELD_BATTERY)


def test_a_live_field_arm_is_evaluated_like_any_other(monkeypatch):
    """The other half: where the field moves the points, nothing is
    reused and every arm pays for itself."""
    inputs, built, calls = _collapsing_field_world(monkeypatch,
                                                   collapses=False)
    config = AnalyzerConfig(arms=_FIELD_BATTERY, rules=("sum",),
                            rungs=("L0",), reroll=False)
    out = fp.blind_key(inputs, {}, built.key, config, fp.shared_exposure())
    assert calls == list(_FIELD_BATTERY)
    assert "reused_arms" not in out
    assert all("reused_from_arm" not in blind
               for blind in out["evidence"].values())


_MISSING = object()


def test_the_economys_premise_holds_on_real_pixels():
    """THE PREMISE, on pixels rather than on a stub.

    The two pins above stub `evidence_for`, so they would pass even if
    `register` did something else entirely with a zero field (the live
    one is a null: it passes with an empty `FIELD_COLLAPSE`).  This is
    the claim the economy actually rests on, over the patch world's real
    synthetic raster: a `field` arm whose field reads zero samples
    EXACTLY what its twin samples, both pairs, under two unmix modes,
    with the details differing only in what the field itself said.
    """
    from ._patch_world import CELL_DOTS, World

    world = World()
    zero = plane_field((0.0, 0.0), page=0, plane=0)
    # `field_collapse_over` joined them with F4 (2026-09-13): the collapse
    # now names the cells that decided it, which the twin never had to say.
    allowed = {"register_arm", "register_arm_effective", "field_reason",
               "field_collapse_over", "field_ordinal",
               "field_uncertainty_dots"}
    for tail, twin in arms_mod.FIELD_COLLAPSE.items():
        for mode in ("subtract", "head"):
            plain, plain_detail = arms_mod.register(
                twin, world.lane, world.crops, world.lfp, world.frame, 0,
                mode, world.folds, mix=world.mix, cell_dots=CELL_DOTS)
            reused, reused_detail = arms_mod.register(
                tail, world.lane, world.crops, world.lfp, world.frame, 0,
                mode, world.folds, mix=world.mix, cell_dots=CELL_DOTS,
                plane_field=zero)
            where = (tail, mode)
            assert plain.refusal is None and reused.refusal is None, where
            assert np.array_equal(plain.values_rgb, reused.values_rgb), where
            assert reused_detail["register_arm_effective"] == twin, where
            assert reused_detail["field_reason"] == "field_reads_zero_here"
            assert reused_detail["field_ordinal"] == 17
            differing = {
                name for name in set(plain_detail) | set(reused_detail)
                if plain_detail.get(name, _MISSING)
                != reused_detail.get(name, _MISSING)}
            assert differing <= allowed, (where, differing)


@pytest.mark.parametrize("mode", cal.CTX_MODES)
def test_every_context_mode_is_still_dispatchable(mode):
    frame, lfp, cells, _bins, _llr = _ctx_frame()
    folds = cal.split_folds(cells, 7)
    score = np.asarray(frame.bits[:, 0], np.float64)
    llr, detail = cal.calibrate(score, frame, 0, lfp, folds,
                                branches="pooled", ctx_mode=mode)
    assert llr.size == cells.shape[0]
    assert detail["ctx_mode"] == mode
    assert np.all(np.abs(llr) <= ldpc.LLR_CLIP + 1e-9)


# ------------------------------- 4. the defaults, and what stayed a profile

def test_the_adopted_defaults_are_the_ones_that_passed_the_gate():
    assert cal.STARVED_FALLBACK is True
    assert cal.DEFAULT_BRANCHES == "pooled"
    # the halo did NOT move: `wide-halo` lost (0, 2, 5, C) on sheet H
    assert arms_mod.HALO_CELLS == {"C": 16, "M": 16, "Y": 32}


def test_the_wide_halo_is_reachable_only_by_name():
    from analyzer.types import PROFILES, with_profile
    assert "wide-halo" in PROFILES
    wide = with_profile(AnalyzerConfig(), "wide-halo")
    assert wide.halo_cells == {"C": 48, "M": 48, "Y": 32}
    assert wide.knobs_from == "profile:wide-halo"
    assert AnalyzerConfig().halo_cells is None       # ... and never by default


def test_a_profile_merges_knobs_instead_of_replacing_them():
    from analyzer.types import with_profile
    base = AnalyzerConfig(knobs={"seed": 5})
    split = with_profile(base, "split-branches")
    assert split.knobs["seed"] == 5
    assert split.knobs["branches"] == "subtract"
    assert split.knobs["starved_fallback"] is False
    with pytest.raises(KeyError):
        with_profile(base, "no-such-profile")


# ------------------------------------------- 5. W8's compositions (§2, B3)

def test_the_patch_profiles_parse_keep_the_default_first_and_nest():
    """X1-X5 of APPROACHES §2: each composition is the previous one plus
    a little, `subtract+offset` stays the pinned default everywhere, and
    neither W8 rung rides an existing profile or a re-roll list."""
    from analyzer.types import DEFAULT_RULES, PROFILES, with_profile

    names = ("patch", "patch-self", "patch-refit", "patch-affine",
             "everything+patch")
    for name in names:
        profile = PROFILES[name]
        assert profile["arms"][0] == "subtract+offset", name
        assert profile["rules"] == DEFAULT_RULES + ("platt-state",), name
        # H48 (2026-09-07, APPROACHES §6.9): the wide halo LOST the one-knob
        # isolation, so the patch family carries production's own halo and
        # `--halo-cells 48` is what asks for the wide one.
        assert profile["halo_cells"] == arms_mod.HALO_CELLS, name
        assert "L3f" not in profile["reroll_rungs"], name
        for arm in profile["arms"]:
            head, tail = arms_mod.parse_arm(arm)          # every arm parses
            assert head in unmix.UNMIX_MODES and tail in arms_mod.REGISTER_ARMS
        config = with_profile(AnalyzerConfig(), name)
        assert config.knobs_from == f"profile:{name}"
        assert config.knobs["branches"] == "state"
        assert config.knobs["ctx_state"] is True

    # the nesting: arms and rungs only ever grow
    assert set(PROFILES["patch"]["arms"]) == set(PROFILES["patch-self"]["arms"])
    assert set(PROFILES["patch-self"]["arms"]) \
        <= set(PROFILES["patch-refit"]["arms"])
    assert set(PROFILES["patch-refit"]["arms"]) \
        < set(PROFILES["patch-affine"]["arms"])
    # A2 (2026-09-12): `everything+patch` was rebased off the retired
    # `everything+field2` onto `everything`, which is the same nesting
    # minus the two `field2c` arms
    assert set(PROFILES["everything"]["arms"]) \
        < set(PROFILES["everything+patch"]["arms"])
    assert not any("field2c" in arm
                   for arm in PROFILES["everything+patch"]["arms"])
    assert set(PROFILES["patch"]["rungs"]) <= set(PROFILES["patch-refit"][
        "rungs"])
    assert "L3f" in PROFILES["patch-refit"]["rungs"]
    assert "L3f" not in PROFILES["patch"]["rungs"]
    assert "L7c" in PROFILES["patch"]["rungs"]

    # the knobs are what distinguishes X1 from X2 (there is no arm change);
    # which knob each profile names, not what it names it at — the values
    # are tuning and move without a ruling (2026-09-20)
    assert "patch_selftrain_rounds" not in PROFILES["patch"]["knobs"]
    assert "patch_selftrain_rounds" in PROFILES["patch-self"]["knobs"]
    for knob in ("refit_rounds", "refit_max_evidence"):
        assert knob not in PROFILES["patch-self"]["knobs"], knob
        assert knob in PROFILES["patch-refit"]["knobs"], knob

    # no profile that existed before W8 changed
    for name in ("wide-halo", "battery", "split-branches", "everything"):
        assert "L7c" not in PROFILES[name].get("rungs", ())
        assert "platt-state" not in PROFILES[name].get("rules", ())


def test_the_word_arm_is_stream_restricted_and_the_patch_family_has_its_arms():
    """Split off the compositions test (2026-11-24 diet)."""
    from analyzer.types import PROFILES, STREAM_ONLY_ARMS

    assert STREAM_ONLY_ARMS["patch+word"] == ("C", "M")
    for arm in ("rings+offset", "mixture+offset"):
        assert arm in PROFILES["everything+patch"]["arms"]


# ----------------- 6. the seam pins of the GAPS-2026-09-03 review
# Folded in from test_analyzer_gaps_review.py (2026-11-24; reviewer,
# 2026-09-03).  The defect they exist for: `arms._page_ctx_labels` called
# `frame.known_frame` without its REQUIRED keyword-only `metadata_known`,
# so every `page` and `local5` context fit raised `TypeError` on its first
# sampled tile.  Nothing caught it, because section 2 drives
# `calibrate._apply_local_context` with a hand-built context object and
# `local_context=None`, both of which bypass the fit.  So these pins are
# on the SEAM, not on the arithmetic: the call has to bind against the
# real signature, and the fit has to stay blind.

def _call_kwargs(func, callee: str) -> set[str]:
    """The keyword names `func`'s source passes to `callee(...)`."""
    tree = ast.parse(textwrap.dedent(inspect.getsource(func)))
    out: set[str] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        target = node.func
        name = (target.attr if isinstance(target, ast.Attribute)
                else getattr(target, "id", None))
        if name != callee:
            continue
        out |= {kw.arg for kw in node.keywords if kw.arg is not None}
    return out


def test_the_page_context_fit_binds_against_known_frames_real_signature():
    """The pin for the defect: required kwargs are actually passed.

    `known_frame` grew `metadata_known` as keyword-only WITHOUT a default,
    which is the right shape — a frame either was or was not told the
    metadata bit and nobody should get to be vague about it.  That makes
    every caller responsible for saying so, and a caller that forgets does
    not fail at import or at review, it fails on the first real tile.
    """
    required = {
        name for name, parameter in
        inspect.signature(frame_mod.known_frame).parameters.items()
        if parameter.kind is inspect.Parameter.KEYWORD_ONLY
        and parameter.default is inspect.Parameter.empty}
    assert "metadata_known" in required, (
        "the signature moved; this pin is about REQUIRED keyword-only "
        "arguments of known_frame and needs to be re-read, not deleted")
    passed = _call_kwargs(arms_mod._page_ctx_labels, "known_frame")
    assert required <= passed, (
        f"_page_ctx_labels omits {sorted(required - passed)} — the page "
        f"and local5 context fits raise TypeError on their first tile")


@pytest.mark.parametrize("func", [arms_mod.page_context, arms_mod.local_context,
                                  arms_mod._page_ctx_labels])
def test_the_context_fits_take_no_truth(func):
    """Blindness, at the only scope that matters here: the arguments.

    These three read rasters and certificates and nothing else.  A `truth`
    or `oracle` argument appearing on one of them would mean the
    correction applied to a target was fitted with the answer in hand, so
    the parameter list is the pin — cheaper than a taint trace and it
    fails at the moment somebody adds the parameter.
    """
    names = set(inspect.signature(func).parameters)
    assert not (names & {"truth", "oracle", "census", "answer"}), (
        f"{func.__name__} takes {sorted(names)}")
    source = inspect.getsource(func)
    for forbidden in ("truth.", "oracle.", "import truth", "import oracle"):
        assert forbidden not in source, f"{func.__name__} mentions {forbidden}"


def test_the_neighbourhood_never_contains_its_own_target():
    """No certificate of the tile being read enters the correction.

    The whole blindness argument for `local5` is that the 5x5 block
    excludes its centre, so this is pinned on the geometry directly —
    including at the page's corners and edges, where the clip is what
    decides how many neighbours there are.
    """
    class _Inputs:
        tiles_yx = (7, 9)

    inputs = _Inputs()
    for ty in range(7):
        for tx in range(9):
            tiles = arms_mod.neighbourhood_tiles(inputs, ty, tx, 2)
            assert (ty, tx) not in tiles
            assert len(set(tiles)) == len(tiles)
            assert tiles == tuple(sorted(tiles))   # the memo key's order
            assert all(0 <= y < 7 and 0 <= x < 9 for y, x in tiles)
    assert len(arms_mod.neighbourhood_tiles(inputs, 3, 4, 2)) == 24
    assert len(arms_mod.neighbourhood_tiles(inputs, 0, 0, 2)) == 8


def test_the_memo_keys_carry_the_certificate_token():
    """Withholding must not come back out of the cache.

    `frame._certs_token` is what makes a `--withhold` mapping a different
    cache line from the full one; a memo key that left it out would hand a
    withheld run the full run's fit, and the positive control would be
    measuring nothing.  Pinned on the source.  (The reason given on
    2026-09-03, that two real certificate mappings cost a 6.5 GB snapshot,
    went with the synthetic TIER-F fixtures; the pin stays a source pin.)
    """
    for func in (arms_mod.page_context, arms_mod.local_context):
        source = inspect.getsource(func)
        assert "_certs_token" in source, f"{func.__name__}"
        # the whole tuple, not the first line of it
        assignment = source.split("cache_key = ")[1].split("hit = ")[0]
        assert "token" in assignment, (
            f"{func.__name__}: the certs token is computed but not in the "
            f"memo key")
