"""Exactness of a v2 output crop against the verifier's own warp model (vv.Warp, exact carry
of the column lines into pass 1, per-row ordering of printer lines and joints).

usage: vexact.py CROP.tiff LINES.json [nojoints] [--ref OTHER.tiff]
  1. every output px == scan[Ys, Xs] of the own model (mismatches counted, located, and how far
     each lies from the nearest column / row threshold of the model);
  2. at every column line and joint (per output row) and every row line (sampled columns): the
     inserted band equals the band of the same width just before it (v1's / the brief's rule);
  3. --ref: pixel comparison with another image in the same output coordinates (e.g. v1's
     whole output): count and bounding box of differing px.
"""
import json, sys, pathlib
import numpy as np
import tifffile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import vv

crop, lp = sys.argv[1], sys.argv[2]
nj = 'nojoints' in sys.argv
ref = sys.argv[sys.argv.index('--ref') + 1] if '--ref' in sys.argv else None
W_ = vv.Warp(lp, no_joints=nj)
side = json.loads(pathlib.Path(crop + '.json').read_text())
oy, ox = side['crop_origin_yx']
out = tifffile.memmap(crop, mode='r'); h, w = out.shape[:2]
scan = tifffile.memmap(str(vv.ROOT / side['scan']) if not side['scan'].startswith('/') else side['scan'], mode='r')
R = tifffile.memmap(ref, mode='r') if ref else None
mism = 0; tot = 0; far = 0; ex = []
bands_ok = bands_bad = 0; bad_ex = []; jb_ok = jb_bad = 0
refdiff = 0; rbox = [10 ** 9, 10 ** 9, -1, -1]
XS = np.zeros((h, w), np.int32)
for i0 in range(0, h, 64):
    i1 = min(i0 + 64, h)
    Y = np.arange(oy + i0, oy + i1)
    Ys, Xs, th, cum, ws = W_.inverse_rows(Y, ox, ox + w)
    XS[i0:i1] = Xs
    a0 = int(Ys.min()); a1 = int(Ys.max()) + 1
    blk = np.asarray(scan[a0:a1])
    pred = blk[Ys - a0, Xs]
    got = np.asarray(out[i0:i1])
    d = (pred != got).any(2)
    mism += int(d.sum()); tot += d.size
    if d.any():
        yy, xx = np.nonzero(d)
        Xo = ox + xx
        dist = np.array([np.min(np.abs(th[a] - X)) if th.shape[1] else 1e9 for a, X in zip(yy, Xo)])
        far += int((dist > 1.5).sum())
        for a, b, dd in list(zip(yy, xx, dist))[:5]:
            if len(ex) < 30:
                ex.append([int(oy + i0 + a), int(ox + b), round(float(dd), 2)])
    # bands at column lines / joints: output columns [ceil(th), ceil(th)+width) vs the width before
    for r in range(i1 - i0):
        for k in range(th.shape[1]):
            wd = int(cum[r, k + 1] - cum[r, k])
            if wd <= 0:
                continue
            c0 = int(np.ceil(th[r, k])) - ox
            if c0 - wd < 0 or c0 + wd > w:
                continue
            eq = np.array_equal(got[r, c0:c0 + wd], got[r, c0 - wd:c0])
            # another line within wd before: the rule repeats px that are themselves inserted
            close = k > 0 and th[r, k] - th[r, k - 1] < 2 * wd + 1
            if ws[r, k] >= 0:
                jb_ok += eq; jb_bad += (not eq)
            else:
                bands_ok += eq; bands_bad += (not eq)
            if not eq and len(bad_ex) < 20:
                bad_ex.append([int(oy + i0 + r), int(ox + c0), 'joint' if ws[r, k] >= 0 else 'printer', bool(close)])
    if R is not None:
        rr = np.asarray(R[oy + i0:oy + i1, ox:ox + w])
        dd = (rr != got).any(2)
        if dd.any():
            yy, xx = np.nonzero(dd)
            refdiff += int(dd.sum())
            rbox = [min(rbox[0], oy + i0 + yy.min()), min(rbox[1], ox + xx.min()), max(rbox[2], oy + i0 + yy.max()), max(rbox[3], ox + xx.max())]
# row bands on 60 sampled output columns away from column thresholds
rng = np.random.default_rng(3)
rb_ok = rb_bad = 0; rb_ex = []
TY = W_.TY()
mid = np.array([oy + h // 2])
_, Xm, thm, _, _ = W_.inverse_rows(mid, ox, ox + w)
for c in rng.choice(w, 60, replace=False):
    if thm.shape[1] and np.min(np.abs(thm[0] - (ox + c))) < 8:
        continue
    X1 = int(Xm[0, c])
    for j in range(TY.shape[0]):
        Tj = int(np.ceil(TY[j, X1])); ins = int(W_.Ry[j + 1] - W_.Ry[j]); a = Tj - oy
        if a - ins < 0 or a + ins > h:
            continue
        col = np.asarray(out[a - ins:a + ins, c])
        # the column map must be the same over these rows (else a column line moves under it)
        if len(set(XS[a - ins:a + ins, c].tolist())) != 1:
            continue
        if np.array_equal(col[ins:], col[:ins]):
            rb_ok += 1
        else:
            rb_bad += 1; rb_ex.append([Tj, int(ox + c)])
res = dict(crop=crop, lines=lp, nojoints=nj, px=tot, mismatching_px=mism, mismatching_far_from_any_column_threshold=far,
           first_mismatches_y_x_dist=ex, col_bands_printer=[bands_ok, bands_bad], col_bands_joint=[jb_ok, jb_bad],
           col_band_failures=bad_ex, row_bands=[rb_ok, rb_bad], row_band_failures=rb_ex[:10])
if R is not None:
    res['ref'] = ref; res['ref_differing_px'] = refdiff; res['ref_diff_bbox_y0x0y1x1'] = [int(v) for v in rbox] if refdiff else None
print(json.dumps(res))
