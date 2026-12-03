"""The worlds several analyzer test modules build (2026-11-24).

Each of these used to live in one test module and be imported by others,
so an edit to one module's private helper moved tests in up to four
more; the stub worlds were also written four times over one pattern and
the pixel harness twice.  They live here now, under the names the
modules read:

- the checkerboard page of `test_analyzer_sample.py` (one rot-0
  placement over a 900x900 raster at 8 px per cell), its cut counter and
  its field-for-field comparison of two blind rows;
- the synthetic `PlaneField` of `test_analyzer_arms.py`;
- the ledger row of `test_analyzer_ledger.py`;
- the one-lane world with `arms.evidence_for` stubbed per arm
  (`stub_evidence`, `reroll_world`) of `test_analyzer_gaps_fix.py`,
  `test_analyzer_pure.py` and `test_analyzer_refit.py`, and the
  end-to-end `evidence_for` on `_patch_world.World` (`pixel_run`) of
  `test_analyzer_pure.py` and `test_analyzer_refit.py`;
- the stubbed driver `FakeRun` and `stubbed_driver` of
  `test_analyzer_progress.py` (read also by `test_analyzer_fixedpoint.py`,
  `test_analyzer_stopdoor.py`, `test_analyzer_pure.py` and
  `test_analyzer_cli.py`), the branch-wise frame `synthetic_frame` of
  `test_analyzer_calibrate.py` (and `test_analyzer_refit.py`) and the
  two-lane world `two_lane_world` of `test_analyzer_statecal.py` (and
  `test_analyzer_refit.py`).  They were copies here first; on 2026-11-24
  the modules that defined them dropped their own and read these, so
  none of the readers imports them from another test module.

Nothing here reads truth beyond the synthetic frames a test builds.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace as dc_replace
from fractions import Fraction
from typing import Any, Callable

import numpy as np
import pytest

from holo.receiver.data import Placement
from holo.receiver.lib import geometry as lib_geometry
from holo.receiver.plugins import color_region_anchor as anchor

from analyzer import arms as arms_mod
from analyzer import fixedpoint as fp
from analyzer import frame as frame_mod
from analyzer import sample as sample_mod
from analyzer.types import (VERDICT_CERTIFIED, VERDICT_OPEN, Evidence,
                            KnownFrame, Lane, LaneFootprint, LedgerRow,
                            TileFootprint)

from ._patch_world import HALO, World
from ._synthetic import R0850, build_frame, row_of


# ------------------------------------------------ the checkerboard page
PITCH_PX = 8.0
CELL_DOTS = 2
ORIGIN_Y, ORIGIN_X = 10.0, 12.0
#: The placement's offsets: `checker_raster` starts cell (0, 0)'s block at
#: pixel ORIGIN, so its edge in the pixel-centre frame a native affine
#: maps into is half a pixel before.  RE-DERIVED 2026-11-14 with the
#: aperture's centre: the affine carried ORIGIN itself, half a pixel late,
#: which the box aperture (6 px at 8 px a cell, even) hid because its
#: filter's samples lie half a pixel early (`holo.receiver.lib.aperture`).
EDGE_Y, EDGE_X = ORIGIN_Y - 0.5, ORIGIN_X - 0.5
WINDOW_CELLS = 96
RASTER = 900


def checker_pattern(cy: np.ndarray, cx: np.ndarray) -> np.ndarray:
    """(N, 3) of 0 (ink) / 1 (paper), one distinct pattern per channel."""
    return np.stack((((cy + cx) % 2 != 0),
                     (cy % 2 != 0),
                     (cx % 3 != 0)), axis=1).astype(np.uint8)


def checker_raster() -> tuple[np.ndarray, ...]:
    planes = [np.full((RASTER, RASTER), 255, np.uint8) for _ in range(3)]
    cy, cx = np.meshgrid(np.arange(WINDOW_CELLS), np.arange(WINDOW_CELLS),
                         indexing="ij")
    values = checker_pattern(cy.ravel(), cx.ravel()).reshape(
        WINDOW_CELLS, WINDOW_CELLS, 3)
    for iy in range(WINDOW_CELLS):
        y0 = int(ORIGIN_Y + PITCH_PX * iy)
        for ix in range(WINDOW_CELLS):
            x0 = int(ORIGIN_X + PITCH_PX * ix)
            for channel in range(3):
                planes[channel][y0:y0 + 8, x0:x0 + 8] = (
                    255 if values[iy, ix, channel] else 0)
    return tuple(planes)


def checker_placement(quality: float = 0.10, region_index: int = 0,
                      origin: tuple[int, int] = (0, 0),
                      extent: tuple[int, int, int, int] = (0, 0, WINDOW_CELLS,
                                                           WINDOW_CELLS),
                      frame_level: Fraction = Fraction(1)) -> Placement:
    height, width = extent[2] - extent[0], extent[3] - extent[1]
    cy, cx = np.meshgrid(np.arange(height), np.arange(width),
                         indexing="ij")
    local = np.stack((cy.ravel(), cx.ravel()), axis=1).astype(np.int64)
    return Placement(
        window_id=("cap0", 0, region_index, extent), capture_id="cap0",
        level_index=0, region_index=region_index, patch_ordinal=0, page=0,
        rot_k=0, page_origin_yx=origin,
        native_affine=lib_geometry.compose_to_native(
            (PITCH_PX, 0.0, EDGE_Y, 0.0, PITCH_PX, EDGE_X), frame_level),
        pitch_px=float(frame_level) * PITCH_PX, route="place",
        local_cells_yx=local,
        quality=quality)


def checker_lane(*placements: Placement,
                 frame_level: Fraction = Fraction(1)) -> Lane:
    return Lane(capture_id="cap0", ordinal=0, level_index=0, dpi=1200.0,
                ppc=Fraction(8), frame=frame_level,
                pitch_px_native=float(frame_level) * PITCH_PX,
                pitch_px_level=PITCH_PX,
                rasters=checker_raster(), placements=tuple(placements))


def checker_footprint(halo: int = 8) -> TileFootprint:
    cells_y = cells_x = 128
    ys = np.arange(0, 64 + halo, dtype=np.int64)
    xs = np.arange(0, 64 + halo, dtype=np.int64)
    gy, gx = np.meshgrid(ys, xs, indexing="ij")
    cells = np.stack((gy.ravel(), gx.ravel()), axis=1)
    in_tile = (cells[:, 0] < 64) & (cells[:, 1] < 64)
    return TileFootprint(page=0, ty=0, tx=0, halo_cells=halo,
                         page_cells_yx=cells, in_tile=in_tile,
                         cargo=np.ones(cells.shape[0], np.bool_),
                         page_shape_cells_yx=(cells_y, cells_x))


def crop_counter(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """Count the cuts that really happen: one `native_crop` per crop."""
    calls = [0]
    real = anchor.native_crop

    def counting(*args: Any, **kwargs: Any) -> Any:
        calls[0] += 1
        return real(*args, **kwargs)

    monkeypatch.setattr(anchor, "native_crop", counting)
    return calls


def same_blind(one: dict, two: dict) -> bool:
    """Blind rows equal field for field, arrays compared as arrays."""
    if one.keys() != two.keys():
        return False
    return all(_same_value(one[name], two[name]) for name in one)


def _same_value(one: Any, two: Any) -> bool:
    if isinstance(one, np.ndarray) or isinstance(two, np.ndarray):
        return np.array_equal(np.asarray(one), np.asarray(two))
    if isinstance(one, dict) and isinstance(two, dict):
        return same_blind(one, two)
    if isinstance(one, (list, tuple)) and isinstance(two, (list, tuple)):
        return (len(one) == len(two)
                and all(_same_value(a, b) for a, b in zip(one, two)))
    return bool(one == two)


# -------------------------------------------- the production field, offline
FIELD_TILES_YX = (37, 53)


def plane_field(delta_xy: tuple[float, float], *, page: int = 0,
                plane: int = 0, uncertainty: float = 0.4,
                ordinal: int = 17) -> Any:
    """A constant `holo.receiver.data.PlaneField` over FIELD_TILES_YX."""
    from holo.receiver import data
    delta = np.zeros(FIELD_TILES_YX + (2,), np.float64)
    delta[..., 0], delta[..., 1] = delta_xy
    return data.PlaneField(
        page=page, plane=plane, delta_dots_xy=delta,
        support=np.ones(FIELD_TILES_YX, np.float64),
        uncertainty_dots=np.full(FIELD_TILES_YX, float(uncertainty)),
        n_observations=int(np.prod(FIELD_TILES_YX)), n_captures=2,
        ordinal=int(ordinal))


# ----------------------------------------------------------- a ledger row

def make_row(ty: int, tx: int, stream: str = "Y", *, band: str = "live",
             verdict: str = VERDICT_OPEN, rules: tuple = (),
             rungs_by_rule: dict | None = None,
             certifying: tuple[str, str] | None = None,
             diag: dict | None = None,
             production: bool = False) -> LedgerRow:
    row = LedgerRow(page=0, ty=ty, tx=tx, stream_id=stream, esi=ty * 100 + tx,
                    covered=True, certified_by_production=production,
                    source="tiles/scan" if production else None,
                    band=band, band_any=band, neighbours_certified=3,
                    siblings_certified=("C",), known_cells_in_halo=1200,
                    n_discriminating_labels=13, production_attempts={"n": 1},
                    metadata_known=True)
    row.verdict = verdict
    rungs: dict = {}
    for rule in rules:
        entries = (rungs_by_rule or {}).get(rule, [("L0", verdict)])
        rungs[rule] = [
            {"rung": name, "verdict": value, "n_iters": 60,
             "unsat_at_exit": 0 if value == VERDICT_CERTIFIED else 17,
             "syndrome_ok": value == VERDICT_CERTIFIED,
             "posterior_summary": {"mean_abs_posterior": 4.5},
             "crc_consults_distinct": 1, "seconds": 0.1, "detail": {}}
            for name, value in entries]
    row.rungs = rungs
    if certifying is not None:
        row.certifying_rule, row.certifying_rung = certifying
        row.rungs["user_bits"] = np.zeros(8, np.uint8)
    row.diag = diag or {}
    row.generation = 0
    return row


# ------------------------------------------- one lane, evidence stubbed

class FakeLane:
    capture_id = "cap-a"
    level_index = 0
    lane_id = ("cap-a", 0)


class FakeInputs:
    def __init__(self, row: Any, geometry: Any) -> None:
        self.row = row
        self.geometry = geometry
        self.plane_fields: dict = {}
        # W8 B4: `blind_key` now builds the tile's sibling state from a
        # real (halo-0, certificate-free) frame, whose projection memo
        # lives in `inputs._cache`.
        self._cache: dict = {}


def stub_evidence(monkeypatch: pytest.MonkeyPatch,
                  llr_of: Callable[[str], np.ndarray], *,
                  blind_of: Callable[[str], dict] | None = None,
                  on_call: Callable[[str, dict], None] | None = None) -> None:
    """One lane (`FakeLane`) on every tile, and `evidence_for` per arm.

    `llr_of(arm)` is the arm's sequential LLR, every cell observed;
    `blind_of(arm)` its blind row (default `{"arm": arm}`).  `on_call(arm,
    knobs)` runs on every call, before the row is built: that is where a
    test records which arms were asked, or asserts on the knob bag the
    caller handed (a per-call law the stub itself would otherwise hide).
    """

    def fake_lanes(_inputs: Any, _page: int, _ty: int, _tx: int,
                   cover_fraction: float = 0.9) -> list[FakeLane]:
        return [FakeLane()]

    def fake_evidence(_inputs: Any, _certs: Any, key: tuple, lane: Any,
                      arm: str, *, halo_cells: int | None = None,
                      knobs: dict | None = None,
                      crop_memo: dict | None = None) -> Evidence:
        if on_call is not None:
            on_call(arm, knobs or {})
        values = np.asarray(llr_of(arm), np.float64)
        blind = {"arm": arm} if blind_of is None else blind_of(arm)
        return Evidence(key=key, lane=lane.lane_id, arm=arm,
                        llr_sequential=values,
                        observed=np.ones(values.size, bool), blind=blind)

    monkeypatch.setattr(sample_mod, "lanes_for_tile", fake_lanes)
    monkeypatch.setattr(arms_mod, "evidence_for", fake_evidence)


def reroll_world(monkeypatch: pytest.MonkeyPatch, *,
                 good_arm: str = "head+offset",
                 asked: list[str] | None = None) -> tuple[FakeInputs, Any]:
    """One lane: `good_arm`'s evidence is the frame, every other arm 0.

    `asked`, when given, collects the arm of every `evidence_for` call.
    """
    built = build_frame(R0850, key=(0, 12, 7, "C"), seed=5)
    row = row_of(R0850)
    inputs = FakeInputs(row, frame_mod.geometry_of(row))
    good = np.where(np.asarray(built.printed, np.uint8) > 0, 6.0, -6.0)
    noise = np.full(good.size, 0.0)
    stub_evidence(
        monkeypatch, lambda arm: good if arm == good_arm else noise,
        on_call=None if asked is None else
        (lambda arm, _knobs: asked.append(arm)))
    return inputs, built


#: The seed of the pixel harness's knob bag.
PIXEL_SEED = 20260906


def pixel_run(world: World, monkeypatch: pytest.MonkeyPatch, arm: str,
              knobs: dict, *, crop_memo: dict | None = None) -> Evidence:
    """`evidence_for` end to end on the synthetic page (B4's harness).

    The real row's tile (0, 0) footprint at the page's halo is the
    world's own box, so only `known_frame` is swapped — for the world's
    frame, which is the one consistent with its pixels.
    """
    row = row_of(R0850)
    inputs = FakeInputs(row, frame_mod.geometry_of(row))

    def fake_known_frame(_inputs: Any, _certs: Any, fp_: TileFootprint,
                         target: tuple, *, metadata_known: bool,
                         metadata_bit: int | None = None) -> KnownFrame:
        assert np.array_equal(fp_.page_cells_yx, world.fp.page_cells_yx)
        return dc_replace(world.frame, target=target)

    monkeypatch.setattr(arms_mod.frame_mod, "known_frame", fake_known_frame)
    return arms_mod.evidence_for(
        inputs, {}, (0, 0, 0, "C"), world.lane, arm, halo_cells=HALO,
        knobs={"seed": PIXEL_SEED, "ctx_mode": "none",
               "mix_scope_ladder": ("footprint",),
               "metadata_known": False, **knobs},
        crop_memo=crop_memo)


# ------------------ the stubbed driver (test_analyzer_progress.py's)

class _Capture:
    capture_id: str = "cap-a"
    dpi: int = 2400
    shape_px: tuple = (10, 10)


@dataclass
class FakeRun:
    """Just what `fixedpoint.run` reads off the inputs when every decision
    is stubbed: the header fields and the working certificates."""

    certificates: dict = field(default_factory=dict)
    format_ref: str = "fake"
    run_dir: str = "fake-run"
    captures: tuple = (_Capture(),)
    provenance: dict = field(default_factory=dict)
    tiles_yx: tuple = (4, 4)


def stubbed_driver(monkeypatch: pytest.MonkeyPatch, *, certify: set,
                   follow_ups: dict) -> None:
    """`blind_key` certifies the keys in `certify`; `_retarget` hands each
    fresh certificate its `follow_ups` (once); the metadata bit is 0."""

    def fake_blind_key(_inputs: Any, _certs: Any, key: tuple, _config: Any,
                       _exposure: Any, **_kw: Any) -> dict:
        out: dict = {"seconds": 0.0, "n_lanes": 1}
        if key in certify:
            out["user_bits"] = np.zeros(4, np.uint8)
            out["certifying_rule"] = "sum"
            out["certifying_rung"] = "L0"
        return out

    def fake_retarget(_inputs: Any, key: tuple, _certified: Any, _seen: Any,
                      _working: Any) -> list:
        return list(follow_ups.pop(key, ()))

    monkeypatch.setattr(fp, "blind_key", fake_blind_key)
    monkeypatch.setattr(fp, "_retarget", fake_retarget)
    monkeypatch.setattr(fp.inputs_mod, "metadata_bit",
                        lambda _inputs, _key: 0)


# --------------- the branch-wise frame (test_analyzer_calibrate.py's)

def synthetic_frame(n: int, seed: int, *, plane: int = 2,
                    cleanable_fraction: float = 0.6
                    ) -> tuple[KnownFrame, LaneFootprint, np.ndarray]:
    rng = np.random.default_rng(seed)
    side = int(np.ceil(np.sqrt(n)))
    cells = np.stack(np.meshgrid(np.arange(side), np.arange(side),
                                 indexing="ij"), axis=-1).reshape(-1, 2)[:n]
    bits = rng.integers(0, 2, (n, 3), dtype=np.uint8)
    known = np.zeros((n, 3), bool)
    known[rng.random(n) < 0.5, plane] = True
    siblings = rng.random(n) < cleanable_fraction
    for other in range(3):
        if other != plane:
            known[siblings, other] = True
    footprint = TileFootprint(page=0, ty=0, tx=0, halo_cells=0,
                              page_cells_yx=cells,
                              in_tile=np.ones(n, bool),
                              cargo=np.ones(n, bool),
                              page_shape_cells_yx=(side, side))
    frame = KnownFrame(
        bits=bits, known=known, furniture=np.zeros(n, bool),
        metadata_cell=None, regressors=known.all(axis=1),
        labels=known[:, plane],
        siblings=known[:, 0] & known[:, 1] if plane == 2 else siblings,
        n_discriminating=0, furniture_kind=None,
        target=(0, 0, 0, "Y"), detail={})
    lfp = LaneFootprint(lane=("cap", 0), tile=footprint,
                        observed=np.ones(n, bool),
                        owner_index=np.zeros(n, np.int32),
                        points_yx=np.zeros((n, 2)))
    return frame, lfp, cells


# ------------------- the two-lane world (test_analyzer_statecal.py's)

_TWO_LANE_KEY = (0, 5, 6, "C")


def _label_lane(capture: str, llr_seq: np.ndarray, rows: np.ndarray,
                label_llr: np.ndarray, values: np.ndarray,
                state: np.ndarray) -> Evidence:
    n = len(rows)
    blind = {
        "label_rows": np.asarray(rows, np.int64),
        "label_llr": np.asarray(label_llr, np.float64),
        "label_values": np.asarray(values, np.uint8),
        "label_discriminating": np.ones(n, bool),
        "label_state": np.asarray(state, np.int8),
        "heldout_logloss_select": 0.5}
    return Evidence(key=_TWO_LANE_KEY, lane=(capture, 3),
                    arm="subtract+offset",
                    llr_sequential=np.asarray(llr_seq, np.float64),
                    observed=np.ones(llr_seq.size, bool), blind=blind)


def two_lane_world(n_cells: int = 200, seed: int = 7
                   ) -> tuple[tuple[Evidence, Evidence], np.ndarray]:
    """Lane A carries state 3, lane B carries state 0 — and only those."""
    rng = np.random.default_rng(seed)
    n_labels = 300
    rows = np.arange(n_labels, dtype=np.int64)
    values = rng.integers(0, 2, n_labels, dtype=np.uint8)
    signal = 2.0 * values.astype(np.float64) - 1.0
    label_state = np.array([3] * 150 + [0] * 150, np.int8)
    strong = np.where(label_state == 3, 3.0, 0.15)
    weak = np.where(label_state == 3, 0.15, 3.0)
    seq_state = np.full(n_cells, np.int8(-1), np.int8)
    seq_state[:100] = 3
    seq_state[100:180] = 0
    lane_a = _label_lane("aaaaaaaaaaaa", rng.normal(0.0, 1.0, n_cells), rows,
                         strong * signal + rng.normal(0.0, 1.0, n_labels),
                         values, label_state)
    lane_b = _label_lane("bbbbbbbbbbbb", rng.normal(0.0, 1.0, n_cells), rows,
                         weak * signal + rng.normal(0.0, 1.0, n_labels),
                         values, label_state)
    return (lane_a, lane_b), seq_state
