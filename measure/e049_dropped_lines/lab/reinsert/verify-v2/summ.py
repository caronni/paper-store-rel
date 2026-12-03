"""Summary of vmeas.py JSON files.  usage: summ.py M.json [M2.json ...] [--per-joint] [--per-line Q,Q]"""
import json, sys
import numpy as np

args = [x for x in sys.argv[1:] if not x.startswith('--')]
perj = '--per-joint' in sys.argv
pl = None
for x in sys.argv[1:]:
    if x.startswith('--per-line='):
        pl = [int(v) for v in x.split('=')[1].split(',')]


def q(v, f='%.2f'):
    return '-' if v is None or (isinstance(v, float) and not np.isfinite(v)) else f % v


def stats(xs, absval=True):
    xs = np.array([x for x in xs if x is not None], float)
    if not len(xs):
        return 'n 0'
    a = np.abs(xs) if absval else xs
    return f'n {len(xs)} med {np.median(a):.2f} p90 {np.percentile(a, 90):.2f} max {a.max():.2f}' + \
        (f' (signed med {np.median(xs):+.2f})' if absval else f' p10 {np.percentile(xs, 10):.2f}')


R = [json.load(open(p)) for p in args]
labs = ['before'] + R[0]['imgs']
s = R[0]['dpi'] / 2400
for lab in labs:
    tl = [t[lab] for r in R for t in r['per_tile'] if isinstance(t.get(lab), dict)]
    if not tl:
        print(lab, 'no tiles'); continue
    pit = np.array([t['pitch'] for t in tl])
    rr = [t['rows'] for t in tl if t['rows']]; cc = [t['cols'] for t in tl if t['cols']]
    pr = [d for t in rr for d in t['printer']]; pc = [d for t in cc for d in t['printer']]
    jj = [d for t in cc for d in t['joint']]
    jr = [j for t in rr for j in t['jumps'] if not j[2]]; jcj = [j for t in cc for j in t['jumps']]
    print(f'== {lab}: tiles {len(tl)}, pitch y {pit[:, 0].mean():.3f} (sd {pit[:, 0].std():.3f}) x {pit[:, 1].mean():.3f} (sd {pit[:, 1].std():.3f})')
    print(f'   rms rows {np.sqrt(np.mean([t["rms"] ** 2 for t in rr])):.3f} cols {np.sqrt(np.mean([t["rms"] ** 2 for t in cc])):.3f}')
    print(f'   row-line step      {stats([d["J"] for d in pr if not d["pair"]])}')
    print(f'   col-line step      {stats([d["J"] for d in pc if not d["pair"]])}')
    print(f'   col pair steps     {stats([d["J"] for d in pc if d["pair"]])}')
    print(f'   joint step (alone) {stats([d["J"] for d in jj if not d["pair"]])}')
    print(f'   joint pair step    {stats([d["J"] for d in jj if d["pair"]])}')
    print(f'   thin width rows px {stats([d["width"] for d in pr], False)}')
    print(f'   thin width cols px {stats([d["width"] for d in pc], False)}')
    print(f'   thin centre dev r/c {stats([d["centre"] for d in pr])} / {stats([d["centre"] for d in pc])}')
    print(f'   joint cell width   {stats([d["width"] for d in jj], False)}')
    rows_j = [j for t in rr for j in t['jumps']]; cols_j = [j for t in cc for j in t['jumps']]
    def cl(js):
        e = [j for j in js if not j[2]]; p_ = [j for j in js if j[2] and all(w[0] == 'p' for w in j[2])]
        jn = [j for j in js if any(w[0] == 'j' for w in j[2])]
        return f'{len(js)} boundaries > {2 * s:.1f} px (near printer {len(p_)}, near joint {len(jn)}, elsewhere {len(e)})'
    print(f'   jumps rows {cl(rows_j)}; cols {cl(cols_j)}')
    if lab != 'before':
        ex = [(t['tile'], j) for r in R for t in r['per_tile'] if isinstance(t.get(lab), dict)
              for ax in ('rows', 'cols') if t[lab][ax] for j in t[lab][ax]['jumps']]
        if ex:
            print('     after-jumps:', ex[:12])
    if perj:
        by = {}
        for d in jj:
            by.setdefault(d['joint'], []).append(d)
        print('   per joint: ' + '; '.join(f'j{k}: ' + ','.join(('P' if d['pair'] else '') + q(d['J']) + ('/w' + q(d['width'], '%.1f') if d['width'] is not None else '') for d in v)
                                         for k, v in sorted(by.items())))
    if pl:
        for qq in pl:
            print(f'   line {qq}: ' + ' '.join(q(d['J']) + '/w' + q(d['width'], '%.1f') for d in pc + pr if d['q'] == qq))
for r in R:
    if 'raw_error' in r:
        print('raw error (%d tiles):' % r['error_tiles'], r['tiles'][:2], '...')
        for lab, e in r['raw_error'].items():
            print(f'   {lab:10s} ' + '  '.join(f'{pl_} all {v["all"]:.4f} thin {v["printer_thin"]:.4f} joint {q(v["joint"], "%.4f")}' for pl_, v in e.items()))
