"""Fast tests of score.py, position.py, link.py and kbands.py on small hand-written lists and band
arrays (no scan, no decode): the matching order and the identity by position, the false lines, the
offsets, one band, the vote and the finder's call from k bands.
Run: PYTHONPATH=src:. env/bin/python -m pytest measure/e049_truth_lines/test_score.py -n 0
"""
from __future__ import annotations

import numpy as np
import pytest

from measure.e049_truth_lines import kbands, link, position
from measure.e049_truth_lines import score as S


def _line(index: int, v: float, wandering: bool = False, rng: tuple[int, int] | None = None,
          n_points: int = 2, by_band: list[int] | None = None) -> dict:
    lo, hi = rng if rng else (index, index)
    qs = by_band if by_band is not None else [index] * 3
    return dict(index=index, wandering=wandering, index_range=[lo, hi], bands_found=10, bands_filled=0,
                index_by_band=[[b, b * 64, b * 64 + 64, q, True] for b, q in enumerate(qs)],
                points=[[100.0 * i, v + 0.01 * i] for i in range(n_points)], fit_rms_px=0.4)


def _list(rows: list[dict], cols: list[dict]) -> dict:
    return {'rows': {'lines': rows}, 'cols': {'lines': cols}}


def test_match_takes_the_index_first_then_one_off_then_joints_and_the_rest_is_false() -> None:
    ref = _list([_line(10, 80.0), _line(30, 240.0), _line(50, 400.0)], [_line(5, 40.0, True, (4, 7))])
    var = _list([_line(10, 80.5), _line(31, 248.0), _line(70, 560.0)], [_line(6, 41.0, True, (6, 8))])
    m = S.match(ref, var, 'rows')
    assert (m['at_index'], m['one_off'], m['missed'], m['false']) == (1, 1, 1, 1)
    assert m['missed_indices'] == [50] and m['one_off_pairs'] == [[30, 31]]
    assert m['offset_at_index_points']['median_px'] == 0.5
    j = S.match(ref, var, 'cols')
    assert (j['joints_found'], j['joints_missed'], j['false']) == (1, 0, 0)


def test_a_line_at_the_joints_index_standing_at_the_printer_line_is_not_the_joint() -> None:
    # the joint 743 stands 4 px left of the printer line 744; two variant lines at 744 both stand
    # at the printer line: one is the line, the other a duplicate, and the joint is missed
    ref = _list([], [_line(744, 100.0, n_points=6), _line(743, 96.0, True, (741, 746), n_points=6)])
    var = _list([], [_line(744, 100.5, n_points=6), _line(744, 100.6, True, (743, 744), n_points=6)])
    m = S.match(ref, var, 'cols')
    assert (m['at_index'], m['joints_found'], m['false'], m['false_duplicate']) == (1, 0, 1, 1)
    assert m['joints_found_by_index_range_rule'] == 1          # the earlier rule took it for the joint
    var = _list([], [_line(744, 100.5, n_points=6), _line(742, 96.4, True, (742, 744), n_points=6)])
    m = S.match(ref, var, 'cols')
    assert (m['at_index'], m['joints_found'], m['false']) == (1, 1, 0)


def test_at_index_prefers_the_line_standing_at_the_reference_line() -> None:
    ref = _list([_line(10, 80.0)], [])
    var = _list([_line(10, 90.0), _line(10, 80.2, True)], [])
    m = S.match(ref, var, 'rows')
    assert m['at_index'] == 1 and m['at_index_reported_wandering'] == 1 and m['false'] == 1


def test_bands_at_another_index_are_counted_for_a_line_at_its_index() -> None:
    ref = _list([_line(10, 80.0)], [])
    var = _list([_line(10, 80.0, True, (10, 11), by_band=[10, 10, 11])], [])
    m = S.match(ref, var, 'rows')
    assert (m['at_index'], m['at_index_all_bands_at_it'], m['at_index_some_bands_elsewhere']) == (1, 0, 1)
    assert m['at_index_lines_with_bands_elsewhere'] == [[10, True, [[2, 11, 1]]]]


@pytest.mark.parametrize('held, unheld, called', [(19, 19, False), (20, 19, True)],
                         ids=['half-is-not-enough', 'more-than-half'])
def test_identity_needs_more_than_half_of_the_points(held: int, unheld: int, called: bool) -> None:
    k = ('joint', 1405)
    assert position.identity([k] * held + [None] * unheld)['identity'] == (k if called else None)


def test_one_band_counts_at_index_one_off_and_false_only_where_the_band_has_data() -> None:
    ref = _list([_line(10, 80.0)], [])
    nb, N = 3, 40
    Pm = np.tile(np.arange(N, dtype=float) * 8.0, (nb, 1))
    Pm[2, 9:12] = np.nan                                   # band 2 has no data at 10
    Tm = np.zeros((nb, N), bool)
    Tm[0, 10] = True; Tm[1, 11] = True; Tm[0, 25] = True   # at index, one off, a false one
    ob = S.one_band(ref, Pm, Tm, 'rows')
    assert ob['printer']['pairs'] == 2 and ob['printer']['at_index'] == 1 and ob['printer']['one_off'] == 1
    assert ob['false_per_cell']['false'] == 1


def _bands(nb: int, N: int, cells: dict[int, list[int]]) -> tuple[np.ndarray, np.ndarray, list[list[int]], np.ndarray]:
    D = np.ones((nb, N), bool); D[:, 0] = D[:, -1] = False
    Tm = np.zeros((nb, N), bool)
    for b, cs in cells.items():
        Tm[b, cs] = True
    thins = [np.where(Tm[b])[0].tolist() for b in range(nb)]
    return D, Tm, thins, np.zeros(N, bool)


def _k(cells: dict[int, list[int]], nb: int = 12, nbd: int = 12, draws: int = 20) -> dict:
    D, Tm, thins, ex = _bands(nb, 40, cells)
    ex[:] = True                                           # no false-line count here
    return kbands.k_bands([_line(10, 80.0)], [], D, Tm, thins, nbd, ex, np.random.default_rng(1), draws)['rows']


def test_the_vote_is_at_least_half_of_the_k_bands() -> None:
    rows = _k({b: [10] for b in range(6)}, draws=200)      # half the bands see it
    assert rows['12']['right_rate'] == 1.0
    assert rows['1']['right_rate'] is not None and 0.3 < rows['1']['right_rate'] < 0.7
    rows = _k({b: [11] for b in range(12)}, draws=50)      # every band one off
    assert rows['3']['wrong_rate'] == 1.0 and rows['3']['right_rate'] == 0.0


def test_the_finder_keeps_no_track_of_fewer_than_eight_bands() -> None:
    # keep_min: k = 5 calls nothing through k_bands (whose k < KEEP_MIN shortcut skips the finder
    # for the same outcome, so no case tells the shortcut apart) and through link.call itself
    assert link.call({b: [10] for b in range(5)}, 12) == []
    rows = _k({b: [10] for b in range(12)})
    assert rows['5']['right_rate'] == 1.0 and rows['5']['finder_right_rate'] == 0.0
    assert rows['8']['finder_right_rate'] == 1.0 and rows['12']['finder_right_rate'] == 1.0
    rows = _k({b: [10] for b in range(7)})                 # 7 of 12: the vote calls it, the finder not
    assert rows['12']['right_rate'] == 1.0 and rows['12']['finder_right_rate'] == 0.0


def test_the_finder_links_a_line_below_pass_one_and_calls_its_most_common_index() -> None:
    # 52 bands with data on the axis (pass 1 needs 26): 12 bands see the line, 8 at 10, the first
    # two at 11 and the last two at 9 (pairs, so the one-band correction leaves them); pass 2
    # links them and the track's most common index is 10, not its first band's or its last's
    cells = {b: [10] for b in range(12)}
    cells.update({0: [11], 1: [11], 10: [9], 11: [9]})
    rows = _k(cells, nb=12, nbd=52)
    assert rows['12']['finder_right_rate'] == 1.0 and rows['12']['right_rate'] == 1.0


_LINE_0_9: dict[int, list[int]] = {b: [10] for b in range(10)}


@pytest.mark.parametrize('thins, nbands_data', [
    # pass 1 fixes the line at 10 (16 bands of 32 >= 16), not the piece at 11 (10 bands); the
    # piece shares the line's bands 2-11, so it is no later piece to merge; at 10 bands it is above
    # keep_min, so only the absorption (under 12 bands, within one cell of the line) removes it
    ({**{b: [10] for b in range(16)}, **{b: [10, 11] for b in range(2, 12)}}, 32),
    # pass 1 fixes the line at 10 (16 bands of 32), not the piece at 11 in bands 16-27 after it;
    # at 12 bands the absorption does not take the piece, so only the merge (one cell off, the
    # next band) joins it into the line's fixed track
    ({**{b: [10] for b in range(16)}, **{b: [11] for b in range(16, 28)}}, 32),
    # pass 1 fixes the line (10 bands of 16 >= 8) and the merge joins the four bands at 11 after
    # it (where it did not, the absorption would take them)
    ({**_LINE_0_9, **{b: [11] for b in range(10, 14)}}, 16),
    # no pass 1 (10 bands of 52 < 26): pass 2 links line and piece band to band into one track
    # (where it did not, the merge would join them)
    ({**_LINE_0_9, **{b: [11] for b in range(10, 14)}}, 52),
], ids=['absorbed', 'merged', 'merged-or-absorbed', 'linked-or-merged'])
def test_link_calls_one_line_where_a_short_piece_stands_one_cell_beside_it(
        thins: dict[int, list[int]], nbands_data: int) -> None:
    assert link.call(thins, nbands_data) == [10]
