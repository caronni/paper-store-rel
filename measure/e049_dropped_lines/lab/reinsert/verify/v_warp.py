"""Own re-implementation of the warp rule of the brief (no code from reinsert_lines.py),
compared pixel for pixel with an output crop the script wrote.

usage: v_warp.py LINES.json OUT_CROP.tiff SHIFT_CELLS
The crop origin is read from OUT_CROP.tiff.json (written by the script's apply).

Rule (brief): pass 1, rows: output (Y', X): n = #{j : r_j(X) + round(j w_y) <= Y'}, source row
Y' - round(n w_y).  Pass 2, columns, on pass 1's result, with each column line carried into pass 1's
coordinates.  Carrying here: the column line k at pass-1 row Y' lies at x = c_k(y_src), y_src the
pass-1 source row of Y' at that column (iterated), which is the exact image of the scan polyline.
Polyline: linear between points; beyond the ends straight with the slope of a line fitted to all
points (README).  Edges clamped.
"""
import json, sys, pathlib
import numpy as np
import tifffile

lines_path, out_path, K = sys.argv[1], sys.argv[2], int(sys.argv[3])
L = json.loads(pathlib.Path(lines_path).read_text())
side = json.loads(pathlib.Path(out_path + '.json').read_text())
oy, ox = side['crop_origin_yx']
H, W = L['scan_shape_hw']
wy, wx = L['rows']['w_px_per_dot'], L['cols']['w_px_per_dot']
assert L['page_affine_cells_to_px'][0][0] > 0 and L['page_affine_cells_to_px'][1][1] > 0


def rnd(v):
    return np.floor(np.asarray(v, float) + 0.5).astype(np.int64)


def poly(p):
    p = np.asarray(p, float); p = p[np.argsort(p[:, 0], kind='stable')]
    s = np.polyfit(p[:, 0], p[:, 1], 1)[0] if len(p) > 1 else 0.0
    def f(u):
        u = np.asarray(u, float)
        v = np.interp(u, p[:, 0], p[:, 1])
        v = np.where(u < p[0, 0], p[0, 1] + s * (u - p[0, 0]), v)
        v = np.where(u > p[-1, 0], p[-1, 1] + s * (u - p[-1, 0]), v)
        return v
    return f, float(np.median(p[:, 1]))


R = sorted((poly(np.array(l['points']) + [0, 2 * K * wy]) for l in L['rows']['lines']), key=lambda t: t[1])
C = sorted((poly(np.array(l['points']) + [0, 2 * K * wx]) for l in L['cols']['lines']), key=lambda t: t[1])
R = [f for f, _ in R]; C = [f for f, _ in C]
Ry = rnd(np.arange(len(R) + 1) * wy); Rx = rnd(np.arange(len(C) + 1) * wx)
Xall = np.arange(W)
TY = np.stack([f(Xall) + Ry[j] for j, f in enumerate(R)])           # [Nr, W] pass-1 thresholds per scan column
TYs = np.sort(TY, 0)


def pass1_src(Yp, X):
    """Pass-1 source row of pass-1 px (Yp, X) (arrays, X integer scan column)."""
    n = np.zeros(np.broadcast(Yp, X).shape, np.int64)
    for j in range(len(R)):
        n += TY[j][X] <= Yp
    return np.clip(Yp - Ry[n], 0, H - 1)


out = tifffile.memmap(out_path, mode='r')
h, w = out.shape[:2]
scan = tifffile.memmap(str(pathlib.Path('<repo>') / L['scan']), mode='r')
Y = np.arange(oy, oy + h)
Xo = np.arange(ox, ox + w)
# column thresholds in pass-1 coordinates, per output row: x = c_k(y_src)
TX = np.zeros((h, len(C)))
for k, f in enumerate(C):
    x = f(Y.astype(float))
    for _ in range(3):
        ys = pass1_src(Y, np.clip(rnd(x), 0, W - 1))
        x = f(ys.astype(float))
    TX[:, k] = x + Rx[k]
nonmono_rows = int((np.diff(TX, axis=1) < 0).any(1).sum())
mism = 0; tot = 0; mism_px = []
ord_ok = True
for i0 in range(0, h, 250):
    i1 = min(i0 + 250, h)
    m = np.stack([(TX[i][:, None] <= Xo[None, :]).sum(0) for i in range(i0, i1)])
    X1 = np.clip(Xo[None, :] - Rx[m], 0, W - 1)
    Ys = pass1_src(Y[i0:i1, None], X1)
    ref = scan[Ys.min():Ys.max() + 1][:, :, :]
    pred = ref[Ys - Ys.min(), X1]
    got = np.asarray(out[i0:i1])
    d = (pred != got).any(2)
    mism += int(d.sum()); tot += d.size
    if d.any():
        yy, xx = np.nonzero(d)
        mism_px += [[int(i0 + a), int(b)] for a, b in zip(yy[:20], xx[:20])]
res = dict(crop=[oy, ox, h, w], shift=K, px=tot, mismatching_px=mism, share=mism / tot,
           output_rows_where_column_thresholds_not_monotone=nonmono_rows, first_mismatches=mism_px[:40])

# inserted bands equal the px just before them (on the output, along each output column away from
# column lines): for every row line j and a sample of output columns, rows [T, T+ins) == [T-ins, T)
rng = np.random.default_rng(1)
good = bad = 0; bad_list = []
cols = rng.choice(w, 200, replace=False)
for c in cols:
    Xp = ox + c
    # pass-1 column of this output column at the crop's middle row (no column line within +-6 px)
    im = h // 2
    if np.min(np.abs(TX[im] - Xp)) < 6:
        continue
    m = int((TX[im] <= Xp).sum()); X1 = int(np.clip(Xp - Rx[m], 0, W - 1))
    for j in range(len(R)):
        T = int(np.ceil(TY[j][X1])); ins = int(Ry[j + 1] - Ry[j])
        a = T - oy
        if a - ins < 0 or a + ins > h:
            continue
        # the column map must not change over these rows
        if len({int((TX[a + d] <= Xp).sum()) for d in range(-ins, ins)}) != 1:
            continue
        if np.array_equal(out[a:a + ins, c], out[a - ins:a, c]):
            good += 1
        else:
            bad += 1; bad_list.append([j, int(Xp), T])
res['inserted_row_bands_equal_px_before'] = dict(ok=good, not_ok=bad, examples=bad_list[:10])
# same for column lines along a sample of output rows
good = bad = 0; bad_list = []
for i in rng.choice(h, 200, replace=False):
    Yp = oy + i
    for k in range(len(C)):
        T = int(np.ceil(TX[i, k])); ins = int(Rx[k + 1] - Rx[k]); a = T - ox
        if a - ins < 0 or a + ins > w:
            continue
        if np.array_equal(out[i, a:a + ins], out[i, a - ins:a]):
            good += 1
        else:
            bad += 1; bad_list.append([k, int(Yp), T])
res['inserted_col_bands_equal_px_before'] = dict(ok=good, not_ok=bad, examples=bad_list[:10])
print(json.dumps(res))
pathlib.Path(out_path + '.vwarp.json').write_text(json.dumps(res, indent=1))
