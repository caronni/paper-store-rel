#!/usr/bin/env python3
"""Toner-dot articulation and printer dot-grid test on the 2400-dpi scans of
the stage-5 cmy8 sheets (the 1.95 %-small AltaLink print).

Run from the project root:
    PYTHONPATH=src:. env/bin/python scratch/typed-11-11/dots-2400/grid/dots_grid.py [--pages 2,5] [--e046]

Read-only on the scans, the ground truth and the tree.  Writes results.json and
PNG figures next to this file, caches under the machine-4-run/work folder.

Density: D = -log10((v + 0.5) / 255.5) per RGB channel, v the uint8 value.
Toner amounts: D unmixed per strip with a linear model D = b + bits @ K fitted
at the cell centres (K 3x3, bits C,M,Y in {0,1}); amount 1.0 = the strip's mean
density increment of one toner layer.  Cyan is read mostly from red, magenta
from green, yellow from blue; the unmixing uses all three.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import pickle
import sys
import time
import collections

import numpy as np
import tifffile
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path("<repo>")
OUT = ROOT / "scratch/typed-11-11/dots-2400/grid"
SCANS = ROOT / "scratch/typed-11-11"
GTDIR = ROOT / "bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol"
WORK = pathlib.Path("<tmp>/machine-4-run/work")
SNAP = WORK.parent / "facts-0038.npz"
E046 = ROOT / "scratch/e046"

PLANES = "CMY"
SPC = 32                      # profile samples per cell
NCELL_Y, NCELL_X = 3328, 2304


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ----------------------------------------------------------------- inputs
def density(v):
    return -np.log10((v.astype(np.float32) + 0.5) / 255.5)


class Scan:
    def __init__(self, path):
        self.path = path
        self.tif = tifffile.TiffFile(str(path))
        self.mm = self.tif.pages[0].asarray(out="memmap")
        self.shape = self.mm.shape

    def crop(self, y0, y1, x0, x1):
        y0, x0 = max(0, int(y0)), max(0, int(x0))
        y1, x1 = min(self.shape[0], int(y1)), min(self.shape[1], int(x1))
        return (y0, x0), density(np.asarray(self.mm[y0:y1, x0:x1]))


def gt_cells(path, cell_dots=2):
    g = np.load(path)
    bits = np.unpackbits(g, axis=2, bitorder="big")       # [3, Ydots, Xdots]
    return bits[:, ::cell_dots, ::cell_dots].astype(np.uint8)  # [3, Ycells, Xcells]


def load_placements(snap_path, cache_name):
    cache = WORK / cache_name
    if cache.exists():
        facts = pickle.load(open(cache, "rb"))
    else:
        from holo.receiver import snapshot
        facts = snapshot.read(pathlib.Path(snap_path))
    return [f for f in facts if type(f).__name__ == "Placement"]


def prior_affine(placements, page, scale):
    """Global LS affine page cells (edge convention) -> native px, times scale.
    Returns M (2x3): [py, px] = M @ [cy, cx, 1]."""
    src, dst = [], []
    for p in placements:
        if p.page != page:
            continue
        a = np.array(p.native_affine).reshape(2, 3)
        lc = np.asarray(p.local_cells_yx)
        base = np.asarray(p.page_origin_yx, float)
        if lc.size:
            pts = base + np.percentile(lc, [10, 50, 90], axis=0)
        else:
            pts = base[None]
        for q in pts:
            src.append([q[0] + 0.5, q[1] + 0.5, 1.0])
            dst.append(a[:, :2] @ (q + 0.5) + a[:, 2])
    src, dst = np.array(src), np.array(dst)
    M = np.linalg.lstsq(src, dst, rcond=None)[0].T
    M = M * scale
    if scale == 2:
        M[:, 2] += 0.5
    return M


def apply(M, cy, cx):
    return (M[0, 0] * cy + M[0, 1] * cx + M[0, 2],
            M[1, 0] * cy + M[1, 1] * cx + M[1, 2])


# ----------------------------------------------------------------- registration
def render(bits_blk, M, by0, bx0, org, shape):
    """Template: each crop pixel takes the bits of the cell it falls in
    (planes x H x W), zero outside the block. M maps page cells -> scan px."""
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float64)
    yy += org[0]
    xx += org[1]
    A = M[:, :2]
    Ai = np.linalg.inv(A)
    dy, dx = yy - M[0, 2], xx - M[1, 2]
    cy = Ai[0, 0] * dy + Ai[0, 1] * dx - by0
    cx = Ai[1, 0] * dy + Ai[1, 1] * dx - bx0
    iy, ix = np.floor(cy).astype(int), np.floor(cx).astype(int)
    H, W = bits_blk.shape[1:]
    ok = (iy >= 0) & (iy < H) & (ix >= 0) & (ix < W)
    out = np.zeros((bits_blk.shape[0],) + shape, np.float32)
    for p in range(bits_blk.shape[0]):
        t = np.zeros(shape, np.float32)
        t[ok] = bits_blk[p][iy[ok], ix[ok]]
        out[p] = t
    return out, ok


def xcorr_shift(img, tmpl, ok, maxs):
    """Shift s (dy, dx) maximising sum_planes corr(img(p+s), tmpl(p)), |s|<=maxs.
    img, tmpl: [3,H,W]. Returns (dy, dx, peak_ncc, second_ratio)."""
    H, W = img.shape[1:]
    acc = np.zeros((H, W))
    num_norm = 0.0
    for p in range(3):
        a = img[p] - img[p][ok].mean()
        t = np.where(ok, tmpl[p] - tmpl[p][ok].mean(), 0.0)
        fa, ft = np.fft.rfft2(a), np.fft.rfft2(t)
        acc += np.fft.irfft2(fa * np.conj(ft), s=(H, W))
        num_norm += math.sqrt((t ** 2).sum() * (a[ok] ** 2).sum())
    acc /= num_norm
    sy = np.r_[0:maxs + 1, -maxs:0]
    sub = acc[np.ix_(sy % H, sy % W)]
    j = np.unravel_index(np.argmax(sub), sub.shape)
    dy, dx = sy[j[0]], sy[j[1]]
    pk = sub[j]
    # sub-pixel parabolic
    def para(m1, c, p1):
        d = m1 - 2 * c + p1
        return 0.0 if d == 0 else 0.5 * (m1 - p1) / d
    fy = para(acc[(dy - 1) % H, dx % W], pk, acc[(dy + 1) % H, dx % W])
    fx = para(acc[dy % H, (dx - 1) % W], pk, acc[dy % H, (dx + 1) % W])
    # second peak outside a 6 px radius
    sub2 = sub.copy()
    yy, xx = np.meshgrid(sy, sy, indexing="ij")
    sub2[(np.abs(yy - dy) < 6) & (np.abs(xx - dx) < 6)] = -1
    return dy + fy, dx + fx, float(pk), float(sub2.max() / pk)


def lock_block(scan, bits, M, by0, bx0, n, margin):
    """Correlate an n x n cell block, search +-margin px. Returns the shift."""
    blk = bits[:, by0:by0 + n, bx0:bx0 + n]
    corners = [apply(M, by0 + a, bx0 + b) for a in (0, n) for b in (0, n)]
    ys = [c[0] for c in corners]
    xs = [c[1] for c in corners]
    org, img = scan.crop(min(ys) - margin, max(ys) + margin, min(xs) - margin, max(xs) + margin)
    img = np.moveaxis(img, 2, 0)
    tmpl, ok = render(blk, M, by0, bx0, org, img.shape[1:])
    return xcorr_shift(img, tmpl, ok, margin), (org, img, tmpl, ok)


def orient(scan, bits, M0, log_prefix=""):
    """The 2400 scans are separate passes: try the 1200 prior as is and turned
    180 degrees on the glass; keep the one whose centre block locks."""
    Hs, Ws = scan.shape[:2]
    M180 = M0.copy()
    M180[:, :2] *= -1
    M180[:, 2] = np.array([Hs - 1, Ws - 1]) - M0[:, 2]
    best = None
    for nm, M in (("rot0", M0), ("rot180", M180)):
        (dy, dx, pk, r2), _ = lock_block(scan, bits, M, 1600 - 64, 1150 - 64, 128, 1100)
        log(log_prefix, "orientation", nm, "ncc", round(pk, 4), "shift", round(dy, 1), round(dx, 1))
        if best is None or pk > best[2]:
            best = (nm, M, pk)
    return best


def page_lock(scan, bits, M0, log_prefix=""):
    """Coarse lock on 5 blocks (large search), then an affine correction."""
    n = 128
    centres = [(1600, 1150), (500, 400), (500, 1900), (2800, 400), (2800, 1900)]
    src, dst, info = [], [], []
    for (cy, cx) in centres:
        (dy, dx, pk, r2), _ = lock_block(scan, bits, M0, cy - n // 2, cx - n // 2, n, 1100)
        py, px = apply(M0, cy, cx)
        src.append([cy, cx, 1.0])
        dst.append([py + dy, px + dx])
        info.append(dict(cell=(cy, cx), shift_px=(round(dy, 2), round(dx, 2)), ncc=round(pk, 4),
                         second_over_first=round(r2, 3)))
        log(log_prefix, "block", (cy, cx), "shift", round(dy, 2), round(dx, 2), "ncc", round(pk, 3), "2nd/1st", round(r2, 3))
    src, dst = np.array(src), np.array(dst)
    M = np.linalg.lstsq(src, dst, rcond=None)[0].T
    res = dst - (src @ M.T)
    return M, info, float(np.sqrt((res ** 2).sum(1).mean()))


def page_identity(scan, M, gts, ncell=128):
    """NCC at the locked position for every candidate page's ground truth."""
    cy, cx = 1600, 1150
    out = {}
    for k, bits in gts.items():
        (dy, dx, pk, r2), _ = lock_block(scan, bits, M, cy - ncell // 2, cx - ncell // 2, ncell, 24)
        out[k] = round(pk, 4)
    return out


def local_affine(scan, bits, M, y0, x0, H, W, sub=64, iters=2):
    """Refine M over the strip by sub-block shifts, LS affine; returns M, rms."""
    for it in range(iters):
        src, dst = [], []
        for by in range(y0, y0 + H, sub):
            for bx in range(x0, x0 + W, sub):
                (dy, dx, pk, r2), _ = lock_block(scan, bits, M, by, bx, sub, 12 if it == 0 else 4)
                c = (by + sub / 2, bx + sub / 2)
                py, px = apply(M, *c)
                src.append([c[0], c[1], 1.0])
                dst.append([py + dy, px + dx])
        src, dst = np.array(src), np.array(dst)
        M = np.linalg.lstsq(src, dst, rcond=None)[0].T
        res = dst - (src @ M.T)
    return M, float(np.sqrt((res ** 2).sum(1).mean())), len(src)


# ----------------------------------------------------------------- strip measurement
def strip_profiles(scan, bits, M, y0, x0, H, W, axis):
    """axis 'x': per cell row r in [y0, y0+H), a profile along x over cells
    [x0-1, x0+W+1) sampled SPC per cell, averaged over 5 lines across the row
    (+-0.25 cell).  axis 'y': the transpose (per column, along y).
    Returns D-profiles [3ch, nlines, nsamp] and the crop for centres."""
    pad = 2
    corners = [apply(M, y0 + a, x0 + b) for a in (-pad, H + pad) for b in (-pad, W + pad)]
    ys = [c[0] for c in corners]
    xs = [c[1] for c in corners]
    org, img = scan.crop(min(ys) - 8, max(ys) + 8, min(xs) - 8, max(xs) + 8)
    img = np.moveaxis(img, 2, 0)
    L = W if axis == "x" else H
    n = H if axis == "x" else W
    u = (np.arange((L + 2) * SPC) + 0.5) / SPC - 1.0          # cells from strip start along axis
    dv = np.array([-0.25, -0.125, 0.0, 0.125, 0.25])
    prof = np.zeros((3, n, u.size), np.float32)
    for k in range(n):
        acc = np.zeros((3, u.size))
        for d in dv:
            if axis == "x":
                cy = y0 + k + 0.5 + d + 0 * u
                cx = x0 + u
            else:
                cy = y0 + u
                cx = x0 + k + 0.5 + d + 0 * u
            py, px = apply(M, cy, cx)
            co = np.vstack([py - org[0], px - org[1]])
            for c in range(3):
                acc[c] += ndimage.map_coordinates(img[c], co, order=1, mode="nearest")
        prof[:, k] = acc / dv.size
    return u, prof, org, img


def centre_values(img, org, M, y0, x0, H, W):
    """Mean density over a 3x3 px patch at each cell centre: [3, H, W]."""
    cy, cx = np.mgrid[y0:y0 + H, x0:x0 + W].astype(float) + 0.5
    py, px = apply(M, cy, cx)
    out = np.zeros((3, H, W))
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            co = np.vstack([(py - org[0] + oy).ravel(), (px - org[1] + ox).ravel()])
            for c in range(3):
                out[c] += ndimage.map_coordinates(img[c], co, order=1).reshape(H, W)
    return out / 9


def unmix_fit(dc, b):
    """dc: [3ch, N] centre densities, b: [3planes, N] bits.  D = base + b^T K."""
    X = np.vstack([np.ones(b.shape[1]), b]).T.astype(float)
    coef = np.linalg.lstsq(X, dc.T, rcond=None)[0]           # [4, 3ch]
    base, K = coef[0], coef[1:]                              # K [planes, ch]
    return base, K


def unmix(D, base, K):
    """D: [3ch, ...] -> amounts [3planes, ...] solving D - base = a @ K."""
    sh = D.shape
    Dm = D.reshape(3, -1).T - base
    a = np.linalg.solve(K.T, Dm.T)                           # K^T a = d
    return a.reshape((3,) + sh[1:])


def crossings(seg, thr):
    """seg [N, S] profiles, find first rising and last falling crossing of thr.
    Returns rise, fall in samples (nan when absent)."""
    above = seg > thr
    N, S = seg.shape
    d = np.diff(above.astype(np.int8), axis=1)               # +1 rising at j->j+1, -1 falling
    rise = np.full(N, np.nan)
    fall = np.full(N, np.nan)
    has_r = (d == 1).any(1)
    has_f = (d == -1).any(1)
    jr = np.argmax(d == 1, axis=1)
    jf = S - 2 - np.argmax((d == -1)[:, ::-1], axis=1)
    idx = np.arange(N)
    for has, j, out in ((has_r, jr, rise), (has_f, jf, fall)):
        a, b = seg[idx, j], seg[idx, np.minimum(j + 1, S - 1)]
        frac = (thr - a) / np.where(b != a, b - a, 1)
        out[has] = (j + frac)[has]
    return rise, fall


def measure_strip(scan, bits, M, y0, x0, H, W, axis):
    u, prof, org, img = strip_profiles(scan, bits, M, y0, x0, H, W, axis)
    dc = centre_values(img, org, M, y0, x0, H, W)
    b = bits[:, y0:y0 + H, x0:x0 + W]
    base, K = unmix_fit(dc.reshape(3, -1), b.reshape(3, -1))
    amt_c = unmix(dc, base, K)                               # [3, H, W]
    amt_p = unmix(prof, base, K)                             # [3, n, samples]
    if axis == "y":                                          # lines are columns
        b_l = np.transpose(b, (0, 2, 1))                     # [3, W, H]: line, along
        amt_cl = np.transpose(amt_c, (0, 2, 1))
    else:
        b_l, amt_cl = b, amt_c
    sx = math.hypot(M[0, 1], M[1, 1]) if axis == "x" else math.hypot(M[0, 0], M[1, 0])
    n, L = b_l.shape[1:]
    res = dict(axis=axis, y0=y0, x0=x0, H=H, W=W, px_per_cell=sx, base=base.tolist(), K=K.tolist(),
               planes={})
    s0 = SPC  # sample index of strip cell 0 start (u = 0)
    for p in range(3):
        bl = b_l[p].astype(int)
        z = amt_cl[p][bl == 0]
        o = amt_cl[p][bl == 1]
        thr = 0.5 * (np.median(z) + np.median(o))
        P = amt_p[p]
        # ---- edges between c and c+1 (strip-local c), window centre(c) -> centre(c+1)
        cc = np.arange(L - 1)
        k0 = s0 + cc * SPC + SPC // 2                       # sample index of centre of c
        win = k0[:, None] + np.arange(SPC + 1)[None]          # [L-1, 33]
        seg = P[:, win]                                      # [n, L-1, 33]
        dif = bl[:, 1:] - bl[:, :-1]                         # +1 rising, -1 falling
        edges = []
        for sign in (1, -1):
            li, ci = np.nonzero(dif == sign)
            sg = seg[li, ci] if sign == 1 else -seg[li, ci]
            r, _ = crossings(sg, thr if sign == 1 else -thr)
            ok = ~np.isnan(r)
            pos = (k0[ci] + r)[ok] / SPC - 1.0 + 0.5 / SPC  # cells from strip start (u)
            # u of sample k is (k+0.5)/SPC - 1
            edges.append(dict(line=li[ok], col=ci[ok], pos=pos, sign=sign))
        # ---- isolated 1-cells along the axis: 0 1 0
        li, ci = np.nonzero((bl[:, 1:-1] == 1) & (bl[:, :-2] == 0) & (bl[:, 2:] == 0))
        ci = ci + 1
        k0 = s0 + (ci - 1) * SPC + SPC // 2                   # centre of c-1
        win = k0[:, None] + np.arange(2 * SPC + 1)[None]
        sg = P[li[:, None], win]
        r, f = crossings(sg, thr)
        # a resolved bump: the window starts and ends below the threshold and the
        # first rise precedes the last fall
        resolved = ~(np.isnan(r) | np.isnan(f)) & (sg[:, 0] < thr) & (sg[:, -1] < thr)
        resolved &= np.nan_to_num(f) > np.nan_to_num(r)
        width = np.where(resolved, (f - r) / SPC * sx, 0.0)
        centre = ((k0 + 0.5 * (r + f)) + 0.5) / SPC - 1.0      # cells
        peak = sg[:, SPC // 2:SPC // 2 + SPC + 1].max(1)       # max over the cell's own extent
        absent = peak < thr                                    # never reaches the threshold
        res["planes"][PLANES[p]] = dict(
            thr=float(thr), z_med=float(np.median(z)), o_med=float(np.median(o)),
            edges=edges, iso=dict(line=li, col=ci, width=width, centre=centre, peak=peak,
                                  resolved=resolved, absent=absent,
                                  amt=amt_cl[p][li, ci]),
            amt_c=amt_cl[p], bits=bl)
    res["_img"] = (org, img)
    return res


# ----------------------------------------------------------------- statistics
def rayleigh_scan(pos_lists, mods):
    """pos_lists: list of arrays (px) each with its own phase.  Returns per
    modulus: total Z = sum n R^2, pooled R = sqrt(Z / N)."""
    Z = np.zeros(mods.size)
    N = sum(p.size for p in pos_lists)
    for pos in pos_lists:
        if pos.size == 0:
            continue
        ph = 2 * np.pi * pos[None, :] / mods[:, None]
        C, S = np.cos(ph).sum(1), np.sin(ph).sum(1)
        Z += (C ** 2 + S ** 2) / pos.size
    return Z, np.sqrt(Z / max(N, 1))


def dft_period(series, periods):
    s = series - np.nanmean(series)
    s = np.nan_to_num(s)
    c = np.arange(s.size)
    pw = np.array([abs((s * np.exp(-2j * np.pi * c / P)).sum()) ** 2 for P in periods])
    return pw / (s.size * max(s.var(), 1e-12))


def fold(series, cols, P, nb=None):
    nb = nb or int(round(P))
    ph = (cols % P) / P
    b = np.minimum((ph * nb).astype(int), nb - 1)
    m = np.array([np.nanmean(series[b == i]) if (b == i).any() else np.nan for i in range(nb)])
    return m


# ----------------------------------------------------------------- page driver
def strips_plan():
    xs = [(y0, x0, 128, 512, "x") for y0 in (600, 1600, 2600) for x0 in (256, 1408)]
    ys = [(y0, x0, 512, 128, "y") for y0 in (500, 2100) for x0 in (300, 1100, 1900)]
    return xs + ys


def run_page(fileno, pages_gt, placements, figs):
    page = fileno - 1
    scan = Scan(SCANS / f"stage5-cmy8-2400-p{fileno}.tiff")
    bits = pages_gt[page]
    M0 = prior_affine(placements, page, 2)
    log("p%d prior affine" % fileno, M0.round(4).tolist())
    rot, M0, _ = orient(scan, bits, M0, "p%d" % fileno)
    M, lock_info, lock_rms = page_lock(scan, bits, M0, "p%d" % fileno)
    log("p%d page affine" % fileno, M.round(4).tolist(), "rms", round(lock_rms, 2))
    ident = page_identity(scan, M, pages_gt)
    log("p%d identity ncc" % fileno, ident)
    out = dict(file=str(scan.path), page=page, orientation_vs_1200=rot, prior_affine=M0.tolist(), page_affine=M.tolist(),
               lock_blocks=lock_info, lock_rms_px=lock_rms, identity_ncc=ident, strips=[])
    meas = []
    for (y0, x0, H, W, ax) in strips_plan():
        Ml, rms, nb = local_affine(scan, bits, M, y0, x0, H, W)
        r = measure_strip(scan, bits, Ml, y0, x0, H, W, ax)
        r["affine"] = Ml.tolist()
        r["affine_rms_px"] = rms
        log("p%d strip" % fileno, (y0, x0, H, W, ax), "affine rms", round(rms, 3), "px/cell", round(r["px_per_cell"], 4))
        meas.append(r)
    return out, meas, scan, bits


# ----------------------------------------------------------------- per-strip boundary analysis
TRIM = 24          # boundaries dropped at each strip end (trend window half-width)
MODS4 = np.arange(3.80, 4.20, 0.0005)
MODS2 = np.arange(1.90, 2.10, 0.00025)
PERIODS = np.arange(6.0, 60.0, 0.01)


def movavg_nan(x, w=47):
    v = np.nan_to_num(x)
    k = (~np.isnan(x)).astype(float)
    ker = np.ones(w)
    return np.convolve(v, ker, "same") / np.maximum(np.convolve(k, ker, "same"), 1)


def saw_fit(y, c, P0):
    """Least-squares sawtooth y = a*(frac(c/P + phi) - 0.5) + b near P0.
    a is the signed peak-to-peak amplitude (px)."""
    ok = ~np.isnan(y)
    y, c = y[ok], c[ok].astype(float)
    best = None
    phis = np.arange(0, 1, 0.005)
    for P in np.arange(P0 - 0.4, P0 + 0.4001, 0.01):
        S = ((c[None, :] / P + phis[:, None]) % 1.0) - 0.5          # [nphi, N]
        Sm = S - S.mean(1, keepdims=True)
        ym = y - y.mean()
        a = (Sm * ym).sum(1) / (Sm ** 2).sum(1)
        ss = ((ym[None] - a[:, None] * Sm) ** 2).sum(1)
        j = np.argmin(ss)
        if best is None or ss[j] < best[0]:
            best = (ss[j], P, phis[j], a[j])
    ss, P, phi, a = best
    r2 = 1 - ss / ((y - y.mean()) ** 2).sum()
    return dict(period_cells=float(P), phase=float(phi), p2p_px=float(a), r2=float(r2),
                resid_rms_px=float(math.sqrt(ss / y.size)), n=int(y.size))


PCOMB = 23.5      # comb period used only to fill gaps between detected narrow columns


def fill_comb(colw, detected, P):
    """Complete a comb of narrow columns from the detected ones: a gap of about
    n periods gets n-1 columns inserted, each at the narrowest column within
    +-1 of the even spacing; the ends are extended the same way."""
    L = colw.size
    d = np.nonzero(detected)[0]
    out = detected.copy()
    sp = np.diff(d)
    if ((sp >= 22) & (sp <= 25)).sum() < 3:      # no comb to complete
        return out
    def pick(t):
        lo, hi = max(1, int(round(t)) - 1), min(L - 2, int(round(t)) + 1)
        if lo > hi:
            return None
        seg = colw[lo:hi + 1]
        if np.all(np.isnan(seg)):
            return None
        return lo + int(np.nanargmin(seg))
    for a, b in zip(d[:-1], d[1:]):
        n = int(round((b - a) / P))
        for j in range(1, n):
            k = pick(a + j * (b - a) / n)
            if k is not None:
                out[k] = True
    t = d[0] - P
    while t >= 1:
        k = pick(t)
        if k is not None:
            out[k] = True
        t -= P
    t = d[-1] + P
    while t <= L - 2:
        k = pick(t)
        if k is not None:
            out[k] = True
        t += P
    return out


def boundary_strip(m):
    """Per plane: boundary residuals (rising/falling averaged, px), detrended,
    boundary-defined column widths, narrow flags, period, sawtooth fit."""
    s = m["px_per_cell"]
    L = m["W"] if m["axis"] == "x" else m["H"]
    g0 = m["x0"] if m["axis"] == "x" else m["y0"]
    out = dict(axis=m["axis"], start=g0, L=L, px_per_cell=s, planes={})
    for pl in PLANES:
        q = m["planes"][pl]
        resid, cnt = [], []
        for e in q["edges"]:
            rr = e["pos"] - (e["col"] + 1)
            sm = np.bincount(e["col"], rr, L - 1)
            k = np.bincount(e["col"], None, L - 1)
            resid.append(np.where(k > 0, sm / np.maximum(k, 1), np.nan) * s)
            cnt.append(k)
        bres = 0.5 * (resid[0] + resid[1])                     # px, boundary c|c+1, c=0..L-2
        gain = 0.5 * (resid[1] - resid[0])                     # px, falling minus rising / 2 = half the spread
        trend = movavg_nan(bres)
        bdet = bres - trend
        cb = np.arange(L - 1)
        inner = (cb >= TRIM) & (cb < L - 1 - TRIM)
        bdet_i = np.where(inner, bdet, np.nan)
        # column width of strip cell c (c=1..L-2): boundary c minus boundary c-1
        colw = np.full(L, np.nan)
        colw[1:L - 1] = s + bres[1:] - bres[:-1]
        detected = colw < 0.8 * s
        narrow = fill_comb(colw, detected, PCOMB)
        # period by DFT of the detrended residual
        yy = np.nan_to_num(bdet_i - np.nanmean(bdet_i))
        pw = np.array([abs((yy * np.exp(-2j * np.pi * cb / P)).sum()) ** 2 for P in PERIODS])
        pw /= (np.isfinite(bdet_i).sum() * np.nanvar(bdet_i))
        band = PERIODS >= 8
        P = float(PERIODS[np.argmax(np.where(band, pw, -1))])
        fit_b = saw_fit(bdet_i, cb, P)
        # cell-centre residual: mean of its two boundaries
        cen = np.full(L, np.nan)
        cen[1:L - 1] = 0.5 * (bdet[1:] + bdet[:-1])
        cc = np.arange(L)
        cen_i = np.where((cc > TRIM) & (cc < L - 1 - TRIM), cen, np.nan)
        fit_c = saw_fit(cen_i, cc, fit_b["period_cells"])
        nc = np.nonzero(narrow & (cc > 0) & (cc < L - 1))[0]
        nd = np.nonzero(detected & (cc > 0) & (cc < L - 1))[0]
        spacing = float((nc[-1] - nc[0]) / (len(nc) - 1)) if len(nc) > 1 else float("nan")
        # step at a narrow column free of the selection: boundaries k+1..k+4 against k-6..k-3
        steps, epoch = [], []
        for k in nd:
            if k - 11 >= 1 and k + 12 <= L - 1:
                epoch.append(colw[k - 11:k + 12])
            if k - 6 >= 0 and k + 5 <= L - 2:
                after, before = np.nanmean(bdet[k + 1:k + 5]), np.nanmean(bdet[k - 6:k - 2])
                steps.append(-(after - before) / (1 - 6 / PCOMB))
        epoch = np.nanmean(np.array(epoch), 0) if epoch else np.full(23, np.nan)
        out["planes"][pl] = dict(
            bres=bres, bdet=bdet, trend=trend, colw=colw, narrow=narrow, gain=gain,
            narrow_global=(g0 + nc).tolist(), n_narrow=int(len(nc)), n_detected=int(len(nd)),
            spacings=np.diff(nd).tolist(),
            narrow_mean_spacing_cells=spacing,
            step_unbiased_median_px=float(np.nanmedian(steps)) if steps else float("nan"),
            epoch_colw_k_minus11_to_plus11=epoch,
            colw_narrow_median_px=float(np.nanmedian(colw[narrow])) if narrow.any() else float("nan"),
            colw_normal_median_px=float(np.nanmedian(colw[~narrow & ~np.isnan(colw)])),
            dft_best_period_cells=P, dft_power_best=float(pw[np.argmax(np.where(band, pw, -1))]),
            dft_power_median=float(np.median(pw[band])),
            dft_power_at_25_6=float(np.interp(25.6, PERIODS, pw)),
            dft_power_at_12_8=float(np.interp(12.8, PERIODS, pw)),
            dft_power_at_half_best=float(np.interp(P / 2, PERIODS, pw)) if P / 2 >= 6 else float("nan"),
            saw_boundary=fit_b, saw_centre=fit_c,
            trend_range_px=float(np.nanmax(trend[inner]) - np.nanmin(trend[inner])),
            edge_gain_median_px=float(np.nanmedian(gain)),
            plane_offset_median_px=float(np.nanmedian(bres)),
            _pw=pw)
    return out


def edge_grid(Bs, meas):
    """Rayleigh scan on boundary positions (detrended, mean over the strip's
    lines) and, for reference, on single edges.  Per axis and plane, strips
    pooled with their own phases (Z summed)."""
    out = {}
    for ax in ("x", "y"):
        out[ax] = {}
        bs = [b for b in Bs if b["axis"] == ax]
        ms = [m for m in meas if m["axis"] == ax]
        s = float(np.mean([b["px_per_cell"] for b in bs]))
        for pl in PLANES:
            lists = []
            for b in bs:
                q = b["planes"][pl]
                cb = np.arange(b["L"] - 1)
                ok = (cb >= TRIM) & (cb < b["L"] - 1 - TRIM) & ~np.isnan(q["bdet"])
                lists.append(((cb + 1) * b["px_per_cell"] + q["bdet"])[ok])
            single = []
            for m in ms:
                for e in m["planes"][pl]["edges"]:
                    single.append(e["pos"] * m["px_per_cell"])
            d = {}
            for nm, L_ in (("boundary_means", lists), ("single_edges", single)):
                Z4, R4 = rayleigh_scan(L_, MODS4)
                Z2, R2 = rayleigh_scan(L_, MODS2)
                j4, j2 = int(np.argmax(Z4)), int(np.argmax(Z2))
                N = int(sum(l.size for l in L_))
                d[nm] = dict(n=N, px_per_cell=s,
                             best_mod_near4_px=float(MODS4[j4]), R_best4=float(R4[j4]), Z_best4=float(Z4[j4]),
                             R_at_4000=float(np.interp(4.0, MODS4, R4)),
                             R_at_half_cell=float(np.interp(s / 2, MODS4, R4)), half_cell_px=s / 2,
                             best_mod_near2_px=float(MODS2[j2]), R_best2=float(R2[j2]),
                             R_at_2000=float(np.interp(2.0, MODS2, R2)),
                             R_at_quarter_cell=float(np.interp(s / 4, MODS2, R2)),
                             dots_per_cell_at_best4=float(s / MODS4[j4]),
                             R_null_expected=float(1 / math.sqrt(max(N / max(len(L_), 1), 1))))
                d[nm]["_R4"] = R4
                d[nm]["_R2"] = R2
                d[nm]["_lists"] = L_
            out[ax][pl] = d
    return out


def agreement(Bs):
    """Narrow-column coincidence between planes in a strip and between strips
    covering the same columns (same plane)."""
    res = dict(between_planes=[], between_strips=[])
    for b in Bs:
        for a_, c_ in (("C", "M"), ("C", "Y"), ("M", "Y")):
            A = set(b["planes"][a_]["narrow_global"])
            Cc = set(b["planes"][c_]["narrow_global"])
            if A and Cc:
                ex = len(A & Cc) / min(len(A), len(Cc))
                near = sum(1 for v in A if {v - 1, v, v + 1} & Cc) / len(A)
                res["between_planes"].append(dict(strip="%s@%d" % (b["axis"], b["start"]), pair=a_ + c_,
                                                  exact=ex, within1=near, nA=len(A), nB=len(Cc)))
    for i, b1 in enumerate(Bs):
        for b2 in Bs[i + 1:]:
            if b1["axis"] != b2["axis"] or b1["start"] != b2["start"]:
                continue
            for pl in PLANES:
                A = set(b1["planes"][pl]["narrow_global"])
                Cc = set(b2["planes"][pl]["narrow_global"])
                if A and Cc:
                    res["between_strips"].append(dict(
                        axis=b1["axis"], start=b1["start"], plane=pl,
                        strips=[b1.get("key"), b2.get("key")],
                        exact=len(A & Cc) / min(len(A), len(Cc)),
                        within1=sum(1 for v in A if {v - 1, v, v + 1} & Cc) / len(A)))
    return res


def _group_stats(a, bits, e, t, msk, iso=None):
    one = msk & (bits == 1)
    zero = msk & (bits == 0)
    if msk.sum() == 0:
        return dict(cells=0)
    g = dict(cells=int(msk.sum()), share_of_cells=float(msk.mean()),
             amt_ones_median=float(np.median(a[one])) if one.any() else None,
             amt_zeros_median=float(np.median(a[zero])) if zero.any() else None,
             ber=float(e[msk].mean()), share_of_errors=float(e[msk].sum() / max(e.sum(), 1)),
             ones_read_as_zero=float((a[one] <= t).mean()) if one.any() else None,
             zeros_read_as_one=float((a[zero] > t).mean()) if zero.any() else None,
             ones_below_quarter=float((a[one] < 0.25).mean()) if one.any() else None)
    if iso is not None:
        iw, ires, iabs, ipk, imsk = iso
        if imsk.any():
            g.update(iso_n=int(imsk.sum()),
                     iso_absent_share=float(iabs[imsk].mean()),
                     iso_unresolved_share=float((~ires[imsk] & ~iabs[imsk]).mean()),
                     iso_width_median_px_resolved=float(np.median(iw[imsk & ires])) if (imsk & ires).any() else None,
                     iso_peak_median=float(np.median(ipk[imsk])))
    return g


def best_threshold(a, bits):
    ts = np.quantile(a, np.linspace(0.02, 0.98, 481))
    err = np.array([((a > t) != (bits == 1)).sum() for t in ts])
    t = float(ts[np.argmin(err)])
    return t, (a > t) != (bits == 1)


def cost(meas, Bs):
    """Per axis and plane: cells in narrow columns (x strips) / rows (y strips),
    narrow taken from the completed comb of that plane, against the rest.
    Amount at the cell centre (unmixed, 1.0 = one layer); bit error at the best
    single threshold over all cells of the axis."""
    out = {}
    for ax in ("x", "y"):
        out[ax] = {}
        for pl in PLANES:
            A_, B_, N_, ISO = [], [], [], []
            for m, b in zip(meas, Bs):
                if m["axis"] != ax:
                    continue
                q = m["planes"][pl]
                bq = b["planes"][pl]
                a, bits = q["amt_c"], q["bits"]
                defined = ~np.isnan(bq["colw"])
                nar = np.broadcast_to(bq["narrow"][None, :], a.shape)
                dfd = np.broadcast_to(defined[None, :], a.shape)
                A_.append(a[dfd])
                B_.append(bits[dfd])
                N_.append(nar[dfd])
                iso = q["iso"]
                okc = defined[iso["col"]]
                ISO.append((iso["width"][okc], iso["resolved"][okc], iso["absent"][okc], iso["peak"][okc],
                            bq["narrow"][iso["col"][okc]]))
            a, bits, nar = np.concatenate(A_), np.concatenate(B_), np.concatenate(N_)
            t, e = best_threshold(a, bits)
            iw, ires, iabs, ipk, inar = [np.concatenate([x[i] for x in ISO]) for i in range(5)]
            g = {nm: _group_stats(a, bits, e, t, msk, (iw, ires, iabs, ipk, imsk))
                 for nm, msk, imsk in (("narrow", nar, inar), ("normal", ~nar, ~inar))}
            out[ax][pl] = dict(best_thr=t, ber_all=float(e.mean()), cells=int(a.size), groups=g)
    return out


def cost2d(meas, Bs, cross):
    """On the x strips, with the narrow rows measured on the same cells by a y
    profile pass (cross): cells in neither, a narrow column only, a narrow row
    only, both."""
    out = {}
    for pl in PLANES:
        A_, B_, CX, RY = [], [], [], []
        for m, b in zip(meas, Bs):
            if m["axis"] != "x":
                continue
            c = cross[m["key"]]["planes"][pl]
            bq = b["planes"][pl]
            a, bits = m["planes"][pl]["amt_c"], m["planes"][pl]["bits"]    # [rows, cols]
            okc = ~np.isnan(bq["colw"])
            okr = ~np.isnan(c["colw"])
            ok = okr[:, None] & okc[None, :]
            A_.append(a[ok])
            B_.append(bits[ok])
            CX.append(np.broadcast_to(bq["narrow"][None, :], a.shape)[ok])
            RY.append(np.broadcast_to(c["narrow"][:, None], a.shape)[ok])
        a, bits, cx, ry = [np.concatenate(v) for v in (A_, B_, CX, RY)]
        t, e = best_threshold(a, bits)
        out[pl] = dict(best_thr=t, ber_all=float(e.mean()), cells=int(a.size),
                       narrow_row_share=float(ry.mean()), narrow_col_share=float(cx.mean()),
                       groups={nm: _group_stats(a, bits, e, t, msk) for nm, msk in
                               (("neither", ~cx & ~ry), ("col_only", cx & ~ry), ("row_only", ~cx & ry),
                                ("both", cx & ry), ("any", cx | ry))})
    return out


def isolated_stats(meas):
    out = {}
    for pl in PLANES:
        for ax in ("x", "y"):
            I = [m["planes"][pl]["iso"] for m in meas if m["axis"] == ax]
            w = np.concatenate([i["width"] for i in I])
            res = np.concatenate([i["resolved"] for i in I])
            ab = np.concatenate([i["absent"] for i in I])
            pk = np.concatenate([i["peak"] for i in I])
            h, ed = np.histogram(w[res], bins=np.arange(0, 16.01, 0.5))
            out["%s_%s" % (pl, ax)] = dict(
                n=int(w.size), absent_share=float(ab.mean()),
                unresolved_share=float((~res & ~ab).mean()), resolved_share=float(res.mean()),
                width_median_px_resolved=float(np.median(w[res])),
                width_p10_px_resolved=float(np.percentile(w[res], 10)),
                width_p90_px_resolved=float(np.percentile(w[res], 90)),
                peak_amt_median=float(np.median(pk)),
                hist_width_resolved_0p5px_bins_from_0=h.tolist())
    return out



def unmix_summary(meas):
    out = {}
    for ax in ("x", "y"):
        K = np.array([m["K"] for m in meas if m["axis"] == ax])
        b = np.array([m["base"] for m in meas if m["axis"] == ax])
        out[ax] = dict(K_mean=K.mean(0).round(4).tolist(), base_mean=b.mean(0).round(4).tolist(),
                       note="rows C,M,Y planes; columns R,G,B density increments per layer; base = paper density")
        for i, pl in enumerate(PLANES):
            out[ax]["thr_" + pl] = float(np.mean([m["planes"][pl]["thr"] for m in meas if m["axis"] == ax]))
            out[ax]["ones_median_" + pl] = float(np.mean([m["planes"][pl]["o_med"] for m in meas if m["axis"] == ax]))
            out[ax]["zeros_median_" + pl] = float(np.mean([m["planes"][pl]["z_med"] for m in meas if m["axis"] == ax]))
    return out


# ----------------------------------------------------------------- figures
def font(sz=14):
    for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


COL = {"C": (0, 150, 200), "M": (200, 0, 120), "Y": (190, 150, 0), "all": (40, 40, 40)}


def plot_series(path, panels, title, Wd=1500, Hp=230):
    """panels: list of (label, xs, {name: ys}, marks{name: [x]}, ylab, fixed (lo,hi) or None)."""
    im = Image.new("RGB", (Wd, Hp * len(panels) + 40), "white")
    dr = ImageDraw.Draw(im)
    f, fs = font(16), font(12)
    dr.text((10, 8), title, fill="black", font=f)
    for i, (lab, xs, ys, marks, ylab, fixed) in enumerate(panels):
        top = 40 + i * Hp
        L, R, T, B = 60, Wd - 20, top + 22, top + Hp - 28
        if fixed:
            lo, hi = fixed
        else:
            allv = np.concatenate([v[~np.isnan(v)] for v in ys.values()])
            lo, hi = np.percentile(allv, 0.5), np.percentile(allv, 99.5)
            pad = 0.08 * (hi - lo + 1e-9)
            lo, hi = lo - pad, hi + pad
        X = lambda x: L + (x - xs[0]) / (xs[-1] - xs[0]) * (R - L)
        Y = lambda y: B - (min(max(y, lo), hi) - lo) / (hi - lo) * (B - T)
        dr.rectangle([L, T, R, B], outline=(150, 150, 150))
        k = 0
        for name, mk in marks.items():
            for x in mk:
                if xs[0] <= x <= xs[-1]:
                    dr.line([X(x), T + k * 6, X(x), T + k * 6 + 6], fill=COL.get(name, (0, 0, 0)), width=2)
            k += 1
        for name, v in ys.items():
            seg = []
            for x, y in zip(xs, v):
                if np.isnan(y):
                    if len(seg) > 1:
                        dr.line(seg, fill=COL.get(name, (0, 0, 0)), width=1)
                    seg = []
                else:
                    seg.append((X(x), Y(y)))
            if len(seg) > 1:
                dr.line(seg, fill=COL.get(name, (0, 0, 0)), width=1)
        dr.text((L, top + 4), lab, fill="black", font=fs)
        for t in np.linspace(lo, hi, 5):
            dr.text((5, Y(t) - 6), "%.1f" % t, fill="black", font=fs)
        for t in np.linspace(xs[0], xs[-1], 11):
            dr.text((X(t) - 15, B + 4), "%d" % round(t), fill="black", font=fs)
        dr.text((R - 160, top + 4), ylab + "  " + " ".join(ys.keys()), fill="black", font=fs)
    im.save(path)


def width_figure(path, Bs, meas, ax, title):
    bs = [b for b in Bs if b["axis"] == ax][:2]
    panels = []
    for b in bs:
        xs = b["start"] + np.arange(b["L"])
        ys = {pl: b["planes"][pl]["colw"] for pl in PLANES}
        marks = {pl: b["planes"][pl]["narrow_global"] for pl in PLANES}
        per = ", ".join("%s %.2f" % (pl, b["planes"][pl]["saw_boundary"]["period_cells"]) for pl in PLANES)
        unit = "column" if ax == "x" else "row"
        panels.append(("%s strip at %s: width of each cell %s from its two boundaries (px); ticks = narrow (< 0.75 cell); "
                       "period (cells) %s" % (ax, b["key"], unit, per), xs, ys, marks, "px", (0, 12)))
        m = [m for m in meas if m.get("key") == b["key"]][0]
        iso = {}
        for pl in PLANES:
            q = m["planes"][pl]["iso"]
            w = np.bincount(q["col"], q["width"], b["L"])
            n = np.bincount(q["col"], None, b["L"])
            iso[pl] = np.where(n > 0, w / np.maximum(n, 1), np.nan)
        panels.append(("same strip: mean inked width of isolated cells (toner, no toner on both sides along %s), per %s (px)"
                       % (ax, unit), xs, iso, marks, "px", (0, 10)))
        yr = {pl: b["planes"][pl]["bres"] for pl in PLANES}
        panels.append(("same strip: boundary position minus the fitted affine (px), mean of rising and falling edges",
                       xs[:-1] + 1, yr, marks, "px", None))
    plot_series(path, panels, title)


def modulus_figure(path, G, title, which="boundary_means"):
    im = Image.new("RGB", (1260, 900), "white")
    dr = ImageDraw.Draw(im)
    f, fs = font(16), font(12)
    dr.text((10, 8), title, fill="black", font=f)
    for r, ax in enumerate(("x", "y")):
        for ci, pl in enumerate(PLANES):
            d = G[ax][pl][which]
            x0 = 20 + ci * 410
            y0 = 40 + r * 430
            # curve R vs modulus
            R4 = d["_R4"]
            L, Rr, T, B = x0 + 30, x0 + 390, y0 + 22, y0 + 180
            dr.rectangle([L, T, Rr, B], outline=(160, 160, 160))
            hi = max(R4.max(), 0.05)
            X = lambda mm: L + (mm - MODS4[0]) / (MODS4[-1] - MODS4[0]) * (Rr - L)
            Y = lambda v: B - v / hi * (B - T)
            for mm, lab in ((4.0, "4.000"), (d["half_cell_px"], "cell/2")):
                dr.line([X(mm), T, X(mm), B], fill=(255, 170, 170))
                dr.text((X(mm) - 14, B + 2), lab, fill=(200, 0, 0), font=fs)
            dr.line([(X(mm), Y(v)) for mm, v in zip(MODS4, R4)], fill=COL[pl], width=1)
            dr.text((x0, y0 + 2), "%s %s: R vs modulus 3.80..4.20 px (max %.3f at %.4f)" % (pl, ax, d["R_best4"], d["best_mod_near4_px"]),
                    fill="black", font=fs)
            dr.text((x0, T), "%.2f" % hi, fill="black", font=fs)
            # histogram at the best modulus, phases aligned per strip
            mod = d["best_mod_near4_px"]
            ph_all = []
            for p in d["_lists"]:
                ph = (p / mod) % 1.0
                mu = np.angle(np.exp(2j * np.pi * ph).mean()) / (2 * np.pi)
                ph_all.append((ph - mu + 0.5) % 1.0)
            ph_all = np.concatenate(ph_all)
            h, _ = np.histogram(ph_all, bins=40, range=(0, 1))
            hm = max(h.max(), 1)
            T2, B2 = y0 + 225, y0 + 400
            dr.rectangle([x0 + 30, T2, x0 + 390, B2], outline=(160, 160, 160))
            for bb, v in enumerate(h):
                bx = x0 + 30 + bb * 9
                dr.rectangle([bx, B2 - v / hm * (B2 - T2 - 5), bx + 8, B2], fill=COL[pl])
            dr.text((x0, y0 + 205), "boundary positions mod %.4f px (n %d), phase 0..1, centred" % (mod, d["n"]),
                    fill="black", font=fs)
    im.save(path)


def colw_hist_figure(path, Bs, title):
    im = Image.new("RGB", (1260, 480), "white")
    dr = ImageDraw.Draw(im)
    f, fs = font(16), font(12)
    dr.text((10, 8), title, fill="black", font=f)
    bins = np.arange(0, 12.01, 0.25)
    for r, ax in enumerate(("x", "y")):
        for ci, pl in enumerate(PLANES):
            w = np.concatenate([b["planes"][pl]["colw"][TRIM:-TRIM] for b in Bs if b["axis"] == ax])
            w = w[~np.isnan(w)]
            h, _ = np.histogram(w, bins=bins)
            x0, y0 = 20 + ci * 410, 40 + r * 215
            L, R, T, B = x0 + 10, x0 + 394, y0 + 20, y0 + 185
            dr.rectangle([L, T, R, B], outline=(160, 160, 160))
            hm = max(h.max(), 1)
            bw = (R - L) / len(h)
            for k, v in enumerate(h):
                dr.rectangle([L + k * bw, B - v / hm * (B - T - 4), L + (k + 1) * bw - 1, B], fill=COL[pl])
            for t in (0, 2, 4, 6, 8, 10, 12):
                dr.text((L + t / 12 * (R - L) - 4, B + 2), str(t), fill="black", font=fs)
            dr.text((x0, y0 + 2), "%s %s: boundary-defined cell widths, px (n %d)" % (pl, ax, w.size), fill="black", font=fs)
    im.save(path)


def crop_figure(path, scan, bits, m, cy0, cx0, nh, nw, title, mark_cols=(), spc=8, zoom=3):
    """Scan resampled in page orientation (spc samples a cell), the unmixed
    amounts per toner, and the ground truth; cell grid drawn, narrow columns red."""
    M = np.array(m["affine"])
    base, K = np.array(m["base"]), np.array(m["K"])
    gy, gx = np.mgrid[0:nh * spc, 0:nw * spc].astype(float)
    cy = cy0 + (gy + 0.5) / spc
    cx = cx0 + (gx + 0.5) / spc
    py, px = apply(M, cy, cx)
    org, img = scan.crop(py.min() - 4, py.max() + 5, px.min() - 4, px.max() + 5)
    rgbv = np.asarray(scan.mm[org[0]:org[0] + img.shape[0], org[1]:org[1] + img.shape[1]]).astype(float)
    co = np.vstack([(py - org[0]).ravel(), (px - org[1]).ravel()])
    D = np.stack([ndimage.map_coordinates(img[..., c], co, order=1).reshape(gy.shape) for c in range(3)])
    RGB = np.stack([ndimage.map_coordinates(rgbv[..., c], co, order=1).reshape(gy.shape) for c in range(3)], -1)
    lo, hi = np.percentile(RGB, 1), np.percentile(RGB, 99)
    RGB = np.clip((RGB - lo) / (hi - lo) * 255, 0, 255).astype(np.uint8)
    amt = unmix(D, base, K)
    b = bits[:, cy0:cy0 + nh, cx0:cx0 + nw]
    gt = np.stack([255 * (1 - b[0]), 255 * (1 - b[1]), 255 * (1 - b[2])], -1).astype(np.uint8)
    gt = np.kron(gt, np.ones((spc, spc, 1), np.uint8))
    panels = [("scan RGB, contrast-stretched", RGB)]
    tint = {"C": (0, 160, 220), "M": (220, 0, 140), "Y": (200, 170, 0)}
    for i, pl in enumerate(PLANES):
        g = np.clip(amt[i], 0, 1.4) / 1.4
        col = np.array(tint[pl], float)
        im_ = (255 - g[..., None] * (255 - col[None, None, :])).astype(np.uint8)
        panels.append(("%s toner amount (unmixed, 0..1.4 layers)" % pl, im_))
    panels.append(("ground truth (C, M, Y bits)", gt))
    h, w = nh * spc * zoom, nw * spc * zoom
    im = Image.new("RGB", (w + 20, len(panels) * (h + 26) + 30), "white")
    dr = ImageDraw.Draw(im)
    fs = font(14)
    dr.text((8, 6), title, fill="black", font=fs)
    for k, (lab, arr) in enumerate(panels):
        top = 30 + k * (h + 26)
        dr.text((10, top), lab, fill="black", font=fs)
        im.paste(Image.fromarray(arr).resize((w, h), Image.NEAREST), (10, top + 20))
        step = spc * zoom
        for c in range(nw + 1):
            gc = cx0 + c
            red = any(gc == mc or gc == mc + 1 for mc in mark_cols)
            dr.line([(10 + c * step, top + 20), (10 + c * step, top + 20 + h)], fill=(230, 0, 0) if red else (150, 150, 150),
                    width=2 if red else 1)
        for r in range(nh + 1):
            dr.line([(10, top + 20 + r * step), (10 + w, top + 20 + r * step)], fill=(150, 150, 150), width=1)
    im.save(path)


# ----------------------------------------------------------------- e046 contrast
def run_e046(gts_unused=None):
    log("e046: loading placements")
    from holo.receiver import snapshot
    facts = snapshot.read(E046 / "runs/M1/rundir.40735/facts.npz")
    pl = [f for f in facts if type(f).__name__ == "Placement"]
    scan = Scan(E046 / "e046-c2-cmy8-r0775x0850x0700-scan-2.tiff")
    bits = gt_cells(E046 / "jobs/E046-A-page000_gt.npy")
    caps = collections.Counter((p.capture_id, p.rot_k) for p in pl)
    log("e046 captures", {(k[0][:8], k[1]): v for k, v in caps.items()})
    cap = [k[0] for k in caps if k[1] == 0][0]
    sel = [p for p in pl if p.capture_id == cap]
    M0 = prior_affine(sel, 0, 1)
    (dy, dx, pk, r2), _ = lock_block(scan, bits, M0, 1600, 1100, 128, 60)
    M0[:, 2] += (dy, dx)
    log("e046 prior", M0.round(4).tolist(), "lock ncc", round(pk, 3), "shift", round(dy, 2), round(dx, 2))
    meas = []
    for (y0, x0, H, W, ax) in [(800, 300, 128, 512, "x"), (2400, 1500, 128, 512, "x"), (1600, 900, 128, 512, "x"),
                               (500, 900, 512, 128, "y"), (2300, 400, 512, 128, "y"), (1500, 1900, 512, 128, "y")]:
        Ml, rms, nb = local_affine(scan, bits, M0, y0, x0, H, W)
        r = measure_strip(scan, bits, Ml, y0, x0, H, W, ax)
        r["affine"], r["affine_rms_px"], r["key"] = Ml.tolist(), rms, "%s@%d,%d" % (ax, y0, x0)
        log("e046 strip", r["key"], "rms", round(rms, 3), "px/cell", round(r["px_per_cell"], 4))
        meas.append(r)
    Bs = []
    for m in meas:
        b = boundary_strip(m)
        b["key"] = m["key"]
        Bs.append(b)
    G = edge_grid(Bs, meas)
    return dict(lock_ncc=pk, meas=meas, Bs=Bs, G=G, cost=cost(meas, Bs), iso=isolated_stats(meas),
                unmix=unmix_summary(meas))


# ----------------------------------------------------------------- main
def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return [None if (isinstance(x, float) and math.isnan(x)) else x for x in np.round(o, 4).tolist()] \
            if o.dtype.kind == "f" else o.tolist()
    if isinstance(o, np.floating):
        return None if math.isnan(o) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, float) and math.isnan(o):
        return None
    return o


def strip_record(b):
    r = dict(key=b["key"], axis=b["axis"], start=b["start"], L=b["L"], px_per_cell=b["px_per_cell"], planes={})
    for pl in PLANES:
        q = b["planes"][pl]
        r["planes"][pl] = {k: v for k, v in q.items() if k not in ("bres", "bdet", "trend", "colw", "narrow", "gain")}
        r["planes"][pl]["colw_px"] = q["colw"]
        r["planes"][pl]["boundary_resid_px"] = q["bres"]
    return r


def summary_table(Bs):
    """Pooled over strips of an axis: medians of per-strip numbers."""
    out = {}
    for ax in ("x", "y"):
        out[ax] = {}
        for pl in PLANES:
            qs = [b["planes"][pl] for b in Bs if b["axis"] == ax]
            colw = np.concatenate([q["colw"][TRIM:-TRIM] for q in qs])
            nar = np.concatenate([q["narrow"][TRIM:-TRIM] for q in qs])
            ok = ~np.isnan(colw)
            out[ax][pl] = dict(
                strips=len(qs),
                saw_period_cells=[q["saw_boundary"]["period_cells"] for q in qs],
                saw_p2p_px=[q["saw_boundary"]["p2p_px"] for q in qs],
                saw_r2=[q["saw_boundary"]["r2"] for q in qs],
                saw_centre_p2p_px=[q["saw_centre"]["p2p_px"] for q in qs],
                dft_period_cells=[q["dft_best_period_cells"] for q in qs],
                dft_power_over_median=[q["dft_power_best"] / q["dft_power_median"] for q in qs],
                narrow_mean_spacing_cells=[q["narrow_mean_spacing_cells"] for q in qs],
                n_detected=[q["n_detected"] for q in qs], n_after_fill=[q["n_narrow"] for q in qs],
                detected_spacing_hist={str(k): v for k, v in sorted(collections.Counter(
                    sum((q["spacings"] for q in qs), [])).items())},
                step_unbiased_median_px=[q["step_unbiased_median_px"] for q in qs],
                epoch_colw_k_minus4_to_plus4=np.nanmean(np.array([q["epoch_colw_k_minus11_to_plus11"] for q in qs]), 0)[7:16],
                share_narrow=float(nar[ok].mean()),
                colw_narrow_median_px=float(np.median(colw[ok & nar])) if (ok & nar).any() else None,
                colw_normal_median_px=float(np.median(colw[ok & ~nar])),
                colw_between_5_and_6p5_share=float(((colw[ok] > 5) & (colw[ok] < 6.5)).mean()),
                trend_range_px=[q["trend_range_px"] for q in qs],
                plane_offset_px=[q["plane_offset_median_px"] for q in qs],
                edge_spread_half_px=[q["edge_gain_median_px"] for q in qs])
    return out


def derived(out):
    """Numbers the report quotes that are combinations of the measured ones."""
    d = {}
    for pl in PLANES:
        c = out["cost_2d_on_x_strips"][pl]
        g = c["groups"]
        anyg, nei = g["any"], g["neither"]
        # errors the narrow cells carry beyond what the same cells would carry at
        # the error rate of cells in neither a narrow column nor a narrow row
        excess = anyg["share_of_cells"] * (anyg["ber"] - nei["ber"]) / c["ber_all"]
        d["excess_error_share_" + pl] = excess
        d["any_narrow_share_of_cells_" + pl] = anyg["share_of_cells"]
        d["any_narrow_share_of_errors_" + pl] = anyg["share_of_errors"]
    for ax in ("x", "y"):
        sp = collections.Counter()
        for pl in PLANES:
            for k, v in out["summary"][ax][pl]["detected_spacing_hist"].items():
                sp[int(k)] += v
        n23, n24 = sp.get(23, 0), sp.get(24, 0)
        n_all = sum(sp.values())
        d["spacings_" + ax] = dict(n23=n23, n24=n24, share_23_or_24=(n23 + n24) / max(n_all, 1),
                                   mean_of_23_24=(23 * n23 + 24 * n24) / max(n23 + n24, 1))
        P = d["spacings_" + ax]["mean_of_23_24"]
        d["scale_from_period_" + ax] = 1 - 1 / (2 * P)
        d["px_per_cell_mean_" + ax] = float(np.mean([s["px_per_cell"] for s in out["strips"] if s["key"].startswith(ax)]))
    return d


def run_all(files, do_e046):
    gts = {k: gt_cells(GTDIR / f"page{k:03d}_gt.npy") for k in range(7)}
    placements = load_placements(SNAP, "live0038.pkl")
    results = dict(
        density="D = -log10((v + 0.5) / 255.5) per RGB channel; toner amounts unmixed per strip with "
                "D = base + bits @ K fitted at the cell centres (1.0 = one toner layer's mean increment)",
        strips="x strips 128 rows x 512 columns, y strips 512 rows x 128 columns; boundaries within 24 cells "
               "of a strip end dropped for period, sawtooth and grid statistics",
        pages={})
    for fileno in files:
        out, meas, scan, bits = run_page(fileno, gts, placements, None)
        Bs = []
        for m in meas:
            m["key"] = "%s@%d,%d" % (m["axis"], m["y0"], m["x0"])
            b = boundary_strip(m)
            b["key"] = m["key"]
            Bs.append(b)
        cross = {}
        for m in meas:
            if m["axis"] == "x":
                mc = measure_strip(scan, bits, np.array(m["affine"]), m["y0"], m["x0"], m["H"], m["W"], "y")
                cross[m["key"]] = boundary_strip(mc)
        G = edge_grid(Bs, meas)
        out["cost_2d_on_x_strips"] = cost2d(meas, Bs, cross)
        out["cross_rows_on_x_strips"] = {k: {pl: dict(n_detected=v["planes"][pl]["n_detected"],
                                                      narrow_rows=v["planes"][pl]["narrow_global"])
                                             for pl in PLANES} for k, v in cross.items()}
        out["unmix"] = unmix_summary(meas)
        out["summary"] = summary_table(Bs)
        out["edge_grid"] = G
        out["agreement"] = agreement(Bs)
        out["cost"] = cost(meas, Bs)
        out["isolated"] = isolated_stats(meas)
        out["strips"] = [dict(key=m["key"], affine=m["affine"], affine_rms_px=m["affine_rms_px"],
                              px_per_cell=m["px_per_cell"]) for m in meas]
        out["strip_detail"] = [strip_record(b) for b in Bs]
        out["derived"] = derived(clean(out))
        results["pages"]["p%d" % fileno] = clean(out)
        tag = "p%d" % fileno
        for ax in ("x", "y"):
            width_figure(OUT / f"{tag}-width-{ax}.png", Bs, meas, ax,
                         f"{tag} (page {fileno - 1}), {ax} strips: cell widths and boundary residuals against cell index")
        modulus_figure(OUT / f"{tag}-edge-modulus.png", G,
                       f"{tag}: boundary positions (mean over 128 lines, detrended): clustering R vs modulus, and histogram at the best")
        colw_hist_figure(OUT / f"{tag}-colw-hist.png", Bs, f"{tag}: distribution of boundary-defined cell widths (px)")
        # crop: first x strip, a narrow M column near the strip's middle
        b = Bs[0]
        m = meas[0]
        common = set(b["planes"]["C"]["narrow_global"]) & set(b["planes"]["M"]["narrow_global"]) \
            & set(b["planes"]["Y"]["narrow_global"])
        nl = sorted(c for c in common if b["start"] + 150 < c < b["start"] + 360) or \
            [c for c in b["planes"]["M"]["narrow_global"] if b["start"] + 150 < c < b["start"] + 360]
        cx = nl[0] if nl else b["start"] + 200
        crop_figure(OUT / f"{tag}-crop.png", scan, bits, m, m["y0"] + 40, cx - 20, 12, 40,
                    f"{tag}: cells y {m['y0'] + 40}..{m['y0'] + 51}, x {cx - 20}..{cx + 19}; red lines bound the narrow column {cx}",
                    mark_cols=(cx,))
        json.dump(results, open(OUT / "results.json", "w"), indent=1)
    if do_e046:
        E = run_e046()
        results["e046"] = clean(dict(lock_ncc=E["lock_ncc"], summary=summary_table(E["Bs"]), edge_grid=E["G"],
                                     cost=E["cost"], isolated=E["iso"], unmix=E["unmix"],
                                     strips=[dict(key=m["key"], px_per_cell=m["px_per_cell"],
                                                  affine_rms_px=m["affine_rms_px"]) for m in E["meas"]]))
        modulus_figure(OUT / "e046-edge-modulus.png", E["G"],
                       "e046 (AltaLink c2-cmy8, true size): boundary positions, R vs modulus and histogram at the best")
        colw_hist_figure(OUT / "e046-colw-hist.png", E["Bs"], "e046 (true size): boundary-defined cell widths (px)")
        width_figure(OUT / "e046-width-x.png", E["Bs"], E["meas"], "x", "e046 (true size), x strips")
    json.dump(results, open(OUT / "results.json", "w"), indent=1)
    log("done")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="2,5", help="scan file numbers (pN = page N-1)")
    ap.add_argument("--e046", action="store_true", help="also the true-size contrast sheet of e046")
    a = ap.parse_args()
    files = [int(x) for x in a.pages.split(",") if x]
    run_all(files, a.e046)


if __name__ == "__main__":
    main()
