"""The step detector (`holo.sawtooth.detect`, STEP-TERMS-PLAN.md section 10 row F5) on synthetic
rasters.

The generator (the receiver's `_h3_step_raster`, through `_detect_rasters`) renders random cell
bits on a device raster (k dots of 4 px a cell, k = 2 and 3, 120 to 300 cells a side) with
planted dot lines dropped or repeated (D),
turned by a few mrad, and then deletes or repeats whole px rows and columns at fixed scan positions
(S, lossy and doubling, on both scan axes), with a Gaussian blur and seeded noise.  The truth is
the planted schedule.  What the synthetic raster does not carry and the real scan has: a scanner's
real MTF and dot gain, the printer's dot placement jitter, the carriage curve, paper texture, a bow
of the lattice; so the position errors here (a few hundredths of a px) are far under the real
scan's (README of measure/e049_blind_steps, T2: per-line MADs of 0.09 to 0.30 px at 2400 dpi), and
the bounds below are the README's, not the fixtures' own.

Positions are in the detector's coordinates, px i spanning [i, i + 1) (`_signal.project` puts px
i's centre at i + 0.5): a boundary between px E - 1 and E reads E.

The signs (F5's second half): the content reader (`_sign`) reads every planted line's and joint's
sign at both k, both signs and on both axes, with its confidence (the share of a step's segments
that read the same); the net reader stays unknown at k = 2 and decides no line at any k; the
content decides wherever it reads, the widths only where it does not (k >= 3), and no reading is
zeroed because two readers disagree: a two-dot loss at k = 3 is the content's loss
(SAWTOOTH-SPLIT-2026-11-26 section 6); a clean raster reads no sign at any phase, a line measured a
cell off is refused, and the copy test never claims a doubling on a clean raster; where the
content copies itself to the last bit beside a joint (an untilted raster with no blur), the joint
is read by the cell test.

PIN LEDGER -- the sign rule's re-pins.  2026-11-26 (SAWTOOTH-SPLIT step 2b, the brief's section
6): `line_sign` takes no net sign.  Re-pinned: the readers' table of `test_the_line_sign_order_of_
the_readers` (at k = 3 a one-dot loss the content reads was 'net and widths, content agrees' and is
'content'; one the content did not read was 'net and widths' and is 'widths'; a content gain
against the net and widths' loss was 0, a conflict, and is -1, 'content'; a two-dot loss, residue
2, was 0, 'conflict: widths -1, content +1' (and with the net, 'conflict: net +1, widths -1,
content +1') and is +1, 'content', 2 dots); k3_loss's one-dot rows were 'net and widths, content
agrees' and are 'content'; k3_loss's two-dot columns were sign 0, 'conflict: ... widths -1,
content +1' and are +1, 'content', 2 dots; k3_gain's lines were 'net and widths, content agrees'
and are 'content'.  The k = 2 readings were 'content' and are.

The schedule gate (`_axis.suspect_axis`, `measure.measure_regions`) on the same rasters: a
schedule on every axis that carries lines and none on a clean axis or one with joints alone; a
gated region read as the ungated detector reads it where the verdict is a schedule, and its joints
the ungated detector's where it is none (`quarter_joints`); pass 2 on a clean raster reading no
joint, and a forced schedule there refused by the strong-track barrier.  Pass
1's records and the analyses come from the cached builds (`_detect_rasters.records`), so no test
runs the detector a second time to read them.

The tests sit in classes, one per cached raster of `_detect_rasters` with the tests that read it,
and one of units that read no cached raster: `--dist loadscope` runs a class as one chain, and a
raster's `lru_cache` is per process, so a raster's readers share its class.

The thinned cell's middle as a joint's position (`_axis.analyse_axis`, a joint straight in the
scan frame by its END slope) runs on both joints of `dot_joints`, but there its splits read
within 0.26 and 0.54 px of the planted edge against the middles' 0.15 and 0.60 (2026-11-24): no
bar on this raster tells the two apart, so that position is held by the slow lane's tilted colour
fixture (`test_detect_fixtures`).  A line with a joint on its END (KIND_LINE_JOINT) was
produced by no synthetic raster tried (a 2 to 4 px joint at a line's END, untilted to 12 mrad,
2026-11-24: the step reads as a scan-frame candidate); its record is held as a unit of
`_profile._line`.
"""
from __future__ import annotations

import ast
import copy
import dataclasses
import inspect
import json
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest
from scipy.ndimage import gaussian_filter

from holo.receiver import data
from holo.sawtooth import detect as st
from holo.sawtooth import measure
from holo.sawtooth.detect import _axis, _band, _params, _profile, _sign, _signal, _tracks
from holo.sawtooth.tests import _detect_rasters as raster
from holo.sawtooth.tests._detect_rasters import DOT_PX, THETA

#: README of measure/e049_blind_steps, T2 ("found at place": within a quarter cell of the axis
#: constant) and the per-line medians' MAD about it, at most 0.30 px over the 2400 dpi scans.
AT_PLACE_CELLS = 0.25
LINE_MAD_PX = 0.30
#: A joint at place: within half a cell of its scan position (compare.py's joints' rule); its
#: loss within the README's per-joint step spread (loss_sd_px about 0.6 px on page 7).
JOINT_PLACE_CELLS = 0.5
JOINT_SIZE_PX = 0.6
#: The share of a step's segments that read its sign, at least: every synthetic step reads it in
#: five of its six segments or more (the reader's own record, 2026-11-21: 0.83 to 1.00).
SIGN_SHARE = 0.75


def _gate_follows_the_lines(name, truth):
    """Pass 1's verdict on each axis of a cached raster: a schedule where lines are planted, none
    where none are."""
    pass1, _ = raster.records(name)
    for axis in st.AXES:
        want = st.VERDICT_SCHEDULE if truth['lines'][axis] else st.VERDICT_NONE
        assert pass1[axis]['verdict'] == want, (name, axis, pass1[axis]['reason'])


def _region(planes, origin_yx=(0, 0)):
    """One survey region over the whole of `planes`, at `origin_yx`."""
    return data.Region('c', 0, tuple(origin_yx), 8, np.zeros((1, 1), bool),
                       tuple(planes[0].shape), 1.0, 1.0)


def _pass_1_of(monkeypatch, name, verdict=None):
    """`_profile.suspect_axis` answering with the cached raster's own pass-1 records (the same
    call on the same planes, read at the build), its verdict replaced where `verdict` is given.
    The call it answers must be that call: the raster's k and its planes' shape (2026-11-24, the
    whole-lane review: a pass 1 at the wrong k passed every gated test that patches with this)."""
    pass1, _ = raster.records(name)
    if name == 'quarter_joints':
        want_k, want_shape = 2, tuple(raster.quarter_joints()[0][0].shape)
    else:
        want_k = raster.fixture_spec(name)['k']
        want_shape = tuple(raster.fixture(name)[0][0].shape)

    def recorded(planes, axis, k, *args, **kwargs):
        assert k == want_k, (name, axis, k, want_k)
        assert tuple(planes[0].shape) == want_shape, (name, axis, planes[0].shape, want_shape)
        rec = copy.deepcopy(pass1[axis])
        return dict(rec, verdict=verdict) if verdict and rec['measured'] else rec
    monkeypatch.setattr(_profile, 'suspect_axis', recorded)


def _pass_2_calls(monkeypatch):
    """Every pass-2 call of `run_bands` (the ones at a global pitch), its axis recorded."""
    calls, real = [], _axis.run_bands

    def counted(planes, axis, bands, k, p_global=None, *args, **kwargs):
        if p_global is not None:
            calls.append(axis)
        return real(planes, axis, bands, k, p_global, *args, **kwargs)
    monkeypatch.setattr(_axis, 'run_bands', counted)
    return calls


# ------------------------------------------------------------- the laws several rasters share
class _LinesAtPlace:
    """Every planted D line, and no other, at place, of its sign, on the raster `NAME`."""

    NAME = ''

    def test_the_planted_lines_are_found_at_place_and_no_other(self):
        name = self.NAME
        planes, truth, prof = raster.fixture(name)
        assert prof.measured, prof.reason
        # one plane: the grey channel is the plane itself (`_band.combine_channels`)
        if len(planes) == 1:
            assert prof.n_planes == 1 and prof.params['channel'] == 'grey'
        for axis in st.AXES:
            A = prof.axis(axis)
            planted = [t for t, _, _ in truth['lines'][axis]]
            # every line's sign is read (the content, at both k), so a repeated line is written at
            # its fattened cell's end, the truth's END
            read = 'gain' if 'gain' in name else 'loss'
            assert {ln.stats['end_reading'] for ln in A.lines} <= {read}
            errs = raster.line_errors(prof, truth, axis)
            assert sorted(t for t, _ in errs) == planted, (axis, errs)
            p = A.device_pitch_segments_px
            off = [e for _, e in errs]
            assert all(abs(e) <= AT_PLACE_CELLS * p for e in off), (axis, errs)
            if off:
                mad = 1.4826 * np.median(np.abs(np.array(off) - np.median(off)))
                assert mad <= LINE_MAD_PX, (axis, mad)
            assert all(ln.kind == st.KIND_LINE for ln in A.lines), axis

    def test_the_gate_reads_a_schedule_where_lines_are_planted(self):
        _, truth, _ = raster.fixture(self.NAME)
        _gate_follows_the_lines(self.NAME, truth)


class _K2Readers:
    """At k = 2: the net reader's refusal, the content's signs and the planted joints."""

    NAME = ''

    def test_k2_the_net_reader_cannot_tell_and_the_content_reads_every_line(self):
        name = self.NAME
        _, truth, prof = raster.fixture(name)
        sign = st.SIGN_GAIN if 'gain' in name else st.SIGN_LOSS
        for A in (prof.rows, prof.cols):
            assert A.net_sign == st.SIGN_UNKNOWN, (A.axis, A.net_reason)
            assert 'half a cell' in A.net_reason
            # the plain spectrum's stronger line is the lower frequency for losses and gains alike:
            # read naively it would say "gain" on both fixtures (and on page 7 of e049)
            assert A.net_offset > 0, (A.axis, A.net_offset)
            assert len(A.lines) == len(truth['lines'][A.axis])
            assert {(ln.residue, ln.dots, ln.sign, ln.sign_reader) for ln in A.lines} == {
                (1, 1, sign, 'content')}
            for ln in A.lines:
                c = ln.stats['sign_content']
                assert c['test'] == 'cells' and c['sign'] == sign and c['reader'] == 'content'
                assert ln.stats['sign_confidence'] == c['confidence'] >= SIGN_SHARE, (A.axis, c)
                assert c['end_cells'] == (1 if sign == st.SIGN_GAIN else 0)
                # a thinned cell (one dot) has a content boundary at both its edges, a fattened one
                # (three dots) none at its END
                no_end = c['no_boundary_at_end'] >= _params.SIGN_NO_BOUNDARY_MIN
                assert no_end == (sign == st.SIGN_GAIN)
                assert c['no_boundary_at_start'] <= _params.SIGN_BOUNDARY_MAX

    def test_the_planted_joints_are_found_on_both_axes_lossy_and_doubling(self):
        name = self.NAME
        _, truth, prof = raster.fixture(name)
        for axis in st.AXES:
            A = prof.axis(axis)
            p = A.device_pitch_segments_px
            planted = sorted(truth['joints'][axis])
            found = sorted((j.position_px, j) for j in A.joints)
            assert len(found) == len(planted), (
                axis, [(round(x, 1), j.size_px) for x, j in found], planted)
            for (X, l), (x, j) in zip(planted, found):
                assert abs(x - X) <= JOINT_PLACE_CELLS * p, (axis, x, X)
                assert j.kind == st.KIND_JOINT and j.axis == axis
                # the copy test: a doubled band is copied beside itself, a lost one not
                c = j.stats['sign_content']
                assert (j.sign, j.sign_reader, c['test']) == (
                    1 if l > 0 else -1, 'content', 'copy'), (axis, c)
                assert j.stats['sign_confidence'] == c['confidence'] >= SIGN_SHARE, (axis, c)
                if l < 0:
                    assert c['copy_nmsd'] < _params.JOINT_Q_DOUBLE * c['accidental_nmsd'], c
                else:
                    assert c['copy_nmsd'] > _params.JOINT_Q_LOSS * c['accidental_nmsd'], c
                # the step modulo a cell read as a loss; its doubling reading one cell lower
                assert abs(j.size_px - (l % p)) <= JOINT_SIZE_PX, (axis, j.size_px, l)
                assert abs(j.size_if_doubled_px - (j.size_px - A.device_pitch_px)) < 1e-12
                if l < 0:
                    assert abs(j.size_if_doubled_px - l) <= JOINT_SIZE_PX, (
                        axis, j.size_if_doubled_px, l)
            assert not any(ln.kind == st.KIND_LINE_JOINT for ln in A.lines)


class _CellOff:
    """A line read a cell off its END is refused."""

    NAME = ''

    def test_a_line_measured_a_cell_off_is_refused(self):
        """the same line read a cell before or after its loss-reading END: a content boundary sits
        where no explanation puts one, and the reader says the changed cell is not where it is
        measured.  A repeated line read a cell after it is the one exception, and rightly read: its
        fattened cell then ends at the END given (gain 1, end_cells 0), the same cell as gain 0 a
        cell earlier."""
        name = self.NAME
        planes, _, prof = raster.fixture(name)
        for axis in st.AXES:
            for ln in prof.axis(axis).lines[:4]:
                gain = ln.stats['end_reading'] == 'gain'
                E = ln.polyline[:, 1] - (ln.pitch_px if gain else 0.0)
                for off in (-1, 1):
                    r = _sign.read_line(planes, axis, ln.polyline[:, 0], E + off * ln.pitch_px,
                                        ln.residue, prof.k, ln.pitch_px)
                    if gain and off == 1:
                        assert (r.sign, r.end_cells) == (st.SIGN_GAIN, 0), (axis, r.reason)
                        continue
                    assert r.sign == st.SIGN_UNKNOWN, (axis, off, r.reason)
                    assert 'not where it is measured' in r.reason, r.reason


# ------------------------------------------------------------------------- the cached rasters
class TestK2Loss(_LinesAtPlace, _K2Readers, _CellOff):
    """The k = 2 loss raster, three planes, lines on both axes and joints of both kinds."""

    NAME = 'k2_loss'

    def test_the_version_2_list_round_trips(self):
        _, _, prof = raster.fixture('k2_loss')
        L = st.to_v2_lines(prof, scan='synthetic', scan_sha256=None, runtime_s=1.0)
        text = json.dumps(L, indent=1)
        back = st.from_v2_lines(json.loads(text))
        again = st.to_v2_lines(back, scan='synthetic', scan_sha256=None, runtime_s=1.0)
        assert json.dumps(again, indent=1) == text
        for axis in st.AXES:
            a, b = prof.axis(axis), back.axis(axis)
            assert len(a.lines) == len(b.lines) and len(a.joints) == len(b.joints)
            for x, y in zip(a.lines, b.lines):
                assert np.array_equal(x.polyline, y.polyline)
                assert np.array_equal(x.polyline_raw, y.polyline_raw)
                assert (x.residue, x.dots, x.sign, x.sign_reader, x.kind, x.step_px) == \
                       (y.residue, y.dots, y.sign, y.sign_reader, y.kind, y.step_px)
                assert x.sign_reader == 'content'
                assert y.stats['sign_content'] == x.stats['sign_content']
                assert y.stats['sign_confidence'] == x.stats['sign_confidence']
            for x, y in zip(a.joints, b.joints):
                assert (x.axis, x.position_px, x.size_px, x.sign, x.size_if_doubled_px,
                        x.origin) == (y.axis, y.position_px, y.size_px, y.sign,
                                      y.size_if_doubled_px, y.origin)
                assert (x.sign_reader, x.stats['sign_content']) == (
                    y.sign_reader, y.stats['sign_content'])
                assert np.array_equal(x.polyline, y.polyline)
            assert (a.net_sign, a.net_reason, a.device_pitch_px, a.notes) == (
                b.net_sign, b.net_reason, b.device_pitch_px, b.notes)
        # what compare.py reads: printer lines with cls and points, the scan columns' joints by
        # x_px
        assert L['joints']['axis'] == 'cols' and L['joints_rows']['axis'] == 'rows'
        listed = [l for ax in st.AXES for l in L[ax]['lines']]
        assert all(l['cls'] == 'drop' and len(l['points']) for l in listed)
        assert all('x_px' in j for j in L['joints']['lines'])
        # the new reader's name and its reading ride the list
        assert {l['sign_reader'] for l in listed} == {'content'}
        assert all(l['sign_content']['reader'] == 'content' for l in listed)
        assert 'content' in L['steps_profile']['sign_readers']

    def test_a_turn_the_straight_projection_holds_is_read_straight(self):
        """The generator's own turn, 12 mrad on 8 px cells, drifts 0.38 cell across a pass-1 band:
        under PASS1_SHEAR_MIN_DRIFT_CELLS, so pass 1 is the straight one (no note, no sheared
        band)."""
        _, _, prof = raster.fixture('k2_loss')
        for axis in st.AXES:
            assert not any('sheared' in n for n in prof.axis(axis).notes)
        assert 256 * THETA / (2 * DOT_PX) < _params.PASS1_SHEAR_MIN_DRIFT_CELLS


class TestK2Gain(_LinesAtPlace, _K2Readers):
    """The k = 2 gain raster, one plane, lines on both axes and joints of both kinds."""

    NAME = 'k2_gain'

    def test_a_region_origin_moves_every_position_into_native_px(self):
        """`axis_profile` on the build's own analyses, at the origin and at none."""
        planes, _, prof0 = raster.fixture('k2_gain')
        _, analysed = raster.records('k2_gain')
        oy, ox = 1000, 300
        for axis, (along, cross) in (('rows', (oy, ox)), ('cols', (ox, oy))):
            W_along = planes[0].shape[0 if axis == 'rows' else 1]
            a0 = prof0.axis(axis)
            a = _profile.axis_profile(copy.deepcopy(analysed[axis]), axis, 2, W_along, (oy, ox),
                                      planes)
            assert a.field_px == (a0.field_px[0] + along, a0.field_px[1] + along)
            assert len(a.lines) == len(a0.lines) and len(a.joints) == len(a0.joints) > 0
            for x, y in zip(a0.lines, a.lines):
                assert np.allclose(y.polyline, x.polyline + [cross, along], rtol=0, atol=1e-9)
                assert abs(y.stats['u_px'] - x.stats['u_px'] - along) < 1e-9
                # the content is read in the arrays' own px, before the origin: the same reading
                assert (y.sign, y.sign_reader, y.stats['sign_content']) == (
                    x.sign, x.sign_reader, x.stats['sign_content'])
            for x, y in zip(a0.joints, a.joints):
                assert abs(y.position_px - x.position_px - along) < 1e-9 and y.size_px == x.size_px
                assert np.allclose(y.polyline, x.polyline + [cross, along], rtol=0, atol=1e-9)

    def test_analyse_axis_handed_its_pass_1_reads_what_it_reads_alone(self):
        """One implementation: analyse_axis runs suspect_axis as its pass 1, and handed that record
        it reads the same, every value of its result, on a raster with lines and joints on both
        axes (the build's own analysis is the one alone)."""
        planes, _, _ = raster.fixture('k2_gain')
        pass1, analysed = raster.records('k2_gain')
        for axis in st.AXES:
            alone = analysed[axis]
            handed = _axis.analyse_axis(planes, axis, 2, pass1=copy.deepcopy(pass1[axis]))
            assert alone['measured'] and alone['drops'] and alone['joints']
            assert raster.same(alone, handed), axis

    def test_a_gated_region_reads_as_the_ungated_detector_where_its_verdict_is_a_schedule(
            self, monkeypatch):
        """`measure.measure_regions` on one region at a native corner: both axes a schedule, pass
        2 on both, and each axis's profile every value of the ungated analysis's at that corner
        (pass 1 from the build's records)."""
        planes, _, _ = raster.fixture('k2_gain')
        _, analysed = raster.records('k2_gain')
        origin = (40, 24)
        native = tuple(np.pad(plane, ((origin[0], 0), (origin[1], 0)), constant_values=240)
                       for plane in planes)
        _pass_1_of(monkeypatch, 'k2_gain')
        calls = _pass_2_calls(monkeypatch)
        ((index, gated),) = measure.measure_regions(native, (_region(planes, origin),), 2)
        assert index == 0 and sorted(set(calls)) == ['cols', 'rows']
        for axis in st.AXES:
            assert gated.suspicion[axis]['verdict'] == st.VERDICT_SCHEDULE
            W_along = planes[0].shape[0 if axis == 'rows' else 1]
            ungated = _profile.axis_profile(copy.deepcopy(analysed[axis]), axis, 2, W_along,
                                            origin, planes)
            assert raster.same(dataclasses.asdict(gated.axis(axis)),
                               dataclasses.asdict(ungated)), axis


class TestK3Loss(_LinesAtPlace):
    """The k = 3 loss raster, one plane: one-dot losses on the rows, and on the columns every third
    line two dots."""

    NAME = 'k3_loss'

    def test_k3_dropped_lines_carry_one_dot_and_the_loss_sign(self):
        _, _, prof = raster.fixture('k3_loss')
        A = prof.rows
        assert A.net_sign == st.SIGN_LOSS, A.net_reason
        assert {(ln.residue, ln.dots, ln.sign) for ln in A.lines} == {(1, 1, st.SIGN_LOSS)}
        assert {ln.sign_reader for ln in A.lines} == {'content'}
        assert all(ln.stats['sign_confidence'] >= SIGN_SHARE for ln in A.lines)
        assert A.mirror_ratio < 0.5 and A.net_offset < 0

    def test_k3_a_two_dot_loss_is_the_content_s_loss(self):
        """A line that drops two of three dots steps the lattice as a one-dot gain does: the widths
        read a gain, the content a thinned cell of one dot, a loss, and the content decides: the
        line is a loss of two dots, never zeroed for the disagreement (the rendered
        steps-k-irr-d2's case, per commit)."""
        _, truth, prof = raster.fixture('k3_loss')
        dots = {t: d for t, _, d in truth['lines']['cols']}
        found = dict(zip((t for t, _ in raster.line_errors(prof, truth, 'cols')),
                         prof.cols.lines))
        assert sorted(found) == sorted(dots) and 2 in dots.values()
        for t, ln in found.items():
            c = ln.stats['sign_content']
            assert c['sign'] == st.SIGN_LOSS and ln.residue == dots[t], (t, c['reason'])
            assert (ln.sign, ln.dots, ln.sign_reader) == (st.SIGN_LOSS, dots[t], 'content')
            assert _profile.widths_sign(ln.residue, 3) == (
                st.SIGN_GAIN if dots[t] == 2 else st.SIGN_LOSS), "the widths' own reading"


class TestK3Gain(_LinesAtPlace, _CellOff):
    """The k = 3 gain raster, one plane, lines on both axes."""

    NAME = 'k3_gain'

    def test_k3_repeated_lines_carry_one_dot_and_the_gain_sign(self):
        _, _, prof = raster.fixture('k3_gain')
        for A in (prof.rows, prof.cols):
            assert A.net_sign == st.SIGN_GAIN, (A.axis, A.net_reason)
            # measured modulo a cell as a loss of k - d = 2 dots, read as a repeated dot
            assert {(ln.residue, ln.dots, ln.sign) for ln in A.lines} == {
                (2, 1, st.SIGN_GAIN)}, A.axis
            assert {ln.stats['end_reading'] for ln in A.lines} == {'gain'}
            assert {ln.sign_reader for ln in A.lines} == {'content'}
            # the content read the fattened cell ending a cell after the loss reading's END
            assert {ln.stats['sign_content']['end_cells'] for ln in A.lines} == {1}
            assert A.net_offset > 0


class TestClean:
    """The clean raster, one plane, turned and noisy: the nulls, and the gate on them."""

    def test_a_clean_raster_reads_no_sign_at_any_phase(self):
        """the cell test at a line drawn anywhere on a clean raster (along its turn, at k = 2 and
        any phase of the lattice) reads nothing: no step lies there, so no phase aligns the lattice
        on both sides of a thinned cell; the copy test never claims a doubling there."""
        planes, _, _ = raster.fixture('clean')
        p = 2 * DOT_PX
        rng = np.random.default_rng(20261121)
        tilt = {'rows': np.tan(THETA), 'cols': -np.tan(THETA)}
        cross = np.array([60.0, 530.0, 1000.0])
        for axis in st.AXES:
            for E in rng.uniform(150.0, 900.0, 6):
                ends = E + tilt[axis] * (cross - cross[0])
                r = _sign.read_line(planes, axis, cross, ends, 1, 2, p)
                assert r.sign == st.SIGN_UNKNOWN and r.confidence == 0.0, (axis, E, r.reason)
                assert r.stats['segments'] >= _params.SIGN_MIN_SEGMENTS, r.reason
                j = _sign.copy_test(planes, axis, float(E), cross,
                                    float(rng.uniform(1.0, p - 1.0)), p)
                assert j.sign != st.SIGN_GAIN, (axis, E, j.reason)

    def test_a_clean_raster_has_no_line_and_no_joint(self):
        _, truth, prof = raster.fixture('clean')
        assert prof.measured
        for A in (prof.rows, prof.cols):
            assert A.lines == () and A.joints == (), A.axis
            assert A.net_sign == st.SIGN_UNKNOWN, A.net_reason
            assert A.net_reason.startswith('no net shift'), A.net_reason
            assert abs(A.device_pitch_px / (2 * DOT_PX) - 1) < 1e-3
        _gate_follows_the_lines('clean', truth)

    def test_the_gate_writes_no_line_on_a_clean_region_and_pass_2_reads_no_joint(
            self, monkeypatch):
        """No schedule on either axis: pass 2 runs on both for their joints (2026-11-27, the
        owner: joints are read whether or not the print drops lines; until then pass 2 never ran
        here), and both axes are written measured with no line and, the raster holding none, no
        joint, the verdict in their notes."""
        planes, _, _ = raster.fixture('clean')
        _pass_1_of(monkeypatch, 'clean')
        calls = _pass_2_calls(monkeypatch)
        ((_, gated),) = measure.measure_regions(planes, (_region(planes),), 2)
        assert sorted(set(calls)) == ['cols', 'rows'] and gated.measured
        for axis in st.AXES:
            A = gated.axis(axis)
            assert gated.suspicion[axis]['verdict'] == st.VERDICT_NONE
            assert gated.suspicion[axis]['strong_dropped_tracks'] == 0
            assert A.measured and A.lines == () and A.joints == ()
            assert A.notes[-1].startswith(f"{axis}: {gated.suspicion[axis]['reason']}"), A.notes

    def test_a_forced_suspicion_with_few_strong_tracks_is_unconfirmed(self, monkeypatch):
        """The second barrier: the clean raster with its verdicts forced to a schedule runs pass 2
        on both axes, finds under SCHEDULE_MIN_STRONG_TRACKS strong dropped tracks, and writes no
        line, verdict 'unconfirmed' (its joints it keeps: the clean raster holds none)."""
        planes, _, _ = raster.fixture('clean')
        _pass_1_of(monkeypatch, 'clean', verdict=st.VERDICT_SCHEDULE)
        calls = _pass_2_calls(monkeypatch)
        ((_, gated),) = measure.measure_regions(planes, (_region(planes),), 2)
        assert sorted(set(calls)) == ['cols', 'rows'], 'pass 2 ran on both axes'
        for axis in st.AXES:
            rec, A = gated.suspicion[axis], gated.axis(axis)
            assert rec['verdict'] == st.VERDICT_UNCONFIRMED
            assert rec['strong_dropped_tracks'] < _params.SCHEDULE_MIN_STRONG_TRACKS
            assert A.measured and A.lines == () and A.joints == ()


class TestJointsOnly:
    """Joints and no line (`_detect_rasters.joints_only`, `quarter_joints`): S alone carries no
    schedule, and the measurement keeps the joints pass 2 reads there."""

    def test_s_alone_reads_no_schedule_under_the_departure(self):
        """A half-cell joint on each axis at k = 2, the fold's branch (the S-only fixtures'
        case, per commit): no schedule on either axis, the shift under SCHEDULE_MIN_DEPARTURE."""
        _, _, verdicts = raster.joints_only()
        assert set(verdicts) == set(st.AXES)
        for axis, rec in verdicts.items():
            assert rec['measured'] and rec['folded'], (axis, rec['reason'])
            assert rec['verdict'] == st.VERDICT_NONE, (axis, rec['reason'])
            assert rec['shift_median'] < _params.SCHEDULE_MIN_DEPARTURE

    def test_an_axis_with_no_dropped_line_keeps_the_joints_pass_2_reads(self, monkeypatch):
        """2026-11-27 (the owner: the scanner's joints are read whether or not the print drops
        lines; SAWTOOTH-TRUTH-2026-11-27 section 3.5): on `quarter_joints`, no line and no
        schedule on either axis, the measurement writes no line and each axis's joints exactly
        the ungated detector's, every value (test_gate's excerpt law, held here on a raster with
        no schedule and no printed line; pass 1 from the ungated build's records): the planted
        joint at place, of its sign, its size the planted one.  Until then pass 2 never ran on
        an axis with no schedule, and the region held no joint."""
        planes, truth = raster.quarter_joints()
        ungated = raster.quarter_joints_profile()
        _pass_1_of(monkeypatch, 'quarter_joints')
        ((_, gated),) = measure.measure_regions(planes, (_region(planes),), 2)
        for axis in st.AXES:
            A = gated.axis(axis)
            assert raster.same([dataclasses.asdict(j) for j in A.joints],
                               [dataclasses.asdict(j) for j in ungated.axis(axis).joints]), axis
            assert gated.suspicion[axis]['verdict'] == st.VERDICT_NONE, axis
            assert A.measured and A.lines == ()
            ((X, l),) = truth['joints'][axis]
            (j,) = A.joints
            assert abs(j.position_px - X) <= JOINT_PLACE_CELLS * A.device_pitch_px, (axis, j)
            assert j.sign == (1 if l > 0 else -1), (axis, j.sign, j.stats['sign_content'])
            size = j.size_px if l > 0 else j.size_if_doubled_px
            assert abs(size - l) <= JOINT_SIZE_PX, (axis, size, l)

    def test_a_joint_whose_step_scatters_from_band_to_band_is_written(self, monkeypatch):
        """A joint every band reads at one place but whose step scatters from band to band by
        more than the axis's step tolerance is a joint (test_gate's PIN LEDGER, 2026-11-27: on
        page 7 a real joint's step scatters by about 0.6 px about 3.3 px against a tolerance of
        0.50 px, and a bound on that scatter refused two of its column joints; no simulated page
        scatters so).  Each band's step reading (`_axis.measure_at`) on `quarter_joints` is moved
        by 1.2 times the tolerance, the page's ratio, up in one band and down in the next (no
        strong track there, so the tolerance is its ceiling p / (2.5 k) = 1.6 px): each axis still
        writes its planted joint at place, of its size, every band's step off the median by more
        than the tolerance."""
        planes, truth = raster.quarter_joints()
        k, p = 2, 8.0
        tol_px = p / (_params.STEP_TOL_MAX_DOTS_DIVISOR * k)
        scatter_px = 1.2 * tol_px
        measure_at = _axis.measure_at

        def scattered(r, x_e, others, pitch, k_dots):
            rec = measure_at(r, x_e, others, pitch, k_dots)
            if rec is not None and rec['J'] is not None:
                up = int(round(r['centre'] / (_params.STEP_CELLS * pitch))) % 2 == 0
                rec['J'] += scatter_px if up else -scatter_px
            return rec

        monkeypatch.setattr(_axis, 'measure_at', scattered)
        for axis in st.AXES:
            R = _axis.analyse_axis(planes, axis, k)
            assert R['tolJ'] == pytest.approx(tol_px, abs=1e-3), (axis, R['tolJ'])
            ((X, l),) = truth['joints'][axis]
            (j,) = [m for m in R['joints'] if abs(m['pos_med'] - X) <= JOINT_PLACE_CELLS * p]
            assert j['origin'] == 'scan frame', (axis, j['origin'])
            assert np.all(np.abs(np.asarray(j['J']) - j['J_med']) > R['tolJ']), (axis, j['J'])
            size = abs(l) if l > 0 else p - abs(l)
            assert abs(j['J_med'] - size) <= JOINT_SIZE_PX, (axis, j['J_med'], l)

    def test_the_bands_on_threads_are_the_bands_one_after_the_other(self):
        """`_band.run_bands` with 3 workers returns what it returns with 1, record for record in
        the bands' order, every field by value (arrays included): pass 1's bands with and
        without the shear and pass 2's at the device pitch, on both axes of `quarter_joints`."""
        planes, _truth = raster.quarter_joints()
        size = _params.PASS1_BAND_PX
        for axis in st.AXES:
            across = planes[0].shape[0 if axis == 'cols' else 1]
            pass_1 = [(int(s), int(s) + size)
                      for s in np.linspace(0, across - size, _params.PASS1_BANDS)][:3]
            pass_2 = _band.band_extent(across, 8.0)
            for bands, p_global, shear in ((pass_1, None, False), (pass_1, None, True),
                                           (pass_2, 8.0, False)):
                one = _band.run_bands(planes, axis, bands, 2, p_global, shear=shear)
                three = _band.run_bands(planes, axis, bands, 2, p_global, shear=shear,
                                        workers=3)
                assert [r['band'] for r in three] == [list(band) for band in bands]
                assert raster.same(one, three), (axis, p_global, shear)


class TestUnblurred:
    """An untilted raster with no blur and no noise (`_detect_rasters.unblurred`)."""

    def test_a_joint_whose_copy_is_exact_beside_it_is_read_by_the_cell_test(self):
        """Where the content copies itself to the last bit at the doubling band's lag beside the
        joint as well (the exact-copy floor), the copy says nothing and the joint is read by the
        cell test at its ENDs: the loss and the doubling each read their own sign.  The column
        lines, taken for joints on an untilted lattice, are dropped lines: every one reads a
        loss."""
        _, truth, A = raster.unblurred()
        planted = truth['joints']['cols']
        for X, l in planted:
            (j,) = [j for j in A.joints if abs(j.position_px - X) <= JOINT_PLACE_CELLS * 8]
            c = j.stats['sign_content']
            assert c['test'] == 'cells', c['reason']
            assert j.sign == (st.SIGN_LOSS if l > 0 else st.SIGN_GAIN), c['reason']
            assert c['copy']['ambiguous'] and c['copy']['accidental_nmsd'] == 0.0, c['copy']
        others = [j for j in A.joints
                  if min(abs(j.position_px - X) for X, _ in planted) > JOINT_PLACE_CELLS * 8]
        assert others and all(j.sign == st.SIGN_LOSS for j in others)


class TestSteep:
    """A 4 px cell turned 15 mrad (`_detect_rasters.steep`)."""

    def test_a_4_px_cell_turned_15_mrad_is_read_through_the_sheared_pass_1(self):
        truth, prof = raster.steep()
        assert prof.measured, prof.reason
        cell = truth['k'] * truth['dot_px']
        for axis in st.AXES:
            A = prof.axis(axis)
            assert any('pass 1 sheared' in n for n in A.notes), A.notes
            found = raster.line_errors(prof, truth, axis)
            assert sorted(t for t, _ in found) == [t for t, _, _ in truth['lines'][axis]]
            assert max(abs(e) for _, e in found) <= AT_PLACE_CELLS * cell
            assert A.joints == ()
            assert all(ln.sign == st.SIGN_LOSS for ln in A.lines)
        _gate_follows_the_lines('steep', truth)


class TestDotJoints:
    """One-dot joints among strong lines, 4.5 mrad (`_detect_rasters.dot_joints`)."""

    def test_a_one_dot_joint_among_strong_lines_on_a_tilted_lattice_is_a_joint(self):
        truth, prof = raster.dot_joints()
        A = prof.cols
        assert A.measured and A.strong_tracks >= _params.STRONG_FOR_FIELD
        found = raster.line_errors(prof, truth, 'cols')
        assert sorted(t for t, _ in found) == [t for t, _, _ in truth['lines']['cols']]
        assert max(abs(e) for _, e in found) <= AT_PLACE_CELLS * 6
        planted = sorted(X for X, _ in truth['joints']['cols'])
        assert len(A.joints) == len(planted)
        for j, X in zip(sorted(A.joints, key=lambda j: j.position_px), planted):
            assert abs(j.position_px - X) <= AT_PLACE_CELLS * 6, (j.position_px, X)
            assert j.size_px == pytest.approx(2.0, abs=JOINT_SIZE_PX) and j.sign == st.SIGN_LOSS
            assert j.origin == 'lattice frame, straight in the scan frame by its END slope'
        assert any('straight in the scan frame by their END slope' in n for n in A.notes)
        _gate_follows_the_lines('dot_joints', truth)


# -------------------------------------------------------------------- units: no cached raster
def _cells_raster(n_cells, cell_px, gain_px, seed=20261121):
    """random cells of `cell_px` px, the ink grown by `gain_px` px per edge (one binary dilation,
    the sims' dot gain, `_h3_sims.gain_planes`), blurred by 1 px: one plane."""
    from scipy.ndimage import binary_dilation

    cells = np.random.default_rng(seed).random((n_cells, n_cells)) < 0.5
    ink = np.kron(cells, np.ones((cell_px, cell_px), bool))
    if gain_px:
        ink = binary_dilation(ink, iterations=gain_px)
    return gaussian_filter(np.where(ink, 50.0, 240.0), 1.0).astype(np.float32)


def _hand_joint(loss_px: int, offset_px: int, n_cells: int = 110, k: int = 2
                ) -> tuple[tuple[np.ndarray, ...], float, np.ndarray, np.ndarray, float, float]:
    """One column joint of `loss_px` px (negative: a doubling) placed `offset_px` px into cell 50
    of an untilted, unblurred, noise-free raster of 8 px cells (`_h3_step_raster.render`, one plane,
    no line), with the loss reading's polyline the detector would hand `_sign.read_joint`: band
    centres every 32 px down the raster and the END of the cell the joint changes, in px-edge
    coordinates.  A loss leaves the thinned cell [s, s + p - l), so END = s + p - l; a doubling
    of d px leaves the fattened cell [s, s + p + d), whose END-side edge is the loss reading's END
    (s the cell's first px).  Returns (planes, position, cross, end, loss modulo the cell, p)."""
    p = float(k * DOT_PX)
    margin = 6 * k * DOT_PX
    s = margin + 50 * k * DOT_PX
    X = s + offset_px
    planes, _ = raster.render(n_cells, k, joints_x=[(X, loss_px)], theta=0.0, n_planes=1,
                              blur=0.0, noise=0.0)
    H = planes[0].shape[0]
    cross = np.arange(margin, H - margin, 32.0)
    end = np.full(cross.size, float(s + p - loss_px))
    return planes, float(X), cross, end, loss_px % p, p


def _cand(pos, slope, n=40, across=3840.0):
    bc = np.linspace(0.0, across, n)
    return dict(pos_med=float(pos), n_meas=n, bc=bc, end_smooth=pos + slope * (bc - across / 2))


class TestUnits:
    """The readers' order, the doors, the arithmetic and the bounds of pass 1, on no cached
    raster."""

    def test_the_line_sign_order_of_the_readers(self):
        """the readers' order (`_profile`'s doc): the content decides wherever it reads, the
        widths where it does not (k >= 3), and a disagreement zeroes nothing (the PIN LEDGER)."""
        loss = _sign.SignReading(1, 0.9, 'r')
        gain = _sign.SignReading(-1, 0.9, 'r', end_cells=0)
        unknown = _sign.SignReading(0, 0.0, 'r')
        assert _profile.line_sign(1, 2, loss) == (1, 'content', 1, 1)
        # the fattened cell ends at END
        assert _profile.line_sign(1, 2, gain) == (-1, 'content', 1, 0)
        assert _profile.line_sign(1, 2, unknown) == (0, 'none', 1, 1)
        assert _profile.line_sign(1, 2, None) == (0, 'none', 1, 1)
        assert _profile.line_sign(1, 3, loss) == (1, 'content', 1, 1)
        assert _profile.line_sign(1, 3, unknown) == (1, 'widths', 1, 1)
        assert _profile.line_sign(1, 3, None) == (1, 'widths', 1, 1)
        assert _profile.line_sign(1, 3, gain) == (-1, 'content', 2, 0)
        assert _profile.line_sign(2, 3, loss) == (1, 'content', 2, 1)
        assert _profile.line_sign(2, 3, unknown) == (-1, 'widths', 1, 1)
        assert _profile.line_sign(2, 4, unknown) == (0, 'none', 2, 1)

    def test_one_worker_makes_no_pool_and_more_make_one_of_that_size(self, monkeypatch):
        """`_band.run_bands` at 1 worker runs the bands one after the other in the caller's
        thread and constructs no executor (a stand-in that fails if built); at 4 it builds one
        pool of 4 threads and keeps the bands' order."""
        order = []

        def job(planes, axis, s, e, *args):
            order.append(s)
            return dict(band=[s, e])

        class Refused:
            def __init__(self, *args, **kwargs):
                raise AssertionError('a pool was made at one worker')
        bands = [(0, 8), (4, 12), (8, 16)]
        monkeypatch.setattr(_band, 'band_job', job)
        monkeypatch.setattr(_band, 'ThreadPoolExecutor', Refused)
        assert _band.run_bands((), 'rows', bands, 2) == [dict(band=[s, e]) for s, e in bands]
        assert order == [0, 4, 8]
        made = []

        class Counted(ThreadPoolExecutor):
            def __init__(self, max_workers):
                made.append(max_workers)
                super().__init__(max_workers=max_workers)
        monkeypatch.setattr(_band, 'ThreadPoolExecutor', Counted)
        assert _band.run_bands((), 'rows', bands, 2, workers=4) == [dict(band=[s, e])
                                                                     for s, e in bands]
        assert made == [4]

    def test_the_one_plane_branch_of_the_channel_combination_is_the_plane(self):
        from holo.sawtooth.detect._band import combine_channels
        z = np.exp(1j * np.linspace(0, 40, 400))
        out, phases = combine_channels([z], 0.5, 8.0)
        assert out is z and phases == [0.0]

    def test_out_of_range_inputs_are_reported_not_guessed(self):
        small = np.full((200, 300), 240, np.uint8)
        prof = st.measure_profile([small], 2)
        assert not prof.measured and 'smaller than a pass-1 band' in prof.reason
        assert np.isnan(prof.rows.device_pitch_px) and prof.rows.lines == ()
        one = st.measure_profile([np.full((300, 300), 240, np.uint8)], 1)
        assert not one.measured and 'k = 1' in one.reason
        with pytest.raises(ValueError):
            st.measure_profile([small], 2.5)
        with pytest.raises(ValueError):
            st.measure_profile([small, small[:, :-1]], 2)
        blank = st.measure_profile([np.full((600, 600), 240, np.uint8)], 2)
        assert not blank.measured, blank.reason

    def test_at_k2_the_generalised_arithmetic_is_blind_py_s_to_the_bit(self):
        rng = np.random.default_rng(20261121)
        z = (rng.normal(size=4096) + 1j * rng.normal(size=4096)) * rng.uniform(0, 1e3, 4096)
        a = z * z / np.maximum(np.abs(z), 1e-12)                       # blind.py measure_at
        assert np.array_equal(_signal.powk(z, 2).view(np.float64), a.view(np.float64))
        J = rng.uniform(3.0, 5.0, 64)
        J_dot, spread = _axis.dot_step(J, 8.0, 2)
        assert J_dot == float(np.median(J))
        assert spread == float(1.4826 * np.median(np.abs(J - float(np.median(J)))))
        assert set(_axis.residues_of_cell(rng.uniform(0, 8, 64), 8.0, 2)) == {1}

    def test_a_cluster_tighter_than_the_pool_window_pools_as_one_line(self):
        """blind.py's pool split such a cluster into two halves under a window apart; the port
        merges them, and leaves lines a window or more apart as blind.py pooled them."""
        pitch = 8.0
        # all in one 1-px bin: the top is flat from 8 bins left of it, the first bin's window ends
        # at 114.5 and leaves the half at 114.7 to pool as a second line
        bres = [dict(field_px=(10.0, 400.0), ksteps=[],
                     steps=[dict(pos=114.2 + 0.5 * (i % 2), Q=0.6, end=None, J=None)])
                for i in range(12)]
        diag = {}
        lines = _tracks.pooled_lines(bres, pitch, lambda x, b: x, 12, 0.15, with_k=False,
                                     diag=diag)
        assert len(lines) == 1 and lines[0]['support'] == 1.0 and diag['merged'] == 1
        assert abs(lines[0]['u'] - 114.45) < 0.3
        # two lines a little over a window apart stay two, unmerged
        for i, r in enumerate(bres):
            r['steps'] = [dict(pos=100.0 + 0.1 * i, Q=0.6, end=None, J=None),
                          dict(pos=100.0 + 0.1 * i + 1.5 * pitch, Q=0.6, end=None, J=None)]
        diag = {}
        lines = _tracks.pooled_lines(bres, pitch, lambda x, b: x, 12, 0.15, with_k=False,
                                     diag=diag)
        assert len(lines) == 2 and diag.get('merged', 0) == 0
        assert all(l['support'] == 1.0 for l in lines)

    def test_no_lattice_line_is_reported_not_read_as_lines(self):
        """Paper noise (the k-null sim's region the survey hands the row: 16 and 6 false lines
        before the bound): the plain line stands about 3 over its spectrum's median, under 10."""
        noise = (245 + np.random.default_rng(3).normal(0, 3, (600, 600))).astype(np.float32)
        prof = st.measure_profile([noise], 3)
        assert not prof.measured
        for axis in st.AXES:
            A = prof.axis(axis)
            assert not A.measured and A.reason.startswith('no lattice line') and A.lines == ()
            stands = float(A.reason.split('stands ')[1].split(' times')[0])
            assert stands < _params.PASS1_MIN_CONTRAST / 2

    def test_a_profile_that_loses_the_lattice_s_phase_is_reported_not_read_as_lines(self):
        """The refinement leaving the plain line by more than the bound makes the axis unmeasured:
        a dot gain of half a cell per edge on a synthetic k = 2 raster of 80 cells (8 px) moves it
        31.2 % on rows and 18.5 % on columns, the plain line at the cell (measured 2026-11-24; 17.3
        % on rows at 160 cells; at 96 the rows' plain line locks on two cells instead); the clean
        raster beside it reads its 8 px cell and no line.  (The c2-cmy sims, 33 to 41 %, are
        measured in scratch/e049-steps-row, not here: 20 s a page.)"""
        clean = st.measure_profile([_cells_raster(80, 8, 0)], 2)
        assert clean.measured and clean.rows.device_pitch_px == pytest.approx(8.0, abs=1e-3)
        assert clean.rows.lines == () and clean.cols.lines == ()
        gained = st.measure_profile([_cells_raster(80, 8, 4)], 2)
        assert not gained.measured and not gained.rows.measured and gained.rows.lines == ()
        assert "does not hold the lattice's phase" in gained.rows.reason
        left = float(gained.rows.reason.split(' by ')[1].split('%')[0]) / 100
        assert left > _params.PASS1_MAX_DEPARTURE

    def test_the_bounds_sit_between_the_measured_cases(self):
        """Page 7 of e049 at 2400 dpi (its F5-remainder run) passes both by four times and more;
        the c2-cmy page and paper noise fail them by three times (`_params`' records)."""
        assert 3.0 * 3 <= _params.PASS1_MIN_CONTRAST <= 86.0 / 4
        assert 0.0237 * 4 <= _params.PASS1_MAX_DEPARTURE <= 0.33 / 3

    def test_the_slabs_read_a_tilt_the_halves_alias(self):
        """A 4 px lattice turned 20 mrad: across a pass-1 band's halves (128 px) it moves 0.64 cell
        and the halves' phase wraps to the other sign; the 32 px slabs read the tilt."""
        H, W, p, t = 256, 2048, 4.0, 0.020
        y, x = np.mgrid[0:H, 0:W].astype(np.float64)
        g = (1.0 + np.cos(2 * np.pi * (x + 0.5 - t * (y + 0.5)) / p)).astype(np.float32)
        f = 1.0 / p
        halves, _ = _signal.estimate_tilt(g, f, p)
        slabs, n = _signal.estimate_tilt_slabs(g, f, p)
        at = lambda c: float(np.polyval(c, 0.5 * W / _params.TILT_X_SCALE_PX))
        assert n > 0 and at(slabs) == pytest.approx(t, abs=2e-4)
        assert abs(at(halves) - t) > 0.01
        assert _signal.drift_cells(slabs, W, H, p) == pytest.approx(t * H / p, rel=0.02)

    def test_the_end_slope_reads_a_line_straight_in_the_scan_frame_only_on_a_tilted_lattice(self):
        p = 6.0
        tilted = [_cand(100 + 180 * i, -4.5e-3) for i in range(8)]
        straight = _cand(100 + 180 * 3.5, 0.0)
        _axis.slope_frames(tilted + [straight], p)
        assert straight['frame_slope'] == 'scan'
        assert straight['lattice_slope'] == pytest.approx(-4.5e-3)
        assert straight['lattice_drift_cells'] == pytest.approx(4.5e-3 * 3840 / p)
        assert all(c['frame_slope'] is None for c in tilted)
        # an untilted lattice: no drift, no reading (FRAME_RATIO's stands)
        flat = [_cand(100 + 180 * i, 1e-5) for i in range(8)] + [_cand(730, 0.0)]
        _axis.slope_frames(flat, p)
        assert all(c['frame_slope'] is None for c in flat)
        # half the lattice's slope is neither: never written 'scan'
        half = _cand(100 + 180 * 3.5, -2.25e-3)
        _axis.slope_frames([_cand(100 + 180 * i, -4.5e-3) for i in range(8)] + [half], p)
        assert half['frame_slope'] is None

    def test_the_copy_floor_reads_a_copy_only_where_the_content_has_none(self):
        """`_sign._copy_reading`: beside a joint whose content copies itself to the last bit
        (accidental NMSD at JOINT_COPY_FLOOR), a joint without such a copy is a loss and one with
        it says nothing ('accidental', the cell test's to read); above the floor the ratio of the
        two decides; no reading where either is missing."""
        floor = _params.JOINT_COPY_FLOOR
        table = [((0.3, 0.0), 'loss'), ((0.0, 0.0), 'accidental'), ((floor, floor), 'accidental'),
                 ((0.01, 0.2), 'doubling'), ((0.15, 0.2), 'loss'), ((0.07, 0.2), 'between'),
                 ((None, 0.2), 'between'), ((0.1, float('nan')), 'between')]
        assert [_sign._copy_reading(j, n) for (j, n), _ in table] == [r for _, r in table]

    def test_the_cell_fallback_reads_a_joint_at_the_cell_less_its_loss(self) -> None:
        """`_sign.read_joint` where the copy test cannot tell (an untilted, noise-free raster whose
        uniform cells copy themselves at the doubling band's lag): the cell test reads the joint
        with the thinned cell p - l of the loss reading, not l.  A loss of 6 px and a doubling of
        2 px, each read modulo the 8 px cell as a loss of 6 px, leave a thinned cell of 2 px: there
        each reads its own sign, while at 6 px the lattices beside the step are not that far apart
        and the test reads no sign (2026-11-24; the planted joints of `TestUnblurred` read a 5 px
        loss, near half a cell, where both widths read alike)."""
        for loss_px, offset_px, want in ((6, 1, st.SIGN_LOSS), (-2, 5, st.SIGN_GAIN)):
            planes, X, cross, end, loss, p = _hand_joint(loss_px, offset_px)
            j = _sign.read_joint(planes, 'cols', X, cross, end, loss, p)
            assert j.stats['test'] == 'cells' and j.stats['copy']['ambiguous'], j.reason
            assert j.sign == want, j.reason
            assert j.stats['cells']['thinned_px'] == p - loss == 2.0
            wide = _sign.cells_test(planes, 'cols', cross, end, loss, p, 'joint')
            assert wide.sign == st.SIGN_UNKNOWN, wide.reason

    def test_the_net_reader_refuses_each_case_it_cannot_read(self):
        """`_profile.net_reading` on hand-made pass-1 records (a pitch of 8 px over 1600 px, the
        lobe 0.01): each refusal on a record that would read a sign without it, then the two
        signs."""
        def R(offset, mirror):
            return dict(pitch=8.0, f0_bands=[8.0 * (1 + offset)] * 12,
                        mirror_bands=[mirror] * 12, field_px=(0.0, 1600.0))

        def read(k, offset, mirror, residues):
            sign, reason, *_ = _profile.net_reading(R(offset, mirror), k, residues, 1600)
            return sign, reason
        twelve = (1,) * 12            # twelve one-dot lines over 200 cells: 0.02 at k = 3
        assert read(3, -0.005, 0.2, (1,) * 3)[1].startswith('no net shift')
        assert read(3, -0.02, 0.2, ())[1] == 'no line on the axis carries a sign'
        assert read(2, -0.03, 0.2, twelve)[1].startswith('every line steps half a cell')
        assert 'comparable power' in read(3, -0.02, 0.9, twelve)[1]
        assert 'comparable power' in read(3, -0.02, float('nan'), twelve)[1]
        assert 'disagrees' in read(3, -0.06, 0.2, twelve)[1]
        assert read(3, -0.02, 0.2, twelve)[0] == st.SIGN_LOSS
        assert read(3, 0.04, 0.2, twelve)[0] == st.SIGN_GAIN       # a gain's dots are k - r
        assert read(3, -0.005, 0.2, (1,) * 3)[0] == st.SIGN_UNKNOWN

    def test_the_joints_lattice_is_fitted_from_their_median_spacing(self):
        """`_profile.joints_lattice`: nothing under two joints; joints at 100, 150, 250 and 300 px
        lie on a 50 px lattice with one missing (k 0, 1, 3, 4), which a mean spacing (66.7 px)
        would misnumber."""
        assert _profile.joints_lattice([]) == {}
        assert _profile.joints_lattice([dict(x_px=7.0)]) == {}
        fit = _profile.joints_lattice([dict(x_px=x) for x in (250.0, 100.0, 300.0, 150.0)])
        assert fit['k'] == [0, 1, 3, 4] and fit['base_spacing_px'] == 50.0
        assert fit['spacing_px'] == pytest.approx(50.0)
        assert fit['offset_px'] == pytest.approx(100.0)
        assert fit['rms_px'] == pytest.approx(0.0, abs=1e-9)

    def test_the_pitch_from_the_lines_reads_their_ends_at_k3(self):
        """`_axis.pitch_from_lines`: the gaps between consecutive dropped lines' ENDs are whole
        cells plus (k - r) / k of one, r the later line's residue; at k = 3 that differs from
        r / k, so a line of two dots is told from one of one.  From 8.0 px it reads the planted
        8.1 px; lines that share no band leave the start as it is."""
        p, k, bands = 8.1, 3, np.arange(12)
        ends, residues, out = 100.0, (1, 2, 1, 2), []
        for i, (n, r) in enumerate(zip((0, 5, 7, 4), residues)):
            ends += (n + (k - r) / k) * p if i else 0.0
            out.append(dict(u=ends, bands=bands, end_smooth=np.full(bands.size, ends),
                            dots_residue=r))
        assert _axis.pitch_from_lines(out, 8.0, k) == pytest.approx(p, abs=1e-9)
        apart = [dict(out[0], bands=np.arange(4)), dict(out[1], bands=np.arange(6, 12))]
        assert _axis.pitch_from_lines(apart, 8.0, k) == 8.0

    def test_two_lines_under_a_cell_apart_leave_the_pitch_from_the_lines_at_its_start(self) -> None:
        """`_axis.pitch_from_lines`: a gap that rounds to under one whole cell (two lines of one
        cell, 1.5 px apart at k = 3) is no gap of the schedule; where it is the only pair the
        start is returned as it is, not a pitch fitted to it."""
        bands = np.arange(12)
        two = [dict(u=u, bands=bands, end_smooth=np.full(bands.size, u), dots_residue=1)
               for u in (100.0, 101.5)]
        assert _axis.pitch_from_lines(two, 8.0, 3) == 8.0

    def test_a_dropped_line_with_a_joint_on_it_is_written_of_its_own_kind_by_one_label(
            self) -> None:
        """`_profile._line` on a record `_axis.analyse_axis` marks with the label
        `_params.WHY_LINE_WITH_JOINT` (its step more than a dot, the joint's share written beside
        as a joint): the line is KIND_LINE_JOINT and says so; any other line is KIND_LINE (module
        doc: no synthetic raster produced the mark, 2026-11-24).  The producer and the reader both
        spell the label by that one constant, and neither writes it as a literal."""
        for module in (_axis, _profile):
            nodes = list(ast.walk(ast.parse(inspect.getsource(module))))
            named = [n for n in nodes if isinstance(n, ast.Attribute)
                     and n.attr == 'WHY_LINE_WITH_JOINT' and isinstance(n.value, ast.Name)]
            assert named and all(n.value.id == 'P' for n in named), module
            assert not any(isinstance(n, ast.Constant) and n.value == _params.WHY_LINE_WITH_JOINT
                           for n in nodes), module
        bc = np.array([50.0, 150.0, 250.0])
        d = dict(dots_residue=1, bc=bc, end_smooth=np.full(3, 400.0), ends=np.full(3, 400.0),
                 p_seg=8.0, Q_med=0.6, n_meas=3, support_pooled=1.0, end_rms=0.1, u=400.0,
                 pos_med=400.0, pos_mad=0.1, support=1.0, J_med=7.0, J_mad=0.2)
        merged = _profile._line(0, dict(d, why=_params.WHY_LINE_WITH_JOINT), 'rows', 3, 2)
        plain = _profile._line(0, d, 'rows', 3, 2)
        assert (merged.kind, merged.stats['joint_on_it']) == (st.KIND_LINE_JOINT, True)
        assert (plain.kind, plain.stats['joint_on_it']) == (st.KIND_LINE, False)
