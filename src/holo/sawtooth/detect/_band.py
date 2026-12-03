"""One band of the step detector: its pixels, its lattice and its steps.

Ported from `measure/e049_blind_steps/blind.py` ("one band", `read_band`, `combine_channels`,
`band_extent`, `_band_job`) with the arithmetic kept.  What changed: the band is read from the
receiver's native planes (one 2-D array per plane, `plugins/survey.native_view`) instead of the
TIFF's interleaved channels; `band_job` is the per-band stage as one function, and `run_bands`
runs a list of them on a pool of threads that share the planes (blind.py: of processes, each
opening the scan itself); pass 1 also reads the plain spectrum at the mirror of its line for the
net sign (`mirror_ratio`), which changes nothing else; and pass 1 reads the band's tilt from a
tilt-free plain line (`tilt_free_tilt`), which the straight pass only reports (`pass1_tilt_free`)
and the sheared pass (`shear`, the axis's choice in `_axis.analyse_axis`) projects the plain
spectrum by.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import numpy as np

from . import _params as P
from ._signal import (blind_f0, boxsum, demod, detect_ksteps, detect_steps, drift_cells,
                      estimate_tilt, estimate_tilt_slabs, field_mask, flat_refine_powk,
                      flatten_ends, grad_along, mirror_amplitude_ratio, nearest_boundary,
                      plain_contrast, project, refine_f_powk, relocate, segment_lattice,
                      split_segments, tilt_free_f0)

AXES = ('rows', 'cols')


def read_band(planes, axis, s, e):
    """axis 'cols' (column lines, along = x): rows s:e; axis 'rows' (row lines, along = y):
    columns s:e, transposed.  Returns one [across, along] float32 image per plane, in the order
    given (the first is the reference the others are aligned to)."""
    if axis == 'cols':
        return [np.ascontiguousarray(pl[s:e, :]).astype(np.float32) for pl in planes]
    return [np.ascontiguousarray(np.asarray(pl[:, s:e]).T).astype(np.float32) for pl in planes]


def combine_channels(zs, b, pitch):
    """the demodulated profiles of the channels summed after each is turned by the constant phase
    that aligns its lattice with the first channel's (the planes' registration offsets), then the
    sum turned to the circular mean of the channels' phases: its boundaries are the mean of the
    planes' boundaries (the raster's cell edge as a template over all planes sees it), not the
    first channel's, and it carries the signal of all of them.  One plane (a grey capture): its
    own profile, phase 0."""
    z0 = zs[0]
    if len(zs) == 1:
        return z0, [0.0]
    out = z0.copy(); phases = [0.0]
    n1 = max(1, int(round(pitch / b)))
    w0 = boxsum(z0, n1)
    for zc in zs[1:]:
        wc = boxsum(zc, n1)
        c = (wc * np.conj(w0)).sum()
        d = float(np.angle(c)) if abs(c) > 0 else 0.0
        out += zc * np.exp(-1j * d); phases.append(d)
    d_mean = float(np.angle(np.exp(1j * np.array(phases)).sum()))
    return out * np.exp(1j * d_mean), phases


def tilt_free_tilt(img, g1):
    """the band's lattice tilt without a tilt to start from: the tilt-free plain line
    (`_signal.tilt_free_f0` on the pass-1 gradient g1) and the slabs' tilt at it
    (`_signal.estimate_tilt_slabs`, which does not alias where the halves would), on the gradient
    band_analysis would read at that pitch.  A dict (coef, pitch, n, drift_cells: how far the
    lattice moves across the band at that tilt, `_signal.drift_cells`), or None where the band
    holds no line, is too short for a tilt (band_analysis's TILT_MIN_CELLS) or no chunk read one."""
    f = tilt_free_f0(g1)
    if not f > 0:
        return None
    p = 1.0 / f
    if img.shape[0] < P.TILT_MIN_CELLS * p:
        return None
    coef, n = estimate_tilt_slabs(grad_along(img, P.GRAD_SIGMA_CELLS * p), f, p)
    if n == 0:
        return None
    return dict(coef=[float(c) for c in coef], pitch=float(p), n=int(n),
                drift_cells=float(drift_cells(coef, img.shape[1], img.shape[0], p)))


def band_analysis(imgs, k, p_global=None, thr=P.THR_Z, thr_k=P.THR_ZK, tilt=True,
                  L_k=P.ZK_WINDOW_CELLS, shear=False):
    """One band [across, along] per plane (float32, the reference first).  Returns the band's steps
    and lattice.  With p_global the device pitch is fixed (pass 2); without it the band estimates
    its own from the first plane, and reads the plain spectrum's line and its mirror, from the
    straight projection, or (`shear`, pass 1 only) from the one sheared by the band's tilt-free
    tilt (`tilt_free_tilt`) where the band reads one, straight where it does not."""
    imgs = [im.astype(np.float32) for im in imgs]
    img = imgs[0]
    out = {}
    g1 = None
    shear_coef = None
    if p_global is None:
        g1 = grad_along(img, P.F0_GRAD_SIGMA_PX)
        if shear:
            # a band that reads no tilt-free tilt is read straight in the sheared pass too
            tf = tilt_free_tilt(img, g1)
            out['pass1_tilt_free'] = tf
            shear_coef = np.array(tf['coef'], np.float64) if tf is not None else None
        f0 = blind_f0(g1, tilt_coef=shear_coef)
        if not f0 > 0:          # the port's guard: a band with no gradient has no line (blind.py divided by 0)
            return dict(empty=True, reason='no spectral line in the pitch range')
        out['f0_blind_pitch'] = 1 / f0
    else:
        f0 = 1.0 / p_global
    p0 = 1.0 / f0
    gs = [grad_along(im, P.GRAD_SIGMA_CELLS * p0) for im in imgs]
    g = gs[0]
    b = p0 / P.BINS_PER_CELL
    coef = np.zeros(1); ntilt = 0
    # the sheared pass reads its tilts from the slabs, which do not alias where the halves of a
    # pass-1 band would (`_signal.estimate_tilt_slabs`); every other pass reads them as blind.py
    tilt_of = estimate_tilt_slabs if shear_coef is not None else estimate_tilt
    if tilt and g.shape[0] >= P.TILT_MIN_CELLS * p0:
        coef, ntilt = tilt_of(g, f0, p0)
    Ps = [flatten_ends(project(gc, coef, b), b, gc.shape[1], p0) for gc in gs]
    Pr = Ps[0]
    if p_global is None:
        f = refine_f_powk(Pr, f0, b, k)
        if tilt and g.shape[0] >= P.TILT_MIN_CELLS * p0:
            coef, ntilt = tilt_of(g, f, 1 / f)
            Ps = [flatten_ends(project(gc, coef, b), b, gc.shape[1], 1 / f) for gc in gs]
            Pr = Ps[0]
    else:
        f = f0
    out['tilt_coef'] = coef.tolist(); out['tilt_n'] = ntilt
    n_it = P.BAND_ITER_PASS1 if p_global is None else P.BAND_ITER_PASS2
    pos = np.array([], np.int64); kst = []; phases = [0.0]
    for it in range(n_it):
        pitch = 1 / f
        zs = [demod(Pc, f, b)[0] for Pc in Ps]
        z, phases = combine_channels(zs, b, pitch)
        mask, amp, med = field_mask(z, b, pitch)
        on = np.flatnonzero(mask)
        if on.size < P.BAND_MIN_FIELD_BINS:
            return dict(empty=True, reason='no field in band')
        lo, hi = int(on[0]), int(on[-1])
        idx, _ = detect_steps(z, b, pitch, P.FIRST_PASS_WINDOW_CELLS, P.THR_FIRST_FACTOR * thr, mask)
        if idx.size > P.WINDOW_FEW_STEPS:
            sp = np.median(np.diff(idx)) * b / pitch
            Lc = float(np.clip(P.WINDOW_SPACING_FRACTION * sp, P.WINDOW_MIN_CELLS, P.WINDOW_MAX_CELLS))
        else:
            Lc = P.WINDOW_MAX_CELLS
        idx, Q = detect_steps(z, b, pitch, Lc, thr, mask)
        pos = relocate(z, idx, b, pitch, lo, hi) if idx.size else idx
        pos = split_segments(z, pos, b, pitch, lo, hi, thr)
        pos = relocate(z, pos, b, pitch, lo, hi) if pos.size else pos
        if p_global is None and it < P.BAND_ITER_PITCH_ONLY:
            f = refine_f_powk(Pr, f, b, k, pos=pos)
            continue
        kst = detect_ksteps(z, pos, b, pitch, k, lo, hi, L_cells=L_k, thr=thr_k)
        if p_global is None and it < n_it - 1:
            sp = (np.median(np.diff(pos)) * b / pitch if pos.size > P.WINDOW_FEW_STEPS
                  else P.FLAT_FEW_STEPS_SPACING_CELLS)
            f, nseg = flat_refine_powk(Pr, f, b, k, pos, [q[0] for q in kst], lo, hi,
                                       guard_cells=float(np.clip(P.WINDOW_SPACING_FRACTION * sp,
                                                                 P.FLAT_GUARD_MIN_CELLS,
                                                                 P.FLAT_GUARD_MAX_CELLS)))
    pitch = 1 / f
    # the lattice before and after each step from the segments' own fits; START, END, J
    g1s = max(1, int(round(P.SEGMENT_GUARD_CELLS * pitch / b)))   # bins left out beside a step
    edges = [lo] + [int(p) for p in pos] + [hi]
    steps = []
    for j, p in enumerate(pos):
        a0 = edges[j] + (g1s if j > 0 else 0); a1 = p - g1s
        e0 = p + g1s; e1 = edges[j + 2] - (g1s if j + 2 < len(edges) - 1 else 0)
        xs = (p + 0.5) * b
        sb = segment_lattice(z, b, f, a0, a1, xs, pitch); sa = segment_lattice(z, b, f, e0, e1, xs, pitch)
        rec = dict(pos=xs, Q=float(Q[p]) if p < Q.size else 0.0)
        if sb is None or sa is None:
            rec.update(start=None, end=None, J=None, ampA=None, ampB=None, lenA=None, lenB=None, pA=None, pB=None)
        else:
            end = float(nearest_boundary(sa[0], pitch, xs + pitch * P.END_PAST_SPLIT_CELLS))
            start = float(nearest_boundary(sb[0], pitch, end - pitch * P.START_BEFORE_END_CELLS))
            rec.update(start=start, end=end, J=float(pitch - (end - start)),
                       ampA=sb[2], ampB=sa[2], lenA=sb[3] * b / pitch, lenB=sa[3] * b / pitch, pA=sb[1], pB=sa[1])
        steps.append(rec)
    if g1 is not None:
        out['mirror_ratio'] = mirror_amplitude_ratio(g1, f0, f, tilt_coef=shear_coef)
        out['f0_contrast'] = plain_contrast(g1, tilt_coef=shear_coef)
        if not shear:
            # reported only, for the axis's choice of the shear: nothing above reads it
            out['pass1_tilt_free'] = tilt_free_tilt(img, g1)
        out['pass1_sheared'] = shear_coef is not None
    out.update(pitch=float(pitch), f=float(f), b=float(b), L_cells=Lc, field_bins=(lo, hi),
               field_px=((lo + 0.5) * b, (hi + 0.5) * b), plateau=float(med), channel_phases=phases,
               steps=steps,
               ksteps=[dict(pos=float((q[0] + 0.5) * b), dphik=q[1], Q=q[2]) for q in kst],
               z=z.astype(np.complex64))
    return out


def band_extent(H, pitch, band_cells=P.BAND_CELLS, step_cells=P.STEP_CELLS):
    """the bands' [start, stop) along the across axis."""
    size = int(round(band_cells * pitch)); step = int(round(step_cells * pitch))
    starts = list(range(0, max(1, H - size + 1), step))
    if starts and starts[-1] + size < H - step // 2:
        starts.append(H - size)
    return [(s, min(H, s + size)) for s in starts]


def band_job(planes, axis, s, e, k, p_global=None, thr=P.THR_Z, thr_k=P.THR_ZK, shear=False):
    """The per-band stage, one function: the band [s, e) across `axis` read from the planes and
    analysed.  It only reads the planes (`read_band` copies its band out) and writes no state
    outside its own arrays, so bands may run on threads at once (`run_bands`)."""
    imgs = read_band(planes, axis, s, e)
    r = band_analysis(imgs, k, p_global=p_global, thr=thr, thr_k=thr_k, shear=shear)
    r['band'] = [s, e]; r['centre'] = 0.5 * (s + e - 1)
    return r


def run_bands(planes, axis, bands, k, p_global=None, thr=P.THR_Z, thr_k=P.THR_ZK, shear=False,
              workers: int = 1):
    """every band of a list, the records in the list's order; `shear` reads pass 1's plain spectrum
    sheared (`band_analysis`).  `workers` 1 runs them one after the other and makes no pool; more
    runs them on a pool of that many threads, which share the planes (memory maps read band by
    band, no copy of a plane and no second opening of the scan).  The records do not depend on
    the count."""
    if workers == 1:
        return [band_job(planes, axis, s, e, k, p_global, thr, thr_k, shear) for s, e in bands]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(lambda band: band_job(planes, axis, band[0], band[1], k, p_global,
                                                   thr, thr_k, shear), bands))
