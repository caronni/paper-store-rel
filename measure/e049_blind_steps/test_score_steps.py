"""Fast tests of score_steps.py on small hand-written version-2 lists (no fixture build, no scan):
the pairing and its threshold, the k-aware cell, the joints on both axes of an S-only list, the
signs, and the scrap bound.  Run: PYTHONPATH=src:. env/bin/python -m pytest measure/e049_blind_steps/test_score_steps.py
"""
import math

import pytest

from measure.e049_blind_steps import score_steps as S


def _row(y, sign=None, x1=1999.0, x0=0.0, **kw):
    line = {'cls': 'drop', 'points': [[x0, float(y)], [x1, float(y)]], **kw}
    if sign is not None:
        line['sign'] = sign
    return line


def _list(rows=(), cols=(), joints=(), row_joints=(), joints_key='row_joints', pitch=None, hw=(1000, 2000),
          w=2.0, **extra):
    L = {'version': 2, 'scan_shape_hw': list(hw),
         'rows': {'w_px_per_dot': w, 'lines': list(rows)}, 'cols': {'w_px_per_dot': w, 'lines': list(cols)},
         'joints': {'lines': list(joints)}, joints_key: {'lines': list(row_joints)}, **extra}
    if pitch is not None:
        L['pitch'] = {ax: {'cell_px': pitch, 'w_px_per_dot': w} for ax in ('rows', 'cols')}
    return L


# ------------------------------------------------------------------ the cell and the pairing
def test_the_cell_is_k_times_the_dot_and_never_two_dots_assumed():
    L = _list(w=2.0)
    with pytest.raises(S.Unknown):
        S.list_cell(L, 'rows', None)                      # no pitch, no k: refused, never 2 w
    assert S.list_cell(L, 'rows', 3) == (6.0, 'k * rows.w_px_per_dot')
    assert S.list_k(dict(L, k_dots=3), None) == (3, 'k_dots')
    assert S.list_cell(_list(pitch=6.0), 'cols', None) == (6.0, 'pitch.cols.cell_px')


def test_pairing_at_half_the_k3_cell_with_place_signs_and_classes():
    # k = 3, 2 px a dot: the cell is 6 px, the pairing threshold 3 px (compare.py's 2 w is 4 px,
    # half of it 2 px, which would lose the 2.5 px pair)
    T = _list(rows=[_row(100, 1), _row(200, 1), _row(300, 1), _row(400, 1)], pitch=6.0, k_dots=3)
    M = _list(rows=[_row(102.5, 1), _row(196.5, 1), _row(300, -1), _row(400, 0)], pitch=6.0, k_dots=3)
    o = S.score(M, T)
    A = o['axes']['rows']
    assert (A['cell_px'], A['pair_threshold_px']) == (6.0, 3.0)
    assert (A['found'], A['missed'], A['false']) == (3, 1, 1)
    assert [m['median_position_px'] for m in A['missed_lines']] == [200.0]
    assert [f['median_position_px'] for f in A['false_lines']] == [196.5]
    assert A['axis_constant_px'] == 0.0                   # median of 2.5, 0, 0
    assert A['found_at_place'] == 2                       # 2.5 px is more than 6 / 4 off it
    assert A['off_constant_pairs_gt_quarter_cell'] == 1 and A['off_constant_pairs_gt_half_cell'] == 0
    assert A['confusion_measuredcls_x_truthfamily'] == {'drop|printer': 3}
    assert A['signs']['drop|printer'] == {'pairs': 3, 'right': 1, 'wrong': 1, 'unknown': 1, 'no_truth_sign': 0}
    assert o['k'] == {'truth': 3, 'truth_source': 'k_dots', 'measured': 3, 'measured_source': 'k_dots',
                      'agree': True}


def test_a_truth_without_signs_reports_no_truth_sign_never_wrong():
    T = _list(rows=[_row(100), _row(200)], pitch=4.0)
    M = _list(rows=[_row(100, 1), _row(200, -1)], pitch=4.0)
    assert S.score(M, T)['axes']['rows']['signs']['drop|printer'] == {
        'pairs': 2, 'right': 0, 'wrong': 0, 'unknown': 0, 'no_truth_sign': 2}


def test_the_spacing_rule_is_compare_pys_threshold():
    T = _list(rows=[_row(100), _row(200), _row(300)], pitch=4.0)
    M = _list(rows=[_row(130), _row(200), _row(300)], pitch=4.0)
    cell, spacing = S.score(M, T, 'cell')['axes']['rows'], S.score(M, T, 'spacing')['axes']['rows']
    assert spacing['pair_threshold_px'] == 50.0 and spacing['found'] == 3     # half the 100 px spacing
    assert cell['pair_threshold_px'] == 2.0 and (cell['found'], cell['missed'], cell['false']) == (2, 1, 1)


# ------------------------------------------------------------------ joints on both axes, S only
def test_an_s_only_list_pairs_its_joints_on_both_axes():
    T = _list(joints=[{'x_px': 500.5, 'sign': 1}], row_joints=[{'y_px': 250.5, 'sign': -1}], pitch=4.0)
    # the port's form: the row joints under joints_rows, their position written as x_px
    M = _list(joints=[{'x_px': 501.5, 'sign': 0}], row_joints=[{'x_px': 251.0, 'sign': -1}],
              joints_key='joints_rows', pitch=4.0)
    o = S.score(M, T)
    for ax, d, signs in (('cols', 1.0, (0, 1)), ('rows', 0.5, (1, 0))):
        A = o['axes'][ax]
        assert (A['found'], A['missed'], A['false']) == (1, 0, 0)
        assert A['confusion_measuredcls_x_truthfamily'] == {'joint|joint': 1}
        J = A['joints']
        assert (J['found'], J['missed'], J['false'], J['found_at_place']) == (1, 0, 0, 1)
        assert J['d_px']['median'] == d
        assert (J['signs']['right'], J['signs']['unknown']) == signs
    # compare.py's threshold: half the printer lines' spacing, which an S-only list has not
    sp = S.score(M, T, 'spacing')
    assert all(math.isnan(sp['axes'][ax]['pair_threshold_px']) and sp['axes'][ax]['found'] == 0
               for ax in S.AXES)


def test_a_joint_taken_for_a_dropped_line_is_a_class_confusion():
    T = _list(rows=[_row(100, 1)], row_joints=[{'y_px': 600.5, 'sign': 1}], pitch=4.0)
    M = _list(rows=[_row(100, 1), _row(600.5, 1)], pitch=4.0)
    A = S.score(M, T)['axes']['rows']
    assert A['confusion_measuredcls_x_truthfamily'] == {'drop|printer': 1, 'drop|joint': 1}
    assert len(A['misclassified']) == 1
    assert (A['joints']['found'], A['joints']['missed']) == (0, 1)


# ------------------------------------------------------------------ confetti: the scrap bound
SCRAPS = [{'quadrant': 0, 'rot_k': 0, 'cut_y_px': [0, 400], 'cut_x_px': [0, 800], 'platen_yx': [100, 100]},
          {'quadrant': 1, 'rot_k': 1, 'cut_y_px': [0, 800], 'cut_x_px': [0, 400], 'platen_yx': [100, 1000]}]


def test_the_scraps_are_boxes_on_the_platen_turned_by_rot_k():
    assert S.scrap_boxes({'scraps': SCRAPS}) == [
        {'quadrant': 0, 'y0': 100, 'y1': 499, 'x0': 100, 'x1': 899},
        {'quadrant': 1, 'y0': 100, 'y1': 499, 'x0': 1000, 'x1': 1799}]


def test_a_segment_is_scored_inside_its_scrap_and_never_extended_past_it():
    T = _list(rows=[_row(300.0, 1, x0=100.0, x1=899.0, scrap=0)], pitch=4.0, scraps=SCRAPS)
    M = _list(rows=[
        _row(300.5, 1),                                   # across both scraps and the gutter: two pieces
        _row(301.0, 1, x0=1000.0, x1=1799.0),             # scrap 1 only, where the truth has no line
        _row(200.0, 1, x0=905.0, x1=995.0),               # the gutter only
    ], pitch=4.0)
    A = S.score(M, T)['axes']['rows']
    assert (A['truth_lines'], A['measured_lines']) == (1, 4)
    assert (A['found'], A['missed'], A['false']) == (1, 0, 3)
    assert [o['median_position_px'] for o in A['measured_outside_every_scrap']] == [200.0]
    assert sorted((f['scrap'], f['median_position_px']) for f in A['false_lines']) == [(1, 300.5), (1, 301.0)]
    e = A['pairs'][0]['error_px']
    assert (e['min'], e['max']) == (0.5, 0.5)
    # every sample of the pair lies inside scrap 0's box (x 100 to 899)
    u = S.samples(T, 'rows', S.scrap_boxes(T))
    assert e['n'] == int(((u >= 100) & (u <= 899)).sum())


def test_a_measured_line_bending_outside_its_scrap_is_not_read_there():
    T = _list(rows=[_row(300.0, 1, x0=100.0, x1=899.0, scrap=0)], pitch=4.0, scraps=SCRAPS)
    bent = {'cls': 'drop', 'sign': 1, 'points': [[100.0, 300.0], [899.0, 300.0], [960.0, 340.0]]}
    A = S.score(_list(rows=[bent], pitch=4.0), T)['axes']['rows']
    assert (A['found'], A['false']) == (1, 0)
    assert A['pairs'][0]['error_px']['max'] == 0.0


def test_a_tagged_scrap_is_kept_and_a_wrong_tag_refused():
    T = _list(rows=[_row(300.0, 1, x0=100.0, x1=899.0, scrap=0)], pitch=4.0, scraps=SCRAPS)
    tagged = _list(rows=[_row(300.0, 1, x0=100.0, x1=899.0, scrap=1)], pitch=4.0)
    A = S.score(tagged, T)['axes']['rows']                # tagged to scrap 1 but lying in scrap 0
    assert (A['found'], A['false'], len(A['measured_outside_every_scrap'])) == (0, 1, 1)
    with pytest.raises(S.Unknown):
        S.score(_list(rows=[_row(300.0, 1, scrap=7)], pitch=4.0), T)
