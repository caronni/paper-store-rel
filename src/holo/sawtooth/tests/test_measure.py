"""The step detector's measuring functions (`holo.sawtooth.measure`, STEP-TERMS-PLAN sections 3
and 4) on synthetic stimuli: the merge of the regions' joints, each region measured on its own
crop, the out-of-range reports and the declared-pitch check, with the detector's own false lock at
the dot pitch; what they measure read through the file they make (`convert.file_of`), the
receiver's fact of that file (`sawtooth_file.to_fact`) and the event that says what the file
measured (`sawtooth_file.to_event`).

The composition (`measure.measure_capture`, then `convert.file_of`) runs in the fast lane on two
planted rasters, with the inputs the command hands it (`scan.open_scan`): the gate, the barrier
and the joints' agreement on `_detect_support.gate_raster` cut into two regions (1.4 s, two pass-1
reads of 0.5 s each and their pass 2; the agreement needs two regions whose full pass stands),
the same file to the byte at 1 and 4 workers on its first region (1.0 s for both), and the
declared-pitch check on the dot-lock raster (0.4 s).  (2026-11-27: the job test read 1.69 s on
the receiver lane before the truth-lines merge and 2.82 s after it; measured alone, its
composition costs 1.9 to 2.0 CPU-s at both trees, pass 1 1.4 of it, so the growth was the lane's
load, not the joints' new pass.)  The detector alone, ungated, reads
only the gain-3 raster, slow-gated, for its false lines, and refuses the others before pass 1.

PIN LEDGER -- one `assert_measured` pin, `JOB_ROW_JOINTS`.  The job tests' stimuli were measured
2026-11-24 (one process, `-n 0`, beside three other builders' runs at a load average of about 6): on
`gate_raster`'s two regions (x 0 to 409 and 409 to 818, 818 px tall) pass 1 reads a schedule on
both axes of both (rows shift 0.0421 and 0.0421, columns 0.0390 and 0.0384); the rows carry 12
and 13 lines out of pass 2 and 0 strong dropped tracks, the columns 7 and 7 lines and 6 and 7
strong tracks (the barrier's bound is 3), and each region reads one column joint, at 290.6 and
540.1 px against the planted 291 and 541; the dot-lock raster at 96 dots reads 4.000 px on both
axes and no schedule.  2026-11-26 (SAWTOOTH-SPLIT step 2b), the same readings: the columns' 7
lines a region read 5 and 6 by the content, the rest signed by the axis rule.  2026-11-27 (the
joints read on every axis and merged on the regions that cover them, SAWTOOTH-TRUTH-2026-11-27
section 3.5): the same readings; the file, which held no joint, holds both column joints, each
covered by its one region, and one row joint, the printed row line at cell 115 that the two
regions read at 468.4 and 470.6 px (its END 468.2 to 471.8 px across the raster): a false joint,
pinned as `JOB_ROW_JOINTS` = 1 (2026-11-27), so a detector that stops reading it re-pins the count
with a dated line here.  The assertions hold the laws on those readings (verdicts, the barrier's
bound, a joint within one 4 px cell of its planted position, the pitch within 0.01 px of 4, a row
joint read by both regions that cover it), never the readings themselves, but for that pin.
"""
from __future__ import annotations

import dataclasses
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.lib import sawtooth_file
from holo.receiver.lib.decimate import as_fraction
from holo.receiver.plugins import intake, place
from holo.receiver.lib.sawtooth_file import CaptureEntry, Declared
from holo.receiver.tests import _h3_support
from holo.sawtooth import convert, detect, measure
from holo.sawtooth.detect import _params as step_params
from holo.sawtooth.detect import _axis, _profile
from holo.sawtooth.tests import _detect_rasters as raster
from holo.sawtooth.tests import _detect_support as support

JOB_CAPTURE = "70b5" * 16
#: The row joints of the job test's file, measured 2026-11-27 (the module's ledger): one, a
#: printed row line both regions read fixed in the scan frame, which the blind detector cannot
#: tell from a joint on a lattice this square to the scanner.  A measured pin, not a law.
JOB_ROW_JOINTS: int = 1


def _region(index: int, origin: tuple[int, int], extent: tuple[int, int]) -> data.Region:
    return data.Region(JOB_CAPTURE, index, origin, 32, np.ones((4, 4), bool), extent, 1.0, 1.0)


def _file(parts: measure.Parts, regions: tuple, k: int = 2, cell_px: float = 8.0,
          shape: tuple[int, int] = (4096, 4096)) -> sawtooth_file.SawtoothFile:
    """The file of `parts` on `regions`, for a capture of `shape` declared at `cell_px`."""
    return convert.file_of(parts, regions, CaptureEntry(JOB_CAPTURE, shape, 1, "scan.tiff"),
                           Declared(2400.0, False, "", k, cell_px))


def _said(file: sawtooth_file.SawtoothFile) -> data.StepsMeasured:
    """What the receiver says a file measured: the event it appends as it folds the file's fact
    (`sawtooth_file.to_event`), which carries the capture's and each axis's `measured` and
    `reason` and the fact's lines and joints."""
    return sawtooth_file.to_event(file, sawtooth_file.to_fact(file))


def _boxed(boxes: tuple) -> tuple[data.Region, ...]:
    return tuple(_region(index, (y0, x0), (y1 - y0, x1 - x0))
                 for index, (y0, y1, x0, x1) in enumerate(boxes))


# ------------------------------------------------------------------- the composition

def _job(monkeypatch, plane: np.ndarray, boxes: tuple, declared_px: float):
    """The composition as the command calls it (`__main__._one`): one grey capture of `plane`, its
    survey's regions over `boxes` ((y0, y1, x0, x1) native px), k = 2 and the declared pitch.
    Returns the file and every profile the detector handed the measurement, in survey order, with
    the keywords it was called with (the profiles before the strong-track barrier)."""
    regions = _boxed(boxes)
    read, real = [], detect.measure_profile

    def detector(planes, k, **kwargs):
        profile = real(planes, k, **kwargs)
        read.append((kwargs, profile))
        return profile
    monkeypatch.setattr(detect, "measure_profile", detector)
    parts = measure.measure_capture((plane,), regions, 2, declared_px)
    return _file(parts, regions, cell_px=declared_px, shape=plane.shape), read


def test_the_job_gates_each_region_bars_an_unconfirmed_axis_s_lines_and_keeps_its_joints(
        monkeypatch, tmp_path):
    """THE SCHEDULE GATE and THE JOINTS, ALWAYS through the composition, on `support.gate_raster`
    cut into two regions side by side: every region read with the gate (`schedule_only`), and the
    file carries each region's verdict and device pitch.  The rows, 409 px long, read their lines
    in pass 2 but no strong dropped track: the barrier leaves the axis measured with no line,
    'unconfirmed' on both regions, said in the notes, and keeps its joints.  Each planted column
    joint lies in one region's field only, so that region's reading stands (2026-11-27: until then
    a joint needed both regions' readings, and the file held neither).  Both regions cover every
    scan row, so a row joint stands only where both read it; the raster plants none, and the
    count the file holds is the measured pin `JOB_ROW_JOINTS` (a printed row line both read fixed
    in the scan frame, the lattice drifting under half a cell across a region, `gate_raster`'s
    line at cell 115, which the blind detector cannot tell from a joint).  The file is one the
    receiver's reader accepts."""
    plane, truth = support.gate_raster()
    height, width = plane.shape
    split = support.GATE_RASTER_SPLIT_X
    file, read = _job(monkeypatch, plane, ((0, height, 0, split), (0, height, split, width)),
                      4.0)
    assert [kwargs["schedule_only"] for kwargs, _profile_ in read] == [True, True]
    profiles = [profile for _kwargs, profile in read]
    for profile in profiles:
        rows, cols = profile.suspicion["rows"], profile.suspicion["cols"]
        assert rows["verdict"] == cols["verdict"] == detect.VERDICT_SCHEDULE
        assert rows["strong_dropped_tracks"] < step_params.SCHEDULE_MIN_STRONG_TRACKS
        assert cols["strong_dropped_tracks"] >= step_params.SCHEDULE_MIN_STRONG_TRACKS
        assert profile.rows.lines, "pass 2 reads the row lines the barrier then bars"
    said = _said(file)
    assert said.measured and said.rows.measured and said.cols.measured
    for region, profile in zip(file.regions, profiles, strict=True):
        assert (region.rows.measured, region.rows.lines, region.rows.verdict) == (
            True, (), detect.VERDICT_UNCONFIRMED)
        assert f"region {region.index} rows: unconfirmed: 0 strong dropped tracks" in " ".join(
            file.notes["left_out"])
        assert region.cols.verdict == detect.VERDICT_SCHEDULE and region.cols.measured
        assert len(region.cols.lines) == len(profile.cols.lines), "every line signed"
        assert {line.sign for line in region.cols.lines} == {detect.SIGN_LOSS}
        for name in detect.AXES:
            assert getattr(region, name).device_px == float(profile.axis(name).device_pitch_px)
            assert abs(getattr(region, name).device_px - 4.0) < 0.01
    cell_px = truth["k"] * support.GATE_RASTER_DOT_PX
    for profile, (planted, _loss) in zip(profiles, support.GATE_RASTER_JOINTS_X, strict=True):
        (joint,) = profile.cols.joints
        assert abs(joint.position_px - planted) < cell_px
    assert [abs(joint.position_px - planted + 0.5) < cell_px for joint, (planted, _loss)
            in zip(file.joints_cols, support.GATE_RASTER_JOINTS_X, strict=True)] == [True, True]
    ends = [float(raster.true_end(truth, "rows", t, x))
            for t, _sign, _dots in truth["lines"]["rows"] for x in (0.0, float(width))]
    _h3_support.assert_measured("the job's row joints, none planted", len(file.joints_rows),
                                JOB_ROW_JOINTS)
    for joint in file.joints_rows:
        assert min(abs(joint.position_px + 0.5 - end) for end in ends) < cell_px, joint
        assert all(any(abs(j.position_px - joint.position_px - 0.5) < cell_px
                       for j in profile.rows.joints) for profile in profiles), "both read it"
    sawtooth_file.write(file, tmp_path / "gate.sawtooth.json")
    assert sawtooth_file.read(tmp_path / "gate.sawtooth.json") == file


def test_the_file_is_the_same_to_the_byte_at_one_worker_and_at_four(tmp_path, monkeypatch):
    """The measuring path as the command runs it (`measure.measure_capture`, `convert.file_of`,
    the bytes `sawtooth_file.write` writes) on `support.gate_raster`'s first region, which reads
    its column lines and one column joint: with the bands on 4 threads the file is byte for byte
    the file at 1.  A recorder around the detector's `run_bands` holds that the count reached
    every pass of both axes (pass 1 and pass 2, both read at each count); this raster's lattice
    does not drift enough for the sheared pass 1, which `test_detect` runs on threads directly."""
    plane, _truth = support.gate_raster()
    regions = _boxed(((0, plane.shape[0], 0, support.GATE_RASTER_SPLIT_X),))
    run_bands = _axis.run_bands
    calls: list[tuple[int, str, bool, bool]] = []

    def recorder(planes, axis, bands, k, p_global=None, *args, workers: int = 1, **kwargs):
        calls.append((workers, axis, p_global is None, bool(kwargs.get("shear"))))
        return run_bands(planes, axis, bands, k, p_global, *args, workers=workers, **kwargs)

    monkeypatch.setattr(_axis, "run_bands", recorder)
    written = []
    for workers in (1, 4):
        calls.clear()
        parts = measure.measure_capture((plane,), regions, 2, 4.0, workers=workers)
        assert {count for count, *_ in calls} == {workers}, calls
        for name in detect.AXES:
            assert {first for count, axis, first, _shear in calls if axis == name} == {True, False}, (
                name, calls)
        assert not any(shear for *_, shear in calls), "the sheared pass: see the docstring"
        file = _file(parts, regions, cell_px=4.0, shape=plane.shape)
        assert file.regions[0].cols.lines and file.joints_cols, "lines and a joint to compare"
        sawtooth_file.write(file, tmp_path / f"w{workers}.sawtooth.json")
        written.append((tmp_path / f"w{workers}.sawtooth.json").read_bytes())
    assert written[0] == written[1]


def test_the_job_refuses_the_detector_s_lock_at_the_dot_pitch_and_the_file_says_refused(
        monkeypatch):
    """THE DECLARED-PITCH CHECK through the composition: the per-dot raster read whole at a
    declared cell of 8 px, where the detector locks the 4 px dot line on both axes and pass 1
    reads no schedule; every axis of the file is `measured` False naming both pitches, with no
    line, its verdict 'refused' and its device pitch the one the detector read."""
    plane = _dot_lock_raster(96, False, 0)
    height, width = plane.shape
    file, ((kwargs, profile),) = _job(monkeypatch, plane, ((0, height, 0, width),), 8.0)
    assert kwargs["schedule_only"]
    for name in detect.AXES:
        axis = profile.axis(name)
        assert axis.measured and abs(axis.device_pitch_px - 4.0) < 0.01, name
        assert profile.suspicion[name]["verdict"] == detect.VERDICT_NONE, name
    (region,) = file.regions
    assert not _said(file).measured
    for name in detect.AXES:
        entry = getattr(region, name)
        assert not entry.measured and entry.lines == () and entry.verdict == "refused"
        assert "departs from the declared cell pitch (8.000 px" in entry.reason
        assert entry.device_px == float(profile.axis(name).device_pitch_px)
    assert file.joints_rows == file.joints_cols == ()
    assert file.notes["implied_dpi"] == {"rows": None, "cols": None}, (
        "a refused axis implies no dpi")
    apart = convert.implied_dpi(file, convert.refused_cell_px(file))
    assert apart["rows"] == pytest.approx(1200.0, rel=0.01), (
        "the dot lock's reading, said apart, reads as half the declared dpi")


# ------------------------------------------------------------------ the regions' profiles

def test_the_regions_joints_merge_into_the_capture_s_one_list():
    """A scanner joint crosses every region beside it: readings within a device cell are one,
    the one measured in more bands kept; opposite signs leave it unknown, with the reason, and
    the file writes it at its loss reading, said in the notes."""
    none = _profile._empty_axis("rows", "", ())
    a = support.region_profile(none, support.axis_with_joints(
        "cols", 8.0, ((100.0, 1, 20), (900.0, 1, 30))))
    b = support.region_profile(none, support.axis_with_joints(
        "cols", 8.0, ((104.0, 1, 40), (903.0, -1, 10), (2000.0, 1, 5))))
    merged = measure.capture_joints(((0, a), (1, b)), "cols")
    assert [joint.position_px for joint in merged] == [104.0, 900.0, 2000.0]
    assert [joint.sign for joint in merged] == [1, detect.SIGN_UNKNOWN, 1]
    assert merged[1].sign_reader.startswith("conflict across regions")
    file = _file(((0, a), (1, b)), (_region(0, (0, 0), (512, 512)),
                                    _region(1, (0, 512), (512, 512))))
    assert [j.position_px for j in file.joints_cols] == [103.5, 899.5, 1999.5], "by centre, once"
    assert [j.size_px for j in file.joints_cols] == [2.0, 2.0, 2.0], "sign 0: the loss reading"
    assert file.notes["joints_unsigned"] == {
        "cols": "1 of 3 joints with no sign read, written as the loss reading"}


def test_an_axis_is_measured_where_any_region_measured_it_and_names_the_rest():
    tiny = detect.measure_profile((np.full((200, 200), 128, np.float32),), 2)
    assert not tiny.measured and "smaller than a pass-1 band" in tiny.reason
    none = _profile._empty_axis("rows", "", ())
    read = support.region_profile(dataclasses.replace(none, measured=True),
                                  support.axis_with_joints("cols", 8.0, ()))
    regions = (_region(0, (0, 0), (512, 512)), _region(3, (600, 0), (200, 200)))
    said = _said(_file(((0, read), (3, tiny)), regions))
    assert said.measured and said.rows.measured and said.cols.measured
    assert said.reason.startswith("rows: region 3: the capture (200 x 200 px")
    lone = _said(_file(((3, tiny),), regions[1:]))
    assert not lone.measured and not lone.rows.measured and not lone.cols.measured
    assert "region 3" in lone.rows.reason and lone.rows.lines_yx == ()


@pytest.mark.parametrize("case", ["no region", "k = 1", "smaller than a band"])
def test_a_capture_out_of_the_detector_s_range_is_measured_false_with_its_reason(case):
    plane = np.full((1024, 1024), 128, np.float32)
    region = _region(0, (0, 0), (1024, 1024))
    if case == "no region":
        file = _file((), ())
        want = sawtooth_file.NO_REGION_REASON
    elif case == "k = 1":
        file = _file(measure.measure_regions((plane,), (region,), 1), (region,), k=1)
        want = "k = 1"
    else:
        small = dataclasses.replace(region, extent_px=(180, 1024))
        file = _file(measure.measure_regions((plane,), (small,), 2), (small,))
        want = "smaller than a pass-1 band"
    said = _said(file)
    assert not said.measured and want in said.reason
    for axis in (said.rows, said.cols):
        assert not axis.measured and want in axis.reason
        assert axis.lines_yx == () and axis.joints == ()


def test_each_region_is_measured_on_its_own_crop_clipped_to_the_capture(monkeypatch):
    """The regions are crops of one raster (`measure.region_box`): each region's planes reach the
    detector cut to its extent and clipped to the capture, its corner as `origin_yx`, so that
    the detector writes the capture's native px; a region overhanging the capture's edge is cut
    there; the count of workers reaches the detector as given.  The detector is a recorder here:
    its own reading of `origin_yx` is `test_detect`'s."""
    calls, made, counts = [], [], []

    def recorder(planes, k, *, origin_yx, schedule_only, workers):
        calls.append((planes, k, origin_yx, schedule_only))
        counts.append(workers)
        made.append(support.region_profile(_profile._empty_axis("rows", "", ()),
                                           _profile._empty_axis("cols", "", ())))
        return made[-1]
    monkeypatch.setattr(detect, "measure_profile", recorder)
    luma = np.arange(700 * 760, dtype=np.float32).reshape(700, 760)
    planes = (luma, luma + 1.0)
    inside = _region(4, (40, 80), (600, 600))
    over = _region(7, (-20, 500), (300, 400))
    parts = measure.measure_regions(planes, (inside, over), 3, 5)
    assert counts == [5, 5]
    assert [index for index, _profile_ in parts] == [4, 7]
    assert all(got is want for (_index, got), want in zip(parts, made, strict=True))
    assert [(k, origin, gated) for _crops, k, origin, gated in calls] == [
        (3, (40, 80), True), (3, (0, 500), True)]
    for (crops, _k, (y0, x0), _gated), shape in zip(calls, ((600, 600), (280, 260))):
        assert len(crops) == len(planes)
        for crop, plane in zip(crops, planes, strict=True):
            assert crop.shape == shape and np.shares_memory(crop, plane)
            assert np.array_equal(crop, plane[y0:y0 + shape[0], x0:x0 + shape[1]])


# ------------------------------------------------------------------ the declared-pitch check

def test_an_axis_off_the_declared_pitch_is_measured_false_naming_both_pitches():
    """Page 7's measured departure (8.024 against 8.0) and a pitch at the bound pass; past it,
    or not finite, the axis is refused with its lines and joints, the other axis kept."""
    tolerance = measure.DECLARED_PITCH_TOLERANCE
    ok = support.region_profile(support.axis_with_joints("rows", 8.0078, ((100.0, 1, 20),)),
                                support.axis_with_joints("cols", 8.0 * (1 + tolerance), ()))
    assert measure.held_to_declared(ok, 8.0) is ok
    regions = (_region(0, (0, 0), (512, 512)),)
    for pitch in (8.0 * (1 + tolerance) + 0.01, 4.0, 16.0, float("nan")):
        off = support.region_profile(
            support.axis_with_joints("rows", 8.0244, ((100.0, 1, 20),)),
            support.axis_with_joints("cols", pitch, ((300.0, 1, 20),)))
        held = measure.held_to_declared(off, 8.0)
        assert held.rows is off.rows and not held.measured
        assert not held.cols.measured and held.cols.joints == () and held.cols.lines == ()
        assert f"({pitch:.3f} px)" in held.cols.reason
        assert "declared cell pitch (8.000 px" in held.cols.reason
        assert held.reason == f"cols: {held.cols.reason}"
        file = _file(((0, held),), regions)
        said = _said(file)
        assert not said.measured and said.rows.measured and not said.cols.measured
        assert said.cols.joints == () and "declared cell pitch" in said.reason
        assert file.regions[0].cols.device_px == (pitch if np.isfinite(pitch) else None)
    unmeasured = support.region_profile(_profile._empty_axis("rows", "no field", ()),
                                        support.axis_with_joints("cols", 8.0, ()),
                                        measured=False)
    assert measure.held_to_declared(unmeasured, 8.0) is unmeasured, "NaN of an unread axis passes"


def _dot_lock_raster(dots: int, cell_bits: bool, gain_px: int) -> np.ndarray:
    """k = 2 dots of 4 px (an 8 px cell), `dots` a side, random bits per CELL or per DOT, the ink
    dilated by `gain_px`, a 48 px paper margin, a 1 px blur (scratch probe of 2026-11-21: the
    detector reads the 4 px dot line on both, with departure 0 so no pass-1 bound refuses it).
    The per-dot raster locks the dot line on both axes at every size from 64 to 320 dots a side
    (measured 2026-11-24, ungated and gated alike); the fast lane reads it at 96."""
    from scipy import ndimage
    rng = np.random.default_rng(20261121)
    if cell_bits:
        bits = np.kron(rng.random((dots // 2, dots // 2)) < 0.5, np.ones((2, 2), bool))
    else:
        bits = rng.random((dots, dots)) < 0.5
    ink = np.kron(bits, np.ones((4, 4), bool))
    if gain_px:
        ink = ndimage.binary_dilation(ink, iterations=gain_px)
    image = np.pad(np.where(ink, 50.0, 240.0), 48, constant_values=240.0)
    return ndimage.gaussian_filter(image, 1.0).astype(np.float32)


@pytest.mark.parametrize("dots,cell_bits,gain_px", [
    pytest.param(320, True, 3, marks=pytest.mark.skipif(
        not _h3_support.slow_lane(),
        reason=f"the gain-3 raster's false lines characterise the detector (1376 px, about "
               f"2 s): set {_h3_support.SLOW_LANE_ENV}=1"))],
    ids=["cell-bits-gain-3"])
def test_a_raster_read_at_the_dot_pitch_is_refused_by_the_declared_pitch(dots, cell_bits,
                                                                          gain_px):
    """The detector, ungated, locks the dot line p / k = 4 px of an 8 px cell, on the gain-3
    raster's columns with false lines and joints; the declared-pitch check refuses every axis
    that reads it.  The per-dot raster's param left 2026-11-24 (the whole-lane review): the job
    test above reads it through the composition, with every assertion it held, and the unit
    above holds the "(4.000 px)" text."""
    plane = _dot_lock_raster(dots, cell_bits, gain_px)
    profile = detect.measure_profile((plane,), 2)
    locked = [name for name in detect.AXES if profile.axis(name).measured]
    assert locked, "the detector measured an axis"
    assert all(abs(profile.axis(name).device_pitch_px - 4.0) < 0.01 for name in locked)
    assert len(profile.cols.lines) > 10 and len(profile.cols.joints) > 10
    held = measure.held_to_declared(profile, 8.0)
    said = _said(_file(((0, held),), (_region(0, (0, 0), plane.shape),), shape=plane.shape))
    assert not said.measured
    for name in locked:
        axis = getattr(said, name)
        assert not axis.measured and axis.lines_yx == () and axis.joints == ()
        assert "departs from the declared cell pitch (8.000 px" in axis.reason
        assert "(4.000 px)" in axis.reason or "(4.001 px)" in axis.reason


@pytest.mark.parametrize("dpi", [2400.0, 1180.0])
def test_the_declared_pitch_is_the_one_every_frame_is_built_on(dpi):
    """`measure.declared_pitch_px`, the cell pitch every region's measured pitch is held to, is
    the native pitch `place.region_frame` builds every frame on, at every level (the 2400 dpi
    bench of 1/300 in: 8 px a cell)."""
    pitch_in = Fraction(1, 300)
    shape = (6400, 4800)
    levels = intake.build_levels(dpi, pitch_in, shape)
    capture = data.Capture(capture_id=JOB_CAPTURE, path=Path("scan.tiff"), dpi=dpi,
                           shape_px=shape, channels=3, platen_backing=0.9, levels=levels,
                           plane_dir=Path("planes"))
    declared = measure.declared_pitch_px(capture, pitch_in)
    assert declared == float(as_fraction(dpi) * pitch_in)
    if dpi == 2400.0:
        assert declared == 8.0
    region = _region(0, (96, 128), (4800, 3200))
    frames = [place.region_frame(region, level, pitch_in, dpi, 0.9) for level in levels]
    assert len(levels) > 1 and all(frame is not None for frame in frames)
    assert {frame.pitch_native_px for frame in frames} == {declared}
