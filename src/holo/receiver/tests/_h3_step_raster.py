"""The synthetic step raster: random cell bits on a device raster with planted D and S.

Split out of `test_h3_step_terms` on 2026-11-24 so that the modules which build on it
(`test_h3_place_terms`) import no test module.  `render` draws random
cell bits on a device raster (k dots of `DOT_PX` px a cell, k = 2 and 3, a few hundred cells a
side) with planted dot lines dropped or repeated (D), turned by a few mrad, and then deletes or
repeats whole px rows and columns at fixed scan positions (S, lossy and doubling, on both scan
axes), with a Gaussian blur and seeded noise.  The truth is the planted schedule, returned beside
the planes.

Positions are in the detector's coordinates, px i spanning [i, i + 1) (`_signal.project` puts px
i's centre at i + 0.5): a boundary between px E - 1 and E reads E.

The generator is a shared stimulus: the receiver's tests and the sawtooth tool's
(`holo/sawtooth/tests`, in package form) import it.  The detector's measured builds of these
rasters left with the detector on 2026-11-26 (`holo/sawtooth/tests/_detect_rasters.py`).
Importing this module builds nothing.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter

DOT_PX = 4
THETA = 0.012          # the fixtures' turn, rad: the lattice moves about 10 px across the raster


# ----------------------------------------------------------------------------- the generator
def widths(n_cells, k, lines):
    w = np.full(n_cells, k, np.int64)
    for t, s, d in lines:
        w[t] = k - s * d
    return w


def joint_map(n_out, joints):
    """output px -> source px; a joint (X, l) shifts every output px from X on by l (l > 0 lost,
    l < 0 doubled), so the step reads at X."""
    shift = np.zeros(n_out, np.int64)
    for X, l in sorted(joints):
        shift[X:] += l
    return np.arange(n_out) + shift


def render(n_cells, k, lines_y=(), lines_x=(), joints_y=(), joints_x=(), theta=THETA, n_planes=3,
           seed=20261121, margin_cells=6, reg_px=1.0, blur=1.0, noise=12.0, dot_px=DOT_PX):
    rng = np.random.default_rng(seed)
    wy, wx = widths(n_cells, k, lines_y), widths(n_cells, k, lines_x)
    cy, cx = np.repeat(np.arange(n_cells), wy), np.repeat(np.arange(n_cells), wx)
    m = margin_cells * k * dot_px
    H, W = cy.size * dot_px + 2 * m, cx.size * dot_px + 2 * m
    Y, X = np.mgrid[0:H, 0:W].astype(np.float64) + 0.5
    c, s = np.cos(theta), np.sin(theta)
    yr = H / 2 + c * (Y - H / 2) - s * (X - W / 2) - m
    xr = W / 2 + s * (Y - H / 2) + c * (X - W / 2) - m
    rows, cols = joint_map(H, joints_y), joint_map(W, joints_x)
    shifts = (0.0, reg_px, -reg_px) if n_planes == 3 else (0.0,)      # the planes' registration
    planes = []
    for sh in shifts:
        bits = rng.integers(0, 2, (n_cells, n_cells))
        iy = np.floor((yr + sh) / dot_px).astype(np.int64)
        ix = np.floor((xr + sh) / dot_px).astype(np.int64)
        inside = (iy >= 0) & (iy < cy.size) & (ix >= 0) & (ix < cx.size)
        v = np.where(inside, 240.0 - 180.0 * bits[cy[np.clip(iy, 0, cy.size - 1)],
                                                  cx[np.clip(ix, 0, cx.size - 1)]], 240.0)
        v = gaussian_filter(v, blur) + rng.normal(0.0, noise, v.shape)
        v = v[np.clip(rows, 0, H - 1)][:, np.clip(cols, 0, W - 1)]
        planes.append(np.clip(np.rint(v), 0, 255).astype(np.uint8))
    truth = dict(H=H, W=W, m=m, theta=theta, k=k, dot_px=dot_px, widths=dict(rows=wy, cols=wx),
                 lines=dict(rows=list(lines_y), cols=list(lines_x)),
                 joints=dict(rows=list(joints_y), cols=list(joints_x)))
    return tuple(planes), truth


def true_end(truth, axis, t, cross):
    """the END of line t's cell (the start of cell t + 1) at the cross position `cross`."""
    c, s = np.cos(truth['theta']), np.sin(truth['theta'])
    H, W, m = truth['H'], truth['W'], truth['m']
    E = truth['widths'][axis][:t + 1].sum() * truth.get('dot_px', DOT_PX) + m
    if axis == 'rows':
        y = H / 2 + ((E - H / 2) + s * (cross - W / 2)) / c
    else:
        y = W / 2 + ((E - W / 2) - s * (cross - H / 2)) / c
    out = y
    for _ in range(4):
        out = y - sum(l for X, l in truth['joints'][axis] if X <= out)
    return out


def schedule(n_cells, gaps, first, seed):
    rng = np.random.default_rng(seed)
    t, out = first, []
    while t < n_cells - 4:
        out.append(t)
        t += int(rng.integers(gaps[0], gaps[1] + 1))
    return out


def mid_joints(n_cells, k, lines, fracs, size):
    """joints in the middle of the gaps at the given fractions of the schedule, far from a line."""
    edges = np.cumsum(widths(n_cells, k, lines)) * DOT_PX + 6 * k * DOT_PX
    ts = [t for t, _, _ in lines]
    at = [int(f * (len(ts) - 1)) for f in fracs]
    return [(int(0.5 * (edges[ts[i]] + edges[ts[i + 1]])), size) for i in at]
