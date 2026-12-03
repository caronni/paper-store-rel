"""One axis of the step detector: pass 1, pass 2, the pools, the measurement and the classes.

Ported from `measure/e049_blind_steps/blind.py` (`measure_at`, `measure_line`, `analyse_axis`,
`pitch_from_lines`) with the arithmetic kept for k = 2.  Generalised where STEP-TERMS-PLAN.md
(section 1, section 10 row F5) says:

- k, the dots per cell, is an input (blind.py fixed it at 2).  The squared profile of the
  measurement becomes the k-th power (`_signal.powk`); one dot is p / k (blind.py: p / 2); a step
  is classified against the nearest WHOLE number of dots r in 1 .. k - 1, its residue
  (`dot_residue`; blind.py: against one dot); the tolerances are written per dot; the gap of the
  line pitch is n p + (k - r) p / k (blind.py: n p + p / 2).  Each expression reduces to
  blind.py's operation for operation at k = 2, so page 7 reproduces to the bit.
- No clock: blind.py's progress lines are kept, without their times, as `notes`.
- The joints of BOTH axes are measured as blind.py measured them (it measured the row axis's
  too and wrote them as unclassified); the classes are assigned in `_profile`.
"""
from __future__ import annotations

import numpy as np

from . import _params as P
from ._band import band_extent, run_bands
from ._signal import TAU, boxsum, nearest_boundary, powk, segment_lattice
from ._tracks import (TiltDisplacement, TrackDisplacement, link_tracks, pooled_lines,
                      robust_smooth, strong_tracks)


# ----------------------------------------------------------------------------- dots and residues
def residues_of_cell(J, pitch, k):
    """the whole number of dots r in 1 .. k - 1 nearest each step J (px) at one dot = pitch / k;
    1 where J is not finite.  For k = 2 every residue is 1."""
    J = np.asarray(J, float)
    r = np.clip(np.round(np.where(np.isfinite(J), J, 0.0) * k / pitch), 1, k - 1)
    return np.where(np.isfinite(J), r, 1).astype(np.int64)


def dot_residue(J, J_dot, k):
    """the whole number of dots r in 1 .. k - 1 nearest the step J at the measured dot step J_dot."""
    if not np.isfinite(J) or not np.isfinite(J_dot) or J_dot <= 0:
        return 1
    return int(np.clip(np.round(J / J_dot), 1, k - 1))


def dot_step(Js, pitch, k):
    """the one-dot step and its spread from a set of steps of whole dots: each step divided by its
    residue, the median; the spread about the residues' multiples (blind.py: the median and MAD of
    the steps, which is this at k = 2)."""
    Js = np.asarray(Js, float)
    rs = residues_of_cell(Js, pitch, k)
    J_dot = float(np.median(Js / rs))
    return J_dot, float(1.4826 * np.median(np.abs(Js - rs * J_dot)))


# ----------------------------------------------------------------------------- the measurement
def measure_at(r, x_e, others, pitch, k, L_cells=P.MEASURE_WINDOW_CELLS,
               search_cells=P.MEASURE_SEARCH_CELLS, guard_cells=P.MEASURE_GUARD_CELLS,
               seg_cells=P.MEASURE_SEGMENT_CELLS):
    """the step of one band at an expected position x_e (px): the split within +-search_cells of
    x_e that maximises |sum left| + |sum right| over L_cells on each side (bounded by the nearest
    other line and the field), its coherence loss Q, and the lattice before and after it from the
    segments' own fits: START, END, J.  `others`: the other lines' positions in this band (px)."""
    z = r['z']; b = r['b']; f = r['f']; lo, hi = r['field_bins']
    s0 = int(round(x_e / b - 0.5))
    others = np.asarray(others, float)
    left = others[others < x_e]; right = others[others > x_e]
    g = int(round(guard_cells * pitch / b))
    lo_b = max(lo, int((left.max() / b)) + g) if left.size else lo
    hi_b = min(hi, int((right.min() / b)) - g) if right.size else hi
    if hi_b - lo_b < 4 * g or s0 <= lo_b or s0 >= hi_b:
        return None
    c = np.concatenate([[0], np.cumsum(z)])
    L = int(round(L_cells * pitch / b)); w = int(round(search_cells * pitch / b))
    ss = np.arange(max(lo_b + 2, s0 - w), min(hi_b - 2, s0 + w) + 1)
    if ss.size == 0:
        return None
    A = c[ss] - c[np.maximum(ss - L, lo_b)]; B = c[np.minimum(ss + L, hi_b)] - c[ss]
    val = np.abs(A) + np.abs(B)
    # the same split statistic on z^k (boxed over a cell, amplitude kept linear): a dropped dot
    # vanishes there, a joint stays, and a joint lying on a dropped line shows only there
    n1 = max(1, int(round(pitch / b)))
    zw = boxsum(z, n1)
    z2 = powk(zw, k)
    c2 = np.concatenate([[0], np.cumsum(z2)])
    L2 = int(round(P.MEASURE_ZK_WINDOW_FACTOR * L_cells * pitch / b))
    A2 = c2[ss] - c2[np.maximum(ss - L2, lo_b)]; B2 = c2[np.minimum(ss + L2, hi_b)] - c2[ss]
    val2 = np.abs(A2) + np.abs(B2)
    Qs = 1 - np.abs(A + B) / np.maximum(val, 1e-12)
    Q2s = 1 - np.abs(A2 + B2) / np.maximum(val2, 1e-12)
    # the split: the largest coherent sum in z; where z shows no step (a joint on a dropped line)
    # the largest in z^k
    j = int(np.argmax(val))
    if Qs[j] < P.Q_MIN and np.max(Q2s) >= P.Q2_MIN:
        j = int(np.argmax(val2))
    sb = int(ss[j])
    Q = float(Qs[j]); Q2 = float(Q2s[j])
    xs = (sb + 0.5) * b
    seg = int(round(seg_cells * pitch / b))
    a0 = max(lo_b, sb - g - seg); a1 = sb - g; e0 = sb + g; e1 = min(hi_b, sb + g + seg)
    SB = segment_lattice(z, b, f, a0, a1, xs, pitch); SA = segment_lattice(z, b, f, e0, e1, xs, pitch)
    amp_ref = r['plateau'] / max(1.0, P.FIELD_BOX_CELLS * pitch / b)    # the field's amplitude per bin
    rec = dict(pos=xs, Q=Q, Q2=Q2, ampA=float(abs(A[j])) / max(1, min(L, sb - lo_b)), ampB=float(abs(B[j])) / max(1, min(L, hi_b - sb)),
               amp_ref=float(amp_ref))
    if SB is None or SA is None:
        rec.update(start=None, end=None, J=None)
        return rec
    end = float(nearest_boundary(SA[0], pitch, xs + pitch * P.END_PAST_SPLIT_CELLS))
    start = float(nearest_boundary(SB[0], pitch, end - pitch * P.START_BEFORE_END_CELLS))
    rec.update(start=start, end=end, J=float(pitch - (end - start)), pA=SB[1], pB=SA[1])
    return rec


def measure_line(bres, pitch, k, expected, others_fn, q_min=P.Q_MIN):
    """one line measured in every band at its expected position; expected(band) -> px or None,
    others_fn(band) -> the other lines' px there.  Returns the line's per-band arrays and stats."""
    bands = []; recs = []
    for bi, r in enumerate(bres):
        if r.get('empty'):
            continue
        x_e = expected(bi)
        if x_e is None:
            continue
        m = measure_at(r, x_e, others_fn(bi), pitch, k)
        if m is None or m['end'] is None:
            continue
        if m['Q'] < q_min and m['Q2'] < P.Q2_MIN:
            continue
        if min(m['ampA'], m['ampB']) < P.AMP_GUARD * m['amp_ref']:
            continue
        bands.append(bi); recs.append(m)
    bands = np.array(bands, np.int64)
    if bands.size == 0:
        return dict(bands=bands, n_meas=0)
    pos = np.array([m['pos'] for m in recs]); ends = np.array([m['end'] for m in recs]); J = np.array([m['J'] for m in recs])
    # each band's own START and END as measured, before the slips below are moved (the thinned cell
    # a joint lies in, read by `analyse_axis` for a joint the END slope placed; nothing else reads them)
    cell_raw = (np.array([m['start'] for m in recs]), ends.copy())
    # END is snapped to a lattice boundary near the split; where the split's noise exceeds half a cell
    # the snap lands a whole cell off.  Each band's END is moved by whole cells to within half a cell
    # of the line's expected position plus the line's own offset from it (a circular median), so that
    # the smoothing sees the line and not the slips.
    ref = np.array([expected(b) for b in bands], float)
    dref = ends - ref
    off = (float(np.angle(np.exp(1j * TAU * dref / pitch).sum())) * pitch / TAU)
    ends = ends + pitch * np.round((ref + off - ends) / pitch)
    # J is measured modulo one cell (START is the boundary nearest END - p/2, so END - START lies in
    # [0, p]); a step near a whole cell (a joint on a dropped line, a dot plus the loss) wraps in
    # some bands.  Each band's J is unwrapped to within half a cell of the line's circular mean
    # before the median.
    ang = TAU * J / pitch
    mean_J = (float(np.angle(np.exp(1j * ang).sum())) * pitch / TAU) % pitch      # in [0, p)
    J = J + pitch * np.round((mean_J - J) / pitch)
    Qs = np.array([m['Q'] for m in recs]); Q2s = np.array([m['Q2'] for m in recs]); bc = np.array([bres[b]['centre'] for b in bands])
    pA = np.array([m['pA'] for m in recs]); pB = np.array([m['pB'] for m in recs])
    sm, rms = robust_smooth(bc, ends) if bands.size >= 3 else (ends.copy(), float('nan'))
    return dict(bands=bands, bc=bc, pos=pos, ends=ends, end_smooth=sm, end_rms=rms, J=J, Q=Qs, pA=pA, pB=pB,
                cell_raw=cell_raw,
                n_meas=int(bands.size), J_med=float(np.median(J)), J_mad=float(1.4826 * np.median(np.abs(J - np.median(J)))),
                pos_med=float(np.median(pos)), pos_mad=float(1.4826 * np.median(np.abs(pos - np.median(pos)))),
                Q_med=float(np.median(Qs)), Q2_med=float(np.median(Q2s)), n_z_only=int((Qs < q_min).sum()),
                p_seg=float(np.median(np.r_[pA, pB])))


# ----------------------------------------------------------------------------- the frame from the END slope
def end_slope(m):
    """the least-squares slope of a measured line's END polyline (its smoothed ENDs against the
    bands' centres): px along per px across; NaN with fewer than two bands."""
    if m.get('n_meas', 0) < 2:
        return float('nan')
    return float(np.polyfit(np.asarray(m['bc'], float), np.asarray(m['end_smooth'], float), 1)[0])


def slope_frames(cands, pitch, n_ref=P.FRAME_SLOPE_NEIGHBOURS, min_drift=P.FRAME_SLOPE_MIN_DRIFT_CELLS,
                 max_ratio=P.FRAME_SLOPE_SCAN_MAX_RATIO):
    """the frame from the END slope (`_params`, FRAME_SLOPE_*) of every candidate in `cands` (the
    measured lattice-frame candidates, each a dict that gets the keys): 'end_slope'; 'lattice_slope',
    the median END slope of its n_ref nearest other candidates by position (n_ref / 2 a side where
    they stand, the nearest of the rest beyond an end); 'lattice_drift_cells', that slope over the
    line's across extent in cells; and 'frame_slope', 'scan' where the drift reaches min_drift and
    the END slope is at most max_ratio of the lattice's, else None (the slope cannot tell, or the
    line follows the lattice: FRAME_RATIO's reading stands).  None of them changes another key."""
    ok = [m for m in cands if np.isfinite(m.setdefault('end_slope', end_slope(m)))]
    order = sorted(ok, key=lambda m: m['pos_med'])
    for i, m in enumerate(order):
        half = n_ref // 2
        nb = order[max(0, i - half):i] + order[i + 1:i + 1 + half]
        if len(nb) < n_ref:
            rest = sorted((o for o in order if o is not m and not any(o is q for q in nb)),
                          key=lambda o: abs(o['pos_med'] - m['pos_med']))
            nb += rest[:n_ref - len(nb)]
        if not nb:
            m.update(lattice_slope=float('nan'), lattice_drift_cells=0.0, frame_slope=None)
            continue
        ref = float(np.median([o['end_slope'] for o in nb]))
        drift = abs(ref) * float(np.ptp(m['bc'])) / pitch
        straight = drift >= min_drift and abs(m['end_slope']) <= max_ratio * abs(ref)
        m.update(lattice_slope=ref, lattice_drift_cells=drift, frame_slope='scan' if straight else None)
    for m in cands:
        if 'frame_slope' not in m:
            m.update(lattice_slope=float('nan'), lattice_drift_cells=0.0, frame_slope=None)
    return cands


# ----------------------------------------------------------------------------- one axis
def _unmeasured(axis, why, notes):
    notes.append(f'{axis}: not measured: {why}')
    return dict(axis=axis, measured=False, reason=why, notes=notes)


VERDICT_SCHEDULE = 'schedule'
VERDICT_NONE = 'no schedule'
VERDICT_REFUSED = 'refused'
VERDICT_UNCONFIRMED = 'unconfirmed'


def _spread(x):
    x = np.asarray(x, float)
    return float(1.4826 * np.median(np.abs(x - np.median(x)))) if x.size else float('nan')


def refused_record(axis, why):
    """suspect_axis's record of an axis pass 1 does not read: verdict VERDICT_REFUSED, reason
    `why`, every value NaN or empty (the one template, also measure_profile's for k = 1)."""
    nan = float('nan')
    return dict(axis=axis, verdict=VERDICT_REFUSED, measured=False, reason=why, ratios=(),
                ratio_median=nan, ratio_mad=nan, shift_median=nan, shift_mad=nan, folded=False,
                pitch=nan, contrast=nan, departure=nan, bands=0, sheared=False,
                pitch_bands=[], f0_bands=[], mirror_bands=[], notes=[])


def suspect_axis(planes, axis, k, thr=P.THR_Z, thr_k=P.THR_ZK, workers: int = 1):
    """pass 1 alone, and its verdict on a schedule (`_params`, "the schedule gate").

    Exactly analyse_axis's pass 1 (which calls this): the PASS1_BANDS bands of PASS1_BAND_PX px,
    the shear decision, the device pitch's range and the two bounds of pass 1.  Returns a record:
    `verdict` VERDICT_REFUSED with pass 1's `reason` where pass 1 refuses the axis; else
    VERDICT_SCHEDULE where |ratio_median - 1| >= SCHEDULE_MIN_DEPARTURE and ratio_mad <=
    SCHEDULE_MAX_MAD, VERDICT_NONE otherwise, its reason saying which.  `ratios` are the full
    bands' f0_blind_pitch / pitch, `ratio_mad` 1.4826 x their median absolute deviation; `pitch`
    the device pitch (the bands' median); `shift_median`, `shift_mad` the numbers the verdict is
    read on (`_params`, "the schedule gate"): for k = 2 the median and spread of the folded ratios
    |ratio - 1| (the plain line is the mean lattice's or its mirror's band by band, ratios 1 + e or
    1 - e, which the fold makes one value), for k >= 3 |ratio_median - 1| and ratio_mad unfolded
    (no mirror line; folding there would turn a clean axis's symmetric scatter into a shift);
    `folded` says which; `contrast` and `departure` pass 1's two bounded
    statistics; `pitch_bands`, `f0_bands`, `mirror_bands` the bands' own; `notes` the notes pass
    1 writes (analyse_axis carries them on).  Values not read before a refusal are NaN or empty.
    `workers`: the threads its bands run on (`_band.run_bands`), which change no record."""
    rec = refused_record(axis, '')
    rec['folded'] = k == 2
    notes = rec['notes']

    def refused(why):
        notes.append(f'{axis}: not measured: {why}')
        rec.update(reason=why)
        return rec
    H = planes[0].shape[0] if axis == 'cols' else planes[0].shape[1]
    W = planes[0].shape[1] if axis == 'cols' else planes[0].shape[0]
    if H < P.PASS1_BAND_PX or W < P.PASS1_BAND_PX:
        return refused(f'the capture ({H} x {W} px across x along) is smaller than a '
                       f'pass-1 band ({P.PASS1_BAND_PX} px)')
    sub = [(int(s), int(s) + P.PASS1_BAND_PX) for s in np.linspace(0, H - P.PASS1_BAND_PX, P.PASS1_BANDS)]
    r1 = run_bands(planes, axis, sub, k, None, thr, thr_k, workers=workers)
    full = [r for r in r1 if not r.get('empty')]
    if not full:
        return refused('no pass-1 band holds a lattice field')
    # the pass-1 shear (`_params`, "the pass-1 shear"): where the median band's lattice drifts half
    # a cell or more across it, every band is read again with its plain spectrum sheared by its own
    # tilt, and the sheared reading replaces the straight one where its median band finds the line
    # (PASS1_MIN_CONTRAST); under that drift, or where the sheared pass finds no line either (paper
    # noise, whose tilts are anything), the straight pass stands as it was read, refusal and all.
    # A band that reads no tilt-free tilt counts as not drifting (no evidence of a drift).
    drifts = [r['pass1_tilt_free']['drift_cells'] if r.get('pass1_tilt_free') else 0.0 for r in full]
    drift = float(np.median(drifts))
    if drift >= P.PASS1_SHEAR_MIN_DRIFT_CELLS:
        r1s = run_bands(planes, axis, sub, k, None, thr, thr_k, shear=True, workers=workers)
        full_s = [r for r in r1s if not r.get('empty')]
        contrast_s = float(np.median([r['f0_contrast'] for r in full_s])) if full_s else 0.0
        if contrast_s >= P.PASS1_MIN_CONTRAST:
            r1, full = r1s, full_s
            rec['sheared'] = True
            notes.append(f'{axis}: pass 1 sheared: the median band\'s lattice drifts {drift:.2f} cells across '
                         f'its {P.PASS1_BAND_PX} px at its tilt-free tilt, at least '
                         f'{P.PASS1_SHEAR_MIN_DRIFT_CELLS:g}; {sum(1 for r in full if r.get("pass1_sheared"))} of '
                         f'{len(sub)} bands read sheared, the median band\'s line {contrast_s:.1f} times its '
                         'spectrum\'s median')
    pitches = np.array([r['pitch'] for r in full])
    f0s = np.array([r['f0_blind_pitch'] for r in full])
    mirrors = np.array([r['mirror_ratio'] for r in full])
    p_glob = float(np.median(pitches))
    ratios = f0s / pitches
    rec.update(bands=len(full), pitch=p_glob, pitch_bands=pitches.tolist(), f0_bands=f0s.tolist(),
               mirror_bands=mirrors.tolist(), ratios=tuple(float(v) for v in ratios),
               ratio_median=float(np.median(ratios)), ratio_mad=_spread(ratios))
    if rec['folded']:
        rec.update(shift_median=float(np.median(np.abs(ratios - 1))), shift_mad=_spread(np.abs(ratios - 1)))
    else:
        rec.update(shift_median=abs(rec['ratio_median'] - 1), shift_mad=rec['ratio_mad'])
    notes.append(f'{axis}: pass 1 on {len(sub)} bands: blind f0 pitch median {np.median(f0s):.4f}, '
                 f'device pitch median {p_glob:.4f} (MAD {1.4826 * np.median(np.abs(pitches - p_glob)):.4f})')
    if not (P.F0_PITCH_MIN_PX <= p_glob <= P.F0_PITCH_MAX_PX):
        return refused(f'device pitch {p_glob:.3f} px outside the detector\'s range '
                       f'[{P.F0_PITCH_MIN_PX}, {P.F0_PITCH_MAX_PX}] px')
    # the two bounds of pass 1 (`_params`, "the bounds of pass 1"): no lattice line, and a k-th
    # power profile that does not hold the line's phase; read off the bands, they change nothing
    # on an axis that passes them
    contrast = float(np.median([r['f0_contrast'] for r in full]))
    rec['contrast'] = contrast
    if contrast < P.PASS1_MIN_CONTRAST:
        return refused(f'no lattice line: the plain line stands {contrast:.1f} times over '
                       f'its spectrum\'s median in the median pass-1 band, under '
                       f'{P.PASS1_MIN_CONTRAST:g}')
    departure = float(np.median(np.abs(pitches / f0s - 1)))
    rec['departure'] = departure
    if departure > P.PASS1_MAX_DEPARTURE:
        return refused(f'the k-th power profile does not hold the lattice\'s phase: its '
                       f'refinement left the plain line ({np.median(f0s):.3f} px) by '
                       f'{departure:.1%} in the median pass-1 band (to {p_glob:.3f} px), '
                       f'more than {P.PASS1_MAX_DEPARTURE:.0%}')
    shift, spread = rec['shift_median'], rec['shift_mad']
    rec['measured'] = True
    read = (f'the plain line departs from the device pitch by {shift:.4f} (spread {spread:.4f}, '
            f'ratio median {rec["ratio_median"]:.4f}) over {len(full)} pass-1 bands')
    if shift >= P.SCHEDULE_MIN_DEPARTURE and spread <= P.SCHEDULE_MAX_MAD:
        rec.update(verdict=VERDICT_SCHEDULE, reason=f'a schedule: {read}')
    else:
        why = (f'under {P.SCHEDULE_MIN_DEPARTURE:g}' if shift < P.SCHEDULE_MIN_DEPARTURE else
               f'the spread over {P.SCHEDULE_MAX_MAD:g}')
        rec.update(verdict=VERDICT_NONE, reason=f'no schedule: {read}, {why}')
    return rec


def analyse_axis(planes, axis, k, band_cells=P.BAND_CELLS, step_cells=P.STEP_CELLS,
                 thr=P.THR_Z, thr_k=P.THR_ZK, min_support_drop=P.MIN_SUPPORT_DROP,
                 min_support_joint=P.MIN_SUPPORT_JOINT, min_measured=P.MIN_MEASURED, q_min=P.Q_MIN,
                 pass1=None, workers: int = 1):
    """pass 1 (`suspect_axis`, or its record `pass1` where the caller read it already, with the
    same planes, axis, k, thr and thr_k): bands of 256 px estimate the pitch; pass 2 at the median
    pitch; strong tracks give the lattice's displacement field; pooled candidate lines in the
    lattice frame (dropped lines) and, of what is left, in the scan frame (joints); every candidate
    line measured again in every band at its expected position, and kept by that measurement.
    The schedule verdict decides nothing here: an axis pass 1 measures is analysed whatever it
    reads.  `workers`: the threads pass 1's and pass 2's bands run on (`_band.run_bands`); the
    rest runs on the caller's thread."""
    rec = suspect_axis(planes, axis, k, thr, thr_k, workers=workers) if pass1 is None else pass1
    notes = list(rec['notes'])
    if not rec['measured']:
        return dict(axis=axis, measured=False, reason=rec['reason'], notes=notes)
    H = planes[0].shape[0] if axis == 'cols' else planes[0].shape[1]
    pitches = np.array(rec['pitch_bands'])
    f0s = np.array(rec['f0_bands'])
    mirrors = np.array(rec['mirror_bands'])
    p_glob = rec['pitch']
    bands = band_extent(H, p_glob, band_cells, step_cells)
    bres = run_bands(planes, axis, bands, k, p_glob, thr, thr_k, workers=workers)
    n_field = sum(1 for r in bres if not r.get('empty'))
    notes.append(f'{axis}: pass 2 on {len(bands)} bands ({n_field} with field) at pitch {p_glob:.4f}')
    if n_field == 0:
        return _unmeasured(axis, 'no pass-2 band holds a lattice field', notes)
    tracks = link_tracks(bres, p_glob)
    strong = strong_tracks(tracks, bres, n_field)
    Js = np.array([s['J_med'] for s in strong])
    if Js.size:
        J_dot, J_spread = dot_step(Js, p_glob, k)
    else:
        J_dot, J_spread = p_glob / k, 0.1
    if Js.size < P.STEP_FROM_TRACKS_MIN:
        J_dot, J_spread = p_glob / k, max(J_spread, P.STEP_SPREAD_FLOOR_CELLS * p_glob)
    floor = max(P.STEP_FLOOR_PX, P.STEP_SPREAD_MULT * J_spread)
    strong_drops = [s for s in strong if abs(s['J_med'] - dot_residue(s['J_med'], J_dot, k) * J_dot) < floor]
    # the lattice's displacement field: from the strong tracks when there are enough of them (each
    # line's own bow, interpolated across the axis), else from the bands' tilts integrated down the
    # page (no tracking, but a drift of a few px)
    Dt = TiltDisplacement(bres)

    def agreement(F):
        a = []
        for st in strong_drops:
            bb = st['bands'][st['ok']]
            a.append(float(1.4826 * np.median(np.abs(st['smooth'] - st['x_med'] - np.array([F(st['x_med'], b) for b in bb])))))
        return float(np.median(a)) if a else float('nan')
    tilt_agree = agreement(Dt)
    if len(strong_drops) >= P.STRONG_FOR_FIELD:
        D = TrackDisplacement(strong_drops, len(bres)); D_source = f'{len(strong_drops)} strong tracks'
    else:
        D = Dt; D_source = 'the bands\' tilts integrated (too few strong tracks)'
    notes.append(f'{axis}: {len(tracks)} tracks, {len(strong)} strong, {len(strong_drops)} strong dropped lines '
                 f'(J {J_dot:.3f} +- {J_spread:.3f}); displacement field from {D_source}; the tilt-integrated field\'s '
                 f'residual against the strong tracks median {tilt_agree:.2f} px')
    # candidate dropped lines: pooled in the lattice frame
    pool_diag = {}
    lat = pooled_lines(bres, p_glob, lambda x, b: x - D(x, b), n_field, min_support_drop, with_k=False,
                       win_cells=P.POOL_WIN_LATTICE_CELLS, diag=pool_diag)
    us = np.array([l['u'] for l in lat])

    def exp_drop(i):
        return lambda bi: float(us[i] + D(us[i], bi))
    flo = float(np.median([r['field_px'][0] for r in bres if not r.get('empty')]))
    fhi = float(np.median([r['field_px'][1] for r in bres if not r.get('empty')]))
    measured = []
    for i, l in enumerate(lat):
        oth = lambda bi, i=i: np.array([us[j] + D(us[j], bi) for j in range(len(us)) if j != i])
        m = measure_line(bres, p_glob, k, exp_drop(i), oth, q_min=q_min)
        m.update(u=l['u'], support_pooled=l['support'], n_pooled=len(l['items']))
        m['support'] = m['n_meas'] / max(1, n_field)
        measured.append(m)
    # the frame from the END slope, of the candidates measured in enough bands (`slope_frames`)
    slope_frames([m for m in measured if m['n_meas'] >= min_measured * n_field], p_glob)
    # the dot step: from the strong tracks when there were enough, else from the measured lines
    # themselves (the majority are dropped lines), then the classes
    edge = P.EDGE_GUARD_CELLS * p_glob
    for rnd in range(2):
        tolJ = max(p_glob / (P.STEP_TOL_MIN_DOTS_DIVISOR * k),
                   min(P.STEP_TOL_SPREADS * J_spread, p_glob / (P.STEP_TOL_MAX_DOTS_DIVISOR * k)))
        more = max(tolJ, p_glob / (P.MORE_THAN_DOTS_DIVISOR * k))
        drops = []; other = []; merged = []; lat_joints = []
        for m in measured:
            if m['n_meas'] < min_measured * n_field:
                m['why'] = 'too few bands measured'; other.append(m); continue
            if m['pos_med'] < flo + edge or m['pos_med'] > fhi - edge:
                m['why'] = 'at the field edge'; other.append(m); continue
            if not np.isfinite(m['end_rms']) or m['end_rms'] > P.STRAIGHT_MAX_CELLS * p_glob:
                m['why'] = 'not a straight line (END residual over a fifth of a cell)'; other.append(m); continue
            # the frame: a dropped line follows the lattice (its positions about u + D scatter like
            # noise), a joint stays at one scan position (its positions about their median do)
            res_lat = m['pos'] - (m['u'] + np.array([D(m['u'], bi) for bi in m['bands']]))
            res_scan = m['pos'] - np.median(m['pos'])
            m['mad_lattice'] = float(1.4826 * np.median(np.abs(res_lat - np.median(res_lat))))
            m['mad_scan'] = float(1.4826 * np.median(np.abs(res_scan)))
            m['frame'] = ('lattice' if m['mad_lattice'] < P.FRAME_RATIO * m['mad_scan'] else
                          'scan' if m['mad_scan'] < P.FRAME_RATIO * m['mad_lattice'] else 'undecided')
            # a line straight in the scan frame while the lattice beside it tilts is the scanner's,
            # whatever the raw splits read (`slope_frames`); the raw splits' reading is kept beside
            if m.get('frame_slope') == 'scan' and m['frame'] != 'scan':
                m['frame_split'] = m['frame']; m['frame'] = 'scan'
            m['dots_residue'] = dot_residue(m['J_med'], J_dot, k)
            dJ = m['J_med'] - m['dots_residue'] * J_dot
            m['step_class'] = ('more than a dot' if dJ > more else
                               'less than a dot' if dJ < -tolJ else 'dot')
            if m['frame'] == 'scan' and m['step_class'] != 'more than a dot':
                m['why'] = 'fixed in the scan frame'; lat_joints.append(m)
            elif m['step_class'] == 'dot':
                m.pop('why', None); drops.append(m)
            elif m['step_class'] == 'more than a dot' and m['frame'] != 'scan':
                m['why'] = P.WHY_LINE_WITH_JOINT; merged.append(m); drops.append(m)
            else:
                m['why'] = 'step unlike a dropped dot'; other.append(m)
        if rnd == 0 and Js.size < P.STEP_FROM_TRACKS_MIN and len(drops) + len(other) >= P.STEP_FROM_TRACKS_MIN:
            cand = np.array([m['J_med'] for m in drops + other if np.isfinite(m.get('J_med', np.nan)) and 'why' not in m or m.get('why') == 'step unlike a dropped dot'])
            if cand.size >= P.STEP_FROM_TRACKS_MIN:
                J_dot, J_spread = dot_step(cand, p_glob, k)
                notes.append(f'{axis}: the dot step re-derived from {cand.size} measured lines: J {J_dot:.3f} +- {J_spread:.3f}')
                continue
        break
    # what the dropped lines occupy per band is left out of the scan-frame pool
    excl = [[] for _ in bres]
    for d in drops:
        for b, pos in zip(d['bands'], d['pos']):
            excl[b].append(pos)
    scan = pooled_lines(bres, p_glob, lambda x, b: x, n_field, min_support_joint, with_k=True,
                        win_cells=P.POOL_WIN_SCAN_CELLS, exclude=excl, diag=pool_diag)
    cand_x = [(l['u'], ('scan', l)) for l in scan] + [(m['pos_med'], ('lattice', m)) for m in lat_joints]
    cand_x.sort(key=lambda t: t[0])
    dd = []
    for xv, src in cand_x:
        if dd and xv - dd[-1][0] < P.JOINT_DEDUPE_CELLS * p_glob:
            # of a scan-frame candidate and one the END slope placed in the scan frame, the latter is
            # kept: it is located by its thinned cell (below), the other by its splits alone
            if src[0] == 'lattice' and 'frame_split' in src[1] and dd[-1][1][0] == 'scan':
                dd[-1] = (xv, src)
            continue
        dd.append((xv, src))
    xs = np.array([t[0] for t in dd]); srcs = [t[1] for t in dd]
    joints = []; unj = []
    for i in range(len(xs)):
        oth = lambda bi, i=i: np.array([d['u'] + D(d['u'], bi) for d in drops] + [xs[j] for j in range(len(xs)) if j != i])
        m = measure_line(bres, p_glob, k, lambda bi, i=i: float(xs[i]), oth, q_min=q_min)
        kind, src = srcs[i]
        if kind == 'scan':
            l = src
            m.update(u=l['u'], support_pooled=l['support'], n_pooled=len(l['items']), n_z=sum(1 for _, s in l['items'] if not s['k']), origin='scan frame')
        else:
            lj = src
            origin = ('lattice frame, straight in the scan frame by its END slope' if 'frame_split' in lj else
                      'lattice frame, fixed in the scan frame')
            m.update(u=lj['u'], support_pooled=lj['support_pooled'], n_pooled=lj['n_pooled'], n_z=lj['n_meas'], origin=origin)
        m['support'] = m['n_meas'] / max(1, n_field)
        n_z_meas = m['n_meas'] - m.get('n_z_only', 0)
        if kind == 'lattice' and 'frame_split' in src and m['n_meas']:
            # a joint straight in the scan frame on a lattice drifting a cell or more across it: in
            # each band its splits fall anywhere in the cell it thins, as the lattice's phase at it
            # moves, and their median can sit half a cell off; the thinned cell, START to END as each
            # band measured them, holds it in every band, so its middle's median locates it.
            # Measured on the tilted colour fixture's four lossy column joints (6 px cells,
            # scratch/e049-steps-det/probe_joint_mid.py): the splits' median +0.32, +0.32, +3.59 and
            # +0.22 px from the truth's edge, the middle's -0.17, -0.03, +1.14 and -0.13.  The
            # splits' reading is kept beside (`pos_med_split`).
            mid = 0.5 * (m['cell_raw'][0] + m['cell_raw'][1])
            m['pos_med_split'] = m['pos_med']; m['pos_mad_split'] = m['pos_mad']
            m['pos_med'] = float(np.median(mid)); m['pos_mad'] = float(1.4826 * np.median(np.abs(mid - m['pos_med'])))
        if m['n_meas'] and (m['pos_med'] < flo + edge or m['pos_med'] > fhi - edge):
            m['why'] = 'at the field edge'; unj.append(m); continue
        if m['n_meas'] >= min_measured * n_field and n_z_meas >= min_measured * n_field:
            res_scan = m['pos'] - np.median(m['pos'])
            m['mad_scan'] = float(1.4826 * np.median(np.abs(res_scan)))
            joints.append(m)
        else:
            m['why'] = 'too few bands measured' if m['n_meas'] < min_measured * n_field else 'a step only in the squared profile (a phase drift, not a joint)'
            unj.append(m)
    # a dropped line with a joint on it also inserts the joint's share at its median position
    for m in merged:
        joints.append(dict(m, origin='a joint on a dropped line', J_med=m['J_med'] - m['dots_residue'] * J_dot, J_mad=m['J_mad'],
                           n_z=m['n_meas'], support_pooled=m['support_pooled'], n_pooled=m['n_pooled']))
    rms_all = [m['end_rms'] for m in drops + other if np.isfinite(m.get('end_rms', np.nan))]
    notes.append(f'{axis}: field {flo:.0f}..{fhi:.0f} px; J tolerance {tolJ:.2f} px; END residual p50/p90 '
                 f'{np.percentile(rms_all, 50) if rms_all else float("nan"):.2f}/{np.percentile(rms_all, 90) if rms_all else float("nan"):.2f} px; '
                 f'{len(drops)} dropped lines (of {len(lat)} lattice-frame candidates, {len(merged)} with a joint on them), '
                 f'{len(other)} other; {len(joints)} joints ({len(scan)} scan-frame candidates, {len(lat_joints)} lattice-frame '
                 f'candidates fixed in the scan frame), {len(unj)} weak')
    notes.append(f'{axis}: {pool_diag.get("merged", 0)} pooled lines merged with a neighbour closer than '
                 'the pool window (0: the pools are blind.py\'s to the bit)')
    by_slope = [m for m in measured if 'frame_split' in m]
    if by_slope:
        # written only where the END slope moved a frame, so that an axis it moves nothing on keeps
        # its notes as they were
        notes.append(f'{axis}: {len(by_slope)} lattice-frame candidates straight in the scan frame by their '
                     'END slope (' + ', '.join(f'{m["pos_med"]:.1f} px: END {1e3 * m["end_slope"]:+.2f} '
                                                f'against {1e3 * m["lattice_slope"]:+.2f} mrad, read '
                                                f'{m["frame_split"]} by the splits' for m in by_slope) + ')')
    return dict(pool_merges=pool_diag.get('merged', 0), axis=axis, measured=True, reason='', pitch=p_glob, pitch_bands=pitches.tolist(),
                f0_bands=f0s.tolist(), mirror_bands=mirrors.tolist(), bands=bands, n_field=n_field,
                field_px=[flo, fhi], tolJ=tolJ, D_source=D_source, tilt_field_residual_px=tilt_agree,
                strong_n=len(strong), strong_drops_n=len(strong_drops), J_drop=J_dot, J_spread=J_spread,
                drops=drops, other=other, joints=joints, joints_weak=unj, notes=notes)


def pitch_from_lines(drops, p0, k, max_iter=P.PITCH_LINES_ITER):
    """the pitch from the gaps between consecutive dropped lines: END_{i+1} - END_i = n p + (k - r) p / k
    with n whole cells and r the later line's residue in dots (blind.py: n p + p / 2, which this is
    at k = 2); p from all gaps over all bands, n rounded at the current p."""
    p = p0
    drops = sorted(drops, key=lambda d: d['u'])
    for _ in range(max_iter):
        num = 0.0; den = 0.0
        for a, b_ in zip(drops[:-1], drops[1:]):
            common = np.intersect1d(a['bands'], b_['bands'])
            if common.size == 0:
                continue
            frac = (k - b_.get('dots_residue', 1)) / k
            ea = np.interp(common, a['bands'], a['end_smooth']); eb = np.interp(common, b_['bands'], b_['end_smooth'])
            gap = eb - ea
            n = np.round((gap - p * frac) / p)
            ok = n >= 1
            num += (gap[ok] * (n[ok] + frac)).sum(); den += ((n[ok] + frac) ** 2).sum()
        if den == 0:
            return p0
        p = num / den
    return float(p)
