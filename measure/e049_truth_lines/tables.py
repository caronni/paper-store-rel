"""tables.py: the README's tables, every cell read from OUT/results.json (none typed here).

    PYTHONPATH=src:. env/bin/python -m measure.e049_truth_lines.run tables [--readme]

Writes OUT/tables.md; with --readme also replaces the part of README.md between the markers
BEGIN and END below.
"""
from __future__ import annotations

import argparse
import json
import pathlib

from measure.e049_truth_lines import inputs

BEGIN: str = '<!-- tables: begin (written by tables.py from results.json) -->'
END: str = '<!-- tables: end -->'
README: pathlib.Path = pathlib.Path(__file__).with_name('README.md')


def f(v: object, n: int = 3) -> str:
    if v is None:
        return '-'
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    if isinstance(v, float):
        return f'{v:.{n}f}'
    return str(v)


def pct(v: object) -> str:
    return '-' if v is None else f'{100 * float(v):.1f} %'


def table(head: list[str], rows: list[list[object]]) -> str:
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    out += ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]
    return '\n'.join(out)


def build(R: dict) -> str:
    C = R['check']; V = R['variants']; names = list(V)
    parts: list[str] = []
    parts.append('### T0. The inputs and the runs\n')
    parts.append(table(['input', 'path', 'bytes', 'sha256'],
                       [[k, f'`{d["path"]}`', d['bytes'], f'`{d["sha256"]}`'] for k, d in C['inputs'].items()]))
    parts.append(f'\nPython {C["python"]}, numpy {C["numpy"]}, {C["machine"]}. Per variant (v1 detect: the tile '
                 'pass and both axes; v2 detect: from the same tiles cache, one process):\n')
    parts.append(table(['variant', 'planes', 'where', 'tile_planes with truth (C, M, Y)', 'lock_tile', 'workers',
                        'v1 detect s', 'v2 detect s'],
                       [[n, V[n]['variant']['spec']['planes'], V[n]['variant']['spec']['where'],
                         f'{V[n]["variant"]["tile_planes_with_truth"]} ({", ".join(str(V[n]["variant"]["per_plane"][p]) for p in "CMY")})',
                         V[n]['variant'].get('lock_tile', 'known'), V[n]['variant']['workers'],
                         V[n]['variant']['v1_detect_s'], V[n]['variant'].get('v2_detect_s', '-')] for n in names]))
    parts.append('')
    eq = C['equivalence']
    parts.append('### T1. The certificates against the ground truth\n\n'
                 f'Every certificate of the snapshot ({eq["tile_planes_checked"]} tile-planes), its printed cells from '
                 f'`{eq["function"]}` (certificates read with `{eq["reader"]}`), against the ground truth at '
                 f'{eq["layout"]}. Controls: the same cells against the other two planes of the tile, and against the '
                 'tile turned 180 degrees (the fewest differing cells over all certificates).\n')
    parts.append(table(['plane', 'tile-planes', 'identical', 'cells', 'cells differing',
                        'control: fewest differing, other plane', 'control: fewest differing, turned'],
                       [[p, d['tile_planes'], d['tile_planes_identical'], d['cells'], d['cells_differing'],
                         eq['control_fewest_cells_differing_against_another_plane'][p],
                         eq['control_fewest_cells_differing_against_the_tile_turned_180'][p]]
                        for p, d in eq['per_plane'].items()]))
    cov = C['coverage']
    parts.append('\nCertified tile-planes per tile column 10, 11, 12 (of ' f'{cov["tile_rows"]} tiles a column): '
                 + '; '.join(f'column {c}: ' + ', '.join(f'{p} {n}' for p, n in d.items())
                             for c, d in cov['per_tile_column'].items())
                 + f'. Tiles with no certified plane: {cov["tiles_with_no_certified_plane"]} of '
                 f'{cov["tile_rows"] * cov["tile_cols"]}; by number of certified planes: '
                 + ', '.join(f'{k}: {v}' for k, v in cov['tiles_by_certified_plane_count'].items()) + '.\n')
    H = C['harness']
    parts.append('### T2. The harness: v1.lock_tile and lock_tile_known on the same tiles\n\n'
                 f'Full truth: every returned array identical on all {len(H["tiles"])} tiles: '
                 f'{f(H["full_truth_identical_all"])}. Yellow alone (V3y\'s truth), v1.lock_tile as it stands '
                 f'against lock_tile_known (TILE_SCORE_MIN {H["tile_score_min"]}, STRIP_NCC_MIN {H["strip_ncc_min"]}):\n')
    parts.append(table(['tile r0, c0', 'score, full truth', 'score Y: v1', 'score Y: known', 'block rms px Y: v1',
                        'block rms px Y: known', 'strip ncc median Y: v1', 'strip ncc median Y: known'],
                       [[f'{r["r0"]}, {r["c0"]}', r['full_score'], r['yellow_only_v1_score'], r['yellow_only_known_score'],
                         f(r['yellow_only_v1_block_rms_px']), f(r['yellow_only_known_block_rms_px']),
                         f'{r["yellow_only_v1_strip_ncc_median"]:.3g}', r['yellow_only_known_strip_ncc_median']]
                        for r in H['rows']]))
    if 'V0' in V and 'reproduction' in V['V0']:
        rp = V['V0']['reproduction']
        parts.append('\n### T3. V0 against the reference list\n')
        parts.append(table(['axis', 'block identical', 'lines identical', 'lines (reference)', 'lines (V0)',
                            'keys differing'],
                           [[a, f(rp[a]['block_identical']), rp[a]['lines_identical'], rp[a]['lines'],
                             rp[a]['lines_in_v0'], ', '.join(rp[a]['keys_differing']) or 'none'] for a in ('rows', 'cols')]))
        parts.append(f'\nTile table identical: {f(rp["tiles_table_identical"])}; poor tiles identical: '
                     f'{f(rp["poor_tiles_identical"])}; page affine identical: {f(rp["page_affine_identical"])}.\n')
    P = R['position']
    parts.append('### T4. The score of v1 over the variants\n\n'
                 'Reference: rows ' + f'{R["reference"]["printer_lines"]["rows"]} printer lines; columns '
                 f'{R["reference"]["printer_lines"]["cols"]} printer lines and {R["reference"]["joints"]["cols"]} '
                 'joints (v1\'s wandering lines). At index: a variant line at the reference line\'s index, '
                 'split by its bands (the finder\'s index_by_band): every band at the index, or some bands at '
                 'another index (one cell off there). A variant line is matched by index and by position: its '
                 'identity is the reference line that more than half of its measured points stand at, within '
                 f'{P["point_tol_px"]} px after the variant\'s local offset (score.py, position.py); a line whose '
                 'identity is another reference line is not taken at an index, and a joint is found only by a '
                 'line whose identity is the joint ("earlier rule": by index range alone). False: duplicate '
                 '(its identity a reference line already matched) / at no reference line. Pass 2: lines at '
                 'index that fewer than half of the axis\'s bands with data see at their index, so the finder '
                 'linked them in its pass 2. Offsets: the variant\'s line minus the reference\'s at the '
                 'reference\'s points, lines at index only, px (median, sd, p5..p95). Noise: the finder\'s own.\n')
    rows = []
    for n in names:
        v = V[n]
        for a in ('rows', 'cols'):
            s = v[a]['score']; z = v[a]['noise']; o = s['offset_at_index_points']; bd = v[a]['band_decoding']
            rows.append([n, a, v['variant']['tile_planes_with_truth'], v['poor_tiles'], f'{bd["bands_with_data_finder"]}/{bd["bands"]}',
                         pct(bd['cells_with_data_share']), s['at_index'],
                         f'{s["at_index_all_bands_at_it"]} / {s["at_index_some_bands_elsewhere"]} ({s["at_index_bands_elsewhere"]})',
                         s['one_off'], s['missed'],
                         f'{s["false"]} ({s["false_duplicate"]} / {s["false_at_no_reference_line"]})',
                         f'{s["joints_found"]}/{s["reference_joints"]} ({s["joints_found_by_index_range_rule"]})' if s['reference_joints'] else '-',
                         s['path']['through_pass2'],
                         f(o.get('median_px')), f(o.get('sd_px')),
                         f'{f(o.get("p5_px"))}..{f(o.get("p95_px"))}', f(z['gap_noise_sd_px']), f(z['fit_rms_px_median'])])
    parts.append(table(['variant', 'axis', 'tile-planes with truth', 'poor tiles', 'bands with data (finder)',
                        'cells with data', 'at index', 'of them: all bands at it / some bands elsewhere (bands)',
                        'one off', 'missed', 'false (duplicate / at no reference line)',
                        'joints found (earlier rule)', 'at index through pass 2',
                        'offset median px', 'offset sd px', 'offset p5..p95 px', 'gap noise px', 'fit rms px'], rows))
    det = []
    for n in names:
        for a in ('rows', 'cols'):
            s = V[n][a]['score']
            if s['missed_indices'] or s['one_off_pairs'] or s['false_lines'] or s['joints_missed_indices']:
                det.append(f'- {n} {a}: missed {s["missed_indices"]}; one off [reference, found] {s["one_off_pairs"]}; '
                           f'joints missed {s["joints_missed_indices"]}; false [index, range, wandering, bands, kind, '
                           f'identity] {s["false_lines"]}')
    if det:
        parts.append('\nThe lines behind the counts:\n\n' + '\n'.join(det) + '\n')
    det = []
    for n in names:
        for a in ('rows', 'cols'):
            s = V[n][a]['score']
            if s['at_index_lines_with_bands_elsewhere']:
                det.append(f'- {n} {a}: ' + '; '.join(
                    f'{q}{" (w)" if w else ""}: ' + ', '.join(f'{b}:{i}{"" if fd else "f"}' for b, i, fd in be)
                    for q, w, be in s['at_index_lines_with_bands_elsewhere']))
    if det:
        parts.append('\nThe lines at index with bands at another index (index: band:index of each such band, f where '
                     'the band was filled from its neighbours; (w) where v1 reports the line wandering):\n\n'
                     + '\n'.join(det) + '\n')
    det = []
    for n in names:
        for a in ('rows', 'cols'):
            p_ = V[n][a]['score']['path']
            if p_['through_pass2']:
                det.append(f'- {n} {a} (pass-1 threshold {p_["pass1_threshold_bands"]} bands): '
                           + ', '.join(f'{q} ({c})' for q, c in p_['through_pass2_lines']))
    if det:
        parts.append('\nThe lines at index that came through pass 2 (index (bands with a thinned cell at it)):\n\n'
                     + '\n'.join(det) + '\n')
    jn = [j['index'] for j in V[names[0]]['cols']['score']['joints_detail']]
    rows = []
    for n in names:
        jd = V[n]['cols']['score']['joints_detail']
        rows.append([n] + [f'{"found" if j["found"] else "-"} {j["reference_points_covered"]}/{j["reference_points"]}'
                           for j in jd])
    parts.append('\nThe joints one by one: found by position or not, and the reference joint\'s measured points with '
                 f'a variant point at the joint within {P["cover_du_px"]:.0f} px in u, whichever variant line it is '
                 'part of:\n')
    parts.append(table(['variant'] + [f'joint {q}' for q in jn], rows))
    rows = []
    for n in names:
        for a in ('rows', 'cols'):
            s = V[n][a]['score']
            for d in s.get('missed_detail', []):
                rows.append([n, a, d['index'], d['bands_with_data'], d['at_index'], d['one_off'],
                             s['finder_pass1_threshold_bands']])
    if rows:
        parts.append('\nEvery missed line, its own bands: with data, a thinned cell at the index, one off; and the '
                     'finder\'s pass-1 threshold (half of the AXIS\'s bands with data; a line below it is left to '
                     'pass 2, which keeps a track of at least 8 bands):\n')
        parts.append(table(['variant', 'axis', 'index', 'bands with data', 'at index', 'one off',
                            'pass-1 threshold, bands'], rows))
    cpc = R.get('certified_per_tile_column')
    if cpc:
        parts.append('\nCertified tiles per tile column (of 52), 0 to 35:\n')
        parts.append(table(['plane'] + [str(i) for i in range(len(cpc['C']))],
                           [[p] + v for p, v in cpc.items()]))
    if any('v2' in V[n] for n in names):
        parts.append('\n### T5. Version 2 from the same tiles caches\n\n'
                     'Printer lines scored against the reference (v1) as in T4; joints against V0\'s v2 joints, '
                     f'matched within {8.0} px of scan x.\n')
        rows = []
        for n in names:
            if 'v2' not in V[n]:
                continue
            w = V[n]['v2']; j = w['joints'] or {}
            rows.append([n] + [f'{w[a]["at_index"]}/{w[a]["one_off"]}/{w[a]["missed"]}/{w[a]["false"]}' for a in ('rows', 'cols')]
                        + [w['joints_count'], f'{j.get("found")}/{j.get("missed")}/{j.get("false")}',
                           f((j.get('x_offset') or {}).get('median_px')), f((j.get('x_offset') or {}).get('sd_px')),
                           f((j.get('loss_offset') or {}).get('median_px'))])
        parts.append(table(['variant', 'rows at/off/missed/false', 'cols at/off/missed/false', 'joints',
                            'joints found/missed/false', 'joint x offset median px', 'joint x offset sd px',
                            'joint loss offset median px'], rows))
        if 'v2_reference_joints_against_v1_wandering' in R:
            parts.append('\nV0\'s v2 joints against the reference\'s wandering lines (nearest by median x):\n')
            parts.append(table(['v2 x px', 'v2 loss px', 'v1 wandering index', 'v1 index range', 'v1 median x - v2 x px'],
                               [[p['v2_x_px'], p['v2_loss_px'], p['nearest_v1_wandering_index'], p['v1_index_range'],
                                 p['v1_median_x_minus_v2_x_px']] for p in R['v2_reference_joints_against_v1_wandering']]))
    parts.append('\n### T6. Tile columns 10 to 12 (cell columns 640..831)\n\n'
                 f'Reference column lines there: {R["reference"]["cols_640_831"]} (743 the joint). Column lines: '
                 'scored as T4 on the reference lines whose index range meets 640..831 (identities over the whole '
                 'axis). Row lines: per band (10, 11, 12) what the band alone sees of each of the reference\'s row '
                 'lines; "three bands, vote" applies the vote (at least half of these bands with data) to these '
                 'three bands alone, a stand-in: the finder itself calls nothing from three bands (keep_min is 8) '
                 'and calls a row line from all the bands along it; "final" is what the finder\'s own row line at '
                 'that index holds in the band (index_by_band: found by the band itself, or filled from its '
                 'neighbours).\n')
    rows = []
    for n in names:
        y = V[n]['yellow_columns_10_12']; c = y['cols']; o = c['offset_at_index_points']
        jd = c['joints_detail']
        rows.append([n, c['reference_printer_lines'], c['at_index'],
                     f'{c["at_index_all_bands_at_it"]} / {c["at_index_some_bands_elsewhere"]} ({c["at_index_bands_elsewhere"]})',
                     c['one_off'], c['missed'], f'{c["false"]} ({c["false_duplicate"]} / {c["false_at_no_reference_line"]})',
                     c['path']['through_pass2'],
                     '; '.join(f'{j["index"]}: {"found" if j["found"] else "missed"}, {j["reference_points_covered"]}/{j["reference_points"]}'
                               for j in jd) + f' (earlier rule {c["joints_found_by_index_range_rule"]}/{c["reference_joints"]})',
                     f(o.get('median_px')), f(o.get('sd_px')), c['missed_indices']])
    parts.append(table(['variant', 'column lines', 'at index', 'of them: all bands at it / some elsewhere (bands)',
                        'one off', 'missed', 'false (duplicate / at no reference line)', 'at index through pass 2',
                        'joint: found by position, points covered (earlier rule)',
                        'offset median px', 'offset sd px', 'missed'], rows))
    rows = []
    for n in names:
        for d in V[n]['yellow_columns_10_12']['cols']['lines']:
            rows.append([n, d['index'], d['path'], d['thinned_at_index_bands'], d['bands_found'], d['bands_filled'],
                         f(d['wandering']), ', '.join(f'{b}:{i}{"" if fd else "f"}' for b, i, fd in d['bands_elsewhere']) or '-',
                         d['identity'] or 'none'])
    parts.append('\nThe column lines there one by one (bands elsewhere: tile row:index of each band at another index, f '
                 'where the band was filled from its neighbours):\n')
    parts.append(table(['variant', 'line', 'path', 'bands thinned at the index', 'bands found', 'bands filled',
                        'reported wandering', 'bands elsewhere', 'identity'], rows))
    rows = []
    for n in names:
        if 'v2' not in V[n] or 'cols_640_831' not in V[n]['v2']:
            continue
        c = V[n]['v2']['cols_640_831']; o = c['offset_at_index_points']
        rows.append([n, c['reference_printer_lines'], c['at_index'], c['one_off'], c['missed'], c['false'],
                     f(o.get('median_px')), f(o.get('sd_px')), c['missed_indices'],
                     '; '.join(f'x {j["x_px"]}, loss {j["loss_px"]}, {j["bands"]} bands'
                               for j in V[n]['v2']['joints_in_cols_640_831']) or 'none'])
    if rows:
        parts.append(f'\nThe same columns by version 2 (its printer lines; its joints between scan x '
                     f'{R["cols_640_831_px"][0]} and {R["cols_640_831_px"][1]} px, cell columns 640 and 832 at the '
                     'field\'s middle row):\n')
        parts.append(table(['variant', 'column lines', 'at index', 'one off', 'missed', 'false', 'offset median px',
                            'offset sd px', 'missed', 'v2 joints there'], rows))
    rows = []
    for n in names:
        y = V[n]['yellow_columns_10_12']
        for b, d in y['rows_per_band'].items():
            fl = y['rows_final_lines_in_band'][b]; fa = y['rows_false_per_band'][b]
            rows.append([n, b, d['no_data'], d['at_index'], d['one_off'], d['not_found'],
                         f'{fa["false"]}/{fa["cells_examined"]}',
                         fl['found_by_band_at_index'], fl['filled_at_index'], fl['other_index'], fl['not_covered']])
    parts.append('\nRow lines (' + f'{V[names[0]]["yellow_columns_10_12"]["reference_row_lines"]}' + ' in the reference), band by band:\n')
    parts.append(table(['variant', 'band', 'no data', 'at index', 'one off', 'not found', 'false / cells examined',
                        'final: found by band', 'final: filled', 'final: other index', 'final: not covered'], rows))
    rows = [[n] + [V[n]['yellow_columns_10_12']['rows_three_bands_called'][k] for k in
                   ('called_at_index', 'called_one_off_only', 'not_called', 'no_band_with_data')] for n in names]
    parts.append('\nRow lines, the three bands together under the vote (a stand-in, above):\n')
    parts.append(table(['variant', 'vote: at index', 'vote: one off only', 'vote: not called', 'no band with data'], rows))
    parts.append('\n### T7. One band\n\nOver every (reference line, band with data) pair: what the band\'s own '
                 'thinned cells say. False: thinned cells at cells examined (2 or more from every printer line, '
                 'outside the joints\' ranges).\n')
    rows = []
    for n in names:
        for a in ('rows', 'cols'):
            ob = V[n][a]['one_band']; p = ob['printer']; j = ob['joints']; fa = ob['false_per_cell']
            bw = ob['bands_with_data_per_printer_line']
            rows.append([n, a, p['pairs'], pct(p['at_index_rate']), pct(p['one_off_rate']), pct(p['not_found_rate']),
                         f'{fa["false"]}/{fa["cells_examined"]}', f(fa['rate'], 5),
                         f'{j["pairs"]}: {pct(j["at_index_rate"])}' if j['pairs'] else '-',
                         f'{f(bw.get("median_px"), 0)} ({f(bw.get("p5_px"), 0)}..{f(bw.get("p95_px"), 0)})'])
    parts.append(table(['variant', 'axis', 'pairs', 'at index', 'one off', 'not found', 'false / cells examined',
                        'false per cell', 'joints: pairs, at index', 'bands with data a line, median (p5..p95)'], rows))
    v0 = V[names[0]]
    chk = [(n, a, V[n][a]['finder_call_check']) for n in names for a in ('rows', 'cols')]
    agree = sum(c['all_bands']['agree'] for _, _, c in chk); tot = sum(c['all_bands']['lines'] for _, _, c in chk)
    agree2 = sum(c['bands_with_data']['agree'] for _, _, c in chk); tot2 = sum(c['bands_with_data']['lines'] for _, _, c in chk)
    differ = [(n, a, d) for n, a, c in chk for d in c['all_bands']['differ']]
    parts.append(f'\n### T8. k bands\n\n{R["draws"]} draws a line and k, {R["rng"]} (seed {R["seed"]}), each draw '
                 'judged by two calls (kbands.py). The vote, a stand-in: at least half of the k drawn bands at the '
                 'index, the k bands taken as the denominator (the finder\'s pass 1 divides by the axis\'s bands '
                 'with data instead). The finder: v1\'s own call from the drawn bands\' thinned cells (link.py: its '
                 'pass 1 with the variant axis\'s own denominator, pass 2, the merge, the absorption, keep_min = 8, '
                 'the correction, the fill, the most common index), so from fewer than 8 bands it calls nothing. '
                 'That call, run on each variant\'s own per-band data, reproduces the finder\'s list on '
                 f'{agree} of {tot} printer lines (all bands in the window) and {agree2} of {tot2} (the bands with '
                 'data at the line, the population drawn from)'
                 + (f'; differing: {differ}' if differ else '') + '. right / wrong (a neighbour called, not the '
                 'index) / none; double: the index and a neighbour both called. False: per 100 examined cells. '
                 '"lines": the printer lines with at least k bands with data, the ones within 2 cells of a joint '
                 f'left out ({v0["cols"]["k_bands"]["lines_left_out_beside_a_joint"]} on the columns).\n')
    for n in names:
        rows = []
        for a in ('rows', 'cols'):
            kb = V[n][a]['k_bands']
            for k, d in kb['rows'].items():
                rows.append([a, k, d['lines'], pct(d['right_rate']), pct(d['wrong_rate']), pct(d['none_rate']),
                             pct(d['double_rate']), f(d['false_per_100_cells']),
                             pct(d['finder_right_rate']), pct(d['finder_wrong_rate']), pct(d['finder_none_rate']),
                             pct(d['finder_double_rate']), f(d['finder_false_per_100_cells']), d['false_cells']])
        parts.append(f'\n{n} (the finder\'s denominator: rows {V[n]["rows"]["k_bands"]["finder_denominator_bands"]}, '
                     f'columns {V[n]["cols"]["k_bands"]["finder_denominator_bands"]} bands with data):\n')
        parts.append(table(['axis', 'k', 'lines', 'vote: right', 'vote: wrong', 'vote: none', 'vote: double',
                            'vote: false per 100 cells', 'finder: right', 'finder: wrong', 'finder: none',
                            'finder: double', 'finder: false per 100 cells', 'cells examined'], rows))
    return '\n'.join(parts) + '\n'


def main(args: argparse.Namespace) -> None:
    R = json.loads((inputs.OUT / 'results.json').read_text())
    md = build(R)
    (inputs.OUT / 'tables.md').write_text(md)
    print(md)
    if args.readme:
        text = README.read_text()
        a, b = text.index(BEGIN), text.index(END)
        README.write_text(text[:a + len(BEGIN)] + '\n\n' + md + '\n' + text[b:])
        print(f'tables: wrote them into {README}')
