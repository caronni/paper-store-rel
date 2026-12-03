"""The truth call's pooling of lines and joints (`holo.sawtooth.truth.pooled`,
SAWTOOTH-TRUTH-2026-11-27 sections 3.2 and 3.3) on synthetic band series drawn from seeded
generators (`_truth_support`): each centre with the plane's noise and its tile's lock error,
under half a dot by default.  The band noise is given as the spread of a cell's span in
dots: page 7's certified planes read 0.17 to 0.28 dots (measure/e049_truth_lines/pooled_check.py)."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

import numpy as np
import pytest

from holo.sawtooth.tests._truth_support import Page, centres, draw, noise_for
from holo.sawtooth.truth import lines as lines_
from holo.sawtooth.truth.pooled import PooledCall, pooled_call
from holo.sawtooth.truth.series import BandSeries

#: A page turned on the scanner: one px of drift a band, three cells over 24 bands of 8 px cells.
TURNED = Page(drift_px=1.0)
#: The bands that read an index or a scan position too few to call it, and just enough.
FEW = tuple(range(lines_.MIN_BANDS - 1))
ENOUGH = tuple(range(lines_.MIN_BANDS))


def _lines(call: PooledCall, axis: int = 0) -> list[tuple[int, int, int]]:
    found = [a for a in call.axes if a.axis == axis][0]
    return [(line.index, line.dots, line.sign) for line in found.lines]


def _joints(call: PooledCall, scan_axis: int) -> list:
    return [j for s in call.scan_axes if s.scan_axis == scan_axis for j in s.joints]


def _planes(page: Page, sd_dots: float, seed: int, n_planes: int,
            bands: tuple[int, ...] | None = None) -> list[BandSeries]:
    """The page axis' series in `n_planes` planes, each from its own seed."""
    return [series for plane in range(n_planes)
            for series in draw(page, noise_for(sd_dots, page), seed + plane, plane, bands)]


@pytest.mark.parametrize("descending", [False, True], ids=["cells-up-the-scan", "turned-a-half"])
def test_a_dropped_and_a_repeated_line_at_k2_come_back_at_their_index(descending: bool):
    # a page turned a half on the scanner has its cells run down the scan axis: each band is
    # read the way its own centres run, so the same lines come back with the same signs
    page = replace(TURNED, lines=((40, 1, 1), (120, 1, -1)), descending=descending)
    call = pooled_call(draw(page, noise_for(0.2, page), seed=11), page.k, page.cell_px)
    assert _lines(call) == [(40, 1, 1), (120, 1, -1)]
    assert _joints(call, 0) == []
    axis = call.axes[0]
    assert axis.told and axis.drift_cells > 2.0
    assert abs(axis.lines[0].mean_dots - 1.0) < 0.15 and abs(axis.lines[1].mean_dots + 1.0) < 0.15


def test_one_and_two_dot_lines_at_k3_come_back_with_their_dots_and_sign():
    page = Page(k=3, cell_px=9.0, drift_px=1.2, lines=((30, 1, 1), (80, 2, 1), (140, 2, -1)))
    call = pooled_call(draw(page, noise_for(0.2, page), seed=12), page.k, page.cell_px)
    assert _lines(call) == [(30, 1, 1), (80, 2, 1), (140, 2, -1)]
    assert _joints(call, 0) == []


def test_lines_closer_than_the_baseline_window_all_come_back():
    page = replace(TURNED, lines=tuple((c, 1, 1) for c in range(50, 160, 10)))
    call = pooled_call(draw(page, noise_for(0.2, page), seed=13), page.k, page.cell_px)
    assert _lines(call) == [(c, 1, 1) for c in range(50, 160, 10)]


def test_clean_bands_at_the_measured_noise_call_nothing_and_are_sighted():
    page = replace(TURNED, n_cells=400, n_bands=36)
    call = pooled_call(draw(page, noise_for(0.27, page), seed=14), page.k, page.cell_px)
    axis = call.axes[0]
    assert axis.lines == () and _joints(call, 0) == []
    # an index is sighted with both its neighbours read, so the two cells at each end are not
    assert np.all(axis.state[2:-2] == lines_.STATE_NONE)
    assert np.all(axis.state[[0, 1, -2, -1]] == lines_.STATE_BLIND)
    assert 0.2 < axis.noise_dots[0] < 0.34


@pytest.mark.parametrize("bands, n_planes, sd_dots, called", [
    (FEW, 1, 0.1, False),
    # several planes of one band are one band's reading: three planes of too few bands
    (FEW, 3, 0.1, False),
    # enough bands, too noisy for one dot to stand Z_SIGHT standard errors out
    (ENOUGH, 1, 0.6, False),
    # one band more than too few, read clean: the same line and joint are called, so it is the
    # count of bands, and their noise, that blinds an index and a scan position
    (ENOUGH, 1, 0.1, True),
], ids=["too-few-bands", "too-few-bands-in-three-planes", "enough-bands-too-noisy", "enough"])
def test_too_few_bands_or_too_noisy_ones_leave_index_and_position_blind_and_call_nothing(
        bands: tuple[int, ...], n_planes: int, sd_dots: float, called: bool):
    # a joint of 0.6 dot, which three bands cannot mistake for a line's whole dot; read without
    # lock errors, which three bands do not average out (the two pages' case below)
    page = replace(TURNED, lines=((60, 1, 1),), joints=((1203.0, 2.4),), lock_dots=0.0)
    call = pooled_call(_planes(page, sd_dots, 15, n_planes, bands), page.k, page.cell_px)
    axis, (scan,) = call.axes[0], call.scan_axes
    assert axis.bands[60] == len(bands)
    if called:
        assert _lines(call) == [(60, 1, 1)] and axis.state[60] == lines_.STATE_LINE
        (joint,) = scan.joints
        assert abs(joint.position_px - 1203.0) < 0.5 * page.cell_px and joint.bands == len(bands)
    else:
        assert axis.lines == () and np.all(axis.state == lines_.STATE_BLIND)
        assert scan.joints == () and scan.sighted_px == ()


def test_the_first_and_last_index_are_never_sighted_even_where_read():
    spans = np.full((5, 30), 1.0)
    pool = lines_.index_pool(spans, np.full(5, 100.0), np.arange(5))
    assert pool.sighted[1:-1].all()
    assert not pool.sighted[0] and not pool.sighted[-1]


def test_two_lines_one_cell_apart_are_both_called():
    for page in (replace(TURNED, lines=((60, 1, 1), (61, 1, 1), (120, 1, -1), (121, 1, -1))),
                 Page(n_bands=24, drift_px=0.0, lines=((60, 1, 1), (61, 1, 1)))):
        call = pooled_call(draw(page, noise_for(0.15, page), seed=23), page.k, page.cell_px)
        assert _lines(call) == sorted(page.lines), call.axes[0].lines
        assert _joints(call, 0) == []
        for line in call.axes[0].lines:
            assert abs(abs(line.mean_dots) - 1.0) < 0.15


def test_a_noisy_plane_and_a_clean_one_pool_by_their_own_noise():
    page = replace(TURNED, lines=((70, 1, 1), (130, 1, 1)))
    clean = draw(page, noise_for(0.15, page), seed=16, plane=0)
    noisy = draw(page, noise_for(0.6, page), seed=17, plane=1)
    alone = pooled_call(clean, page.k, page.cell_px)
    both = pooled_call(clean + noisy, page.k, page.cell_px)
    assert _lines(both) == [(70, 1, 1), (130, 1, 1)]
    noise = both.axes[0].noise_dots
    assert noise[1] > 3.0 * noise[0]
    # the noisy plane adds its weight, about a sixteenth of the clean one's, and no more
    ratio = both.axes[0].se_dots[100] / alone.axes[0].se_dots[100]
    assert 0.9 < ratio < 1.0


def test_joints_on_both_scan_axes_of_a_turned_page_at_their_position_and_size():
    rows = replace(TURNED, axis=0, scan_axis=0, joints=((611.0, 3.2), (1187.0, -3.0)))
    cols = replace(TURNED, axis=1, scan_axis=1, origin_px=80.0,
                   joints=((523.0, 3.2), (1301.0, 2.8)))
    series = draw(rows, noise_for(0.15, rows), seed=18) + draw(cols, noise_for(0.15, cols),
                                                                seed=19)
    call = pooled_call(series, 2, 8.0)
    assert _lines(call, 0) == [] and _lines(call, 1) == []
    for scan_axis, planted in ((0, rows.joints), (1, cols.joints)):
        found = _joints(call, scan_axis)
        assert len(found) == len(planted), found
        for joint, (at, size) in zip(found, planted, strict=True):
            assert abs(joint.position_px - at) < 0.5 * 8.0
            assert abs(joint.size_px - size) < 0.4
            assert not joint.square


def test_on_a_square_page_a_whole_dot_deficit_is_a_line_and_any_other_a_joint():
    # the brief, 3.3 as amended: told by form.  Read well enough (36 bands, a twentieth of a dot
    # each) that 0.8 dot is clearly not one; the joint of a whole dot (4 px at 4 px a dot) cuts
    # one cell and is written as a line there, which maps cells to px as the joint does.  Read
    # without lock errors: at this noise the locks' own false joints (the no-false table's
    # finding F1, 2026-11-27) would make the answer the seed's, and this test is about form
    page = Page(n_bands=36, drift_px=0.0, joints=((603.0, 3.2),), lines=((40, 1, 1),),
                lock_dots=0.0)
    cut = 140
    page = replace(page, joints=page.joints + ((float(centres(page, 0)[cut]), 4.0),))
    call = pooled_call(draw(page, noise_for(0.05, page), seed=20), page.k, page.cell_px)
    axis = call.axes[0]
    assert not axis.told
    assert _lines(call) == [(40, 1, 1), (cut, 1, 1)]
    assert all(line.square for line in axis.lines)
    (joint,) = _joints(call, 0)
    assert abs(joint.position_px - 603.0) < 0.5 * 8.0 and abs(joint.size_px - 3.2) < 0.4
    assert joint.square
    assert axis.state[cut] == lines_.STATE_LINE and axis.state[40] == lines_.STATE_LINE


def test_the_first_and_last_cell_index_are_never_a_line():
    page = replace(TURNED, lines=((0, 1, 1), (199, 1, 1)))
    call = pooled_call(draw(page, noise_for(0.1, page), seed=21), page.k, page.cell_px)
    axis = call.axes[0]
    assert axis.lines == ()
    assert axis.state[0] == axis.state[-1] == lines_.STATE_BLIND


def test_a_line_next_to_a_joint_is_called_on_its_own_and_so_is_the_joint():
    page = replace(TURNED, lines=((60, 1, 1),))
    at = float(centres(page, page.n_bands // 2)[61])
    page = replace(page, joints=((at, 3.2),))
    call = pooled_call(draw(page, noise_for(0.15, page), seed=22), page.k, page.cell_px)
    assert _lines(call) == [(60, 1, 1)]
    assert abs(call.axes[0].lines[0].mean_dots - 1.0) < 0.15
    (joint,) = _joints(call, 0)
    assert abs(joint.position_px - at) < 0.5 * 8.0 and abs(joint.size_px - 3.2) < 0.5


@pytest.mark.parametrize("page, seed, called", [
    # every tile's lock drawn within 0.45 dot, on a square page, which puts a tile's edge on one
    # scan position in every band: what holds the locks' pooled mean off a joint is that it is
    # under twice the bands' own scatter (it stands many standard errors out)
    (Page(drift_px=0.0, lines=((40, 1, 1), (150, 1, -1))), 27, [(40, 1, 1), (150, 1, -1)]),
    # four of 24 bands lock their second tile two dots off, the other tiles read clean: a
    # deficit a minority of bands carry, a third of a dot pooled at each of the tile's edges,
    # which the bands' weighted median does not carry.  A long axis, so that the misread tile
    # is under a tenth of its indices and the page stays untold (`DRIFT_PERCENTILE`) and the
    # median alone decides
    (Page(drift_px=0.0, n_cells=800, lock_dots=0.0,
          locks=tuple((band, 1, 2.0) for band in range(4))), 24, []),
    # one cell 0.45 dot narrower in every band of a turned page (the print's own structure):
    # under half a dot, so no line, and held to its index and not to a scan position, so no
    # joint either
    (replace(TURNED, lines=((60, 0.45, 1),)), 30, []),
], ids=["locks-under-half-a-dot", "a-lock-misread-in-four-of-24-bands",
        "under-half-a-dot-held-to-its-index"])
def test_the_locks_errors_and_a_deficit_held_to_its_index_make_no_line_and_no_joint(
        page: Page, seed: int, called: list[tuple[int, int, int]]):
    call = pooled_call(draw(page, noise_for(0.15, page), seed), page.k, page.cell_px)
    assert _lines(call) == called
    assert _joints(call, 0) == []


def _whole_dot_joint() -> tuple[Page, int]:
    return replace(TURNED, joints=((611.0, 4.0),)), 1


def _joint_on_a_lines_cell() -> tuple[Page, int]:
    # at k = 3, where a line and a joint of one dot each on one cell would read as two dots
    page = replace(TURNED, k=3, cell_px=12.0, lines=((60, 1, 1),))
    return replace(page, joints=((float(centres(page, page.n_bands // 2)[60]), 4.0),)), 1


def _read_in_two_planes() -> tuple[Page, int]:
    return replace(TURNED, joints=((611.0, 3.2),)), 2


@pytest.mark.parametrize("stimulus", [_whole_dot_joint, _joint_on_a_lines_cell,
                                      _read_in_two_planes],
                         ids=["a-whole-dot-joint", "a-joint-on-a-lines-cell",
                              "read-in-two-planes"])
def test_a_joint_on_a_turned_page_is_told_by_where_it_stands(
        stimulus: Callable[[], tuple[Page, int]]):
    """A joint of a whole dot (4 px at 4 px a dot) cuts a cell as a dropped line does; on a
    turned page it stands at one scan position and a different cell index in each band, so it
    comes back as a joint told by where it stands, not as a line, and one standing on a line's
    cell leaves the line of its own size; each band is counted once whatever its planes."""
    page, n_planes = stimulus()
    call = pooled_call(_planes(page, 0.15, 25, n_planes), page.k, page.cell_px)
    assert _lines(call) == sorted(page.lines)
    for line in call.axes[0].lines:
        assert abs(line.mean_dots - line.sign * line.dots) < 0.15
    found = _joints(call, 0)
    assert len(found) == len(page.joints), found
    for joint, (at, size) in zip(found, page.joints, strict=True):
        assert abs(joint.position_px - at) < 0.5 * page.cell_px
        assert abs(joint.size_px - size) < 0.5
        assert not joint.square and joint.bands == page.n_bands


def test_two_pages_on_one_scan_axis_are_pooled_together_and_their_bands_counted_apart():
    # two bands of each page, too few alone; read without lock errors, whose mean over four
    # bands is a joint's size where the bands read clean (0.1 dot)
    first = replace(TURNED, n_bands=2, joints=((611.0, 3.2),), lock_dots=0.0)
    second = replace(first, page=1, origin_px=103.0)
    pages = draw(first, noise_for(0.1, first), seed=27), draw(second, noise_for(0.1, second), 28)
    for alone in pages:
        assert _joints(pooled_call(alone, 2, 8.0), 0) == []
    (joint,) = _joints(pooled_call(pages[0] + pages[1], 2, 8.0), 0)
    assert abs(joint.position_px - 611.0) < 4.0 and abs(joint.size_px - 3.2) < 0.5
    assert joint.bands == 4


@pytest.mark.parametrize("spread_cells, told", [(0.8, False), (1.25, True)],
                         ids=["under-a-cell", "over-a-cell"])
def test_an_axis_is_told_where_its_bands_spread_one_index_over_a_cell(spread_cells: float,
                                                                      told: bool):
    # read without lock errors and nearly clean, so that the bands' spread is the page's turn
    page = Page(drift_px=spread_cells * 8.0 / 23, lock_dots=0.0)
    axis = pooled_call(draw(page, noise_for(0.05, page), seed=29), page.k, page.cell_px).axes[0]
    assert abs(axis.drift_cells - spread_cells) < 0.1
    assert axis.told == told
