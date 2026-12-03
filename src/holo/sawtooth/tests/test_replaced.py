"""Truth replaces blind where it sees (`holo.sawtooth.replaced`, SAWTOOTH-TRUTH-2026-11-27
sections 3.4 and 3.9): its rules a to h on hand-built bands, calls and blind files
(`_seen_support`), no render and no decode.  The hand-built page: 768 cells of 8 px at k = 2
along scan y, twelve bands, every index sighted but the two at each end."""
from __future__ import annotations

import json

import numpy as np
import pytest

from holo.receiver.lib import sawtooth_file
from holo.sawtooth import convert, replaced
from holo.sawtooth.tests import _seen_support as hand
from holo.sawtooth.tests._seen_support import CELL_PX, K, N_CELLS, Lattice
from holo.sawtooth.truth import lines as truth_lines

LINE = 100
SNAPSHOT = {"name": "decode.facts.npz", "sha256": "0" * 64}


def _seen(call, bands) -> replaced.Seen:
    return replaced.Seen(call, tuple(bands), (N_CELLS, N_CELLS), SNAPSHOT,
                         {"tile_planes_read": len(bands)})


def _file(blind, call, bands):
    return replaced.seen_file(blind, _seen(call, bands), K)


def _records(file, source=None) -> list[dict]:
    return [r for r in file.notes["truth"]["lines"] if source is None or r["source"] == source]


def _lines(file, region=0, axis="rows"):
    return getattr(file.regions[region], axis).lines


def _middle(line) -> float:
    return float(convert.along_at(line.polyline, np.asarray([0.5 * (hand.SHAPE_PX[1] - 1)]))[0])


PLANTED = Lattice(lines=((LINE, 1, 1),))


@pytest.mark.parametrize("off", [-1, 0, 1], ids=["a-cell-before", "at-its-cell", "a-cell-after"])
def test_a_blind_line_at_the_truth_s_cell_or_a_cell_off_is_that_line(off):
    """Rules a and b: the truth's line is written at its cell's END (904 px here), and the blind
    line at that cell or a cell before or after it is removed: one line, not two."""
    blind = hand.blind_file([(hand.flat(PLANTED.end_px(LINE + off)), 1, 1)])
    file, tally = _file(blind, hand.pooled([hand.axis_call([(LINE, 1, 1)])]),
                        hand.bands(PLANTED))
    (line,) = _lines(file)
    assert (line.dots, line.sign) == (1, 1)
    assert np.allclose(line.polyline[:, 1], PLANTED.end_px(LINE))
    assert (line.polyline[0, 0], line.polyline[-1, 0]) == (0.0, hand.SHAPE_PX[1] - 1.0)
    (removed,) = _records(file, "blind")
    assert (removed["removed"], removed["same_as_index"]) == (replaced.SAME_LINE, LINE)
    assert tally.lines["rows"] == {"truth": 1, "blind": 0, "removed": 1}


def test_a_blind_line_on_cells_sighted_with_no_line_is_removed():
    blind = hand.blind_file([(hand.flat(PLANTED.end_px(200)), 1, 1)])
    file, _tally = _file(blind, hand.pooled([hand.axis_call([(LINE, 1, 1)])]),
                         hand.bands(PLANTED))
    assert len(_lines(file)) == 1
    (removed,) = _records(file, "blind")
    assert (removed["removed"], removed["index"], removed["bands"]) == (
        replaced.NO_LINE_HERE, 200, hand.BANDS)


def test_a_blind_line_on_blind_cells_stays_byte_for_byte():
    points = [[0.0, PLANTED.end_px(300) + 0.25], [3000.0, PLANTED.end_px(300) - 0.5],
              [6399.0, PLANTED.end_px(300) + 0.125]]
    blind = hand.blind_file([(points, 1, -1)])
    call = hand.pooled([hand.axis_call([(LINE, 1, 1)], blind=((0, 2), (290, 310),
                                                               (N_CELLS - 2, N_CELLS)))])
    file, tally = _file(blind, call, hand.bands(PLANTED))
    kept = [line for line in _lines(file) if line.sign == -1]
    assert kept == [blind.regions[0].rows.lines[0]]
    (record,) = _records(file, "blind")
    assert (record["kept"], record["index"]) == (replaced.ON_BLIND, 300)
    assert tally.lines["rows"] == {"truth": 1, "blind": 1, "removed": 0}


@pytest.mark.parametrize("blind_bands, why", [(7, replaced.ON_BLIND),
                                              (3, replaced.NOT_MOSTLY_NO_LINE)])
def test_a_seen_blind_line_not_mostly_on_no_line_indices_stays_and_says_where_it_stands(
        blind_bands, why):
    """Twelve bands place a line: five on an index sighted with no line, the rest on blind
    indices or on an index that holds a line; it is not removed, and its reason names which."""
    state = np.full(N_CELLS, truth_lines.STATE_NONE, np.int8)
    state[400:402] = (truth_lines.STATE_BLIND, truth_lines.STATE_LINE)
    at = [400] * blind_bands + [401] * (hand.BANDS - 5 - blind_bands) + [300] * 5
    placed = replaced.Placed(tuple((0, 0, band, index) for band, index in enumerate(at)))
    assert replaced.judge_blind(placed, {(0, 0): state}) == (False, why)


def test_a_blind_line_seen_in_too_few_bands_stays():
    """Two bands read past cell 250, ten stop there: a line at 300 is read by two, under
    `MIN_BANDS`."""
    bands = (hand.bands(PLANTED, 2) + [hand.band(PLANTED, n, read=slice(0, 250))
                                       for n in range(2, hand.BANDS)])
    blind = hand.blind_file([(hand.flat(PLANTED.end_px(300)), 1, 1)])
    file, _tally = _file(blind, hand.pooled([hand.axis_call([(LINE, 1, 1)])]), bands)
    (record,) = _records(file, "blind")
    assert (record["kept"], record["bands"]) == (replaced.NOT_SEEN, 2)
    assert blind.regions[0].rows.lines[0] in _lines(file)


@pytest.mark.parametrize("cell", [-1, 0, N_CELLS - 1, N_CELLS], ids=[
    "before-the-first", "the-first", "the-last", "after-the-last"])
def test_a_blind_line_at_the_page_s_edge_goes_where_the_inside_is_sighted_and_stays_where_blind(
        cell):
    lattice = Lattice()
    at = lattice.edges()[0] if cell < 0 else lattice.end_px(min(cell, N_CELLS - 1)) + (
        CELL_PX if cell >= N_CELLS else 0.0)
    blind = hand.blind_file([(hand.flat(at), 1, 1)])
    bands = hand.bands(lattice)
    sighted = hand.pooled([hand.axis_call(blind=((0, 1), (N_CELLS - 1, N_CELLS)))])
    file, _tally = _file(blind, sighted, bands)
    (record,) = _records(file, "blind")
    assert record["removed"] == replaced.PAGE_EDGE and _lines(file) == ()
    file, _tally = _file(blind, hand.pooled([hand.axis_call()]), bands)
    (record,) = _records(file, "blind")
    assert record["kept"] == replaced.EDGE_BLIND
    assert _lines(file) == blind.regions[0].rows.lines


def test_a_blind_line_where_a_joint_wanders_over_the_indices_is_removed_and_the_joint_written():
    """On a page turned on the scanner (one cell a band) the blind detector took the joint at
    scan y 1500 for a dropped line: band by band it stands on index 174 down to 163, each
    sighted with no line; the truth's joint there is written."""
    lattice = Lattice(drift_px=CELL_PX)
    blind = hand.blind_file([(hand.flat(1500.0), 1, 1)])
    call = hand.pooled([hand.axis_call()], joints=[hand.joint(1500.0)],
                       sighted_px=[(200.0, 6000.0)])
    file, tally = _file(blind, call, hand.bands(lattice))
    assert _lines(file) == ()
    (record,) = _records(file, "blind")
    assert record["removed"] == replaced.NO_LINE_HERE
    assert file.joints_rows == (sawtooth_file.JointEntry(1500.0, 2.0),)
    assert tally.joints["rows"] == {"truth": 1, "blind": 0, "removed": 0}


def test_a_blind_joint_is_replaced_where_sighted_and_kept_where_blind():
    blind = hand.blind_file(joints_rows=[(1500.5, 2.5), (1550.0, 2.0), (2500.0, -2.0)])
    call = hand.pooled([hand.axis_call()], joints=[hand.joint(1500.0)],
                       sighted_px=[(200.0, 2000.0)])
    file, tally = _file(blind, call, hand.bands(Lattice()))
    assert file.joints_rows == (sawtooth_file.JointEntry(1500.0, 2.0),
                                sawtooth_file.JointEntry(2500.0, -2.0))
    joints = {(r["source"], r["position_px"]): r for r in file.notes["truth"]["joints"]}
    assert joints[("blind", 1500.5)]["removed"] == replaced.JOINT_THERE
    assert joints[("blind", 1550.0)]["removed"] == replaced.JOINT_SIGHTED
    assert joints[("blind", 2500.0)]["kept"] == "a blind position"
    assert joints[("truth", 1500.0)]["bands"] == hand.BANDS
    assert tally.joints["rows"] == {"truth": 1, "blind": 1, "removed": 2}
    # with nothing sighted on the scan axis every blind joint stands
    file, _tally = _file(blind, hand.pooled([hand.axis_call()]), hand.bands(Lattice()))
    assert file.joints_rows == blind.joints_rows


def test_a_line_told_by_its_form_on_a_square_page_is_written_and_says_so():
    call = hand.pooled([hand.axis_call([(LINE, 1, 1)], square=[LINE], told=False)])
    file, _tally = _file(hand.blind_file(), call, hand.bands(PLANTED))
    (line,) = _lines(file)
    (record,) = _records(file, "truth")
    assert record["square"] is True and record["index"] == LINE
    assert np.allclose(line.polyline[:, 1], PLANTED.end_px(LINE))


def test_a_truth_line_read_by_one_band_is_carried_along_that_tile_s_grid():
    bands = [hand.band(PLANTED, n, read=slice(0, 90)) for n in range(hand.BANDS)]
    bands[3] = hand.band(PLANTED, 3, slope=0.01)
    file, _tally = _file(hand.blind_file(), hand.pooled([hand.axis_call([(LINE, 1, 1)])]), bands)
    (line,) = _lines(file)
    across = hand.across_of(3)
    expected = PLANTED.end_px(LINE) + 0.01 * (np.asarray([0.0, across, 6399.0]) - across)
    assert np.allclose(line.polyline, np.column_stack([[0.0, across, 6399.0], expected]))
    (record,) = _records(file, "truth")
    assert record["points"] == 1


def test_a_bowed_line_keeps_its_measured_points_and_a_point_off_its_neighbours_is_held():
    """Each band's point bows up to 10.5 px off the straight line through the ends, and stays
    where it was measured; band 8 stands 6 px off the median of its neighbours (more than half a
    cell) and is put on that median."""
    bow = 10.5 * np.sin(np.pi * np.arange(hand.BANDS) / (hand.BANDS - 1)) ** 2
    neighbours = np.median(np.r_[bow[6:8], bow[9:11]])
    bow[8] = neighbours + 6.0
    bands = [hand.band(PLANTED, n, bow_px=float(bow[n])) for n in range(hand.BANDS)]
    file, _tally = _file(hand.blind_file(), hand.pooled([hand.axis_call([(LINE, 1, 1)])]), bands)
    (line,) = _lines(file)
    inner = line.polyline[1:-1]
    expected = PLANTED.end_px(LINE) + np.where(np.arange(hand.BANDS) == 8, neighbours, bow)
    assert np.allclose(inner[:, 0], [hand.across_of(n) for n in range(hand.BANDS)])
    assert np.allclose(inner[:, 1], expected)
    assert float(np.ptp(inner[:, 1])) > 10.0
    (record,) = _records(file, "truth")
    assert record["held_to_neighbours"] == 1


def test_each_region_read_gets_its_own_polyline_and_a_region_nothing_was_read_on_keeps_its_entries():
    left = hand.region(0, (0, 0), (6400, 3200))
    right = hand.region(1, (0, 3200), (6400, 3200))
    aside = hand.region(2, (6100, 6100), (300, 300))
    rows = [(hand.flat(PLANTED.end_px(LINE), 0.0, 3199.0), 1, 1),
            (hand.flat(6200.0, 6100.0, 6399.0), 1, 1)]
    blind = hand.blind_file(rows, regions=(left, right, aside), region_of=(0, 2))
    bands = [hand.band(PLANTED, n, region=0 if n < 6 else 1) for n in range(hand.BANDS)]
    file, tally = _file(blind, hand.pooled([hand.axis_call([(LINE, 1, 1)])]), bands)
    (on_left,), (on_right,) = _lines(file, 0), _lines(file, 1)
    assert (on_left.polyline[0, 0], on_left.polyline[-1, 0]) == (0.0, 3199.0)
    assert (on_right.polyline[0, 0], on_right.polyline[-1, 0]) == (3200.0, 6399.0)
    assert np.allclose(on_left.polyline[1:-1, 0], [hand.across_of(n) for n in range(6)])
    assert file.regions[2] == blind.regions[2]
    assert {r["region"] for r in _records(file, "truth")} == {0, 1}
    (aside_record,) = [r for r in _records(file, "blind") if r["region"] == 2]
    assert aside_record["kept"] == replaced.NOT_READ
    assert tally.lines["rows"] == {"truth": 2, "blind": 1, "removed": 1}
    # the columns of every region, which no band read, stand as the blind file has them
    assert [region.cols for region in file.regions] == [region.cols for region in blind.regions]


def test_the_cell_sizes_are_the_reading_s_baseline_and_the_file_s_formula():
    """The blind file measured its rows at 8.4 px and wrote a widening line (-1); the bands
    read cells of 8 px and the truth's one narrowing line (+1), so keeping either of the blind
    file's sizes fails."""
    blind = hand.blind_file([(hand.flat(PLANTED.end_px(200)), 1, -1)], device_px=8.4)
    file, _tally = _file(blind, hand.pooled([hand.axis_call([(LINE, 1, 1)])]),
                         hand.bands(PLANTED))
    entry = file.regions[0].rows
    extent_px = convert.along_extent_px(file.regions[0], "rows")
    assert blind.regions[0].rows.device_px == pytest.approx(8.4)
    assert entry.device_px == pytest.approx(CELL_PX)
    assert [(line.dots, line.sign) for line in entry.lines] == [(1, 1)]
    assert entry.cell_px == pytest.approx(CELL_PX / (1.0 + CELL_PX * 0.5 / extent_px))
    assert entry.cell_px != pytest.approx(blind.regions[0].rows.cell_px)
    assert entry.measured and entry.verdict.startswith("schedule; truth: page 0 rows ")
    assert entry.verdict.endswith(f"{N_CELLS - 4} of {N_CELLS} cell indices read here sighted")


def test_the_truth_s_lines_go_to_the_file_axis_their_scan_axis_names():
    """A page turned a quarter: its cell rows run along scan x, so their lines are the file's
    columns."""
    bands = hand.bands(PLANTED, scan_axis=1)
    call = hand.pooled([hand.axis_call([(LINE, 1, 1)], scan_axis=1)])
    file, tally = _file(hand.blind_file(), call, bands)
    assert _lines(file, axis="rows") == () and len(_lines(file, axis="cols")) == 1
    assert tally.lines["cols"]["truth"] == 1


def test_the_notes_keep_the_blind_source_s_and_name_every_record_by_its_content():
    blind = hand.blind_file([(hand.flat(PLANTED.end_px(LINE)), 1, 1),
                             (hand.flat(PLANTED.end_px(300)), 1, 1)],
                            joints_rows=[(2500.0, 2.0)])
    call = hand.pooled([hand.axis_call([(LINE, 1, 1)], blind=((0, 2), (290, 310),
                                                               (N_CELLS - 2, N_CELLS)))],
                       joints=[hand.joint(1500.0)], sighted_px=[(200.0, 2000.0)])
    file, _tally = _file(blind, call, hand.bands(PLANTED))
    assert file.notes["tool"] == "hand"
    truth = file.notes["truth"]
    json.dumps(file.notes, allow_nan=False)
    sawtooth_file.to_text(file)
    assert truth["snapshot"] == SNAPSHOT
    assert truth["constants"]["lines"]["MIN_BANDS"] > 0
    assert truth["constants"]["replaced"]["SAME_LINE_CELLS"] == replaced.SAME_LINE_CELLS
    (axis,) = truth["page_axes"]
    assert (axis["sighted"], axis["blind"]) == (N_CELLS - 24, 24)
    assert axis["sighted_stretches"] == [[2, 289], [310, N_CELLS - 3]]
    for record in truth["lines"]:
        assert {"source", "region", "axis", "page", "index", "at_px"} <= set(record)
    assert [(r["source"], r["index"]) for r in truth["lines"]] == [
        ("blind", LINE), ("truth", LINE), ("blind", 300)]
    assert [(r["source"], r["position_px"]) for r in truth["joints"]] == [
        ("truth", 1500.0), ("blind", 2500.0)]
