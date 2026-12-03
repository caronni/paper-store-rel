"""The sawtooth file, `holo-sawtooth-1` (`lib/sawtooth_file`; SAWTOOTH-SPLIT-2026-11-26 sections 4
and 5): written and read back equal, the fact the file gives, the cell size by the format's one
formula, each refusal of the contract on its own planted file (a file that is not a UTF-8 JSON
text among them), the refusals against the declared scan, the format compared as the receiver
resolves it, the event pane A draws a file from, `--sawtooth` on the command line, and the engine
on the bench engines of `_h3_facts`: the files read before the intake, each folded with its event
before the survey's, its k held to the format's, the survey minting the same windows and seating
the same rows with the file or without it, and a file and a `--resume` snapshot that do not go
together refused with the remedy beside the two that do.  The stepped page decoded from a file is
`test_h3_e2e_sims`'.
"""
from __future__ import annotations

import dataclasses
import json
import re
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pytest

from holo.receiver import cli, data, engine, snapshot, store_folds_steps
from holo.receiver.lib import sawtooth_file
from holo.receiver.tests import _h3_facts

SHA = "ab" * 32
SHAPE_PX = (600, 800)
K = 3
#: Two regions one above the other; a rows line spans scan x 20..779, a cols line its region's
#: scan y.
REGIONS = (
    data.Region(SHA, 0, (10, 20), 32, np.ones((8, 23), bool), (280, 760), 10.0, 1.0),
    data.Region(SHA, 1, (300, 20), 32, np.ones((8, 23), bool), (280, 760), 10.0, 1.0))
CAPTURE = sawtooth_file.CaptureEntry(sha256=SHA, shape_px=SHAPE_PX, channels=3,
                                     name="scan.tiff")
DECLARED = sawtooth_file.Declared(dpi=1200.0, dpi_forced=False, format_ref=_h3_facts.FORMAT_REF,
                                  cell_dots=K, cell_px=12.0)
#: Lines on both axes and both regions, both signs, a two-dot line, as (points, region, dots,
#: sign); joints of both signs as (position, size); a device size on two of the four axes.
LINES = {"rows": [([[20.0, 100.5], [779.0, 101.5]], 0, 1, 1),
                  ([[20.0, 400.5], [400.0, 401.0], [779.0, 401.25]], 1, 2, -1)],
         "cols": [([[10.0, 300.5], [289.0, 299.5]], 0, 1, -1),
                  ([[300.0, 500.5], [579.0, 501.5]], 1, 2, 1)]}
JOINTS = {"rows": [(250.5, 2.0), (450.5, -1.5)], "cols": [(600.5, -0.75)]}
DEVICE = {(0, "rows"): 12.0, (1, "cols"): 11.98}


def _file() -> sawtooth_file.SawtoothFile:
    return _h3_facts.sawtooth_file_of(CAPTURE, DECLARED, REGIONS, LINES, JOINTS,
                                      device_px=DEVICE, verdict="schedule",
                                      notes={"tool": "test"})


def _fact(file: sawtooth_file.SawtoothFile) -> data.CaptureSteps:
    """The fact `file` should give: its regions, its cell sizes, and its lines and joints."""
    def axis(name: str) -> data.StepAxis:
        lines = LINES[name]
        return _h3_facts.step_axis(
            polylines=[line[0] for line in lines], region=[line[1] for line in lines],
            dots=[line[2] for line in lines], sign=[line[3] for line in lines],
            joint_position_px=[j[0] for j in JOINTS[name]],
            joint_size_px=[j[1] for j in JOINTS[name]])

    cells = {(region.index, name): getattr(region, name).cell_px
             for region in file.regions for name in sawtooth_file.AXES}
    return _h3_facts.steps_fact(SHA, K, REGIONS, axis("rows"), axis("cols"), cell_px=cells)


def _scan(**changes: object) -> data.Capture:
    capture = data.Capture(capture_id=SHA, path=Path("scan.tiff"), dpi=1200.0,
                           shape_px=SHAPE_PX, channels=3, platen_backing=0.9, levels=(),
                           plane_dir=Path("planes"))
    return dataclasses.replace(capture, **changes)


# ---------------------------------------------------------------------- the file and the fact

def test_write_then_read_gives_an_equal_file_and_the_same_text(tmp_path):
    file = _file()
    first, second = tmp_path / "a.json", tmp_path / "b.json"
    sawtooth_file.write(file, first)
    sawtooth_file.write(sawtooth_file.read(first), second)
    assert sawtooth_file.read(first) == file
    text = first.read_text()
    assert second.read_text() == text and text.endswith("}\n")
    assert str(tmp_path) not in text
    assert json.loads(text)["format"] == sawtooth_file.FORMAT


def test_the_fact_is_the_file_s_regions_cell_sizes_lines_and_joints(tmp_path):
    """`to_fact`: the file's regions (index, corner, extent), per region and axis its cell size
    (a null one NaN), every line with its region's index, and the joints, through a write and
    a read as well."""
    file = _file()
    fact = sawtooth_file.to_fact(file)
    assert store_folds_steps.profiles_equal(fact, _fact(file))
    assert fact.region_index.tolist() == [0, 1]
    assert fact.region_origin_yx.tolist() == [[10, 20], [300, 20]]
    assert fact.region_extent_px.tolist() == [[280, 760], [280, 760]]
    assert np.isfinite(fact.cell_px).all()
    path = tmp_path / "steps.json"
    sawtooth_file.write(file, path)
    assert store_folds_steps.profiles_equal(sawtooth_file.to_fact(sawtooth_file.read(path)),
                                            fact)
    bare = dataclasses.replace(file, regions=(dataclasses.replace(
        file.regions[0], rows=dataclasses.replace(file.regions[0].rows, lines=(),
                                                  cell_px=None)),))
    assert np.isnan(sawtooth_file.to_fact(bare).cell_px[0, 0])
    assert sawtooth_file.to_fact(bare).cell_px[0, 1] == file.regions[0].cols.cell_px


def test_the_cell_size_is_the_format_s_one_formula():
    """SAWTOOTH-SPLIT-2026-11-26 section 5: `cell = device / (1 + device D / E)`, D the cells
    the lines lose (sum of sign times dots over k) and E the region's extent along the axis; a
    net-zero schedule keeps the device size, a loss shortens the mean cell (by its dots: a
    two-dot line loses two thirds of a cell at k = 3) and a gain lengthens it.  The lines carry
    real points, which the formula must not read (a line is read for its dots and sign alone)."""
    def line(dots: int, sign: int) -> sawtooth_file.LineEntry:
        return sawtooth_file.LineEntry(np.array([[3.0, 100.5], [896.0, 101.5]]), dots, sign)

    assert sawtooth_file.mean_cell_px(6.0, [line(1, 1)] * 14, 3, 2688.0) == (
        6.0 / (1.0 + 6.0 * (14 / 3) / 2688.0))
    assert sawtooth_file.mean_cell_px(6.0, [line(2, 1)], 3, 900.0) == (
        6.0 / (1.0 + 6.0 * (2 / 3) / 900.0))
    assert sawtooth_file.mean_cell_px(6.0, [line(2, 1), line(2, -1)], 3, 900.0) == 6.0
    assert sawtooth_file.mean_cell_px(6.0, [line(1, -1)], 3, 900.0) > 6.0
    assert sawtooth_file.mean_cell_px(6.0, [], 3, 900.0) == 6.0
    assert sawtooth_file.mean_cell_px(12.0, _file().regions[0].rows.lines, K, 280.0) < 12.0


def test_a_file_with_no_region_is_an_empty_fact_and_an_unmeasured_event():
    empty = dataclasses.replace(_file(), regions=(), joints_rows=(), joints_cols=())
    fact = sawtooth_file.to_fact(empty)
    assert fact.region_index.shape == (0,) and fact.cell_px.shape == (0, 2)
    assert not fact.rows.polylines
    event = sawtooth_file.to_event(empty, fact)
    assert not event.measured and event.reason == sawtooth_file.NO_REGION_REASON
    assert not event.rows.measured and event.rows.reason == sawtooth_file.NO_REGION_REASON


# ------------------------------------------------------------------------- the contract

def _line(document: dict, axis: str = "rows") -> dict:
    return document["regions"][0]["axes"][axis]["lines"][0]


def _set(path: tuple, value: object) -> Callable[[dict], None]:
    def plant(document: dict) -> None:
        target = document
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return plant


REFUSALS = (
    ("format", _set(("format",), "holo-sawtooth-0"), r"format: 'holo-sawtooth-0'"),
    ("sign-zero", lambda d: _line(d).update(sign=0),
     r"regions\[0\]\.axes\.rows\.lines\[0\]\.sign: 0 is not \+1 or -1"),
    ("sign-two", lambda d: _line(d).update(sign=2), r"lines\[0\]\.sign: 2 is not"),
    ("dots-zero", lambda d: _line(d).update(dots=0), r"lines\[0\]\.dots: 0 is under 1"),
    ("dots-float", lambda d: _line(d).update(dots=1.5), r"lines\[0\]\.dots: an integer"),
    ("dots-wide", lambda d: _line(d).update(dots=128), r"lines\[0\]\.dots: 128 is over 127"),
    ("one-point", lambda d: _line(d).update(points=[[20.0, 100.5]]),
     r"lines\[0\]\.points: 1 points, at least two"),
    ("nan-point", lambda d: _line(d)["points"][1].__setitem__(1, float("nan")),
     r"lines\[0\]\.points\[1\]\[1\]: nan is not finite"),
    ("short-rows", lambda d: _line(d)["points"][1].__setitem__(0, 700.0),
     r"regions\[0\]\.axes\.rows\.lines\[0\]: spans 20\.0\.\.700\.0 px across, its region "
     r"20\.\.779 px"),
    ("short-cols", lambda d: _line(d, "cols")["points"][0].__setitem__(0, 12.5),
     r"regions\[0\]\.axes\.cols\.lines\[0\]: spans 12\.5\.\.289\.0"),
    ("joint-zero", lambda d: d["joints"]["rows"][0].update(size_px=0.0),
     r"joints\.rows\[0\]\.size_px: a joint's size is nonzero"),
    ("joint-inf", lambda d: d["joints"]["cols"][0].update(size_px=float("inf")),
     r"joints\.cols\[0\]\.size_px: inf is not finite"),
    ("region-twice", lambda d: d["regions"][1].update(index=0),
     r"regions\[1\]\.index: region 0 is listed twice"),
    ("region-capture", lambda d: d["regions"][0].update(index=-1),
     r"regions\[0\]\.index: -1 is under 0"),
    ("region-wide", lambda d: d["regions"][0].update(index=32768),
     r"regions\[0\]\.index: 32768 is over 32767"),
    ("unknown-key", lambda d: _line(d).update(kind="line"), r"lines\[0\]: missing \[\], "
     r"unknown \['kind'\]"),
    ("cell-null", lambda d: d["regions"][0]["axes"]["rows"].update(cell_px=None),
     r"regions\[0\]\.axes\.rows\.cell_px: null where 1 lines stand"),
    ("cell-no-line", lambda d: d["regions"][1]["axes"]["cols"].update(lines=[]),
     r"regions\[1\]\.axes\.cols\.cell_px: [0-9.]+ where no line stands"),
    ("cell-zero", lambda d: d["regions"][0]["axes"]["rows"].update(cell_px=0.0),
     r"regions\[0\]\.axes\.rows\.cell_px: 0\.0 is not positive"),
    ("dropped-k-dots", lambda d: _line(d).update(dots=K),
     r"regions\[0\]\.axes\.rows\.lines\[0\]\.dots: a dropped line of 3 dots, where a cell has "
     r"3 \(declared\.cell_dots\)"),
    ("joints-at-one-position", lambda d: d["joints"]["rows"][1].update(position_px=250.5),
     r"joints\.rows\[1\]\.position_px: 250\.5 is where joints\.rows\[0\] stands"),
)


@pytest.mark.parametrize("plant,message", [row[1:] for row in REFUSALS],
                         ids=[row[0] for row in REFUSALS])
def test_read_refuses_a_file_that_breaks_the_contract_naming_the_entry(
        tmp_path: Path, plant: Callable[[dict], None], message: str) -> None:
    good = tmp_path / "good.json"
    sawtooth_file.write(_file(), good)
    document = json.loads(good.read_text())
    plant(document)
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(document))
    with pytest.raises(ValueError, match=message):
        sawtooth_file.read(bad)


def test_a_line_one_pixel_inside_its_region_s_edge_is_accepted(tmp_path):
    good = tmp_path / "good.json"
    sawtooth_file.write(_file(), good)
    document = json.loads(good.read_text())
    _line(document)["points"][0][0] = 21.0
    _line(document)["points"][1][0] = 778.0
    good.write_text(json.dumps(document))
    sawtooth_file.read(good)


def test_a_repeated_line_of_k_dots_and_joints_apart_are_accepted(tmp_path):
    """The neighbours of two refusals: a repeated line of k dots (only a dropped one must keep
    a dot of its cell), and joints of one axis at two positions, and of two axes at one."""
    good = tmp_path / "good.json"
    sawtooth_file.write(_file(), good)
    document = json.loads(good.read_text())
    document["regions"][1]["axes"]["rows"]["lines"][0].update(dots=K)
    document["joints"]["cols"][0].update(position_px=250.5)
    good.write_text(json.dumps(document))
    file = sawtooth_file.read(good)
    assert file.regions[1].rows.lines[0].dots == K and file.regions[1].rows.lines[0].sign == -1


def test_a_file_that_is_not_a_utf8_json_text_is_refused_naming_the_file(tmp_path):
    """A scan given by mistake (a TIFF's header and bytes no UTF-8 text holds), and a UTF-8
    text that is not JSON, are refused naming the file."""
    tiff, text = tmp_path / "scan.tiff", tmp_path / "notes.txt"
    tiff.write_bytes(b"II*\x00\x08\x00\x00\x00" + bytes(range(128, 256)))
    text.write_text("capture: scan.tiff\n", encoding="utf-8")
    for path in (tiff, text):
        with pytest.raises(ValueError, match=rf"sawtooth file {re.escape(str(path))}: not a "
                                             rf"UTF-8 JSON text"):
            sawtooth_file.read(path)


WRITE_REFUSALS = (
    ("span", lambda r: dataclasses.replace(r, extent_px=(280, 780)),
     r"regions\[0\]\.axes\.rows\.lines\[0\]: spans"),
    ("cell-null", lambda r: dataclasses.replace(r, rows=dataclasses.replace(r.rows,
                                                                            cell_px=None)),
     r"regions\[0\]\.axes\.rows\.cell_px: null where 1 lines stand"),
    ("cell-no-line", lambda r: dataclasses.replace(r, rows=dataclasses.replace(r.rows,
                                                                               lines=())),
     r"regions\[0\]\.axes\.rows\.cell_px: [0-9.]+ where no line stands"),
    ("dropped-k-dots", lambda r: dataclasses.replace(r, rows=dataclasses.replace(
        r.rows, lines=(dataclasses.replace(r.rows.lines[0], dots=K),))),
     r"regions\[0\]\.axes\.rows\.lines\[0\]\.dots: a dropped line of 3 dots"),
)


@pytest.mark.parametrize("plant,message", [row[1:] for row in WRITE_REFUSALS],
                         ids=[row[0] for row in WRITE_REFUSALS])
def test_write_refuses_what_read_would_refuse(tmp_path, plant, message):
    region = plant(_file().regions[0])
    with pytest.raises(ValueError, match=message):
        sawtooth_file.write(dataclasses.replace(_file(), regions=(region,)), tmp_path / "x.json")
    assert not (tmp_path / "x.json").exists()


def test_write_refuses_two_joints_at_one_position(tmp_path):
    file = _file()
    twice = dataclasses.replace(file, joints_rows=file.joints_rows + file.joints_rows[:1])
    with pytest.raises(ValueError, match=r"joints\.rows\[2\]\.position_px: 250\.5 is where "
                                         r"joints\.rows\[0\] stands"):
        sawtooth_file.write(twice, tmp_path / "x.json")
    assert not (tmp_path / "x.json").exists()


CAPTURE_REFUSALS = (
    ("sha256", {"capture_id": "cd" * 32}, r"capture\.sha256: abab"),
    ("shape", {"shape_px": (600, 801)}, r"capture\.shape_px: \[600, 800\] is not the scan's"),
    ("dpi", {"dpi": 2400.0}, r"declared\.dpi: 1200\.0 is not the scan's 2400\.0"),
    ("forced", {"dpi_forced": True}, r"declared\.dpi_forced: False is not the scan's True"),
)


@pytest.mark.parametrize("changes,message", [row[1:] for row in CAPTURE_REFUSALS],
                         ids=[row[0] for row in CAPTURE_REFUSALS])
def test_check_capture_refuses_a_file_that_is_not_the_scan_s(changes, message):
    sawtooth_file.check_capture(_file(), _scan(), _h3_facts.FORMAT_REF)
    with pytest.raises(ValueError, match=message):
        sawtooth_file.check_capture(_file(), _scan(**changes), _h3_facts.FORMAT_REF)


def test_check_capture_refuses_a_file_of_another_format():
    with pytest.raises(ValueError, match=r"declared\.format_ref: 'c3-k-r0550@7x7' is not the "
                                         r"decode's 'c3-k-r0550@10x10'"):
        sawtooth_file.check_capture(_file(), _scan(), "c3-k-r0550@10x10")
    unknown = dataclasses.replace(_file(), declared=dataclasses.replace(
        DECLARED, format_ref="c3-k-r0550"))
    with pytest.raises(ValueError, match=r"declared\.format_ref: 'c3-k-r0550' is no format: "):
        sawtooth_file.check_capture(unknown, _scan(), _h3_facts.FORMAT_REF)


def test_check_capture_compares_the_format_as_the_receiver_resolves_it():
    """The same format in another case, or by its canonical id, is the decode's format
    (`identity.resolve_format_ref` lower-cases and resolves the sugar to the row's id)."""
    for ref in (_h3_facts.FORMAT_REF.upper(), "1i200-k-r0550-p100-v1@7x7"):
        sawtooth_file.check_capture(_file(), _scan(), ref)
        respelt = dataclasses.replace(_file(), declared=dataclasses.replace(
            DECLARED, format_ref=ref))
        sawtooth_file.check_capture(respelt, _scan(), _h3_facts.FORMAT_REF)


# ------------------------------------------------------------------------------ the event

def test_the_event_carries_the_fact_s_lines_and_the_file_s_regions_as_given():
    """`to_event`: per axis the folded fact's lines as read-only (y, x) views of its own arrays
    (the fact's arrays keep their flags), their signs and regions, and its joints as (position,
    signed size); per region and axis the file's measured flag, reason, verdict, `device_px` and
    `cell_px` as the file gives them, None where it gives none.  No kind, no gate number."""
    file = _file()
    fact = sawtooth_file.to_fact(file)
    event = sawtooth_file.to_event(file, fact)
    assert isinstance(event, data.StepsMeasured)
    assert (event.capture, event.measured, event.reason, event.k) == (SHA, True, "", K)
    for name in sawtooth_file.AXES:
        axis, mark = getattr(fact, name), getattr(event, name)
        assert (mark.axis, mark.measured, mark.reason) == (name, True, "")
        assert len(mark.lines_yx) == len(axis.polylines) == 2
        for drawn, stored in zip(mark.lines_yx, axis.polylines, strict=True):
            assert np.shares_memory(drawn, stored) and not drawn.flags.writeable
            assert np.array_equal(drawn, stored[:, ::-1] if name == "rows" else stored)
            assert stored.flags.writeable, "the fact's own array stays as it was"
        assert mark.line_region == (0, 1)
        assert mark.regions == tuple(
            (region.index, True, "", "schedule", getattr(region, name).device_px,
             getattr(region, name).cell_px) for region in file.regions)
        assert all(row[5] is not None for row in mark.regions), "a line stands on every region"
    assert (event.rows.line_sign, event.cols.line_sign) == ((1, -1), (-1, 1))
    assert event.rows.joints == ((250.5, 2.0), (450.5, -1.5))
    assert event.cols.joints == ((600.5, -0.75),)
    assert [row[4] for row in event.rows.regions] == [12.0, None]
    assert [row[4] for row in event.cols.regions] == [None, 11.98]
    unread = dataclasses.replace(file, regions=(dataclasses.replace(
        file.regions[0], cols=dataclasses.replace(
            file.regions[0].cols, measured=False, reason="left out", lines=(), cell_px=None)),
        file.regions[1]))
    mark = sawtooth_file.to_event(unread, sawtooth_file.to_fact(unread)).cols
    assert mark.regions[0] == (0, False, "left out", "schedule", None, None)
    assert mark.measured and mark.reason == "region 0: left out"


# --------------------------------------------------------------------- the command line

def test_the_command_line_takes_two_files(tmp_path):
    args = cli._build_parser().parse_args([
        "decode", "a.tiff", "b.tiff", "--dpi", "1200", "--dpi", "1200",
        "--format", _h3_facts.FORMAT_REF, "--out", str(tmp_path / "out.bin"),
        "--run-dir", str(tmp_path / "run"), "--sawtooth", "a.json", "--sawtooth", "b.json"])
    assert cli._request(args).sawtooth == (Path("a.json"), Path("b.json"))
    args = cli._build_parser().parse_args([
        "decode", "a.tiff", "--dpi", "1200", "--format", _h3_facts.FORMAT_REF,
        "--out", str(tmp_path / "out.bin"), "--run-dir", str(tmp_path / "run")])
    assert cli._request(args).sawtooth == ()


# ------------------------------------------------------------------------- the engine

def _bench_file(tmp_path: Path, name: str = "steps.json", sha: str = _h3_facts.CAPTURE_ID, *,
                cell_dots: int = K, format_ref: str = _h3_facts.FORMAT_REF) -> Path:
    """A file for the bench's capture (`_h3_facts.capture`, its survey's one region at the
    origin, 2048 px a side): a loss line on each axis across the region and a joint on each."""
    capture = sawtooth_file.CaptureEntry(sha256=sha, shape_px=(4096, 4096), channels=1,
                                         name="scan.tiff")
    declared = sawtooth_file.Declared(dpi=1200.0, dpi_forced=False, format_ref=format_ref,
                                      cell_dots=cell_dots, cell_px=4.0)
    path = tmp_path / name
    sawtooth_file.write(_h3_facts.sawtooth_file_of(
        capture, declared, _h3_facts.survey().regions,
        {"rows": [([[0.0, 95.5], [2047.0, 96.5]], 0, 1, 1)],
         "cols": [([[0.0, 703.5], [2047.0, 701.5]], 0, 2, -1)]},
        {"rows": [(511.5, 2.0)], "cols": [(1279.5, -2.0)]}), path)
    return path


def _read(*paths: Path) -> tuple[tuple[Path, sawtooth_file.SawtoothFile], ...]:
    """The files as `_start` hands them to `_fold_sawtooth`, read before the intake."""
    return tuple((path, sawtooth_file.read(path)) for path in paths)


def test_a_file_s_fact_and_event_fold_before_the_survey_and_the_survey_mints(tmp_path):
    """`_fold_sawtooth` on a bench: the file's fact stands, no window yet, and one
    `StepsMeasured` is appended carrying the fact's lines and joints; the survey's fold then
    mints windows, and no second event follows.  That they are the windows a bench with no file
    mints is `test_a_run_with_a_file_has_the_frontier_of_a_run_without_one`'s and
    `test_h3_steps_facts`' (`test_the_survey_s_fold_mints_the_same_windows_...`)."""
    instance = _h3_facts.new_engine()
    capture = _h3_facts.capture()
    instance._ingest(capture)
    path = _bench_file(tmp_path)
    seen = len(instance._events)
    instance._fold_sawtooth(_read(path), (capture,), None)
    standing = instance.capture_steps(_h3_facts.CAPTURE_ID)
    assert store_folds_steps.profiles_equal(
        standing, sawtooth_file.to_fact(sawtooth_file.read(path)))
    assert instance.windows() == ()
    (event,) = instance._events[seen:]
    assert isinstance(event, data.StepsMeasured) and event.capture == _h3_facts.CAPTURE_ID
    for name in sawtooth_file.AXES:
        stored, mark = getattr(standing, name), getattr(event, name)
        assert len(mark.lines_yx) == len(stored.polylines) == 1
        assert all(np.shares_memory(drawn, points)
                   for drawn, points in zip(mark.lines_yx, stored.polylines, strict=True))
        assert len(mark.joints) == stored.joint_position_px.size == 1
    instance._ingest(_h3_facts.survey())
    assert instance.windows()
    assert sum(isinstance(e, data.StepsMeasured) for e in instance._events) == 1


def _bench_start(monkeypatch: pytest.MonkeyPatch, **request: object) -> engine._Engine:
    """A bench engine started as a decode starts (`_start`), the bench's request with `request`
    changed (its files, its `--resume`), its intake replaced by the bench's capture and one
    declared native plane."""
    instance = engine._Engine(dataclasses.replace(_h3_facts.new_engine()._request, **request),
                              [])
    return _h3_facts.start_as_decode(instance, _h3_facts.capture(), ("g",), monkeypatch)


def _started(monkeypatch: pytest.MonkeyPatch, sawtooth: tuple[Path, ...]) -> engine._Engine:
    """`_bench_start` with `sawtooth` its files, then its survey folded."""
    instance = _bench_start(monkeypatch, sawtooth=sawtooth)
    instance._ingest(_h3_facts.survey())
    return instance


def test_a_run_with_a_file_has_the_frontier_of_a_run_without_one(tmp_path, monkeypatch):
    """With no `steps` row, a run given a file and a run given none differ by the fact and its
    event alone: the same windows, the same bookmarks and seats, the same frontier, and every
    other event the same."""
    path = _bench_file(tmp_path)
    plain = _started(monkeypatch, ())
    filed = _started(monkeypatch, (path,))
    assert plain.capture_steps(_h3_facts.CAPTURE_ID) is None
    assert filed.capture_steps(_h3_facts.CAPTURE_ID) is not None
    assert filed.windows() == plain.windows() and plain.windows()
    assert filed._bookmarks == plain._bookmarks
    assert sorted(filed._frontier) == sorted(plain._frontier) and plain._frontier
    others = [event for event in filed._events if not isinstance(event, data.StepsMeasured)]
    assert len(others) == len(filed._events) - 1
    assert others == list(plain._events)


def test_start_folds_the_files_after_the_captures_and_before_the_resume(tmp_path,
                                                                     monkeypatch):
    path = _bench_file(tmp_path)
    request = dataclasses.replace(_h3_facts.new_engine()._request, sawtooth=(path,),
                                  resume=tmp_path / "snapshot")
    instance = engine._Engine(request, [])
    capture = _h3_facts.capture()
    monkeypatch.setattr(engine, "_intake_run", lambda request, row: ((capture,), (), ()))
    monkeypatch.setattr(engine.snapshot, "read", lambda path: ())
    standing_at_replay = []
    monkeypatch.setattr(instance, "_replay", lambda facts: standing_at_replay.append(
        instance.capture_steps(_h3_facts.CAPTURE_ID)))
    instance._start()
    assert len(standing_at_replay) == 1
    assert store_folds_steps.profiles_equal(
        standing_at_replay[0], sawtooth_file.to_fact(sawtooth_file.read(path)))


def test_start_refuses_a_malformed_file_before_the_intake(tmp_path, monkeypatch):
    """A file `read` refuses (here a scan given by mistake) is refused at the start of the run,
    before the intake decimates any scan and before the run dir is made."""
    bad = tmp_path / "scan.tiff"
    bad.write_bytes(b"II*\x00" + bytes(range(128, 256)))
    request = dataclasses.replace(_h3_facts.new_engine()._request, sawtooth=(bad,),
                                  run_dir=tmp_path / "run")
    instance = engine._Engine(request, [])
    intakes = []
    monkeypatch.setattr(engine, "_intake_run", lambda request, row: intakes.append(request))
    with pytest.raises(ValueError, match=rf"sawtooth file {re.escape(str(bad))}: not a UTF-8"):
        instance._start()
    assert intakes == [] and not (tmp_path / "run").exists()


def test_a_file_for_an_undeclared_scan_is_refused_naming_the_file(tmp_path):
    instance = _h3_facts.new_engine()
    capture = _h3_facts.capture()
    instance._ingest(capture)
    path = _bench_file(tmp_path, sha="cd" * 32)
    named = rf"sawtooth file {re.escape(str(path))}: capture cdcd.* is none of the declared scans"
    with pytest.raises(ValueError, match=named):
        instance._fold_sawtooth(_read(path), (capture,), None)
    assert instance.capture_steps(_h3_facts.CAPTURE_ID) is None


def test_a_second_file_for_one_scan_is_refused_naming_the_file(tmp_path):
    instance = _h3_facts.new_engine()
    capture = _h3_facts.capture()
    instance._ingest(capture)
    first, second = _bench_file(tmp_path, "a.json"), _bench_file(tmp_path, "b.json")
    named = (rf"sawtooth file {re.escape(str(second))}: a second file for scan scan\.tiff "
             rf"\(the first: {re.escape(str(first))}\)")
    with pytest.raises(ValueError, match=named):
        instance._fold_sawtooth(_read(first, second), (capture,), None)


def test_a_file_that_is_not_its_scan_s_is_refused_naming_the_file(tmp_path):
    instance = _h3_facts.new_engine()
    capture = dataclasses.replace(_h3_facts.capture(), dpi=2400.0)
    instance._ingest(capture)
    path = _bench_file(tmp_path)
    named = rf"sawtooth file {re.escape(str(path))}: declared\.dpi: 1200\.0"
    with pytest.raises(ValueError, match=named):
        instance._fold_sawtooth(_read(path), (capture,), None)


def test_a_file_whose_k_is_not_the_format_s_is_refused_naming_the_file(tmp_path):
    """The file's k is the k the mapping divides by: held to the format's dots per cell
    (`color_sites.cell_dots_of`, 3 on the bench's c3 row), and refused naming the file and the
    entry where it is not; the bench's own k folds."""
    instance = _h3_facts.new_engine()
    capture = _h3_facts.capture()
    instance._ingest(capture)
    path = _bench_file(tmp_path, cell_dots=2)
    named = (rf"sawtooth file {re.escape(str(path))}: declared\.cell_dots: 2 is not the "
             rf"format's 3")
    with pytest.raises(ValueError, match=named):
        instance._fold_sawtooth(_read(path), (capture,), None)
    assert instance.capture_steps(_h3_facts.CAPTURE_ID) is None
    instance._fold_sawtooth(_read(_bench_file(tmp_path, "k3.json")), (capture,), None)
    assert instance.capture_steps(_h3_facts.CAPTURE_ID).k == K


def test_a_file_of_the_decode_s_format_in_another_case_folds(tmp_path):
    instance = _h3_facts.new_engine()
    capture = _h3_facts.capture()
    instance._ingest(capture)
    path = _bench_file(tmp_path, format_ref=_h3_facts.FORMAT_REF.upper())
    instance._fold_sawtooth(_read(path), (capture,), None)
    assert instance.capture_steps(_h3_facts.CAPTURE_ID) is not None


# ------------------------------------------------------------- a file with a resume

def _resumed(tmp_path: Path, monkeypatch, facts: tuple[object, ...], path: Path
             ) -> engine._Engine:
    """`_bench_start` with `--sawtooth path` and `--resume` a snapshot holding `facts` (written
    with `snapshot.write`)."""
    held = tmp_path / snapshot.NAME
    snapshot.write(held, facts)
    return _bench_start(monkeypatch, sawtooth=(path,), resume=held)


def test_a_resume_holding_another_line_list_is_refused_with_its_remedy(tmp_path, monkeypatch):
    path = _bench_file(tmp_path)
    other = _h3_facts.capture_steps()
    assert not store_folds_steps.profiles_equal(
        other, sawtooth_file.to_fact(sawtooth_file.read(path)))
    held = re.escape(str(tmp_path / snapshot.NAME))
    named = (rf"sawtooth file {re.escape(str(path))}: the snapshot {held} holds another line "
             rf"list for capture {_h3_facts.CAPTURE_ID} \(scan\.tiff\): resume without "
             rf"--sawtooth to keep the snapshot's list, or resume from the snapshot "
             rf"'sawtooth --facts' writes, which holds none")
    with pytest.raises(ValueError, match=named):
        _resumed(tmp_path, monkeypatch, (other, _h3_facts.survey()), path)


def test_a_resume_holding_placements_and_no_line_list_is_refused_with_its_remedy(
        tmp_path, monkeypatch):
    """The snapshot's placements were fitted without the file: refused, naming the file, the
    snapshot and the count of the capture's placements (a placement of another capture is not
    counted), with the remedy."""
    path = _bench_file(tmp_path)
    mine = _h3_facts.placement()
    theirs = _h3_facts.placement(wid=("cd" * 32,) + _h3_facts.WINDOW_ID[1:])
    held = tmp_path / snapshot.NAME
    named = (rf"sawtooth file {re.escape(str(path))}: the snapshot {re.escape(str(held))} holds "
             rf"2 placements of capture {_h3_facts.CAPTURE_ID} \(scan\.tiff\) fitted without "
             rf"a line list: decode afresh with the file, or run 'sawtooth scan\.tiff --dpi N "
             rf"--format REF --facts {re.escape(str(held))}', whose snapshot holds the windows "
             rf"and certificates and no placement, then the next step it prints")
    second = dataclasses.replace(mine, window_id=_h3_facts.WINDOW_ID[:3] + ((0, 64, 64, 128),))
    with pytest.raises(ValueError, match=named):
        _resumed(tmp_path, monkeypatch, (_h3_facts.survey(), mine, second, theirs), path)


@pytest.mark.parametrize("kind", ["facts-snapshot", "same-list"])
def test_a_resume_of_the_facts_snapshot_s_kind_or_with_the_same_list_folds(tmp_path, monkeypatch,
                                                                         kind):
    """The accepted neighbours: a snapshot with the capture's windows and no placement and no
    line list (what `sawtooth --facts` writes), and one holding the file's own list; the file's
    fact stands and the snapshot's windows are replayed."""
    path = _bench_file(tmp_path)
    live = _h3_facts.new_engine()
    live._ingest(_h3_facts.capture())
    if kind == "same-list":
        live._ingest(sawtooth_file.to_fact(sawtooth_file.read(path)))
    live._ingest(_h3_facts.survey())
    facts = snapshot.collect(live)
    assert not any(isinstance(fact, data.Placement) for fact in facts)
    instance = _resumed(tmp_path, monkeypatch, facts, path)
    assert store_folds_steps.profiles_equal(
        instance.capture_steps(_h3_facts.CAPTURE_ID),
        sawtooth_file.to_fact(sawtooth_file.read(path)))
    assert instance.windows() == live.windows() and instance.windows()


def test_resume_agrees_reads_the_file_s_capture_alone(tmp_path):
    """Another capture's line list and placements in the snapshot leave the file's capture
    free (`store_folds_steps.resume_agrees` direct)."""
    fact = sawtooth_file.to_fact(sawtooth_file.read(_bench_file(tmp_path)))
    elsewhere = ("cd" * 32,) + _h3_facts.WINDOW_ID[1:]
    store_folds_steps.resume_agrees(
        fact, tmp_path / "steps.json", _h3_facts.capture(), tmp_path / snapshot.NAME,
        (_h3_facts.capture_steps("cd" * 32), _h3_facts.placement(wid=elsewhere)))
