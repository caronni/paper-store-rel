"""twin_sites.py: the port's findings on the 14 twins mapped back to the untouched scan's px and
set against the lab's insertion sites (README, R5c).

A twin is the untouched scan widened by the lab's warp (the twin's sidecar
`scratch/typed-11-11/SCAN-reinserted.tiff.json` names the line list that made it): rows first, the
n-th row line (in each column's order) inserting round(n w_y) - round((n - 1) w_y) px, then the
columns on that result, the n-th printer column line round(n w_x) - round((n - 1) w_x) px and a
joint its `width_px` (round(loss_px), the lab's `--joint-width` unset), w = the list's
`w_px_per_dot`, half the device pitch (`Lines` and `apply_maps` of
experiments/049-stage5-cmy8-dropped-lines/reinsert/reinsert_lines_v2.py, through
measure/e049_blind_steps/repair.py's `warp_of`, read only; the twin of 2400-p7 by the v1 warp of
reinsert_lines.py from a list without joints, whose 11 wandering column lines are the joints,
inserted at a printer line's width, as repair.py's `pick_warp` chooses).

Every line and joint of the port's list of a twin (`lists/SCAN-reinserted.port.lines.json`: rows,
cols, joints, joints_rows; all false, the twin being healthy) is taken point by point: the twin px
of each point through the lab's source map (`apply_maps`, the source px of an output px) to the
scan px, so the px inserted before that point are subtracted where they were inserted; the
finding's scan position is the median over its points.  Against the lab's list of the same scan
(the list that made the twin), on the finding's axis, per point the distance to each lab printer
line (the lab's `Lines.evaluate` at the point's scan coordinate along the line) and to each lab
joint (its x_px; a v1 list's wandering line evaluated as a line), the median over the points;
the nearest of each kind.  The class: at a reinserted line if the nearest printer line lies
within half a cell (w), else at a joint if the nearest joint lies within half a cell, else
neither.  The check: 300 random scan px pushed forward by the lab's `Lines.forward` (version 2's,
also for the v1 twin, where the two versions differ only where lines cross) and back through the
twin's source map land on themselves.

Run from the worktree root:  PYTHONPATH=src:. env/bin/python -m measure.e049_steps_detector.twin_sites
Writes scratch/e049-steps-detector/checks/twin-sites.json.
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np

from measure.e049_steps_detector import captures as CAP
from measure.e049_blind_steps import repair as RP

OUT = pathlib.Path(CAP.OUT) / 'checks' / 'twin-sites.json'
LISTS = pathlib.Path(CAP.OUT) / 'lists'
BLOCKS = (('rows', 'rows', 'line'), ('cols', 'cols', 'line'), ('joints', 'cols', 'joint'), ('joints_rows', 'rows', 'joint'))


def load(p):
    return json.loads(pathlib.Path(p).read_text())


def to_scan(WP, H, W, axis, pts):
    """Twin points (u, v) of one finding on `axis` (rows: u = x, v = y; cols: u = y, v = x, the
    lab's convention) to scan (u, v): each point's integer px through the lab's source map, the
    difference subtracted from the float coordinates."""
    pts = np.asarray(pts, np.float64).reshape(-1, 2)
    if axis == 'rows':
        X, Y = pts[:, 0], pts[:, 1]
    else:
        Y, X = pts[:, 0], pts[:, 1]
    Yi = np.clip(np.floor(Y + 0.5).astype(np.int64), 0, H - 1)
    Xi = np.clip(np.floor(X + 0.5).astype(np.int64), 0, W - 1)
    uy = np.unique(Yi)
    x0, x1 = int(Xi.min()), int(Xi.max()) + 1
    Ys, Xs = WP.maps(uy, x0, x1)
    r = np.searchsorted(uy, Yi)
    ys, xs = Ys[r, Xi - x0], Xs[r, Xi - x0]
    sy, sx = Y - (Yi - ys), X - (Xi - xs)
    return (sx, sy) if axis == 'rows' else (sy, sx)


def lab_items(L, axis):
    """The lab's printer lines and joints of an axis: (kind, id, points or None, x or None)."""
    v1 = 'joints' not in L
    out = []
    for k, l in enumerate(L[axis]['lines']):
        if not len(l.get('points', [])):
            continue
        kind = 'joint' if (v1 and axis == 'cols' and l.get('wandering')) else 'line'
        out.append((kind, f'{axis}[{k}]', np.asarray(l['points'], np.float64), None))
    if axis == 'cols' and not v1:
        for k, j in enumerate(L['joints']['lines']):
            out.append(('joint', f'joints[{k}]', None, float(j['x_px'])))
    return out


def nearest(items, u, v, LN):
    best = {'line': (None, float('inf')), 'joint': (None, float('inf'))}
    for kind, iid, P, x in items:
        ref = LN.evaluate(P, u) if P is not None else np.full(u.shape, x)
        d = float(np.median(np.abs(v - ref)))
        if d < best[kind][1]:
            best[kind] = (iid, d)
    return best


def one(dpi, n):
    scan = CAP.scan_name(dpi, n)
    twin = scan + '-reinserted'
    side = load(f'{CAP.TYPED}/{twin}.tiff.json')
    lab_path = f"{CAP.ROOT}/{side['lines']}"
    L = load(lab_path)
    version = RP.pick_warp(L, 'copy')
    WP = RP.warp_of(lab_path, version)
    LN = WP.LN
    H, W = LN.out_shape()
    P = load(LISTS / f'{twin}.port.lines.json')
    rec = dict(twin=twin, scan=scan, sidecar=f'{CAP.TYPED}/{twin}.tiff.json', lab_list=lab_path, warp=version,
               out_shape=[int(H), int(W)], twin_shape=P['scan_shape_hw'], sidecar_shape=side['full_output_hw'],
               w_px={'rows': L['rows']['w_px_per_dot'], 'cols': L['cols']['w_px_per_dot']},
               lab_counts={ax: {k: sum(1 for it in lab_items(L, ax) if it[0] == k) for k in ('line', 'joint')}
                           for ax in ('rows', 'cols')},
               findings=[])
    labs = {ax: lab_items(L, ax) for ax in ('rows', 'cols')}
    for blk, axis, what in BLOCKS:
        for k, l in enumerate(P.get(blk, {}).get('lines', [])):
            pts = l.get('points') or []
            if not len(pts):
                continue
            tw = np.asarray(pts, np.float64).reshape(-1, 2)
            u, v = to_scan(WP, H, W, axis, tw)
            near = nearest(labs[axis], u, v, LN)
            half = L[axis]['w_px_per_dot']          # half a cell at k = 2
            cls = ('at a reinserted line' if near['line'][1] <= half else
                   'at a joint' if near['joint'][1] <= half else 'neither')
            rec['findings'].append(dict(block=blk, axis=axis, what=what, idx=k, cls_port=l.get('cls', 'joint'),
                                        twin_px=float(np.median(tw[:, 1])), scan_px=float(np.median(v)),
                                        shift_px=float(np.median(tw[:, 1] - v)),
                                        nearest_line=near['line'][0], d_line_px=near['line'][1],
                                        nearest_joint=near['joint'][0], d_joint_px=near['joint'][1],
                                        half_cell_px=half, site=cls))
    # the check: scan px forward through the lab's Lines and back through the source map
    if True:     # the v1 twin's map checked against version 2's forward, which differs only where lines cross
        rng = np.random.default_rng(0)
        y = rng.integers(0, LN.H, 300).astype(np.float64); x = rng.integers(0, LN.W, 300).astype(np.float64)
        fy, fx = LN.forward(y, x)
        ok = 0
        for i in range(len(y)):
            Ys, Xs = WP.maps(np.array([int(fy[i])]), int(fx[i]), int(fx[i]) + 1)
            ok += int(Ys[0, 0] == y[i] and Xs[0, 0] == x[i])
        rec['roundtrip'] = dict(points=len(y), back_on_themselves=ok, forward='reinsert_lines_v2.Lines.forward',
                                source_map=f'{version} apply_maps')
    return rec


def main(argv=None):
    t0 = time.time()
    R = {}
    for dpi, n in CAP.JOBS:
        r = one(dpi, n)
        R[r['twin']] = r
        c = {}
        for f in r['findings']:
            c[f['site']] = c.get(f['site'], 0) + 1
        print(r['twin'], r['warp'], len(r['findings']), c, r['roundtrip'], f'{time.time() - t0:.0f} s', flush=True)
    OUT.write_text(json.dumps(dict(wall_s=time.time() - t0, twins=R), indent=1))
    print('wrote', OUT)
    return 0


if __name__ == '__main__':
    sys.exit(main())
