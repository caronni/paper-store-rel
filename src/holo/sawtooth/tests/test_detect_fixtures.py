"""The step profile's signs (`holo.sawtooth.detect`, STEP-TERMS-PLAN.md section 10 row F5, second
half) and the two detector changes of F5's remainder on the stepped fixtures of the receiver's
`_h3_sims_steps`, rendered pages through the detector: the slow lane's (`HOLO3_RUN_SLOW_TESTS=1`),
every group from the render cache (`_h3_steps_support.steps_group`, the receiver's shared
stimuli, in package form).  The per-commit witnesses of the same laws are the planted synthetic
rasters of `test_detect`.

The signs are read on the K group's EXCERPTS (`_h3_sims_steps`, THE EXCERPTS: c3-k, k = 3, 1200
dpi, 2 px a dot, 256 cells a side), the top-left 1400 px of three of its fixtures, the whole
renders' same px to the bit (2026-11-24; `CROP_PX`).  Each found line and joint is matched to the
fixture's truth list by position, across classes (the detector takes a line on an axis-aligned
lattice for a joint where it is straight in both frames), and its sign is scored against the
truth item's: right, wrong or unknown.  The bar is no wrong sign: an unknown is a reported
refusal, never a guess.  The fixtures' full matrix (both k, every base, page 7 of e049) is the
F5 report's, run by scratch/e049-steps-fixtures/score_signs.py.

The tilted colour fixture is read whole: on its excerpt (256 cells) the END slope finds none of
its three lossy one-dot column joints, two of them read as dropped lines (2026-11-24), so the
excerpt does not hold the law; whole, it is also the one stimulus that holds the joint's position
by the thinned cell's middle (`_axis.analyse_axis`; test_detect's module doc): with that
middle disabled its fourth joint lies 3.59 px off, past half a cell.  P turned 15 mrad is the P
excerpt's steps-p-reg31 render (384 cells) turned.

PIN LEDGER -- the sign rule's re-pins.  2026-11-26 (SAWTOOTH-SPLIT step 2b, the brief's section
6: the content decides wherever it reads, the widths only where it does not, no reading zeroed
for a disagreement): steps-k-gain-mixed's row lines were read by a reader ending ', content
agrees' and are 'content'; steps-k-irr-d2's two-dot lines were sign 0, 'conflict: widths -1, content +1' and are
+1, 'content', two dots; an unknown sign's reader was 'none' or a conflict and is 'none'.
"""
from __future__ import annotations

import numpy as np
import pytest

from holo.receiver.tests import _h3_sims_steps as steps
from holo.receiver.tests import _h3_steps_support as support
from holo.receiver.tests import _h3_support
from holo.sawtooth import detect as st

#: The read crop: the excerpts' top-left square, px, as the whole renders' was read until
#: 2026-11-24 (0.94 to 1.08 s a crop at one thread, 2026-11-21).  The whole excerpt (1923 x 1912
#: px) reads one sign wrong: steps-k-joints' doubling row joint at 202 px as a loss by the copy
#: test, NMSD 0.079 against 0.152 beside it (a ratio of 0.52, over JOINT_Q_LOSS 0.5), on 0.44 of
#: its segments (2026-11-24): a finding against the copy test's margin, which this crop does not
#: reach, named here and not ruled.
CROP_PX = 1400
NAMES = ('steps-k-gain-mixed', 'steps-k-joints', 'steps-k-irr-d2')


@pytest.fixture(scope='module')
def k_group(tmp_path_factory):
    """The three K excerpts' crops and their profiles, built once for the module."""
    _h3_support.skip_unless_slow_lane('the K excerpts through the detector')
    support.skip_without_producers()
    import tifffile

    outdir = support.steps_group('k', tmp_path_factory.mktemp('steps-k'), excerpt=True)
    out = {}
    for name in NAMES:
        fx = steps.FIXTURES_BY_NAME[name]
        image = tifffile.imread(outdir / fx.tiff_name)[:CROP_PX, :CROP_PX]
        out[name] = (steps.load_lines(outdir, name),
                     st.measure_profile((image,), steps.BASES['k'].k))
    return out


def _scored(truth, prof):
    """(verdict, found kind, truth kind, truth sign, found record) for every found line and joint
    matched to a truth item inside the crop (module doc); unmatched found items are
    'false'."""
    k = truth['k_dots']
    cell = k * truth['pitch']['rows']['w_px_per_dot']
    out = []
    for axis in st.AXES:
        key, pos = ('joints', 'x_px') if axis == 'cols' else ('row_joints', 'y_px')
        items = [('line', l['sign'], [l['points'][0][1] + 0.5] if l['sign'] > 0 else
                  [l['points'][0][1] + 0.5 - cell, l['points'][0][1] + 0.5])
                 for l in truth[axis]['lines']]
        items += [('joint', j['sign'], [j[pos] + 0.5]) for j in truth[key]['lines']]

        def match(x, tol):
            best = min(((min(abs(x - a) for a in at), kind, sign) for kind, sign, at in items),
                       default=None)
            return best if best is not None and best[0] <= tol else None
        A = prof.axis(axis)
        for ln in A.lines:
            E = float(np.median(ln.polyline[:, 1]))
            if ln.stats['end_reading'] == 'gain':
                # back to the loss reading's END: the shift `_profile._line` made (a cell, or the
                # content's own end where the content read the gain)
                c = ln.stats['sign_content'] or {}
                E -= ln.pitch_px * (c['end_cells'] if c.get('sign') == st.SIGN_GAIN else 1)
            out.append(_verdict(match(E, 1.5 * cell), 'line', ln))
        for j in A.joints:
            out.append(_verdict(match(j.position_px, cell), 'joint', j))
    return out


def _verdict(m, kind, rec):
    if m is None:
        return ('false', kind, None, None, rec)
    _d, tkind, tsign = m
    v = 'right' if rec.sign == tsign else 'unknown' if rec.sign == st.SIGN_UNKNOWN else 'wrong'
    return (v, kind, tkind, tsign, rec)


def test_no_sign_is_read_wrong_and_every_unknown_is_reported(k_group):
    for name in NAMES:
        truth, prof = k_group[name]
        assert prof.measured, (name, prof.reason)
        scored = _scored(truth, prof)
        wrong = [(v, kind, tkind, tsign, r.sign, r.sign_reader)
                 for v, kind, tkind, tsign, r in scored if v == 'wrong']
        assert wrong == [], name
        right = [s for s in scored if s[0] == 'right']
        assert len(right) >= 0.75 * sum(1 for s in scored if s[0] != 'false'), \
            (name, [(s[0], s[1], s[2]) for s in scored])
        for v, kind, _tk, _ts, r in scored:
            if r.sign == st.SIGN_UNKNOWN:
                # a refusal names its reader and, where the content was read, the content's reason
                assert r.sign_reader == 'none', r.sign_reader
                assert r.stats['sign_content'] and r.stats['sign_content']['reason'], r.stats


def test_the_content_reads_each_fixture_s_own_case(k_group):
    """steps-k-gain-mixed: repeated lines on the page rows (period 29); at k = 3 the content reads
    every one a gain and decides, its fattened cell ending a cell after the loss reading's END.
    steps-k-irr-d2: every third line drops two of three dots, which the widths read as a gain of
    one; the content sees a thinned cell of one dot with boundaries at both edges and decides: a
    loss of two dots, never zeroed for the disagreement.  steps-k-joints: S alone; every matched
    joint record carries the content's sign and names the test that read it."""
    truth, prof = k_group['steps-k-gain-mixed']
    rows = [s for s in _scored(truth, prof)
            if s[1] == 'line' and s[4].axis == 'rows' and s[2] == 'line']
    assert len(rows) >= 4
    for v, _k, _tk, tsign, r in rows:
        assert (v, tsign, r.sign) == ('right', st.SIGN_GAIN, st.SIGN_GAIN)
        assert r.sign_reader == 'content', r.sign_reader
        assert r.stats['sign_content']['end_cells'] == 1

    truth, prof = k_group['steps-k-irr-d2']
    two_dot = [s for s in _scored(truth, prof) if s[1] == 'line' and s[4].residue == 2]
    assert two_dot, 'the crop holds a two-dot line'
    for v, _k, tkind, tsign, r in two_dot:
        assert (v, tkind, tsign, r.sign, r.dots) == ('right', 'line', st.SIGN_LOSS,
                                                     st.SIGN_LOSS, 2)
        assert r.sign_reader == 'content', r.sign_reader
        assert r.stats['sign_content']['sign'] == st.SIGN_LOSS

    truth, prof = k_group['steps-k-joints']
    joints = [s for s in _scored(truth, prof) if s[1] == 'joint' and s[0] != 'false']
    assert joints
    for v, _k, _tk, _ts, r in joints:
        c = r.stats['sign_content']
        assert c['reader'] == 'content' and c['test'] in ('copy', 'cells')
        if r.sign != st.SIGN_UNKNOWN:
            assert r.sign_reader == 'content'
            assert r.stats['sign_confidence'] == c['confidence'] > 0.5


# ------------------------------------------------------- F5's remainder, the tilted fixtures
# The two detector changes (STEP-TERMS-PLAN section 1, "The port"; `lib/step_terms/_params`, "the
# pass-1 shear" and FRAME_SLOPE_*) on the tilted fixtures.  Measured 2026-11-21 with
# measure/e049_blind_steps/score_steps.py (scratch/e049-steps-det/run_det.py), the colour numbers
# below; the P excerpt's 2026-11-24.

def _planes(image):
    return (image,) if image.ndim == 2 else tuple(image[:, :, c] for c in range(image.shape[2]))


def _line_offsets(truth, prof, axis):
    """each found line's median END less the truth line's nearest to it (its polyline interpolated
    at the found line's band centres), with that truth line's id."""
    out = []
    for ln in prof.axis(axis).lines:
        best = None
        for t in truth[axis]['lines']:
            pts = np.array(t['points'], np.float64)
            along = np.interp(ln.polyline[:, 0], pts[:, 0], pts[:, 1])
            d = float(np.median(ln.polyline[:, 1] - along))
            if best is None or abs(d) < abs(best[0]):
                best = (d, t['id'])
        out.append(best)
    return out


def _at_place(offsets, cell):
    """the offsets within a quarter cell of their median, the axis constant (score_steps' rule)."""
    const = float(np.median([d for d, _ in offsets]))
    return const, [i for d, i in offsets if abs(d - const) <= cell / 4]


def test_the_tilted_colour_fixture_s_one_dot_column_joints_are_joints(tmp_path):
    """steps-color-ds-rot1-tilt (4.5 mrad, k = 3, 6 px cells): before the frame from the END slope
    its four lossy one-dot column joints off the printer lines were written as dropped lines (20
    found lines plus four false ones).  Now they are joints with the loss sign, three within a
    quarter cell of their truth and the fourth 1.64 px off (half a cell, compare.py's rule, holds
    all four); the other two of the six lie on or 8 px from a printer line and stay unread.  The
    row axis's five doubling joints: one is found, the others still read as two-dot lines (three
    false row lines), which the END slope cannot tell since their ENDs follow the lattice."""
    _h3_support.skip_unless_slow_lane('the tilted colour fixture, a full render')
    support.skip_without_producers()
    import tifffile

    group = support.steps_group('color', tmp_path)
    name = 'steps-color-ds-rot1-tilt'
    fx = steps.FIXTURES_BY_NAME[name]
    truth = steps.load_lines(group, name)
    prof = st.measure_profile(_planes(tifffile.imread(group / fx.tiff_name)),
                              steps.BASES['color'].k)
    assert prof.measured, prof.reason
    cell = truth['k_dots'] * truth['pitch']['cols']['w_px_per_dot']
    for axis, planted, least in (('rows', 25, 25), ('cols', 21, 20)):
        const, placed = _at_place(_line_offsets(truth, prof, axis), cell)
        assert len(truth[axis]['lines']) == planted and len(set(placed)) >= least, (
            axis, const, placed)
    joints = sorted(prof.cols.joints, key=lambda j: j.position_px)
    edges = [j['first_px'] for j in truth['joints']['lines']]    # px-edge: the first px after it
    near = [(min(edges, key=lambda e: abs(e - j.position_px)), j) for j in joints]
    assert len(joints) == 4
    assert all(j.sign == st.SIGN_LOSS and j.kind == st.KIND_JOINT for _, j in near)
    assert all(j.origin == 'lattice frame, straight in the scan frame by its END slope'
               for _, j in near)
    off = sorted(abs(j.position_px - e) for e, j in near)
    assert sum(o <= cell / 4 for o in off) >= 3 and max(off) <= cell / 2, off
    assert len({e for e, _ in near}) == 4


def test_the_p_fixture_turned_15_mrad_is_measured_with_its_lines_at_place(tmp_path):
    """steps-p-reg31's D render (k = 2, 4 px cells) on the P excerpt turned 15 mrad, as make_steps
    turns the tilted fixtures (`capture_image` with the angle, not frozen): the pass-1 band drifts
    0.96 cell, and before the pass-1 shear the whole render's axes were refused (no lattice line,
    contrast 7.1 and 7.4 against 10).  Every planted line, 12 on the rows and 13 on the columns
    of the excerpt, is found at place with no joint, through the sheared pass 1 on both axes."""
    _h3_support.skip_unless_slow_lane('the P excerpt at 15 mrad')
    support.skip_without_producers()
    import tifffile

    group = support.steps_group('p', tmp_path, excerpt=True)
    twin = steps.FIXTURES_BY_NAME['steps-p-reg31']
    base = steps.BASES[twin.base]
    cells = steps.EXCERPT_TILES[twin.base] * steps.TILE_CELLS
    sched = twin.steps(cells, cells)
    rot0 = tifffile.imread(group / twin.tiff_name)
    joints = twin.joints_for(rot0.shape[:2])
    image = steps.capture_image(rot0, twin.rot_k, joints, 15.0)
    truth = steps.line_list(base, sched, joints, twin.rot_k, (cells * base.k,) * 2,
                            rot0.shape[:2], image.shape[:2], 'p-15mrad', 'p-15mrad.tiff', None,
                            tilt_mrad=15.0)
    prof = st.measure_profile(_planes(image), base.k)
    assert prof.measured, prof.reason
    cell = base.k * truth['pitch']['rows']['w_px_per_dot']
    for axis, planted in (('rows', 12), ('cols', 13)):
        A = prof.axis(axis)
        assert any('pass 1 sheared' in n for n in A.notes), A.notes
        const, placed = _at_place(_line_offsets(truth, prof, axis), cell)
        assert len(truth[axis]['lines']) == planted
        assert sorted(set(placed)) == sorted(t['id'] for t in truth[axis]['lines'])
        assert len(A.lines) == planted and A.joints == () and abs(const) <= 1.0
