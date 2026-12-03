"""Pane A's sawtooth overlay (2026-11-22, the owner's go: "the result on pane A"; quiet since
2026-11-26, the owner: "it is very domainant right now", and on ticks at a page's edge "doesn't
work on confetti"): the `StepsMeasured` event the engine appends for each `--sawtooth` file it
folds (`lib/sawtooth_file.to_event`), folded per capture by the diag model, counted (never dumped)
in report.json, and drawn on the capture in scan space through the pane's one native-px-to-pane
transform: by default a tick at each end of every line along its own first and last stretch and
a tick at both edges of the capture for every joint, thin and uncased, a repeated line and a
doubled joint dashed; the full lines and joints behind pane A's switch, a query parameter of the
pane's image request (DIAG-DESIGN section 3A).  The event's journal form is pinned in
test_h3_diag; its making from a file and the engine's appending it in test_h3_sawtooth_file.
2026-11-26 (SAWTOOTH-SPLIT step 5): the event trimmed to what the pane draws (no kind, no gate
number); the text line is the file's ("sawtooth  no file" where it was "steps unavailable before
steps"; per axis the cell sizes the file gives where it printed the device pitches).
2026-11-27 (SAWTOOTH-SPLIT step 6): the block lives in diag/panes_sawtooth; a text line for each
axis, cut to the pane's width; a tick at most a quarter of its line; the resumed snapshot's words
say how many captures hold line lists; the switch shown only where a file's event stands; the
report's "steps" key after the block's other keys.
2026-11-27 (the owner's follow-up on the page): the switch one small box between the capture
line's A and its colon, its separate line gone; the selector lines rebuilt only on change.
"""
from __future__ import annotations

import dataclasses
import io
import json
import math
import urllib.request
from collections.abc import Callable

import numpy as np
import pytest
from PIL import Image

from holo.receiver import data
from holo.receiver.diag import model as diag_model
from holo.receiver.diag import panes
from holo.receiver.diag import panes_sawtooth as saw
from holo.receiver.diag import readout as diag_readout
from holo.receiver.diag import report as diag_report
from holo.receiver.diag import server
from holo.receiver.lib import sawtooth_file
from holo.receiver.tests import _h3_facts

CAP = "a1b2c3d4e5f60718293a4b5c6d7e8f90"
OTHER = "ffeeddccbbaa99887766554433221100"
#: a 1800 px square capture on the 900 px pane: scale one half, the pane 900 px high.
SHAPE = (1800, 1800)
SCALE = panes.CAPTURE_PANE_WIDTH / SHAPE[1]
EDGE = float(panes.CAPTURE_PANE_WIDTH)
LINE_Y = 601.0            # native px by centre: pane row (601 + 1/2) / 2 = 300.75
JOINT_Y = 1201.0          # pane row 600.75
REFUSED = "the measured device pitch departs from the declared one"
#: How far past a tick's length a drawn pixel may lie: the tick's width.
SLACK = saw.STEPS_TICK_PX + saw.STEPS_TICK_WIDTH


def _run() -> data.RunOpen:
    return data.RunOpen(format_id="src/holo/receiver/v2/c2-cmy8-r0700@3x3", pages=1,
                        tiles_yx=(3, 3), stream_ids=("K",), n_captures=1, workers=1,
                        family="k")


def _capture(capture: str = CAP, ordinal: int = 0) -> data.CaptureOpen:
    return data.CaptureOpen(capture=capture, dpi=2400.0, shape_yx=SHAPE, channels=1,
                            duplicate=False, ordinal=ordinal)


def _axis(axis: str, lines: tuple = (), signs: tuple = (), joints: tuple = (),
          measured: bool = True, reason: str = "",
          regions: tuple = ((0, True, "", "schedule", 8.008, 7.84),)) -> data.StepsAxisMark:
    return data.StepsAxisMark(axis=axis, measured=measured, reason=reason, regions=regions,
                              lines_yx=lines, line_sign=signs,
                              line_region=tuple(0 for _ in lines), joints=joints)


def _line(y: float, x0: float = 200.0, x1: float = 1600.0) -> np.ndarray:
    return np.array([[y, x0], [y, (x0 + x1) / 2], [y, x1]], np.float32)


def _refused_cols() -> data.StepsAxisMark:
    return _axis("cols", measured=False, reason=f"region 0: {REFUSED}",
                 regions=((0, False, REFUSED, "refused", 4.0, None),))


def _event(rows: data.StepsAxisMark | None = None, cols: data.StepsAxisMark | None = None,
           capture: str = CAP) -> data.StepsMeasured:
    rows = rows if rows is not None else _axis(
        "rows", (_line(LINE_Y),), (1,), ((JOINT_Y, 8.0),))
    cols = cols if cols is not None else _refused_cols()
    return data.StepsMeasured(capture=capture, measured=rows.measured and cols.measured,
                              reason="" if cols.measured else f"cols: {cols.reason}", k=3,
                              rows=rows, cols=cols)


def _fold(*events: object) -> diag_model.DiagModel:
    return diag_model.fold(diag_model.empty(), (_run(), _capture()) + events)


def _image(png: bytes | None) -> np.ndarray:
    assert png is not None
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGB"))


def _raster(model: diag_model.DiagModel, full: bool = False) -> np.ndarray:
    return _image(panes.render_pane(model, "capture", 0, full_steps=full))


def _is(pixels: np.ndarray, colour: tuple[int, int, int]) -> np.ndarray:
    return np.all(pixels == np.asarray(colour, np.uint8), axis=-1)


def _texts(model: diag_model.DiagModel) -> list[str]:
    return [text for text, _colour in panes._capture_text(model, CAP)]


def _pane_row(y: float) -> int:
    return int(round((y + 0.5) * SCALE))


# A drawn pane px at index i covers edge coordinates [i, i + 1): its centre is i + 1/2, which the
# tests below compare with a mark's pane coordinate.


# ------------------------------------------------------------------------------- the fold

def test_the_model_folds_the_event_per_capture_the_latest_winning():
    first, second = _event(), _event(cols=_axis("cols"))
    model = _fold(first)
    assert model.steps == {CAP: first}
    later = diag_model.fold(model, (_run(), _capture(), first, second))
    assert later.steps == {CAP: second} and model.steps == {CAP: first}, "no in-place change"
    assert later.pane_revs["capture"] == model.pane_revs["capture"] + 1
    unknown = diag_model.fold(model, (_run(), _capture(), first, _event(capture=OTHER)))
    assert set(unknown.steps) == {CAP, OTHER} and unknown.fold_errors == 0


# ----------------------------------------------------------------------------- the report

def test_the_report_carries_the_counts_and_the_regions_words_and_never_an_array():
    assert diag_report.build_report(_fold())["capture_facts"][0]["steps"] is None
    report = diag_report.build_report(_fold(_event()))
    block = report["capture_facts"][0]["steps"]
    assert block == {
        "measured": False, "reason": f"cols: region 0: {REFUSED}", "k": 3,
        "rows": {"measured": True, "reason": "", "lines": 1, "joints": 1,
                 "regions": [{"index": 0, "measured": True, "reason": "",
                              "verdict": "schedule", "device_px": 8.008, "cell_px": 7.84}]},
        "cols": {"measured": False, "reason": f"region 0: {REFUSED}", "lines": 0, "joints": 0,
                 "regions": [{"index": 0, "measured": False, "reason": REFUSED,
                              "verdict": "refused", "device_px": 4.0, "cell_px": None}]}}
    text = json.dumps(diag_report._jsonable(report))
    assert '"shape"' not in json.dumps(block) and "lines_yx" not in text
    assert list(report["capture_facts"][0])[-1] == "steps", "after the keys the block had before"


def test_a_size_the_file_does_not_give_is_null_in_the_report():
    """`report._finite`: a size the file gives none of (None), or one that is not finite, is
    null, so the block stays strict JSON."""
    rows = _axis("rows", regions=((0, True, "", "no schedule", None, None),
                                  (1, True, "", "schedule", math.nan, 7.9)))
    block = diag_report.build_report(_fold(_event(rows=rows, cols=_axis("cols"))))[
        "capture_facts"][0]["steps"]
    assert [(r["device_px"], r["cell_px"]) for r in block["rows"]["regions"]] == [
        (None, None), (None, 7.9)]
    json.dumps(block, allow_nan=False)


def _file_event() -> data.StepsMeasured:
    """The event of a file on the one region over the capture: a loss line at `LINE_Y` and a row
    joint at `JOINT_Y`, the rows' device cell 8.008 px and verdict 'schedule', the columns read
    with no line, 8.0 px and 'no schedule'."""
    region = data.Region(CAP, 0, (0, 0), 32, np.ones((4, 4), bool), SHAPE, 1.0, 1.0)
    file = _h3_facts.sawtooth_file_of(
        sawtooth_file.CaptureEntry(sha256=CAP, shape_px=SHAPE, channels=1, name="scan"),
        sawtooth_file.Declared(dpi=2400.0, dpi_forced=False, format_ref="c2-cmy8-r0700@3x3",
                               cell_dots=3, cell_px=8.0),
        (region,), {"rows": [([[0.0, LINE_Y], [1799.0, LINE_Y]], 0, 1, 1)]},
        {"rows": [(JOINT_Y, 8.0)]}, device_px={(0, "rows"): 8.008, (0, "cols"): 8.0})
    file = dataclasses.replace(file, regions=(dataclasses.replace(
        file.regions[0],
        rows=dataclasses.replace(file.regions[0].rows, verdict="schedule"),
        cols=dataclasses.replace(file.regions[0].cols, verdict="no schedule")),))
    return sawtooth_file.to_event(file, sawtooth_file.to_fact(file))


def test_a_file_s_event_is_counted_and_its_line_s_ends_drawn():
    """An event made from a file (`sawtooth_file.to_event`) reaches report.json with the file's
    sizes, strict JSON; its line, which spans the capture, is drawn as a tick at each end at its
    transformed native px."""
    event = _file_event()
    model = _fold(event)
    block = diag_report.build_report(model)["capture_facts"][0]["steps"]
    cell = event.rows.regions[0][5]
    assert block == {
        "measured": True, "reason": "", "k": 3,
        "rows": {"measured": True, "reason": "", "lines": 1, "joints": 1,
                 "regions": [{"index": 0, "measured": True, "reason": "",
                              "verdict": "schedule", "device_px": 8.008, "cell_px": cell}]},
        "cols": {"measured": True, "reason": "", "lines": 0, "joints": 0,
                 "regions": [{"index": 0, "measured": True, "reason": "",
                              "verdict": "no schedule", "device_px": 8.0, "cell_px": None}]}}
    json.dumps(block, allow_nan=False)
    image = _raster(model)
    for x in (4, panes.CAPTURE_PANE_WIDTH - 5):
        hits = np.flatnonzero(_is(image[:, x], saw.STEPS_LINE))
        assert hits.size and abs(hits.mean() + 0.5 - (LINE_Y + 0.5) * SCALE) <= 1.0, (x, hits)
    assert not _is(image[:, 450], saw.STEPS_LINE).any(), "the line's middle is not drawn"


# ------------------------------------------------------------------------------ the pane

def test_with_no_file_the_pane_says_so_and_draws_no_stroke():
    model = _fold()
    (line,) = [entry for entry in panes._capture_text(model, CAP)
               if entry[0].startswith("sawtooth")]
    assert line == ("sawtooth  no file", panes.MUTED)
    image = _raster(model)
    assert not _is(image, saw.STEPS_LINE).any() and not _is(image, saw.STEPS_JOINT).any()


def test_by_default_a_line_is_a_tick_at_each_end_and_a_joint_a_tick_at_each_edge():
    image = _raster(_fold(_event()))
    line_row, joint_row = (LINE_Y + 0.5) * SCALE, (JOINT_Y + 0.5) * SCALE
    start, end = 200.5 * SCALE, 1600.5 * SCALE
    for x in (int(start) + 2, int(start + saw.STEPS_TICK_PX) - 2,
              int(end) - 2, int(end - saw.STEPS_TICK_PX) + 2):
        hits = np.flatnonzero(_is(image[:, x], saw.STEPS_LINE))
        assert hits.size and abs(hits.mean() + 0.5 - line_row) <= 1.0, (x, hits)
    for x in (int(start) - 6, int(start + saw.STEPS_TICK_PX) + 3, 450,
              int(end - saw.STEPS_TICK_PX) - 3, int(end) + 6):
        assert not _is(image[:, x], saw.STEPS_LINE).any(), x
    for x in (1, int(saw.STEPS_TICK_PX) - 2, panes.CAPTURE_PANE_WIDTH - 2,
              panes.CAPTURE_PANE_WIDTH - int(saw.STEPS_TICK_PX) + 1):
        hits = np.flatnonzero(_is(image[:, x], saw.STEPS_JOINT))
        assert hits.size and abs(hits.mean() + 0.5 - joint_row) <= 1.0, (x, hits)
    for x in (int(saw.STEPS_TICK_PX) + 3, 450):
        assert not _is(image[:, x], saw.STEPS_JOINT).any(), x
    assert not _is(image, panes.CONTRADICTION).any()


def _busy_event() -> data.StepsMeasured:
    """Lines on both axes, one bent and one diagonal, of both signs, and joints of both signs
    on both axes, every line well inside the capture."""
    bent = np.array([[500.0, 300.0], [700.0, 900.0], [650.0, 1500.0]], np.float32)
    diagonal = np.array([[300.0, 400.0], [1400.0, 1300.0]], np.float32)
    rows = _axis("rows", (_line(LINE_Y), bent), (1, -1), ((JOINT_Y, 8.0), (1500.0, -3.0)))
    cols = _axis("cols", (diagonal, _line(900.0, 300.0, 1500.0)[:, ::-1].copy()), (-1, 1),
                 ((700.0, 2.0), (1300.0, -2.0)))
    return _event(rows=rows, cols=cols)


def _off_the_ticks(event: data.StepsMeasured, full: bool) -> int:
    """How many pane px the event draws on the scrap that lie farther than a tick (and its
    width) from every line's end and from every edge of the capture."""
    drawn = _raster(_fold(event), full)[:panes.CAPTURE_PANE_WIDTH]
    blank = _raster(_fold())[:panes.CAPTURE_PANE_WIDTH]
    rows, cols = np.nonzero(np.any(drawn != blank, axis=-1))
    assert rows.size, "the event draws something"
    ends = np.array([(points[i, 1] + 0.5, points[i, 0] + 0.5)
                     for mark in (event.rows, event.cols) for points in mark.lines_yx
                     for i in (0, -1)], np.float64) * SCALE
    near_end = (np.hypot(cols[:, None] - ends[None, :, 0],
                         rows[:, None] - ends[None, :, 1]) <= SLACK).any(axis=1)
    near_edge = ((cols <= SLACK) | (cols >= EDGE - SLACK)
                 | (rows <= SLACK) | (rows >= EDGE - SLACK))
    return int((~(near_end | near_edge)).sum())


def test_by_default_every_drawn_px_lies_within_a_tick_of_a_line_s_end_or_the_capture_s_edge():
    """Nothing of a line's or a joint's middle is drawn by default, so a full line coming back
    is seen here; with the switch the same event draws far from every end and edge."""
    event = _busy_event()
    assert _off_the_ticks(event, full=False) == 0
    assert _off_the_ticks(event, full=True) > 500


def test_the_switch_draws_the_full_lines_and_joints_thin():
    image = _raster(_fold(_event()), full=True)
    row = _pane_row(LINE_Y)
    span = slice(int(200.5 * SCALE) + 1, int(1600.5 * SCALE) - 1)
    assert _is(image[row - 1:row + 2, span], saw.STEPS_LINE).any(axis=0).all()
    assert _is(image[:, 450], saw.STEPS_LINE).sum() == saw.STEPS_FULL_WIDTH
    joint = _pane_row(JOINT_Y)
    assert _is(image[joint - 1:joint + 2, :], saw.STEPS_JOINT).any(axis=0).all()
    assert _is(image[:, 450], saw.STEPS_JOINT).sum() == saw.STEPS_FULL_WIDTH


def test_a_repeated_line_and_a_doubled_joint_are_dashed_their_opposites_solid():
    rows = _axis("rows", (_line(301.0), _line(701.0)), (1, -1),
                 ((1101.0, 8.0), (1501.0, -8.0)))
    image = _raster(_fold(_event(rows=rows, cols=_axis("cols"))))

    def covered(y: float, xs: range, colour: tuple) -> float:
        row = _pane_row(y)
        return float(_is(image[row - 1:row + 2, xs.start:xs.stop], colour).any(axis=0).mean())

    tick = range(int(200.5 * SCALE) + 1, int(200.5 * SCALE + saw.STEPS_TICK_PX) - 1)
    edge = range(1, int(saw.STEPS_TICK_PX) - 1)
    assert covered(301.0, tick, saw.STEPS_LINE) == 1.0, "a dropped line is solid"
    assert 0.0 < covered(701.0, tick, saw.STEPS_LINE) < 1.0, "a repeated line is dashed"
    assert covered(1101.0, edge, saw.STEPS_JOINT) == 1.0, "a lost joint is solid"
    assert 0.0 < covered(1501.0, edge, saw.STEPS_JOINT) < 1.0, "a doubled joint is dashed"


def test_the_head_of_a_polyline_follows_its_own_stretches():
    """`_steps_head` walks the polyline itself: down a vertical, along a diagonal, round a bend,
    and the whole polyline where it is shorter than the tick."""
    def head(xy: tuple, length: float) -> np.ndarray:
        return np.asarray(saw._steps_head(xy, length), np.float64)

    assert np.allclose(head(((5.0, 0.0), (5.0, 100.0)), 14.0), [[5.0, 0.0], [5.0, 14.0]])
    assert np.allclose(head(((0.0, 0.0), (30.0, 40.0)), 14.0), [[0.0, 0.0], [8.4, 11.2]])
    assert np.allclose(head(((0.0, 0.0), (0.0, 10.0), (10.0, 10.0)), 14.0),
                       [[0.0, 0.0], [0.0, 10.0], [4.0, 10.0]])
    assert np.allclose(head(((0.0, 0.0), (0.0, 5.0)), 14.0), [[0.0, 0.0], [0.0, 5.0]])


@pytest.mark.parametrize("points_yx", [
    [[200.0, 901.0], [900.0, 901.0], [1600.0, 901.0]],
    [[300.0, 400.0], [1400.0, 1300.0]],
], ids=["vertical", "diagonal"])
def test_a_tick_is_drawn_along_its_line_s_own_first_and_last_stretch(points_yx):
    """Every px a straight line's ticks draw lies on the line (within the tick's width), and from
    each end the ticks reach a tick's length inward along it, no farther: a tick drawn in any
    other direction (a horizontal one on these lines) leaves the line."""
    yx = np.asarray(points_yx, np.float32)
    image = _raster(_fold(_event(rows=_axis("rows"), cols=_axis("cols", (yx,), (1,)))))
    rows, cols = np.nonzero(_is(image[:panes.CAPTURE_PANE_WIDTH], saw.STEPS_LINE))
    assert rows.size
    start, end = ((yx[i, ::-1].astype(np.float64) + 0.5) * SCALE for i in (0, -1))
    along = (end - start) / np.hypot(*(end - start))
    drawn = np.stack([cols + 0.5, rows + 0.5], axis=1) - start
    across = np.abs(drawn @ np.array([-along[1], along[0]]))
    assert across.max() <= saw.STEPS_TICK_WIDTH, across.max()
    reach = drawn @ along
    length = float(np.hypot(*(end - start)))
    first, last = reach[reach < length / 2], length - reach[reach >= length / 2]
    for part in (first, last):
        assert part.size and part.min() <= 1.5
        assert abs(part.max() - saw.STEPS_TICK_PX) <= 1.5, part.max()


def test_on_a_clamped_pane_a_column_joint_s_tick_sits_at_the_capture_s_own_bottom():
    """A capture far wider than tall is drawn 120 pane px high, more than the capture spans:
    the column joint's lower tick ends at the capture's bottom, not the pane's."""
    model = diag_model.fold(diag_model.empty(), (
        _run(), dataclasses.replace(_capture(), shape_yx=(180, 1800)),
        _event(rows=_axis("rows"), cols=_axis("cols", joints=((901.0, 4.0),)))))
    image = _raster(model)
    x = int(round(901.5 * SCALE))
    hits = np.flatnonzero(_is(image[:120, x - 1:x + 2], saw.STEPS_JOINT).any(axis=1))
    assert hits.size and hits.max() <= 180 * SCALE + 1 and hits.min() < saw.STEPS_TICK_PX


def test_a_short_line_s_ticks_leave_its_middle_undrawn():
    """A line 20 pane px long (40 native px at the pane's scale one half): each tick is at most a
    quarter of it, so its middle stays undrawn by default, and with the switch the middle is
    drawn one px wide.  Uncapped, the two 14 px ticks would cover the whole line at twice the
    switch's width."""
    x0, x1 = 880.0, 920.0
    rows = _axis("rows", (np.array([[LINE_Y, x0], [LINE_Y, x1]], np.float32),), (1,))
    model = _fold(_event(rows=rows, cols=_axis("cols")))
    row, start, end = _pane_row(LINE_Y), (x0 + 0.5) * SCALE, (x1 + 0.5) * SCALE
    middle = slice(int(start + saw.STEPS_TICK_SHARE * (end - start)) + 2,
                   int(end - saw.STEPS_TICK_SHARE * (end - start)) - 1)
    assert middle.stop - middle.start >= 6
    quiet = _raster(model)
    assert not _is(quiet[row - 3:row + 4, middle], saw.STEPS_LINE).any()
    assert _is(quiet[row - 1:row + 2, int(start) + 1], saw.STEPS_LINE).any()
    assert _is(quiet[row - 1:row + 2, int(end) - 1], saw.STEPS_LINE).any()
    full = _raster(model, full=True)
    assert _is(full[row - 3:row + 4, middle], saw.STEPS_LINE).sum(axis=0).max() == (
        saw.STEPS_FULL_WIDTH)


# -------------------------------------------------------------------------- the pane's text

def _sawtooth(model: diag_model.DiagModel) -> list[str]:
    return [text for text in _texts(model) if text.startswith("sawtooth")]


#: Regions of one axis: one measured, one left out with a reason, one left out with none.
_LEFT_OUT = ((0, True, "", "schedule", 8.008, 7.84), (3, False, REFUSED, "refused", 4.0, None),
             (5, False, "", "", None, None))
#: Nine measured regions: no cell given, a NaN cell, then seven cells 7.840 px upward.
_CAPPED = ((0, True, "", "schedule", 8.0, None), (1, True, "", "", 8.0, math.nan)) + tuple(
    (i, True, "", "schedule", 8.0, 7.84 + (i - 2) / 1000) for i in range(2, 9))


def _pane(make_event: Callable[[], data.StepsMeasured]) -> Callable[[], list[str]]:
    """A case read through the model and the pane's text (`_capture_text`): every sawtooth line."""
    return lambda: _sawtooth(_fold(make_event()))


def _axis_text(make_mark: Callable[[], data.StepsAxisMark]) -> Callable[[], list[str]]:
    """A case read off one axis's text (`_steps_axis_text`), before the pane's cut."""
    return lambda: [saw._steps_axis_text(make_mark())]


@pytest.mark.parametrize("read, expected", [
    (_pane(_event), ["sawtooth  rows: 1 lines, 1 joints, cell 7.840 px",
                     f"sawtooth  cols: region 0: {REFUSED}"]),
    (_pane(_file_event), ["sawtooth  rows: 1 lines, 1 joints, cell 7.996 px",
                          "sawtooth  cols: 0 lines, 0 joints, cell as declared"]),
    (_pane(lambda: _event(rows=_axis("rows", (_line(LINE_Y),), (1,), regions=_LEFT_OUT))),
     ["sawtooth  rows: 1 lines, 0 joints, cell 7.840 px, 2 regions not measured "
      f"(region 3: {REFUSED})", f"sawtooth  cols: region 0: {REFUSED}"]),
    (_axis_text(lambda: _axis("cols", measured=False, reason="x" * 100,
                              regions=((0, False, "x" * 100, "", None, None),))),
     ["cols: " + "x" * 100]),
    (_axis_text(lambda: _axis("rows", measured=False, regions=((0, False, "", "", None, None),))),
     ["rows: not measured"]),
    (_axis_text(lambda: _axis("cols", (np.zeros((3, 2), np.float32),), (1,), regions=_CAPPED)),
     ["cols: 1 lines, 0 joints, cell 7.840/7.841/7.842 (+4 regions) px"]),
    (_axis_text(lambda: _axis("rows", regions=_CAPPED[:2])),
     ["rows: 0 lines, 0 joints, cell as declared"]),
    (_axis_text(lambda: _axis("cols", regions=((0, True, "", "", 8.0, None),
                                               (2, False, "x" * 100, "", None, None)))),
     ["cols: 0 lines, 0 joints, cell as declared, 1 regions not measured "
      f"(region 2: {'x' * 100})"]),
    (_axis_text(lambda: _axis("cols", regions=_LEFT_OUT[:1] + _LEFT_OUT[2:])),
     ["cols: 0 lines, 0 joints, cell 7.840 px, 1 regions not measured (region 5)"]),
], ids=["counts-cells-and-a-refused-axis", "a-file-s-event", "regions-left-out-first-named",
        "an-axis-reason-whole", "an-empty-reason-named", "cells-capped-at-three",
        "a-nan-cell-not-printed", "a-left-out-reason-whole", "a-left-out-region-without-reason"])
def test_the_text_says_each_axis_s_counts_and_cells_or_its_reason(
        read: Callable[[], list[str]], expected: list[str]):
    """One line for each axis: its lines, joints and the cells the file gives (at most three, the
    rest counted, a NaN or absent cell as declared), how many regions it left out and the first
    one's reason; an axis no region measured is its reason, or 'not measured'.  2026-11-27
    (SAWTOOTH-SPLIT step 6): a reason, the axis's or a left-out region's, is whole in the axis's
    text, where it was cut at 72 characters; the pane's width is the one cut (`_steps_fit`)."""
    assert read() == expected


def _pane_text_px(text: str) -> int:
    """A text row's width on pane A as the pane draws it: its glyphs' offset and mask."""
    mask, offset = panes.glyph(panes.CAPTURE_TEXT_SIZE, text)
    return int(offset[0]) + int(mask.size[0])


def test_the_widest_text_fits_the_pane_s_width():
    """A confetti capture: 120 regions on each axis, half left out, the first of them with a
    reason in wide capitals longer than the pane, hundreds of lines and joints.  Each axis has
    its own line, and every sawtooth line ends inside the pane, measured by the glyphs the pane
    draws.  Uncut, each axis's line runs past the pane, and the one line of both axes the pane
    drew before ran past it twice over; an axis no region measured, its reason alone and longer
    than the pane, is cut by the same measure."""
    long = "MEASURED DEVICE PITCH DEPARTS FROM THE DECLARED ONE " * 4
    regions = tuple((i, i % 2 == 0, "" if i % 2 == 0 else long, "schedule", 8.0,
                     12.345 + i / 1e3) for i in range(100, 220))
    lines = tuple(_line(100.0 + 4.0 * i) for i in range(300))
    joints = tuple((50.0 + 4.0 * i, -8.0 if i % 2 else 8.0) for i in range(250))
    rows = _axis("rows", lines, (1,) * 300, joints, regions=regions)
    cols = _axis("cols", lines, (-1,) * 300, joints, regions=regions)
    texts = _sawtooth(_fold(_event(rows=rows, cols=cols)))
    assert [text[:16] for text in texts] == ["sawtooth  rows: ", "sawtooth  cols: "]
    room = panes.CAPTURE_PANE_WIDTH - 2 * panes.CAPTURE_TEXT_X
    for text in texts:
        assert text.endswith(saw.STEPS_ELLIPSIS), text
        assert _pane_text_px(text) <= room, text
    whole = ["sawtooth  " + saw._steps_axis_text(mark) for mark in (rows, cols)]
    assert all(_pane_text_px(text) > room for text in whole), "the case bites"
    assert _pane_text_px(whole[0] + " · " + whole[1][len("sawtooth  "):]) > 2 * room
    bare = (_axis("rows", measured=False, reason=long), _axis("cols", measured=False, reason=long))
    unmeasured = _sawtooth(_fold(_event(rows=bare[0], cols=bare[1])))
    assert len(unmeasured) == 2 and all(_pane_text_px(text) <= room for text in unmeasured)
    assert all(_pane_text_px("sawtooth  " + saw._steps_axis_text(mark)) > room
               for mark in bare), "an unmeasured axis's reason reaches the cut"
    unreadable = saw._steps_text(_event(), "W" * 300)
    assert len(unreadable) == 1 and _pane_text_px(unreadable[0][0]) <= room


def test_the_cut_keeps_the_longest_head_that_fits():
    """`_steps_fit`: a text that fits is whole; one that does not is its longest head with the
    ellipsis that fits the room, by the pane's own glyph widths."""
    assert saw._steps_fit("sawtooth  no file") == "sawtooth  no file"
    text = "sawtooth  " + "abcdefghij " * 40
    cut = saw._steps_fit(text, room_px=300)
    head = cut[:-len(saw.STEPS_ELLIPSIS)]
    assert text.startswith(head) and _pane_text_px(cut) <= 300
    longer = text[:len(head) + 2].rstrip() + saw.STEPS_ELLIPSIS
    assert _pane_text_px(longer) > 300


def _replayed(*facts: tuple[str, int]) -> data.SnapshotReplayed:
    return data.SnapshotReplayed(facts=facts, certified=0)


def test_a_resumed_snapshot_s_lines_are_said_in_force_where_no_file_was_folded():
    """With no event for the capture, a replayed snapshot that holds a `CaptureSteps` for each of
    the run's captures makes the line say its lines are in force and not drawn; a replay without
    one, and no replay, leave plain 'no file'; a folded file's event is the text whatever was
    replayed."""
    def line(*events: object) -> str:
        (text,) = _sawtooth(_fold(*events))
        return text

    held = _replayed(("CaptureSurvey", 1), (data.CaptureSteps.__name__, 1), ("Window", 4))
    assert line(held) == "sawtooth  no file; the resumed snapshot's lines are in force, not drawn"
    assert line(_replayed(("CaptureSurvey", 1), ("Window", 4))) == "sawtooth  no file"
    assert line() == "sawtooth  no file"
    assert _sawtooth(_fold(held, _event()))[0].startswith("sawtooth  rows: 1 lines")


def test_a_resume_of_several_captures_says_how_many_hold_line_lists():
    """The replay event counts facts by type and names no capture: on a run of three captures
    whose snapshot holds two line lists, a capture with no file's event is told two of three,
    never that its own lines are in force; with three of three the lines are."""
    def line(held: int) -> str:
        model = diag_model.fold(diag_model.empty(), (
            dataclasses.replace(_run(), n_captures=3), _capture(),
            _capture(OTHER, 1), _capture("0" * 32, 2),
            _replayed((data.CaptureSteps.__name__, held), ("Window", 4))))
        (text,) = _sawtooth(model)
        return text

    assert line(2) == ("sawtooth  no file; the resumed snapshot holds line lists for 2 of 3 "
                       "captures, not drawn")
    assert line(3) == "sawtooth  no file; the resumed snapshot's lines are in force, not drawn"


@pytest.mark.parametrize("rows", [
    _axis("rows", (), (1,)),                                 # an empty tuple of lines
    _axis("rows", (None,), (1,)),                            # a None array
    _axis("rows", (np.zeros((3, 5), np.float32),), (1,)),
    None,
], ids=["empty-lines", "none-array", "bad-shape", "no-axis"])
def test_a_malformed_event_never_raises_through_the_pane(rows):
    event = (data.StepsMeasured(capture=CAP, measured=True, reason="", k=3, rows=None,
                                cols=_axis("cols"))
             if rows is None else _event(rows=rows, cols=_axis("cols")))
    model = _fold(event)
    for full in (False, True):
        png = panes.render_pane(model, "capture", 0, full_steps=full)
        assert png is not None and png[:4] == b"\x89PNG"
        failure = saw.paint_steps(Image.new("RGB", (900, 900)), event, SCALE, 900.0, 900.0,
                                     full)
        assert isinstance(failure, str) and failure
    (line,) = [text for text, _c in panes._capture_text(model, CAP, failure)
               if text.startswith("sawtooth")]
    assert line == f"sawtooth  unreadable ({failure})"
    diag_report.build_report(model)
    assert ("capture", 0) in panes.pin_panes(model)


# ------------------------------------------------------------------------------ the switch

def _get(instance: server.DiagServer, path: str) -> bytes:
    with urllib.request.urlopen(f"http://127.0.0.1:{instance.port}{path}",
                                timeout=5) as response:
        assert response.status == 200
        return response.read()


def test_the_switch_is_a_query_parameter_of_pane_a_s_request_live_and_pinned():
    """The page carries the checkbox; `lines=1` on the capture pane's request draws the full
    lines, live and after the pin (from the same final model), and the pinned frame is the
    switch-off one; the other panes ignore it."""
    instance = server.serve(0, [_run(), _capture(), _event()])
    assert instance is not None
    try:
        assert json.loads(_get(instance, "/status"))["sawtooth"] is True
        quiet, full = (_image(_get(instance, f"/pane/capture-0.png?rev=1{tail}"))
                       for tail in ("", "&lines=1"))
        assert not _is(quiet[:, 450], saw.STEPS_LINE).any()
        assert _is(full[:, 450], saw.STEPS_LINE).any()
        assert _get(instance, "/pane/page-0.png?lines=1") == _get(instance, "/pane/page-0.png")
        pinned = instance.pin()
        assert np.array_equal(_image(pinned[("capture", 0)]), quiet)
        assert np.array_equal(_image(_get(instance, "/pane/capture-0.png?lines=1")), full)
        assert np.array_equal(_image(_get(instance, "/pane/capture-0.png")), quiet)
    finally:
        instance.stop()


#: The capture line as served (2026-11-27, the owner: "put the checkbox next to each capture line
#: A", "remove the extra A: ...sawtooth' line", "make sure the checkbox is small, and does not
#: extend line spacing", and "no, just one global on-off checkbox next to the A[]:").
CAPTURE_LINE = ('<div class="sel">A<input type="checkbox" id="full-lines" style="display:none"\n'
                'title="the sawtooth file\'s full lines and joints">: <span id="selcap"></span></div>')
BOX_RULE = ("#full-lines{width:10px;height:10px;margin:0 1px;padding:0;\n"
            "    vertical-align:middle}")


def _script_function(page: str, name: str) -> str:
    start = page.index(f"function {name}(")
    return page[start:page.index("\n}\n", start)]


def test_the_one_box_sits_between_the_capture_line_s_a_and_its_colon():
    """One box for the run, in the page's fixed markup between the A and the colon, with its
    tooltip; the script fills the span beside it and never the line that holds it; the separate
    line and its words are gone.  The box is hidden until a `/status` says some capture has a
    file's event (the flag `readout.status` gives the server), so with no file the capture line
    reads 'A: ' as it did without a box.  The page `/` serves is this markup's bytes."""
    page = server._PAGE_HTML
    assert server._PAGE_BYTES == page.encode("utf-8")
    assert page.count(CAPTURE_LINE) == 1
    assert 'el("full-lines").style.display = status.sawtooth ? "" : "none";' in page
    assert diag_readout.status(_fold())["sawtooth"] is False
    assert diag_readout.status(_fold(_event()))["sawtooth"] is True
    assert page.count('type="checkbox"') == 1
    assert "full-lines-sel" not in page
    assert "A: the sawtooth file's full lines and joints" not in page
    assert '<div class="sel">pages: <span id="selpage"></span></div>' in page
    for name in ("buildSel", "renderSelectors", "render"):
        assert "innerHTML" not in _script_function(page, name)


def test_the_box_is_small_by_a_stylesheet_rule():
    """About 10 px square, no margin above or below, on the text's middle, so the A line is no
    taller than the pages line; a rule of the stylesheet, not an inline style.  No layout runs
    here: the heights were seen by eye on the live page on 2026-11-27 (the box 10 px square, the
    capture line and the pages line both 15 px tall)."""
    page = server._PAGE_HTML
    style = page[page.index("<style>"):page.index("</style>")]
    assert BOX_RULE in style
    assert "width:10px" not in page[page.index("</style>"):]


def test_the_box_adds_lines_to_pane_a_s_request_only_when_ticked():
    page = server._PAGE_HTML
    url = _script_function(page, "paneUrl")
    assert 'var lines = (pane === "capture" && el("full-lines").checked)' in url
    assert '? "&lines=1" : "";' in url
    assert page.count("lines=1") == 1
    assert 'el("full-lines").onchange = refreshCapture;' in page


def test_a_selector_line_is_rebuilt_only_when_what_it_shows_changes():
    """Both lines go through one builder whose guard returns before the line's DOM is touched
    where the links and the one on show are what the line already shows."""
    page = server._PAGE_HTML
    build = _script_function(page, "buildSel")
    guard = "if (selShown[target] === shown) { return; }"
    assert "var shown = JSON.stringify([entries, current]);" in build
    assert build.index(guard) < build.index('box.textContent = "";')
    assert build.index(guard) < build.index("selShown[target] = shown;")
    selectors = _script_function(page, "renderSelectors")
    assert 'buildSel("selcap", caps, selCapture, pickCapture);' in selectors
    assert 'buildSel("selpage", pages, selPage, pickPage);' in selectors
    assert page.count('el("selcap")') == page.count('el("selpage")') == 0
