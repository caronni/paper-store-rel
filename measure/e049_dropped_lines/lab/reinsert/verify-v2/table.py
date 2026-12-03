"""One line per crop and image from vmeas JSON files: pitch, rms, printer steps, joint steps, thinned-cell
width, jumps over 2 px x s, raw error per toner (all / former thinned).  usage: table.py M.json ..."""
import json, sys
import numpy as np


def med(x, a=True):
    x = [v for v in x if v is not None]
    return np.median(np.abs(x) if a else x) if x else np.nan


for p in sys.argv[1:]:
    R = json.load(open(p)); s = R['dpi'] / 2400
    for lab in ['before'] + R['imgs']:
        tl = [t[lab] for t in R['per_tile'] if isinstance(t.get(lab), dict)]
        if not tl:
            continue
        pit = np.array([t['pitch'] for t in tl])
        rr = [t['rows'] for t in tl if t['rows']]; cc = [t['cols'] for t in tl if t['cols']]
        pr = [d for t in rr for d in t['printer']]; pc = [d for t in cc for d in t['printer'] if not d['pair']]
        jj = [d for t in cc for d in t['joint']]
        J = [d['J'] for d in jj]; Jmax = max([abs(v) for v in J if v is not None], default=np.nan)
        jumps = sum(len(t['jumps']) for t in rr + cc)
        e = R.get('raw_error', {}).get(lab, {})
        es = ' '.join(f'{k} {v["all"]:.3f}/{v["printer_thin"]:.3f}' for k, v in e.items())
        print(f'{p.split("/m-")[-1][:-5]:12s} {lab:7s} n{len(tl):3d} pitch {pit[:, 0].mean():.3f}/{pit[:, 1].mean():.3f} '
              f'rms {np.sqrt(np.mean([t["rms"] ** 2 for t in rr])):.2f}/{np.sqrt(np.mean([t["rms"] ** 2 for t in cc])):.2f} '
              f'step r {med([d["J"] for d in pr]):.2f} c {med([d["J"] for d in pc]):.2f} (max {max([abs(d["J"]) for d in pc if d["J"] is not None], default=np.nan):.2f}) '
              f'joint {med(J):.2f} signed {med(J, False):+.2f} max {Jmax:.2f} '
              f'thinW {med([d["width"] for d in pr], False):.2f}/{med([d["width"] for d in pc], False):.2f} '
              f'jumps>{2 * s:.0f}px {jumps}  err {es}')
