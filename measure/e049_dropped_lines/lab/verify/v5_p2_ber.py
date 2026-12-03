"""Does ignoring the per-plane offset explain the grid worker's high p2 cyan error?
Own code on its strip x@600,256 of p2: cell samples (3 x 3 px mean) at the joint
lattice vs at each plane's own offset; raw channel and an in-sample 3 x 3 + offset
unmixing (as the grid worker fits it per strip); best single threshold."""
import sys, json
import numpy as np
sys.path.insert(0, 'scratch/typed-11-11/dots-2400/verify')
import vlib, v4_strip as v4, v2_tiles as v2
m = vlib.scan(2); G = vlib.gt(1)
v0, v1, u0, u1 = 600, 728, 256, 768
A, rms = v4.strip_affine(m, G, v4.A_page, v0, v1, u0, u1)
y0, x0, h, w = vlib.box(A, v0, v1, u0, u1, 12)
D = vlib.dens(vlib.crop(m, y0, x0, h, w)).transpose(2, 0, 1); Tm = vlib.template(G, A, y0, x0, h, w, v0, v1, u0, u1)
poff = [vlib.ncc_shift(D, Tm, 4, planes=(k,))[0].tolist() for k in range(3)]
vc, uc = np.meshgrid(np.arange(v0, v1) + 0.5, np.arange(u0, u1) + 0.5, indexing='ij')
Gt = G[:, v0:v1, u0:u1]
out = {'plane_offsets_px': poff}
for nm, po in (('joint_lattice', [[0, 0]] * 3), ('per_plane_offset', poff)):
    # all 3 channels at each plane's position, for the unmixing
    V9 = np.stack([v2.sample(m, A, [po[k]] * 3, vc, uc) for k in range(3)])     # [plane pos, ch, v, u]
    r = {}
    for k, pl in enumerate('CMY'):
        raw = V9[k, k].ravel(); b = Gt[k].ravel()
        X = np.c_[V9[k].reshape(3, -1).T, np.ones(b.size)]
        un = X @ np.linalg.lstsq(X, b.astype(float), rcond=None)[0]
        r[pl] = {'raw_ber': vlib.best_threshold(raw, b)[1], 'raw_dprime': vlib.dprime(raw, b),
                 'unmixed_ber': vlib.best_threshold(un, b)[1]}
    out[nm] = r
    print(nm, {pl: {a: round(x, 4) for a, x in q.items()} for pl, q in r.items()})
print('poff', np.round(poff, 2).tolist())
vlib.save('v5_p2_ber.json', out)
