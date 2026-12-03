"""comb_check.py SCAN.tiff PAGE_gt.npy -- is the page reduced, and does it carry the comb of dropped dot lines?
Cyan plane against the red channel (cyan has no crosstalk). Blocks of the ground truth are locked in the scan by
FFT cross-correlation; the pitch comes from locks far apart, the comb from narrow blocks along one cell row/column."""
import sys
import numpy as np
import tifffile
from scipy.signal import fftconvolve

import os
scan_path, gt_path = sys.argv[1], sys.argv[2]
S = float(os.environ.get('COMB_SCALE', '1'))     # 1 for a 2400 dpi scan, 0.5 for 1200 dpi: every px quantity scales
scan = tifffile.memmap(scan_path)                       # (H, W, 3) uint8
H, W = scan.shape[:2]
gt = np.unpackbits(np.load(gt_path), axis=2, bitorder='big')   # [3, 6656, 4608] dots
cells = gt[0, ::2, ::2].astype(np.float32)               # cyan, [3328, 2304] cells
NR, NC = cells.shape

def dens(view, y0, x0, h, w):
    y0, x0 = int(round(y0)), int(round(x0))
    a = np.asarray(view[max(0, y0):y0 + h, max(0, x0):x0 + w, 0], dtype=np.float32)
    return -np.log10((a + 0.5) / 255.5), max(0, y0), max(0, x0)

def template(r0, c0, nr, nc, py, px):
    h, w = int(nr * py), int(nc * px)
    yy = (np.arange(h) / py).astype(int); xx = (np.arange(w) / px).astype(int)
    t = cells[r0 + yy][:, c0 + xx]
    return t - t.mean()

def lock(view, r0, c0, nr, nc, py, px, y_pred, x_pred, radius):
    """-> (y, x) of the block's top-left in the view, z-score of the peak."""
    t = template(r0, c0, nr, nc, py, px)
    win, wy, wx = dens(view, y_pred - radius, x_pred - radius, t.shape[0] + 2 * radius, t.shape[1] + 2 * radius)
    win = win - win.mean()
    c = fftconvolve(win, t[::-1, ::-1], mode='valid')
    iy, ix = np.unravel_index(np.argmax(c), c.shape)
    z = (c[iy, ix] - c.mean()) / c.std()
    def sub(v, i):
        if 0 < i < len(v) - 1:
            d = v[i - 1] - 2 * v[i] + v[i + 1]
            return i + (0.5 * (v[i - 1] - v[i + 1]) / d if d != 0 else 0.0)
        return float(i)
    return wy + sub(c[:, ix], iy), wx + sub(c[iy, :], ix), float(z)

# 1. orientation and scale at the page centre: both orientations, both candidate pitches
rc, cc, N = NR // 2 - 32, NC // 2 - 32, 64
best = None
for name, view in (('0 deg', scan), ('180 deg', scan[::-1, ::-1])):
    for p in (7.84 * S, 8.02 * S):
        y, x, z = lock(view, rc, cc, N, N, p, p, H / 2 - 32 * p, W / 2 - 32 * p, int(700 * S))
        print(f'centre lock {name:7s} pitch {p:.2f}: z {z:6.1f} at y {y:9.1f} x {x:9.1f}')
        if best is None or z > best[0]:
            best = (z, name, view, p, y, x)
z0, name, view, p0, y0, x0 = best
print(f'-> orientation {name}, better pitch candidate {p0}, z {z0:.1f}')

# 2. the pitch from locks far apart (cells 1200 apart in x, 2000 apart in y), predicted from the centre lock
def pred(r, c, py, px):
    return y0 + (r - rc) * py, x0 + (c - cc) * px
pts = {}
for label, (r, c) in {'left': (rc, cc - 600), 'right': (rc, cc + 600), 'top': (rc - 1000, cc), 'bottom': (rc + 1000, cc)}.items():
    yp, xp = pred(r, c, p0, p0)
    y, x, z = lock(view, r, c, N, N, p0, p0, yp, xp, int(260 * S))
    pts[label] = (y, x, z)
    print(f'lock {label:6s} cell ({r},{c}): z {z:6.1f} at y {y:9.1f} x {x:9.1f}')
px = (pts['right'][1] - pts['left'][1]) / 1200; py = (pts['bottom'][0] - pts['top'][0]) / 2000
rot_x = (pts['right'][0] - pts['left'][0]) / (pts['right'][1] - pts['left'][1])
print(f'pitch x {px:.4f} px a cell, y {py:.4f} px a cell; rotation {1000 * rot_x:+.2f} mrad')
print(f'against {8.02 * S:.2f} px (true size on this scanner): x {100 * (px / (8.02 * S) - 1):+.2f} %, y {100 * (py / (8.02 * S) - 1):+.2f} %')

# 3. the comb: narrow blocks along one cell row (x axis) and one cell column (y axis), offsets against the uniform lattice
def series(axis, n=140, step=4, width=12, length=64):
    out = []
    for i in range(n):
        if axis == 'x':
            r, c, nr, nc = rc, cc - 280 + i * step, length, width
        else:
            r, c, nr, nc = rc - 280 + i * step, cc, width, length
        yp = y0 + (r - rc) * py + (c - cc) * px * rot_x; xp = x0 + (c - cc) * px - (r - rc) * py * rot_x
        y, x, z = lock(view, r, c, nr, nc, py, px, yp, xp, max(5, int(14 * S)))
        out.append(((c if axis == 'x' else r), (x - xp) if axis == 'x' else (y - yp), z))
    return np.array(out)
for axis in ('x', 'y'):
    s = series(axis)
    off = s[:, 1] - np.polyval(np.polyfit(s[:, 0], s[:, 1], 1), s[:, 0])
    d = np.diff(off)
    drops = [int(s[i + 1, 0]) for i in range(len(d)) if d[i] < -2.0 * S]
    gaps = np.diff(drops)
    print(f'axis {axis}: offsets over {int(s[0,0])}..{int(s[-1,0])} cells: peak to peak {off.max() - off.min():.2f} px, rms {off.std():.2f} px, median z {np.median(s[:,2]):.1f}')
    print(f'   downward jumps of more than 2 px between blocks 4 cells apart: {len(drops)} at cells {drops}')
    print(f'   gaps between them (cells): {gaps.tolist()}')
    f = np.fft.rfftfreq(len(off), d=4.0); P = np.abs(np.fft.rfft(off - off.mean())) ** 2
    k = 1 + int(np.argmax(P[1:])); band = (f > 1 / 40) & (f < 1 / 12)
    kb = np.flatnonzero(band)[int(np.argmax(P[band]))]
    t = s[:, 0]; A = np.c_[np.sin(2 * np.pi * t / 23.5), np.cos(2 * np.pi * t / 23.5), np.ones_like(t), t]
    co = np.linalg.lstsq(A, s[:, 1], rcond=None)[0]; amp = 2 * np.hypot(co[0], co[1])
    print(f'   strongest period overall {1 / f[k]:.1f} cells; strongest between 12 and 40 cells: {1 / f[kb]:.1f} cells at {P[kb] / np.median(P[1:]):.0f}x the median power; fitted 23.5-cell wave {amp:.2f} px peak to peak')
