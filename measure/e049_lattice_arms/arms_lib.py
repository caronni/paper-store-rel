"""arms_lib.py -- shared pieces of the M0 lattice measurement (STEP-TERMS-PLAN section 6, first bullet).

CREDIT: adapted from the study's harness, scratch/typed-11-11/dots-2400/panel-state/real/rungs/rungs_lib.py
(2026-11-12), read-only.  What was taken: the window grid, the LAB lock (lock_affine, the sub-tile locks
without strips), the repair's warp carried back (LineMap.to_scan), the least-squares one affine, the level
rasters, the reader's fit as the harness drives it (spectral_of, gated, reader_fit, rows_fit, mirror_rows),
the word pass (word_pass) and the line names (classify).  What changed:
  - the receiver's code is imported from THIS worktree's src/ (the harness used the main checkout's), and
    `finish` builds the pose with today's 4-field page_map.Pose (the harness's 5-field Pose is gone);
  - the S scan, the strips, the reading part (b) and the plane offsets are dropped (not needed for M0);
  - the U crop and the truth's lines come from the same LAB geometry as the harness's (R lock, 16 sub-tile
    locks, the warp to U, one affine), so the crops and origins reproduce the record's (checked per level
    against the stored windows/wNN.json in window_arms.py).

BLIND / LAB split as in the harness: the truth (the R scan, the lab's lines-p7.json, the ground truth bits)
enters only (i) where the window's crop is cut, (ii) the names of the lines (dev / mean / mirror), (iii) the
scoring of a locked address.  Nothing of it enters a fit, a gate or a word search of any arm.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import tifffile

_ROOT = Path(__file__).resolve().parents[2]
ROOT = next((d for d in (_ROOT, *_ROOT.parents) if (d / 'env/bin/python').exists()), _ROOT)  # the data (scans, truth, lab code) live here: the main checkout, bootstrap/env.py's rule
TREE = Path(__file__).resolve().parents[2]                    # this worktree: outputs
# The receiver's code: this worktree's src/ by default; ARMS_SRC points at another copy (run.sh hands it a
# `git archive HEAD` snapshot, so that edits of other builders in the shared tree cannot enter a run).
SRC = Path(os.environ.get('ARMS_SRC', str(TREE / 'src')))
sys.path.insert(0, str(SRC))
# The lab's code is imported read-only by file path from experiments/049-stage5-cmy8-dropped-lines/reinsert/
# (the copy the study used under scratch/ is identical).
_RL_SPEC = importlib.util.spec_from_file_location(
    'reinsert_lines', ROOT / 'experiments/049-stage5-cmy8-dropped-lines/reinsert/reinsert_lines.py')
RL = importlib.util.module_from_spec(_RL_SPEC)
_RL_SPEC.loader.exec_module(RL)

from holo.receiver.format.identity import resolve_format_ref  # noqa: E402
from holo.receiver.lib.decimate import AreaPixelTransform, area_decimate, plane_mean_luma_f32  # noqa: E402
from holo.receiver.plugins import place, pose, words  # noqa: E402

def code_identity():
    """Where the receiver's code came from and the sha256 of the modules the arms run through."""
    mods = ('holo/receiver/plugins/pose.py', 'holo/receiver/plugins/place.py', 'holo/receiver/plugins/words.py',
            'holo/receiver/lib/page_map.py', 'holo/receiver/lib/aperture.py', 'holo/receiver/lib/decimate.py')
    return dict(src=str(SRC), loaded_pose=importlib.util.find_spec("holo.receiver.plugins.pose").origin,
                sha256={m: hashlib.sha256((SRC / m).read_bytes()).hexdigest()[:16] for m in mods})


HARNESS = ROOT / 'scratch/typed-11-11/dots-2400/panel-state/real/rungs'
SCANS = {
    'U': ROOT / 'scratch/typed-11-11/stage5-cmy8-2400-p7.tiff',              # untouched 2400 dpi page 7
    'R': ROOT / 'scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.tiff',   # LAB only: the crop's lock
}
GT_PATH = ROOT / 'bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/page006_gt.npy'
LINES_PATH = ROOT / 'scratch/typed-11-11/dots-2400/reinsert/lines-p7.json'   # the lab's list (LAB only)
BLIND_PATH = ROOT / 'scratch/e049-blind/stage5-cmy8-2400-p7.blind.lines.json'  # the blind list (the arms)
GT_PAGE = 6
FORMAT_ID = '1i300-cmy8-r0775x0850x0700-p120-v1@52x36'
ROW = resolve_format_ref(FORMAT_ID)
REFERENCE = words.ReferenceField(ROW)
PAGE_DOMAIN = tuple(range(7))
WIN = 200                                    # the harness's window, 200 x 200 cells
HALO = pose.HALO_CELLS
FLOOR = place.min_support_for(place.pass_budget_hypotheses(0, 0))
GATE_DEFAULT = pose.PITCH_TOLERANCE          # 0.06, pose.py 13-18
GATE_MEAN = 0.03                             # the study's mean retry (experiments/pose remedy b), rungs_lib
NY, NX = 3328, 2304                          # the field's cells (the format row's page, rows x columns)
DECLARED_NATIVE_PPC = 8.0                    # 2400 dpi / 300 cells an inch
# The harness's levels, M0's subset: /1 .. /4 and the rational level at 2 px a MEAN cell (98/25 = 3.92).
LEVELS = [1, 2, 3, 4, Fraction(98, 25)]


def label(s):
    return str(s) if isinstance(s, int) else f'{s.numerator}/{s.denominator}'


def window_grid():
    """40 windows, 8 x 5, the first cell (row, col) of each (rungs_lib.window_grid, verbatim)."""
    ys = np.linspace(40, NY - WIN - 40, 8).round().astype(int)
    xs = np.linspace(40, NX - WIN - 40, 5).round().astype(int)
    return [(int(y), int(x)) for y in ys for x in xs]


def open_scan(key):
    return tifffile.memmap(str(SCANS[key]), mode='r')


def load_prep():
    """The harness's page affines (prep.json, read-only)."""
    prep = json.loads((HARNESS / 'prep.json').read_text())
    return {k: np.array(prep[k]['A']) for k in ('U', 'R')}


# ------------------------------------------------------------------------------------------- LAB: lock
def lock_affine(m, gt, A0, r0, c0, nr, nc, mg=RL.MG):
    """rungs_lib.lock_affine, verbatim: reinsert_lines.lock_tile without the strips."""
    A0 = np.asarray(A0, float)
    y0, x0, h, w = RL.bbox(A0, max(r0 - 2, 0), min(r0 + nr + 2, NY), max(c0 - 2, 0), min(c0 + nc + 2, NX), mg)
    D = RL.dens(RL.read_crop(m, y0, x0, h, w)).transpose(2, 0, 1)
    A = A0.copy()
    sh, _ = RL.peak_sub(RL.ncc_stack(D, RL.render(gt, A, y0, x0, h, w)), mg - 4)
    A[:, 2] += sh
    nb = 4; bsr, bsc = nr // nb, nc // nb
    for _it in range(6):
        Mo = RL.render(gt, A, y0, x0, h, w)
        cells, pix, pks = [], [], []
        for bi in range(nb):
            for bj in range(nb):
                rb, cb = r0 + bi * bsr, c0 + bj * bsc
                by, bx, bh, bw = RL.bbox(A, rb, rb + bsr, cb, cb + bsc, 8)
                sy, sx = by - y0, bx - x0
                S = D[:, sy:sy + bh, sx:sx + bw]; Mm = Mo[:, sy:sy + bh, sx:sx + bw]
                if min(sy, sx) < 0 or S.shape[1:] != (bh, bw) or np.isnan(Mm).mean() > 0.5:
                    continue
                t, pk = RL.peak_sub(RL.ncc_stack(S, Mm, RL.hann2(bh, bw)), 5)
                cc = np.array([rb + bsr / 2, cb + bsc / 2])
                cells.append(cc); pix.append(A[:, :2] @ cc + A[:, 2] + t); pks.append(pk)
        cells, pix, pks = np.array(cells), np.array(pix), np.array(pks)
        if len(pks) < 6:
            break
        keep = pks > 0.3 * np.median(pks)
        if keep.sum() < 6:
            break
        Anew, r = RL.fit_affine(cells[keep], pix[keep])
        rr = np.hypot(r[:, 0], r[:, 1])
        if rr.max() > 1.5 and (rr < 1.5).sum() >= 6:
            k2 = np.where(keep)[0][rr < 1.5]
            Anew, r = RL.fit_affine(cells[k2], pix[k2]); rr = np.hypot(r[:, 0], r[:, 1])
        if np.abs(Anew[:, :2] - A0[:, :2]).max() > 0.05 * np.abs(A0[:, :2]).max():
            break
        step = np.abs(Anew - A).max()
        A = Anew
        if step < 0.01:
            break
    return A


def cell_grid(r0, c0, n=WIN):
    cy, cx = np.meshgrid(np.arange(r0, r0 + n) + 0.5, np.arange(c0, c0 + n) + 0.5, indexing='ij')
    return np.stack([cy, cx], -1)


def affine_centres(A, r0, c0, n=WIN):
    return cell_grid(r0, c0, n) @ np.asarray(A)[:, :2].T + np.asarray(A)[:, 2]


def subtile_centres(m, gt, Awin, r0, c0, sub=50):
    """rungs_lib.subtile_centres without strips: one lab lock per 50 x 50 sub-tile."""
    cen = np.zeros((WIN, WIN, 2))
    for a in range(0, WIN, sub):
        for b in range(0, WIN, sub):
            A = lock_affine(m, gt, Awin, r0 + a, c0 + b, sub, sub)
            cen[a:a + sub, b:b + sub] = affine_centres(A, r0 + a, c0 + b, sub)
    return cen


class LineMap:
    """rungs_lib.LineMap reduced to to_scan: the repair's warp carrying R centres back to U (LAB only)."""
    def __init__(self):
        self.L = json.loads(LINES_PATH.read_text())
        self.LN = RL.Lines(self.L, 0)
        self.Ty = self.LN.row_thresholds()
        self.C1 = self.LN.col_lines_pass1()

    def to_scan(self, cen_r):
        y = cen_r[..., 0].ravel(); x = cen_r[..., 1].ravel()
        Y0 = int(np.floor(y.min())) - 6; Y1 = int(np.ceil(y.max())) + 7
        X0 = int(np.floor(x.min())) - 6; X1 = int(np.ceil(x.max())) + 7
        Ys, Xs = RL.apply_maps(self.LN, self.Ty, self.C1, np.arange(Y0, Y1), X0, X1)
        yc = np.rint(y).astype(int); xc = np.rint(x).astype(int)
        ky = np.ceil(y - 3.5).astype(int)[:, None] + np.arange(7)[None, :]
        kx = np.ceil(x - 3.5).astype(int)[:, None] + np.arange(7)[None, :]
        sy = Ys[ky - Y0, (xc - X0)[:, None]]
        sx = Xs[(yc - Y0)[:, None], kx - X0]
        out_y = 0.5 * (sy.min(1) + sy.max(1)) + (y - 0.5 * (ky[:, 0] + ky[:, -1]))
        out_x = 0.5 * (sx.min(1) + sx.max(1)) + (x - 0.5 * (kx[:, 0] + kx[:, -1]))
        return np.stack([out_y, out_x], -1).reshape(cen_r.shape)


def fit_cells_affine(cen, r0, c0):
    g = cell_grid(r0, c0, cen.shape[0]).reshape(-1, 2)
    A, _res = RL.fit_affine(g, cen.reshape(-1, 2))
    return A


def crop_for(m, cen, pitch):
    """window.py's crop_for, verbatim: the window's cells plus HALO + 1.5 cells + 8 px."""
    mg = (HALO + 1.5) * pitch + 8
    y0 = int(np.floor(cen[..., 0].min() - mg)); y1 = int(np.ceil(cen[..., 0].max() + mg))
    x0 = int(np.floor(cen[..., 1].min() - mg)); x1 = int(np.ceil(cen[..., 1].max() + mg))
    return RL.read_crop(m, y0, x0, y1 - y0, x1 - x0), np.array([y0, x0], float)


# ------------------------------------------------------------------------------------------- levels
def build_planes(native_rgb, scale):
    scale = Fraction(scale)
    if scale == 1:
        return [np.ascontiguousarray(native_rgb[..., c]) for c in range(3)]
    tr = AreaPixelTransform(scale)
    return [area_decimate(np.ascontiguousarray(native_rgb[..., c]), tr) for c in range(3)]


def luma_of(planes):
    return plane_mean_luma_f32(*planes)


def to_level(p_native, scale):
    scale = float(scale)
    return p_native.copy() if scale == 1 else (np.asarray(p_native, np.float64) + 0.5) / scale - 0.5


def to_native(p_level, scale):
    scale = float(scale)
    return p_level.copy() if scale == 1 else scale * (np.asarray(p_level, np.float64) + 0.5) - 0.5


# ------------------------------------------------------------------------------------------- BLIND fit
def make_pixels(luma, origin, prior):
    support = np.ones(luma.shape, bool)
    return pose.window_pixels(luma, support, origin, (WIN, WIN), float(prior), 255.0, ROW)


def spectral_box(pixels):
    """The spectral crop's box in the pixels' own (level) index space: pose.fit_window_pose 505-514."""
    wy, wx = pixels.origin_yx
    prior = pixels.pitch_prior
    py1 = min(pixels.filled.shape[0], wy + int(round(WIN * prior)))
    px1 = min(pixels.filled.shape[1], wx + int(round(WIN * prior)))
    h, w = py1 - wy, px1 - wx
    cap = pose.SPECTRAL_PX
    cy = (h - min(h, cap)) // 2
    cx = (w - min(w, cap)) // 2
    return wy + cy, wy + cy + min(h, cap), wx + cx, wx + cx + min(w, cap)


def spectral_of(pixels):
    y0, y1, x0, x1 = spectral_box(pixels)
    return pixels.filled[y0:y1, x0:x1]


def pitches_of(freq):
    if freq is None:
        return None, None
    J = pose.jacobian_from_reciprocal(freq)
    py, px, _a, _o = pose.pose_metrics(J)
    return py, px


def gated(freq, prior, tol):
    """pose.fit_window_pose's gate (516-526) at an explicit tolerance around `prior`."""
    if freq is None:
        return None
    J = pose.jacobian_from_reciprocal(freq)
    py, px, ang, orth = pose.pose_metrics(J)
    if (abs(py / prior - 1.0) > tol or abs(px / prior - 1.0) > tol
            or abs(orth) > pose.SHEAR_TOLERANCE_DEG or float(np.linalg.det(J)) <= 0.0):
        return None
    return freq, J, py, px, ang, orth


def gate_why(freq, prior, tol):
    """Why `gated` refuses a fit (None when it passes): the first failing test, with the numbers."""
    if freq is None:
        return 'no_peak'
    J = pose.jacobian_from_reciprocal(freq)
    py, px, _ang, orth = pose.pose_metrics(J)
    if abs(py / prior - 1.0) > tol:
        return f'pitch_y {py / prior - 1.0:+.4f}'
    if abs(px / prior - 1.0) > tol:
        return f'pitch_x {px / prior - 1.0:+.4f}'
    if abs(orth) > pose.SHEAR_TOLERANCE_DEG:
        return f'shear {orth:+.2f} deg'
    if float(np.linalg.det(J)) <= 0.0:
        return 'det <= 0'
    return None


def finish(pixels, g):
    """The phase and the pose after a gated fit, as pose.fit_window_pose 545-571 builds them today."""
    if g is None:
        return None
    freq, J, py, px, ang, orth = g
    phase = pose._fit_phase(pixels, J)
    if phase is None:
        return None
    phase_yx, contrast = phase
    wy, wx = pixels.origin_yx
    origin = np.array([wy, wx], np.float64) + J @ np.asarray(phase_yx)
    p = pose.Pose((float(origin[0]), float(origin[1])),
                  ((float(J[0, 0]), float(J[0, 1])), (float(J[1, 0]), float(J[1, 1]))),
                  phase_yx, ang, terms=pose.page_map.NO_TERMS)
    return pose.PoseSegment(p, (WIN, WIN), 0, contrast, (py, px), orth)


def reader_fit(pixels, tol):
    """pose.fit_window_pose as the reader runs it (no seed), with the route it took (rungs_lib.reader_fit)."""
    old = pose.PITCH_TOLERANCE
    pose.PITCH_TOLERANCE = tol
    try:
        spec = spectral_of(pixels)
        blind = pose.lattice_reciprocal(spec, pixels.pitch_prior)
        gb = gated(blind, pixels.pitch_prior, tol)
        fit = pose.fit_window_pose(pixels, None)
        if gb is not None:
            route, freq = 'blind', blind
        else:
            retry = pose.lattice_reciprocal(spec, pixels.pitch_prior, prior_f=np.array(
                [[1.0 / pixels.pitch_prior, 0.0], [0.0, 1.0 / pixels.pitch_prior]]))
            gr = gated(retry, pixels.pitch_prior, tol)
            route, freq = ('retry_declared', retry) if gr is not None else ('refused', retry)
    finally:
        pose.PITCH_TOLERANCE = old
    return fit.segment, route, blind, freq


def rows_fit(pixels, rows, tol):
    spec = spectral_of(pixels)
    freq = pose.lattice_reciprocal(spec, pixels.pitch_prior, prior_f=np.asarray(rows, np.float64))
    return finish(pixels, gated(freq, pixels.pitch_prior, tol)), freq


def mirror_rows(freq, f_dev, which):
    """rungs_lib.mirror_rows, verbatim: the observed line mirrored about the device frequency."""
    rows = np.asarray(freq, np.float64).copy()
    for k in which:
        f = rows[k]; n = np.linalg.norm(f)
        rows[k] = f / n * (2.0 * f_dev[k] - n)
    return rows


def word_pass(pixels, segment, expected_of, do_refine=True):
    """rungs_lib.word_pass, verbatim (today's signatures checked): sample, support floor, address core,
    stage_a centre then rest, word_address, refine, straddle audit.  expected_of: SCORING ONLY."""
    out = dict(lock=False, placed=False, correct=False, quality=None, reason=None, true_mismatch=None)
    if segment is None:
        out['reason'] = 'pose_refused'; return out
    sample = pose.sample_segment(pixels, segment, None)
    if sample is None or int(sample.mask.sum()) < place.E022_SUPPORT_FLOOR_SITES:
        out['reason'] = 'insufficient_support'; return out
    core = pose.address_core(sample.mask)
    memo = pose.ScoreMemo(REFERENCE)
    admitted = None
    for stage in (words.STAGE_CENTRE, words.STAGE_REST):
        res = words.stage_a(sample.bits, core, ROW, stage)
        if res.reason == 'attempt_budget_exceeded':
            continue
        admitted = place.word_address(memo, sample.evidence, sample.bits, core, res.candidates,
                                      PAGE_DOMAIN, FLOOR)
        if admitted is not None:
            break
    # ---- scoring (truth) from here on
    exp = expected_of(segment.pose.origin_yx)
    tm = min(memo.parity_score(sample.evidence, sample.bits, core, GT_PAGE,
                               (exp[0] + dy, exp[1] + dx), 0, pose.WHOLE_WORD_PARITY)[0]
             for dy in (-1, 0, 1) for dx in (-1, 0, 1))
    out['true_mismatch'] = round(float(tm), 4)
    out['expected_origin'] = list(exp)
    if admitted is None:
        out['reason'] = 'no_word'; return out
    cand, mismatch = admitted
    out['lock'] = True
    out['quality'] = round(float(mismatch), 4)
    out['page'] = int(cand.page); out['origin'] = [int(cand.page_origin_yx[0]), int(cand.page_origin_yx[1])]
    out['rot_k'] = int(cand.rot_k)
    out['correct'] = bool(cand.page == GT_PAGE and cand.rot_k == 0
                          and max(abs(cand.page_origin_yx[0] - exp[0]), abs(cand.page_origin_yx[1] - exp[1])) <= 2)
    page, rot_k, origin_yx = cand.page, cand.rot_k, cand.page_origin_yx
    if do_refine:
        refined = pose.refine_patch_pose(pixels, sample, REFERENCE, page, origin_yx, rot_k)
        if refined is not None and int(refined.sample.mask.sum()) >= place.E022_SUPPORT_FLOOR_SITES:
            sample = refined.sample
            core = pose.address_core(refined.sample.mask)
    _aud, refused, _kept, residual = pose.audit_segment(sample, core, REFERENCE, page, origin_yx, rot_k, FLOOR)
    out['audit_residual'] = round(float(residual), 4)
    out['placed'] = not refused
    out['reason'] = 'straddle_audit_refused' if refused else 'accepted'
    return out


def classify(p, t):
    """rungs_lib.classify, verbatim: the line a fitted pitch p (level px) is, by the truth's lines t."""
    if p is None or not np.isfinite(p):
        return 'none'
    if abs(p / 2.0 - 1.0) < 0.0015:
        return 'nyquist'
    cands = {}
    for k in ('dev', 'mean', 'mirror'):
        cands[k] = t[k]
        f = 1.0 / t[k]
        if f > 0.5:
            cands['alias_' + k] = 1.0 / abs(1.0 - f)
    sep = abs(t['mean'] / t['dev'] - 1)
    if sep < 0.004:
        cands = {k: v for k, v in cands.items() if k in ('dev', 'alias_dev')}
    tol = 0.006 if sep > 0.012 else 0.004
    rel = {k: abs(p / v - 1) for k, v in cands.items()}
    k = min(rel, key=rel.get)
    return k if rel[k] < tol else 'other'


def seg_lines(segment, t):
    if segment is None:
        return None
    py, px = segment.pitch_yx_px
    return [classify(py, t[0]), classify(px, t[1]), round(py, 4), round(px, 4)]


def freq_lines(freq, t):
    py, px = pitches_of(freq)
    return [classify(py, t[0]), classify(px, t[1]),
            None if py is None else round(py, 4), None if px is None else round(px, 4)]


def jdump(o):
    return json.dumps(o, default=lambda v: v.item() if hasattr(v, 'item') else (v.tolist() if hasattr(v, 'tolist') else str(v)))
