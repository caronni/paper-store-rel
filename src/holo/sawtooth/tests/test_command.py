"""`./confetti.py sawtooth` (`holo.sawtooth.__main__`, SAWTOOTH-SPLIT-2026-11-26 section 6) on a
small planted scan: the planted gate raster (`_detect_support.gate_tiff`, k = 2, 4 px cells, row
lines at gaps of 9 to 17 cells, a column line every 13 cells, all one-dot losses, two lossy column
joints) declared at 1100 dpi, so that its 1/300 in cell is declared 3.667 px and measures 4 px.
One run for the module (1.1 s: the intake, the survey, the measurement and the write), read by
every test, with what it opened and measured, of which the written file is the composition
byte for byte; the refusals of the command line run no scan.

The file the receiver's reader accepts carries the survey's one region, every planted row line at
its END by centre and the column lines the detector reads (11 of 15, 2026-11-26: four column lines
beside the planted joints read as joints, the detector's own fault, SAWTOOTH-SPLIT section 9), all
losses, each spanning its region; per axis the mean cell by the file's formula; and the implied
dpi, the scan's true 1200.  Seven of the eleven column lines are measured one whole cell before
their END (2026-11-26, the detector's "lines a cell off", section 9): the content reads none of
them ("a content boundary a cell from the measured END"), the axis rule gives them the axis's
loss, and the file carries them where the detector measured them; the law below is the
detector's recorded limit, at the END or one whole cell before it (test_gate's LINE_END law).
"""
from __future__ import annotations

import contextlib
import io

import numpy as np
import pytest

from holo import cli as holo_cli
from holo.receiver import cli as receiver_cli
from holo.receiver.lib import sawtooth_file
from holo.receiver.plugins import intake
from holo.sawtooth import __main__ as command
from holo.sawtooth import convert
from holo.sawtooth import scan as scan_mod
from holo.sawtooth.tests import _detect_rasters as raster
from holo.sawtooth.tests import _detect_support as support

DPI = 1100.0
#: The detector's line at place: within a quarter cell of its planted END, or of one whole cell
#: before it (test_detect's AT_PLACE_CELLS, the README of measure/e049_blind_steps).
CELL_PX = 4.0
AT_PLACE_PX = 0.25 * CELL_PX


@pytest.fixture(scope="module")
def ran(tmp_path_factory):
    """The command on the planted scan: (scan, out folder, exit code, stdout, stderr, what the
    command opened and measured: the scan, the measuring call with the scan's planes at it, and
    the measured parts)."""
    root = tmp_path_factory.mktemp("sawtooth-command")
    scan = support.gate_tiff(root / "gate.tiff")
    out, err = io.StringIO(), io.StringIO()
    held: dict[str, object] = {}
    opener, measurer = command.open_scan, command.measure.measure_capture

    def opened(*args):
        held["scan"] = opener(*args)
        return held["scan"]

    def measured(*args, **kwargs):
        held["call"] = (args, kwargs, held["scan"].planes())
        held["parts"] = measurer(*args, **kwargs)
        return held["parts"]
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(command, "open_scan", opened)
        patch.setattr(command.measure, "measure_capture", measured)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = command.main([str(scan), "--dpi", str(DPI), "--format", support.GATE_FORMAT,
                                 "--out", str(root / "out")])
    return scan, root / "out", code, out.getvalue(), err.getvalue(), held


def _written(ran) -> sawtooth_file.SawtoothFile:
    scan, out, code, _stdout, stderr, _held = ran
    assert code == 0, stderr
    return sawtooth_file.read(out / "gate.sawtooth.json")


def test_the_file_is_the_scan_s_and_the_reader_accepts_it(ran):
    file = _written(ran)
    scan = ran[0]
    assert file.capture == sawtooth_file.CaptureEntry(intake.sha256_file(scan), (818, 818), 1,
                                                      "gate.tiff")
    assert file.declared == sawtooth_file.Declared(DPI, False, support.GATE_FORMAT, 2,
                                                   DPI / 300.0)
    (region,) = file.regions
    assert (region.index, region.origin_yx, region.extent_px) == (0, (20, 20), (776, 776))
    assert file.notes["tool"] == convert.TOOL and file.notes["left_out"] == []


def test_the_planted_lines_stand_with_their_signs_spanning_their_region(ran):
    """Every file line at a planted line's END by centre (the planted END in px edges at the px
    edge of the line's cross position, less 1/2), or one whole cell before it, within a quarter
    cell over its points, of the planted sign; every planted row line found, at its END; every
    line spanning the region across its axis."""
    file = _written(ran)
    _plane, truth = support.gate_raster()
    (region,) = file.regions
    for axis in sawtooth_file.AXES:
        first, last = convert.cross_span(region, axis, file.capture.shape_px)
        found = []
        for line in getattr(region, axis).lines:
            cross, along = line.polyline[:, 0], line.polyline[:, 1]
            assert (cross.min(), cross.max()) == (first, last), "spans its region"
            offs = [(float(np.median(along - [raster.true_end(truth, axis, t, c + 0.5) - 0.5
                                              for c in cross])), t)
                    for t, _sign, _dots in truth["lines"][axis]]
            off, planted = min((min(abs(o), abs(o + CELL_PX)), t) for o, t in offs)
            assert off <= AT_PLACE_PX, (axis, planted, off)
            if axis == "rows":
                assert min(abs(o) for o, _t in offs) <= AT_PLACE_PX, "the rows at their END"
            assert (line.sign, line.dots) == (1, 1), "the planted one-dot losses"
            found.append(planted)
        assert len(set(found)) == len(found)
        if axis == "rows":
            assert sorted(found) == [t for t, _sign, _dots in truth["lines"]["rows"]]
        else:
            assert len(found) >= 10
    assert file.joints_cols and all(j.size_px > 0 for j in file.joints_cols)
    assert file.joints_rows == ()
    for planted, _loss in support.GATE_RASTER_JOINTS_X:
        assert any(abs(j.position_px - (planted - 0.5)) < 4.0 for j in file.joints_cols), planted


def test_the_mean_cell_is_the_file_s_formula_on_its_own_lines(ran):
    file = _written(ran)
    (region,) = file.regions
    for axis in sawtooth_file.AXES:
        entry = getattr(region, axis)
        assert entry.verdict == "schedule" and abs(entry.device_px - 4.0) < 0.01
        assert entry.cell_px == sawtooth_file.mean_cell_px(
            entry.device_px, entry.lines, 2, convert.along_extent_px(region, axis))
        assert entry.cell_px < entry.device_px, "losses shorten the mean cell"


def test_the_implied_dpi_is_the_scan_s_and_the_line_says_it(ran):
    file = _written(ran)
    _scan, out, _code, stdout, _stderr, _held = ran
    implied = file.notes["implied_dpi"]
    assert implied == convert.implied_dpi(file)
    assert implied["rows"] == pytest.approx(1200.0, rel=0.005)
    assert implied["cols"] == pytest.approx(1200.0, rel=0.005)
    (line,) = stdout.splitlines()
    assert line == command.summary(file, out / "gate.sawtooth.json")
    assert line.startswith("gate.tiff: rows 15 lines 0 joints, cols ")
    assert "against 3.667 declared; implied dpi 1200." in line
    assert line.endswith(f"wrote {out / 'gate.sawtooth.json'}")


@pytest.mark.parametrize("argv,why", [
    (["a.tiff", "b.tiff", "--dpi", "1200", "--format", support.GATE_FORMAT],
     "exactly one --dpi or --dpi-force per scan: 2 scans, 1 values"),
    (["a.tiff", "b.tiff", "--dpi", "1200", "--dpi-force", "1200", "--format",
      support.GATE_FORMAT, "--list", "l.json"], "--list writes one scan's file: 2 scans given"),
    (["a.tiff", "--dpi", "1200"], "format identity required"),
    (["a.tiff", "--dpi", "1200", "--format", support.GATE_FORMAT, "--coding", "x"],
     "--format and --coding/--printer are exclusive routes"),
    (["a.tiff", "--dpi", "1200", "--format", support.GATE_FORMAT, "--list-sign", "loss"],
     "--list-sign is the sign of a --list's lines"),
    (["a.tiff", "--dpi", "nan", "--format", support.GATE_FORMAT],
     "must be finite and positive")],
    ids=["one-dpi-a-scan", "list-one-scan", "no-format", "two-format-routes",
         "list-sign-alone", "dpi-not-finite"])
def test_the_command_line_s_refusals_name_their_reason_and_open_no_scan(argv, why, tmp_path,
                                                                       capsys):
    assert command.main([*argv, "--out", str(tmp_path / "out")]) == 1
    _out, err = capsys.readouterr()
    assert err.startswith("holo sawtooth: ") and why in err
    assert not (tmp_path / "out").exists(), "nothing written, not even the folder"


@pytest.mark.parametrize("count", [0, -2])
def test_a_count_of_workers_under_one_is_refused_in_the_decode_s_words(count, tmp_path, capsys):
    """`--workers` under 1 is refused as the decode refuses it (`holo.receiver.cli`, the same
    words), in the measuring mode and with `--facts`, before a scan is opened."""
    decode = receiver_cli._build_parser().parse_args(
        ["decode", "a.tiff", "--dpi", "1200", "--out", str(tmp_path / "decode"),
         "--workers", str(count)])
    with pytest.raises(ValueError) as refused:
        receiver_cli._request(decode)
    words = str(refused.value)
    assert "--workers" in words
    for mode in ([], ["--facts", str(tmp_path / "facts.npz")]):
        assert command.main(["a.tiff", "--dpi", "1200", "--format", support.GATE_FORMAT,
                             "--out", str(tmp_path / "out"), "--workers", str(count),
                             *mode]) == 1
        assert capsys.readouterr().err == f"holo sawtooth: {words}\n"
    assert not (tmp_path / "out").exists()


class _Opened:
    """A stand-in for an opened scan (`scan.Scan`): what `__main__._one` reads of it."""
    regions, k, declared_px = (), 2, 4.0

    def planes(self):
        return ()


def _stopped(monkeypatch, name: str, target, calls: list) -> None:
    """`target.name` replaced by a recorder of its keywords that stops the run there."""
    def recorder(*_args, **kwargs):
        calls.append(kwargs)
        raise ValueError(f"{name} reached")
    monkeypatch.setattr(target, name, recorder)


def test_the_count_of_workers_reaches_the_measurement_and_the_list_s_device_pass(
        monkeypatch, tmp_path, capsys):
    """The measuring mode hands `--workers` to `measure.measure_capture`, the list mode to
    `lists.file_of_list` (which hands it to its device pass, test_lists); with no `--workers` the
    measurement is handed one (no count is built in, the owner, 2026-11-27)."""
    monkeypatch.setattr(command, "open_scan", lambda *_args: _Opened())
    monkeypatch.setattr(command.lists, "read_list", lambda _path: {})
    measured, listed = [], []
    _stopped(monkeypatch, "measure_capture", command.measure, measured)
    _stopped(monkeypatch, "file_of_list", command.lists, listed)
    argv = ["a.tiff", "--dpi", "1200", "--format", support.GATE_FORMAT,
            "--out", str(tmp_path / "out")]
    assert command.main([*argv, "--workers", "3"]) == 1
    assert "measure_capture reached" in capsys.readouterr().err
    assert command.main([*argv, "--workers", "3", "--list", str(tmp_path / "l.json")]) == 1
    assert "file_of_list reached" in capsys.readouterr().err
    assert command.main(argv) == 1
    assert "measure_capture reached" in capsys.readouterr().err
    assert measured == [dict(workers=3), dict(workers=1)] and listed == [dict(workers=3)]


def test_with_facts_the_count_of_workers_reaches_the_snapshot_mode(monkeypatch, tmp_path,
                                                                    capsys):
    """With `--facts` the count goes to `seen.run`, which reads the tiles on it (test_seen)."""
    counts = []

    def run(*args):
        counts.append(args[-1])
        raise ValueError("run reached")
    monkeypatch.setattr(command.seen, "run", run)
    assert command.main(["a.tiff", "--dpi", "1200", "--format", support.GATE_FORMAT,
                         "--out", str(tmp_path / "out"), "--facts",
                         str(tmp_path / "facts.npz"), "--workers", "4"]) == 1
    assert capsys.readouterr().err == "holo sawtooth: run reached\n"
    assert counts == [4]


def test_an_existing_file_is_not_overwritten(ran, capsys):
    scan, out, _code, _stdout, _stderr, _held = ran
    before = (out / "gate.sawtooth.json").read_bytes()
    assert command.main([str(scan), "--dpi", "1200", "--format", support.GATE_FORMAT,
                         "--out", str(out)]) == 1
    assert f"refusing to overwrite {out / 'gate.sawtooth.json'}" in capsys.readouterr().err
    assert (out / "gate.sawtooth.json").read_bytes() == before


def test_with_no_snapshot_the_file_is_the_blind_detector_s_byte_for_byte(ran):
    """The command's file is the measuring path's own composition on the scan it opened,
    nothing added: `convert.file_of` on what `measure.measure_capture` measured, which was
    called on that scan's own planes, regions, k and declared cell at one worker."""
    _scan, out, _code, _stdout, _stderr, held = ran
    opened = held["scan"]
    (planes, regions, k, declared_px), kwargs, scan_planes = held["call"]
    assert [plane.shape for plane in planes] == [plane.shape for plane in scan_planes]
    assert all(np.array_equal(a, b) for a, b in zip(planes, scan_planes, strict=True))
    assert regions is opened.regions and len(regions) == 1
    assert (k, kwargs) == (2, {"workers": 1})
    assert declared_px == pytest.approx(DPI / 300.0)
    expected = sawtooth_file.to_text(convert.file_of(held["parts"], opened.regions,
                                                     opened.capture_entry(), opened.declared()))
    assert (out / "gate.sawtooth.json").read_text(encoding="utf-8") == expected


def test_the_holo_cli_hands_sawtooth_its_arguments(monkeypatch):
    handed = []
    monkeypatch.setattr(command, "main",
                        lambda argv, prog: handed.append((list(argv), prog)) or 7)
    assert holo_cli.main(["sawtooth", "x.tiff", "--dpi", "1200"]) == 7
    assert handed == [(["x.tiff", "--dpi", "1200"], "holo sawtooth")]


def test_the_scan_is_opened_as_a_decode_opens_it(tmp_path):
    """`scan.open_scan`: the intake's capture id and planes and the survey's regions, the
    format's k and the declared cell at the declared dpi."""
    path = support.gate_tiff(tmp_path / "gate.tiff")
    opened = scan_mod.open_scan(path, 1200.0, True, support.GATE_FORMAT, tmp_path / "work")
    assert opened.capture.capture_id == intake.sha256_file(path)
    assert opened.capture.dpi_forced and opened.declared().dpi_forced
    assert (opened.k, opened.declared_px) == (2, 4.0)
    (plane,) = opened.planes()
    assert np.array_equal(plane, support.gate_raster()[0])
    assert [region.region_index for region in opened.regions] == [0]
