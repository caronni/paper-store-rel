"""Verifier of reinsert_lines_v2.py (round 1): own helpers, no code imported from v1 or v2.

Uses the earlier verifier's vlib / edges (dots-2400/verify) for the registration and the
covariance cell centres; everything px-sized is scaled by s = dpi / 2400 here.

Own warp model (from the brief, written independently):
  forward(y, x): y' = y + round(n w_y), n = #row lines with r_j(x) <= y;
                 x' = x + round(m w_x) + sum of widths of the joints with jx <= x,
                 m = #printer column lines with c_k(y) <= x  (lines evaluated at the scan row).
  inverse (exact rule): pass 1 rows per scan column X: thresholds sorted r_(i)(X) + round(i w_y);
  pass 2 columns per pass-1 row Y': the column lines at x = c_k(y_src(Y')) (iterated, the exact
  image of the scan polyline), joints at their constant x; ALL ordered by position in that row,
  then the insertion before each one added (printer: round(n w_x) after n of them, joints their
  own width).
"""
import json, pathlib, sys
import numpy as np
import tifffile
from scipy import ndimage
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/verify')
import vlib, edges

ROOT = pathlib.Path('<repo>')
GTDIR = ROOT / 'bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol'
WORK = pathlib.Path('<tmp>')
T = 64


def rnd(v):
    return np.floor(np.asarray(v, float) + 0.5).astype(np.int64)


def scan_path(dpi, n):
    return ROOT / f'scratch/typed-11-11/stage5-cmy8-{dpi}-p{n}.tiff'


def gt_path(n):
    return GTDIR / f'page{n - 1:03d}_gt.npy'


def poly(p):
    p = np.asarray(p, float); p = p[np.argsort(p[:, 0], kind='stable')]
    s = np.polyfit(p[:, 0], p[:, 1], 1)[0] if len(p) > 1 else 0.0
    def f(u):
        u = np.asarray(u, float)
        v = np.interp(u, p[:, 0], p[:, 1])
        v = np.where(u < p[0, 0], p[0, 1] + s * (u - p[0, 0]), v)
        v = np.where(u > p[-1, 0], p[-1, 1] + s * (u - p[-1, 0]), v)
        return v
    return f


class Warp:
    """Own model of a LINES.json (v1 or v2).  no_joints / joint_width as v2's flags."""
    def __init__(self, lines_path, no_joints=False, joint_width=None, shift_cells=0):
        L = json.loads(pathlib.Path(lines_path).read_text())
        self.L = L
        self.H, self.W = L['scan_shape_hw']
        self.wy, self.wx = L['rows']['w_px_per_dot'], L['cols']['w_px_per_dot']
        A = np.array(L['page_affine_cells_to_px'])
        sgy = 1 if A[0, 0] > 0 else -1; sgx = 1 if A[1, 1] > 0 else -1
        sy = 2 * shift_cells * self.wy * sgy; sx = 2 * shift_cells * self.wx * sgx
        self.R = [poly(np.array(l['points'], float) + [0, sy]) for l in L['rows']['lines'] if l['points']]
        self.C = [poly(np.array(l['points'], float) + [0, sx]) for l in L['cols']['lines'] if l['points']]
        J = [] if no_joints else L.get('joints', {}).get('lines', [])
        self.jx = np.array([j['x_px'] for j in J], float)
        self.jw = np.array([joint_width if joint_width is not None else j['width_px'] for j in J], np.int64)
        o = np.argsort(self.jx); self.jx = self.jx[o]; self.jw = self.jw[o]
        self.Ry = rnd(np.arange(len(self.R) + 1) * self.wy)
        self.Rx = rnd(np.arange(len(self.C) + 1) * self.wx)
        self.Jc = np.r_[0, np.cumsum(self.jw)]
        self._TY = None

    def out_shape(self):
        return self.H + int(self.Ry[-1]), self.W + int(self.Rx[-1]) + int(self.Jc[-1])

    def forward(self, y, x):
        y = np.asarray(y, float); x = np.asarray(x, float)
        n = sum((f(x) <= y).astype(np.int64) for f in self.R) if self.R else 0
        m = sum((f(y) <= x).astype(np.int64) for f in self.C) if self.C else 0
        jn = np.searchsorted(self.jx, x, side='right')
        return y + self.Ry[n], x + self.Rx[m] + self.Jc[jn]

    def TY(self):
        if self._TY is None:
            X = np.arange(self.W)
            self._TY = np.sort(np.stack([f(X) for f in self.R]), 0) + self.Ry[:-1, None]
        return self._TY

    def pass1_src(self, Yp, X):
        TY = self.TY()
        Yp = np.asarray(Yp); X = np.asarray(X)
        n = np.zeros(np.broadcast(Yp, X).shape, np.int64)
        for j in range(TY.shape[0]):
            n += TY[j][X] <= Yp
        return np.clip(Yp - self.Ry[n], 0, self.H - 1)

    def inverse_rows(self, Y, X0, X1):
        """Source (Ys, Xs) for output rows Y (1-D) and output columns [X0, X1), plus the per-row
        sorted column thresholds (for band checks)."""
        Y = np.asarray(Y, np.int64)
        nc, nj = len(self.C), len(self.jx)
        pos = np.zeros((len(Y), nc + nj))
        for k, f in enumerate(self.C):
            x = f(Y.astype(float))
            for _ in range(3):
                ys = self.pass1_src(Y, np.clip(rnd(x), 0, self.W - 1))
                x = f(ys.astype(float))
            pos[:, k] = x
        pos[:, nc:] = self.jx[None, :]
        wid = np.r_[np.full(nc, -1), self.jw]                 # -1 marks a printer line
        o = np.argsort(pos, 1, kind='stable')
        ps = np.take_along_axis(pos, o, 1); ws = wid[o]
        npr = np.cumsum(ws < 0, 1)
        jc = np.cumsum(np.where(ws < 0, 0, ws), 1)
        cum = np.c_[np.zeros(len(Y), np.int64), self.Rx[npr] + jc]
        th = ps + cum[:, :-1]
        Xo = np.arange(X0, X1)
        m = np.stack([np.searchsorted(th[i], Xo, side='right') for i in range(len(Y))]) if th.shape[1] else np.zeros((len(Y), len(Xo)), int)
        X1s = np.clip(Xo[None, :] - np.take_along_axis(cum, m, 1), 0, self.W - 1)
        Ys = self.pass1_src(Y[:, None], X1s)
        return Ys, X1s, th, cum, ws


def open_img(path):
    """(memmap, origin y, origin x): a v2 crop with its sidecar, or a whole file."""
    m = tifffile.memmap(str(path), mode='r')
    sc = pathlib.Path(str(path) + '.json')
    oy = ox = 0
    if sc.exists():
        d = json.loads(sc.read_text())
        if 'crop_origin_yx' in d:
            oy, ox = d['crop_origin_yx']
    return m, oy, ox


class Shifted:
    """An image in full-output coordinates backed by a crop (white outside)."""
    def __init__(self, m, oy, ox, H, W):
        self.m, self.oy, self.ox = m, oy, ox
        self.shape = (H, W, 3)

    def __getitem__(self, key):
        ys, xs = key[0], key[1]
        y0, y1, x0, x1 = ys.start, ys.stop, xs.start, xs.stop
        out = np.full((y1 - y0, x1 - x0, 3), 255, np.uint8)
        h, w = self.m.shape[:2]
        a0, a1 = max(y0 - self.oy, 0), min(y1 - self.oy, h)
        b0, b1 = max(x0 - self.ox, 0), min(x1 - self.ox, w)
        if a1 > a0 and b1 > b0:
            out[a0 + self.oy - y0:a1 + self.oy - y0, b0 + self.ox - x0:b1 + self.ox - x0] = self.m[a0:a1, b0:b1]
        return out


def crop_inside(m, oy, ox, Afull, tv, tu, margin):
    """True when the tile's box (+margin px) lies wholly inside the crop."""
    y0, x0, h, w = vlib.box(Afull, tv, tv + T, tu, tu + T, margin)
    H, W = m.shape[:2]
    return y0 >= oy and x0 >= ox and y0 + h <= oy + H and x0 + w <= ox + W
