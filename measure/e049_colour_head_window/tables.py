"""per_window.csv and tables.md from the stage pickles of run.py (lane,
m1, m2, m3) in the scratch dir.  Pure numpy and scipy; no receiver import.

Every error is the per-plane share of payload (cargo) cells whose
sign(LLR) disagrees with page 7's truth (LLR > 0 read as bit 1; an exact
zero reads as bit 0).  'pooled' sums cells over the window rows, so a
cell in an overlap counts once per row that carries it.

usage: run.py tables   (or: python tables.py)"""
from __future__ import annotations

import csv
import pickle
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

SCRATCH: Path = Path('<tmp>/window')
HERE: Path = Path(__file__).resolve().parent
PL: tuple[str, str, str] = ('C', 'M', 'Y')
FEAT: tuple[str, str, str] = ('R', 'G', 'B')
#: state id = C + 2 M + 4 Y (CMY8 presence bits)
STATES: tuple[str, ...] = ('W', 'C', 'M', 'CM', 'Y', 'CY', 'MY', 'CMY')
RAW: tuple[float, ...] = (-8.0, -4.0, -2.0, 0.0, 2.0, 4.0, 8.0)
BAND: tuple[int, int] = (640, 896)
CMD: str = ('PYTHONPATH=<tree 1ad387ee>:measure/e049_colour_head_window '
            '<env>/bin/python -P measure/e049_colour_head_window/run.py tables')


def load(name: str) -> tuple[dict, list[dict]]:
    r = pickle.load(open(SCRATCH / f'{name}.pkl', 'rb'))
    return r[0], r[1:]


def rate(s: dict | None, key: str = 'err', n: str = 'n') -> np.ndarray:
    if s is None or s[n] == 0:
        return np.full(3, np.nan)
    return np.asarray(s[key], float) / s[n]


def pooled(scores: list[dict | None], key: str = 'err', n: str = 'n') -> tuple[np.ndarray, int]:
    ss = [s for s in scores if s is not None]
    tot = sum(s[n] for s in ss)
    if not tot:
        return np.full(3, np.nan), 0
    return sum(np.asarray(s[key], float) for s in ss) / tot, tot


def q(a: np.ndarray, p: float) -> float:
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    return float(np.percentile(a, p)) if a.size else float('nan')


def f(x: float, d: int = 4) -> str:
    return 'nan' if x is None or not np.isfinite(x) else f'{x:.{d}f}'


def table(head: list[str], rows: list[list]) -> str:
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    out += ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]
    return '\n'.join(out) + '\n'


def _certs_of(variant: str) -> list[tuple]:
    """The certificate keys run.py's M3 variant was given (minted before
    the variant's commit count)."""
    lim = {'ii_lt453': 453, 'iii_lt798': 798, 'iv_all': 10 ** 9}[variant]
    ex = pickle.load(open(SCRATCH / 'lane1.pkl', 'rb'))
    return [k for k, d in ex['certs'].items() if d['minted'] is not None and d['minted'][1] < lim]


def main() -> None:
    lmeta, (lane,) = load('lane')
    m1meta, m1 = load('m1')
    ex = pickle.load(open(SCRATCH / 'lane1.pkl', 'rb'))
    order = ex['order']
    rank = {w: i for i, w in enumerate(order)}
    wids = sorted(ex['placements'])
    A = {r['spec']['wid']: r for r in m1 if r['spec']['kind'] == 'm1a'}
    B = {r['spec']['wid']: r for r in m1 if r['spec']['kind'] == 'm1b'}
    C = lane['scores']
    LH = lane['head']
    cx = {w: (w[3][1] + w[3][3]) / 2 for w in wids}
    cy = {w: (w[3][0] + w[3][2]) / 2 for w in wids}
    band = {w: BAND[0] <= cx[w] < BAND[1] for w in wids}
    md: list[str] = []
    md.append('# e049_colour_head_window: tables\n')
    md.append('Every table below was made by `' + CMD + '` from the stage pickles '
              '(`run.py lane`, `run.py m1`, `run.py m2`, `run.py m3`; RUN.md). '
              'Errors: the per-plane share of payload (cargo) cells whose sign(LLR) disagrees with '
              'the truth (LLR > 0 read as bit 1, an exact zero as bit 0). Placements: run A\'s as '
              'stored in facts.npz (final, refined), not the birth affine. Lane 1, 354 windows. '
              'Record: run A\'s first lane-1 colour fire came at %d commits, with %d lane-1 windows '
              'committed before it.\n' % (ex['first_fire']['commits_before'],
                                          ex['first_fire']['lane1_windows']))

    # ---------------------------------------------------------- per window
    ea = {w: rate(A[w].get('own')) for w in wids}
    eb = {w: rate(B[w].get('own')) for w in wids}
    ec = {w: rate(C[w]) for w in wids}
    tr = {}; trc = {}; ntr = {}
    for w in wids:
        t = A[w].get('transfer')
        if t:
            tr[w], ntr[w] = pooled(list(t.values()))
            trc[w], _ = pooled([C[v] for v in t])
        else:
            tr[w] = trc[w] = np.full(3, np.nan); ntr[w] = 0
    cols = ['y0', 'x0', 'y1', 'x1', 'centre_x', 'centre_y', 'cyan_band', 'commit_rank']
    for v in 'abc':
        cols += [f'{v}_reason'] if v != 'c' else []
        cols += [f'{v}_err_{p}' for p in PL] + [f'{v}_mag_{p}' for p in PL] + [f'{v}_zero_{p}' for p in PL] + [f'{v}_n']
    cols += ['b_ring_size', 'tr_n_windows', 'tr_n_cells'] + [f'tr_err_{p}' for p in PL] + [f'tr_c_err_{p}' for p in PL]
    for v in 'ab':
        cols += [f'{v}_ctx', f'{v}_curves', f'{v}_ctx_reason', f'{v}_heldout_loss', f'{v}_word_loss', f'{v}_dust_loss']
        cols += [f'{v}_lab_{s}' for s in STATES]
        cols += [f'{v}_mean_{s}_{c}' for s in STATES for c in FEAT]
        cols += [f'{v}_pooledvar_{c}' for c in FEAT]
        cols += [f'{v}_pava_{p}_{x:+g}' for p in PL for x in RAW]
    with open(HERE / 'per_window.csv', 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(cols)
        for w in wids:
            y0, x0, y1, x1 = w[3]
            r = [y0, x0, y1, x1, cx[w], cy[w], int(band[w]), rank[w]]
            for v, res, e in (('a', A[w], ea[w]), ('b', B[w], eb[w]), ('c', None, ec[w])):
                s = res.get('own') if res is not None else C[w]
                if res is not None:
                    r.append(res.get('reason'))
                m = rate(s, 'mag'); z = rate(s, 'zero')
                r += [f(x, 5) for x in e] + [f(x, 3) for x in m] + [f(x, 5) for x in z] + [s['n'] if s else 0]
            r += [B[w].get('ring_size'), len(A[w].get('ring', [])), ntr[w]]
            r += [f(x, 5) for x in tr[w]] + [f(x, 5) for x in trc[w]]
            for res in (A[w], B[w]):
                h = res.get('head') or {}
                r += [int(bool(h.get('context'))), h.get('curves_applied', ''), h.get('ctx_reason', ''),
                      f(h.get('heldout_loss', np.nan)), f(h.get('word_heldout_loss', np.nan)),
                      f(h.get('dust_heldout_loss', np.nan))]
                r += list(np.asarray(h.get('labels_fit', np.zeros(8)), int))
                mm = h.get('qda_means', np.full((8, 3), np.nan))
                r += [f(mm[s, c], 5) for s in range(8) for c in range(3)]
                pv = h.get('pooled_cov_diag', np.full(3, np.nan))
                r += [f'{x:.3e}' for x in pv]
                pa = h.get('pava', np.full((3, 7), np.nan))
                r += [f(pa[p, i], 3) for p in range(3) for i in range(7)]
            wr.writerow(r)

    # ---------------------------------------------------------- M1 tables
    md.append('\n## M1: the head per window\n')
    md.append('(a) the head fitted on the window alone; (b) on the window and its ring (every lane-1 '
              'window whose extent intersects the window\'s extent dilated by 160 cells a side, the '
              'window included); (c) the lane head fitted once on all 354 windows. Pilots only. '
              'Each window scored on its own row from its own fit (c: from the lane fit). '
              'Ring sizes (b): min %d, median %d, max %d.\n' % (
                  min(B[w]['ring_size'] for w in wids),
                  int(np.median([B[w]['ring_size'] for w in wids])),
                  max(B[w]['ring_size'] for w in wids)))
    reasons_a: dict = {}
    reasons_b: dict = {}
    for w in wids:
        reasons_a[A[w]['reason']] = reasons_a.get(A[w]['reason'], 0) + 1
        reasons_b[B[w]['reason']] = reasons_b.get(B[w]['reason'], 0) + 1
    md.append(f'\nCalibrateAdopted reasons: (a) {reasons_a}; (b) {reasons_b}; (c) {lane["reason"]}.\n')
    rows = []
    for v, E, S in (('a', ea, {w: A[w].get('own') for w in wids}),
                    ('b', eb, {w: B[w].get('own') for w in wids}), ('c', ec, C)):
        arr = np.array([E[w] for w in wids])
        po, ncell = pooled(list(S.values()))
        mag = np.array([rate(S[w], 'mag') for w in wids]); zer = np.array([rate(S[w], 'zero') for w in wids])
        nw = int(np.isfinite(arr[:, 0]).sum())
        for i, p in enumerate(PL):
            rows.append([v, p, nw, f(q(arr[:, i], 50)), f(q(arr[:, i], 10)), f(q(arr[:, i], 90)),
                         f(po[i]), f(q(mag[:, i], 50), 3), f(q(zer[:, i], 50), 5), f(q(zer[:, i], 90), 5)])
    md.append('\n### M1.1 Per-plane cell error over the windows\n\n')
    md.append(table(['head', 'plane', 'windows scored', 'median', 'p10', 'p90', 'pooled',
                     'median mean abs LLR', 'median zero share', 'p90 zero share'], rows))

    def paired(E: dict, sel: list) -> list[list]:
        out = []
        for i, p in enumerate(PL):
            d = np.array([E[w][i] - ec[w][i] for w in sel])
            d = d[np.isfinite(d)]
            out.append([p, d.size, f(q(d, 50)), f(q(d, 10)), f(q(d, 90)),
                        int((d < 0).sum()), int((d > 0).sum()), int((d == 0).sum())])
        return out
    md.append('\n### M1.2 Paired difference per window against the lane head (c), all windows\n\n')
    rows = [['(a)-(c)'] + r for r in paired(ea, wids)] + [['(b)-(c)'] + r for r in paired(eb, wids)]
    md.append(table(['difference', 'plane', 'windows', 'median', 'p10', 'p90',
                     'count below 0 (window head better)', 'count above 0 (lane head better)', 'ties'], rows))

    md.append('\n### M1.3 Transfer: each window\'s own head (a) applied by assembly_job to the other '
              'windows of its ring, against the lane head (c) on the same windows\n\n')
    md.append('Per window head: the error pooled over the cells of its ring\'s other windows. '
              'The assembly batch is the ring\'s other windows (context bins over that batch; the '
              'one-window heads with a context matrix apply it there).\n\n')
    rows = []
    tsel = [w for w in wids if ntr[w] > 0]
    for i, p in enumerate(PL):
        t = np.array([tr[w][i] for w in tsel]); c = np.array([trc[w][i] for w in tsel])
        own = np.array([ea[w][i] for w in tsel])
        d = t - c
        allt, _n = pooled([s for w in tsel for s in A[w]['transfer'].values()])
        allc, _n2 = pooled([C[v] for w in tsel for v in A[w]['transfer']])
        rows.append([p, len(tsel), f(q(own, 50)), f(q(t, 50)), f(q(c, 50)), f(q(d, 50)), f(q(d, 10)), f(q(d, 90)),
                     int((d < 0).sum()), int((d > 0).sum()), f(allt[i]), f(allc[i])])
    md.append(table(['plane', 'window heads', 'median (a) on own window', 'median (a) on ring others',
                     'median (c) on the same', 'median diff', 'p10 diff', 'p90 diff',
                     'count transfer better', 'count lane better', 'pooled transfer', 'pooled (c) same cells'], rows))

    md.append('\n### M1.4 The heads: context, held-out loss, labels on the fit side\n\n')
    rows = []
    for v, R in (('a', A), ('b', B)):
        hs = [R[w].get('head') or {} for w in wids]
        ctxn = sum(1 for h in hs if h.get('context'))
        cur = np.array([h.get('curves_applied', np.nan) for h in hs if 'curves_applied' in h], float)
        hl = np.array([h.get('heldout_loss', np.nan) for h in hs], float)
        cr: dict = {}
        for h in hs:
            cr[h.get('ctx_reason')] = cr.get(h.get('ctx_reason'), 0) + 1
        rows.append([v, ctxn, f(q(cur, 50), 0), f(q(cur, 10), 0), f(q(cur, 90), 0), f(q(hl, 50)),
                     f(q(hl, 10)), f(q(hl, 90)), str(cr)])
    rows.append(['c (lane)', int(bool(LH.get('context'))), LH.get('curves_applied'), '', '',
                 f(LH['heldout_loss']), '', '', LH.get('ctx_reason')])
    md.append(table(['head', 'context matrix adopted (count)', 'curves applied median', 'p10', 'p90',
                     'heldout_loss median', 'p10', 'p90', 'context verdict reasons'], rows))
    rows = []
    for v, R in (('a', A), ('b', B)):
        lab = np.array([(R[w].get('head') or {}).get('labels_fit', np.full(8, np.nan)) for w in wids], float)
        rows.append([v + ' median'] + [f(q(lab[:, s], 50), 0) for s in range(8)])
        rows.append([v + ' min'] + [f(np.nanmin(lab[:, s]), 0) for s in range(8)])
        rows.append([v + ' max'] + [f(np.nanmax(lab[:, s]), 0) for s in range(8)])
    rows.append(['c (lane)'] + [str(int(x)) for x in LH['labels_fit']])
    md.append('\nLabels on the fit side per state:\n\n' + table(['head'] + list(STATES), rows))
    rows = []
    for v, R in (('a', A), ('b', B)):
        hs = [(w, R[w].get('head') or {}) for w in wids]
        hs = [(w, h) for w, h in hs if 'supported' in h]
        cnt = [sum(1 for _w, h in hs if not h['supported'][p]) for p in range(3)]
        anyn = [w for w, h in hs if not all(h['supported'])]
        why = sorted({r for _w, h in hs for r in h['unsupported_reasons'] if r})
        rows.append([v, len(hs)] + cnt + [len(anyn), sum(1 for w in anyn if w[3][2] - w[3][0] == 100),
                                         sum(1 for w in anyn if w[3][2] - w[3][0] == 200), ', '.join(why)])
    rows.append(['c (lane)', 1] + [int(not LH['supported'][p]) for p in range(3)] + [int(not all(LH['supported'])), '', '', ''])
    md.append('\nPlanes the head left unsupported (they emit exactly 0.0, an erasure):\n\n')
    md.append(table(['head', 'heads', 'C unsupported', 'M unsupported', 'Y unsupported', 'any plane',
                     'of them 100-cell windows', 'of them 200-cell windows', 'reasons'], rows))
    md.append('\n(56 of the 354 lane-1 windows are 100 x 100 cells, 298 are 200 x 200.)\n')

    md.append('\n### M1.5 QDA state means across windows: spread against the lane head and against sampling\n\n')
    md.append('Per state and feature (R, G, B over the divisor 255): the lane head\'s mean; the std '
              'across windows of the window heads\' means; the RMS of (window mean - lane mean); the '
              'expected sampling spread, the RMS over windows of the window\'s own fit-side per-state '
              'std over sqrt(n); the ratio std / expected. Heads that refused are left out.\n\n')
    for v, R in (('a', A), ('b', B)):
        rows = []
        ok = [w for w in wids if (R[w].get('head') or {}).get('qda_means') is not None]
        mm = np.array([R[w]['head']['qda_means'] for w in ok])
        sd = np.array([R[w]['head']['fit_std'] for w in ok])
        nn = np.array([R[w]['head']['labels_fit'] for w in ok], float)
        se = sd / np.sqrt(nn)[:, :, None]
        for s in range(8):
            for c in range(3):
                L = LH['qda_means'][s, c]
                x = mm[:, s, c]
                std = float(np.std(x, ddof=1)); rms = float(np.sqrt(np.mean((x - L) ** 2)))
                ese = float(np.sqrt(np.nanmean(se[:, s, c] ** 2)))
                rows.append([STATES[s], FEAT[c], f(L), f(std), f(rms), f(ese), f(std / ese, 2)])
        md.append(f'Window heads ({v}), {len(ok)} windows:\n\n')
        md.append(table(['state', 'feature', 'lane mean', 'std across windows', 'RMS vs lane',
                         'expected sampling (RMS SE)', 'ratio std/expected'], rows) + '\n')

    md.append('\n### M1.6 Spearman correlation with the window\'s page column (centre x) and row (centre y)\n\n')
    ok = [w for w in wids if (A[w].get('head') or {}).get('qda_means') is not None]
    X = np.array([cx[w] for w in ok]); Y = np.array([cy[w] for w in ok])
    mm = np.array([A[w]['head']['qda_means'] for w in ok])
    rows = []
    for s in range(8):
        for c in range(3):
            rx = spearmanr(mm[:, s, c], X); ry = spearmanr(mm[:, s, c], Y)
            rows.append([STATES[s], FEAT[c], f(rx.statistic, 3), f'{rx.pvalue:.2g}',
                         f(ry.statistic, 3), f'{ry.pvalue:.2g}'])
    md.append(f'Head (a) state means, {len(ok)} windows:\n\n')
    md.append(table(['state', 'feature', 'rho vs column', 'p', 'rho vs row', 'p'], rows))
    rows = []
    Xa = np.array([cx[w] for w in wids]); Ya = np.array([cy[w] for w in wids])
    for lab, E in (('(c)', ec), ('(a)', ea), ('(b)', eb)):
        arr = np.array([E[w] for w in wids])
        for i, p in enumerate(PL):
            m = np.isfinite(arr[:, i])
            rx = spearmanr(arr[m, i], Xa[m]); ry = spearmanr(arr[m, i], Ya[m])
            rows.append([lab, p, int(m.sum()), f(rx.statistic, 3), f'{rx.pvalue:.2g}',
                         f(ry.statistic, 3), f'{ry.pvalue:.2g}'])
    md.append('\nThe per-window error (the (c) row asked for; (a) and (b) beside it):\n\n')
    md.append(table(['error under', 'plane', 'windows', 'rho vs column', 'p', 'rho vs row', 'p'], rows))

    md.append('\n### M1.7 The cyan band (centre column in 640..895, tile columns 10 to 13) and outside\n\n')
    rows = []
    for name, sel in (('in band', [w for w in wids if band[w]]), ('outside', [w for w in wids if not band[w]])):
        for i, p in enumerate(PL):
            vals = []
            for E in (ea, eb, ec):
                vals.append(f(q(np.array([E[w][i] for w in sel]), 50)))
            da = np.array([ea[w][i] - ec[w][i] for w in sel]); da = da[np.isfinite(da)]
            db = np.array([eb[w][i] - ec[w][i] for w in sel]); db = db[np.isfinite(db)]
            pc, _ = pooled([C[w] for w in sel])
            rows.append([name, len(sel), p] + vals + [f(pc[i]), f(q(da, 50)), f'{int((da < 0).sum())}/{int((da > 0).sum())}',
                                                      f(q(db, 50)), f'{int((db < 0).sum())}/{int((db > 0).sum())}'])
    md.append(table(['windows', 'count', 'plane', 'median (a)', 'median (b)', 'median (c)', 'pooled (c)',
                     'median (a)-(c)', '(a) better / worse', 'median (b)-(c)', '(b) better / worse'], rows))
    rows = []
    for name, sel in (('in band', [w for w in wids if band[w]]), ('outside', [w for w in wids if not band[w]])):
        ok = [w for w in sel if (A[w].get('head') or {}).get('qda_means') is not None]
        mm = np.array([A[w]['head']['qda_means'] for w in ok])
        rows.append([name, len(ok)] + [f(float(np.median(mm[:, s, c])), 3) + '' for s in (1, 3, 5, 7) for c in range(3)])
    md.append('\nMedian head (a) state means, the cyan-bearing states:\n\n')
    md.append(table(['windows', 'heads'] + [f'{STATES[s]} {FEAT[c]}' for s in (1, 3, 5, 7) for c in range(3)], rows))

    md.append('\n### M1.8 The PAVA maps at fixed raw LLRs\n\n')
    rows = []
    for p in range(3):
        for i, x in enumerate(RAW):
            pa = np.array([(A[w].get('head') or {}).get('pava', np.full((3, 7), np.nan))[p, i] for w in wids])
            pb = np.array([(B[w].get('head') or {}).get('pava', np.full((3, 7), np.nan))[p, i] for w in wids])
            rows.append([PL[p], f'{x:+g}', f(LH['pava'][p, i], 3), f(q(pa, 50), 3), f(q(pa, 10), 3), f(q(pa, 90), 3),
                         f(q(pb, 50), 3), f(q(pb, 10), 3), f(q(pb, 90), 3)])
    md.append(table(['plane', 'raw LLR', 'lane (c)', '(a) median', '(a) p10', '(a) p90',
                     '(b) median', '(b) p10', '(b) p90'], rows))

    # ---------------------------------------------------------- M2
    m2meta, m2 = load('m2')
    m2 = sorted(m2, key=lambda r: r['spec']['n'])
    md.append('\n## M2: the growth curve, heads on the first n lane-1 windows in PoseCommitted order\n\n')
    md.append('Pilots only. Each head scored on all 354 windows: its fit windows through its own rows, '
              'the rest through one assembly_job batch of all of them. n = 354 is the lane head (c). '
              'n = 29 is fitted for the decode list; its curve row is kept.\n\n')
    rows = []
    ent = [(r['spec']['n'], r) for r in m2] + [(354, dict(head=LH, reason=lane['reason'], scores=C,
                                                        fit_cpu_s=lane['fit_cpu_s'], fit_wids=order,
                                                        decode=lane.get('decode')))]
    for n, r in ent:
        fs = set(order[:n])
        allp, na = pooled(list(r['scores'].values()))
        inp, ni = pooled([s for w, s in r['scores'].items() if w in fs])
        outp, no = pooled([s for w, s in r['scores'].items() if w not in fs])
        cin, _nc = pooled([C[w] for w in fs])
        h = r['head'] or {}
        rows.append([n, r['reason'], int(bool(h.get('context'))), h.get('curves_applied', ''),
                     f(h.get('heldout_loss', np.nan)), f(r['fit_cpu_s'], 2)]
                    + [f(x) for x in allp] + [f(x) for x in inp] + [f(x) for x in cin] + [f(x) for x in outp])
    md.append(table(['n', 'reason', 'context', 'curves', 'heldout_loss', 'fit cpu s',
                     'all C', 'all M', 'all Y', 'inside C', 'inside M', 'inside Y',
                     '(c) on inside C', '(c) on inside M', '(c) on inside Y',
                     'outside C', 'outside M', 'outside Y'], rows))
    md.append('\n"(c) on inside": the lane head\'s error on the same fit windows, for comparison.\n')
    rows = []
    for n, r in ent:
        d = r.get('decode')
        if not d:
            continue
        c = d['counts']
        rows.append([n] + [f"{c.get((s, 'certified'), 0)} / {c.get((s, 'attempted_failed'), 0)} / "
                           f"{c.get((s, 'below_attempt_floor'), 0)}" for s in PL] + [d['rows'], f(d['cpu_s'], 1)])
    md.append('\nThe block decode (tile rows 0-4, all 36 columns, 180 tiles a stream; the receiver\'s '
              'tile cut and scan attempt over the rows of the windows reaching into rows 0-4): '
              'certified / attempted_failed / below_attempt_floor per stream.\n\n')
    md.append(table(['n', 'C', 'M', 'Y', 'evidence rows', 'decode cpu s'], rows))

    # ---------------------------------------------------------- M3
    m3meta, m3 = load('m3')
    md.append('\n## M3: the certificates as labels, the lane head on all 354 windows\n\n')
    md.append('Certificates: run A\'s, selected by `minted` (the number of PoseCommitted events before '
              'the TileOutcome that minted it). The error over emitted cells changes its cell set as '
              'fully certified tiles stop emitting; the common set is the cells outside the tiles '
              'that all of run A\'s certificates fully certify (the same cells in every variant).\n\n')
    order3 = {'ii_lt453': 1, 'iii_lt798': 2, 'iv_all': 3}
    ent3 = [('i_none', lane)] + sorted(((r['spec']['name'], r) for r in m3), key=lambda t: order3[t[0]])
    rows = []
    for name, r in ent3:
        allp, na = pooled(list(r['scores'].values()))
        comp, nc = pooled(list(r['scores'].values()), 'err_com', 'n_com')
        h = r['head']
        rows.append([name, r['n_certs'], r['full_tiles_cover'], h.get('n_certified_known'),
                     int(bool(h.get('context'))), h.get('curves_applied'), f(h.get('heldout_loss', np.nan)),
                     f(r['fit_cpu_s'], 1), na] + [f(x) for x in allp] + [nc] + [f(x) for x in comp])
    md.append(table(['variant', 'certificates', 'fully certified tiles in cover', 'certified known cells (both halves)',
                     'context', 'curves', 'heldout_loss', 'fit cpu s', 'emitted cells', 'C', 'M', 'Y',
                     'common cells', 'C', 'M', 'Y'], rows))
    rows = []
    for name, r in ent3:
        h = r['head']
        rows.append([name, 'fit'] + [str(int(x)) for x in h['labels_fit']])
        rows.append([name, 'held-out'] + [str(int(x)) for x in h['labels_heldout']])
    md.append('\nClass labels the fit saw, per state:\n\n' + table(['variant', 'side'] + list(STATES), rows))
    rows = []
    for name, r in ent3:
        d = r.get('decode')
        if not d:
            continue
        c = d['counts']
        rows.append([name] + [f"{c.get((s, 'certified'), 0)} / {c.get((s, 'attempted_failed'), 0)} / "
                              f"{c.get((s, 'below_attempt_floor'), 0)} / {c.get((s, 'new'), 0)} / {c.get((s, 'given'), 0)}"
                              for s in PL] + [d['rows']])
    md.append('\nThe block decode: certified / attempted_failed / below_attempt_floor / certified and not '
              'among the certificates given / tile-streams of the block among the certificates given. '
              'A tile all of whose three streams are given emits no evidence and is not attempted.\n\n')
    md.append(table(['variant', 'C', 'M', 'Y', 'evidence rows'], rows))
    base = lane['decode']['raw']
    rows = []
    for name, r in ent3[1:]:
        given = {(k[1], k[2], k[3]) for k in _certs_of(name)}
        d = r['decode']['raw']
        cells = []
        for s in PL:
            keys = [k for k in base if k[2] == s and k not in given]
            nv = sum(1 for k in keys if d.get(k, ('absent',))[0] == 'certified')
            n0 = sum(1 for k in keys if base[k][0] == 'certified')
            cells.append(f'{len(keys)}: {nv} / {n0}')
        rows.append([name] + cells)
    md.append('\nOn the block\'s tile-streams NOT among the certificates given to the variant: '
              'count of such tile-streams: certified under the variant / certified under (i) '
              'without certificates.\n\n')
    md.append(table(['variant', 'C', 'M', 'Y'], rows))

    log = SCRATCH / 'check_labels.log'
    if log.exists():
        md.append('\nThe labels M3 feeds the fit, checked against the truth (`check_labels.py`, every '
                  'certificate of run A projected by `build_window_rows` over every lane-1 window; its '
                  'printed output):\n\n```\n' + log.read_text().strip() + '\n```\n')

    md.append('\n## Stage cost\n\n')
    rows = []
    for meta in (lmeta, m1meta, m2meta, m3meta):
        rows.append([meta['stage'], meta['procs'], f(meta['wall_s'], 1), f(meta['job_cpu_s'], 1)])
    md.append(table(['stage', 'worker processes', 'wall s', 'sum of job cpu s'], rows))
    (HERE / 'tables.md').write_text(''.join(md))
    print('wrote', HERE / 'tables.md', HERE / 'per_window.csv')


if __name__ == '__main__':
    main()
