"""annulus.py -- arm (4) of M0: STEP-TERMS-PLAN section 6.1's spectral annulus, centred per axis on the mean
pitch the profile's lines predict, as an instrument-local variant of the receiver's fit.

CREDIT: `lattice_reciprocal_axes` is a copy of holo.receiver.plugins.pose.lattice_reciprocal (this worktree,
pose.py 374-413, read 2026-11-21) with two parameters added; `fit_annulus` follows pose.fit_window_pose
(499-571) without a seed.  pose.py is not edited.  The profile's numbers are read from the blind list of
experiment 049 (scratch/e049-blind/stage5-cmy8-2400-p7.blind.lines.json, measure/e049_blind_steps), not
from the truth.

The rule (section 6.1): per axis a, over the profile's lines inside the spectral crop,
    centre_a     = prior * (1 - sum d / (k L_crop,a))      (pitch, level px a cell)
    half-width_a = min(0.22, sum d / (k L_crop,a))         (relative, as pose's `band`)
with k = 2 dots a cell and d = 1 dot a dropped line on this print, L_crop,a the crop's extent in cells on
that axis (its px over the declared level prior).  The 6 % gate stays around the DECLARED prior; the retry
arm's diagonal takes the same per-axis centre.  With no lines on an axis the plan says both expressions are
the declared prior and 0.22, bit for bit: the literal min(0.22, 0) would be a zero-width annulus, so an axis
with no line inside the crop takes 0.22 (the plan's stated identity; an interpretation, named in README).
Per-axis annulus: a frequency bin (fy, fx) belongs to the y axis when |fy| >= |fx|, else to x; its
eligibility is pose's radial test with that axis's centre and band.  With equal axes this is pose's own
expression, element by element, hence bit-identical (asserted on every crop the run fits, and by
check_identity.py).
"""
from __future__ import annotations

import json

import numpy as np

import arms_lib as L
from arms_lib import pose

K_DOTS = 2          # dots a cell: 600 dpi dots at 300 cells an inch; the blind list's params.k = 2
D_PER_LINE = 1      # dots lost a dropped line: the blind list's step_class 'dot' (J_drop_px 4.04 = one
                    # half-cell dot of 4.01 px, pitch.rows / pitch.cols of the blind list)
POSE_BAND = 0.22    # pose.lattice_reciprocal's default `band` (pose.py 375)


def lattice_reciprocal_axes(image, pitch_prior, centre_yx, band_yx, prior_f=None):
    """pose.lattice_reciprocal with the annulus's centre (a pitch) and half-width per axis."""
    gradient = pose._windowed_gradient(image)
    if prior_f is not None:
        rows = np.asarray(prior_f, np.float64)
        first, first_contrast = pose._zoom_peak(gradient, rows[0])
        second, second_contrast = pose._zoom_peak(gradient, rows[1])
        if first_contrast <= 0 or second_contrast <= 0:
            return None
        return pose._normalize_reciprocal(np.stack([first, second]))
    magnitude = np.abs(np.fft.rfft2(gradient))
    fy = np.fft.fftfreq(gradient.shape[0])[:, None]
    fx = np.fft.rfftfreq(gradient.shape[1])[None, :]
    radial = np.hypot(fy, fx)
    # --- the change: the centre and the band of the bin's own axis (pose: one scalar each)
    on_y = np.abs(fy) >= np.abs(fx)
    centre = np.where(on_y, 1.0 / centre_yx[0], 1.0 / centre_yx[1])
    band = np.where(on_y, float(band_yx[0]), float(band_yx[1]))
    eligible = ((radial > centre * (1.0 - band))
                & (radial < centre * (1.0 + band)))
    # --- from here pose.lattice_reciprocal verbatim
    if not eligible.any():
        return None
    first_map = np.where(eligible, magnitude, 0.0)
    iy, ix = np.unravel_index(int(np.argmax(first_map)), first_map.shape)
    if first_map[iy, ix] <= 0:
        return None
    first = np.array([float(fy[iy, 0]), float(fx[0, ix])])
    angles = np.arctan2(fy, fx)
    first_angle = float(np.arctan2(first[0], first[1]))
    distance = np.abs(
        ((angles - first_angle + np.pi / 2.0) % np.pi) - np.pi / 2.0)
    second_map = np.where(
        eligible & (distance > np.pi / 2.0 - np.deg2rad(20.0)),
        magnitude, 0.0)
    jy, jx = np.unravel_index(int(np.argmax(second_map)), second_map.shape)
    if second_map[jy, jx] <= 0:
        return None
    second = np.array([float(fy[jy, 0]), float(fx[0, jx])])
    first, _ = pose._zoom_peak(gradient, first)
    second, _ = pose._zoom_peak(gradient, second)
    return pose._normalize_reciprocal(np.stack([first, second]))


class BlindProfile:
    """The blind list's facts for page 7: the device pitch per axis, the dropped lines and their scan
    positions.  rows.points are [x, y] (the row line at scan column x lies at scan row y), cols.points are
    [y, x] (the list's conventions block)."""
    def __init__(self, path=L.BLIND_PATH):
        b = json.loads(path.read_text())
        self.source = str(path)
        self.dev_native = (float(b['pitch']['rows']['device_pitch_segments_px']),
                           float(b['pitch']['cols']['device_pitch_segments_px']))
        self.rows = [self._line(l) for l in b['rows']['lines'] if l['cls'] == 'drop']
        self.cols = [self._line(l) for l in b['cols']['lines'] if l['cls'] == 'drop']
        self.n = (len(self.rows), len(self.cols))
        self.field_cells = (L.NY, L.NX)
        self.mean_native = tuple(self.dev_native[a] * (1.0 - D_PER_LINE * self.n[a] / (K_DOTS * self.field_cells[a]))
                                 for a in (0, 1))

    @staticmethod
    def _line(l):
        p = np.asarray(l['points'], np.float64)
        o = np.argsort(p[:, 0])
        return p[o, 0], p[o, 1]          # (along, position)

    def lines_in(self, box_native):
        """The number of rows (cols) lines whose position at the box's centre lies inside the box."""
        y0, y1, x0, x1 = box_native
        yc, xc = 0.5 * (y0 + y1), 0.5 * (x0 + x1)
        ny = sum(1 for along, pos in self.rows if y0 <= float(np.interp(xc, along, pos)) < y1)
        nx = sum(1 for along, pos in self.cols if x0 <= float(np.interp(yc, along, pos)) < x1)
        return ny, nx


def annulus_terms(pixels, profile, scale, org_native):
    """Section 6.1's centre and half-width per axis for this window's spectral crop."""
    ly0, ly1, lx0, lx1 = L.spectral_box(pixels)
    s = float(scale)
    # the box's edges in native scan px (integer = pixel centre): level px i covers native [s i, s (i+1)) - 0.5
    box = (s * ly0 - 0.5 + org_native[0], s * ly1 - 0.5 + org_native[0],
           s * lx0 - 0.5 + org_native[1], s * lx1 - 0.5 + org_native[1])
    n = profile.lines_in(box)
    prior = pixels.pitch_prior
    L_crop = ((ly1 - ly0) / prior, (lx1 - lx0) / prior)
    centre, band, share = [], [], []
    for a in (0, 1):
        if n[a] == 0:
            centre.append(prior); band.append(POSE_BAND); share.append(0.0)
            continue
        q = D_PER_LINE * n[a] / (K_DOTS * L_crop[a])
        centre.append(prior * (1.0 - q)); band.append(min(POSE_BAND, q)); share.append(q)
    return dict(lines=list(n), L_crop_cells=[round(v, 3) for v in L_crop], share=share,
                centre_yx=tuple(centre), band_yx=tuple(band), box_native=[round(v, 2) for v in box])


def fit_annulus(pixels, centre_yx, band_yx):
    """pose.fit_window_pose (no seed) with the annulus per axis; the 6 % gate around the declared prior;
    the retry arm's diagonal at the same per-axis centre.  Returns (segment, route, blind freq, freq)."""
    prior = pixels.pitch_prior
    spec = L.spectral_of(pixels)
    if min(spec.shape) < pose.MIN_SPECTRAL_PERIODS * prior:
        return None, 'too_small', None, None
    blind = lattice_reciprocal_axes(spec, prior, centre_yx, band_yx)
    g = L.gated(blind, prior, L.GATE_DEFAULT)
    route, freq = 'blind', blind
    if g is None:
        retry_f = np.array([[1.0 / centre_yx[0], 0.0], [0.0, 1.0 / centre_yx[1]]], np.float64)
        freq = lattice_reciprocal_axes(spec, prior, centre_yx, band_yx, prior_f=retry_f)
        g = L.gated(freq, prior, L.GATE_DEFAULT)
        route = 'retry_centre' if g is not None else 'refused'
    return L.finish(pixels, g), route, blind, freq


def assert_identity(pixels):
    """With no lines the variant is pose's own: the reciprocal bit for bit, and the whole fit's pose."""
    prior = pixels.pitch_prior
    spec = L.spectral_of(pixels)
    a = pose.lattice_reciprocal(spec, prior)
    b = lattice_reciprocal_axes(spec, prior, (prior, prior), (POSE_BAND, POSE_BAND))
    assert (a is None and b is None) or (a is not None and b is not None and np.array_equal(a, b)), (a, b)
    seg_r = pose.fit_window_pose(pixels, None).segment
    seg_m, _route, _b, _f = fit_annulus(pixels, (prior, prior), (POSE_BAND, POSE_BAND))
    assert (seg_r is None) == (seg_m is None)
    if seg_r is not None:
        assert seg_r.pose == seg_m.pose and seg_r.pitch_yx_px == seg_m.pitch_yx_px, (seg_r, seg_m)
        assert seg_r.phase_contrast == seg_m.phase_contrast
    return True
