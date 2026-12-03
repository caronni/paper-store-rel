"""diag_zoom.py -- a diagnostic beside arm (4): the annulus's retry diagonal taken FIRST, no argmax.

Why: on the windows where the 3 % gate places and the annulus does not, the annulus's argmax took an
'other' line on x on some (table.md), while the gate's route reaches the mean through the retry's zoom at
the mean prior.  This arm asks the lattice at section 6.1's per-axis centre directly (pose's prior_f zoom
at diag(1 / centre)), the 6 % gate around the declared prior, pixels at the declared prior: the annulus's
centre without its argmax.  Same LAB geometry, levels and word pass as window_arms.py.
Run from the worktree root:
  OMP_NUM_THREADS=1 PYTHONPATH=src:. env/bin/python measure/e049_lattice_arms/diag_zoom.py A B
Writes scratch/e049-lattice-arms/diag_zoom/wNN.json.
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np

import annulus as AN
import arms_lib as L

OUT = L.TREE / 'scratch/e049-lattice-arms/diag_zoom'


def run_window(k, linemap, gt, scans, prep, profile):
    t0 = time.time()
    cy0, cx0 = L.window_grid()[k]
    mR, mU = scans['R'], scans['U']
    AR = L.lock_affine(mR, gt, prep['R'], cy0, cx0, L.WIN, L.WIN)
    cenR = L.subtile_centres(mR, gt, AR, cy0, cx0, 50)
    AU1 = L.fit_cells_affine(linemap.to_scan(cenR), cy0, cx0)
    AR1 = L.fit_cells_affine(cenR, cy0, cx0)
    pU, pR = L.RL.lin_terms(AU1)[:2], L.RL.lin_terms(AR1)[:2]
    cen_ref = L.affine_centres(AU1, cy0, cx0)
    crop, org = L.crop_for(mU, cen_ref, float(np.mean(pU)))
    Ainv = np.linalg.inv(AU1[:, :2]); Ao = AU1[:, 2]
    rec = dict(k=k, levels={})
    for s in L.LEVELS:
        sF = float(s)
        luma = L.luma_of(L.build_planes(crop, s))
        corner = L.to_level(cen_ref[0, 0] - 0.5 * np.array(pU) - org, s)
        orgL = (int(round(corner[0])), int(round(corner[1])))
        t = {a: dict(dev=pR[a] / sF, mean=pU[a] / sF) for a in (0, 1)}
        for a in (0, 1):
            t[a]['mirror'] = 1.0 / (2.0 / t[a]['dev'] - 1.0 / t[a]['mean'])

        def expected_of(o_level, s=s):
            c = Ainv @ (L.to_native(np.asarray(o_level, float), s) + org - Ao)
            return (int(np.floor(c[0])), int(np.floor(c[1])))

        priors = [('', 2.0 if not isinstance(s, int) else L.DECLARED_NATIVE_PPC / sF)]
        if not isinstance(s, int):
            priors.append(('declared', L.DECLARED_NATIVE_PPC / sF))
        P = {}
        for name, prior in priors:
            pix = L.make_pixels(luma, orgL, prior)
            terms = AN.annulus_terms(pix, profile, s, org)
            cy, cx = terms['centre_yx']
            freq = AN.lattice_reciprocal_axes(L.spectral_of(pix), prior, terms['centre_yx'], terms['band_yx'],
                                              prior_f=np.array([[1.0 / cy, 0.0], [0.0, 1.0 / cx]]))
            seg = L.finish(pix, L.gated(freq, prior, L.GATE_DEFAULT))
            P[name or 'zoom'] = dict(prior=prior, centre_yx=terms['centre_yx'], lines=L.freq_lines(freq, t),
                                     gate=L.gate_why(freq, prior, L.GATE_DEFAULT),
                                     **L.word_pass(pix, seg, expected_of))
        rec['levels'][L.label(s)] = P
    rec['total_s'] = round(time.time() - t0, 1)
    return rec


def main():
    a, b = int(sys.argv[1]), int(sys.argv[2])
    OUT.mkdir(parents=True, exist_ok=True)
    prep = L.load_prep(); gt = L.RL.gt_cells(str(L.GT_PATH)); linemap = L.LineMap()
    profile = AN.BlindProfile(); scans = {k: L.open_scan(k) for k in ('U', 'R')}
    for k in range(a, b):
        path = OUT / f'w{k:02d}.json'
        if path.exists():
            continue
        rec = run_window(k, linemap, gt, scans, prep, profile)
        rec['code'] = L.code_identity()
        path.write_text(L.jdump(rec))
        print(k, rec['total_s'], ' '.join(f"{lab}:{''.join(str(int(v['placed'])) for v in P.values())}"
                                          for lab, P in rec['levels'].items()), flush=True)


if __name__ == '__main__':
    main()
