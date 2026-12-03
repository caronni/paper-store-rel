"""Tracks, the displacement field and the pools of the step detector.

Ported from `measure/e049_blind_steps/blind.py` ("tracks") with the arithmetic kept.  Not ported,
because blind.py never calls them: `line_record` and `TiltDisplacement.refine`.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import maximum_filter1d

from . import _params as P
from ._signal import boxsum


def lpos(s):
    """a candidate's linking position: the raw split position (the lattice-snapped END is tighter
    for a dropped line but jumps by a cell in some bands and sawtooths at a joint)."""
    return s['pos']


def _predict(items, at_band, n_fit=P.PREDICT_FIT, max_slope_px_per_band=P.PREDICT_MAX_SLOPE_PX_PER_BAND):
    """the position a track predicts at band at_band: the median of its last 5 positions moved by
    a robust slope (the median of the pairwise slopes over its last n_fit points, clamped to
    max_slope_px_per_band) from their median band; without 4 points, the median alone."""
    pts = items[-n_fit:]
    v5 = np.array([lpos(s) for _, s in items[-P.PREDICT_LAST:]])
    b5 = np.array([b for b, _ in items[-P.PREDICT_LAST:]], float)
    med_v = float(np.median(v5)); med_b = float(np.median(b5))
    if len(pts) >= P.PREDICT_MIN_POINTS:
        bi = np.array([b for b, _ in pts], float); v = np.array([lpos(s) for _, s in pts])
        sl = [(v[j] - v[i]) / (bi[j] - bi[i]) for i in range(len(pts)) for j in range(i + 1, len(pts)) if bi[j] > bi[i]]
        slope = float(np.clip(np.median(sl), -max_slope_px_per_band, max_slope_px_per_band)) if sl else 0.0
        return med_v + slope * (at_band - med_b)
    return med_v


def band_candidates(r, pitch, with_k=True):
    """the step candidates of one band, one per cell: the z-steps, and (with_k) the z^k-only steps
    that lie no closer than two cells to a z-step; of two within a cell the z-step is kept, then
    the larger Q."""
    cand = [dict(s, k=False) for s in r['steps']]
    if with_k:
        for q in r['ksteps']:
            if not any(abs(q['pos'] - s['pos']) < P.CAND_ZK_EXCLUSION_CELLS * pitch for s in r['steps']):
                cand.append(dict(pos=q['pos'], Q=q['Q'], start=None, end=None, J=None, ampA=None, ampB=None,
                                 lenA=None, lenB=None, pA=None, pB=None, dphik=q['dphik'], k=True))
    cand.sort(key=lambda s: s['pos'])
    dd = []
    for s in cand:
        if dd and s['pos'] - dd[-1]['pos'] < P.CAND_DEDUPE_CELLS * pitch:
            a = dd[-1]
            if (a['k'] and not s['k']) or (a['k'] == s['k'] and s['Q'] > a['Q']):
                dd[-1] = s
        else:
            dd.append(s)
    return dd


def _excluded(cand, ex, pitch):
    ex = np.asarray(ex)
    return [s for s in cand if np.min(np.abs(ex - s['pos'])) > P.EXCLUDE_CELLS * pitch]


def link_tracks(bres, pitch, tol_cells=P.LINK_TOL_CELLS, max_gap=P.LINK_MAX_GAP_BANDS,
                merge_gap=P.LINK_MERGE_GAP_BANDS, with_k=False, exclude=None):
    """steps of consecutive bands linked by nearness of their raw split positions into fragments
    (a gap of up to max_gap bands bridged; an established track of 10 or more points is served
    before a younger one), then fragments merged when one's extrapolation meets the other's start
    within tol_cells over a gap of up to merge_gap bands, and tracks that overlap in bands and agree
    in position joined.  `exclude`: per band, positions (px) within a cell of which no candidate is
    used.  Each track: a sorted list of (band index, step record)."""
    tol = tol_cells * pitch
    done = []; open_tracks = []
    for bi, r in enumerate(bres):
        if r.get('empty'):
            continue
        cand = band_candidates(r, pitch, with_k)
        if exclude is not None and len(exclude[bi]):
            cand = _excluded(cand, exclude[bi], pitch)
        pairs = []
        for ti, t in enumerate(open_tracks):
            pred = _predict(t['items'], bi)
            for ci, s in enumerate(cand):
                d = abs(lpos(s) - pred)
                if d < tol:
                    pairs.append((-min(len(t['items']), P.LINK_ESTABLISHED_POINTS), d, ti, ci))
        pairs.sort()
        taken_t = set(); used = set()
        for _, d, ti, ci in pairs:
            if ti in taken_t or ci in used:
                continue
            open_tracks[ti]['items'].append((bi, cand[ci])); open_tracks[ti]['last_band'] = bi
            taken_t.add(ti); used.add(ci)
        for ci, s in enumerate(cand):
            if ci not in used:
                open_tracks.append(dict(items=[(bi, s)], last_band=bi))
        still = []
        for t in open_tracks:
            (done if bi - t['last_band'] > max_gap else still).append(t)
        open_tracks = still
    frags = [t for t in done + open_tracks if len(t['items']) >= P.LINK_MIN_POINTS]
    for t in frags:
        t['items'].sort(key=lambda it: it[0])
    # merge fragments end to start by extrapolation
    changed = True
    while changed:
        changed = False
        frags.sort(key=lambda t: t['items'][0][0])
        firsts = np.array([t['items'][0][0] for t in frags])
        alive = [True] * len(frags)
        for i, t in enumerate(frags):
            if not alive[i]:
                continue
            last = t['items'][-1][0]
            j0 = int(np.searchsorted(firsts, last + 1)); j1 = int(np.searchsorted(firsts, last + merge_gap, side='right'))
            best = None
            for j in range(j0, j1):
                if not alive[j] or j == i:
                    continue
                u = frags[j]
                gap = u['items'][0][0] - last
                d = abs(_predict(t['items'], u['items'][0][0], n_fit=P.PREDICT_FIT_MERGE) - lpos(u['items'][0][1]))
                if d < tol and (best is None or (gap, d) < best[:2]):
                    best = (gap, d, j)
            if best is not None:
                j = best[2]
                t['items'] = t['items'] + frags[j]['items']; alive[j] = False; changed = True
                last = t['items'][-1][0]
        frags = [t for t, a in zip(frags, alive) if a]
    # tracks that overlap in bands and agree in position are one (the shorter folded into the longer)
    frags.sort(key=lambda t: -len(t['items']))
    kept = []
    for t in frags:
        bt = np.array([b for b, _ in t['items']]); pt = np.array([lpos(s) for _, s in t['items']])
        dup = None
        for u in kept:
            bu = np.array([b for b, _ in u['items']]); pu = np.array([lpos(s) for _, s in u['items']])
            if bt[0] > bu[-1] or bt[-1] < bu[0]:
                continue
            inside = (bt >= bu[0]) & (bt <= bu[-1])
            if inside.sum() < P.LINK_MIN_POINTS:
                continue
            d = np.median(np.abs(pt[inside] - np.interp(bt[inside], bu, pu)))
            if d < tol:
                dup = u; break
        if dup is None:
            kept.append(t)
        else:
            pos_u = {b: s for b, s in dup['items']}
            for b, s in t['items']:
                if b not in pos_u or (pos_u[b]['k'] and not s['k']) or (pos_u[b]['k'] == s['k'] and s['Q'] > pos_u[b]['Q']):
                    pos_u[b] = s
            dup['items'] = sorted(pos_u.items())
    return kept


def robust_smooth(bc, v, half=P.SMOOTH_HALF, deg=P.SMOOTH_DEG, reject=P.SMOOTH_REJECT_MAD):
    """a local polynomial of degree deg over +-half points about each point, with outliers
    (residual beyond reject MAD) rejected once; returns the smoothed values and the residual rms."""
    bc = np.asarray(bc, float); v = np.asarray(v, float)
    n = v.size
    if n <= deg + 1:
        return v.copy(), 0.0
    out = np.empty(n)
    keep = np.ones(n, bool)
    for pas in range(P.SMOOTH_PASSES):
        for i in range(n):
            a = max(0, i - half); e = min(n, i + half + 1)
            idx = np.arange(a, e)[keep[a:e]]
            if idx.size <= deg + 1:
                idx = np.arange(a, e)
            d = min(deg, idx.size - 1)
            c = np.polyfit(bc[idx] - bc[i], v[idx], d)
            out[i] = c[-1]
        res = v - out
        mad = 1.4826 * np.median(np.abs(res[keep])) + 1e-9
        keep = np.abs(res) < reject * mad
    rms = float(np.sqrt(np.mean((v - out)[keep] ** 2))) if keep.any() else 0.0
    return out, rms


def track_arrays(t, bres):
    bands = np.array([b for b, _ in t['items']])
    pos = np.array([s['pos'] for _, s in t['items']])
    ends = np.array([s['end'] if s['end'] is not None else np.nan for _, s in t['items']])
    J = np.array([s['J'] if s['J'] is not None else np.nan for _, s in t['items']])
    bc = np.array([bres[b]['centre'] for b in bands])
    return bands, pos, ends, J, bc


def strong_tracks(tracks, bres, n_field, min_support=P.STRONG_MIN_SUPPORT):
    """the tracks with support in at least min_support of the bands with field, with their arrays."""
    out = []
    for t in tracks:
        bands, pos, ends, J, bc = track_arrays(t, bres)
        if bands.size < min_support * n_field or np.isfinite(ends).sum() < P.STRONG_MIN_ENDS:
            continue
        ok = np.isfinite(ends)
        sm, rms = robust_smooth(bc[ok], ends[ok])
        out.append(dict(bands=bands, pos=pos, ends=ends, J=J, bc=bc, ok=ok, smooth=sm, rms=rms,
                        J_med=float(np.nanmedian(J)), x_med=float(np.median(sm))))
    return out


class TrackDisplacement:
    """D(x, band): how far the lattice's lines lie from straight lines at that band, interpolated
    across the axis between the strong dropped lines (each one's smoothed END about its median),
    constant beyond the first and the last of them, zero with none."""
    def __init__(self, strong, n_bands):
        self.n = n_bands
        self.xs = np.array(sorted(s['x_med'] for s in strong))
        order = np.argsort([s['x_med'] for s in strong])
        self.d = np.full((n_bands, len(strong)), np.nan)
        for j, i in enumerate(order):
            s = strong[i]
            self.d[s['bands'][s['ok']], j] = s['smooth'] - s['x_med']
        # fill the bands a line misses from its neighbours along the band axis
        for j in range(len(strong)):
            col = self.d[:, j]; ok = np.isfinite(col)
            if ok.sum() >= 2:
                self.d[~ok, j] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), col[ok])
            else:
                self.d[:, j] = 0.0

    def __call__(self, x, band):
        if self.xs.size == 0:
            return 0.0 if np.isscalar(x) else np.zeros(np.shape(x))
        row = self.d[band]
        return np.interp(x, self.xs, row)


class TiltDisplacement:
    """D(x, band): how far the lattice's lines at along-position x lie, at that band, from where
    they lie on average over the bands.  Built from the bands' own tilt estimates (the slope of
    the lattice lines within each band, a polynomial in x), integrated along the across axis from
    band to band and centred; no tracking is needed, so a rotated page is as good as a straight
    one.  The cache keys a profile by x rounded to 0.1 px, as blind.py does (so a result depends on
    the order of the calls, which the port keeps)."""
    CACHE_MAX = 4096

    def __init__(self, bres):
        self.n = len(bres)
        self.centres = np.array([r.get('centre', np.nan) for r in bres], float)
        self.coefs = [np.array(r['tilt_coef']) if not r.get('empty') and r.get('tilt_coef') is not None else None for r in bres]
        ok = [c is not None for c in self.coefs]
        # fill missing bands' tilts from their neighbours
        last = None
        for i in range(self.n):
            if self.coefs[i] is None and last is not None:
                self.coefs[i] = last
            elif self.coefs[i] is not None:
                last = self.coefs[i]
        for i in range(self.n - 1, -1, -1):
            if self.coefs[i] is None and last is not None:
                self.coefs[i] = last
        self.ok = ok
        self._cache = {}

    def _profile(self, x):
        """D over the bands at along-position x (a float)."""
        key = round(float(x), 1)
        if key in self._cache:
            return self._cache[key]
        t = np.array([float(np.polyval(c, x / P.TILT_X_SCALE_PX)) if c is not None else 0.0 for c in self.coefs])
        y = self.centres
        d = np.zeros(self.n)
        for i in range(1, self.n):
            dy = y[i] - y[i - 1] if np.isfinite(y[i]) and np.isfinite(y[i - 1]) else 0.0
            d[i] = d[i - 1] + 0.5 * (t[i] + t[i - 1]) * dy
        d -= np.mean(d[self.ok]) if any(self.ok) else 0.0
        if len(self._cache) > self.CACHE_MAX:
            self._cache.clear()
        self._cache[key] = d
        return d

    def __call__(self, x, band):
        # blind.py adds a per-band correction that its never-called `refine` would set; it is 0.0
        # on every run, and the addition is kept so that a -0.0 reads as blind.py's +0.0
        c = 0.0
        if np.isscalar(x):
            return float(self._profile(x)[band]) + c
        x = np.asarray(x, float)
        return np.array([self._profile(float(v))[band] for v in x]) + c


def _one_per_band(idx, us, bs, u0):
    """of the candidates idx, one per band: the nearest to u0."""
    best = {}
    for i in idx:
        b = bs[i]
        if b not in best or abs(us[i] - u0) < abs(us[best[b]] - u0):
            best[b] = i
    return best


def pooled_lines(bres, pitch, frame, n_field, min_support, with_k, bin_px=P.POOL_BIN_PX,
                 win_cells=P.POOL_WIN_LATTICE_CELLS, exclude=None, diag=None):
    """lines by pooling every band's candidates in one frame: 'lattice' (u = pos - D) or 'scan'
    (u = pos).  A histogram of u (Q-weighted) smoothed over +-win is searched for peaks; a peak is a
    line when candidates within +-win_cells of it come from at least min_support of the bands with
    field.  Returns the lines with their per-band candidates.  `frame` is callable: frame(pos, band)
    -> u.  `exclude`: per band, positions near which no candidate is pooled.  `diag` (a dict):
    counts the lines merged ('merged'), the one place the port's pool differs from blind.py's."""
    W = max(r.get('field_px', (0, 0))[1] for r in bres if not r.get('empty')) + P.POOL_EXTENT_PAD_CELLS * pitch
    nb = int(W / bin_px) + 2
    H = np.zeros(nb)
    items = []          # (band, u, candidate)
    for bi, r in enumerate(bres):
        if r.get('empty'):
            continue
        cand = band_candidates(r, pitch, with_k)
        if exclude is not None and len(exclude[bi]):
            cand = _excluded(cand, exclude[bi], pitch)
        for s in cand:
            u = float(frame(s['pos'], bi))
            j = int(u / bin_px)
            if 0 <= j < nb:
                H[j] += max(P.POOL_Q_FLOOR, s['Q']) if not s['k'] else P.POOL_ZK_WEIGHT * max(P.POOL_Q_FLOOR, s['Q'])
                items.append((bi, u, s))
    win = int(round(win_cells * pitch / bin_px))
    Hs = boxsum(H, 2 * win + 1)
    mx = maximum_filter1d(Hs, 2 * win + 1)
    peaks = np.flatnonzero((Hs >= mx) & (Hs > 0))
    us = np.array([it[1] for it in items]); bs = np.array([it[0] for it in items])
    lines = []
    taken = np.zeros(len(items), bool)
    for pk in sorted(peaks, key=lambda j: -Hs[j]):
        u0 = (pk + 0.5) * bin_px
        sel = np.flatnonzero((np.abs(us - u0) < win_cells * pitch) & ~taken)
        if sel.size == 0:
            continue
        # one candidate per band: the nearest to the peak
        best = _one_per_band(sel, us, bs, u0)
        support = len(best) / max(1, n_field)
        if support < min_support:
            continue
        idx = np.array(sorted(best.values()))
        taken[idx] = True
        u_med = float(np.median(us[idx]))
        lines.append(dict(u=u_med, support=support, items=[(int(bs[i]), items[i][2]) for i in idx], _idx=idx))
    lines.sort(key=lambda l: l['u'])
    # THE PORT'S ONE CHANGE TO THE METHOD (2026-11-21).  A cluster tighter than the window gives Hs
    # a flat top (every window over it sums the same candidates); the stable sort takes the top's
    # first bin, whose selection window then ends inside the cluster, and one line pools as two
    # halves less than a window apart, each of which blocks the other's measurement (a clean
    # synthetic raster lost 10 of 15 row lines so).  Two lines closer than the window are one: their
    # candidates, one per band nearest their joint median.  Where no two lines lie that close, as
    # on page 7 of e049 (the notes count the merges), the pool is blind.py's to the bit.
    out = []
    for l in lines:
        if out and l['u'] - out[-1]['u'] < win_cells * pitch:
            both = np.concatenate([out[-1]['_idx'], l['_idx']])
            best = _one_per_band(both, us, bs, float(np.median(us[both])))
            idx = np.array(sorted(best.values()))
            out[-1] = dict(u=float(np.median(us[idx])), support=len(best) / max(1, n_field),
                           items=[(int(bs[i]), items[i][2]) for i in idx], _idx=idx)
            if diag is not None:
                diag['merged'] = diag.get('merged', 0) + 1
        else:
            out.append(l)
    for l in out:
        del l['_idx']
    return out
