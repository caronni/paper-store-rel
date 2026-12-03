"""tables.md from the job pickles of run_labels.py and the record pickles
of measure/e049_colour_head_window (M3: window/lane.pkl, window/m3.pkl;
M4: window2/m4.pkl), which are reused, not re-run.  Pure numpy and
scipy; no receiver import.

usage: <env>/bin/python -P tables_labels.py [out.md]"""
from __future__ import annotations

import collections
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

SP: Path = Path('<tmp>')
SC: Path = SP / 'labels'
HERE: Path = Path(__file__).resolve().parent
TX: int = 36
TY: int = 52
STATES: tuple[str, ...] = ('W', 'C', 'M', 'CM', 'Y', 'CY', 'MY', 'CMY')
BINS: tuple[str, ...] = ('0-1', '1-2', '2-4', '4-8', '8+')
BAND: tuple[int, int] = (640, 896)
RUN_CMD: str = ('cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 '
                'VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M $PY -P $M/run_labels.py run 6')
TAB_CMD: str = 'cd $SC && $PY -P $M/tables_labels.py'


# ------------------------------------------------------------------ load
def load() -> dict:
    D: dict = {}
    D['specs'] = pickle.load(open(SC / 'specs.pkl', 'rb'))
    D['jobs'] = {p.stem[4:]: pickle.load(open(p, 'rb')) for p in sorted(SC.glob('job_*.pkl'))}
    D['ex'] = pickle.load(open(SP / 'window' / 'lane1.pkl', 'rb'))
    lane = pickle.load(open(SP / 'window' / 'lane.pkl', 'rb'))[1]
    m3 = {r['spec']['name']: r for r in pickle.load(open(SP / 'window' / 'm3.pkl', 'rb'))[1:]}
    m3['i_none'] = lane
    m4 = {r['spec']['name']: r for r in pickle.load(open(SP / 'window2' / 'm4.pkl', 'rb'))[1:]}
    D['m3'] = m3; D['m4'] = m4
    tiles: dict = collections.defaultdict(set)
    for (pg, ty, tx, s), d in D['ex']['certs'].items():
        tiles[(ty, tx)].add(s)
    D['full570'] = {ty * TX + tx for (ty, tx), ss in tiles.items() if len(ss) == 3}
    assert len(D['full570']) == 570
    D['wids'] = sorted(D['ex']['placements'])
    return D


def certs_before(D: dict, limit: int) -> set:
    return {k for k, d in D['ex']['certs'].items() if d['minted'] is not None and d['minted'][1] < limit}


def full_of(keys: set) -> set:
    t: dict = collections.defaultdict(set)
    for (_pg, ty, tx, s) in keys:
        t[(ty, tx)].add(s)
    return {ty * TX + tx for (ty, tx), ss in t.items() if len(ss) == 3}


# ---------------------------------------------------------------- scores
def err_on(r: dict, exclude: set, include_only: set | None = None,
           wids: list | None = None) -> tuple[int, np.ndarray, np.ndarray]:
    """(cells, errors (3,), sum|LLR| (3,)) over the job's emitted payload
    cells in tiles not in `exclude` (and in `include_only` if given)."""
    n = 0; e = np.zeros(3, np.int64); m = np.zeros(3)
    for w, a in r['agg'].items():
        if a is None or (wids is not None and w not in wids):
            continue
        ok = ~np.isin(a['codes'], list(exclude)) if exclude else np.ones(a['codes'].size, bool)
        if include_only is not None:
            ok &= np.isin(a['codes'], list(include_only))
        n += int(a['n'][ok].sum()); e += a['err'][ok].sum(0); m += a['mag'][ok].sum(0)
    return n, e, m


def bins_on(r: dict, exclude: set) -> tuple[np.ndarray, np.ndarray]:
    nb = np.zeros((3, 5), np.int64); eb = np.zeros((3, 5), np.int64)
    for a in r['agg'].values():
        if a is None:
            continue
        ok = ~np.isin(a['codes'], list(exclude))
        nb += a['nb'][ok].sum(0); eb += a['eb'][ok].sum(0)
    return nb, eb


def rec_common(r: dict) -> tuple[int, np.ndarray]:
    n = sum(s['n_com'] for s in r['scores'].values() if s is not None)
    e = sum(s['err_com'] for s in r['scores'].values() if s is not None)
    return n, e


def f3(x: np.ndarray) -> str:
    return ' / '.join(f'{v:.4f}' for v in x)


def fd(x: np.ndarray) -> str:
    return ' / '.join(f'{v:+.4f}' for v in x)


def block_new(raw: dict, given: set) -> dict:
    """Per stream: (certified, of) on block tile-streams not among the labels given."""
    out = {}
    for s in 'CMY':
        keys = [k for k in raw if k[2] == s and k[0] < 5 and (k[0], k[1], s) not in given]
        out[s] = (sum(1 for k in keys if raw[k][0] == 'certified'), keys)
    return out


def block_str(raw: dict, base_raw: dict, given: set) -> str:
    parts = []
    for s in 'CMY':
        keys = [(ty, tx, s) for ty in range(5) for tx in range(TX) if (ty, tx, s) not in given]
        a = sum(1 for k in keys if k in raw and raw[k][0] == 'certified')
        b = sum(1 for k in keys if k in base_raw and base_raw[k][0] == 'certified')
        parts.append(f'{s} {a} vs {b} of {len(keys)}')
    return ', '.join(parts)


def given_hook(codes: list[int]) -> set:
    return {(c // TX, c % TX, s) for c in codes for s in 'CMY'}


def given_real(keys: set) -> set:
    return {(ty, tx, s) for (_p, ty, tx, s) in keys}


# ---------------------------------------------------------------- tables
def t_checks(D: dict, L: list[str]) -> None:
    J = D['jobs']; m3 = D['m3']; m4 = D['m4']
    L.append('## 0. The hook against the real certificates\n')
    L.append('Made by `cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache PYTHONPATH=$T:$M $PY -P '
             '$M/check_hook.py` (no fit) and by the run (`' + RUN_CMD + '`), read by `' + TAB_CMD + '`.\n')
    L.append('Projection, tile by tile: the hooked `certified_projection` (truth bits on every fully certified tile) '
             'against the receiver\'s own on run A\'s certificates (`check_hook.log`):\n')
    L.append('```')
    L.extend(l for l in open(SC / 'check_hook.log').read().splitlines() if l.startswith(('before', 'gt', 'lane')))
    L.append('```\n')
    L.append('Fits: the hook with the 121 tiles run A had fully certified before 798 placements, at the pose, against M3 (iii) '
             '(the real 1,591 certificates); `bx_pose` adds the real certificates back through the hook\'s pass-through for '
             'every other tile (the partly certified tiles, which label no cell but enter the context bins per plane); '
             '`a_pose` / `a_field` are the pilots-only re-runs against M3 (i) / M4 (i).\n')
    L.append('| job | against | fit-side labels per state W C M CM Y CY MY CMY | equal | certified known | common cells | '
             'common error C / M / Y | record | per-window errors equal (354) | block raw equal |')
    L.append('|---|---|---|---|---|---|---|---|---|---|')
    pairs = [('b_pose', m3['iii_lt798']), ('bx_pose', m3['iii_lt798']), ('a_pose', m3['i_none']),
             ('a_field', m4['i_none'])]
    names = {id(m3['iii_lt798']): 'M3 (iii)', id(m3['i_none']): 'M3 (i)', id(m4['i_none']): 'M4 (i)'}
    for jn, rec in pairs:
        if jn not in J or 'error' in J[jn]:
            L.append(f'| {jn} | missing | | | | | | | | |'); continue
        r = J[jn]
        lf = r['head']['labels_fit']; lr = rec['head']['labels_fit']
        n, e, _m = err_on(r, D['full570'])
        nr, er = rec_common(rec)
        same_w = all(
            (rec['scores'][w] is None and r['agg'][w] is None) or
            (rec['scores'][w] is not None and r['agg'][w] is not None and
             np.array_equal(err_on(dict(agg={w: r['agg'][w]}), D['full570'])[1], rec['scores'][w]['err_com']))
            for w in D['wids'])
        braw = r.get('decode', {}).get('raw'); rraw = rec.get('decode', {}).get('raw')
        beq = None if braw is None or rraw is None else (
            {k: v[0] for k, v in braw.items()} == {k: v[0] for k, v in rraw.items()})
        L.append(f'| {jn} | {names[id(rec)]} | {" ".join(map(str, lf.tolist()))} | {np.array_equal(lf, lr)} | '
                 f'{r["head"]["n_certified_known"]} vs {rec["head"]["n_certified_known"]} | {n} vs {nr} | '
                 f'{f3(e / n)} | {f3(er / nr)} | {same_w} | {beq} |')
    mm = {jn: J[jn]['kinds'].get('labels_vs_truth_mismatch') for jn in J if 'kinds' in J[jn]}
    bad = {k: v for k, v in mm.items() if v and any(v.values())}
    L.append(f'\nEvery job\'s known labels against the truth (word, dust, certified cells; `kind_stats`): '
             f'{"all equal" if not bad else bad} over {len(mm)} fits.\n')


def s1_rows(D: dict) -> list[dict]:
    """Every S1 variant as a dict of the table's fields."""
    J = D['jobs']; m3 = D['m3']; m4 = D['m4']; sp = D['specs']
    rows: list[dict] = []
    base = {False: J['a_pose'], True: J['a_field']}
    rec_name = {453: 'ii_lt453', 798: 'iii_lt798', 10 ** 9: 'iv_all'}

    def from_job(tag: str, var: str, jn: str, field: bool, given: set, exclude: set) -> dict:
        r = J[jn]; h = r['head']
        n, e, m = err_on(r, exclude)
        nb_, eb_, _ = err_on(base[field], exclude)
        return dict(var=var, tag=tag, read='field' if field else 'pose', job=jn,
                    tiles=len(r['suppressed']), cert=h['n_certified_known'], lf=h['labels_fit'],
                    legs=(h['heldout_loss'], h['word_heldout_loss'], h['dust_heldout_loss']),
                    arm='corrected' if r['head_corrected'] else 'base', n=n, err=e / n, mag=m / n,
                    base=eb_ / nb_, block=block_str(r['decode']['raw'], base[field]['decode']['raw'], given)
                    if 'decode' in r else '')

    def from_rec(tag: str, var: str, rec: dict, field: bool, limit: int | None) -> dict:
        h = rec['head']
        n, e = rec_common(rec)
        nb_, eb_ = rec_common(D['m4']['i_none'] if field else D['m3']['i_none'])
        given = given_real(certs_before(D, limit)) if limit else set()
        braw = rec['decode']['raw']; base_raw = (D['m4']['i_none'] if field else D['m3']['i_none'])['decode']['raw']
        return dict(var=var, tag=tag, read='field' if field else 'pose', job='record',
                    tiles=rec['full_tiles_cover'], cert=h['n_certified_known'], lf=h['labels_fit'],
                    legs=(h['heldout_loss'], h['word_heldout_loss'], h['dust_heldout_loss']),
                    arm='corrected' if h['corrected'] else 'base', n=n, err=e / n, mag=None, base=eb_ / nb_,
                    block=block_str(braw, base_raw, given) if limit else '')

    for field in (False, True):
        R = m4 if field else m3
        rows.append(from_rec('(a)', 'pilots only (M4 (i) / M3 (i))', R['i_none'], field, None))
        rows.append(from_rec('(b)', 'real certificates before 798 (M3 / M4 (iii))', R['iii_lt798'], field, 798))
        c121 = sp['c121']
        rows.append(from_job("(b')", 'hook: the 121 tiles, truth bits', 'b_field' if field else 'b_pose', field,
                             given_hook(c121), D['full570'] | set(c121)))
        for s in (1, 2, 3):
            codes = sp['draws'][f'c{s}']
            jn = f'c{s}_{"field" if field else "pose"}'
            if jn in J:
                rows.append(from_job('(c)', f'uniform draw, seed {s}', jn, field, given_hook(codes),
                                     D['full570'] | set(codes)))
        for s in (1, 2, 3):
            codes = sp['draws'][f'd{s}']
            jn = f'd{s}_{"field" if field else "pose"}'
            if jn in J:
                rows.append(from_job('(d)', f'uniform outside the 570, seed {s}', jn, field, given_hook(codes),
                                     D['full570'] | set(codes)))
        jn = f'e_{"field" if field else "pose"}'
        if jn in J:
            rows.append(from_job('(e)', f'the 121 tiles, payload 1 in {sp["stride_e"]:.3f}', jn, field,
                                 given_hook(c121), D['full570'] | set(c121)))
        for lim in (453, 600, 798, 1000, 10 ** 9):
            if lim in rec_name:
                rows.append(from_rec('(f)', f'real, before {lim if lim < 10 ** 9 else "all"}', R[rec_name[lim]],
                                     field, lim))
            else:
                jn = f'f{lim}_{"field" if field else "pose"}'
                if jn in J:
                    rows.append(from_job('(f)', f'real, before {lim}', jn, field,
                                         given_real(certs_before(D, lim)), D['full570']))
    return rows


def t_s1(D: dict, L: list[str]) -> None:
    rows = s1_rows(D)
    L.append('## S1. Selection against kind against mass\n')
    L.append('Made by `' + RUN_CMD + '` and `' + TAB_CMD + '`; rows marked `record` are M3 / M4 of '
             'measure/e049_colour_head_window, read from its pickles, not re-run. The lane head on all 354 lane-1 '
             'windows; labels = the pilots plus the variant\'s certified cells; "cells scored" = the emitted payload '
             'cells outside the 570 tiles all of run A\'s certificates fully certify AND outside the variant\'s own '
             'label tiles (for (b), (e), (f) these are the 8,066,695 common cells; for (c), (d) the common cells less '
             'the drawn tiles), pooled over window rows; "(a) same cells" = the pilots-only head of the same read on '
             'those cells. Block: tile rows 0-4, all 36 columns, `tiles.STAGE_SCAN`; certified on the block\'s '
             'tile-streams NOT among the labels given, "variant vs pilots-only head of the same read of N".\n')
    L.append('| | variant | read | arm | label tiles | certified labels | fit-side labels W C M CM Y CY MY CMY | '
             'held-out total / word / dust | cells scored | error C / M / Y | (a) same cells C / M / Y | '
             'difference C / M / Y | block, not given: certified |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for r in rows:
        L.append(f'| {r["tag"]} | {r["var"]} | {r["read"]} | {r["arm"]} | {r["tiles"]} | {r["cert"]} | '
                 f'{" ".join(map(str, r["lf"].tolist()))} | {" / ".join(f"{x:.4f}" for x in r["legs"])} | '
                 f'{r["n"]} | {f3(r["err"])} | {f3(r["base"])} | {fd(r["err"] - r["base"])} | {r["block"]} |')
    L.append('')
    L.append('(c) and (d), mean over the three draws and the spread (min .. max) of the difference against (a) on the '
             'same cells:\n')
    L.append('| | read | difference C (mean, min .. max) | M | Y | held-out total mean | word | dust |')
    L.append('|---|---|---|---|---|---|---|---|')
    for tag in ('(c)', '(d)'):
        for read in ('pose', 'field'):
            rr = [r for r in rows if r['tag'] == tag and r['read'] == read]
            if not rr:
                continue
            d = np.array([r['err'] - r['base'] for r in rr]); lg = np.array([r['legs'] for r in rr])
            cells = ' | '.join(f'{d[:, p].mean():+.4f} ({d[:, p].min():+.4f} .. {d[:, p].max():+.4f})'
                               for p in range(3))
            L.append(f'| {tag} n={len(rr)} | {read} | {cells} | {lg[:, 0].mean():.4f} | {lg[:, 1].mean():.4f} | '
                     f'{lg[:, 2].mean():.4f} |')
    L.append('')
    L.append('(f) the selectivity curve: harm (difference against the pilots-only head, common cells) against the share '
             'of the page\'s 1,872 tiles fully certified:\n')
    L.append('| certificates before | fully certified tiles | share of the page | certified labels | pose: difference C / M / Y | '
             'field: difference C / M / Y |')
    L.append('|---|---|---|---|---|---|')
    fr = [r for r in rows if r['tag'] == '(f)']
    for var in dict.fromkeys(r['var'] for r in fr):
        p = next(r for r in fr if r['var'] == var and r['read'] == 'pose')
        f = next(r for r in fr if r['var'] == var and r['read'] == 'field')
        L.append(f'| {var[13:]} | {p["tiles"]} | {p["tiles"] / 1872:.3f} | {p["cert"]} | {fd(p["err"] - p["base"])} | '
                 f'{fd(f["err"] - f["base"])} |')
    L.append('')
    D['s1'] = rows


def t_s2(D: dict, L: list[str]) -> None:
    J = D['jobs']; sp = D['specs']
    names = [('(a)', 'a_field'), ('(b\')', 'b_field'), ('(c) seed 1', 'c1_field')]
    L.append('## S2. Inside the head, with the field\n')
    L.append('Made by `' + RUN_CMD + '` (`kind_stats` in each fit job) and `' + TAB_CMD + '`. (b\') is the hook\'s 121 '
             'tiles (the real tiles before 798, truth bits); (c) is draw 1 of S1 (c). Features are the head\'s three '
             '(R, G, B through the aperture over the region\'s divisor) of the arm the gate adopted.\n')
    L.append('### S2.1 Per-state feature mean and std on the fit side, by kind\n')
    L.append('word = BCH word sites, dust = dust cells, cert = certified payload cells (the label tiles), remainder = '
             'the emitted payload cells outside the 570 tiles, by their TRUE state (the cells the head must read; '
             'not a fit population; under (a)\'s read). Counts on the fit half (remainder: all).\n')
    L.append('| state | kind | variant | count | mean R / G / B | std R / G / B |')
    L.append('|---|---|---|---|---|---|')
    for s, st in enumerate(STATES):
        for kind, var, jn in (('word', '(a)', 'a_field'), ('dust', '(a)', 'a_field'), ('cert', '(b\')', 'b_field'),
                              ('cert', '(c) seed 1', 'c1_field'), ('remainder', '(a)', 'a_field')):
            k = J[jn]['kinds'][f'feat_{kind}']
            if k['count'][s] == 0:
                continue
            L.append(f'| {st} | {kind} | {var} | {k["count"][s]} | {" / ".join(f"{x:.4f}" for x in k["mean"][s])} | '
                     f'{" / ".join(f"{x:.4f}" for x in k["std"][s])} |')
    L.append('')
    # word/dust identical across variants?
    same = all(np.allclose(J['a_field']['kinds'][f'feat_{k}']['mean'], J[j]['kinds'][f'feat_{k}']['mean'], equal_nan=True)
               for k in ('word', 'dust') for j in ('b_field', 'c1_field'))
    L.append(f'The word and dust rows of (b\') and (c) equal (a)\'s to 1e-8: {same} (same cells, same arm, same split).\n')
    L.append('### S2.2 Distance of each label kind from the remainder, per state\n')
    L.append('Per state and feature, (mean of the kind - mean of the remainder) / std of the remainder, and the '
             'kind\'s std over the remainder\'s; pilots = word for W and CM, dust for the six others.\n')
    L.append('| state | pilots: offset R / G / B | pilots: std ratio | cert (b\'): offset | cert (b\'): std ratio | '
             'cert (c): offset | cert (c): std ratio |')
    L.append('|---|---|---|---|---|---|---|')
    rem = J['a_field']['kinds']['feat_remainder']
    for s, st in enumerate(STATES):
        cells = []
        for kind, jn in (('word' if st in ('W', 'CM') else 'dust', 'a_field'), ('cert', 'b_field'), ('cert', 'c1_field')):
            k = J[jn]['kinds'][f'feat_{kind}']
            off = (k['mean'][s] - rem['mean'][s]) / rem['std'][s]
            rat = k['std'][s] / rem['std'][s]
            cells += [' / '.join(f'{x:+.3f}' for x in off), ' / '.join(f'{x:.3f}' for x in rat)]
        L.append(f'| {st} | ' + ' | '.join(cells) + ' |')
    L.append('')
    L.append('### S2.3 The QDA state means against the remainder\'s, per state\n')
    L.append('(head mean - remainder mean) / remainder std, R / G / B, the model the head reads with:\n')
    L.append('| state | (a) | (b\') | (c) seed 1 |')
    L.append('|---|---|---|---|')
    for s, st in enumerate(STATES):
        cells = []
        for jn in ('a_field', 'b_field', 'c1_field'):
            q = J[jn]['head']['qda_means']
            q = q if q.shape[0] == 8 else q.T
            cells.append(' / '.join(f'{x:+.3f}' for x in (q[s] - rem['mean'][s]) / rem['std'][s]))
        L.append(f'| {st} | ' + ' | '.join(cells) + ' |')
    L.append('')
    L.append('### S2.4 The PAVA calibration population and maps\n')
    L.append('Population (both halves; word sites stay out by design), per state W C M CM Y CY MY CMY:\n')
    L.append('| variant | dust | certified | total |')
    L.append('|---|---|---|---|')
    for var, jn in names:
        k = J[jn]['kinds']
        L.append(f'| {var} | {" ".join(map(str, k["calib_dust"].tolist()))} | {" ".join(map(str, k["calib_cert"].tolist()))} '
                 f'| {int(k["calib_dust"].sum() + k["calib_cert"].sum())} |')
    L.append('')
    L.append('The maps: calibrated LLR at raw LLR -8 .. 8, per plane:\n')
    L.append('| variant | plane | ' + ' | '.join(f'{int(x)}' for x in np.arange(-8, 9)) + ' |')
    L.append('|---|---|' + '---|' * 17)
    for var, jn in names:
        pv = J[jn]['kinds']['pava']
        for p, pl in enumerate('CMY'):
            L.append(f'| {var} | {pl} | ' + ' | '.join(f'{x:.2f}' for x in pv[p]) + ' |')
    L.append('')
    # reliability
    excl = D['full570'] | set(sp['draws']['c1'])
    L.append('### S2.5 Reliability on the common cells (less draw 1\'s tiles), per plane\n')
    L.append(f'Error rate and share of cells by |LLR| bin; cells = emitted payload cells outside the 570 tiles and '
             f'outside (c) draw 1\'s {len(sp["draws"]["c1"])} tiles, the same cells for the three heads.\n')
    L.append('| plane | head | cells | error | mean abs LLR | ' + ' | '.join(f'share {b}' for b in BINS) + ' | '
             + ' | '.join(f'error {b}' for b in BINS) + ' |')
    L.append('|---|---|---|---|---|' + '---|' * 10)
    rel = {}
    for var, jn in names:
        nb, eb = bins_on(J[jn], excl)
        n, e, m = err_on(J[jn], excl)
        rel[var] = (n, e / n, m / n, nb, eb)
    for p, pl in enumerate('CMY'):
        for var, _jn in names:
            n, er, mg, nb, eb = rel[var]
            L.append(f'| {pl} | {var} | {n} | {er[p]:.4f} | {mg[p]:.3f} | '
                     + ' | '.join(f'{x:.3f}' for x in nb[p] / nb[p].sum()) + ' | '
                     + ' | '.join(f'{x:.4f}' if nb[p][i] else '-' for i, x in enumerate(eb[p] / np.maximum(nb[p], 1)))
                     + ' |')
    L.append('')
    # cross-check from the float16 per-cell files
    chk = []
    for var, jn in names:
        f = SC / f'llr_{jn}.npz'
        if not f.exists():
            chk.append(f'{var}: missing'); continue
        z = np.load(f)
        c = z['cells_yx'].astype(np.int64); v = z['llr'].astype(np.float32)
        code = (c[:, 0] // 64) * TX + c[:, 1] // 64
        keep = ~np.isin(code, list(set(sp['draws']['c1'])))
        chk.append(f'{var}: {int(keep.sum())} cells, mean abs LLR '
                   + ' / '.join(f'{x:.3f}' for x in np.abs(v[keep]).mean(0)))
    L.append('From the float16 per-cell files (`llr_<job>.npz` in the scratch dir; error needs the truth and is '
             'taken from the exact per-tile counts above): ' + '; '.join(chk) + '.\n')
    D['rel'] = rel
    L.append('### S2.6 The context matrix as each head recorded it (`head_stats`), every fit job\n')
    L.append('| job | read | context adopted | curves applied | curves total | verdict | held-out total / word / dust |')
    L.append('|---|---|---|---|---|---|---|')
    for jn, r in sorted(J.items()):
        if r['spec']['kind'] != 'fit' or 'error' in r:
            continue
        h = r['head']
        L.append(f'| {jn} | {"field" if r["spec"]["field"] else "pose"} | {h.get("context")} | {h.get("curves_applied")} | '
                 f'{h.get("ctx_curves_total")} | {h.get("ctx_reason")} | {h["heldout_loss"]:.4f} / '
                 f'{h["word_heldout_loss"]:.4f} / {h["dust_heldout_loss"]:.4f} |')
    L.append('')


def thinned_share(p: dict) -> float:
    st = p['print_steps']
    if not st:
        return 0.0
    lc = np.asarray(p['local_cells_yx'], np.int64)
    ys = np.asarray(st[0][0], np.int64)[np.asarray(st[0][2]) > 0]
    xs = np.asarray(st[1][0], np.int64)[np.asarray(st[1][2]) > 0]
    return float(np.mean(np.isin(lc[:, 0], ys) | np.isin(lc[:, 1], xs)))


def t_s3(D: dict, L: list[str]) -> None:
    J = D['jobs']; sp = D['specs']
    a = J['a_field']; b = J['b_field']
    excl = D['full570'] | set(sp['c121'])
    c121 = np.array([divmod(c, TX) for c in sp['c121']], np.float64) + 0.5
    rows = []
    for w in D['wids']:
        if a['agg'][w] is None or b['agg'][w] is None:
            continue
        na, ea, _ = err_on(dict(agg={w: a['agg'][w]}), excl)
        nb_, eb_, _ = err_on(dict(agg={w: b['agg'][w]}), excl)
        if na == 0:
            continue
        assert na == nb_, (w, na, nb_)
        y0, x0, y1, x1 = w[3]
        cy, cx = (y0 + y1) / 2 / 64, (x0 + x1) / 2 / 64
        dist = float(np.min(np.hypot(c121[:, 0] - cy, c121[:, 1] - cx)))
        rows.append(dict(w=w, n=na, d=(eb_ - ea) / na, ea=ea / na, dist=dist,
                         thin=thinned_share(D['ex']['placements'][w]),
                         band=BAND[0] <= (x0 + x1) / 2 < BAND[1], row=cy, col=cx))
    d = np.array([r['d'] for r in rows])
    L.append('## S3. Where the harm lands: (b\') against (a), with the field, per window\n')
    L.append('Made by `' + TAB_CMD + '` from jobs `a_field` and `b_field`. Per window: (b\') error - (a) error on the '
             'window\'s emitted payload cells outside the 570 tiles (the same cells under both heads), '
             f'{len(rows)} windows with such cells. Distance: window centre to the nearest centre of the 121 tiles, '
             'in tiles. Thinned share: the share of the window\'s placed cells (`local_cells_yx`) on a local row or '
             'column the placement\'s `print_steps` marks as dropped (sign +1), run A\'s CaptureSteps terms as each '
             'placement carries them (export lane1.pkl). Cyan band: centre in cell columns 640..895 (tile columns '
             '10-13). Row, column: the window centre, in tiles.\n')
    L.append(f'Per-window difference, median C / M / Y: {fd(np.median(d, 0))}; windows worse under (b\'): '
             f'{" / ".join(str(int(x)) for x in (d > 0).sum(0))}; better: {" / ".join(str(int(x)) for x in (d < 0).sum(0))}.\n')
    L.append('| covariate | Spearman rho with the difference C / M / Y | p C / M / Y | range of the covariate |')
    L.append('|---|---|---|---|')
    for key, lab in (('dist', '(i) distance to the nearest of the 121 tiles'), ('thin', '(ii) thinned share'),
                     ('band', '(iii) in the cyan band'), ('row', '(iv) page row'), ('col', '(iv) page column'),
                     ('ea', '(a)\'s own error on the window (per plane)')):
        cov = np.array([r[key] for r in rows], np.float64) if key != 'ea' else None
        rho, pv = [], []
        for p in range(3):
            x = cov if cov is not None else np.array([r['ea'][p] for r in rows])
            res = spearmanr(x, d[:, p]); rho.append(res.correlation); pv.append(res.pvalue)
        rng = '' if key == 'ea' else f'{np.min(cov):.3f} .. {np.max(cov):.3f}'
        L.append(f'| {lab} | {" / ".join(f"{x:+.3f}" for x in rho)} | {" / ".join(f"{x:.1e}" for x in pv)} | {rng} |')
    L.append('')
    L.append('Pooled difference by group (cells summed over the group\'s windows):\n')
    L.append('| group | windows | cells | (a) error C / M / Y | difference C / M / Y |')
    L.append('|---|---|---|---|---|')
    groups = [('distance 0 to 1 tile', lambda r: r['dist'] < 1), ('distance 1 to 2', lambda r: 1 <= r['dist'] < 2),
              ('distance 2 to 4', lambda r: 2 <= r['dist'] < 4), ('distance 4 and more', lambda r: r['dist'] >= 4),
              ('cyan band', lambda r: r['band']), ('outside the band', lambda r: not r['band']),
              ('thinned share above the median', None), ('thinned share at or below the median', None)]
    med = np.median([r['thin'] for r in rows])
    for lab, f in groups:
        if f is None:
            f = (lambda r: r['thin'] > med) if 'above' in lab else (lambda r: r['thin'] <= med)
        g = [r for r in rows if f(r)]
        if not g:
            continue
        n = sum(r['n'] for r in g)
        ea = sum(r['ea'] * r['n'] for r in g) / n
        dd = sum(r['d'] * r['n'] for r in g) / n
        L.append(f'| {lab} | {len(g)} | {n} | {f3(ea)} | {fd(dd)} |')
    L.append('')


def t_s4(D: dict, L: list[str]) -> None:
    J = D['jobs']
    L.append('## S4. The field\'s selection route\n')
    L.append('Made by `' + RUN_CMD + '` (jobs `dec_a_pose_*`, `dec_a_field_*`: `read_lane.decode_tiles` per tile row '
             'over the rows of the windows reaching it, all 52 x 36 tiles x 3 streams, `tiles.STAGE_SCAN`, on the '
             'evidence of the pilots-only head at the pose (`a_pose`, = M3 (i)) and through the fields (`a_field`, = '
             'M4 (i)); then `h_pose` and `g_field`, the hook with each decode\'s fully certified tiles as truth '
             'labels) and `' + TAB_CMD + '`.\n')
    sets = {}
    for src, lab in (('a_pose', 'S_pose'), ('a_field', 'S_field')):
        raw = {}
        for k, r in J.items():
            if k.startswith(f'dec_{src}_') and 'raw' in r:
                raw.update(r['raw'])
        cert: dict = collections.defaultdict(set)
        for (ty, tx, s), v in raw.items():
            if v[0] == 'certified':
                cert[(ty, tx)].add(s)
        full = {ty * TX + tx for (ty, tx), ss in cert.items() if len(ss) == 3}
        anyc = {ty * TX + tx for (ty, tx) in cert}
        sets[lab] = dict(raw=raw, cert=cert, full=full, anyc=anyc)
    L.append('| set | attempted tile-streams | certified C / M / Y | fully certified tiles | tiles with any stream | '
             'fully certified in the cyan band (cols 10-13) | fully certified among run A\'s 570 |')
    L.append('|---|---|---|---|---|---|---|')
    for lab, s in sets.items():
        per = [sum(1 for ss in s['cert'].values() if p in ss) for p in 'CMY']
        band = sum(1 for c in s['full'] if 10 <= c % TX <= 13)
        L.append(f'| {lab} | {len(s["raw"])} | {" / ".join(map(str, per))} | {len(s["full"])} | {len(s["anyc"])} | '
                 f'{band} | {len(s["full"] & D["full570"])} |')
    L.append(f'| run A\'s record | | | 570 | | {sum(1 for c in D["full570"] if 10 <= c % TX <= 13)} | 570 |')
    L.append('')
    L.append('Spatial spread of the fully certified tiles, count per tile column 0..35 and per tile row 0..51:\n')
    L.append('```')
    for lab, full in (('S_pose', sets['S_pose']['full']), ('S_field', sets['S_field']['full']), ('run A 570', D['full570'])):
        col = np.bincount([c % TX for c in full], minlength=TX)
        row = np.bincount([c // TX for c in full], minlength=TY)
        L.append(f'{lab:10s} cols: ' + ' '.join(f'{x:2d}' for x in col))
        L.append(f'{"":10s} rows: ' + ' '.join(f'{x:2d}' for x in row))
    L.append('```\n')
    L.append('Columns empty of fully certified tiles: '
             + '; '.join(f'{lab} {sorted(set(range(TX)) - {c % TX for c in full})}'
                         for lab, full in (('S_pose', sets['S_pose']['full']), ('S_field', sets['S_field']['full']),
                                           ('run A 570', D['full570']))) + '.\n')
    L.append('(g) and (h): the refit with the decode\'s fully certified tiles as labels (truth bits), against the '
             'pilots-only head of the same read, on the same cells: the remainder outside the set\'s fully certified '
             'tiles, and the cells outside every tile with any certified stream in the set:\n')
    L.append('| | labels | read | arm | label tiles | certified labels | held-out total / word / dust | cells | error C / M / Y | '
             '(a) same cells | difference C / M / Y |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|')
    for tag, jn, lab, src in (('(h)', 'h_pose', 'S_pose', 'a_pose'), ('(g)', 'g_field', 'S_field', 'a_field')):
        if jn not in J or 'error' in J[jn]:
            L.append(f'| {tag} | {lab} | missing | | | | | | | | |'); continue
        r = J[jn]; h = r['head']; s = sets[lab]
        for excl, where in ((s['full'], 'outside the fully certified tiles'), (s['anyc'], 'outside any certified tile')):
            n, e, _ = err_on(r, excl)
            nb_, eb_, _ = err_on(J[src], excl)
            L.append(f'| {tag} | {lab}, {where} | {"field" if r["spec"]["field"] else "pose"} | '
                     f'{"corrected" if r["head_corrected"] else "base"} | {len(r["suppressed"])} | {h["n_certified_known"]} | '
                     f'{h["heldout_loss"]:.4f} / {h["word_heldout_loss"]:.4f} / {h["dust_heldout_loss"]:.4f} | {n} | '
                     f'{f3(e / n)} | {f3(eb_ / nb_)} | {fd(e / n - eb_ / nb_)} |')
    L.append('')
    D['s4'] = sets


K_CMD: str = ('cd $SC && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 '
              'VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M $PY -P $M/run_labels.py runk 6')


def t_k(D: dict, L: list[str]) -> None:
    """The three controls (the coordinator, 2026-11-22): K1 context off, K2
    bins provisional everywhere, K3 known bits kept but payload labels
    withheld; each variant against its matching pilots-only control."""
    J = D['jobs']; sp = D['specs']
    if not any(k.startswith('k1_') for k in J):
        return
    c121 = set(sp['c121']); c1 = set(sp['draws']['c1'])
    excl = {'a': set(), 'b': c121, 'c1': c1}
    vname = {'a': 'pilots only', 'b': "(b') the 121 real tiles", 'c1': '(c) draw 1'}
    rows = [('default (S1)', 'field', '', 'a_field'), ('K1 context off', 'field', 'k1_', 'k1_a_field'),
            ('K2 bins provisional everywhere', 'field', 'k2_', 'k2_a_field'),
            ('K3 known bits kept, payload labels withheld', 'field', 'k3_', 'a_field'),
            ('default (S1)', 'pose', '', 'a_pose'), ('K1 context off', 'pose', 'k1_', 'k1_a_pose')]
    L.append('## K. The three controls: which piece carries the harm (with the field; K1 also at the pose)\n')
    L.append('Made by `' + K_CMD + '` and `' + TAB_CMD + '`. The lane head on all 354 lane-1 windows. K1: '
             '`StackConfig(context=ContextConfig(variant=CONTEXT_VARIANT_OFF))`. K2: `color_region_ctx.region_context_bins` '
             'handed every row with its known mask all False (pilots included), context on; region_job emits with '
             'the same bins, so the fit and the read are both provisional. K3: `color_region.build_window_rows` keeps '
             'the certified cells\' known bits and mask (their neighbours\' bins are exact) but resets `states` to -1 '
             'on payload cells, so they enter neither the class model, the held-out half nor the calibration '
             'population; its control is the pilots-only head itself (K3 does not change it). Cells scored: the '
             'emitted payload cells outside the 570 tiles and outside the variant\'s own label tiles; the control on '
             'the same cells. Mean abs LLR on the same cells, variant / control.\n')
    L.append('| control | read | labels | job | control job | label tiles | certified labels | context (curves) | '
             'held-out total / word / dust | cells | error C / M / Y | control error C / M / Y | difference C / M / Y | '
             'mean abs LLR C / M / Y: variant / control |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    harm: dict = {}
    for lab, read, pre, ctl in rows:
        for v in ('a', 'b', 'c1'):
            jn = f'{pre}{v}_{read}'
            if lab.startswith('K3') and v == 'a':
                continue
            if jn not in J or ctl not in J or 'error' in J[jn]:
                continue
            r = J[jn]; h = r['head']
            n, e, m = err_on(r, D['full570'] | excl[v])
            nc, ec, mc = err_on(J[ctl], D['full570'] | excl[v])
            assert n == nc, (jn, n, nc)
            d = e / n - ec / nc
            harm[(lab, read, v)] = d
            L.append(f'| {lab} | {read} | {vname[v]} | {jn} | {ctl} | {len(r["suppressed"])} | {h["n_certified_known"]} | '
                     f'{h.get("context")} ({h.get("curves_applied")}) | {h["heldout_loss"]:.4f} / '
                     f'{h["word_heldout_loss"]:.4f} / {h["dust_heldout_loss"]:.4f} | {n} | {f3(e / n)} | {f3(ec / nc)} | '
                     f'{fd(d)} | {" / ".join(f"{x:.3f}" for x in m / n)} ; {" / ".join(f"{x:.3f}" for x in mc / nc)} |')
    L.append('')
    L.append('The harm (difference against the matching pilots-only control), side by side:\n')
    L.append("| control | read | (b') C / M / Y | (c) draw 1 C / M / Y |")
    L.append('|---|---|---|---|')
    for lab, read, _pre, _ctl in rows:
        b = harm.get((lab, read, 'b')); c = harm.get((lab, read, 'c1'))
        L.append(f'| {lab} | {read} | {fd(b) if b is not None else ""} | {fd(c) if c is not None else ""} |')
    L.append('')
    L.append('The pilots-only controls against each other (the same labels; what the control alone does to the read), '
             'on the 8,066,695 common cells:\n')
    L.append('| pilots-only head | read | error C / M / Y | against the default pilots-only head |')
    L.append('|---|---|---|---|')
    for jn, base in (('a_field', 'a_field'), ('k1_a_field', 'a_field'), ('k2_a_field', 'a_field'),
                     ('a_pose', 'a_pose'), ('k1_a_pose', 'a_pose')):
        if jn not in J:
            continue
        n, e, _ = err_on(J[jn], D['full570']); nb_, eb_, _ = err_on(J[base], D['full570'])
        L.append(f'| {jn} | {"field" if J[jn]["spec"]["field"] else "pose"} | {f3(e / n)} | {fd(e / n - eb_ / nb_)} |')
    L.append('')


def t_cost(D: dict, L: list[str]) -> None:
    J = D['jobs']
    L.append('## Cost per job\n')
    L.append('| job | kind | cpu s | wall s | fit cpu s (region_job) |')
    L.append('|---|---|---|---|---|')
    for k, r in sorted(J.items()):
        L.append(f'| {k} | {r["spec"]["kind"]} | {r["cpu_s"]:.1f} | {r["wall_s"]:.1f} | '
                 f'{r.get("fit_cpu_s", float("nan")):.1f} |')
    L.append(f'| total | | {sum(r["cpu_s"] for r in J.values()):.1f} | | |')
    L.append('')


def main() -> None:
    D = load()
    L: list[str] = ['# e049_colour_head_labels: tables (2026-11-22)\n',
                    'With T = tree 1ad387ee (`<repo>/'
                    'scratch/e049-placement/trees/src-1ad387ee`), M = this folder, SC = the session scratchpad\'s '
                    '`labels/`, PY = the repo env\'s python. Error = the share of payload cells whose sign of LLR '
                    'disagrees with the printed bit (page006_gt.npy), pooled over window rows. Every number from '
                    'the job pickles (scratch) or the record pickles of measure/e049_colour_head_window.\n']
    t_checks(D, L)
    t_s1(D, L)
    t_s2(D, L)
    t_s3(D, L)
    t_s4(D, L)
    t_k(D, L)
    t_cost(D, L)
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'tables.md'
    out.write_text('\n'.join(L) + '\n')
    print('wrote', out, len(L), 'lines')


if __name__ == '__main__':
    main()
