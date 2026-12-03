"""Score read_lane.py outputs: per job and window, the per-plane bit
error of sign(LLR) against page 7's printed truth (page006_gt.npy, two
dots a cell, cells = dots[::2, ::2]; LLR > 0 read as bit 1, the
convention color_model uses), the mean |LLR|; and the identity of
points and values between result files for the same job name.

usage: score.py <out1.pkl> [<out2.pkl> ...]"""
import sys, pickle
from pathlib import Path
import numpy as np
_ROOT: Path = Path(__file__).resolve().parents[2]
MAIN: Path = next((d for d in (_ROOT, *_ROOT.parents) if (d / 'env/bin/python').exists()), _ROOT)  # the main checkout, bootstrap/env.py's rule
GT = str(MAIN / 'bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/page006_gt.npy')
_gt = None


def truth():
    global _gt
    if _gt is None:
        d = np.unpackbits(np.load(GT), axis=2, bitorder='big')
        _gt = np.ascontiguousarray(d[:, ::2, ::2])
    return _gt


def score(ev):
    if ev is None:
        return None
    cells, v = ev
    g = truth()[:, cells[:, 0], cells[:, 1]].T          # (n, 3)
    hard = (v > 0).astype(np.uint8)
    err = (hard != g).mean(axis=0)
    return dict(n=int(cells.shape[0]), err=err, mag=np.abs(v).mean(axis=0),
                zero=(v == 0).mean(axis=0))


def table(res, label):
    for name, out in res.items():
        print(f'-- {label} {name}: reason {out["reason"]} head {out["head"]} certs {out["n_certs"]}'
              + (f' assembly {out.get("assembly_reason")}' if out.get('test') else ''))
        for part in ('fit', 'test'):
            tot = []
            for w, r in out[part].items():
                s = score(r['ev'])
                if s is None:
                    print(f'   {part} {w[3]} no evidence'); continue
                tot.append(s)
                print(f'   {part} {str(w[3]):22s} n {s["n"]:6d} err C {s["err"][0]:.3f} M {s["err"][1]:.3f} '
                      f'Y {s["err"][2]:.3f}  |llr| {s["mag"][0]:.2f} {s["mag"][1]:.2f} {s["mag"][2]:.2f}'
                      f'  zero {s["zero"].max():.3f}')
            if tot:
                n = np.array([s['n'] for s in tot], float)
                e = np.array([s['err'] for s in tot])
                m = (e * n[:, None]).sum(0) / n.sum()
                print(f'   {part} ALL n {int(n.sum())} err C {m[0]:.4f} M {m[1]:.4f} Y {m[2]:.4f}')


def main():
    files = sys.argv[1:]
    results = [pickle.load(open(f, 'rb')) for f in files]
    for f, res in zip(files, results):
        table(res, f.split('/')[-1])
    a = results[0]
    for f, b in zip(files[1:], results[1:]):
        for name in a:
            if name not in b:
                continue
            for part in ('fit', 'test'):
                same_p = same_v = True; maxd = 0.0
                for w in a[name][part]:
                    ra, rb = a[name][part][w], b[name][part].get(w)
                    if rb is None:
                        same_p = same_v = False; continue
                    same_p &= np.array_equal(ra['points'], rb['points'])
                    if ra['ev'] is None or rb['ev'] is None:
                        same_v &= ra['ev'] is rb['ev']; continue
                    same_v &= (np.array_equal(ra['ev'][0], rb['ev'][0])
                               and np.array_equal(ra['ev'][1], rb['ev'][1]))
                    if ra['ev'][1].shape == rb['ev'][1].shape:
                        maxd = max(maxd, float(np.abs(ra['ev'][1] - rb['ev'][1]).max()))
                if a[name][part]:
                    print(f'IDENTITY {files[0].split("/")[-1]} vs {f.split("/")[-1]} {name} {part}: '
                          f'points equal {same_p}, values equal {same_v}, max|dv| {maxd:.3g}')


if __name__ == '__main__':
    main()
