"""The scoring of measure/sawtooth_confetti on hand-built inputs."""
from __future__ import annotations

import numpy as np

from measure.sawtooth_confetti import score, tables, tilt


def _line(along: float, cross: tuple[float, float] = (0.0, 100.0)) -> np.ndarray:
    return np.array([[cross[0], along], [cross[1], along]], np.float64)


def test_offset_is_the_median_over_the_shared_cross_range_and_none_without_overlap():
    file_line = np.array([[0.0, 10.0], [50.0, 12.0], [100.0, 10.0]])
    assert score.offset_px(file_line, _line(9.0)) == 1.0
    assert score.offset_px(_line(5.0, (0.0, 40.0)), _line(5.0, (60.0, 100.0))) is None


def test_lines_at_their_cell_one_off_missed_false_and_duplicate():
    planted = [_line(100.0), _line(200.0), _line(300.0)]
    found = [_line(100.4), _line(100.6), _line(192.0), _line(250.0)]
    got = score.score_lines(found, planted, cell_px=8.0, tol_px=1.0)
    assert {k: got[k] for k in ("planted", "at_cell", "one_off", "missed", "false",
                                "duplicate")} == dict(planted=3, at_cell=1, one_off=1, missed=1,
                                                      false=1, duplicate=1)
    assert [c["kind"] for c in got["classes"]] == ["at", "at", "one_off", "false"]


def test_a_line_at_a_planted_one_is_not_one_off_a_neighbour():
    planted = [_line(100.0), _line(108.0)]
    got = score.score_lines([_line(108.0)], planted, cell_px=8.0, tol_px=1.0)
    assert (got["at_cell"], got["one_off"], got["missed"]) == (1, 0, 1)


def test_comb_matching_is_one_to_one_nearest_first():
    matched, off = score.match_comb([1000.0, 1003.0, 5000.0], [1001.0, 2000.0], tol_px=8.0)
    assert matched == {0: 0} and off == [1, 2]


def test_coverage_spans_covers_with_the_edge_guard_and_reads():
    def region(index, x0, width, field, joints, measured=True):
        return dict(index=index, origin_yx=[0, x0], extent_px=[500, width],
                    cols=dict(measured=measured, device_pitch_px=8.0, field_px=list(field),
                              joints=[dict(position_px=p) for p in joints]))
    regions = [region(0, 0, 1100, (0.0, 1100.0), [1003.0]),
               region(1, 990, 200, (990.0, 1190.0), []),
               region(2, 900, 300, (900.0, 1200.0), [1000.0], measured=False)]
    got = score.comb_coverage(regions, "cols", [1000.0], tol_px=8.0, edge_cells=2.0)
    assert got == [dict(position_px=1000.0, spanned=[0, 1, 2], covered=[0], read=[0])]


def test_pooled_places_need_two_distinct_regions_chained_within_the_tolerance():
    def region(index, joints, measured=True):
        return dict(index=index, cols=dict(measured=measured,
                                           joints=[dict(position_px=p) for p in joints]))
    regions = [region(0, [100.0, 104.0, 500.0]), region(1, [110.0]), region(2, [503.0], False),
               region(3, [900.0]), region(4, [907.0])]
    assert tables.pooled_clusters(regions, "cols") == [(104.0, 2), (903.5, 2)]


def test_the_switched_off_acceptance_refusal_and_the_chance_of_a_comb_match():
    calls = [dict(fixed=2, n_meas=8, support=0.8), dict(fixed=3, n_meas=8, support=0.8),
             dict(fixed=0, n_meas=0, support=None)]
    assert tables.would_refuse(calls) == calls[:1]
    assert tables.chance_matches(0, 20000.0) == 0.0
    assert abs(tables.chance_matches(1250, 20000.0) - 11 * (1 - np.exp(-1.0))) < 1e-12


def test_the_merge_writes_a_lone_reading_vetoes_one_a_covering_region_does_not_read():
    def region(index, field, joints):
        return dict(index=index, cols=dict(measured=True, device_pitch_px=8.0,
                                           field_px=list(field),
                                           joints=[dict(position_px=p, bands=b)
                                                   for p, b in joints]))
    regions = [region(0, (0.0, 1000.0), [(500.0, 3), (900.0, 2)]),
               region(1, (400.0, 2000.0), [(505.0, 5), (1500.0, 1)]),
               region(2, (800.0, 1200.0), [])]
    got = score.merge_joints(regions, "cols", edge_cells=2.0, dedupe_cells=1.0)
    assert got == [dict(position_px=505.0, readers=[0, 1], seen_by=[0, 1], written=True),
                   dict(position_px=900.0, readers=[0], seen_by=[0, 1, 2], written=False),
                   dict(position_px=1500.0, readers=[1], seen_by=[1], written=True)]


def test_coverage_is_unknown_where_a_measured_record_names_no_field_and_offsets_keep_sign():
    known = [dict(cols=dict(measured=True, field_px=[0.0, 10.0])),
             dict(cols=dict(measured=False, field_px=[None, None]))]
    assert tables.fields_known(known, "cols")
    assert not tables.fields_known(known[:1] + [dict(cols=dict(measured=True,
                                                               field_px=[None, None]))], "cols")
    got = score.score_lines([_line(92.0), _line(208.0)], [_line(100.0), _line(200.0)],
                            cell_px=8.0, tol_px=1.0)
    assert [c["offset_px"] for c in got["classes"]] == [-8.0, 8.0]
    assert "1 a cell before the END" in tables.one_off_note(got)
    assert "1 a cell after it" in tables.one_off_note(got)


def test_the_comb_is_scaled_to_the_declared_dpi_and_matched_within_one_declared_cell():
    comb, tol = tables.comb_of(dict(dpi=2400.0, cell_px=8.0))
    assert comb == tuple(float(c) for c in tables.CANON_COMB_X_PX) and tol == tables.COMB_TOL_PX
    comb, tol = tables.comb_of(dict(dpi=4800.0, cell_px=24.0))
    assert comb[0] == 3124.0 and comb[-1] == 37688.0 and tol == 24.0
    comb, tol = tables.comb_of(dict(dpi=1600.0, cell_px=8.0))
    assert abs(comb[6] - 11930.0 * 2 / 3) < 1e-9 and tol == 8.0
    assert abs(tables.chance_matches(1250, 60000.0, 24.0) - 11 * (1 - np.exp(-1.0))) < 1e-12


def test_a_grating_turned_five_degrees_reads_five_degrees_at_a_24_px_cell():
    cell, turn = 24.0, np.radians(5.0)
    y, x = np.mgrid[0:1800, 0:1800].astype(np.float64)
    image = 128.0 + 100.0 * np.cos(2 * np.pi * (x * np.cos(turn) + y * np.sin(turn)) / cell)
    got = tilt.region_tilt(image, [0, 0], [1800, 1800], cell)
    assert got is not None
    assert abs(got["angle_deg"] - 5.0) < 0.5 and abs(got["period_px"] - cell) < 0.5
    assert tilt.region_tilt(image, [0, 0], [60, 1800], cell) is None


def test_the_tilt_crop_is_sized_in_cells_not_in_px():
    # A 24 px grating blank over the central 600 px: a crop of 64 cells (1536 px) reaches it,
    # a crop of 512 px holds no lattice at all.
    cell, turn = 24.0, np.radians(5.0)
    y, x = np.mgrid[0:1800, 0:1800].astype(np.float64)
    image = 128.0 + 100.0 * np.cos(2 * np.pi * (x * np.cos(turn) + y * np.sin(turn)) / cell)
    image[600:1200, 600:1200] = 128.0
    got = tilt.region_tilt(image, [0, 0], [1800, 1800], cell)
    assert got is not None
    assert abs(got["angle_deg"] - 5.0) < 0.5 and abs(got["period_px"] - cell) < 0.5


def test_the_range_refusals_pitch_is_read_from_its_reason_and_other_refusals_are_not():
    def region(reason, measured=False):
        return dict(cols=dict(measured=measured, reason=reason))
    regions = [region("device pitch 24.083 px outside the detector's range [2.5, 24.0] px"),
               region("device pitch 30.31 px outside the detector's range [2.5, 24.0] px"),
               region("the measured device pitch (15.9 px) departs from the declared cell pitch"),
               region("", measured=True)]
    assert tables.range_refused_pitches(regions, "cols") == [24.083, 30.31]


def test_the_twin_takes_share_a_joint_only_within_one_cell_on_the_stretch_both_cover():
    def run(field, rows, cols):
        axis = dict(measured=True, device_pitch_px=8.0, field_px=list(field))
        return dict(file=dict(declared=dict(dpi=1600.0, cell_px=8.0),
                              joints=dict(rows=[dict(position_px=p) for p in rows],
                                          cols=[dict(position_px=p) for p in cols])),
                    records=dict(captures=[dict(regions=[dict(rows=axis, cols=axis)])]))
    got = tables.twin_lines(run((0.0, 6016.0), [100.0], [1000.0, 5000.0, 9000.0]),
                            run((1984.0, 10016.0), [300.0], [1006.0, 5006.0, 5600.0]))
    assert got[0].startswith("- joints rows (scan y): of the files' 1 and 1, 0 and 0 lie on the "
                             "4000 px both takes cover; at one place in both (within 8 px) 0,")
    assert got[1].startswith("- joints cols (scan x): of the files' 3 and 3, 1 and 2 lie on the "
                             "4000 px both takes cover; at one place in both (within 8 px) 1,")
    assert got[1].endswith("(5000.0 / 5006.0)")
    assert abs(tables.chance_matches(3, 13610.0, 8.0, 2) - 2 * (1 - np.exp(-48.0 / 13610.0))) < 1e-12


def test_covered_stretches_merge_and_intersect():
    def region(field, measured=True):
        return dict(cols=dict(measured=measured, device_pitch_px=10.0, field_px=list(field)))
    spans = score.covered_intervals([region((0.0, 100.0)), region((60.0, 200.0)),
                                     region((500.0, 530.0)), region((0.0, 999.0), False)],
                                    "cols", edge_cells=2.0)
    assert spans == [(20.0, 180.0)]
    assert score.intersect_intervals([(0.0, 10.0), (20.0, 30.0)], [(5.0, 25.0)]) == [
        (5.0, 10.0), (20.0, 25.0)]
    assert score.inside(10.0, [(5.0, 10.0)]) and not score.inside(11.0, [(5.0, 10.0)])


def test_the_decimation_cell_is_its_median_pitch_scaled_and_a_tilt_off_the_cell_is_flagged():
    def run(dpi, cell, pitches):
        regions = [dict(index=i, rows=dict(measured=p is not None, device_pitch_px=p, joints=[]),
                        cols=dict(measured=False, device_pitch_px=None, joints=[]))
                   for i, p in enumerate(pitches)]
        return dict(file=dict(declared=dict(dpi=dpi, cell_px=cell)),
                    records=dict(captures=[dict(regions=regions)]))
    high, low = run(4800.0, 24.0, [23.9, None]), run(1600.0, 8.0, [8.02, 8.03, 8.05])
    got = tables.decimation_line(high, low, "low")
    assert "rows 24.090 px (here measured 23.900); cols none measured in the decimation (here " \
           "none measured)" in got
    assert tables.period_off(dict(period_px=29.3), 24.0)
    assert not tables.period_off(dict(period_px=23.8), 24.0)
    line = tables.measured_axes_line(high, {"0": dict(angle_deg=3.6, period_px=29.3)})
    assert line.endswith("r0 rows 23.900 px (0.996) 0 joints, tilt 3.6 deg period 1.22!")
