"""tables_fix.md from the K4 job pickles of run_fix.py (<scratch>/fix/), the
recorded jobs of run_labels.py (<scratch>/labels/: a_*, b_*, c1_*, f600_*,
k2_*, dec_a_field_*), read, not re-run, and the record pickles of
measure/e049_colour_head_window (M3 / M4 (iv), the check of the f_all
re-run).  Reuses tables_labels.py's loader and scores.  Pure numpy; no
receiver import.

usage: <env>/bin/python -P tables_fix.py [out.md]"""
from __future__ import annotations

import collections
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables_labels as TL  # noqa: E402

FIX: Path = TL.SP / 'fix'
HERE: Path = Path(__file__).resolve().parent
TX: int = TL.TX
RUN_CMD: str = ('cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache OMP_NUM_THREADS=1 '
                'VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$T:$M:$W $PY -P $M/run_fix.py runk4 6')
TAB_CMD: str = 'cd $FX && env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$FX/pycache $PY -P $M/tables_fix.py'
#: The variants: tag, name, labels' job stem, read-independent label set kind.
VARIANTS: tuple[tuple[str, str, str], ...] = (
    ('(a)', 'pilots only', 'a'), ("(b')", "run A's 121 tiles before 798, truth bits", 'b'),
    ('(c)', 'uniform draw, seed 1', 'c1'), ('(f51)', 'real certificates before 600 (51 tiles)', 'f600'),
    ('(f)', 'all real certificates (570 tiles)', 'fall'))


def load() -> dict:
    D = TL.load()
    D['fix'] = {p.stem[4:]: pickle.load(open(p, 'rb')) for p in sorted(FIX.glob('job_*.pkl'))}
    return D


def default_job(D: dict, v: str, read: str) -> dict | None:
    """The default fit of variant v: the recorded labels job, or the f_all re-run."""
    if v == 'fall':
        return D['fix'].get(f'f_all_{read}')
    return D['jobs'].get(f'{v}_{read}')


def label_sets(D: dict, v: str) -> tuple[set, set]:
    """(tiles excluded from the scored cells besides the 570, block tile-streams given)."""
    sp = D['specs']
    if v == 'a':
        return set(), set()
    if v == 'b':
        return set(sp['c121']), TL.given_hook(sp['c121'])
    if v == 'c1':
        return set(sp['draws']['c1']), TL.given_hook(sp['draws']['c1'])
    lim = 600 if v == 'f600' else 10 ** 9
    return set(), TL.given_real(TL.certs_before(D, lim))


def block_cert(raw: dict, given: set) -> tuple[list[int], int]:
    """Certified per stream on the block's tile-streams not given, and how many those are."""
    out = []
    n = 0
    for s in 'CMY':
        keys = [(ty, tx, s) for ty in range(5) for tx in range(TX) if (ty, tx, s) not in given]
        n = len(keys)
        out.append(sum(1 for k in keys if k in raw and raw[k][0] == 'certified'))
    return out, n


def legs(r: dict) -> str:
    h = r['head']
    return f'{h["heldout_loss"]:.4f} / {h["word_heldout_loss"]:.4f} / {h["dust_heldout_loss"]:.4f}'


def same_agg(r1: dict, r2: dict, wids: list) -> tuple[bool, float, int]:
    """Per window: codes, cells, errors and the |LLR| bin counts equal; the
    largest |difference| of the per-tile sums of |LLR|; windows compared."""
    ok = True; mx = 0.0; n = 0
    for w in wids:
        a, b = r1['agg'][w], r2['agg'][w]
        if a is None or b is None:
            ok &= a is None and b is None
            continue
        n += 1
        ok &= all(np.array_equal(a[k], b[k]) for k in ('codes', 'n', 'err', 'nb', 'eb'))
        if np.array_equal(a['codes'], b['codes']):
            mx = max(mx, float(np.max(np.abs(a['mag'] - b['mag']))) if a['mag'].size else 0.0)
    return bool(ok), mx, n


# ---------------------------------------------------------------- tables
def t_checks(D: dict, L: list[str]) -> None:
    J = D['jobs']; F = D['fix']
    L.append('## F0. The wrapper\'s checks\n')
    L.append('Made by `' + RUN_CMD + '` and `' + TAB_CMD + '`. Three pilots-only fits with the field, no block decode, '
             'against the recorded jobs of `run_labels.py` (labels/, read): the wrapper installed and off; the wrapper '
             'on with the fit and the read both exact (the default, through the capture and the `dataclasses.replace` '
             'path); the wrapper on with both provisional (= K2). Per window: the per-tile cells, errors and |LLR| bin '
             'counts of every emitted payload cell (`agg_row`), compared exactly; the per-tile sums of |LLR| by their '
             'largest difference.\n')
    L.append('| check job | against | windows compared | per-window counts equal | max abs diff of the |LLR| sums | '
             'held-out legs equal | context (curves) | wrapper log: bins calls in the fit, bins replaced, changed of total |')
    L.append('|---|---|---|---|---|---|---|---|')
    for cj, ref in (('chk_off_a_field', 'a_field'), ('chk_ee_a_field', 'a_field'), ('chk_pp_a_field', 'k2_a_field')):
        if cj not in F or 'error' in F[cj] or ref not in J:
            L.append(f'| {cj} | {ref} | missing | | | | | |'); continue
        ok, mx, n = same_agg(F[cj], J[ref], D['wids'])
        leq = legs(F[cj]) == legs(J[ref])
        k4 = F[cj]['k4']
        kl = '; '.join(f'{k["bins_calls"]}, {k["had_bins"]}, {k.get("bins_changed", "-")} of {k.get("bins_total", "-")}'
                       for k in k4) if k4 else 'off'
        h = F[cj]['head']
        L.append(f'| {cj} | {ref} | {n} | {ok} | {mx:.3g} | {leq} | {h.get("context")} ({h.get("curves_applied")}) | {kl} |')
    L.append('')
    L.append('The K4 fits\' wrapper log (one entry a fit: the bins function called once in the fit; the emitted '
             'bins replaced when the context head stood; how many of the (cell, plane) bins of every row the exact '
             'read changes against the provisional fit bins):\n')
    L.append('| job | bins calls in the fit | context bins present | bins changed of total | share |')
    L.append('|---|---|---|---|---|')
    for jn, r in sorted(F.items()):
        if not jn.startswith('k4_') or 'error' in r:
            continue
        for k in r['k4']:
            ch = k.get('bins_changed'); tot = k.get('bins_total')
            L.append(f'| {jn} | {k["bins_calls"]} | {k["had_bins"]} | {ch} of {tot} | '
                     f'{"" if not tot else f"{ch / tot:.4f}"} |')
    L.append('')
    L.append('The default fit with all of run A\'s certificates (`f_all_<read>`, re-run in this instrument because the '
             'record keeps neither the per-tile scores nor the evidence rows the whole-page decode needs) against the '
             'record (M4 (iv) with the field, M3 (iv) at the pose):\n')
    L.append('| job | against | fit-side labels equal | certified known | common cells | common error C / M / Y | record | '
             'per-window errors equal (354) | block raw equal |')
    L.append('|---|---|---|---|---|---|---|---|---|')
    for jn, rec, rn in (('f_all_field', D['m4']['iv_all'], 'M4 (iv)'), ('f_all_pose', D['m3']['iv_all'], 'M3 (iv)')):
        if jn not in F or 'error' in F[jn]:
            L.append(f'| {jn} | {rn} | missing | | | | | | |'); continue
        r = F[jn]
        n, e, _m = TL.err_on(r, D['full570'])
        nr, er = TL.rec_common(rec)
        same_w = all(
            (rec['scores'][w] is None and r['agg'][w] is None) or
            (rec['scores'][w] is not None and r['agg'][w] is not None and
             np.array_equal(TL.err_on(dict(agg={w: r['agg'][w]}), D['full570'])[1], rec['scores'][w]['err_com']))
            for w in D['wids'])
        braw = r.get('decode', {}).get('raw'); rraw = rec.get('decode', {}).get('raw')
        beq = None if braw is None or rraw is None else (
            {k: v[0] for k, v in braw.items()} == {k: v[0] for k, v in rraw.items()})
        L.append(f'| {jn} | {rn} | {np.array_equal(r["head"]["labels_fit"], rec["head"]["labels_fit"])} | '
                 f'{r["head"]["n_certified_known"]} vs {rec["head"]["n_certified_known"]} | {n} vs {nr} | '
                 f'{TL.f3(e / n)} | {TL.f3(er / nr)} | {same_w} | {beq} |')
    L.append('')


def score(D: dict, r: dict, excl: set) -> tuple[int, np.ndarray, np.ndarray]:
    n, e, m = TL.err_on(r, D['full570'] | excl)
    return n, e / n, m / n


def window_worse(D: dict, r: dict, ctl: dict, excl: set) -> tuple[np.ndarray, int]:
    """Windows where r errs more than its control on the same cells, per plane; windows with cells."""
    worse = np.zeros(3, np.int64); n_w = 0
    for w in D['wids']:
        if r['agg'][w] is None or ctl['agg'][w] is None:
            continue
        n1, e1, _ = TL.err_on(dict(agg={w: r['agg'][w]}), D['full570'] | excl)
        n2, e2, _ = TL.err_on(dict(agg={w: ctl['agg'][w]}), D['full570'] | excl)
        if n1 == 0:
            continue
        assert n1 == n2, (w, n1, n2)
        n_w += 1
        worse += (e1 > e2).astype(np.int64)
    return worse, n_w


def t_f1(D: dict, L: list[str]) -> None:
    F = D['fix']
    L.append('## F1. K4 against the default fit, per variant and read\n')
    L.append('Made by `' + RUN_CMD + '` (the `k4_*` jobs, `f_all_*`) and `' + TAB_CMD + '`; the default rows are the '
             'recorded jobs of run_labels.py (`a_*`, `b_*`, `c1_*`, `f600_*` in labels/, read, not re-run) and the '
             '`f_all_*` re-run (F0). The lane head on all 354 lane-1 windows. K4: the context curves (and their gate) '
             'fitted on bins with every neighbour provisional, the rows emitted with today\'s bins (exact bits where a '
             'neighbour is known). Cells scored: the emitted payload cells outside the 570 tiles all of run A\'s '
             'certificates fully certify and outside the variant\'s own label tiles (the 8,066,695 common cells; for '
             '(c) the common cells less draw 1\'s tiles); both heads on the same cells. Block: tile rows 0-4, all 36 '
             'columns, `tiles.STAGE_SCAN`, certified on the block\'s tile-streams NOT among the labels given (for '
             '(f51) and (f) every tile-stream of the real certificates handed in).\n')
    L.append('| | variant | read | label tiles | certified labels | context (curves) default / K4 | held-out total / word / '
             'dust: default; K4 | cells | default error C / M / Y | K4 error C / M / Y | K4 - default C / M / Y | mean abs '
             'LLR C / M / Y: default ; K4 | block, not given: certified C / M / Y, default ; K4 (of N) |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    rows: dict = {}
    for read in ('field', 'pose'):
        for tag, name, v in VARIANTS:
            dj = default_job(D, v, read); kj = F.get(f'k4_{v}_{read}')
            if kj is None or dj is None or 'error' in kj or 'error' in dj:
                L.append(f'| {tag} | {name} | {read} | missing | | | | | | | | | |'); continue
            excl, given = label_sets(D, v)
            n, ed, md = score(D, dj, excl)
            nk, ek, mk = score(D, kj, excl)
            assert n == nk, (v, read, n, nk)
            bd, nb = block_cert(dj['decode']['raw'], given) if 'decode' in dj else (None, 0)
            bk, _ = block_cert(kj['decode']['raw'], given) if 'decode' in kj else (None, 0)
            hd, hk = dj['head'], kj['head']
            rows[(v, read)] = dict(n=n, ed=ed, ek=ek, md=md, mk=mk, bd=bd, bk=bk, nb=nb)
            L.append(f'| {tag} | {name} | {read} | {len(kj["suppressed"])} | {hk["n_certified_known"]} | '
                     f'{hd.get("context")} ({hd.get("curves_applied")}) / {hk.get("context")} ({hk.get("curves_applied")}) | '
                     f'{legs(dj)}; {legs(kj)} | {n} | {TL.f3(ed)} | {TL.f3(ek)} | {TL.fd(ek - ed)} | '
                     f'{" / ".join(f"{x:.3f}" for x in md)} ; {" / ".join(f"{x:.3f}" for x in mk)} | '
                     f'{" / ".join(map(str, bd))} ; {" / ".join(map(str, bk))} (of {nb}) |')
    L.append('')
    D['f1'] = rows


def t_f2(D: dict, L: list[str]) -> None:
    J = D['jobs']; F = D['fix']
    L.append('## F2. The harm: each variant against its own pilots-only head\n')
    L.append('Made by `' + RUN_CMD + '` and `' + TAB_CMD + '`. Difference = the variant\'s error minus its pilots-only '
             'head\'s on the same cells (F1\'s); default against `a_<read>`, K4 against `k4_a_<read>` (the fix\'s own '
             'control), K2 against `k2_a_field` (labels/, with the field only). Windows worse = windows whose error on '
             'those cells exceeds the control\'s, per plane, of the windows with such cells. Block: certified on the '
             'tile-streams not given, variant ; its pilots-only head.\n')
    L.append('| | variant | read | default: difference C / M / Y | K4: difference C / M / Y | K2: difference C / M / Y | '
             'default: windows worse C / M / Y | K4: windows worse C / M / Y | block default: variant ; (a) | '
             'block K4: variant ; K4 (a) |')
    L.append('|---|---|---|---|---|---|---|---|---|---|')
    for read in ('field', 'pose'):
        ad = J[f'a_{read}']; ak = F.get(f'k4_a_{read}')
        for tag, name, v in VARIANTS:
            if v == 'a':
                continue
            dj = default_job(D, v, read); kj = F.get(f'k4_{v}_{read}')
            if kj is None or ak is None or dj is None or 'error' in kj or 'error' in dj:
                L.append(f'| {tag} | {name} | {read} | missing | | | | | | |'); continue
            excl, given = label_sets(D, v)
            _n, ed, _ = score(D, dj, excl); _n, ead, _ = score(D, ad, excl)
            _n, ek, _ = score(D, kj, excl); _n, eak, _ = score(D, ak, excl)
            k2 = ''
            if read == 'field' and f'k2_{v}_field' in J:
                _n, e2, _ = score(D, J[f'k2_{v}_field'], excl); _n, ea2, _ = score(D, J['k2_a_field'], excl)
                k2 = TL.fd(e2 - ea2)
            wd, nwd = window_worse(D, dj, ad, excl)
            wk, nwk = window_worse(D, kj, ak, excl)
            bd, nb = block_cert(dj['decode']['raw'], given)
            bad, _ = block_cert(ad['decode']['raw'], given)
            bk, _ = block_cert(kj['decode']['raw'], given)
            bak, _ = block_cert(ak['decode']['raw'], given)
            L.append(f'| {tag} | {name} | {read} | {TL.fd(ed - ead)} | {TL.fd(ek - eak)} | {k2} | '
                     f'{" / ".join(map(str, wd))} of {nwd} | {" / ".join(map(str, wk))} of {nwk} | '
                     f'{" / ".join(map(str, bd))} ; {" / ".join(map(str, bad))} | '
                     f'{" / ".join(map(str, bk))} ; {" / ".join(map(str, bak))} (of {nb}) |')
    L.append('')
    L.append('K4 beside K2 (the recorded `k2_*_field`, bins provisional in the fit and the read), with the field, on '
             'the same cells:\n')
    L.append('| | variant | K2 error C / M / Y | K4 error C / M / Y | K4 - K2 C / M / Y | mean abs LLR C / M / Y: K2 ; K4 |')
    L.append('|---|---|---|---|---|---|')
    for tag, name, v in VARIANTS:
        if f'k2_{v}_field' not in J or f'k4_{v}_field' not in F:
            continue
        excl, _given = label_sets(D, v)
        _n, e2, m2 = score(D, J[f'k2_{v}_field'], excl); _n, ek, mk = score(D, F[f'k4_{v}_field'], excl)
        L.append(f'| {tag} | {name} | {TL.f3(e2)} | {TL.f3(ek)} | {TL.fd(ek - e2)} | '
                 f'{" / ".join(f"{x:.3f}" for x in m2)} ; {" / ".join(f"{x:.3f}" for x in mk)} |')
    L.append('')
    L.append('The pilots-only heads against each other on the 8,066,695 common cells (what the switch alone does to a '
             'head whose labels are the pilots):\n')
    L.append('| head | read | error C / M / Y | against the default pilots-only head | mean abs LLR C / M / Y |')
    L.append('|---|---|---|---|---|')
    for jn, src, base in (('a_field', J, 'a_field'), ('k4_a_field', F, 'a_field'), ('k2_a_field', J, 'a_field'),
                          ('a_pose', J, 'a_pose'), ('k4_a_pose', F, 'a_pose')):
        if jn not in src:
            continue
        n, e, m = score(D, src[jn], set()); _n, eb, _ = score(D, J[base], set())
        L.append(f'| {jn} | {"field" if src[jn]["spec"]["field"] else "pose"} | {TL.f3(e)} | {TL.fd(e - eb)} | '
                 f'{" / ".join(f"{x:.3f}" for x in m)} |')
    L.append('')


def decode_raw(jobs: dict, src: str) -> dict:
    raw: dict = {}
    for k, r in jobs.items():
        if k.startswith(f'dec_{src}_') and 'raw' in r:
            raw.update(r['raw'])
    return raw


def t_f3(D: dict, L: list[str]) -> None:
    J = D['jobs']; F = D['fix']
    L.append('## F3. The whole-page decode, with the field\n')
    L.append('Made by `' + RUN_CMD + '` (jobs `dec_k4_a_field_*`, `dec_f_all_field_*`, `dec_k4_fall_field_*`) and `'
             + TAB_CMD + '`; the pilots-only default is S4\'s `dec_a_field_*` (labels/, read, not re-run). '
             '`read_lane.decode_tiles` per tile row over the evidence rows of the windows reaching it, all 52 x 36 '
             'tiles x 3 streams, `tiles.STAGE_SCAN`, on the evidence rows of each head (`rows_<job>.pkl`). The '
             'all-570 heads emit no cell of the 570 tiles (suppressed), so their attempts cover the rest of the page. '
             '"Not among the 570" = certified tile-streams outside the 570 tiles x 3 streams (1,710); "not among run '
             'A\'s certificates" = outside every tile-stream run A ever certified.\n')
    s570 = {(c // TX, c % TX, s) for c in D['full570'] for s in 'CMY'}
    sall = TL.given_real(TL.certs_before(D, 10 ** 9))
    heads = (('pilots only, default', J, 'a_field'), ('pilots only, K4', F, 'k4_a_field'),
             ('all 570, default', F, 'f_all_field'), ('all 570, K4', F, 'k4_fall_field'))
    L.append(f'run A\'s certificates: {len(sall)} tile-streams, of them {len(sall & s570)} in the 570 tiles.\n')
    L.append('| head | attempted tile-streams | certified C / M / Y | fully certified tiles | tiles with any stream | '
             'certified not among the 570: C / M / Y (total) | certified not among run A\'s certificates: C / M / Y '
             '(total) |')
    L.append('|---|---|---|---|---|---|---|')
    sets: dict = {}
    for lab, src, jn in heads:
        raw = decode_raw(src, jn)
        if not raw:
            L.append(f'| {lab} | missing | | | | | |'); continue
        cert = {k for k, v in raw.items() if v[0] == 'certified'}
        per = [sum(1 for k in cert if k[2] == s) for s in 'CMY']
        tiles: dict = collections.defaultdict(set)
        for (ty, tx, s) in cert:
            tiles[(ty, tx)].add(s)
        full = sum(1 for ss in tiles.values() if len(ss) == 3)
        out570 = cert - s570; outall = cert - sall
        p570 = [sum(1 for k in out570 if k[2] == s) for s in 'CMY']
        pall = [sum(1 for k in outall if k[2] == s) for s in 'CMY']
        sets[jn] = cert
        L.append(f'| {lab} | {len(raw)} | {" / ".join(map(str, per))} | {full} | {len(tiles)} | '
                 f'{" / ".join(map(str, p570))} ({len(out570)}) | {" / ".join(map(str, pall))} ({len(outall)}) |')
    L.append('')
    L.append('K4 against the default, tile-stream by tile-stream (certified under one head and not the other):\n')
    L.append('| pair | certified under both | K4 only C / M / Y | default only C / M / Y | net |')
    L.append('|---|---|---|---|---|')
    for lab, dj, kj, mask in (('pilots only', 'a_field', 'k4_a_field', None),
                              ('all 570, not among the 570', 'f_all_field', 'k4_fall_field', s570)):
        if dj not in sets or kj not in sets:
            continue
        a, b = sets[dj], sets[kj]
        if mask is not None:
            a = a - mask; b = b - mask
        ko = b - a; do = a - b
        L.append(f'| {lab} | {len(a & b)} | {" / ".join(str(sum(1 for k in ko if k[2] == s)) for s in "CMY")} | '
                 f'{" / ".join(str(sum(1 for k in do if k[2] == s)) for s in "CMY")} | {len(ko) - len(do):+d} |')
    L.append('')


def t_cost(D: dict, L: list[str]) -> None:
    F = D['fix']
    L.append('## Cost per job\n')
    L.append('| job | kind | cpu s | wall s | fit cpu s (region_job) | block decode cpu s |')
    L.append('|---|---|---|---|---|---|')
    for k, r in sorted(F.items()):
        L.append(f'| {k} | {r["spec"]["kind"]} | {r["cpu_s"]:.1f} | {r["wall_s"]:.1f} | '
                 f'{r.get("fit_cpu_s", float("nan")):.1f} | {r.get("decode", {}).get("cpu_s", float("nan")):.1f} |')
    L.append(f'| total | | {sum(r["cpu_s"] for r in F.values()):.1f} | | | |')
    L.append('')


def main() -> None:
    D = load()
    L: list[str] = ['# e049_colour_head_labels: K4, fit provisional and read exact (2026-11-22)\n',
                    'The owner\'s go of 2026-11-22 ("ok, measure out the fix"): the first design test the README\'s '
                    '§5 named. With T = tree 1ad387ee (`<repo>/scratch/e049-placement/trees/src-1ad387ee`), M = this folder, W = the worktree root, FX = '
                    'the session scratchpad\'s `fix/` (the recorded jobs in its sibling `labels/`), PY = the repo '
                    'env\'s python. Error = the share of payload cells whose sign of LLR disagrees with the printed bit '
                    '(page006_gt.npy), pooled over window rows. Every number from the job pickles (scratch) or the '
                    'record pickles of measure/e049_colour_head_window.\n']
    t_checks(D, L)
    t_f1(D, L)
    t_f2(D, L)
    t_f3(D, L)
    t_cost(D, L)
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'tables_fix.md'
    out.write_text('\n'.join(L) + '\n')
    print('wrote', out, len(L), 'lines')


if __name__ == '__main__':
    main()
