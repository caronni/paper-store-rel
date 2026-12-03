"""The content reader of a step's sign: the repetition test in the raw pixels at a measured line
and at a measured joint (STEP-TERMS-PLAN.md section 1, "The sign, and who reads it"; section 10,
row F5, second half).

A step is measured on the lattice phase modulo one cell, and at k = 2 that phase carries no sign:
a dropped dot line and a repeated one both move the lattice after it by half a cell.  The sign
lives in the content at the step: a gain duplicates a band, a loss removes one.

THE CELL TEST (a line).  A cell is a solid block of k x k dots (`holo.gen.compose.cells_to_dots`),
so along the axis across a line its k dot rows carry one content and the next cell another.  The
detector measures a line's END as the loss reading (`_profile`'s doc): the lattice after the line
has an edge at END = E, the lattice before it one at B0 = E - t, t = (k - r) p / k the loss
reading's thinned cell, r the residue in dots.  Three explanations, each a pattern of content
boundaries at four lattice edges (E - p, B0, E, B0 + p):

    loss    a thinned cell [B0, E) of t px:          boundaries at B0 and E, none at E - p, B0 + p
    gain 0  a fattened cell [B0, E + p) of p + t px: a boundary at B0 only
    gain 1  a fattened cell [B0 - p, E) of p + t px: a boundary at E only

A boundary at B0 + p or at E - p fits none of them: the changed cell lies a cell from where it is
measured (the detector's END a cell off), and the test says so instead of reading a sign.  At
each of the four edges X the test reads two adjacent bands [X - h, X) and [X, X + h), h =
min(t, p - t, p/2) (one dot for k = 2 and 3): their correlation over the segment's cross
positions is the correlation of one content with itself where no boundary lies between them, and
the ordinary correlation of two neighbouring cells where one does.  The two levels are measured
beside the step on bands of the same width: at the centres of the full cells one and two cells
beyond the step on either side the "same" level, at those cells' edges the "different" level; a
pair's reading g is where it lies between them (0 a boundary, 1 none).  The bands' alignment is
read on those reference cells, per plane, one phase for both sides (the phase of best contrast
within a cell centred on the measured edges, which keeps the thinned cell at its measured width),
so neither the detector's END offset nor a plane's registration moves the test.  A band's value is the integral of the raw pixel function over it
(each px a constant on [i, i + 1)), which a box with fractional edges reads off the raw planes;
nothing is blurred or resampled (a correlation is blind to the bands' common width h, so the
integrals stand for the means).

THE COPY TEST (a joint).  A doubling joint of m px repeats the columns [X - m, X) as [X, X + m)
(the fixtures as a block; a real scanner's two segments see one strip), so their normalised mean
squared difference (NMSD, 1 for unrelated content, 0 for a copy) is near 0 at one X; a lossy
joint of l px leaves no copy.  The detector reads a joint's step modulo a cell as a loss of l, so
the doubling reading has m = p - l.  The test searches X within half a cell of the joint and the
whole lags next to m, takes the smallest NMSD, and sets it against the same search at whole cells
away (the content's accidental copies at that lag): a copy far below the accidental ones is a
doubling, one no better than them a loss.  Where the content copies itself at that lag beside the
joint to the last bit as well (uniform cells wider than two bands: the axis-aligned, noise-free
fixtures), a copy says nothing, and the joint is read by the cell test at its measured ENDs with
the thinned cell p - l, valid where the lattice runs with the joint (an axis-aligned lattice, or
a lattice line the detector took for a joint); the reading records which test decided.

Both tests work per segment of the step (32 cells along it, the detector's band; the cell test
on every px across up to four per cell, the copy test on every px) and decide on the medians over
the segments: the cell test on the medians of its levels over the segments that show the lattice
(the contrast between the two levels is about 0.14 on page 7 of e049 at 2400 dpi, too small
for one segment's noise; the median's is not), the copy test on the medians of its two NMSDs.
The confidence is the share of those segments whose own reading (split at the rule's midpoint,
1/2) is the decided one.  Positions are the detector's (`_profile`'s doc): along in px-edge
coordinates, the cross coordinate a px index, both in the arrays' own px (before a region's
origin is added).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

import numpy as np

from . import _params as P

LOSS = 1
GAIN = -1
UNKNOWN = 0
READER = 'content'


@dataclass(frozen=True)
class SignReading:
    """One reading: `sign` +1 a loss (a dropped line, a lossy joint), -1 a gain (a repeated line, a
    doubling joint), 0 unknown with its `reason`; `confidence` the share of the step's segments
    whose own reading is the decided one (0 when unknown); `end_cells` for a line read as a gain,
    where its fattened cell ends in cells after the measured (loss-reading) END: 1 (gain 0 above)
    or 0 (gain 1), else 0; `stats` the measured numbers behind it."""
    sign: int
    confidence: float
    reason: str
    end_cells: int = 0
    stats: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return dict(reader=READER, sign=int(self.sign), confidence=float(self.confidence),
                    reason=self.reason, end_cells=int(self.end_cells), **self.stats)


def _unknown(reason, **stats):
    return SignReading(UNKNOWN, 0.0, reason, 0, stats)


# ----------------------------------------------------------------------------- the raw planes
def _slab(plane, axis, c0, c1, a0, a1):
    """[cross, along] float64 of one plane over cross px [c0, c1) and along px [a0, a1): axis
    'cols' (along = x, cross = y) or 'rows' (along = y, cross = x); a memory map reads only this."""
    if axis == 'cols':
        return np.asarray(plane[c0:c1, a0:a1], np.float64)
    return np.asarray(plane[a0:a1, c0:c1], np.float64).T


def _cumulative(slab):
    """the slab's running integral along, flattened: F_c(x) for x in [0, n_along] at whole px, one
    row of n_along + 1 values per cross position."""
    n_c = slab.shape[0]
    return np.concatenate([np.zeros((n_c, 1)), np.cumsum(slab, axis=1)], axis=1).ravel()


def _integral(cum, n_along, x):
    """the integral of the raw pixel function from the slab's start to x (px-edge coordinates local
    to the slab, shape (n_cross, ...)), each px a constant on [i, i + 1): the running sum at whole
    px, linear between them, which is exact (the sums of whole levels are exact in float64)."""
    n_c = x.shape[0]
    xf = x.reshape(n_c, -1)
    i = np.clip(np.floor(xf).astype(np.int64), 0, n_along - 1)
    base = i + (np.arange(n_c, dtype=np.int64) * (n_along + 1))[:, None]
    c0 = cum[base]
    return (c0 + (xf - i) * (cum[base + 1] - c0)).reshape(x.shape)


def _segments(cross_px, n_cross, seg_px):
    """the cross ranges [c0, c1) of a step's segments: its measured span (band centre to band
    centre) cut into pieces of about seg_px, inside the array."""
    lo = max(0, int(np.floor(np.min(cross_px))))
    hi = min(n_cross, int(np.ceil(np.max(cross_px))) + 1)
    if hi - lo < 2:
        return []
    n = max(1, int(round((hi - lo) / seg_px)))
    cuts = np.linspace(lo, hi, n + 1).round().astype(int)
    return [(int(a), int(b)) for a, b in zip(cuts[:-1], cuts[1:]) if b - a >= 2]


# ----------------------------------------------------------------------------- lines
#: The band pairs of the cell test, each a position (an offset from E on the after side, from B0
#: on the before side, in units of (cells, thinned widths)) at which two adjacent bands of width
#: h meet.  `test`: the lattice edge the explanations differ at; `check`: the edge one cell into
#: the far side, where no explanation puts a boundary; `diff`: two boundaries of full cells beside
#: the line; `same`: two cell centres beside it.
_AFTER = dict(test=(0, 0), check=(1, -1), diff=((1, 0), (2, 0)), same=((1.5, 0), (2.5, 0)))
_BEFORE = dict(test=(0, 0), check=(-1, 1), diff=((-1, 0), (-2, 0)), same=((-1.5, 0), (-2.5, 0)))


def _pair_offsets(side, pitch, thin):
    """the side's pair positions in px from its lattice edge, in the order test, check, diff..., same...."""
    out = [side['test'], side['check'], *side['diff'], *side['same']]
    return np.array([c * pitch + t * thin for c, t in out])


def _pair_corr(cov):
    """the correlation of each band pair from its summed 2 x 2 covariance [..., 3] (aa, bb, ab)."""
    return cov[..., 2] / np.sqrt(np.maximum(cov[..., 0] * cov[..., 1], 1e-300))


def _side_levels(C):
    """(test, check, different level, same level) from the pairs' correlations [..., 6]."""
    return C[..., 0], C[..., 1], C[..., 2:4].mean(axis=-1), C[..., 4:6].mean(axis=-1)


def cells_test(planes: Sequence[np.ndarray], axis: str, cross_px, end_px, thin_px: float,
               pitch: float, what: str = 'line') -> SignReading:
    """the cell test (module doc) at a step whose loss reading's END is the polyline (`cross_px`
    band centres as px indices, `end_px` in px-edge coordinates, the arrays' px) and whose loss
    reading's thinned cell is `thin_px` wide; `pitch` the device pitch beside it."""
    cross_px = np.asarray(cross_px, float); end_px = np.asarray(end_px, float)
    if cross_px.size < 1 or not np.all(np.isfinite(end_px)) or not (np.isfinite(pitch) and pitch > 0) \
            or not (0 < thin_px < pitch):
        return _unknown(f'no polyline or no thinned cell to read (thinned {thin_px:.2f} px of {pitch:.2f})',
                        test='cells')
    order = np.argsort(cross_px); cross_px = cross_px[order]; end_px = end_px[order]
    h = min(thin_px, pitch - thin_px, 0.5 * pitch)
    shape = planes[0].shape
    n_cross, n_along = (shape[0], shape[1]) if axis == 'cols' else (shape[1], shape[0])
    deltas = (np.arange(P.SIGN_PHASE_STEPS) / P.SIGN_PHASE_STEPS - 0.5) * pitch
    sides = (_pair_offsets(_AFTER, pitch, thin_px), _pair_offsets(_BEFORE, pitch, thin_px))
    reach = 2.5 * pitch + h + 0.5 * pitch                  # the farthest pair, a band and the phases
    segs = []
    stride = max(1, int(np.floor(pitch / P.SIGN_CROSS_SAMPLES_PER_CELL)))
    for c0, c1 in _segments(cross_px, n_cross, P.SIGN_SEGMENT_CELLS * pitch):
        cs = np.arange(c0, c1, stride, dtype=float)
        E = np.interp(cs, cross_px, end_px)
        B0 = E - thin_px
        a0 = int(np.floor(B0.min() - reach)) - 1; a1 = int(np.ceil(E.max() + reach)) + 2
        if a0 < 0 or a1 > n_along:
            continue
        covs = []
        X_sides = [edge[:, None, None] - a0 + deltas[None, :, None] + offs[None, None, :]   # (c, delta, pair)
                   for edge, offs in ((E, sides[0]), (B0, sides[1]))]
        for pl in planes:
            cum = _cumulative(_slab(pl, axis, c0, c1, a0, a1)[::stride])
            side_cov = []
            for X in X_sides:
                F = _integral(cum, a1 - a0, np.stack([X - h, X, X + h], axis=-1))
                u = F[..., 1] - F[..., 0]; v = F[..., 2] - F[..., 1]                 # h times the band means
                u = u - u.mean(axis=0); v = v - v.mean(axis=0)
                side_cov.append(np.stack([np.einsum('cdp,cdp->dp', u, u), np.einsum('cdp,cdp->dp', v, v),
                                          np.einsum('cdp,cdp->dp', u, v)], axis=-1))  # (delta, pair, 3)
            covs.append(side_cov)
        segs.append(covs)
    if len(segs) < P.SIGN_MIN_SEGMENTS:
        return _unknown(f'{len(segs)} segments inside the capture, fewer than {P.SIGN_MIN_SEGMENTS}',
                        test='cells', segments=len(segs))
    # each plane's alignment: the one phase, for both sides, with the largest contrast between the
    # two levels on the full cells beside the step, over the whole step; one phase keeps the thinned
    # cell at its measured width (two free phases would let each side snap to the nearest real
    # edge, and a clean lattice read as a cell of no width)
    align = []
    for pi in range(len(planes)):
        contrast = 0.0
        for si in range(2):
            _t, _c, D, S = _side_levels(_pair_corr(sum(sg[pi][si] for sg in segs)))
            contrast = contrast + (S - D)
        align.append(int(np.argmax(contrast)))
    lv = np.array([[_side_levels(_pair_corr(sum(sg[pi][si][align[pi]] for pi in range(len(planes)))))
                    for si in range(2)] for sg in segs])                      # (seg, side, 4)
    T, Ck, D, S = lv[..., 0], lv[..., 1], lv[..., 2], lv[..., 3]
    # the segments that show the lattice at all (one cell's two bands more alike than two cells'
    # on both sides); the step's levels are the medians of theirs, per side, and its readings the
    # medians' (a segment's own contrast is a few tenths on a real scan, the median's is precise)
    shows = np.all(S - D > 0, axis=1)
    with np.errstate(divide='ignore', invalid='ignore'):
        g_seg_test = (T - D) / (S - D)              # 0: a content boundary at the edge, 1: none
        g_seg_check = (Ck - D) / (S - D)
    reads = [_cells_reading(gt, gc, midpoint=True) for gt, gc in zip(g_seg_test, g_seg_check)]
    n_show = int(shows.sum())
    m = {name: (np.median(v[shows], axis=0) if n_show else np.full(2, np.nan))
         for name, v in (('T', T), ('C', Ck), ('D', D), ('S', S))}
    contrast = m['S'] - m['D']
    g_test = (m['T'] - m['D']) / contrast
    g_check = (m['C'] - m['D']) / contrast
    stats = dict(test='cells', segments=len(segs), segments_showing=n_show, band_px=float(h),
                 thinned_px=float(thin_px), align_px=[float(deltas[a]) for a in align],
                 same_level=[float(x) for x in m['S']], different_level=[float(x) for x in m['D']],
                 contrast=[float(x) for x in contrast],
                 no_boundary_at_end=float(g_test[0]), no_boundary_at_start=float(g_test[1]),
                 no_boundary_a_cell_after=float(g_check[0]), no_boundary_a_cell_before=float(g_check[1]),
                 votes={r: int(sum(1 for x, v in zip(reads, shows) if v and x == r))
                        for r in ('loss', 'gain0', 'gain1', 'none', 'misplaced')})
    if n_show < P.SIGN_MIN_SEGMENTS or not np.all(contrast >= P.SIGN_MIN_CONTRAST):
        return _unknown(f'{n_show} of {len(segs)} segments show the lattice, the median contrast between one '
                        f'cell and two {np.round(contrast, 3).tolist()} (at least {P.SIGN_MIN_CONTRAST} on both '
                        f'sides): no content, or the lattices beside the step are not {thin_px:.2f} px apart',
                        **stats)
    reading = _cells_reading(g_test, g_check)
    share = stats['votes'].get(reading, 0) / float(n_show)
    levels = (f'{g_test[0]:.2f} at the END, {g_test[1]:.2f} at the start, {g_check[0]:.2f} and {g_check[1]:.2f} '
              'a cell beyond (0 a boundary, 1 none)')
    if reading == 'unclear':
        return _unknown(f'the content fits no explanation clearly: {levels}', **stats)
    if reading == 'none':
        return _unknown(f'no content boundary at either lattice edge of the changed cell: {levels}', **stats)
    if reading == 'misplaced':
        return _unknown(f'a content boundary a cell from the measured END, where the {what} would have '
                        f'none, so the changed cell is not where it is measured: {levels}', **stats)
    if reading == 'loss':
        return SignReading(LOSS, share, f'a thinned cell of {thin_px:.2f} px, content boundaries at both its '
                           f'edges: {levels}; {share:.2f} of the segments', 0, stats)
    end = 1 if reading == 'gain0' else 0
    return SignReading(GAIN, share, f'a fattened cell of {thin_px + pitch:.2f} px, no content boundary at its '
                       f'{"END" if end else "start"}-side lattice edge: {levels}; {share:.2f} of the segments',
                       end, stats)


def _class(g, midpoint=False):
    """'edge' (a content boundary), 'run' (none) or 'unclear' for one normalised pair reading; with
    `midpoint` (a single segment's vote) split at the rule's midpoint, never unclear."""
    if g is None or not np.isfinite(g):
        return 'unclear'
    if midpoint:
        return 'edge' if g < P.SIGN_MIDPOINT else 'run'
    return 'edge' if g <= P.SIGN_BOUNDARY_MAX else 'run' if g >= P.SIGN_NO_BOUNDARY_MIN else 'unclear'


def _cells_reading(g_test, g_check, midpoint=False):
    """the explanation of the cell test from the readings at (END, start) and one cell beyond each
    (module doc): 'loss', 'gain0', 'gain1', 'none', 'misplaced' or 'unclear'."""
    e, b = (_class(g, midpoint) for g in g_test)
    ca, cb = (_class(g, midpoint) for g in g_check)
    if 'edge' in (ca, cb):
        return 'misplaced'
    if 'unclear' in (e, b, ca, cb):
        return 'unclear'
    return {('edge', 'edge'): 'loss', ('run', 'edge'): 'gain0', ('edge', 'run'): 'gain1',
            ('run', 'run'): 'none'}[(e, b)]


def read_line(planes: Sequence[np.ndarray], axis: str, cross_px, end_px, residue: int, k: int,
              pitch: float) -> SignReading:
    """the content's sign of one measured line (module doc, the line test): the cell test with the
    loss reading's thinned cell of k - residue dots.  `cross_px`, `end_px`: the line's polyline (band
    centres as px indices; the loss-reading END in px-edge coordinates, in the arrays' px);
    `residue` its step in dots modulo a cell; `pitch` the device pitch beside it (px per cell)."""
    return cells_test(planes, axis, cross_px, end_px, (k - int(residue)) * pitch / k, pitch, 'line')


# ----------------------------------------------------------------------------- joints
def _lags(m):
    """the lags the joint test tries for a doubling of m px: the whole px next to m."""
    if not np.isfinite(m) or m < 1:
        return []
    lo, hi = int(np.floor(m)), int(np.ceil(m))
    if abs(m - round(m)) <= P.JOINT_LAG_ROUND_PX:
        lo = hi = int(round(m))
    return sorted({L for L in (lo, hi) if L >= 1})


def read_joint(planes: Sequence[np.ndarray], axis: str, position_px: float, cross_px, end_px,
               loss_px: float, pitch: float) -> SignReading:
    """the content's sign of one measured joint (module doc, the joint test; where the copy cannot be
    told from the content's accidental copies, the cell test at the joint's measured ENDs).  `axis`
    the analysis axis it was found on ('cols': a fixed scan column, along = x); `position_px` its
    position (px-edge coordinates); `cross_px`, `end_px` its polyline (band centres, the per-band
    END of the loss reading); `loss_px` the step read as a loss (modulo the device cell); `pitch` the
    device pitch.  The doubling reading's band is m = pitch - loss_px."""
    copy = copy_test(planes, axis, position_px, cross_px, loss_px, pitch)
    if not copy.stats.get('ambiguous'):
        return copy
    cells = cells_test(planes, axis, cross_px, end_px, pitch - loss_px, pitch, 'joint')
    stats = dict(test='cells', copy=copy.as_dict(), cells=cells.as_dict())
    return SignReading(cells.sign, cells.confidence, f'{copy.reason}; the cells: {cells.reason}',
                       cells.end_cells, stats)


def copy_test(planes: Sequence[np.ndarray], axis: str, position_px: float, cross_px, loss_px: float,
              pitch: float) -> SignReading:
    """the copy test of one joint (module doc, the joint test); `stats['ambiguous']` True where the
    joint's best copy and the content's accidental ones are both copies to the last bit."""
    cross_px = np.asarray(cross_px, float)
    m = pitch - loss_px
    lags = _lags(m)
    if cross_px.size < 1 or not np.isfinite(position_px) or not lags:
        return _unknown(f'no doubling band to test (m = {m:.2f} px)', test='copy')
    shape = planes[0].shape
    n_cross, n_along = (shape[0], shape[1]) if axis == 'cols' else (shape[1], shape[0])
    X0 = int(round(position_px))
    W = int(np.ceil(P.JOINT_SEARCH_CELLS * pitch))
    Lmax = max(lags)
    centres = [X0] + [X0 + s * int(round(o * pitch)) for o in P.JOINT_NULL_CELLS for s in (-1, 1)]
    a0 = max(0, min(centres) - W - Lmax - 1); a1 = min(n_along, max(centres) + W + Lmax + 2)
    windows = [c for c in centres if c - W - Lmax >= a0 and c + W + Lmax <= a1]
    if X0 not in windows or len(windows) < 1 + P.JOINT_MIN_NULL_WINDOWS:
        return _unknown(f'the joint test needs {P.JOINT_MIN_NULL_WINDOWS} windows beside the joint '
                        'inside the capture', test='copy', windows=len(windows) - 1)
    rows = []
    for c0, c1 in _segments(cross_px, n_cross, P.SIGN_SEGMENT_CELLS * pitch):
        num = {L: 0.0 for L in lags}; den = {L: 0.0 for L in lags}; var = 0.0
        for pl in planes:
            slab = _slab(pl, axis, c0, c1, a0, a1)
            v = float(slab.var())
            var += v
            for L in lags:
                d = (slab[:, :-L] - slab[:, L:]) ** 2              # d[:, x]: px x against px x + L (local)
                cd = np.concatenate([np.zeros(1), np.cumsum(d.sum(axis=0))])
                num[L] = num[L] + cd                               # num[L][X] - num[L][X - L]: the band [X - L, X)
                den[L] += 2.0 * v * (c1 - c0) * L
        best = []
        for c in windows:
            lo, hi = c - W - a0, c + W - a0 + 1                     # local edge indices X* of the window
            vals = []
            for L in lags:
                Xs = np.arange(max(lo, L), min(hi, a1 - a0 - L + 1))
                if Xs.size:
                    vals.append(np.min((num[L][Xs] - num[L][Xs - L]) / den[L]) if den[L] > 0 else np.nan)
            best.append(float(np.min(vals)) if vals else np.nan)
        rows.append(dict(var=var, joint=best[0], null=float(np.nanmedian(best[1:])) if np.isfinite(best[1:]).any() else np.nan))
    if not rows:
        return _unknown('no segment inside the capture', test='copy')
    var = np.array([r['var'] for r in rows]); jt = np.array([r['joint'] for r in rows]); nl = np.array([r['null'] for r in rows])
    valid = np.isfinite(jt) & np.isfinite(nl) & (var >= P.JOINT_MIN_VAR_FRACTION * np.median(var))
    reads = [_copy_reading(j, n) for j, n in zip(jt, nl)]
    stats = dict(test='copy', segments=len(rows), segments_valid=int(valid.sum()), lags_px=lags,
                 doubling_band_px=float(m),
                 copy_nmsd=float(np.median(jt[valid])) if valid.any() else None,
                 accidental_nmsd=float(np.median(nl[valid])) if valid.any() else None,
                 votes={r: int(sum(1 for x, v in zip(reads, valid) if v and x == r))
                        for r in ('loss', 'doubling', 'between', 'accidental')})
    if valid.sum() < P.SIGN_MIN_SEGMENTS:
        return _unknown(f'{int(valid.sum())} of {len(rows)} segments with content', **stats)
    reading = _copy_reading(stats['copy_nmsd'], stats['accidental_nmsd'])
    share = stats['votes'][reading] / float(valid.sum())
    levels = (f'NMSD {stats["copy_nmsd"]:.3g} at the joint against {stats["accidental_nmsd"]:.3g} beside it, '
              f'lag {lags} px')
    if reading == 'accidental':
        stats['ambiguous'] = True
        return _unknown(f'the copy cannot be told from the content\'s accidental copies, both equal to the '
                        f'last bit: {levels}', **stats)
    if reading == 'between':
        return _unknown(f'the joint\'s best copy lies between a copy and the content\'s accidental ones: '
                        f'{levels}', **stats)
    if reading == 'doubling':
        return SignReading(GAIN, share, f'the band of {m:.2f} px is repeated: {levels}; {share:.2f} of the '
                           'segments', 0, stats)
    return SignReading(LOSS, share, f'no copy of a {m:.2f} px band: {levels}; {share:.2f} of the segments',
                       0, stats)


def _copy_reading(j, n):
    """'doubling', 'loss', 'between' or 'accidental' from the joint's best copy j and the content's
    accidental copies n beside it (both NMSD)."""
    if j is None or n is None or not (np.isfinite(j) and np.isfinite(n)):
        return 'between'
    if n <= P.JOINT_COPY_FLOOR:
        # the content copies itself at this lag beside the joint: only a joint WITHOUT such a copy
        # says something (a doubling must leave one)
        return 'loss' if j > P.JOINT_COPY_FLOOR else 'accidental'
    q = j / n
    return 'doubling' if q < P.JOINT_Q_DOUBLE else 'loss' if q > P.JOINT_Q_LOSS else 'between'
