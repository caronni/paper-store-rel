"""finder.py: the lab's finder (reinsert_lines.py, version 1) driven with truth on some tile-planes only.

What runs unchanged, imported by path from experiments/049-stage5-cmy8-dropped-lines/reinsert/:
  v1.detect                 the whole detect step, from its tiles cache: the per-band arrays
                            (Py, Qy, oky, Px, Qx, okx) into detect_axis per axis, the flips, the
                            line table and LINES.json.  Run with three of its callees substituted
                            (below), through its own `tiles_cache` path, so that its tile-to-band
                            code also runs unchanged and writes the per-band data.
  v1.detect_axis, viterbi_thin, running_median, fit_step, fit_joint, lin_terms (called by detect);
  v1.render, xcorr, peak_sub, hann2, bbox, fit_affine, dens, read_crop, Img, gt_cells (called
                            here by lock_tile_known, unchanged).
  v2.detect                 version 2 from the same tiles cache (it loads v1's caches as they are).

What is substituted, and why:
  page_lock, page_affine    -> the reference list's stored page affine (page_affine_cells_to_px),
                            its page_lock record and page_affine_rms_px: every variant starts from
                            the same page pose, so the variants differ only in the truth they get
                            (a stand-in for the decode's placed windows, README).
  run_tiles                 -> run_tiles_known: the same pool ('spawn', imap, chunksize 2, the job
                            tuples detect builds), whose workers hold the variant's truth (the
                            ground truth with the unknown tile-planes NaN) and call lock_tile_known.
  lock_tile                 -> lock_tile_known: v1.lock_tile's text with three places made
                            NaN-aware, each identical to v1 where every plane is known (V0):
    1. the plane mean of the normalised correlation (v1.ncc_stack, and the strip correlation)
       is taken over the planes that have truth in the template, not always over three
       (v1 divides by 3, so a plane with no truth counts as a correlation of 0);
    2. a 16 x 16-cell block is skipped when more than half its px have truth on NO plane
       (v1: more than half of the px of all three planes are NaN, which with one known plane is
       always true, so no block of a one-plane tile is ever used);
    3. the tile score is the mean of the per-plane correlations over the planes with truth in the
       tile (v1: over three, unknown planes 0, so a one-plane tile scores a third and fails
       TILE_SCORE_MIN = 0.30); a strip's denominator takes each plane's own truth support (v1
       takes plane 0's for all three).
  The check `harness_check` runs v1.lock_tile and lock_tile_known on full truth on a sample of
  tiles (identical output, bit for bit) and v1.lock_tile on one-plane truth (what goes wrong).
"""
from __future__ import annotations

import json
import multiprocessing as mp
import pathlib
import time
import types
from collections.abc import Callable

import numpy as np

from measure.e049_truth_lines import inputs, truth

_W: dict[str, object] = {}


def ncc_known(S: np.ndarray, M: np.ndarray, win: np.ndarray | None = None) -> np.ndarray:
    """v1.ncc_stack over the planes of M that hold truth (any finite px); zeros if none.
    With every plane known this is v1.ncc_stack exactly (the same sum, divided by 3)."""
    v1 = inputs.v1()
    known = [k for k in range(3) if np.isfinite(M[k]).any()]
    if not known:
        return np.zeros(S.shape[1:], np.float64)
    tot = 0
    for k in known:
        s = S[k] - S[k].mean()
        mm = M[k] - np.nanmean(M[k]); mm = np.nan_to_num(mm)
        if win is not None:
            s = s * win; mm = mm * win
        den = np.sqrt((s ** 2).sum() * (mm ** 2).sum()) + 1e-12
        tot = tot + v1.xcorr(s, mm) / den
    return tot / len(known)


def lock_tile_known(m: object, oy: int, ox: int, gt: np.ndarray, A0: np.ndarray, r0: int, c0: int,
                    nr: int = 64, nc: int = 64) -> dict[str, object]:
    """v1.lock_tile (samples=False) with the three NaN-aware places of the module doc; every
    other line as v1's.  A tile whose own cells hold no truth on any plane returns the poor
    outcome v1 would reach (score 0, no strip), without the correlations."""
    v1 = inputs.v1()
    T, MG, STRIP_NCC_MIN = v1.T, v1.MG, v1.STRIP_NCC_MIN
    NY, NX = gt.shape[1:]
    if not np.isfinite(gt[:, r0:r0 + nr, c0:c0 + nc]).any():
        return dict(r0=r0, c0=c0, nr=nr, nc=nc, A=np.asarray(A0, float), res_rms=np.nan, score=0.0,
                    row_off=np.full(nr, np.nan), row_ncc=np.zeros(nr),
                    col_off=np.full(nc, np.nan), col_ncc=np.zeros(nc), no_truth=True)
    A0 = np.asarray(A0, float)
    y0, x0, h, w = v1.bbox(A0, max(r0 - 2, 0), min(r0 + nr + 2, NY), max(c0 - 2, 0), min(c0 + nc + 2, NX), MG)
    raw = v1.read_crop(m, y0 - oy, x0 - ox, h, w)
    D = v1.dens(raw).transpose(2, 0, 1)
    A = A0.copy()
    Mo = v1.render(gt, A, y0, x0, h, w)
    sh, _ = v1.peak_sub(ncc_known(D, Mo), MG - 4)                       # place 1
    A[:, 2] += sh
    nb = 4; bsr, bsc = nr // nb, nc // nb
    res_rms = np.nan
    for it in range(6):
        Mo = v1.render(gt, A, y0, x0, h, w)
        cells, pix, pks = [], [], []
        for bi in range(nb):
            for bj in range(nb):
                rb, cb = r0 + bi * bsr, c0 + bj * bsc
                by, bx, bh, bw = v1.bbox(A, rb, rb + bsr, cb, cb + bsc, 8)
                sy, sx = by - y0, bx - x0
                S = D[:, sy:sy + bh, sx:sx + bw]; Mm = Mo[:, sy:sy + bh, sx:sx + bw]
                if min(sy, sx) < 0 or S.shape[1:] != (bh, bw) or np.isnan(Mm).all(0).mean() > 0.5:   # place 2
                    continue
                t, pk = v1.peak_sub(ncc_known(S, Mm, v1.hann2(bh, bw)), 5)  # place 1
                cc = np.array([rb + bsr / 2, cb + bsc / 2])
                cells.append(cc); pix.append(A[:, :2] @ cc + A[:, 2] + t); pks.append(pk)
        cells, pix, pks = np.array(cells), np.array(pix), np.array(pks)
        if len(pks) < 6:
            break
        keep = pks > 0.3 * np.median(pks)
        if keep.sum() < 6:
            break
        Anew, r = v1.fit_affine(cells[keep], pix[keep])
        rr = np.hypot(r[:, 0], r[:, 1])
        if rr.max() > 1.5 and (rr < 1.5).sum() >= 6:
            k2 = np.where(keep)[0][rr < 1.5]
            Anew, r = v1.fit_affine(cells[k2], pix[k2]); rr = np.hypot(r[:, 0], r[:, 1])
        if np.abs(Anew[:, :2] - A0[:, :2]).max() > 0.05 * np.abs(A0[:, :2]).max():
            break
        step = np.abs(Anew - A).max()
        A = Anew
        res_rms = float(np.sqrt((rr ** 2).mean()))
        if step < 0.01:
            break
    Mo = v1.render(gt, A, y0, x0, h, w)
    ty, tx, th, tw = v1.bbox(A, r0, r0 + nr, c0, c0 + nc, -2)
    sy, sx = ty - y0, tx - x0
    S = D[:, sy:sy + th, sx:sx + tw]; Mm = Mo[:, sy:sy + th, sx:sx + tw]
    score = []
    for k in range(3):
        a = S[k].ravel(); b = Mm[k].ravel(); ok = ~np.isnan(b)
        if not ok.any():                                                 # place 3: no truth on plane k
            continue
        score.append(float(np.corrcoef(a[ok], b[ok])[0, 1]) if ok.sum() > 10 and b[ok].std() > 0 else 0.0)
    off = [np.full(nr, np.nan), np.full(nc, np.nan)]
    ncc = [np.zeros(nr), np.zeros(nc)]
    for ax, n in ((0, nr), (1, nc)):
        for q in range(n):
            rr_ = (r0 + q, r0 + q + 1, c0, c0 + nc) if ax == 0 else (r0, r0 + nr, c0 + q, c0 + q + 1)
            by, bx, bh, bw = v1.bbox(A, *rr_, 10)
            sy, sx = by - y0, bx - x0
            Sx = D[:, sy:sy + bh, sx:sx + bw]
            if min(sy, sx) < 0 or Sx.shape[1:] != (bh, bw):
                continue
            Ms = v1.render(gt, A, by, bx, bh, bw, ylim=rr_[:2], xlim=rr_[2:])
            Sz = Sx - Sx.mean(axis=(1, 2), keepdims=True)
            c = 0; n_known = 0
            for k in range(3):
                sup = ~np.isnan(Ms[k])                                   # place 3: plane k's own support
                if not sup.any():
                    continue
                mk = Ms[k] - np.nanmean(Ms[k]); mk = np.nan_to_num(mk)
                den = np.sqrt((mk ** 2).sum() * (Sz[k][sup] ** 2).sum()) + 1e-12
                c = c + v1.xcorr(Sz[k], mk) / den
                n_known += 1
            if not n_known:
                continue
            t, pk = v1.peak_sub(c / n_known, 7)                         # place 1
            off[ax][q] = t[ax]; ncc[ax][q] = pk
    return dict(r0=r0, c0=c0, nr=nr, nc=nc, A=A, res_rms=res_rms,
                score=float(np.mean(score)) if score else 0.0,
                row_off=off[0], row_ncc=ncc[0], col_off=off[1], col_ncc=ncc[1])


# ------------------------------------------------------------------ workers
def _init_known(img_path: str, mask_path: str | None) -> None:
    """A worker's state: the scan (v1.Img, reads only the rows asked for) and the variant's
    truth, the lab's gt_cells with the tile-planes outside the mask NaN (None: full truth)."""
    v1 = inputs.v1()
    _W['m'] = v1.Img(img_path)
    gt = v1.gt_cells(str(inputs.GT))
    if mask_path is None:
        _W['gt'] = gt
    else:
        keep = np.load(mask_path)
        _W['gt'] = truth.masked_truth(gt, keep)


def _tile_job_known(args: tuple) -> dict[str, object]:
    A0, r0, c0, nr, nc, samples = args
    assert not samples, 'detect asks for no samples'
    try:
        return lock_tile_known(_W['m'], 0, 0, _W['gt'], A0, r0, c0, nr, nc)
    except Exception as ex:                                              # as v1._tile_job
        return dict(r0=r0, c0=c0, nr=nr, nc=nc, error=repr(ex)[:200])


def _tile_job_v1(args: tuple) -> dict[str, object]:
    """v1.lock_tile as it stands on the variant's truth (the V1asis control); its NaN warnings
    (the mean of an all-NaN plane) silenced."""
    import warnings
    A0, r0, c0, nr, nc, samples = args
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            return inputs.v1().lock_tile(_W['m'], 0, 0, _W['gt'], A0, r0, c0, nr, nc, samples)
    except Exception as ex:                                              # as v1._tile_job
        return dict(r0=r0, c0=c0, nr=nr, nc=nc, error=repr(ex)[:200])


def run_tiles_known(mask_path: pathlib.Path | None, lock: str = 'known') -> Callable[..., list]:
    """A stand-in for v1.run_tiles with its signature; the pool as v1 builds it.  lock 'known':
    lock_tile_known; 'v1': v1.lock_tile unchanged (the control)."""
    job = {'known': _tile_job_known, 'v1': _tile_job_v1}[lock]
    def run(img_path: str, gt_path: str, oy: int, ox: int, jobs: list, workers: int, label: str) -> list:
        assert (oy, ox) == (0, 0)
        t0 = time.time(); out = []
        ctx = mp.get_context('spawn')
        with ctx.Pool(workers, initializer=_init_known,
                      initargs=(str(img_path), None if mask_path is None else str(mask_path))) as pool:
            for i, r in enumerate(pool.imap(job, jobs, chunksize=2)):
                out.append(r)
                if (i + 1) % 200 == 0 or i + 1 == len(jobs):
                    print(f'  {label}: {i + 1}/{len(jobs)} tiles, {time.time() - t0:.0f} s', flush=True)
        return out
    return run


def reference_start(reference: dict) -> tuple[np.ndarray, dict, float]:
    """The reference list's stored page pose: its affine, its page_lock record, its rms."""
    return (np.array(reference['page_affine_cells_to_px'], float), reference['page_lock'],
            float(reference['page_affine_rms_px']))


def detect_variant(mask_path: pathlib.Path | None, cache: pathlib.Path, lines: pathlib.Path,
                   workers: int, reference: dict, lock: str = 'known') -> dict:
    """v1.detect, unchanged, with page_lock and page_affine returning the reference's page pose and
    run_tiles running lock_tile_known (or, for the control, v1.lock_tile) on the variant's truth;
    writes the tiles cache (the per-band data) and LINES.json."""
    v1 = inputs.v1()
    A, lockinfo, ares = reference_start(reference)
    saved = (v1.page_lock, v1.page_affine, v1.run_tiles)
    v1.page_lock = lambda m, gt: (A.copy(), lockinfo)
    v1.page_affine = lambda m, gt, A0: (A.copy(), ares, None)
    v1.run_tiles = run_tiles_known(mask_path, lock)
    try:
        if cache.exists():
            raise SystemExit(f'{cache} exists: a variant is measured once (remove it to measure again)')
        a = types.SimpleNamespace(scan=inputs.SCAN, gt=inputs.GT, tiles_cache=str(cache), lines=lines,
                                  workers=workers)
        return v1.detect(a)
    finally:
        v1.page_lock, v1.page_affine, v1.run_tiles = saved


def detect_v2(cache: pathlib.Path, lines: pathlib.Path) -> dict:
    """v2.detect, unchanged, from the variant's tiles cache (one process; the tile pass is skipped)."""
    v2 = inputs.v2()
    if not cache.exists():
        raise SystemExit(f'{cache} is missing: run the variant first')
    a = types.SimpleNamespace(scan=inputs.SCAN, gt=inputs.GT, tiles_cache=str(cache), lines=lines,
                              workers=1, dpi=None)
    return v2.detect(a)


# ------------------------------------------------------------------ the harness check
def harness_check(tiles: list[tuple[int, int]], reference: dict, certified: np.ndarray) -> dict:
    """On the given tiles (r0, c0): v1.lock_tile against lock_tile_known with full truth (every
    returned array equal, bit for bit), and v1.lock_tile against lock_tile_known with yellow's
    full truth alone (V3y's), to show what v1 as it stands does with NaN planes."""
    v1 = inputs.v1()
    m = v1.Img(str(inputs.SCAN))
    gt = v1.gt_cells(str(inputs.GT))
    A, _, _ = reference_start(reference)
    gt_y = truth.masked_truth(gt, truth.variant_mask('V3y', certified))
    keys = ('A', 'res_rms', 'score', 'row_off', 'row_ncc', 'col_off', 'col_ncc')
    full_same, rows = [], []
    for r0, c0 in tiles:
        a = v1.lock_tile(m, 0, 0, gt, A, r0, c0)
        b = lock_tile_known(m, 0, 0, gt, A, r0, c0)
        same = all(np.array_equal(np.asarray(a[k]), np.asarray(b[k]), equal_nan=True) for k in keys)
        full_same.append(same)
        with np.errstate(all='ignore'):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                ay = v1.lock_tile(m, 0, 0, gt_y, A, r0, c0)
        by = lock_tile_known(m, 0, 0, gt_y, A, r0, c0)
        def strips_ok(t: dict) -> int:
            return int(((t['row_ncc'] >= v1.STRIP_NCC_MIN) & np.isfinite(t['row_off'])).sum()
                       + ((t['col_ncc'] >= v1.STRIP_NCC_MIN) & np.isfinite(t['col_off'])).sum())
        rows.append(dict(r0=r0, c0=c0, full_truth_identical=same,
                         full_score=round(float(a['score']), 4),
                         yellow_only_v1_score=round(float(ay['score']), 4),
                         yellow_only_known_score=round(float(by['score']), 4),
                         yellow_only_v1_block_rms_px=None if not np.isfinite(ay['res_rms']) else round(float(ay['res_rms']), 3),
                         yellow_only_known_block_rms_px=None if not np.isfinite(by['res_rms']) else round(float(by['res_rms']), 3),
                         yellow_only_v1_strips_kept=strips_ok(ay), yellow_only_known_strips_kept=strips_ok(by),
                         yellow_only_v1_strip_ncc_median=round(float(np.median(np.r_[ay['row_ncc'], ay['col_ncc']])), 4),
                         yellow_only_known_strip_ncc_median=round(float(np.median(np.r_[by['row_ncc'], by['col_ncc']])), 4)))
    os_close = getattr(m, 'fd', None)
    if os_close is not None:
        import os
        os.close(os_close)
    return dict(tiles=[list(t) for t in tiles], full_truth_identical_all=bool(all(full_same)),
                tile_score_min=v1.TILE_SCORE_MIN, strip_ncc_min=v1.STRIP_NCC_MIN, rows=rows)


def write_json(path: pathlib.Path, obj: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1))
