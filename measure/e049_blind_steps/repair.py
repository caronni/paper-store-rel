"""The repair of measure/e049_blind_steps (README, "The repair"): a scan plus a line list in,
the scan with every line widened out, as an uncompressed RGB uint8 TIFF.

Run from the project root:
    PYTHONPATH=src:. env/bin/python measure/e049_blind_steps/repair.py \
        --scan SCAN.tiff --lines LINES.json --out OUT.tiff \
        [--mode interp|copy] [--warp auto|v1|v2] [--workers N] [--crop y0,x0,h,w]

The warp is the lab's (experiments/049-stage5-cmy8-dropped-lines/reinsert/reinsert_lines_v2.py,
imported read-only): its Lines class (the ordering of the lines in each output row / column, the
cumulative widths Ry = rnd(n w_y), Rx = rnd(n w_x), the joints' own widths) and its apply_maps
(the source px of every output px).  Nothing of the warp is re-derived here.

Line lists accepted (anything the lab's Lines(L) reads): the lab's v1 list (rows and cols, no
'joints': every line a printer line), the lab's v2 list (rows, cols, joints), the blind list
(SCAN.blind.lines.json: the v2 keys plus its own).  A line of rows or cols that carries a 'cls'
other than 'drop', or a 'joints' without a 'lines' list, is refused: the lab's Lines takes every
rows / cols line as a printer line and reads joints only from joints.lines.

--warp (which of the lab's two versions gives the source maps): v2 (reinsert_lines_v2.py) orders
the lines in each row before it accumulates the insertions; v1 (reinsert_lines.py, which made the
lab's twin of 2400-p7 from lines-p7.json) adds Rx[k] in list order and sorts afterwards.  The two
differ only where lines cross (on lines-p7.json: column lines 34 and 35 on pass-1 rows 0..7062).
auto: v1 for --mode copy with a list without a 'joints' key, v2 otherwise.  v1 serves --mode copy
only, on a list without joints; --mode interp is defined on v2's ordering (col_thresholds), so
interp on a v1 list differs from the v1 twin at a crossing also outside the inserted px.

--mode copy: every output px is the lab's source px (apply_maps of the chosen version), a
whole-px copy, so that a lab list gives the lab's twin byte for byte.

--mode interp (default): the same output px everywhere except at the inserted px, which are
interpolated by the rule both tools of this measurement share:
  pass 1 (rows).  Ty = Lines.row_thresholds(): Ty[m, X] = r_m(X) + Ry[m], r_m(X) the m-th
    smallest row-line position at scan column X.  Here r is taken as Ty[m, X] - Ry[m].
    width_m = Ry[m+1] - Ry[m].  The inserted output rows of line m at column X are the integers
    Y with Ty[m, X] <= Y < Ty[m, X] + width_m; m is found as the lab counts it,
    n = #{m: Ty[m, X] <= Y}, m = n - 1.  before = scan row ceil(r) - 1, after = ceil(r), both
    clipped to [0, H-1]; i = Y - ceil(Ty[m, X]) + 1 (1..width_m); the value is
    rint(((width_m + 1 - i) * before + i * after) / (width_m + 1)) per channel (the numerator in
    integers, one float64 division, numpy rint), as uint8.  Every other pass-1 px is the scan px
    of the lab's map.
  pass 2 (columns), on the pass-1 image (uint8, never materialised).  th, cum =
    Lines.col_thresholds(C1, Y) for output row Y (= pass-1 row Y); line k (in that row's order)
    has width cum[k+1] - cum[k] and position c = th[k] - cum[k] in pass-1 columns; its inserted
    output columns are th[k] <= X < th[k] + width; k from the lab's searchsorted(th, X, 'right')
    minus 1.  before = pass-1 column ceil(c) - 1, after = ceil(c), clipped to [0, W-1]; the same
    formula; each of before and after is the pass-1 value there (itself interpolated where that
    pass-1 px is a row insertion).  Every other output px is the pass-1 px at the lab's source
    column Xs.

Output: OUT.tiff (uncompressed, contiguous RGB uint8; bigtiff past the lab's bound; the scan's
XResolution, YResolution and ResolutionUnit copied verbatim), created with its tags first and
then filled in row chunks by a spawn Pool of workers; each block of BLOCK rows maps the scan
read-only and the output's rows for writing afresh and unmaps them after it.  --crop y0,x0,h,w
must start inside the output (it is clipped at the output's far edges).  OUT.tiff.json: the sidecar.  OUT.tiff.sha256:
'<sha256>  <basename>', streamed over the finished file.
"""
import argparse, hashlib, importlib.util, json, os, pathlib, sys, time
import multiprocessing as mp
import numpy as np
import tifffile

ROOT = pathlib.Path(__file__).resolve().parents[2]
LAB_DIR = ROOT / 'experiments' / '049-stage5-cmy8-dropped-lines' / 'reinsert'
LAB_FILES = {'v1': 'reinsert_lines.py', 'v2': 'reinsert_lines_v2.py'}


def _load_lab(version='v2'):
    name = f'e049_reinsert_lines_{version}'
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, LAB_DIR / LAB_FILES[version])
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


LAB = _load_lab('v2')
BLOCK = 128                     # output rows per block inside a chunk (the lab's)


# ------------------------------------------------------------------ the line set
def check_list(L, path=''):
    """Refuse a list the lab's Lines would misread: a rows / cols line of a class other than
    'drop' (Lines inserts every rows / cols line as a printer line), a 'joints' without a 'lines'
    list (Lines reads joints only from there)."""
    for ax in ('rows', 'cols'):
        bad = [l.get('id', k) for k, l in enumerate(L[ax]['lines']) if l.get('cls', 'drop') != 'drop']
        if bad:
            raise SystemExit(f"{path}: {ax} lines {bad[:10]} have cls other than 'drop'; the repair "
                             f"inserts every {ax} line as a printer line (joints belong in joints.lines)")
    if 'joints' in L and not isinstance(L['joints'].get('lines'), list):
        raise SystemExit(f"{path}: 'joints' has no 'lines' list (x_px, loss_px, width_px per joint)")


def pick_warp(L, mode, how='auto'):
    if how == 'auto':
        return 'v1' if mode == 'copy' and 'joints' not in L else 'v2'
    return how


class Warp:
    """The lab's Lines with what both passes need, computed once per process.  LN, Ty, C1 are
    always version 2's (the rule of the inserted px, the masks, the sidecar); maps() is the
    source map of the chosen version (copy mode)."""
    def __init__(self, lines_path, version='v2'):
        self.path = str(lines_path)
        L = json.loads(pathlib.Path(lines_path).read_text())
        check_list(L, self.path)
        self.version = version
        self.LN = LAB.Lines(L)
        self.Ty = self.LN.row_thresholds()                 # [Nr, W]
        self.C1 = self.LN.col_lines_pass1()
        self.wy = np.diff(self.LN.Ry).astype(np.int64)      # width of the m-th row line in each column's order
        self.H, self.W = self.LN.H, self.LN.W
        if version == 'v1':
            if len(self.LN.jx):
                raise SystemExit(f'{self.path}: --warp v1 reads no joints; this list has {len(self.LN.jx)}')
            V1 = _load_lab('v1')
            LN1 = V1.Lines(L)
            Ty1, C11 = LN1.row_thresholds(), LN1.col_lines_pass1()
            assert LN1.out_shape() == self.LN.out_shape()
            self.maps = lambda Y, X0, X1: V1.apply_maps(LN1, Ty1, C11, Y, X0, X1)
        elif version == 'v2':
            self.maps = lambda Y, X0, X1: LAB.apply_maps(self.LN, self.Ty, self.C1, Y, X0, X1)
        else:
            raise ValueError(version)


_CACHE = {}


def warp_of(lines_path, version='v2'):
    key = (str(lines_path), version)
    w = _CACHE.get(key)
    if w is None:
        w = _CACHE[key] = Warp(lines_path, version)
    return w


def interp(bv, av, i, w):
    """((w + 1 - i) * before + i * after) / (w + 1), per channel, numpy rint, uint8.
    bv, av [N, 3] uint8; i, w [N] int."""
    num = (w + 1 - i)[:, None] * bv.astype(np.int64) + i[:, None] * av.astype(np.int64)
    return np.rint(num / (w + 1)[:, None].astype(np.float64)).astype(np.uint8)


def _count_rows(Ty, yv, xv):
    """n = #{m: Ty[m, X] <= Y} for flat (yv, xv), counted as the lab's apply_maps counts it."""
    n = np.zeros(yv.shape, np.int64)
    if not len(Ty) or not yv.size:
        return n
    lo, hi = yv.min(), yv.max()
    before = Ty.max(1) < lo
    cand = np.where(~before & (Ty.min(1) <= hi))[0]
    n += int(before.sum())
    for j in cand:
        n += (Ty[j][xv] <= yv)
    return n


def pass1_index(WP, yv, xv):
    """For flat pass-1 px (yv, xv) (xv within the scan): the lab's source row ys, and for the
    px that are row insertions their positions in the flat arrays (idx) with before, after,
    i and width."""
    LN = WP.LN
    n = _count_rows(WP.Ty, yv, xv)
    ys = np.clip(yv - LN.Ry[n], 0, WP.H - 1)
    idx = np.nonzero(n >= 1)[0]
    if idx.size:
        m = n[idx] - 1
        T = WP.Ty[m, xv[idx]]
        w = WP.wy[m]
        keep = yv[idx] < T + w
        idx, m, T, w = idx[keep], m[keep], T[keep], w[keep]
        r = T - LN.Ry[m]
        cr = np.ceil(r).astype(np.int64)
        b = np.clip(cr - 1, 0, WP.H - 1); a = np.clip(cr, 0, WP.H - 1)
        i = yv[idx] - np.ceil(T).astype(np.int64) + 1
    else:
        b = a = i = w = np.zeros(0, np.int64)
    return ys, (idx, b, a, i, w)


def pass2_index(WP, Y, X0, X1):
    """For output rows Y and output columns [X0, X1): the column-inserted px as a boolean mask
    [len(Y), X1 - X0] and, at those px (row-major order), before, after (pass-1 columns), i,
    width."""
    LN = WP.LN
    Xo = np.arange(X0, X1)
    th, cum = LN.col_thresholds(WP.C1, Y)
    h = len(Y)
    if not th.shape[1]:
        z = np.zeros(0, np.int64)
        return np.zeros((h, len(Xo)), bool), z, z, z, z
    m = np.stack([np.searchsorted(th[k], Xo, side='right') for k in range(h)])
    wc = np.diff(cum, axis=1).astype(np.int64)
    mc = np.maximum(m - 1, 0)
    T = np.take_along_axis(th, mc, 1)
    w = np.take_along_axis(wc, mc, 1)
    mask = (m >= 1) & (Xo[None, :] < T + w)
    T = T[mask]; w = w[mask]
    c = T - np.take_along_axis(cum[:, :-1], mc, 1)[mask]
    cc = np.ceil(c).astype(np.int64)
    b = np.clip(cc - 1, 0, WP.W - 1); a = np.clip(cc, 0, WP.W - 1)
    i = np.broadcast_to(Xo[None, :], mask.shape)[mask] - np.ceil(T).astype(np.int64) + 1
    return mask, b, a, i, w


def block(WP, S, Y, X0, X1, mode, masks=False):
    """The output px of rows Y (1-D int, output rows) and columns [X0, X1): [len(Y), X1-X0, 3]
    uint8.  S: the scan (memmap).  masks=True also returns the row-inserted mask (the px's
    pass-1 px at the lab's source column is a row insertion) and the column-inserted mask."""
    LN = WP.LN
    if mode == 'copy':
        Ys, Xs = WP.maps(Y, X0, X1)                     # the chosen version's source map
        a0, a1 = int(Ys.min()), int(Ys.max()) + 1
        b0, b1 = int(Xs.min()), int(Xs.max()) + 1
        cp = np.asarray(S[a0:a1, b0:b1])[Ys - a0, Xs - b0]
        if not masks:
            return cp
    elif WP.version != 'v2':
        raise ValueError('interp is defined on the v2 warp')
    # the rule and the masks: version 2
    Ys, Xs = LAB.apply_maps(LN, WP.Ty, WP.C1, Y, X0, X1)
    h, w = Xs.shape
    Yg = np.broadcast_to(Y[:, None], Xs.shape)
    # pass-1 index at the lab's source columns, and at the before / after columns of the
    # column insertions
    cmask, cb, ca, ci, cw = pass2_index(WP, Y, X0, X1)
    yc = Yg[cmask]
    yv = np.concatenate([Yg.ravel(), yc, yc])
    xv = np.concatenate([Xs.ravel(), cb, ca])
    ys, (ridx, rb, ra, ri, rw) = pass1_index(WP, yv, xv)
    # the lab's source rows of the copies must be the pass-1 index here (a self-check)
    assert np.array_equal(ys[:h * w].reshape(h, w), Ys)
    rows = np.concatenate([ys, rb, ra])
    a0, a1 = int(rows.min()), int(rows.max()) + 1
    b0, b1 = int(xv.min()), int(xv.max()) + 1
    blk = np.asarray(S[a0:a1, b0:b1])
    if mode == 'copy':
        out = cp
    else:
        p1 = blk[ys - a0, xv - b0]                                  # [N, 3]
        if ridx.size:
            xr = xv[ridx] - b0
            p1[ridx] = interp(blk[rb - a0, xr], blk[ra - a0, xr], ri, rw)
        out = p1[:h * w].reshape(h, w, 3)
        if cb.size:
            nc = cb.size
            bv = p1[h * w:h * w + nc]; av = p1[h * w + nc:]
            out[cmask] = interp(bv, av, ci, cw)
    if not masks:
        return out
    rmask = np.zeros(h * w, bool)
    rmask[ridx[ridx < h * w]] = True
    return out, rmask.reshape(h, w), cmask


# ------------------------------------------------------------------ the workers
def data_offset(path):
    """The byte offset and shape of an uncompressed contiguous image (tifffile's own view)."""
    with tifffile.TiffFile(path) as tf:
        pg = tf.pages[0]
        assert pg.is_contiguous and pg.compression == 1 and pg.dtype == np.uint8
        return int(pg.dataoffsets[0]), tuple(pg.shape)


def _chunk(args):
    """One chunk of output rows.  The scan and the output are mapped afresh for each block of
    BLOCK rows (the output only over the block's rows) and unmapped after it, so neither the
    scan's clean pages nor the output's written pages accumulate in the worker."""
    lines_path, version, scan, scan_off, out, out_off, mode, oy, ox, h, w, Y0, Y1 = args
    WP = warp_of(lines_path, version)
    for ya in range(Y0, Y1, BLOCK):
        yb = min(ya + BLOCK, Y1)
        Y = np.arange(oy + ya, oy + yb)
        S = np.memmap(scan, np.uint8, 'r', offset=scan_off, shape=(WP.H, WP.W, 3))
        v = block(WP, S, Y, ox, ox + w, mode)
        del S
        D = np.memmap(out, np.uint8, 'r+', offset=out_off + ya * w * 3, shape=(yb - ya, w, 3))
        D[:] = v
        D.flush()
        del D, v
    return Y1 - Y0


def sha256_file(path, bs=1 << 26):
    hs = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(bs)
            if not b:
                break
            hs.update(b)
    return hs.hexdigest()


def res_tags(path):
    """The scan's resolution tags as stored (rationals verbatim)."""
    with tifffile.TiffFile(path) as tf:
        pg = tf.pages[0]
        if pg.compression != 1 or pg.dtype != np.uint8 or pg.samplesperpixel != 3 or not pg.is_contiguous \
                or pg.planarconfig != 1:
            raise SystemExit(f'{path}: not an uncompressed contiguous RGB uint8 TIFF')
        t = {k: pg.tags[k].value for k in ('XResolution', 'YResolution', 'ResolutionUnit') if k in pg.tags}
    return {k: (list(v) if isinstance(v, tuple) else int(v)) for k, v in t.items()}


def repair(scan, lines, out, mode='interp', workers=8, crop=None, warp='auto'):
    t0 = time.time()
    scan, lines, out = str(scan), str(lines), str(out)
    L = json.loads(pathlib.Path(lines).read_text())
    version = pick_warp(L, mode, warp)
    if mode == 'interp' and version != 'v2':
        raise SystemExit('--mode interp is defined on the v2 warp (col_thresholds); --warp v1 serves copy only')
    WP = warp_of(lines, version)
    LN = WP.LN
    scan_off, sshape = data_offset(scan)
    if sshape != (LN.H, LN.W, 3):
        raise SystemExit(f'{scan}: shape {sshape} is not the line list\'s scan_shape_hw {[LN.H, LN.W]}')
    Ho, Wo = LN.out_shape()
    if crop:
        oy, ox, h, w = crop
        if oy < 0 or ox < 0 or oy >= Ho or ox >= Wo or h <= 0 or w <= 0:
            raise SystemExit(f'--crop {oy},{ox},{h},{w} is outside the output {Ho} x {Wo}')
        h = min(h, Ho - oy); w = min(w, Wo - ox)
    else:
        oy, ox, h, w = 0, 0, Ho, Wo
    rt = res_tags(scan)
    res = tuple(tuple(rt[k]) for k in ('XResolution', 'YResolution') if k in rt) or None
    ru = rt.get('ResolutionUnit')
    print(f'repair ({mode}, warp {version}): scan {LN.H} x {LN.W} -> {Ho} x {Wo} (+{int(LN.Ry[-1])} rows; '
          f'+{int(LN.Rx[-1])} printer, +{int(LN.Jcum[-1])} joint columns; {len(LN.rows)} row, {len(LN.cols)} column '
          f'lines, {len(LN.jx)} joints); writing [{oy}:{oy + h}, {ox}:{ox + w}] with {workers} workers', flush=True)
    desc = json.dumps({'e049_blind_repair': True, 'mode': mode, 'warp': version, 'crop_origin_yx': [oy, ox],
                       'full_output_hw': [Ho, Wo], 'lines': lines, 'scan': scan})
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    with tifffile.TiffWriter(out, bigtiff=h * w * 3 > 2 ** 32 - 2 ** 25) as tw:
        tw.write(shape=(h, w, 3), dtype=np.uint8, photometric='rgb', resolution=res, resolutionunit=ru,
                 description=desc, metadata=None, contiguous=True)
    rt_out = res_tags(out)
    if rt_out != rt:
        raise SystemExit(f'{out}: resolution tags {rt_out} are not the scan\'s {rt}')
    out_off, oshape = data_offset(out)
    assert oshape == (h, w, 3)
    nch = max(1, min(workers * 4, (h + 511) // 512))
    edges = np.linspace(0, h, nch + 1).astype(int)
    jobs = [(lines, version, scan, scan_off, out, out_off, mode, oy, ox, h, w, int(edges[k]), int(edges[k + 1]))
            for k in range(nch) if edges[k + 1] > edges[k]]
    done, shown = 0, 0
    ctx = mp.get_context('spawn')
    with ctx.Pool(max(1, min(workers, len(jobs)))) as pool:
        for r in pool.imap_unordered(_chunk, jobs):
            done += r
            if done * 4 // h > shown or done == h:
                shown = done * 4 // h
                print(f'  {done}/{h} rows, {time.time() - t0:.0f} s', flush=True)
    runtime = time.time() - t0
    digest = sha256_file(out)
    lines_sha = hashlib.sha256(pathlib.Path(lines).read_bytes()).hexdigest()
    side = {'tool': 'measure/e049_blind_steps/repair.py', 'scan': scan, 'lines': lines, 'lines_sha256': lines_sha,
            'mode': mode, 'warp': version, 'crop': list(crop) if crop else None, 'crop_origin_yx': [oy, ox], 'crop_hw': [h, w],
            'full_output_hw': [Ho, Wo], 'scan_shape_hw': [LN.H, LN.W],
            'inserted_rows_px': int(LN.Ry[-1]), 'inserted_cols_px_printer': int(LN.Rx[-1]),
            'inserted_cols_px_joints': int(LN.Jcum[-1]),
            'n_row_lines': len(LN.rows), 'n_col_lines': len(LN.cols),
            'joint_x_px': LN.jx.tolist(), 'joint_width_px': LN.jw.tolist(),
            'resolution_tags': rt, 'workers': workers, 'runtime_s': runtime, 'sha256': digest}
    pathlib.Path(out + '.json').write_text(json.dumps(side, indent=1))
    pathlib.Path(out + '.sha256').write_text(f'{digest}  {os.path.basename(out)}\n')
    print(f'repair: wrote {out} ({runtime:.1f} s, sha256 {digest[:16]}...)', flush=True)
    return side


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--scan', required=True)
    ap.add_argument('--lines', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--mode', choices=('interp', 'copy'), default='interp')
    ap.add_argument('--warp', choices=('auto', 'v1', 'v2'), default='auto',
                    help='the lab version whose source maps copy uses (auto: v1 for copy on a list without joints)')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--crop', default=None, help='y0,x0,h,w: write only this output rectangle')
    a = ap.parse_args()
    crop = tuple(int(v) for v in a.crop.split(',')) if a.crop else None
    if crop and len(crop) != 4:
        raise SystemExit('--crop takes y0,x0,h,w')
    repair(a.scan, a.lines, a.out, a.mode, a.workers, crop, a.warp)


if __name__ == '__main__':
    main()
