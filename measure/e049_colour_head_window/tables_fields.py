"""tables_fields.md (M4, the plane field) and tables_legs.md (M5, the
held-out legs) from the stage pickles: window/lane.pkl, m2.pkl, m3.pkl
(run.py) and window2/m4.pkl, fields_A.pkl (run_fields.py,
export_fields.py).  Scoring is run.py's score_row counts, aggregated as
tables.py does (tables.pooled).  The verdict is the receiver's own
`color_region_head.improves`, called on the legs (it reads only the three
attributes), so it needs tree 1ad387ee on PYTHONPATH.

usage:
  PYTHONPATH=<tree 1ad387ee>:<this folder> <env>/bin/python -P tables_fields.py"""
from __future__ import annotations

import pickle
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from holo.receiver.plugins.color_region_head import STACK_GATE_SLACK, improves

from tables import HERE, PL, SCRATCH, _certs_of, f, pooled, table

SCRATCH2: Path = Path('<tmp>/window2')
VAR: tuple[str, ...] = ('i_none', 'ii_lt453', 'iii_lt798', 'iv_all')
DOUBLING: tuple[int, ...] = (1, 2, 4, 8, 16, 32, 64, 128, 256, 354)
LEGS: tuple[str, str, str] = ('heldout_loss', 'word_heldout_loss', 'dust_heldout_loss')
ENV: str = ('env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=$SC/pycache OMP_NUM_THREADS=1 '
            'VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$S/scratch/e049-placement/'
            'trees/src-1ad387ee:$M $PY -P')
CMDS: str = ('```\n'
             f'cd $SC && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$S/scratch/e049-placement/trees/src-1ad387ee '
             '$PY -P $M/export_fields.py $SC/fields_A.pkl\n'
             f'cd $SC && {ENV} $M/run_fields.py m4 4\n'
             f'cd $SC && {ENV} $M/tables_fields.py\n'
             '```\n'
             'with S = the placement-sawtooth-ea6003 worktree, M = this folder, SC = the session scratchpad\'s '
             '`window2/`, PY = the repo env\'s python (RUN.md).\n')


def legs_of(d: dict | None) -> SimpleNamespace | None:
    if d is None:
        return None
    return SimpleNamespace(**{k: float(d[k]) for k in LEGS})


def verdict(cand: dict, sel: dict) -> tuple[str, str]:
    """improves(cand, sel) and which of its three conditions fail."""
    c, s = legs_of(cand), legs_of(sel)
    v = improves(c, s)
    fails = []
    if not c.heldout_loss + STACK_GATE_SLACK < s.heldout_loss:
        fails.append('total')
    if not c.word_heldout_loss <= s.word_heldout_loss + STACK_GATE_SLACK:
        fails.append('word')
    if not c.dust_heldout_loss <= s.dust_heldout_loss + STACK_GATE_SLACK:
        fails.append('dust')
    return ('adopt' if v else 'refuse'), (', '.join(fails) or '-')


def dec_cell(d: dict, s: str) -> str:
    c = d['counts']
    return (f"{c.get((s, 'certified'), 0)} / {c.get((s, 'attempted_failed'), 0)} / "
            f"{c.get((s, 'below_attempt_floor'), 0)} / {c.get((s, 'new'), 0)} / {c.get((s, 'given'), 0)}")


def main() -> None:
    lane = pickle.load(open(SCRATCH / 'lane.pkl', 'rb'))[1]
    m2 = {r['spec']['n']: r for r in pickle.load(open(SCRATCH / 'm2.pkl', 'rb'))[1:]}
    m2[354] = lane
    m3 = {r['spec']['name']: r for r in pickle.load(open(SCRATCH / 'm3.pkl', 'rb'))[1:]}
    m3['i_none'] = lane
    m4all = pickle.load(open(SCRATCH2 / 'm4.pkl', 'rb'))
    m4meta = m4all[0]
    m4 = {r['spec']['name']: r for r in m4all[1:]}
    fields = pickle.load(open(SCRATCH2 / 'fields_A.pkl', 'rb'))

    # ------------------------------------------------------------- M4
    md: list[str] = ['# e049_colour_head_window: M4, the plane field (2026-11-22)\n\n',
                     'The lane head on all 354 lane-1 windows, M3\'s four certificate variants, with run A\'s '
                     'standing plane fields fed to `region_job(..., plane_fields=...)`: '
                     '`build_region_inputs` samples the base arm (at the pose) and the corrected arm '
                     '(through the fields, `color_region.row_offsets` -> `field_offsets`), and '
                     '`select_registration_arm`\'s three-way gate (`improves`) picks. Made by:\n\n', CMDS]
    rows = []
    for (pg, p), d in sorted(fields.items()):
        dd = np.asarray(d['delta_dots_xy'], float)
        mag = np.hypot(dd[..., 0], dd[..., 1])
        rows.append([pg, PL[p], d['ordinal'], 'x'.join(str(x) for x in dd.shape[:2]), d['n_observations'],
                     d['n_captures'], f(np.median(mag), 3), f(np.quantile(mag, 0.9), 3), f(mag.max(), 3),
                     f(dd[..., 0].mean(), 3), f(dd[..., 1].mean(), 3)])
    md.append('\nThe fields (run A\'s facts.npz holds three PlaneField facts, one a plane, all at the ordinal '
              'shown, the final solve of run A\'s record: the M4 variants with certificates before 453 and 798 pair '
              'those labels with a field that did not stand then (run A\'s lane-1 refit at 798 placements came '
              'before its first field solve, COLOUR-HEAD-2026-11-21); `export_fields.py`). |delta| over the tile grid in printed dots, page axes:\n\n')
    md.append(table(['page', 'plane', 'ordinal', 'tiles', 'n_observations', 'n_captures', '|delta| median',
                     'p90', 'max', 'mean dx', 'mean dy'], rows))

    rows = []
    for v in VAR:
        r = m4[v]
        arms = r['arms']
        base = arms[0]['legs'] if arms else None
        corr = arms[1]['legs'] if len(arms) > 1 else None
        g = verdict(corr, base) if base and corr else ('-', '-')
        rows.append([v, len(arms), int(bool(r['corrected_built'])), 'corrected' if r['head'].get('corrected') else 'base',
                     r['field_revision']]
                    + [f(base[k]) if base else '-' for k in LEGS]
                    + [f(corr[k]) if corr else '-' for k in LEGS] + [f'{g[0]} (fails: {g[1]})'])
    md.append('\nThe gate, per variant: the two arms\' held-out legs (QDA 8-state NLL on the held-out '
              'half, nats a cell; total over every held-out known cell, word over the BCH word sites, '
              'dust over the dust cells), as the observer on `color_region_head.fit_detector` recorded '
              'them (base first, corrected second, the order `select_registration_arm` calls them), '
              'and `improves(corrected, base)` recomputed from them:\n\n')
    md.append(table(['variant', 'fit_detector calls', 'corrected arm built', 'head adopted', 'head field_revision',
                     'base total', 'base word', 'base dust', 'corrected total', 'corrected word',
                     'corrected dust', 'improves(corrected, base)'], rows))

    rows = []
    for v in VAR:
        for tag, r in (('M3 (no fields)', m3[v]), ('M4 (fields)', m4[v])):
            h = r['head']
            allp, na = pooled(list(r['scores'].values()))
            comp, nc = pooled(list(r['scores'].values()), 'err_com', 'n_com')
            rows.append([v, tag, 'corrected' if h.get('corrected') else 'base', r['n_certs'], r['full_tiles_cover'],
                         f(h['heldout_loss']), f(h['word_heldout_loss']), f(h['dust_heldout_loss']),
                         h.get('curves_applied'), f(r['fit_cpu_s'], 1), na] + [f(x) for x in allp]
                        + [nc] + [f(x) for x in comp])
    md.append('\nPer variant, M3 beside M4: the head\'s legs, the cell error over the emitted payload cells '
              'and over the common cells (outside the 570 tiles all of run A\'s certificates fully certify, '
              'the same cells as M3):\n\n')
    md.append(table(['variant', 'read', 'arm', 'certificates', 'fully certified tiles in cover', 'held-out total',
                     'word', 'dust', 'context curves', 'fit cpu s', 'emitted cells', 'C', 'M', 'Y',
                     'common cells', 'C', 'M', 'Y'], rows))

    rows = []
    for v in VAR:
        for tag, r in (('M3', m3[v]), ('M4', m4[v])):
            rows.append([v, tag] + [dec_cell(r['decode'], s) for s in PL] + [r['decode']['rows']])
    md.append('\nThe block decode (tile rows 0-4, all 36 columns, 180 tile-streams a stream): certified / '
              'attempted_failed / below_attempt_floor / certified and not among the certificates given / '
              'tile-streams of the block among the certificates given:\n\n')
    md.append(table(['variant', 'read', 'C', 'M', 'Y', 'evidence rows'], rows))

    base0 = lane['decode']['raw']
    rows = []
    for v in VAR:
        given = {(k[1], k[2], k[3]) for k in _certs_of(v)} if v != 'i_none' else set()
        d4 = m4[v]['decode']['raw']; d3 = m3[v]['decode']['raw']
        cells = []
        for s in PL:
            keys = [k for k in base0 if k[2] == s and k not in given]
            n4 = sum(1 for k in keys if d4.get(k, ('absent',))[0] == 'certified')
            n3 = sum(1 for k in keys if d3.get(k, ('absent',))[0] == 'certified')
            n0 = sum(1 for k in keys if base0[k][0] == 'certified')
            lost = sum(1 for k in keys if d3.get(k, ('absent',))[0] == 'certified'
                       and d4.get(k, ('absent',))[0] != 'certified')
            won = sum(1 for k in keys if d4.get(k, ('absent',))[0] == 'certified'
                      and d3.get(k, ('absent',))[0] != 'certified')
            cells.append(f'{len(keys)}: {n4} / {n3} / {n0} (+{won} -{lost})')
        rows.append([v] + cells)
    md.append('\nOn the block\'s tile-streams NOT among the certificates given to the variant: count of such '
              'tile-streams: certified under M4 (fields) / under M3 (same certificates, no fields) / under '
              'M3 (i) (no certificates, no fields); in brackets the tile-streams M4 certifies and M3 of the '
              'same variant does not, and the reverse:\n\n')
    md.append(table(['variant', 'C', 'M', 'Y'], rows))

    # the fields' own effect on (i): base arm under the same inputs = M3 (i)
    r4, r3 = m4['i_none'], lane
    same = all((r4['scores'][w] is None) == (r3['scores'][w] is None)
               and (r4['scores'][w] is None or (np.array_equal(r4['scores'][w]['err'], r3['scores'][w]['err'])
                                                and np.allclose(r4['scores'][w]['mag'], r3['scores'][w]['mag'])))
               for w in r3['scores'])
    base_eq = [v for v in VAR if m4[v]['arms'] and all(
        abs(m4[v]['arms'][0]['legs'][k] - m3[v]['head'][k]) < 1e-12 for k in LEGS)]
    md.append('\nThe fields\' own effect, (i): ' + (
        f"the gate adopted the corrected arm, so the base arm under the same inputs (the corrected arm forced "
        f"off) is M3 (i), `lane.pkl`, not re-run, and M4 (i) against M3 (i) in the rows above is the fields' "
        f"own effect (per-window scores of M4 (i) identical to M3 (i): {same})."
        if r4['head'].get('corrected') else
        f"the gate refused the corrected arm, so M4 (i) is the base arm, M3 (i) again; per-window error counts "
        f"and |LLR| sums identical to M3 (i): {same}."))
    md.append(f' The base arm\'s legs under M4 equal M3\'s head legs (to 1e-12) in the variants: '
              f'{", ".join(base_eq) or "none"}.\n')
    rows = []
    ws = [w for w in r3['scores'] if r3['scores'][w] is not None and r4['scores'][w] is not None]
    e3 = np.array([r3['scores'][w]['err'] / r3['scores'][w]['n'] for w in ws])
    e4 = np.array([r4['scores'][w]['err'] / r4['scores'][w]['n'] for w in ws])
    cx = np.array([(w[3][1] + w[3][3]) / 2 for w in ws])
    band = (cx >= 640) & (cx < 896)
    for nm, m in (('all', np.ones(len(ws), bool)), ('cyan band', band), ('outside the band', ~band)):
        n3 = sum(r3['scores'][w]['n'] for w, k in zip(ws, m) if k)
        p3 = sum(r3['scores'][w]['err'] for w, k in zip(ws, m) if k) / n3
        p4 = sum(r4['scores'][w]['err'] for w, k in zip(ws, m) if k) / n3
        d = e4[m] - e3[m]
        rows.append([nm, int(m.sum())] + [f'{f(p3[i])} -> {f(p4[i])}' for i in range(3)]
                    + [f'{int((d[:, i] < 0).sum())} / {int((d[:, i] > 0).sum())}' for i in range(3)]
                    + [f(float(np.median(d[:, i]))) for i in range(3)])
    md.append('\nThe fields\' effect on (i) per window (emitted payload cells of each window\'s row; the cyan '
              'band is the windows with their centre in tile columns 10-13): pooled error M3 (i) -> M4 (i), '
              'windows better / worse under M4, median per-window change:\n\n')
    md.append(table(['windows', 'count', 'C', 'M', 'Y', 'better / worse C', 'M', 'Y', 'median d C', 'M', 'Y'], rows))
    md.append(f"\nM4 stage: {m4meta['procs']} processes, wall {m4meta['wall_s']:.1f} s, "
              f"sum of job cpu {m4meta['job_cpu_s']:.1f} s.\n")
    (HERE / 'tables_fields.md').write_text(''.join(md))

    # ------------------------------------------------------------- M5
    md = ['# e049_colour_head_window: M5, the held-out legs (2026-11-22)\n\n',
          'Every head of M2 (the first n lane-1 windows in commit order, pilots only), M3 (the lane head with '
          'certificates, no fields) and M4 (the same with run A\'s plane fields): the held-out total, the word '
          'leg and the dust leg (`DetectorFit.heldout_loss`, `word_heldout_loss`, `dust_heldout_loss`: the '
          'QDA 8-state NLL, nats a cell, on the head\'s own held-out half; the total over every held-out known '
          'cell, certified ones included), read off the stage pickles (`read_lane.head_stats` kept them). '
          'Then the receiver\'s own three-way verdict, `color_region_head.improves(candidate, selected)`: '
          f'total strictly better by {STACK_GATE_SLACK:g}, word leg not worse, dust leg not worse. Made by:\n\n',
          CMDS,
          '\n**Caveat.** A head\'s legs are measured on its own held-out half. Two M2 heads\' legs are therefore '
          'on different pilot populations: the n-window head\'s held-out half is the held-out pilots of its n '
          'windows, a subset of the next head\'s (the windows are a prefix of the commit order and the split '
          'is by the parity of a cell\'s page coordinates, `deterministic_fit_split`; an overlap cell\'s '
          'owner window, and so its sampled features, can change when a lower-ordinal window joins), so an '
          'M2 verdict compares two numbers taken on different cells. M3\'s variants share the pilots (every '
          'variant fits the same 354 windows, so the same owner and the same parity side for every pilot '
          'cell; the split\'s per-state repair moves at most one cell a state) and differ only in the '
          'certified cells added to both halves, which enter the total and neither leg. M4\'s two arms '
          'share the selection exactly (one `build_region_inputs`), so the '
          'gate\'s verdict is on the same cells.\n\n']
    rows = []
    for n in sorted(m2):
        h = m2[n]['head']
        rows.append([f'M2 n = {n}', 'pilots', 'base', int(h['labels_heldout'].sum())]
                    + [f(h[k]) for k in LEGS])
    for v in VAR:
        h = m3[v]['head']
        rows.append([f'M3 {v}', m3[v]['n_certs'], 'base', int(h['labels_heldout'].sum())] + [f(h[k]) for k in LEGS])
    for v in VAR:
        r = m4[v]; h = r['head']
        for i, arm in enumerate(r['arms']):
            nm = ('base' if i == 0 else 'corrected')
            chosen = (nm == 'corrected') == bool(h.get('corrected'))
            rows.append([f'M4 {v}', r['n_certs'], nm + (' (adopted)' if chosen else ' (refused)'),
                         int(h['labels_heldout'].sum())] + [f(arm['legs'][k]) for k in LEGS])
    md.append(table(['head', 'certificates', 'arm', 'held-out known cells', 'held-out total', 'word leg',
                     'dust leg'], rows))

    rows = []
    for a, b in zip(DOUBLING[:-1], DOUBLING[1:]):
        ha, hb = m2[a]['head'], m2[b]['head']
        vd, fails = verdict(hb, ha)
        rows.append([f'{b} against {a}'] + [f(hb[k] - ha[k]) for k in LEGS] + [vd, fails])
    md.append('\nM2, each head of the doubling sequence against the previous one, '
              '`improves(head n, head n_prev)`; the deltas are n minus n_prev (negative is better):\n\n')
    md.append(table(['pair', 'd total', 'd word', 'd dust', 'verdict', 'conditions failing'], rows))

    rows = []
    for v in VAR[1:]:
        hb, ha = m3[v]['head'], m3['i_none']['head']
        vd, fails = verdict(hb, ha)
        rows.append([f'M3 {v} against i_none'] + [f(hb[k] - ha[k]) for k in LEGS] + [vd, fails])
    for v in VAR:
        r = m4[v]
        if len(r['arms']) > 1:
            hb, ha = r['arms'][1]['legs'], r['arms'][0]['legs']
            vd, fails = verdict(hb, ha)
            rows.append([f'M4 {v}: corrected against base (the gate itself)']
                        + [f(hb[k] - ha[k]) for k in LEGS] + [vd, fails])
    md.append('\nM3, each variant against (i), and M4\'s gate, the corrected arm against the base arm of the '
              'same variant:\n\n')
    md.append(table(['pair', 'd total', 'd word', 'd dust', 'verdict', 'conditions failing'], rows))
    (HERE / 'tables_legs.md').write_text(''.join(md))
    print('wrote', HERE / 'tables_fields.md', HERE / 'tables_legs.md')


if __name__ == '__main__':
    main()
