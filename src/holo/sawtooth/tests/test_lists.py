"""`sawtooth SCAN --list LIST` (`holo.sawtooth.lists`, SAWTOOTH-SPLIT-2026-11-26 section 6): a line
list written as one scan's file, on the planted gate scan (`_detect_support.gate_tiff`, one survey
region (20, 20) to (796, 796), a 4 px cell): the port's version-2 list in px edges, with its signs
and its pitch block; the lab's version-2 list by centre, with no sign (refused without
`--list-sign`) and its device size from pass 1 on the region; the lab's version-1 list, a joint
with no size given the others' median and refused where none has one; a list line given to every
region it crosses, spanning each; a list of another scan or of another k refused.

The injection instrument this replaces (measure/e049_placement_control/inject.py, a fact written
into a snapshot from a list) is a pointer to this command since 2026-11-26; its tests on a
synthetic snapshot and list (the receiver's test_h3_steps_facts until then) are these.
"""
from __future__ import annotations

import dataclasses
import json

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.lib import sawtooth_file
from holo.receiver.plugins import intake
from holo.sawtooth import __main__ as command
from holo.sawtooth import convert, detect, lists
from holo.sawtooth.scan import open_scan
from holo.sawtooth.tests import _detect_support as support


@pytest.fixture(scope="module")
def scan(tmp_path_factory):
    """The planted gate scan opened at 1200 dpi, its planes kept for the module."""
    root = tmp_path_factory.mktemp("sawtooth-lists")
    return open_scan(support.gate_tiff(root / "gate.tiff"), 1200.0, False, support.GATE_FORMAT,
                     root / "work")


def _port_list(sha: str | None) -> dict:
    """A version-2 list as the port writes it (`detect.to_v2_lines`), in its px-EDGE along
    coordinate, with the fields `detect.from_v2_lines` reads and no more: k = 2, a 4 px device
    pitch, two row lines (rows are `[x, y]`, the along coordinate y; a loss and a gain, the gain's
    END the fattened cell's as the port writes it), one column line (`[y, x]`), one column joint
    read as a loss."""
    def pitch() -> dict:
        return dict(device_pitch_z2_px=4.0, device_pitch_segments_px=4.0,
                    device_pitch_lines_px=4.0, J_drop_px=2.0, J_spread_px=0.1,
                    J_tolerance_px=0.5, field_px=[], displacement_field="",
                    tilt_field_residual_px=0.0, pass1_pitches=[4.0], pass1_blind_f0=[4.08])

    def line(index: int, points: list, sign: int) -> dict:
        return dict(id=index, points=points, residue=1, dots=1, sign=sign,
                    sign_reader="content", kind="line", step_px=2.0, confidence=0.9,
                    pitch_px=4.0)
    return dict(
        version=detect.VERSION, scan="gate.tiff", scan_sha256=sha, scan_shape_hw=[818, 818],
        params=dict(k=2), pitch=dict(rows=pitch(), cols=pitch()),
        rows=dict(bands=4, strong_tracks=3, lines=[
            line(0, [[30.0, 96.0], [790.0, 97.0]], 1),
            line(1, [[30.0, 500.0], [400.0, 500.5], [790.0, 501.0]], -1)]),
        cols=dict(bands=4, strong_tracks=2, lines=[line(2, [[30.0, 404.0], [790.0, 402.0]], 1)]),
        joints=dict(lines=[dict(x_px=640.0, loss_px=1.5, sign=1, k=2, bands=3)]))


def _lab_list(version: int | None, sizes: tuple = (1.2, None)) -> dict:
    """The lab's list by centre: one row line and one column line; version 2 with a column joint
    by `x_px` and `loss_px`, version 1 with its joints as wandering column lines of `sizes`."""
    rows = {"lines": [{"points": [[30.0, 100.0], [790.0, 101.0]], "step_px": 2.0,
                       "confidence": 0.9}]}
    cols = {"lines": [{"points": [[30.0, 300.0], [790.0, 302.0]], "step_px": None,
                       "confidence": None}]}
    listed = {"scan": "gate.tiff", "rows": rows, "cols": cols}
    if version is None:
        for x, size in zip((640.0, 700.0), sizes):
            cols["lines"].append({"points": [[30.0, x], [790.0, x + 1.0]], "step_px": size,
                                  "wandering": True})
    else:
        listed.update(version=version, joints={"axis": "cols",
                                               "lines": [{"x_px": 640.5, "loss_px": 1.4}]})
    return listed


def _spanned(scan, axis: str, points: list, shift: float = 0.0) -> np.ndarray:
    (region,) = scan.regions
    first, last = convert.cross_span(region, axis, scan.capture.shape_px)
    points = np.asarray(points, np.float64)
    return convert.spanning(points + [0.0, shift], first, last)


def test_the_port_s_list_is_moved_to_the_centre_once_and_keeps_its_signs(scan, tmp_path):
    file = lists.file_of_list(_port_list(scan.capture.capture_id), scan, None, "port.json")
    (region,) = file.regions
    rows, cols = region.rows, region.cols
    assert [(line.sign, line.dots) for line in rows.lines] == [(1, 1), (-1, 1)]
    for got, listed in zip(rows.lines, _port_list(None)["rows"]["lines"], strict=True):
        assert np.array_equal(got.polyline, _spanned(scan, "rows", listed["points"], -0.5))
    (line,) = cols.lines
    assert np.array_equal(line.polyline, _spanned(scan, "cols", [[30.0, 404.0], [790.0, 402.0]],
                                                  -0.5))
    assert (rows.device_px, cols.device_px) == (4.0, 4.0), "the list's pitch block"
    assert rows.cell_px == sawtooth_file.mean_cell_px(4.0, rows.lines, 2, 776.0) == 4.0, (
        "net zero")
    assert cols.cell_px == sawtooth_file.mean_cell_px(4.0, cols.lines, 2, 776.0) < 4.0
    assert [(j.position_px, j.size_px) for j in file.joints_cols] == [(639.5, 1.5)]
    assert file.joints_rows == () and rows.verdict == lists.LIST_VERDICT
    assert file.notes["list_family"] == "edge" and file.notes["signs"] == "every line the list's"
    assert file.notes["device_px"] == "the list's pitch block"
    sawtooth_file.write(file, tmp_path / "port.sawtooth.json")
    assert sawtooth_file.read(tmp_path / "port.sawtooth.json") == file


def test_a_region_whose_device_size_nobody_reads_gives_its_lines_the_declared_cell(
        scan, monkeypatch, tmp_path):
    """The format wants a cell size wherever a line stands (`sawtooth_file.read`'s contract):
    where the list has no pitch block and pass 1 reads no device size on the region, its lines'
    cell size is the format's formula on the declared cell, said in the notes."""
    monkeypatch.setattr(detect, "suspect_axis",
                        lambda *_args, **_kwargs: {"measured": False, "reason": "planted"})
    file = lists.file_of_list(_lab_list(2), scan, "loss", "lab.json")
    (region,) = file.regions
    for axis in (region.rows, region.cols):
        assert axis.device_px is None and axis.lines
        assert axis.cell_px == sawtooth_file.mean_cell_px(scan.declared_px, axis.lines, 2,
                                                          776.0)
    unread = file.notes["device_px_unread"]
    assert len(unread) == 2 and all("from the declared cell" in note for note in unread)
    sawtooth_file.write(file, tmp_path / "lab.sawtooth.json")


def test_the_device_pass_runs_its_bands_on_the_workers_given(scan, monkeypatch):
    """Where the list has no pitch block, every region's axis reads its device size with pass 1
    (`detect.suspect_axis`), its bands on the count of workers `file_of_list` is given."""
    counts = []

    def recorded(*_args, workers, **_kwargs):
        counts.append(workers)
        return {"measured": True, "pitch": 4.0, "reason": ""}
    monkeypatch.setattr(detect, "suspect_axis", recorded)
    lists.file_of_list(_lab_list(2), scan, "loss", "lab.json", workers=3)
    assert counts == [3, 3]


def test_a_device_size_off_the_declared_pitch_is_not_taken_and_the_notes_say_so(
        scan, monkeypatch):
    """THE DECLARED-PITCH CHECK as the measuring mode applies it (`measure.held_pitch`): pass 1
    locked on the dot pitch (2 px of a declared 4 px cell, k = 2) would write a cell size k times
    too small; it is not taken, the lines' cell size is the declared cell's, and the notes give
    the reading and its departure."""
    monkeypatch.setattr(detect, "suspect_axis",
                        lambda *_args, **_kwargs: {"measured": True, "pitch": 2.0,
                                                   "reason": ""})
    file = lists.file_of_list(_lab_list(2), scan, "loss", "lab.json")
    (region,) = file.regions
    for axis in (region.rows, region.cols):
        assert axis.device_px is None and axis.lines
        assert axis.cell_px == sawtooth_file.mean_cell_px(scan.declared_px, axis.lines, 2,
                                                          776.0)
    unread = file.notes["device_px_unread"]
    assert len(unread) == 2 and all(
        "pass 1: the measured device pitch (2.000 px) departs from the declared cell pitch "
        "(4.000 px" in note and "by 50.0%, more than 15%" in note
        and "from the declared cell" in note for note in unread)
    assert file.notes["implied_dpi"] == {"rows": None, "cols": None}


@pytest.mark.parametrize("list_sign", ["loss", "gain"])
def test_the_lab_s_list_takes_its_signs_from_the_command_line(scan, list_sign):
    """The lab's lines carry no sign: refused without `--list-sign`; a loss keeps the line where
    it stands, a gain moves its END one cell on (the device size pass 1 reads on the region, the
    list having no pitch block), one dot either way at k = 2."""
    with pytest.raises(ValueError, match="2 of 2 lines of the list carry no sign"):
        lists.file_of_list(_lab_list(2), scan, None, "lab.json")
    file = lists.file_of_list(_lab_list(2), scan, list_sign, "lab.json")
    (region,) = file.regions
    sign = lists.LIST_SIGNS[list_sign]
    device = region.rows.device_px
    assert device == pytest.approx(4.0, abs=0.01) and region.cols.device_px == pytest.approx(
        4.0, abs=0.01)
    shift = 0.0 if list_sign == "loss" else device
    (row,), (col,) = region.rows.lines, region.cols.lines
    assert (row.sign, row.dots, col.sign, col.dots) == (sign, 1, sign, 1)
    assert np.array_equal(row.polyline, _spanned(scan, "rows", [[30.0, 100.0], [790.0, 101.0]],
                                                 shift))
    assert [(j.position_px, j.size_px) for j in file.joints_cols] == [(640.5, 1.4)]
    assert file.notes["signs"] == f"2 of 2 lines given the sign --list-sign {list_sign}"
    assert file.notes["device_px"] == "the detector's pass 1 on each region"
    assert file.notes["list_family"] == "lab-v2"


def test_a_lab_v1_joint_with_no_size_takes_the_others_median_or_is_refused(scan):
    file = lists.file_of_list(_lab_list(None), scan, "loss", "lab-v1.json")
    assert [(j.position_px, j.size_px) for j in file.joints_cols] == [(640.5, 1.2), (700.5, 1.2)]
    assert len(file.regions[0].cols.lines) == 1, "the wandering lines are the joints"
    assert file.notes["joints_sized_by_median"] == (
        "1 joints with no size given the median of the others")
    with pytest.raises(ValueError, match="2 joints of the list carry no size and none"):
        lists.file_of_list(_lab_list(None, (None, None)), scan, "loss", "lab-v1.json")


def test_a_list_line_is_given_to_every_region_it_crosses(scan):
    """Two regions side by side: the row line crosses both and is given to each, spanning each;
    the column line at x 300 crosses the left one only; a row line below both is given to
    none, said in the notes."""
    left = data.Region(scan.capture.capture_id, 0, (20, 20), 32, np.ones((4, 4), bool),
                       (776, 388), 1.0, 1.0)
    right = dataclasses.replace(left, region_index=1, origin_yx=(20, 408))
    two = dataclasses.replace(scan, regions=(left, right))
    listed = _lab_list(2)
    listed["rows"]["lines"].append({"points": [[30.0, 810.0], [790.0, 811.0]]})
    file = lists.file_of_list(listed, two, "loss", "lab.json")
    shape = scan.capture.shape_px
    for region, entry in zip((left, right), file.regions, strict=True):
        (line,) = entry.rows.lines
        first, last = convert.cross_span(region, "rows", shape)
        assert (line.polyline[0, 0], line.polyline[-1, 0]) == (first, last)
        assert np.allclose(line.polyline[:, 1], 100.0 + (line.polyline[:, 0] - 30.0) / 760.0)
    assert len(file.regions[0].cols.lines) == 1 and file.regions[1].cols.lines == ()
    assert file.notes["left_out"] == ["rows line at along 810.5 px: crosses no survey region"]


def test_a_list_of_another_scan_or_another_k_is_refused(scan):
    with pytest.raises(ValueError, match="the list is of scan " + "ab" * 32):
        lists.file_of_list(_port_list("ab" * 32), scan, None, "port.json")
    with pytest.raises(ValueError, match="model a cell of 2 dots; the format has 3"):
        lists.file_of_list(_lab_list(2), dataclasses.replace(scan, k=3), "loss", "lab.json")
    with pytest.raises(ValueError, match="measured at k = 2, the format has k = 3"):
        lists.file_of_list(_port_list(None), dataclasses.replace(scan, k=3), None, "port.json")
    with pytest.raises(ValueError, match="version 'x' is none this reads"):
        lists.file_of_list({"version": "x"}, scan, None, "x.json")


def test_the_command_writes_a_list_s_file(tmp_path, capsys):
    path = support.gate_tiff(tmp_path / "gate.tiff")
    listed = tmp_path / "lab.json"
    listed.write_text(json.dumps(_lab_list(2)))
    argv = [str(path), "--dpi", "1200", "--format", support.GATE_FORMAT, "--list", str(listed),
            "--out", str(tmp_path / "out")]
    assert command.main(argv) == 1
    assert "carry no sign: give --list-sign loss or gain" in capsys.readouterr().err
    assert command.main([*argv, "--list-sign", "loss"]) == 0
    file = sawtooth_file.read(tmp_path / "out" / "gate.sawtooth.json")
    assert file.capture.sha256 == intake.sha256_file(path) and file.notes["list"] == "lab.json"
    assert capsys.readouterr().out.startswith("gate.tiff: rows 1 lines 0 joints, cols 1 lines "
                                              "1 joints; ")
