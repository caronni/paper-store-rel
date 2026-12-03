"""The detector's profile as the sawtooth file (`holo.sawtooth.convert`, SAWTOOTH-SPLIT-2026-11-26
sections 5 and 6): the conventions shared with the receiver's fact, the px edge moved to the px
centre once, the axis sign rule and the axis it leaves out, the lines spanning their regions, the
mean cell, the implied dpi, and the verdict an axis the declared pitch refused carries.

From the receiver's test_h3_steps_facts on 2026-11-26 (SAWTOOTH-SPLIT step 2b), with the
conversion they hold: the conventions, the fact's birth (now the file's), and the axis sign rule.

PIN LEDGER -- the axis sign rule's re-pin.  2026-11-26 (SAWTOOTH-SPLIT step 2b): a line can no
longer be a readers' conflict (`detect._profile.line_sign` zeroes nothing), so the rule's clause
that gave no sign to an axis holding one went; the 'a-conflict' case (three read losses, a sign-0
line whose reader names a conflict, an unread line) gave both sign-0 lines no sign and gives them
the axes' loss.  An axis the rule leaves a line of sign 0 on was written to the fact with that
line at sign 0 and is left out of the file, its reason the count.
"""
from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.lib import sawtooth_file
from holo.receiver.lib.sawtooth_file import CaptureEntry, Declared, LineEntry
from holo.receiver.tests import _h3_step_raster as raster
from holo.sawtooth import __main__ as command
from holo.sawtooth import convert, detect, measure
from holo.sawtooth.detect import _profile
from holo.sawtooth.tests import _detect_support as support

CAPTURE = "5eed" * 16


def _region(index: int = 0, origin=(0, 0), extent=(4096, 501)) -> data.Region:
    """A region whose rows lines cross scan x 0 to 500 by default."""
    return data.Region(CAPTURE, index, origin, 32, np.ones((4, 4), bool), extent, 1.0, 1.0)


def _file(parts, regions=None, k: int = 2, cell_px: float = 8.0, dpi: float = 2400.0):
    regions = (_region(),) if regions is None else regions
    return convert.file_of(parts, regions, CaptureEntry(CAPTURE, (4096, 4096), 1, "scan.tiff"),
                           Declared(dpi, False, "", k, cell_px))


# ----------------------------------------------------------------------- the conventions

def test_the_conventions_are_the_detector_s():
    assert detect.PX_EDGE_TO_CENTRE == -0.5
    assert convert.AXIS_SIGN_MIN_READ == 3 and sawtooth_file.AXES == detect.AXES


def test_the_along_edge_becomes_the_centre_once_and_a_joint_s_size_is_its_sign_s_reading():
    """Every line's along coordinate and every joint's position move by E - 1/2, once; the cross
    coordinate stays; a gain joint carries its doubling reading, an unread one its loss reading
    (said in the notes)."""
    line = support.rule_line(1, "content", along=100.0)
    gain = dataclasses.replace(support.axis_with_joints("cols", 8.0, ((500.0, -1, 20),)).joints[0],
                               size_px=3.5, size_if_doubled_px=-4.5)
    unread = dataclasses.replace(gain, position_px=900.5, size_px=3.0, size_if_doubled_px=-5.0,
                                 sign=detect.SIGN_UNKNOWN)
    profile = support.rule_profile([line])
    profile = dataclasses.replace(profile, cols=dataclasses.replace(profile.cols,
                                                                    joints=(gain, unread)))
    file = _file(((0, profile),))
    (entry,) = file.regions[0].rows.lines
    assert entry.polyline.tolist() == [[0.0, 99.5], [500.0, 100.5]]
    assert line.polyline.tolist() == [[0.0, 100.0], [500.0, 101.0]], "the profile is not touched"
    assert [(j.position_px, j.size_px) for j in file.joints_cols] == [(499.5, -4.5),
                                                                      (900.0, 3.0)]
    assert file.notes["joints_unsigned"] == {
        "cols": "1 of 2 joints with no sign read, written as the loss reading"}


# ------------------------------------------------------------------- the axis sign rule

def _same_line_but_sign(before, after) -> bool:
    """Every field of a `StepLine` equal by value but its sign and its reader."""
    for field in dataclasses.fields(before):
        if field.name in ("sign", "sign_reader"):
            continue
        left, right = getattr(before, field.name), getattr(after, field.name)
        if isinstance(left, np.ndarray):
            if left.dtype != right.dtype or not np.array_equal(left, right):
                return False
        elif left != right:
            return False
    return True


@pytest.mark.parametrize("signs", [
    ((1, "content"), (1, "content"), (-1, "content"), (0, "none")),
    ((1, "content"), (1, "content"), (0, "none")),
    ((0, "none"), (0, "none"), (0, "none"))],
    ids=["mixed", "two-read", "none-read"])
def test_an_axis_the_rule_gives_no_sign_is_left_out_with_its_count(signs):
    """The rule gives no sign to a mixed axis or one of fewer than three read lines; the file
    leaves such an axis out: `measured` False, the count as the reason, no line, said in the
    notes, and its pass's joints taken as the capture's (2026-11-27: no line's sign touches the
    scanner's joints; until then the file took none from it); the other axis stands."""
    profile = support.rule_profile([support.rule_line(sign, reader, along=100.0 + 40 * i)
                                    for i, (sign, reader) in enumerate(signs)])
    profile = dataclasses.replace(profile, rows=dataclasses.replace(
        profile.rows, joints=support.axis_with_joints("rows", 8.0, ((300.0, 1, 20),)).joints))
    assert convert.axis_signs(profile) is profile
    file = _file(((0, profile),))
    rows = file.regions[0].rows
    unsigned = sum(1 for sign, _reader in signs if sign == 0)
    why = f"{unsigned} of {len(signs)} lines whose sign no reader could tell"
    assert (rows.measured, rows.reason, rows.lines, rows.cell_px) == (False, why, (), None)
    assert rows.device_px == 8.0
    assert [(joint.position_px, joint.size_px) for joint in file.joints_rows] == [(299.5, 2.0)]
    assert file.notes["left_out"] == [f"region 0 rows: {why}"]
    assert file.regions[0].cols.measured
    event = sawtooth_file.to_event(file, sawtooth_file.to_fact(file))
    assert not event.rows.measured and event.rows.reason == f"region 0: {why}"


def test_a_left_out_region_s_joints_are_merged_as_a_standing_one_s():
    """Two regions over one field read the columns.  With region 1's one line read, the merge
    keeps the joint both read at region 1's reading (more bands) and drops those one region read.
    With that line unread, region 1's columns are left out, and its pass's joints are merged as
    they were with the axis standing (2026-11-27: a left-out axis counted toward the agreement
    and gave no reading of its own, so the joint stood at region 0's reading): the same file's
    joints, at region 1's reading."""
    record = dict(verdict=detect.VERDICT_SCHEDULE, ratio_median=1.02, shift_median=0.02,
                  shift_mad=0.001)
    rows = dataclasses.replace(_profile._empty_axis("rows", "", ()), measured=True,
                               device_pitch_px=8.0)

    def gated(joints, lines=()):
        cols = dataclasses.replace(support.axis_with_joints("cols", 8.0, joints, (0.0, 2100.0)),
                                   lines=tuple(lines))
        return dataclasses.replace(support.region_profile(rows, cols),
                                   suspicion={"rows": record, "cols": record})

    a = gated(((100.0, 1, 20), (900.0, 1, 30)))
    regions = (_region(0, (0, 0), (512, 512)), _region(1, (0, 512), (512, 512)))
    for sign, reader, measured in ((1, "content", True), (0, "none", False)):
        b = gated(((104.0, 1, 40), (2000.0, 1, 5)),
                  [support.rule_line(sign, reader, axis="cols")])
        file = _file(((0, a), (1, b)), regions)
        assert [joint.position_px for joint in file.joints_cols] == [103.5]
        assert file.regions[0].cols.measured and file.regions[1].cols.measured == measured
    assert file.regions[1].cols.reason == "1 of 1 lines whose sign no reader could tell"


def test_a_loss_axis_signs_its_unread_lines_where_they_stand():
    """The 'a-conflict' case of before 2026-11-26 (the PIN LEDGER) is this one: the reader's name
    of an unread line no longer matters."""
    lines = [support.rule_line(1, "content", along=100.0 + 40 * i) for i in range(3)]
    for reader in ("none", "conflict: net +1, content -1"):
        unread = support.rule_line(0, reader, along=300.0)
        profile = support.rule_profile(lines + [unread])
        resolved = convert.axis_signs(profile)
        assert resolved.rows.lines[:3] == profile.rows.lines[:3]
        after = resolved.rows.lines[3]
        assert (after.sign, after.sign_reader, after.dots) == (1, "axis", 1)
        assert _same_line_but_sign(unread, after)
        file = _file(((0, profile),))
        rows = file.regions[0].rows
        assert rows.measured and [line.sign for line in rows.lines] == [1, 1, 1, 1]
        assert rows.lines[3].polyline.tolist() == [[0.0, 299.5], [500.0, 300.5]]


def test_a_gain_axis_gives_its_unread_lines_the_gain_reading_s_dots_and_end():
    """A gain's END is the fattened cell's, one cell after the loss reading's an unread line
    carries, and its dots are k - residue (`detect._profile._line`, `line_sign`)."""
    lines = [support.rule_line(-1, "content", along=100.0 + 40 * i, k=3) for i in range(3)]
    unread = support.rule_line(0, "none", residue=1, along=300.0, k=3)
    resolved = convert.axis_signs(support.rule_profile(lines + [unread], k=3))
    after = resolved.rows.lines[3]
    assert (after.sign, after.sign_reader, after.dots) == (-1, "axis", 2)
    assert after.polyline.tolist() == [[0.0, 308.0], [500.0, 309.0]]
    assert after.polyline_raw.tolist() == [[0.25, 308.25], [500.25, 309.25]]
    assert after.stats["end_reading"] == "gain"
    assert unread.polyline.tolist() == [[0.0, 300.0], [500.0, 301.0]], "the profile untouched"


# ------------------------------------------------------------------------ the geometry

def test_a_line_spans_its_region_extended_straight_and_cut_at_its_edges():
    """A line whose bands stop short of its region's edges reaches them on its straight
    continuation (the slope of its points' least-squares line), and one past them is cut there."""
    points = np.asarray([[100.0, 50.0], [200.0, 51.0], [300.0, 52.0]])
    out = convert.spanning(points, 20.0, 380.0)
    assert np.allclose(out, [[20.0, 49.2], [100.0, 50.0], [200.0, 51.0], [300.0, 52.0],
                             [380.0, 52.8]], rtol=0, atol=1e-12)
    assert not out.flags.writeable
    cut = convert.spanning(points, 150.0, 250.0)
    assert np.allclose(cut, [[150.0, 50.5], [200.0, 51.0], [250.0, 51.5]], rtol=0, atol=1e-12)
    held = convert.spanning(np.asarray([[64.0, 10.0], [64.0, 10.0]]), 0.0, 99.0)
    assert held.tolist() == [[0.0, 10.0], [64.0, 10.0], [64.0, 10.0], [99.0, 10.0]], (
        "points at one cross position hold their along")
    region = _region(origin=(0, 20), extent=(400, 361))
    assert convert.cross_span(region, "rows", (4096, 4096)) == (20.0, 380.0)
    assert convert.cross_span(region, "cols", (300, 4096)) == (0.0, 299.0), "clipped"


@pytest.mark.parametrize("sign", [1, -1], ids=["losses", "gains"])
def test_the_mean_cell_is_the_planted_schedule_s(sign):
    """`cell = device / (1 + device D / E)` (SAWTOOTH-SPLIT section 5, the format's one formula,
    `sawtooth_file.mean_cell_px`, which the conversion writes) is the mean cell of a planted
    schedule over the px it prints: n cells of k = 2 dots of 4 px, one dot lost (or repeated) at
    each line, E the printed length."""
    n, k, dot = 200, 2, 4
    planted = [(t, sign, 1) for t in raster.schedule(n, (9, 17), 8, 5)]
    extent = float(raster.widths(n, k, planted).sum() * dot)
    lines = [LineEntry(np.zeros((2, 2)), 1, sign) for _ in planted]
    assert sawtooth_file.mean_cell_px(k * dot, lines, k, extent) == pytest.approx(
        extent / n, rel=1e-12)
    assert sawtooth_file.mean_cell_px(k * dot, [], k, extent) == k * dot
    assert not hasattr(convert, "mean_cell_px"), "the formula has one spelling"


def test_the_implied_dpi_is_the_declared_dpi_times_the_measured_over_the_declared_cell():
    """Per axis the median device pitch over the regions: a capture declared at 1100 dpi whose
    1/300 in cells measure 4 px is a 1200 dpi scan."""
    profile = dataclasses.replace(support.rule_profile([], pitch=4.0), k=2)
    two = dataclasses.replace(profile, cols=dataclasses.replace(profile.cols,
                                                                device_pitch_px=4.02))
    regions = (_region(0), _region(1, origin=(0, 600)), _region(2, origin=(0, 1200)))
    file = _file(((0, profile), (1, profile), (2, two)), regions, cell_px=1100.0 / 300.0,
                 dpi=1100.0)
    assert convert.measured_cell_px(file) == {"rows": 4.0, "cols": 4.0}
    assert convert.implied_dpi(file) == pytest.approx({"rows": 1200.0, "cols": 1200.0})
    assert file.notes["implied_dpi"] == convert.implied_dpi(file)


# --------------------------------------------------------------------- the file's verdict

def _read_axis(name: str, pitch: float) -> _profile.AxisProfile:
    return dataclasses.replace(_profile._empty_axis(name, "", ()), measured=True,
                               device_pitch_px=pitch)


def test_an_axis_the_declared_pitch_refused_after_its_verdict_reads_refused():
    """The file carries the gate's verdict word per region and axis, and 'refused' where the
    declared-pitch check refused the axis after its verdict (`measure.axis_verdict`): here the
    rows' schedule read at the dot pitch, 4 px against the declared 8."""
    record = dict(verdict=detect.VERDICT_SCHEDULE, ratio_median=0.98, shift_median=-0.02,
                  shift_mad=0.001)
    gated = _profile.StepProfile(
        k=2, shape_hw=(512, 512), origin_yx=(0, 0), n_planes=1, measured=True, reason="",
        rows=_read_axis("rows", 4.0), cols=_read_axis("cols", 8.0),
        suspicion={"rows": record, "cols": record})
    held = measure.held_to_declared(gated, 8.0)
    assert not held.rows.measured and held.cols.measured
    region = _region(5, extent=(512, 512))
    file = _file(((5, held),), (region,))
    rows, cols = file.regions[0].rows, file.regions[0].cols
    assert (rows.verdict, rows.measured, rows.device_px) == (detect.VERDICT_REFUSED, False, 4.0)
    assert (cols.verdict, cols.measured, cols.device_px) == (detect.VERDICT_SCHEDULE, True, 8.0)
    assert file.notes["left_out"] == [f"region 5 rows: {held.rows.reason}"]


def test_the_implied_dpi_reads_measured_axes_only_and_the_refused_reading_is_said_apart(
        tmp_path):
    """A region whose rows the declared-pitch check refused at the dot pitch (4 px against the
    declared 8) and a second whose rows read 8 px: the implied dpi is the measured region's, the
    refused reading stands apart (`refused_cell_px`), and the command's line marks it refused."""
    record = dict(verdict=detect.VERDICT_SCHEDULE, ratio_median=0.98, shift_median=-0.02,
                  shift_mad=0.001)

    def gated(rows_px: float) -> _profile.StepProfile:
        return measure.held_to_declared(_profile.StepProfile(
            k=2, shape_hw=(512, 512), origin_yx=(0, 0), n_planes=1, measured=True, reason="",
            rows=_read_axis("rows", rows_px), cols=_read_axis("cols", 8.0),
            suspicion={"rows": record, "cols": record}), 8.0)
    regions = (_region(0, extent=(512, 512)), _region(1, origin=(600, 0), extent=(512, 512)))
    file = _file(((0, gated(4.0)), (1, gated(8.0))), regions)
    assert convert.measured_cell_px(file) == {"rows": 8.0, "cols": 8.0}
    assert convert.refused_cell_px(file) == {"rows": 4.0, "cols": None}
    assert convert.implied_dpi(file) == pytest.approx({"rows": 2400.0, "cols": 2400.0})
    assert file.notes["implied_dpi"] == convert.implied_dpi(file)
    line = command.summary(file, tmp_path / "scan.sawtooth.json")
    assert "implied dpi 2400.0/2400.0 (declared 2400); refused rows 4.000 px (dpi 1200.0); wrote" \
        in line
