"""The schedule gate (2026-11-23, STEP-TERMS-PLAN section 1, "The schedule gate"): pass 1's own
verdict on a schedule (`holo.sawtooth.detect._axis.suspect_axis`), the library's two keywords of
`measure_profile`, and the measurement's policy on it (`holo.sawtooth.measure`): the lines only on
an axis with a schedule, the strong-track barrier after pass 2, the joints of every axis pass 2
reads (2026-11-27, the owner: the scanner's joints are read whether or not the print drops lines;
SAWTOOTH-TRUTH-2026-11-27 section 3.5), merged across regions where two that cover a joint's
position must agree and one alone stands, and the verdict in the file (`convert.file_of`).

Fast: the verdict's arithmetic on synthetic band records (`run_bands` replaced), the keywords on a
small page, the barrier and the agreement on synthetic profiles.  The gate on the planted
synthetic rasters is test_detect's (a schedule where lines are planted and none elsewhere, a gated
region read as the ungated detector, no pass 2 on a clean raster, a forced schedule refused by the
barrier).  The pane's text line of the verdict stays with the pane (the receiver's
test_h3_diag_steps, since 2026-11-26).

Slow (`HOLO3_RUN_SLOW_TESTS=1`): the verdict table on the stepped fixtures' EXCERPTS (the
receiver's `_h3_sims_steps`, THE EXCERPTS; the owner's answer of 2026-11-24,
docs/reviews/step-terms-tests-2026-11-24/PLAN.md section 8), one excerpt per fixture class,
through the measurement and the file (`measure.measure_capture`, `convert.file_of`) with the
excerpt as the capture and one region over the page (a platen: one a scrap, from its list), never
through intake, the survey or the engine; one class per base, its excerpt group from the render
cache (`_h3_steps_support.steps_group`).  On the same run, every line the file holds sits at a
printed line's END (`LINE_END_TOL_PX`, or one cell before it), and the file's joints against the
planted ones are the measured table `EXCERPT_JOINTS`.

PIN LEDGER -- one `assert_measured` pin, the table `EXCERPT_JOINTS` (planted, found and false joints
per scan axis of each excerpt).  2026-11-27: first measured, when the joints came to be read on
every axis pass 2 reads and merged on the regions that cover them (SAWTOOTH-TRUTH-2026-11-27
section 3.5); the numbers, and what stood before, are in the comment above the table.
2026-11-27, later: the table does not move when the acceptance of a scan-frame joint goes (a
candidate written only where 0.3 of the bands with field read it within half a cell of its median
place and within the step tolerance of its median step).  It had refused none of the 200
scan-frame candidates of the simulated pages, so no simulated page shows what it did on a real
one: on the owner's page 7 at 2400 dpi it refused two of the 9 column joints the detector wrote
before it (scan x 11,932 and 18,838; the lab's list has joints at 11,930 and 18,844), 43 of 169
and 53 of 199 bands counting, because a real joint's step reads with about 0.6 px of scatter about
3.3 px from band to band against a tolerance of 0.50 px; with it gone the file is byte for byte
the one written before it.  The fast test of that case is test_detect's
`test_a_joint_whose_step_scatters_from_band_to_band_is_written`.
"""
from __future__ import annotations

import copy
import dataclasses
import hashlib

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.lib.sawtooth_file import CaptureEntry, Declared
from holo.receiver.tests import _h3_sims_steps, _h3_support
from holo.receiver.tests import _h3_steps_support as support
from holo.sawtooth import convert, measure
from holo.sawtooth import detect as step_terms
from holo.sawtooth.detect import _axis, _profile
from holo.sawtooth.detect import _params as P
from holo.sawtooth.tests import _detect_support


# ----------------------------------------------------------------- the verdict on band records

def _bands(ratios, pitch: float = 8.0, contrast: float = 80.0) -> list[dict]:
    """Pass-1 band records as `_band.band_job` writes them, the plain line at ratio x pitch."""
    return [dict(pitch=pitch, f0_blind_pitch=pitch * r, mirror_ratio=0.6, f0_contrast=contrast)
            for r in ratios]


def _suspect(monkeypatch, records, shape=(2048, 2048), k: int = 2) -> dict:
    monkeypatch.setattr(_axis, "run_bands", lambda *args, **kwargs: records)
    return _axis.suspect_axis((np.zeros(shape, np.float32),), "rows", k)


def test_a_consistent_shift_of_two_percent_is_a_schedule(monkeypatch):
    rec = _suspect(monkeypatch, _bands([1.020, 1.021, 1.019, 1.020] * 3))
    assert rec["verdict"] == step_terms.VERDICT_SCHEDULE and rec["measured"]
    assert rec["ratio_median"] == pytest.approx(1.020) and rec["ratio_mad"] < 0.002
    assert rec["shift_median"] == pytest.approx(0.020) and rec["bands"] == 12
    assert rec["pitch"] == 8.0 and rec["reason"].startswith("a schedule: ")


def test_a_k2_axis_whose_bands_read_both_sides_of_the_mirror_is_a_schedule(monkeypatch):
    """For k = 2 the plain line is the mean lattice's or its mirror's band by band (page 7 of
    e049, 2400 dpi, the row's region 0 rows: median 0.9991, spread 0.0345 unfolded): the fold
    reads one shift."""
    rec = _suspect(monkeypatch, _bands([1.022, 0.978, 1.023, 0.979, 1.021, 0.977] * 2))
    assert abs(rec["ratio_median"] - 1.0) < 0.01 and rec["ratio_mad"] > 0.02
    assert rec["shift_median"] == pytest.approx(0.022, abs=1e-3) and rec["shift_mad"] < 0.002
    assert rec["verdict"] == step_terms.VERDICT_SCHEDULE


def test_a_k3_axis_scattered_symmetrically_about_one_carries_no_schedule(monkeypatch):
    """The fold is k = 2's alone (review of 2026-11-23): ratios 1 + N(0, s) at s about 0.016,
    folded, would read a shift of 0.0135 at a spread of 0.0096 and pass both bounds; at k = 3
    they are read as they are, median 1.000, and carry no schedule.  The same bands at k = 2
    fold to a schedule (the mirror pair's reading), which is the difference pinned."""
    offsets = (0.004, 0.008, 0.011, 0.016, 0.021, 0.028)
    ratios = [1 + sign * e for e in offsets for sign in (1, -1)]
    rec = _suspect(monkeypatch, _bands(ratios), k=3)
    assert not rec["folded"] and rec["shift_median"] == pytest.approx(0.0, abs=1e-12)
    assert rec["shift_mad"] == rec["ratio_mad"] and rec["verdict"] == step_terms.VERDICT_NONE
    folded = _suspect(monkeypatch, _bands(ratios), k=2)
    assert folded["folded"] and folded["shift_median"] == pytest.approx(0.0135)
    assert folded["verdict"] == step_terms.VERDICT_SCHEDULE


def test_a_k3_axis_whose_bands_read_under_one_is_a_schedule_unfolded(monkeypatch):
    """A ratio under one is read as it is at k = 3, so 0.98 is a shift of 0.02 and a schedule,
    with no mirror fold.  (The docstring said repeated lines read under one, steps-k-gain-mixed,
    2026-11-23; its excerpt read through the row's job reads 1.0115 and 1.0117, over one, and
    steps-k-reg31's losses 0.9892 and 0.9893, under it, 2026-11-24: the direction is the
    schedule's, the law the unfolded reading on either side.)"""
    rec = _suspect(monkeypatch, _bands([0.980, 0.981, 0.979, 0.980] * 3), k=3)
    assert not rec["folded"] and rec["ratio_median"] == pytest.approx(0.980)
    assert rec["shift_median"] == pytest.approx(0.020) and rec["shift_mad"] == rec["ratio_mad"]
    assert rec["verdict"] == step_terms.VERDICT_SCHEDULE


def test_a_lattice_at_the_device_pitch_carries_no_schedule(monkeypatch):
    rec = _suspect(monkeypatch, _bands([1.000, 1.0004, 0.9997, 1.0002] * 3))
    assert rec["verdict"] == step_terms.VERDICT_NONE and rec["measured"]
    assert rec["reason"].startswith("no schedule: ") and "under 0.01" in rec["reason"]


def test_ratios_scattered_from_0_7_to_1_1_carry_no_schedule(monkeypatch):
    """A healthy scrap (the cut sheets, 2026-11-23): its bands read anything, the median near one
    or not, the spread far over SCHEDULE_MAX_MAD."""
    ratios = [0.70, 0.78, 0.86, 0.93, 0.99, 0.995, 0.995, 1.00, 1.03, 1.06, 1.08, 1.10]
    rec = _suspect(monkeypatch, _bands(ratios))
    assert rec["ratio_median"] == pytest.approx(0.995)
    assert rec["shift_mad"] > P.SCHEDULE_MAX_MAD and rec["verdict"] == step_terms.VERDICT_NONE
    assert "the spread over" in rec["reason"]


@pytest.mark.parametrize("case", ["smaller than a band", "no field", "pitch range", "contrast",
                                  "departure"])
def test_pass_1_s_refusals_pass_through_as_its_reasons(monkeypatch, case):
    records, shape = _bands([1.02] * 12), (2048, 2048)
    if case == "smaller than a band":
        shape = (200, 2048)
    elif case == "no field":
        records = [dict(empty=True)] * 12
    elif case == "pitch range":
        records = _bands([1.02] * 12, pitch=30.0)
    elif case == "contrast":
        records = _bands([1.02] * 12, contrast=4.0)
    else:
        records = _bands([1.20] * 12)
    rec = _suspect(monkeypatch, records, shape)
    want = {"smaller than a band": "smaller than a pass-1 band",
            "no field": "no pass-1 band holds a lattice field",
            "pitch range": "outside the detector's range", "contrast": "no lattice line",
            "departure": "does not hold the lattice's phase"}[case]
    assert rec["verdict"] == step_terms.VERDICT_REFUSED and not rec["measured"]
    assert want in rec["reason"] and rec["notes"][-1] == f"rows: not measured: {rec['reason']}"
    full = _axis.analyse_axis((np.zeros(shape, np.float32),), "rows", 2)
    assert (full["measured"], full["reason"], full["notes"]) == (
        False, rec["reason"], rec["notes"])


# ------------------------------------------------------------------- the library's keywords

def test_measure_profile_s_schedule_only_keyword_and_suspect_axis():
    # `suspicion_only`, a door only tests passed, left `measure_profile` on 2026-11-24 (the owner:
    # production code exists for production); pass 1 alone is `suspect_axis` per axis.
    rng = np.random.default_rng(20261123)
    page = np.kron(rng.random((96, 96)) < 0.5, np.ones((6, 6))).astype(np.float32) * 180 + 40
    verdicts = {axis: step_terms.suspect_axis((page,), axis, 3) for axis in step_terms.AXES}
    assert set(verdicts) == set(step_terms.AXES)
    assert {rec["verdict"] for rec in verdicts.values()} == {step_terms.VERDICT_NONE}
    gated = step_terms.measure_profile((page,), 3, schedule_only=True)
    default = step_terms.measure_profile((page,), 3)
    assert default.suspicion == {} and set(gated.suspicion) == set(step_terms.AXES)
    for name in step_terms.AXES:
        # pass 2 runs on an axis with no schedule too, for its joints (2026-11-27); its lines go
        axis = gated.axis(name)
        assert axis.measured and axis.reason == "" and axis.lines == ()
        assert axis.joints == default.axis(name).joints == ()
        assert axis.device_pitch_px == default.axis(name).device_pitch_px
        assert axis.notes[-1].startswith(f"{name}: {gated.suspicion[name]['reason']}"), (
            "the verdict in the notes")
        assert gated.suspicion[name]["strong_dropped_tracks"] is not None, "pass 2 ran"
        assert gated.suspicion[name]["verdict"] == verdicts[name]["verdict"]
    k1 = step_terms.measure_profile((page,), 1)
    assert not k1.measured and "k = 1" in k1.reason
    assert not k1.rows.measured and not k1.cols.measured


def test_an_axis_with_no_schedule_pass_2_cannot_measure_keeps_pass_1_s_record(monkeypatch):
    """An axis pass 1 measures with no schedule, on which pass 2 measures nothing (its bands made
    to hold no lattice field, `_axis.run_bands` at the global pitch replaced): the gate writes it
    from pass 1 alone, as before pass 2 ran on such an axis for its joints (main 19fd75c4's
    `gated_axis`): measured, no reason, pass 1's pitch, line pitch, mirror ratio and its offset,
    the verdict as `net_reason` and in the notes, no line and no joint, no field read.  Pass 1's
    record is the gate's own (`suspicion`, the record pass 1 returned, which `pass1_axis` reads).
    Until 2026-11-27's fix the axis came back not measured with no pitch, which the file wrote
    'refused'."""
    rng = np.random.default_rng(20261127)
    page = np.kron(rng.random((96, 96)) < 0.5, np.ones((6, 6))).astype(np.float32) * 180 + 40
    real = _axis.run_bands

    def no_pass_2_field(planes, axis, bands, k, p_global=None, *args, **kwargs):
        if p_global is None:
            return real(planes, axis, bands, k, p_global, *args, **kwargs)
        return [dict(empty=True) for _band in bands]
    monkeypatch.setattr(_axis, "run_bands", no_pass_2_field)
    gated = step_terms.measure_profile((page,), 3, schedule_only=True)
    assert gated.measured, gated.reason
    for name in step_terms.AXES:
        rec, axis = gated.suspicion[name], gated.axis(name)
        assert rec["verdict"] == step_terms.VERDICT_NONE and rec["measured"]
        f0 = float(np.median(rec["f0_bands"]))
        assert (axis.measured, axis.reason, axis.device_pitch_px, axis.line_pitch_px) == (
            True, "", rec["pitch"], f0)
        assert axis.mirror_ratio == float(np.median(rec["mirror_bands"]))
        assert axis.net_offset == f0 / rec["pitch"] - 1 and axis.net_reason == rec["reason"]
        assert (axis.pass1_pitches, axis.pass1_line_pitches, axis.pass1_mirror_ratios) == (
            tuple(rec["pitch_bands"]), tuple(rec["f0_bands"]), tuple(rec["mirror_bands"]))
        assert axis.lines == () and axis.joints == () and axis.n_field == 0
        assert all(np.isnan(axis.field_px)) and np.isnan(axis.device_pitch_segments_px)
        assert axis.notes[-1].startswith(f"{name}: {rec['reason']}"), "the verdict in the notes"
        assert rec["strong_dropped_tracks"] is None


# ------------------------------------------------------------- the barrier and the agreement

def test_the_barrier_bars_only_the_lines_of_an_axis_with_too_few_strong_tracks():
    """An axis with enough strong dropped tracks is kept as it is; one under the bound loses its
    lines and keeps its joints (2026-11-27: until then it lost both)."""
    rows = _detect_support.axis_with_joints("rows", 8.0, ((100.0, 1, 20),))
    cols = dataclasses.replace(_detect_support.axis_with_joints("cols", 8.0, ((300.0, 1, 20),)),
                               lines=(_detect_support.rule_line(1, "content", axis="cols"),))
    profile = dataclasses.replace(_detect_support.region_profile(rows, cols), suspicion={
        "rows": dict(verdict=step_terms.VERDICT_SCHEDULE, strong_dropped_tracks=3),
        "cols": dict(verdict=step_terms.VERDICT_SCHEDULE, strong_dropped_tracks=2)})
    held = measure.confirmed(profile)
    assert held.rows is profile.rows and held.cols.lines == () and held.cols.measured
    assert held.cols.joints == profile.cols.joints and len(held.cols.joints) == 1
    assert held.suspicion["cols"]["verdict"] == step_terms.VERDICT_UNCONFIRMED
    assert "2 strong dropped tracks" in held.cols.notes[-1]
    ungated = dataclasses.replace(profile, suspicion={})
    assert measure.confirmed(ungated) is ungated, "a profile with no verdict is kept"


def _gated(rows, cols, rows_verdict, cols_verdict):
    return dataclasses.replace(_detect_support.region_profile(rows, cols), suspicion={
        "rows": dict(verdict=rows_verdict, ratio_median=1.0, shift_median=0.0, shift_mad=0.0),
        "cols": dict(verdict=cols_verdict, ratio_median=1.02, shift_median=0.02, shift_mad=0.001)})


def test_a_joint_one_region_alone_covers_stands_and_two_that_cover_it_must_agree():
    """THE AGREEMENT (`measure.capture_joints`, `measure.covers`; 2026-11-27, SAWTOOTH-TRUTH-
    2026-11-27 section 3.5): two regions side by side across the columns' scan x, each read a
    schedule and covering its own field, keep each one's own joints (until then a joint needed two
    regions wherever two regions read a schedule, so these two lost all three joints); two regions
    over one field keep a joint only where both read it within a cell, at the reading measured in
    more bands (as before); a field covers a position only with the detector's edge guard taken
    off; and a region covers whatever its verdict (a region read no schedule that covers a joint
    and does not read it drops it; until then it counted for nothing).  The merge of readings no
    field covers, the profiles carrying none, is test_measure's."""
    none = _profile._empty_axis("rows", "", ())

    def region(joints, field, verdict=step_terms.VERDICT_SCHEDULE):
        return _gated(none, _detect_support.axis_with_joints("cols", 8.0, joints, field),
                      step_terms.VERDICT_NONE, verdict)
    a = region(((100.0, 1, 20), (900.0, 1, 30)), (0.0, 1000.0))
    b = region(((1500.0, 1, 40),), (1000.0, 2000.0))
    side = measure.capture_joints(((0, a), (1, b)), "cols")
    assert [joint.position_px for joint in side] == [100.0, 900.0, 1500.0]
    c = region(((104.0, 1, 40), (1500.0, 1, 5)), (0.0, 2000.0))
    d = region(((100.0, 1, 20), (900.0, 1, 30)), (0.0, 2000.0))
    stacked = measure.capture_joints(((0, d), (1, c)), "cols")
    assert [joint.position_px for joint in stacked] == [104.0], "read by both, the merge's pick"
    edge = P.EDGE_GUARD_CELLS * 8.0
    short = region((), (850.0, 900.0 + edge - 0.5), step_terms.VERDICT_NONE)
    reaching = region((), (850.0, 900.0 + edge), step_terms.VERDICT_NONE)
    assert not measure.covers(short, "cols", 900.0) and measure.covers(reaching, "cols", 900.0)
    assert [joint.position_px for joint in measure.capture_joints(
        ((0, a), (2, short)), "cols")] == [100.0, 900.0]
    assert [joint.position_px for joint in measure.capture_joints(
        ((0, a), (2, reaching)), "cols")] == [100.0]
    unread = dataclasses.replace(reaching, cols=dataclasses.replace(reaching.cols,
                                                                    measured=False))
    assert not measure.covers(unread, "cols", 900.0)


# ------------------------------------------- the verdict table on the excerpts (the slow lane)

S_, N_ = step_terms.VERDICT_SCHEDULE, step_terms.VERDICT_NONE
#: The gate's verdict (rows, cols) on each fixture class's excerpt, on every region, through the
#: row's job, measured 2026-11-24 (the excerpts at 256 cells, P's at 384; the shift per axis):
#: k = 3 regular (0.0108, 0.0107), irregular with every third line two dots (rows 0.0185; the
#: whole page's rows read 0.0049, the expected miss of 2026-11-23, which the excerpt's eleven
#: lines do not reproduce), tilted (0.0108, 0.0107), S alone at k = 3 (0.0036, 0.0039); k = 2
#: losses (0.0167, 0.0167), gains on the columns (0.0207, 0.0135), S alone at k = 2, every joint
#: half a cell (0.0040, 0.0028), the scraps, four regions (0.0165 to 0.0169); colour, D and S
#: after the turn, d = 2 on the page columns: the scan rows read 0.0062, the EXPECTED MISS
#: (`_params`, "the schedule gate", what it cannot see: the two-dot losses step the one-dot
#: gains' phase), the columns 0.0140.  Every axis read a schedule passes the barrier.  k = 3
#: repeated lines on the rows and mixed signs on the columns, steps-k-gain-mixed, the only k = 3
#: gain fixture, its own row since 2026-11-24 (SUITE-AUDIT-2026-11 section 10.6 item 5; it was
#: held by steps-k-reg31, losses only, until then): (0.0115, 0.0117), ratios 1.0115 and 1.0117.
EXCERPT_VERDICTS: dict[str, tuple[str, str]] = {
    "steps-k-reg31": (S_, S_), "steps-k-irr-d2": (S_, N_), "steps-k-reg31-tilt": (S_, S_),
    "steps-k-joints": (N_, N_), "steps-k-gain-mixed": (S_, S_),
    "steps-p-reg31": (S_, S_), "steps-p-irr-gain": (S_, S_), "steps-p-joints-half": (N_, N_),
    "steps-p-confetti": (S_, S_),
    "steps-color-ds-rot1": (N_, S_),
}
#: Every other stepped fixture, with the excerpt of its class, whose law holds it: the same k and
#: kind of schedule, of tilt or of platen.  steps-c2-ds-rot3 has none: pass 1 refuses both its
#: axes at its 3 px dot gain (ratio medians 0.74 and 0.73, 2026-11-23), the refusal records above
#: and test_h3_step_terms' gained raster per commit, its group built whole by test_h3_sims_steps.
#: Its base has no excerpt (`_h3_sims_steps.EXCERPT_TILES` cuts k, color and p only, and
#: EXCERPT_SHA256 freezes no c2 artefact), so no row of the table reads its refusal on a render
#: (2026-11-24: an excerpt of the c2 base would be a new frozen stimulus).
REPRESENTED_BY: dict[str, str | None] = {
    "steps-p-mixed-1axis": "steps-p-irr-gain",
    "steps-p-reg31-tilt": "steps-k-reg31-tilt", "steps-color-ds-rot1-tilt": "steps-k-reg31-tilt",
    "steps-color-confetti": "steps-p-confetti", "steps-c2-ds-rot3": None,
}


def test_every_stepped_fixture_has_its_class_s_excerpt_read():
    names = {fixture.name for fixture in _h3_sims_steps.FIXTURES}
    assert set(EXCERPT_VERDICTS) | set(REPRESENTED_BY) == names
    assert not set(EXCERPT_VERDICTS) & set(REPRESENTED_BY)
    assert set(REPRESENTED_BY.values()) - {None} <= set(EXCERPT_VERDICTS)
    assert {_h3_sims_steps.FIXTURES_BY_NAME[name].base for name in EXCERPT_VERDICTS} <= set(
        _h3_sims_steps.EXCERPT_TILES)


def _regions(lst: dict, shape_hw: tuple[int, int]) -> tuple[data.Region, ...]:
    """One region over the page, or one a scrap of a platen (its list's cut and paste)."""
    def region(index, origin, extent):
        return data.Region("c", index, tuple(origin), 8, np.zeros((1, 1), bool),
                           tuple(int(v) for v in extent), 1.0, 1.0)
    if "scraps" not in lst:
        return (region(0, (0, 0), shape_hw),)
    out = []
    for index, scrap in enumerate(lst["scraps"]):
        (y0, y1), (x0, x1) = scrap["cut_y_px"], scrap["cut_x_px"]
        extent = (y1 - y0, x1 - x0) if scrap["rot_k"] % 2 == 0 else (x1 - x0, y1 - y0)
        out.append(region(index, scrap["platen_yx"], extent))
    return tuple(out)


#: The file's line END against the printed one, by centre (the old test_h3_steps_row.py:195 law on
#: the rendered steps-k-reg31 page, the port's recorded limits: at the END to 0.05 px, or one
#: whole cell before it; it left every lane with that test on 2026-11-24 and is back here).  The
#: printed END is taken at the file line's own cross positions, so a tilted line is compared
#: point by point.  Measured 2026-11-24 on the excerpts, the worst line per fixture: k-reg31
#: 0.0229 px (8 lines), k-gain-mixed 0.0125 (10), k-irr-d2 0.0136 (4), k-reg31-tilt 0.0209 (16),
#: p-reg31 0.0016 (1), p-irr-gain 0.0000 (1); the others hold no line.
LINE_END_TOL_PX: float = 0.05


#: The file's joints against the planted ones on each excerpt, per scan axis (rows, cols):
#: (planted, found within half a cell of a planted joint's position, written where none is
#: planted), the planted from the excerpt's list (`row_joints` and `joints`, native px by
#: centre; half a cell is test_detect's JOINT_PLACE_CELLS, compare.py's rule).  Measured
#: 2026-11-27, when the joints came to be read on every axis pass 2 reads and merged on the
#: regions that cover them (SAWTOOTH-TRUTH-2026-11-27 section 3.5).  Before, on the same
#: excerpts: steps-k-joints ((4, 0, 0), (4, 0, 0)), steps-p-joints-half ((4, 0, 0), (3, 0, 0))
#: (their axes read no schedule, so pass 2 never ran), steps-color-ds-rot1's rows (2, 0, 0) (the
#: same), every other entry as now.  The false joints are printed lines the detector reads fixed
#: in the scan frame on a lattice square to the scanner (the excerpts are untilted, and the tilted
#: one holds none), where a whole-dot joint and a dropped line are one step: the blind detector
#: cannot tell them apart, and a joint it misses there it reads as a dropped line, which the gate
#: drops on an axis with no schedule (steps-k-joints' whole page, 2026-11-27: of its 7 row and 6
#: column joints, 2 and 3 read so, 2 rows outside the field).
EXCERPT_JOINTS: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "steps-k-reg31": ((0, 0, 2), (0, 0, 6)), "steps-k-irr-d2": ((0, 0, 7), (0, 0, 0)),
    "steps-k-reg31-tilt": ((0, 0, 0), (0, 0, 0)), "steps-k-joints": ((4, 1, 0), (4, 0, 0)),
    "steps-k-gain-mixed": ((0, 0, 3), (0, 0, 5)),
    "steps-p-reg31": ((0, 0, 12), (0, 0, 12)), "steps-p-irr-gain": ((0, 0, 15), (0, 0, 10)),
    "steps-p-joints-half": ((4, 3, 0), (3, 2, 0)), "steps-p-confetti": ((0, 0, 5), (0, 0, 0)),
    "steps-color-ds-rot1": ((2, 1, 8), (3, 3, 7)),
}


def _joint_score(file, printed: dict, cell_px: float) -> tuple[tuple[int, int, int], ...]:
    """(planted, found, false) per scan axis, rows then columns (`EXCERPT_JOINTS`)."""
    out = []
    for axis_name, key, at in (("rows", "row_joints", "y_px"), ("cols", "joints", "x_px")):
        planted = [float(joint[at]) for joint in (printed.get(key) or {}).get("lines", [])]
        found = [float(joint.position_px) for joint in getattr(file, f"joints_{axis_name}")]
        near = [[abs(x - y) <= cell_px / 2 for y in planted] for x in found]
        out.append((len(planted), sum(1 for i in range(len(planted))
                                      if any(row[i] for row in near)),
                    sum(1 for row in near if not any(row))))
    return tuple(out)


def _end_off_px(points: np.ndarray, printed: list[np.ndarray], cell_px: float) -> float:
    """One file line's distance to the nearest printed END (`LINE_END_TOL_PX`): per printed line
    the median of the file's ENDs less the printed END interpolated at the file's cross
    positions, at place or one cell before; infinite where nothing is printed on the axis."""
    points = np.asarray(points, np.float64)
    offs = [float(np.median(points[:, 1] - np.interp(points[:, 0], line[:, 0], line[:, 1])))
            for line in printed]
    return min((min(abs(off), abs(off + cell_px)) for off in offs), default=float("inf"))


def _excerpt_job(group, name: str, monkeypatch):
    """One excerpt through the measurement and the file: the planes as intake hands them (r, g, b
    or the grey plane), its regions, the base's k and cell pitch; with the pass-2 calls and the
    measurement's own pass-1 records, one {axis: record} per region in the regions' order (the
    bands run serially, so the measurement reads region by region and axis by axis; 2026-11-24,
    the whole-lane review: these stand in for a third pass 1 per region and axis on the
    reference)."""
    import tifffile

    fixture = _h3_sims_steps.FIXTURES_BY_NAME[name]
    base = _h3_sims_steps.BASES[fixture.base]
    image = tifffile.imread(group / fixture.tiff_name)
    planes = (tuple(np.ascontiguousarray(image[:, :, c]) for c in range(3)) if image.ndim == 3
              else (image,))
    regions = _regions(_h3_sims_steps.load_lines(group, name), image.shape[:2])
    calls, real = [], _axis.run_bands
    pass_1: list[tuple[str, dict]] = []
    real_pass_1 = _profile.suspect_axis

    def counted(planes_, axis, bands, k, p_global=None, *args, **kwargs):
        if p_global is not None:
            calls.append(axis)
        return real(planes_, axis, bands, k, p_global, *args, **kwargs)

    def recorded(planes_, axis, k, *args, **kwargs):
        record = real_pass_1(planes_, axis, k, *args, **kwargs)
        pass_1.append((axis, copy.deepcopy(record)))
        return record
    monkeypatch.setattr(_axis, "run_bands", counted)
    monkeypatch.setattr(_profile, "suspect_axis", recorded)
    cell_px = float(base.k * base.px_per_dot)
    parts = measure.measure_capture(planes, regions, base.k, cell_px)
    monkeypatch.undo()
    n_axes = len(step_terms.AXES)
    assert [axis for axis, _record in pass_1] == list(step_terms.AXES) * len(regions)
    suspicion = tuple(dict(pass_1[start:start + n_axes])
                      for start in range(0, len(pass_1), n_axes))
    return (planes, image, regions, base, set(calls), suspicion,
            _file(name, image, base, parts, regions))


def _file(name: str, image: np.ndarray, base, parts: measure.Parts, regions: tuple):
    """The excerpt's file from its regions' profiles (`convert.file_of`)."""
    return convert.file_of(
        parts, regions,
        CaptureEntry(hashlib.sha256(name.encode()).hexdigest(), tuple(image.shape[:2]),
                     1 if image.ndim == 2 else int(image.shape[2]), name),
        Declared(float(base.dpi), False, "", int(base.k), float(base.k * base.px_per_dot)))


def _ungated(planes, regions, k: int) -> measure.Parts:
    """Every region's profile read by the detector alone, with no gate and no barrier."""
    shape = planes[0].shape
    out = []
    for region in regions:
        y0, y1, x0, x1 = measure.region_box(region, shape)
        out.append((int(region.region_index), step_terms.measure_profile(
            tuple(plane[y0:y1, x0:x1] for plane in planes), k, origin_yx=(y0, x0))))
    return tuple(out)


@pytest.fixture(scope="class")
def excerpt(request, tmp_path_factory):
    """The class's base's excerpt group, from the render cache."""
    _h3_support.skip_unless_slow_lane("the stepped excerpts through the measurement")
    support.skip_without_producers()
    return support.steps_group(request.cls.BASE, tmp_path_factory.mktemp("excerpt"), excerpt=True)


def pytest_generate_tests(metafunc):
    """Each excerpt class runs the excerpts of its base."""
    if metafunc.cls is not None and issubclass(metafunc.cls, _Excerpts):
        metafunc.parametrize("name", [name for name in EXCERPT_VERDICTS if
                                      _h3_sims_steps.FIXTURES_BY_NAME[name].base
                                      == metafunc.cls.BASE])


class _Excerpts:
    BASE = ""

    def test_the_gate_reads_the_class_s_verdict_on_its_excerpt(self, name, excerpt, monkeypatch):
        """Through the measurement: every region's verdict on each axis is the table's and pass 2
        runs on every axis pass 1 measures (2026-11-27; on the axes read a schedule only until
        then); where the ungated reference is built, the file's joints on every axis are exactly
        the ungated detector's (its profiles given pass 1's verdicts, so the joints' agreement
        across regions is the same on both sides; on a fixture with no schedule and no printed
        line that law is test_detect's on `quarter_joints`, and the joints there are
        `EXCERPT_JOINTS`); an axis with a schedule carries exactly the ungated detector's lines,
        and where no axis reads none the file is the ungated one entry for entry (the stepped K
        render's law of 2026-11-23, here on steps-k-reg31's excerpt); an axis with no schedule
        carries no line, and where its fixture prints lines there the ungated detector reads
        them, the miss visible.  Every line the file holds sits at a printed line's END
        (`LINE_END_TOL_PX`, or one whole cell before it), and its joints against the planted ones
        are `EXCERPT_JOINTS`."""
        planes, image, regions, base, passed, pass_1, file = _excerpt_job(excerpt, name,
                                                                          monkeypatch)
        printed = _h3_sims_steps.load_lines(excerpt, name)
        wants = dict(zip(step_terms.AXES, EXCERPT_VERDICTS[name]))
        cell_px = float(base.k * base.px_per_dot)
        # the ungated reference, built only where an assertion reads its lines: an axis read a
        # schedule, or one read none whose fixture prints lines (2026-11-24, the whole-lane review:
        # on the (N, N) fixtures, which print none, it was paid for no law of its own; 2026-11-27,
        # the joints' equality there held once in the fast lane instead)
        plain, reference = [], None
        if any(want == S_ or printed[axis_name]["count"] for axis_name, want in wants.items()):
            for (index, profile), verdicts in zip(_ungated(planes, regions, base.k), pass_1):
                held = measure.held_to_declared(profile, cell_px)
                plain.append((index, dataclasses.replace(held, suspicion=verdicts)))
            reference = _file(name, image, base, tuple(plain), regions)
        assert passed == {axis for axis in step_terms.AXES
                          if any(record[axis]["measured"] for record in pass_1)}
        for axis_name, want in wants.items():
            entries = [getattr(region, axis_name) for region in file.regions]
            assert [entry.verdict for entry in entries] == [want] * len(regions), (
                axis_name, [entry.verdict for entry in entries])
            if reference is not None:
                assert getattr(file, f"joints_{axis_name}") == getattr(
                    reference, f"joints_{axis_name}"), axis_name
            if want == N_:
                assert all(entry.measured and entry.lines == () for entry in entries)
                assert all(record[axis_name]["shift_median"] < P.SCHEDULE_MIN_DEPARTURE
                           for record in pass_1)
                if printed[axis_name]["count"]:
                    assert any(profile.axis(axis_name).lines for _index, profile in plain), (
                        "the ungated detector reads the lines the gate misses")
            else:
                assert entries == [getattr(region, axis_name)
                                   for region in reference.regions], axis_name
                assert any(profile.axis(axis_name).lines or profile.axis(axis_name).joints
                           for _index, profile in plain), "the regions read steps on the axis"
        if N_ not in wants.values():
            assert file == reference
        for axis_name in step_terms.AXES:
            lines = [np.asarray(line["points"], np.float64)
                     for line in printed[axis_name]["lines"]]
            offs = [_end_off_px(line.polyline, lines, cell_px)
                    for region in file.regions for line in getattr(region, axis_name).lines]
            assert all(off <= LINE_END_TOL_PX for off in offs), (axis_name, offs)
        _h3_support.assert_measured(f"{name}: the file's joints against the planted ones",
                                    _joint_score(file, printed, cell_px), EXCERPT_JOINTS[name])


class TestKExcerpts(_Excerpts):
    BASE = "k"


class TestPExcerpts(_Excerpts):
    BASE = "p"


class TestColourExcerpts(_Excerpts):
    BASE = "color"
