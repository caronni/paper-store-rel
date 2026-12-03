"""Check: does the channels worker's own strip-offset data prefer a 4 px (one 600-dpi dot)
step at each dropped line, or another step size?  Refits its band drop model
(fit_drops, imported from its script) with the step Q fixed at 1..6 px, per axis,
on the strip offsets it saved (work/strips_pN.npz, pass A = uniform lattice)."""
import sys, json, numpy as np, pathlib
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/channels')
import toner_channels as tc
W = pathlib.Path('<tmp>')
res = json.load(open('scratch/typed-11-11/dots-2400/channels/results.json'))
out = {}
for fn in (1, 4, 7):
    z = np.load(W / f'strips_p{fn}.npz')
    A = np.array(res['pages'][f'p{fn}']['page_affine_cells_to_px'])
    trs, tcs = np.array(z['tr']), np.array(z['tc'])
    o = {}
    for ax, key, ids in ((0, 'dyA', trs), (1, 'dxA', tcs)):
        s = np.sign(A[ax, ax])
        bands = sorted(set(ids.tolist()))
        D = [np.nan_to_num(np.nanmedian(z[key][ids == b], 0)) for b in bands]
        rows = {}
        for Q in (0.0, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0):
            sse = 0; n = 0; pure = 0
            for d in D:
                if Q == 0:
                    X = np.c_[np.ones(64), np.arange(64)]; r = d - X @ np.linalg.lstsq(X, d, rcond=None)[0]
                    sse += (r ** 2).sum(); continue
                h, s_ = tc.fit_drops(d, Q=Q * s, lam=0.0 if False else 2.0)
                k = int((h == 1).sum()); n += k; sse += s_; pure += s_ - 2.0 * k
            rows[Q] = dict(rms_px=float(np.sqrt(pure / (64 * len(D)))) if Q else float(np.sqrt(sse / (64 * len(D)))),
                           drops=n)
        o['y' if ax == 0 else 'x'] = rows
    out[f'p{fn}'] = o
    for a in 'yx':
        print(fn, a, ' '.join(f'Q{q}:{v["rms_px"]:.3f}/{v["drops"]}' for q, v in o[a].items()))
json.dump(out, open('scratch/typed-11-11/dots-2400/verify/q_free.json', 'w'), indent=1)
