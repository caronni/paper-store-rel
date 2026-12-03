"""Fast tests of from_windows.py: the score's rules on hand-built calls of the call's own classes
(`truth.lines.Line`, `truth.pooled.AxisCall`, `Joint`, `ScanAxisCall`, `PooledCall`) and a
hand-built reference, the refusals of the inputs, the tile's cells, the tile selection, the owner
shortcut and the start's move (no file of the owner's read, no scan).
Run: PYTHONPATH=src:. env/bin/python -m pytest measure/e049_truth_lines/test_from_windows.py -n 0 -q
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import numpy as np
import pytest

from holo.receiver import data
from holo.sawtooth.truth.lines import STATE_BLIND, STATE_LINE, STATE_NONE, Line
from holo.sawtooth.truth.pooled import AxisCall, Joint, PooledCall, ScanAxisCall
from holo.sawtooth.truth.reading import tile_owners
from measure.e049_truth_lines import from_windows as W

N_CELLS: int = 100
PAGE: int = 6


def _line(index: int, dots: int = 1, sign: int = 1, square: bool = False) -> Line:
    return Line(index=index, dots=dots, sign=sign, mean_dots=float(sign * dots), se_dots=0.05,
                bands=9, square=square)


def _axis(lines: tuple[Line, ...], blind: tuple[int, ...] = (), told: bool = True, axis: int = 0,
          scan_axis: int | None = None, page: int = PAGE) -> AxisCall:
    state = np.full(N_CELLS, STATE_NONE, np.int8)
    state[list(blind)] = STATE_BLIND
    for line in lines:
        state[line.index] = STATE_LINE
    return AxisCall(page=page, axis=axis, scan_axis=axis if scan_axis is None else scan_axis,
                    told=told, drift_cells=2.0, noise_dots={0: 0.2}, lines=lines, state=state,
                    mean_dots=np.zeros(N_CELLS), se_dots=np.full(N_CELLS, 0.05),
                    bands=np.full(N_CELLS, 9))


def _joint(position_px: float, square: bool = False, cells: tuple = (), scan_axis: int = 1) -> Joint:
    return Joint(scan_axis=scan_axis, position_px=position_px, size_px=3.5, size_dots=0.87,
                 se_dots=0.05, se_px=0.2, bands=12, square=square, cells=cells)


REF_LINES: dict[int, tuple[int, int]] = {10: (1, 1), 20: (1, 1), 30: (1, 1), 40: (1, 1), 50: (1, 1),
                                         70: (1, 1)}


def test_lines_at_index_one_off_missed_and_false() -> None:
    call = _axis((_line(10, square=True), _line(9), _line(21), _line(50, dots=2), _line(60),
                  _line(69, sign=-1)), blind=(30,))
    s = W.score_lines(call, REF_LINES, {})
    assert (s['reference'], s['called'], s['at_index'], s['one_off']) == (6, 6, 2, 2)
    assert (s['told'], s['called_by_form']) == (True, 1)
    assert [(e['index'], e['called'], e['cells']) for e in s['one_off_lines']] == [(20, 21, 1),
                                                                                  (70, 69, -1)]
    assert s['missed_indices'] == dict(blind=[30], sighted_none=[40])
    assert (s['missed'], s['missed_at_joint']) == (2, 0)
    assert [(f['index'], f['why']) for f in s['false_lines']] == [
        (9, 'one off a line already held'), (60, 'at no reference line within one cell')]
    # dots compared at index (50: 2 against 1) and one off (69: sign - against +)
    assert [(d['index'], d['call'], d['reference']) for d in s['differ']] == [
        (50, [2, 1], [1, 1]), (70, [1, -1], [1, 1])]
    assert s['states'] == dict(sighted_line=6, sighted_none=93, blind=1)


def test_one_off_takes_no_cell_a_reference_holds_and_each_call_once() -> None:
    # 11 is one off 10 and 12; 10 takes it first (the earlier first), 12 is then missed
    s = W.score_lines(_axis((_line(11),)), {10: (1, 1), 12: (1, 1)}, {})
    assert [(e['index'], e['called']) for e in s['one_off_lines']] == [(10, 11)]
    assert s['missed_indices']['sighted_none'] == [12]
    # a call at another reference's index is that reference's, never a one off
    s = W.score_lines(_axis((_line(11),)), {10: (1, 1), 11: (1, 1)}, {})
    assert (s['at_index'], s['one_off'], s['missed']) == (1, 0, 1)


def test_missed_on_an_untold_axis_keeps_its_state_and_a_joint_is_said_beside_it() -> None:
    s = W.score_lines(_axis((), blind=(30,), told=False), REF_LINES, {})
    assert (s['told'], s['missed_split']) == (False, dict(blind=1, sighted_none=5))
    s = W.score_lines(_axis((), blind=(30,)), REF_LINES, {30: False, 40: True, 41: True})
    assert s['missed_indices'] == dict(blind=[30], sighted_none=[10, 20, 40, 50, 70])
    assert s['missed_at_joint_list'] == [dict(index=30, by_form=False), dict(index=40, by_form=True)]
    assert (s['missed_at_joint'], s['missed_at_joint_by_form']) == (2, 1)


def test_a_reference_line_without_dots_is_not_compared() -> None:
    s = W.score_lines(_axis((_line(10, dots=3),)), {10: (None, None)}, {})
    assert (s['at_index'], s['dots_or_sign_differ']) == (1, 0)


REF_JOINTS: list[dict] = [dict(index=80, position_px=1000.0, step_px=3.6),
                          dict(index=300, position_px=2000.0, step_px=None),
                          dict(index=520, position_px=3000.0, step_px=3.3)]


def test_joints_found_missed_and_false_by_position() -> None:
    joints = (_joint(1005.0, square=True), _joint(1007.0), _joint(2008.5), _joint(4000.0, square=True))
    s = W.score_joints(joints, ((0.0, 2500.0),), REF_JOINTS)
    assert (s['reference'], s['called'], s['found'], s['missed'], s['false']) == (3, 4, 1, 2, 3)
    found = s['found_list'][0]
    assert (found['index'], found['offset_px'], found['size_minus_step_px']) == (80, 5.0, -0.1)
    # 2008.5 is beyond the 8 px pairing: 2000 missed (in a sighted stretch), 3000 missed (not)
    assert [(m['index'], m['sighted']) for m in s['missed_list']] == [(300, True), (520, False)]
    assert [f['position_px'] for f in s['false_list']] == [1007.0, 2008.5, 4000.0]
    assert (s['found_by_form'], s['false_by_form']) == (1, 1)


def test_joints_pair_nearest_first_one_to_one() -> None:
    # two calls within reach of one reference joint, the farther listed first: the nearer takes it
    s = W.score_joints((_joint(1006.0), _joint(998.0)), (), REF_JOINTS[:1])
    assert s['found_list'][0]['call_px'] == 998.0
    assert [f['position_px'] for f in s['false_list']] == [1006.0]
    # one call within reach of two reference joints: it takes the nearer, the other is missed
    s = W.score_joints((_joint(1003.0),), (), [dict(index=80, position_px=1000.0, step_px=3.6),
                                                dict(index=81, position_px=1005.0, step_px=3.6)])
    assert ([f['index'] for f in s['found_list']], [m['index'] for m in s['missed_list']]) == ([81], [80])


def _call(rows: AxisCall, cols: AxisCall, joints: tuple[Joint, ...]) -> PooledCall:
    return PooledCall(axes=(rows, cols), scan_axes=(
        ScanAxisCall(scan_axis=1, joints=joints, sighted_px=((0.0, 5000.0),)),), rounds=2)


REFERENCE: dict = dict(rows=dict(lines={10: (1, 1)}, joints=[]),
                       cols=dict(lines={20: (1, 1), 40: (1, 1)}, joints=REF_JOINTS[:1]))


def test_score_call_maps_axes_and_the_joints_cells_of_its_page() -> None:
    joint = _joint(1000.0, square=True, cells=((PAGE, 1, 20), (5, 1, 40)))
    call = _call(_axis((_line(10),), axis=0), _axis((), axis=1), (joint,))
    s = W.score_call(call, REFERENCE, page=PAGE)
    assert s['lines']['rows']['at_index'] == 1
    # only page 6's joint cell is said beside the missed line on page 6
    assert s['lines']['cols']['missed_indices'] == dict(blind=[], sighted_none=[20, 40])
    assert s['lines']['cols']['missed_at_joint_list'] == [dict(index=20, by_form=True)]
    assert (s['joints']['cols']['found'], s['joints']['cols']['found_by_form']) == (1, 1)
    assert s['joints']['rows'] == W.score_joints((), (), [])
    # the record of the same call: states by name, the forms said
    record = json.loads(json.dumps(W.call_json(call)))
    assert record['axes'][0]['counts'] == dict(line=1, none=N_CELLS - 1, blind=0)
    assert record['axes'][0]['lines'][0]['square'] is False
    assert record['scan_axes'][0]['joints'][0]['square'] is True
    assert W.table(s, None).splitlines()[1].split()[:5] == ['rows', 'new', 'reading', '1', '1']


def test_a_page_whose_rows_run_along_scan_x_is_refused() -> None:
    call = _call(_axis((), axis=0, scan_axis=1), _axis((), axis=1, scan_axis=0), ())
    with pytest.raises(ValueError, match='scan axis 1'):
        W.score_call(call, REFERENCE, page=PAGE)


def test_the_scored_page_is_named_or_the_only_one() -> None:
    assert W.scored_page([6, 6], None) == 6 and W.scored_page([5, 6], 5) == 5
    with pytest.raises(ValueError, match='--page'):
        W.scored_page([5, 6], None)
    with pytest.raises(ValueError, match='no tile read'):
        W.scored_page([6], 5)


def test_tile_selection() -> None:
    tiles = W.parse_tiles('0:6,2:4')
    assert tiles == (range(0, 6), range(2, 4))
    assert W.selected((5, 3), tiles) and not W.selected((6, 3), tiles) and not W.selected((0, 4), tiles)
    assert W.parse_tiles(None) is None and W.selected((51, 35), None)
    for bad in ('0:6', '0:6,a:4', '3:3,0:1', '0-6,0:6'):
        with pytest.raises(ValueError):
            W.parse_tiles(bad)


def _placement(page: int, level: int, origin: tuple[int, int], shape: tuple[int, int] = (80, 80),
               capture_id: str = 'cap') -> data.Placement:
    ys, xs = np.mgrid[0:shape[0]:3, 0:shape[1]:3]
    return data.Placement(window_id=(capture_id, level, 0, (0, 0, shape[0], shape[1])),
                          capture_id=capture_id, level_index=level, region_index=0, patch_ordinal=0,
                          page=page, rot_k=0, page_origin_yx=origin,
                          native_affine=(7.9, 0.01, 120.0, -0.01, 7.8, 95.0), pitch_px=7.85,
                          route='test', local_cells_yx=np.c_[ys.ravel(), xs.ravel()].astype(np.int16))


def _certificate(page: int, ty: int, tx: int, stream: str = 'C') -> data.Certificate:
    return data.Certificate(page=page, ty=ty, tx=tx, stream_id=stream, user_bits=np.zeros(8, np.uint8),
                            source='tiles/scan')


def test_gather_takes_this_scans_placements_and_the_certificates_of_their_pages() -> None:
    facts = [_placement(6, 2, (0, 0)), _placement(5, 2, (0, 0), capture_id='other'),
             _certificate(6, 0, 1), _certificate(6, 0, 1, 'M'), _certificate(5, 0, 0)]
    placements, certificates = W.gather(facts, 'cap', 'facts.npz')
    assert placements == (facts[0],)
    assert sorted(certificates) == [(6, 0, 1, 'C'), (6, 0, 1, 'M')]
    with pytest.raises(ValueError, match='no placement of this scan'):
        W.gather(facts, 'absent', 'facts.npz')
    with pytest.raises(ValueError, match=r'no certificate on the pages \[5\]'):
        W.gather([facts[1]], 'other', 'facts.npz')


def _steps(capture_id: str = 'cap', k: int = 4) -> data.CaptureSteps:
    axis = data.StepAxis(polylines=(), region=np.zeros(0, np.int16), dots=np.zeros(0, np.int8),
                         sign=np.zeros(0, np.int8), joint_position_px=np.zeros(0, np.float32),
                         joint_size_px=np.zeros(0, np.float32))
    return data.CaptureSteps(capture_id=capture_id, k=k, region_index=np.zeros(1, np.int16),
                             region_origin_yx=np.zeros((1, 2), np.int64),
                             region_extent_px=np.full((1, 2), 100, np.int64),
                             cell_px=np.full((1, 2), np.nan), rows=axis, cols=axis)


def test_the_file_must_be_the_snapshots_capture_steps_of_this_scan() -> None:
    W.check_file([_steps()], _steps(), 'cap', 'facts.npz', 'p7.sawtooth.json')
    with pytest.raises(ValueError, match='no CaptureSteps of this scan'):
        W.check_file([_steps('other')], _steps(), 'cap', 'facts.npz', 'p7.sawtooth.json')
    with pytest.raises(ValueError, match='is not the CaptureSteps'):
        W.check_file([_steps()], _steps(k=3), 'cap', 'facts.npz', 'p7.sawtooth.json')


def test_the_tiles_cells_stand_at_their_place_in_the_tile(monkeypatch: pytest.MonkeyPatch) -> None:
    from holo.receiver.plugins import field_tiers
    cells = np.array([[64 * 2 + 0, 64 * 3 + 5], [64 * 2 + 63, 64 * 3 + 0]])
    template = SimpleNamespace(page_cells_yx=cells, bits=np.array([1, 0], np.uint8))
    monkeypatch.setattr(field_tiers, 'certified_template', lambda *args: template)
    job = W.Job(page=PAGE, tile_yx=(2, 3), plane=0, owner=0, level=2, ppc=8.0, start=np.eye(2, 3))
    known = W.known_of(None, None, job, {}, {})
    assert known.shape == (1, 64, 64)
    assert (known[0, 0, 5], known[0, 63, 0]) == (1.0, 0.0)
    assert np.isnan(known).sum() == 64 * 64 - 2
    monkeypatch.setattr(field_tiers, 'certified_template', lambda *args: None)
    assert W.known_of(None, None, job, {}, {}) is None


def test_owners_are_tile_owners_page_by_page_as_indices_of_all_placements() -> None:
    placements = [_placement(6, 1, (0, 0)), _placement(5, 2, (0, 0)), _placement(6, 2, (40, 40)),
                  _placement(6, 1, (0, 0)), _placement(5, 2, (64, 64))]
    ppc = [4.0, 8.0, 8.0, 4.0, 8.0]
    got = W.owners(placements, ppc, (256, 256))
    for page, members in ((6, [0, 2, 3]), (5, [1, 4])):
        want = tile_owners([(placements[i], ppc[i]) for i in members], (256, 256))
        assert {k[1:]: v for k, v in got.items() if k[0] == page} == {
            tile: members[index] for tile, index in want.items()}
    assert got[(5, 0, 0)] == 1 and got[(5, 2, 2)] == 4 and (6, 3, 3) not in got


def test_start_move_at_the_tile_middle() -> None:
    start = np.array([[8.0, 0.0, 100.0], [0.0, 8.0, 50.0]])
    moved = start.copy()
    moved[:, 2] += (3.0, -4.0)
    move, cells, change = W.start_move(start, moved, (1, 2))
    assert np.allclose(move, (3.0, -4.0)) and cells == pytest.approx(5.0 / 8.0) and change == 0.0
    scaled = start.copy()
    scaled[0, 0] = 8.08
    move, _cells, change = W.start_move(start, scaled, (1, 0))
    assert move[0] == pytest.approx(0.08 * 96) and change == pytest.approx(1.0)
