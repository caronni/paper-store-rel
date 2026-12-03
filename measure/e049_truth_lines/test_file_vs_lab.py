"""Fast tests of file_vs_lab.py on tiny hand-written sawtooth files and lab lists (no file of the
owner's read, no scan, no decode).
Run: PYTHONPATH=src:. env/bin/python -m pytest measure/e049_truth_lines/test_file_vs_lab.py -n 0 -q
"""
from __future__ import annotations

import json
import pathlib
from collections.abc import Sequence

import numpy as np
import pytest

from holo.receiver.lib import sawtooth_file as SF
from measure.e049_truth_lines import file_vs_lab as F

SIZE_PX: int = 1000
CELL_PX: float = 8.0
W_PX: float = 4.0


def _poly(along: float, lo: float = 0.0, hi: float = SIZE_PX - 1, wobble_px: float = 0.0,
          n: int = 21) -> np.ndarray:
    cross = np.linspace(lo, hi, n)
    wob = wobble_px * np.where(np.arange(n) % 2 == 0, 1.0, -1.0)
    return np.stack([cross, along + wob], axis=1)


def _axis(alongs: Sequence[float], dots_sign: Sequence[tuple[int, int]] | None = None, lo: float = 0.0,
          hi: float = SIZE_PX - 1) -> SF.AxisEntry:
    ds = dots_sign or [(1, 1)] * len(alongs)
    lines = tuple(SF.LineEntry(polyline=_poly(a, lo, hi), dots=d, sign=s) for a, (d, s) in zip(alongs, ds))
    return SF.AxisEntry(measured=True, reason='', verdict='test', device_px=8.1 if lines else None,
                        cell_px=CELL_PX if lines else None, lines=lines)


def _file(tmp_path: pathlib.Path, rows: Sequence[float] = (), cols: Sequence[float] = (),
          joints_cols: Sequence[float] = (), joints_rows: Sequence[float] = (),
          regions: tuple[SF.RegionEntry, ...] | None = None,
          rows_ds: Sequence[tuple[int, int]] | None = None) -> pathlib.Path:
    if regions is None:
        regions = (SF.RegionEntry(index=0, origin_yx=(0, 0), extent_px=(SIZE_PX, SIZE_PX),
                                  rows=_axis(list(rows), rows_ds), cols=_axis(list(cols))),)
    f = SF.SawtoothFile(
        capture=SF.CaptureEntry(sha256='0' * 64, shape_px=(SIZE_PX, SIZE_PX), channels=3, name='t.tiff'),
        declared=SF.Declared(dpi=2400.0, dpi_forced=True, format_ref='x', cell_dots=2, cell_px=CELL_PX),
        regions=regions,
        joints_rows=tuple(SF.JointEntry(p, 3.0) for p in joints_rows),
        joints_cols=tuple(SF.JointEntry(p, 3.3) for p in joints_cols), notes={'tool': 't'})
    path = tmp_path / 'f.sawtooth.json'
    SF.write(f, path)
    return path


def _ref_line(index: int, along: float, wandering: bool = False, step_px: float | None = 4.1,
              wobble_px: float = 0.0, lo: float = 50.0, hi: float = 950.0) -> dict:
    return dict(index=index, wandering=wandering, step_px=step_px,
                points=_poly(along, lo, hi, wobble_px, n=9).round(3).tolist())


def _ref(tmp_path: pathlib.Path, rows: Sequence[dict] = (), cols: Sequence[dict] = ()) -> pathlib.Path:
    path = tmp_path / 'ref.lines.json'
    path.write_text(json.dumps({'rows': {'w_px_per_dot': W_PX, 'lines': list(rows)},
                                'cols': {'w_px_per_dot': W_PX, 'lines': list(cols)}}))
    return path


def _rows(result: dict) -> dict:
    return result['regions'][0]['axes']['rows']


def test_a_line_at_its_cell(tmp_path: pathlib.Path) -> None:
    r = F.score(_file(tmp_path, rows=[400.5]), _ref(tmp_path, rows=[_ref_line(50, 400.0)]))
    c = _rows(r)['counts']
    assert (c['at_cell'], c['one_off'], c['false'], c['missed'], c['dots_or_sign_differ']) == (1, 0, 0, 0, 0)
    assert _rows(r)['offset_at_cell_px']['median'] == 0.5
    assert r['reference_dots']['rows'] == {'1 dot +': 1}
    assert _rows(r)['cell_source'] == 'device_px'          # the device's 8.1 before the cell's 8.0


def test_one_cell_early_and_one_late(tmp_path: pathlib.Path) -> None:
    r = F.score(_file(tmp_path, rows=[400.0 - CELL_PX + 0.5, 600.0 + CELL_PX]),
                _ref(tmp_path, rows=[_ref_line(50, 400.0), _ref_line(75, 600.0)]))
    a = _rows(r)
    assert (a['counts']['at_cell'], a['counts']['one_off'], a['counts']['missed']) == (0, 2, 0)
    assert [(o['index'], o['cells']) for o in a['one_off_lines']] == [(50, -1), (75, 1)]
    assert a['one_off_lines'][0]['offset_px'] == -7.5


@pytest.mark.parametrize('rows, ref_rows, counts, first, missed', [
    # listed farther first, so the nearer one holds the cell by its offset, not by its order
    ([401.0, 400.2], [(50, 400.0)], (1, 0, 1, 0, 0), ('duplicates', dict(offset_px=1.0)), []),
    ([400.0, 408.0], [(50, 400.0)], (1, 0, 0, 1, 0),
     ('false_lines', dict(why='one off a line already held')), []),
    ([400.0, 500.0], [(50, 400.0), (87, 700.0)], (1, 0, 0, 1, 1),
     ('false_lines', dict(along_px=500.0, why='at no reference line')), [87]),
], ids=['a-duplicate-the-nearer-holds-the-cell', 'a-one-off-line-beside-a-line-held-at-its-cell-is-false',
        'a-false-line-and-a-missed-line'])
def test_lines_held_duplicated_false_and_missed(tmp_path: pathlib.Path, rows: list[float],
                                                ref_rows: list[tuple[int, float]],
                                                counts: tuple[int, ...], first: tuple[str, dict],
                                                missed: list[int]) -> None:
    a = _rows(F.score(_file(tmp_path, rows=rows),
                      _ref(tmp_path, rows=[_ref_line(i, along) for i, along in ref_rows])))
    c = a['counts']
    assert (c['at_cell'], c['one_off'], c['duplicates'], c['false'], c['missed']) == counts
    name, fields = first
    assert {key: a[name][0][key] for key in fields} == fields
    assert a['missed_indices'] == missed


def test_a_line_standing_at_a_joint_and_not_at_the_printer_line_four_px_beside_it(tmp_path: pathlib.Path) -> None:
    ref = _ref(tmp_path, cols=[_ref_line(62, 504.0), _ref_line(61, 500.0, wandering=True, step_px=3.5)])
    r = F.score(_file(tmp_path, cols=[500.5, 504.2]), ref)
    a = r['regions'][0]['axes']['cols']
    assert (a['counts']['at_cell'], a['counts']['at_joint'], a['counts']['false']) == (1, 1, 0)
    assert a['at_joint_lines'][0]['index'] == 61 and a['at_joint_lines'][0]['offset_px'] == 0.5
    assert a['counts']['reference_lines'] == 1 and a['counts']['reference_joints'] == 1


def test_joints_paired_nearest_first_one_to_one_found_missed_false_and_one_at_a_printer_line(
        tmp_path: pathlib.Path) -> None:
    # cols: 295 and 302 both within reach of the joint at 300, listed farther first: the nearer
    # takes it and 295 is false (each reference joint paired once)
    ref = _ref(tmp_path, cols=[_ref_line(37, 300.0, True, 3.0), _ref_line(75, 600.0, True, None),
                               _ref_line(100, 800.0)],
               rows=[_ref_line(37, 300.0, True, 3.0), _ref_line(38, 306.0, True, 3.0)])
    r = F.score(_file(tmp_path, cols=[800.0], joints_cols=[295.0, 302.0, 801.0, 900.0],
                      joints_rows=[303.5]), ref)
    j = r['joints']['cols']
    assert j['counts'] == dict(reference=2, file=4, found=1, missed=1, false=3)
    assert j['found'][0]['index'] == 37 and j['found'][0]['offset_px'] == 2.0
    assert j['found'][0]['size_minus_step_px'] == 0.3
    assert j['missed'] == [dict(index=75, reference_px=600.0)]
    at = {f['file_px']: f['at_printer_line'] for f in j['false']}
    assert at == {295.0: False, 801.0: True, 900.0: False}
    # rows, against the rows' joints only: one file joint within reach of two takes the nearer
    # (306) and leaves 300 missed (each file joint paired once)
    rows = r['joints']['rows']
    assert rows['counts'] == dict(reference=2, file=1, found=1, missed=1, false=0)
    assert (rows['found'][0]['index'], rows['missed']) == (38, [dict(index=37, reference_px=300.0)])
    # an axis with no reference joint: a file joint there is false against a reference of zero
    bare = tmp_path / 'bare'
    bare.mkdir()
    r2 = F.score(_file(bare, cols=[800.0], joints_rows=[303.5]),
                 _ref(bare, cols=[_ref_line(100, 800.0)], rows=[_ref_line(100, 800.0)]))
    assert r2['joints']['rows']['counts'] == dict(reference=0, file=1, found=0, missed=0, false=1)


def _file_of_rows(tmp_path: pathlib.Path, polylines: Sequence[np.ndarray]) -> pathlib.Path:
    """A one-region file whose row lines are the given [cross, along] polylines."""
    lines = tuple(SF.LineEntry(polyline=np.asarray(p, float), dots=1, sign=1) for p in polylines)
    rows = SF.AxisEntry(measured=True, reason='', verdict='test', device_px=8.1, cell_px=CELL_PX,
                        lines=lines)
    return _file(tmp_path, regions=(SF.RegionEntry(index=0, origin_yx=(0, 0), extent_px=(SIZE_PX, SIZE_PX),
                                                   rows=rows, cols=_axis([])),))


def test_a_tilted_reference_over_part_of_the_range_is_compared_where_both_cover(tmp_path: pathlib.Path) -> None:
    slope = 0.02                                             # 5 px over the reference's 250 px
    ref_line = _ref_line(50, 400.0, wobble_px=1.0, lo=50.0, hi=300.0)
    pts = np.array(ref_line['points']); pts[:, 1] += slope * pts[:, 0]
    ref_line['points'] = pts.tolist()
    cross = np.linspace(0, SIZE_PX - 1, 21)
    line = np.stack([cross, 400.3 + slope * cross], axis=1)
    # whole-line medians differ by about 6.8 px: a scorer comparing them would not call this line
    # at its cell; over the shared cross range it stands 0.3 px from the reference
    assert abs(np.median(line[:, 1]) - np.median(pts[:, 1])) > F.LINE_TOL_PX + 3.0
    a = _rows(F.score(_file_of_rows(tmp_path, [line]), _ref(tmp_path, rows=[ref_line])))
    assert (a['counts']['at_cell'], a['counts']['one_off'], a['counts']['false']) == (1, 0, 0)
    assert abs(a['offset_at_cell_px']['median'] - 0.3) <= 1.0


def test_a_line_sharing_one_cross_sample_with_the_reference_is_not_compared(tmp_path: pathlib.Path) -> None:
    ref = _ref(tmp_path, rows=[_ref_line(50, 400.0, lo=SIZE_PX - 1, hi=SIZE_PX + 200.0)])
    a = _rows(F.score(_file(tmp_path, rows=[400.0]), ref))  # the two meet only at x 999
    assert (a['counts']['at_cell'], a['counts']['false'], a['counts']['missed']) == (0, 1, 1)
    assert a['false_lines'][0]['nearest']['index'] == 50


def test_a_reference_beyond_the_prefilter_by_median_along_is_not_compared(tmp_path: pathlib.Path) -> None:
    # a steep file line passes the short reference at x 0..50 (offset about 0 there), but their
    # medians along stand about 95 px apart, beyond PREFILTER_PX, so the two are never compared
    cross = np.linspace(0, SIZE_PX - 1, 21)
    line = np.stack([cross, 400.0 + 0.2 * cross], axis=1)
    ref_line = _ref_line(50, 405.0, lo=0.0, hi=50.0)
    assert np.median(line[:, 1]) - 405.0 > F.PREFILTER_PX
    assert abs(F.offset_px(line, np.array(ref_line['points']))) <= F.LINE_TOL_PX
    a = _rows(F.score(_file_of_rows(tmp_path, [line]), _ref(tmp_path, rows=[ref_line])))
    assert (a['counts']['at_cell'], a['counts']['false']) == (0, 1)


def test_a_one_off_line_within_reach_of_a_joint_is_counted_ambiguous(tmp_path: pathlib.Path) -> None:
    ref = _ref(tmp_path, cols=[_ref_line(62, 512.0), _ref_line(61, 500.0, wandering=True, step_px=3.5)])
    a = F.score(_file(tmp_path, cols=[504.0]), ref)['regions'][0]['axes']['cols']
    assert (a['counts']['one_off'], a['counts']['at_joint'], a['counts']['one_off_near_joint']) == (1, 0, 1)
    assert a['one_off_lines'][0]['near_joint'] == dict(index=61, offset_px=4.0)


def test_dots_and_sign_against_the_reference(tmp_path: pathlib.Path) -> None:
    r = F.score(_file(tmp_path, rows=[400.0, 600.0], rows_ds=[(1, 1), (1, -1)]),
                _ref(tmp_path, rows=[_ref_line(50, 400.0), _ref_line(75, 600.0)]))
    a = _rows(r)
    assert a['counts']['dots_or_sign_differ'] == 1
    assert a['dots_or_sign_differ'] == [dict(index=75, file=[1, -1], reference=[1, 1])]


def test_two_regions_each_scored_where_it_overlaps_the_reference(tmp_path: pathlib.Path) -> None:
    half = SIZE_PX // 2
    regions = (SF.RegionEntry(index=0, origin_yx=(0, 0), extent_px=(SIZE_PX, half),
                              rows=_axis([400.0], hi=half - 1), cols=_axis([])),
               SF.RegionEntry(index=1, origin_yx=(0, half), extent_px=(SIZE_PX, half),
                              rows=_axis([400.0 + CELL_PX], lo=half, hi=SIZE_PX - 1), cols=_axis([])))
    ref = _ref(tmp_path, rows=[_ref_line(50, 400.0), _ref_line(25, 200.0, lo=50.0, hi=300.0)])
    r = F.score(_file(tmp_path, regions=regions), ref)
    a0, a1 = (reg['axes']['rows'] for reg in r['regions'])
    assert (a0['counts']['reference_lines'], a0['counts']['at_cell'], a0['counts']['missed']) == (2, 1, 1)
    assert (a1['counts']['reference_lines'], a1['counts']['one_off'], a1['counts']['missed']) == (1, 1, 0)
    assert r['totals']['rows']['reference_lines'] == 3 and r['totals']['rows']['at_cell'] == 1


def test_the_command_writes_the_json_and_prints_the_table(tmp_path: pathlib.Path,
                                                          capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / 'o' / 'score.json'
    assert F.main([str(_file(tmp_path, rows=[400.0])), '--reference',
                   str(_ref(tmp_path, rows=[_ref_line(50, 400.0)])), '--out', str(out)]) == 0
    assert json.loads(out.read_text())['totals']['rows']['at_cell'] == 1
    assert 'axis' in capsys.readouterr().out
