"""window_arms.py -- M0's four lattice arms on windows [a, b) of the study's 8 x 5 grid on the untouched
2400 dpi page 7.  One JSON per window in scratch/e049-lattice-arms/windows/.

CREDIT: the per-window flow is the study's window.py (scratch/typed-11-11/dots-2400/panel-state/real/rungs,
2026-11-12), part (a) placement on U only; part (b) reading, the S scan, the strips and level /5 dropped.

Run from the worktree root (run.sh does this):
  OMP_NUM_THREADS=1 PYTHONPATH=src:. env/bin/python \
      measure/e049_lattice_arms/window_arms.py A B

Per window: the LAB geometry as the harness's (R lock, 16 sub-tile locks, the warp to U, one affine on U),
which fixes the crop, the window's corner at each level and the truth's line names; then per level:
  base     pose.fit_window_pose at the declared prior, 6 % gate (the harness's 'base').
  mirror   the reader's line (the gated fit, else the blind line) mirrored about the device frequency, the
           device pitch per axis from the BLIND list (pitch.<axis>.device_pitch_segments_px); y, x, both.
  mean     the prior at the blind list's mean pitch (device pitch per axis x (1 - n / (2 L)), the two axes'
           mean as the harness's scalar prior), 3 % gate around it.
  annulus  section 6.1: the annulus per axis at prior x (1 - sum d / (k L_crop)) over the blind list's lines
           inside the spectral crop, half-width min(0.22, ...), 6 % gate around the declared prior, the retry
           diagonal at the same centre.
At the rational level 98/25 the harness's declared prior is 2.0, the level's MEAN pitch by construction
(7.84 / 3.92, the truth's), not the format's 8 / 3.92 = 2.0408: the prior-dependent arms run at both, the
second set under 'declared'.  Each fit then runs the harness's word pass (sample_segment, address core,
stage_a, word_address, refine_patch_pose, audit_segment).
"""
from __future__ import annotations

import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np

import annulus as AN
import arms_lib as L

OUT = L.TREE / 'scratch/e049-lattice-arms/windows'


def mirror_arm(pix, seg, blind, freq, f_dev, t, expected_of):
    """The study's mirror rule (window.py), the device frequency handed in."""
    base_f = freq if seg is not None else blind
    tries = []
    mir = dict(placed=False, lock=False, correct=False, reason='no_base_fit')
    if base_f is not None:
        mir = dict(placed=False, lock=False, correct=False, reason='no_word_after_mirror')
        for which in ((0,), (1,), (0, 1)):
            sg, _f = L.rows_fit(pix, L.mirror_rows(base_f, f_dev, which), L.GATE_DEFAULT)
            r = L.word_pass(pix, sg, expected_of)
            tries.append(dict(axes=list(which), lines=L.seg_lines(sg, t), placed=r['placed'],
                              lock=r['lock'], correct=r['correct'], quality=r['quality'],
                              true_mismatch=r['true_mismatch']))
            if r['placed']:
                mir = dict(r, axes=list(which)); break
    mir['tries'] = tries
    return mir


def prior_arms(luma, orgL, prior, s, org, t, f_dev, profile, expected_of):
    """base, mirror and annulus at one declared prior."""
    out = dict(prior=round(prior, 6))
    pix = L.make_pixels(luma, orgL, prior)
    out['identity_no_lines'] = AN.assert_identity(pix)
    seg, route, blind, freq = L.reader_fit(pix, L.GATE_DEFAULT)
    out['base'] = dict(route=route, blind_lines=L.freq_lines(blind, t), lines=L.seg_lines(seg, t),
                       blind_gate=L.gate_why(blind, prior, L.GATE_DEFAULT),
                       **L.word_pass(pix, seg, expected_of))
    out['mirror'] = mirror_arm(pix, seg, blind, freq, f_dev, t, expected_of)
    terms = AN.annulus_terms(pix, profile, s, org)
    seg4, route4, blind4, freq4 = AN.fit_annulus(pix, terms['centre_yx'], terms['band_yx'])
    out['annulus'] = dict(route=route4, terms=terms, blind_lines=L.freq_lines(blind4, t),
                          blind_gate=L.gate_why(blind4, prior, L.GATE_DEFAULT),
                          lines=L.seg_lines(seg4, t), **L.word_pass(pix, seg4, expected_of))
    return out


def run_window(k, linemap, gt, scans, prep, profile, record):
    t0 = time.time()
    cy0, cx0 = L.window_grid()[k]
    rec = dict(k=k, cell_origin=[cy0, cx0], levels={}, timing={}, reproduction={})
    mR, mU = scans['R'], scans['U']
    # ------------------------------------------------------------------ LAB geometry (crop, lines, scoring)
    AR = L.lock_affine(mR, gt, prep['R'], cy0, cx0, L.WIN, L.WIN)
    cenR = L.subtile_centres(mR, gt, AR, cy0, cx0, 50)
    cenU = linemap.to_scan(cenR)
    AU1 = L.fit_cells_affine(cenU, cy0, cx0)
    AR1 = L.fit_cells_affine(cenR, cy0, cx0)
    pitch = {'R': L.RL.lin_terms(AR1)[:2], 'U': L.RL.lin_terms(AU1)[:2]}
    rec['geometry'] = dict(pitch_yx={k2: [float(v) for v in p] for k2, p in pitch.items()},
                           record_pitch_yx={k2: record['geometry']['pitch_yx'][k2] for k2 in ('R', 'U')})
    rec['timing']['geometry_s'] = round(time.time() - t0, 1)
    meanp = float(np.mean(pitch['U']))
    cen_ref = L.affine_centres(AU1, cy0, cx0)
    crop, org = L.crop_for(mU, cen_ref, meanp)
    Ainv = np.linalg.inv(AU1[:, :2]); Ao = AU1[:, 2]
    dev_true = np.array(pitch['R'])
    for s in L.LEVELS:
        t1 = time.time()
        sF = float(s)
        lab = L.label(s)
        is_L = not isinstance(s, int)
        planes = L.build_planes(crop, s)
        luma = L.luma_of(planes)
        corner = L.to_level(cen_ref[0, 0] - 0.5 * np.array(pitch['U']) - org, s)
        orgL = (int(round(corner[0])), int(round(corner[1])))
        t = {a: dict(dev=dev_true[a] / sF, mean=pitch['U'][a] / sF) for a in (0, 1)}
        for a in (0, 1):
            t[a]['mirror'] = 1.0 / (2.0 / t[a]['dev'] - 1.0 / t[a]['mean'])
        f_dev = [sF / profile.dev_native[0], sF / profile.dev_native[1]]

        def expected_of(o_level, s=s):
            p = L.to_native(np.asarray(o_level, float), s) + org
            c = Ainv @ (p - Ao)
            return (int(np.floor(c[0])), int(np.floor(c[1])))

        R0 = record['placement']['U'][lab]
        P = dict(origin=list(orgL), record_origin=R0['origin'],
                 truth_lines={a: {kk: round(v, 4) for kk, v in t[a].items()} for a in (0, 1)},
                 record_placed=dict(base=R0['base']['placed'], mean=R0['mean']['placed'],
                                    mirror=R0['mirror']['placed']),
                 record_base_lines=R0['base_lines'], record_mean_prior=R0['mean_prior'])
        prior_decl = 2.0 if is_L else L.DECLARED_NATIVE_PPC / sF
        P.update(prior_arms(luma, orgL, prior_decl, s, org, t, f_dev, profile, expected_of))
        if is_L:
            P['declared'] = prior_arms(luma, orgL, L.DECLARED_NATIVE_PPC / sF, s, org, t, f_dev, profile,
                                       expected_of)
        # the mean arm: the blind list's mean pitch, a scalar as the harness's
        prior_m = float(np.mean(profile.mean_native)) / sF
        pixm = L.make_pixels(luma, orgL, prior_m)
        segm, routem, blindm, _freqm = L.reader_fit(pixm, L.GATE_MEAN)
        P['mean'] = dict(prior=round(prior_m, 6), route=routem, blind_lines=L.freq_lines(blindm, t),
                         lines=L.seg_lines(segm, t), **L.word_pass(pixm, segm, expected_of))
        rec['levels'][lab] = P
        rec['timing'][f'{lab}_s'] = round(time.time() - t1, 1)
    rec['timing']['total_s'] = round(time.time() - t0, 1)
    return rec


def main():
    import json
    a, b = int(sys.argv[1]), int(sys.argv[2])
    OUT.mkdir(parents=True, exist_ok=True)
    prep = L.load_prep()
    gt = L.RL.gt_cells(str(L.GT_PATH))
    linemap = L.LineMap()
    profile = AN.BlindProfile()
    scans = {k: L.open_scan(k) for k in ('U', 'R')}
    for k in range(a, b):
        path = OUT / f'w{k:02d}.json'
        if path.exists():
            continue
        record = json.loads((L.HARNESS / 'windows' / f'w{k:02d}.json').read_text())
        c0 = time.process_time()
        rec = run_window(k, linemap, gt, scans, prep, profile, record)
        rec['timing']['cpu_s'] = round(time.process_time() - c0, 1)
        rec['code'] = L.code_identity()
        path.write_text(L.jdump(rec))
        msg = []
        for lab, P in rec['levels'].items():
            msg.append(f"{lab}:b{int(P['base']['placed'])}r{int(P['mirror']['placed'])}"
                       f"m{int(P['mean']['placed'])}a{int(P['annulus']['placed'])}"
                       f"({''.join(x[:2] for x in (P['annulus']['lines'] or ['--', '--'])[:2])})")
        print(k, rec['timing']['total_s'], rec['timing']['cpu_s'], rec['timing']['geometry_s'], ' '.join(msg),
              flush=True)


if __name__ == '__main__':
    main()
