"""The profile: what one capture's pixels show of the print's lines D and the scanner's joints S.

The records are the ones `measure/e049_blind_steps/blind.py` writes (`lines_json`), as plain
frozen data, plus what STEP-TERMS-PLAN.md section 1 asks of the fact `CaptureSteps`: per axis the
lines with their size in dots, their sign and the reader that gave it; the joints on BOTH scan
axes with their size and sign; the device pitch per axis and the net sign per axis.

The sign (plan section 1, "The sign, and who reads it").  A step is measured modulo one cell and
read as a loss (blind.py), so a line's measurement is its RESIDUE r: the lattice after it sits r
dots earlier modulo a cell.  A dropped line of d dots has r = d, a repeated one r = k - d.  Three
readers are built here, a fourth is phase 2's:

- the net reader, per axis: the plain spectrum's strongest line against the device line, whose
  ratio is p_mean / p_dev - 1 = - sum s d / (k L); a mean lattice finer than the device one is a
  loss.  It is believed only when the line's mirror about the device frequency holds no line of
  comparable power and the shift agrees with what the lines found predict; it is recorded on the
  axis (`net_sign`, `net_reason`) and decides no line's sign.  For k = 2 the mirror
  always holds one: a loss schedule and a gain schedule give the SAME line pair (the port's
  derivation in `_params.NET_MIRROR_AMBIGUOUS`, measured on the fixtures), so for k = 2 the net
  reader reports the sign unknown, and on page 7 of e049 the plain line is the mirror (8.19 px
  against the device 8.01) and would have read gains;
- the widths, per line, for k >= 3: the residue's nearer reading, a loss of r when r < k / 2, a
  gain of k - r when r > k / 2, nothing at r = k / 2.  Under the minimal step this is the same
  reading the net makes, line by line; a d = 2 loss at k = 3 reads as a d = 1 gain to both, which
  is why the widths stand only where the content does not read;
- the content (`_sign`), per line and per joint, for any k: the repetition test in the raw
  pixels at the measured position.  At a line, whether the changed cell is a thinned one with a
  content boundary at both its lattice edges (a loss) or a fattened one missing one of them (a
  gain); at a joint, whether the band of the doubling reading is copied beside itself (a
  doubling) or not (a loss);
- the pilots and addresses placement reads, phase 2's.

A line's sign is the content's wherever the content reads one, reader 'content': it looks at the
pixels around the line, where the others infer the sign from the step's size.  Where the content
reads none, the widths' stands at k >= 3, reader 'widths'; else the sign is 0, reader 'none'.  No
reading is zeroed because two readers disagree (SAWTOOTH-SPLIT-2026-11-26 section 6): a two-dot
loss at k = 3 the content reads is a loss.  A joint's sign is the content's alone.  A sign of 0
is an unknown, reported with its reader and the content's reason (`stats['sign_content']`), never
a default.  A joint's size is the loss reading
(`size_px`); its doubling reading is `size_if_doubled_px`, which a joint of sign -1 carries.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

import numpy as np

from . import _params as P
from . import _sign
from ._axis import (VERDICT_REFUSED, VERDICT_SCHEDULE, analyse_axis, dot_residue, pitch_from_lines,
                    suspect_axis)
from ._band import AXES

KIND_LINE = 'line'
KIND_LINE_JOINT = 'line_with_joint'
KIND_JOINT = 'joint'
SIGN_LOSS = 1
SIGN_GAIN = -1
SIGN_UNKNOWN = 0


@dataclass(frozen=True, eq=False)
class StepLine:
    """One line of D as one capture sees it.  `polyline` and `polyline_raw` (the version-2 list's
    `points` and `points_raw`) are [cross, along] in native
    px (rows: [x, y], the row line at scan column x lies at scan row y; cols: [y, x]; along in
    px-edge coordinates, cross a px index: the package doc, `PX_EDGE_TO_CENTRE`), the position
    the END of the thinned cell as the pixels' gradient gives it (blind.py's END: the lab's END
    convention, offset from the lab's own END by a constant per axis, README "How to read").
    `residue` is the step in dots modulo a cell read as a loss, `dots` and `sign` its reading.  The
    END is that of the line's reading (`stats['end_reading']`): for a line read as repeated the end
    of the fattened cell; for a line read as dropped, or of unknown sign, the end of the thinned
    cell of k - residue dots, which for a repeated line lies one cell before its fattened cell's
    (or at it, where the content finds the fattened cell ending at the loss reading's END:
    `stats['sign_content']['end_cells']` 0).  `stats['sign_confidence']` is the content's share of
    segments reading the decided sign where the content read it, else None."""
    axis: str
    polyline: np.ndarray
    polyline_raw: np.ndarray
    residue: int
    dots: int
    sign: int
    sign_reader: str
    kind: str
    confidence: float
    step_px: float
    step_sd_px: float
    pitch_px: float
    stats: Mapping[str, Any]


@dataclass(frozen=True, eq=False)
class Joint:
    """One joint of S.  `axis` is the analysis axis it was found on: 'cols' a joint at a fixed scan
    column (a vertical line, position = x), 'rows' one at a fixed scan row (position = y).
    `size_px` is the step read as a loss (modulo the device cell), `size_if_doubled_px` the same
    phase step read as a doubling (negative); `sign` the content's (`_sign.read_joint`): +1 the
    loss reading holds, -1 the doubling one, 0 unknown with the reason in
    `stats['sign_content']`."""
    axis: str
    position_px: float
    position_mad_px: float
    size_px: float
    size_sd_px: float
    width_px: int
    size_if_doubled_px: float
    sign: int
    sign_reader: str
    origin: str
    kind: str
    confidence: float
    polyline: np.ndarray
    stats: Mapping[str, Any]


@dataclass(frozen=True, eq=False)
class AxisProfile:
    """One analysis axis: 'rows' (the row lines, along = scan y) or 'cols' (along = scan x).
    Pitches in native px per device cell; NaN where the axis was not measured."""
    axis: str
    measured: bool
    reason: str
    device_pitch_px: float            # the squared (k-th power) profile's pitch, pass 1's median
    device_pitch_segments_px: float   # the segments' own fits beside the lines, their median
    device_pitch_lines_px: float      # from the gaps between consecutive lines
    line_pitch_px: float              # the plain spectrum's strongest line, pass 1's median
    mirror_ratio: float               # amplitude at that line's mirror about the device line
    net_offset: float                 # line_pitch / device_pitch - 1
    net_expected: float               # sum r / (k L) over the lines found, L the field in cells
    net_sign: int
    net_reason: str
    dot_step_px: float
    dot_step_spread_px: float
    dot_tolerance_px: float
    field_px: tuple[float, float]
    n_bands: int
    n_field: int
    strong_tracks: int
    displacement_field: str
    tilt_field_residual_px: float
    pass1_pitches: tuple[float, ...]
    pass1_line_pitches: tuple[float, ...]
    pass1_mirror_ratios: tuple[float, ...]
    lines: tuple[StepLine, ...]
    joints: tuple[Joint, ...]
    joints_lattice: Mapping[str, Any]
    unclassified: tuple[Mapping[str, Any], ...]
    other: tuple[Mapping[str, Any], ...]
    notes: tuple[str, ...]


@dataclass(frozen=True, eq=False)
class StepProfile:
    """The profile of one capture (or of one region of it, `origin_yx` its native corner):
    `measured` False with a `reason` when the detector could not read it; an axis with no line
    and no joint is the identity, written explicitly."""
    k: int
    shape_hw: tuple[int, int]
    origin_yx: tuple[int, int]
    n_planes: int
    measured: bool
    reason: str
    rows: AxisProfile
    cols: AxisProfile
    params: Mapping[str, Any] = field(default_factory=dict)
    #: The schedule gate's pass-1 record per axis (`_axis.suspect_axis`), filled only by
    #: `measure_profile(..., schedule_only=True)`; each record gains `strong_dropped_tracks`, the
    #: pass-2 count of strong dropped tracks, where pass 2 ran (None where it did not).
    suspicion: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)

    def axis(self, name: str) -> AxisProfile:
        return {'rows': self.rows, 'cols': self.cols}[name]

    @property
    def joints(self) -> tuple[Joint, ...]:
        return self.rows.joints + self.cols.joints


NAN = float('nan')


# ----------------------------------------------------------------------------- the readers
def net_reading(R, k, residues, W_along):
    """the net sign of an axis from its pass-1 pitches (module doc); returns
    (sign, reason, offset, expected, mirror ratio, line pitch).  `expected` is sum d / (k L) with
    d the lines' dots under the sign the offset points to (a gain's dots are k - r)."""
    p_dev = R['pitch']
    p_line = float(np.median(R['f0_bands']))
    mirror = float(np.median(R['mirror_bands']))
    offset = p_line / p_dev - 1
    L_cells = (R['field_px'][1] - R['field_px'][0]) / p_dev
    dots = [r if offset < 0 else k - r for r in residues]
    expected = float(sum(dots)) / (k * L_cells) if L_cells > 0 else NAN
    lobe = P.NET_LOBE_PAD_BINS * p_dev / (P.F0_PAD * W_along)
    if abs(offset) <= lobe:
        return (SIGN_UNKNOWN, f'no net shift: the plain line lies within the main lobe ({lobe:.2e}) '
                              'of the device line', offset, expected, mirror, p_line)
    if not residues:
        return (SIGN_UNKNOWN, 'no line on the axis carries a sign', offset, expected, mirror, p_line)
    if all(2 * r == k for r in residues):
        # the model, not the measurement, decides here: a step of half a cell is one phase step
        # either way, and a dropped and a repeated schedule give the plain spectrum the same line
        # pair (whose stronger line is the lower frequency on every fixture: read naively, every
        # k = 2 print would read as gains, page 7 of e049 included)
        return (SIGN_UNKNOWN, f'every line steps half a cell (k = {k}): a dropped and a repeated '
                              f'schedule give the plain spectrum one line pair (mirror ratio '
                              f'{mirror:.2f}); the sign is the content\'s to read', offset, expected,
                mirror, p_line)
    if not np.isfinite(mirror) or mirror >= P.NET_MIRROR_AMBIGUOUS:
        return (SIGN_UNKNOWN, f'the plain line and its mirror about the device line carry comparable '
                              f'power (ratio {mirror:.2f}): the phase step is half a cell, and a '
                              'dropped and a repeated schedule give one line pair', offset, expected,
                mirror, p_line)
    if not (expected / P.NET_AGREE_FACTOR <= abs(offset) <= expected * P.NET_AGREE_FACTOR):
        return (SIGN_UNKNOWN, f'the net shift {abs(offset):.4f} disagrees with the {expected:.4f} the '
                              'lines found predict', offset, expected, mirror, p_line)
    sign = SIGN_LOSS if offset < 0 else SIGN_GAIN
    return (sign, 'the mean lattice is ' + ('finer' if sign > 0 else 'coarser') + ' than the device '
                  'lattice', offset, expected, mirror, p_line)


def widths_sign(residue, k):
    """the widths' reading of a residue (k >= 3): +1 below half a cell, -1 above, 0 at half."""
    if 2 * residue < k:
        return SIGN_LOSS
    if 2 * residue > k:
        return SIGN_GAIN
    return SIGN_UNKNOWN


def line_sign(residue, k, content=None):
    """(sign, reader, dots, end_cells) of one line from its residue and the content's reading
    (`_sign.SignReading`, None where the content was not read): the content's sign wherever it
    reads one, else the widths' (k >= 3), else unknown (the module doc).  `end_cells`: where a
    gain's fattened cell ends in cells after the loss-reading END (1 unless the content read it
    ending there)."""
    c = content.sign if content is not None else SIGN_UNKNOWN
    w = widths_sign(residue, k)
    if c != SIGN_UNKNOWN:
        sign, reader = c, _sign.READER
    elif w != SIGN_UNKNOWN:
        sign, reader = w, 'widths'
    else:
        sign, reader = SIGN_UNKNOWN, 'none'
    end_cells = content.end_cells if (sign == SIGN_GAIN and c == SIGN_GAIN) else 1
    return sign, reader, (residue if sign >= 0 else k - residue), end_cells


def _confidence(sign, content):
    """the content's share of segments for the decided sign where the content read it, else None."""
    if content is not None and sign != SIGN_UNKNOWN and content.sign == sign:
        return float(content.confidence)
    return None


# ----------------------------------------------------------------------------- the records
def _line(i, d, axis, n_field, k, content=None):
    sign, reader, dots, end_cells = line_sign(d['dots_residue'], k, content)
    joint_on = bool(d.get('why') == P.WHY_LINE_WITH_JOINT)
    pts = np.array([[float(c), float(e)] for c, e in zip(d['bc'], d['end_smooth'])], np.float64).reshape(-1, 2)
    raw = np.array([[float(c), float(e)] for c, e in zip(d['bc'], d['ends'])], np.float64).reshape(-1, 2)
    if sign == SIGN_GAIN:
        # the measured END is the loss reading's (the thinned cell of k - r dots before it); the
        # fattened cell of k + d dots ends one cell later (the fixtures: -1.00 cell on every repeated
        # line, k = 2 and 3, before this shift), or at it where the content read it so
        pts[:, 1] += d['p_seg'] * end_cells; raw[:, 1] += d['p_seg'] * end_cells
    stats = dict(id=i, end_reading='gain' if sign == SIGN_GAIN else 'loss',
                 Q_median=d['Q_med'], Q2_median=d.get('Q2_med'), bands_found=d['n_meas'],
                 bands_total=n_field, support_pooled=d['support_pooled'], fit_rms_px=d['end_rms'],
                 u_px=d['u'], pos_median_px=d['pos_med'], pos_mad_px=d['pos_mad'], frame=d.get('frame'),
                 mad_lattice_px=d.get('mad_lattice'), mad_scan_px=d.get('mad_scan'),
                 step_class=d.get('step_class'), joint_on_it=joint_on,
                 sign_confidence=_confidence(sign, content),
                 sign_content=content.as_dict() if content is not None else None)
    return StepLine(axis=axis, polyline=pts, polyline_raw=raw, residue=int(d['dots_residue']), dots=int(dots),
                    sign=int(sign), sign_reader=reader, kind=KIND_LINE_JOINT if joint_on else KIND_LINE,
                    confidence=d['support'], step_px=d['J_med'], step_sd_px=d['J_mad'], pitch_px=d['p_seg'],
                    stats=stats)


def joint_record(i, m, R, k):
    """blind.py's `joint_rec`: the version-2 joint record, with the step-like test per residue."""
    loss = m['J_med']
    r = dot_residue(loss, R['J_drop'], k)
    return dict(k=i, x_px=m['pos_med'], x_mad_px=m['pos_mad'], loss_px=loss, loss_sd_px=m['J_mad'],
                width_px=int(round(loss)), bands=m['n_meas'], bands_total=R['n_field'], support=m['support'],
                support_pooled=m['support_pooled'], bands_pooled_z=m['n_z'], Q_median=m['Q_med'], Q2_median=m.get('Q2_med'),
                origin=m.get('origin'), mad_scan_px=m.get('mad_scan'),
                step_like_dropped_dot=bool(abs(loss - r * R['J_drop']) <= max(P.STEP_FLOOR_PX, P.STEP_SPREAD_MULT * R['J_spread'])),
                points=[[float(c), float(e)] for c, e in zip(m['bc'], m['ends'])])


def _joint(rec, axis, p_dev, content=None):
    stats = {key: rec[key] for key in ('k', 'bands', 'bands_total', 'support_pooled', 'bands_pooled_z',
                                       'Q_median', 'Q2_median', 'mad_scan_px', 'step_like_dropped_dot')}
    sign = content.sign if content is not None else SIGN_UNKNOWN
    reader = _sign.READER if sign != SIGN_UNKNOWN else 'none'
    stats.update(sign_confidence=_confidence(sign, content),
                 sign_content=content.as_dict() if content is not None else None)
    return Joint(axis=axis, position_px=rec['x_px'], position_mad_px=rec['x_mad_px'], size_px=rec['loss_px'],
                 size_sd_px=rec['loss_sd_px'], width_px=rec['width_px'], size_if_doubled_px=rec['loss_px'] - p_dev,
                 sign=sign, sign_reader=reader,
                 origin=rec['origin'], kind=KIND_JOINT, confidence=rec['support'],
                 polyline=np.array(rec['points'], np.float64).reshape(-1, 2), stats=stats)


def joints_lattice(jl):
    """the spacing the taken joints lie on, fitted from the median spacing between them, not
    assumed (blind.py `lines_json`); {} with fewer than two."""
    if len(jl) < 2:
        return {}
    xs = np.array(sorted(r['x_px'] for r in jl))
    s0 = float(np.median(np.diff(xs)))                   # the base spacing (joints may be missing between)
    kk = np.round((xs - xs[0]) / s0)
    sp = np.polyfit(kk, xs, 1)
    return dict(spacing_px=float(sp[0]), offset_px=float(sp[1]), rms_px=float(np.sqrt(np.mean((xs - np.polyval(sp, kk)) ** 2))),
                k=kk.astype(int).tolist(), base_spacing_px=s0)


def _weak(m):
    return dict(pos_px=m.get('pos_med', m.get('u')), loss_px=m.get('J_med'), bands=m['n_meas'],
                bands_step_in_z=m['n_meas'] - m.get('n_z_only', 0), support_pooled=m.get('support_pooled'),
                why=m.get('why', 'too few bands measured'))


def _other(o):
    return dict(u_px=o['u'], support_pooled=o['support_pooled'], bands_measured=o['n_meas'],
                step_px=o.get('J_med'), frame=o.get('frame'), step_class=o.get('step_class'), why=o.get('why'),
                end_rms_px=o.get('end_rms'), points_raw=[[float(c), float(e)] for c, e in zip(o.get('bc', []), o.get('ends', []))])


def _shift(R, axis, origin_yx):
    """R's positions moved from the arrays' px into native px (a region's corner origin_yx)."""
    oy, ox = origin_yx
    along, cross = (oy, ox) if axis == 'rows' else (ox, oy)
    for m in R['drops'] + R['other'] + R['joints'] + R['joints_weak']:
        for key in ('ends', 'end_smooth', 'pos'):
            if key in m:
                m[key] = m[key] + along
        for key in ('u', 'pos_med'):
            if key in m:
                m[key] = m[key] + along
        if 'bc' in m:
            m['bc'] = m['bc'] + cross
    R['field_px'] = [R['field_px'][0] + along, R['field_px'][1] + along]


def _empty_axis(axis, reason, notes):
    return AxisProfile(axis=axis, measured=False, reason=reason, device_pitch_px=NAN, device_pitch_segments_px=NAN,
                       device_pitch_lines_px=NAN, line_pitch_px=NAN, mirror_ratio=NAN, net_offset=NAN,
                       net_expected=NAN, net_sign=SIGN_UNKNOWN, net_reason=reason, dot_step_px=NAN,
                       dot_step_spread_px=NAN, dot_tolerance_px=NAN, field_px=(NAN, NAN), n_bands=0, n_field=0,
                       strong_tracks=0, displacement_field='', tilt_field_residual_px=NAN, pass1_pitches=(),
                       pass1_line_pitches=(), pass1_mirror_ratios=(), lines=(), joints=(), joints_lattice={},
                       unclassified=(), other=(), notes=tuple(notes))


def gated_axis(axis_prof, rec):
    """An axis pass 2 analysed whose pass-1 verdict (`_axis.suspect_axis`) is no schedule: its
    lines dropped and its joints kept (the scanner's, read whether or not the print drops lines),
    the verdict in the notes."""
    notes = tuple(axis_prof.notes) + (f'{axis_prof.axis}: {rec["reason"]}; no line written, '
                                      f'{len(axis_prof.joints)} joints read',)
    return dataclasses.replace(axis_prof, lines=(), notes=notes)


def pass1_axis(rec, axis, notes):
    """An axis pass 1 measured and the schedule gate left without a schedule, on which pass 2
    measured nothing (`analyse_axis` unmeasured): written from pass 1 alone, measured, no line and
    no joint, pass 1's pitches kept, the verdict in the notes (`notes`, pass 2's own, then the
    verdict's), so an axis whose joints cannot be read keeps the record it has with no joint to
    read."""
    notes = tuple(notes) + (f'{axis}: {rec["reason"]}; no line written, no joint read',)
    f0 = float(np.median(rec['f0_bands'])) if rec['f0_bands'] else NAN
    mirror = float(np.median(rec['mirror_bands'])) if rec['mirror_bands'] else NAN
    return dataclasses.replace(
        _empty_axis(axis, '', notes), measured=True, device_pitch_px=rec['pitch'], line_pitch_px=f0,
        mirror_ratio=mirror, net_offset=f0 / rec['pitch'] - 1, net_reason=rec['reason'],
        pass1_pitches=tuple(rec['pitch_bands']), pass1_line_pitches=tuple(rec['f0_bands']),
        pass1_mirror_ratios=tuple(rec['mirror_bands']))


def content_readings(planes, R, axis, k):
    """the content's reading (`_sign`) of every dropped line and every joint of an axis, keyed by the
    record's id, from the planes in the arrays' own px (before a region's origin is added); a joint
    whose loss rounds to under a px (not taken, `axis_profile`) is not read."""
    out = {}
    for d in R['drops']:
        out[id(d)] = _sign.read_line(planes, axis, d['bc'], d['end_smooth'], d['dots_residue'], k, d['p_seg'])
    for m in R['joints']:
        if int(round(m['J_med'])) >= P.JOINT_MIN_WIDTH_PX:
            out[id(m)] = _sign.read_joint(planes, axis, m['pos_med'], m['bc'], m['ends'], m['J_med'],
                                          R['pitch'])
    return out


def axis_profile(R, axis, k, W_along, origin_yx=(0, 0), planes=None):
    """the axis's records from analyse_axis's result (blind.py `lines_json`'s computation); with
    `planes` (the arrays analyse_axis read) the content reads every line's and joint's sign."""
    if not R['measured']:
        return _empty_axis(axis, R['reason'], R['notes'])
    content = content_readings(planes, R, axis, k) if planes is not None else {}
    if tuple(origin_yx) != (0, 0):
        _shift(R, axis, origin_yx)
    drops = sorted(R['drops'], key=lambda d: d['u'])
    segs = np.array([d['p_seg'] for d in R['drops']]) if R['drops'] else np.array([R['pitch']])
    p_seg = float(np.median(segs))
    p_lines = pitch_from_lines(R['drops'], p_seg, k) if len(R['drops']) >= 2 else p_seg
    net, net_reason, offset, expected, mirror, p_line = net_reading(
        R, k, [d['dots_residue'] for d in drops], W_along)
    lines = tuple(_line(i, d, axis, R['n_field'], k, content.get(id(d))) for i, d in enumerate(drops))
    jsorted = sorted(R['joints'], key=lambda m: m['pos_med'])
    jc = [joint_record(i, m, R, k) for i, m in enumerate(jsorted)]
    jcontent = {j['k']: content.get(id(m)) for j, m in zip(jc, jsorted)}
    jl = [j for j in jc if j['width_px'] >= P.JOINT_MIN_WIDTH_PX]
    unclassified = tuple([dict(j, why='loss under half a px') for j in jc if j['width_px'] < P.JOINT_MIN_WIDTH_PX] +
                         [_weak(m) for m in R['joints_weak']])
    return AxisProfile(axis=axis, measured=True, reason='', device_pitch_px=R['pitch'],
                       device_pitch_segments_px=p_seg, device_pitch_lines_px=p_lines, line_pitch_px=p_line,
                       mirror_ratio=mirror, net_offset=offset, net_expected=expected, net_sign=net,
                       net_reason=net_reason, dot_step_px=R['J_drop'], dot_step_spread_px=R['J_spread'],
                       dot_tolerance_px=R['tolJ'], field_px=(R['field_px'][0], R['field_px'][1]),
                       n_bands=len(R['bands']), n_field=R['n_field'], strong_tracks=R['strong_n'],
                       displacement_field=R['D_source'], tilt_field_residual_px=R['tilt_field_residual_px'],
                       pass1_pitches=tuple(R['pitch_bands']), pass1_line_pitches=tuple(R['f0_bands']),
                       pass1_mirror_ratios=tuple(R['mirror_bands']), lines=lines,
                       joints=tuple(_joint(j, axis, R['pitch'], jcontent[j['k']]) for j in jl),
                       joints_lattice=joints_lattice(jl),
                       unclassified=unclassified, other=tuple(_other(o) for o in R['other']),
                       notes=tuple(R['notes']))


# ----------------------------------------------------------------------------- the public door
def measure_profile(planes: Sequence[np.ndarray], k: int, *, origin_yx: tuple[int, int] = (0, 0),
                    band_cells: int = P.BAND_CELLS, step_cells: int = P.STEP_CELLS,
                    schedule_only: bool = False, workers: int = 1) -> StepProfile:
    """The step profile of one capture from its native planes alone.

    By default every axis pass 1 measures is analysed in full.  The schedule gate (`_params`, "the
    schedule gate"; STEP-TERMS-PLAN section 1, 2026-11-23): `schedule_only` keeps the lines only on
    the axes whose verdict is a schedule; every axis pass 1 measures is analysed as by default
    (pass 1 read once and handed on), so its joints and, on an axis with a schedule, its lines are
    the default's to the bit, an axis with no schedule written with no line and its joints
    (`gated_axis`; the owner, 2026-11-27: the scanner's joints are read whether or not the print
    drops lines), or, where its pass 2 measures nothing, from pass 1 alone with no joint
    (`pass1_axis`), pass 1's refusals as by default, and the records in the profile's `suspicion`.

    `planes`: the capture's native planes as 2-D arrays of one shape, in the survey's order
    (`native_view`: r, g, b for colour, the first the reference the others are aligned to; one
    plane for a grey capture); memory maps are read band by band.  `k`: the dots per cell along an
    axis, from the format row (`color_sites.cell_dots_of`).  No dpi and no line list enter.
    `workers`: the threads each pass's bands run on (`_band.run_bands`; 1, the default, runs them
    one after the other); it changes nothing the profile holds and is not in its `params`.
    `origin_yx`: the arrays' corner in the capture's native px (a region's
    crop), added to every position written."""
    planes = tuple(planes)
    params = dict(channel='rgb' if len(planes) == 3 else 'grey' if len(planes) == 1 else f'{len(planes)} planes',
                  band_cells=band_cells, step_cells=step_cells, k=k, thr=P.THR_Z, thr_k=P.THR_ZK,
                  min_support=P.MIN_SUPPORT_DROP, min_measured=P.MIN_MEASURED)
    if not planes:
        raise ValueError('measure_profile: no plane given')
    shape = tuple(int(v) for v in planes[0].shape)
    if any(pl.ndim != 2 or tuple(pl.shape) != shape for pl in planes):
        raise ValueError(f'measure_profile: the planes must be 2-D of one shape, got '
                         f'{[tuple(pl.shape) for pl in planes]}')
    if isinstance(k, bool) or int(k) != k or k < 1:
        raise ValueError(f'measure_profile: k = {k!r} is not a whole number of dots per cell')
    k = int(k)
    if k == 1:
        why = 'k = 1: a dropped dot line removes a whole cell, which steps no lattice phase'
        return StepProfile(k=k, shape_hw=shape, origin_yx=(int(origin_yx[0]), int(origin_yx[1])),
                           n_planes=len(planes), measured=False, reason=why, rows=_empty_axis('rows', why, ()),
                           cols=_empty_axis('cols', why, ()), params=params)
    axes = {}
    suspicion = {}
    for axis in AXES:
        W_along = shape[0] if axis == 'rows' else shape[1]
        if not schedule_only:
            R = analyse_axis(planes, axis, k, band_cells=band_cells, step_cells=step_cells,
                             workers=workers)
            axes[axis] = axis_profile(R, axis, k, W_along, origin_yx, planes)
            continue
        rec = dict(suspect_axis(planes, axis, k, workers=workers), strong_dropped_tracks=None)
        if rec['verdict'] == VERDICT_REFUSED:
            axes[axis] = _empty_axis(axis, rec['reason'], rec['notes'])
        else:
            R = analyse_axis(planes, axis, k, band_cells=band_cells, step_cells=step_cells, pass1=rec,
                             workers=workers)
            rec['strong_dropped_tracks'] = R.get('strong_drops_n') if R['measured'] else None
            axes[axis] = axis_profile(R, axis, k, W_along, origin_yx, planes)
            if rec['verdict'] != VERDICT_SCHEDULE:
                axes[axis] = (gated_axis(axes[axis], rec) if axes[axis].measured
                              else pass1_axis(rec, axis, axes[axis].notes))
        suspicion[axis] = rec
    bad = [f'{a}: {axes[a].reason}' for a in AXES if not axes[a].measured]
    return StepProfile(k=k, shape_hw=shape, origin_yx=(int(origin_yx[0]), int(origin_yx[1])),
                       n_planes=len(planes), measured=not bad, reason='; '.join(bad),
                       rows=axes['rows'], cols=axes['cols'], params=params, suspicion=suspicion)
