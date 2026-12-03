"""report.py: the markdown of residue.py's result; every number is read from the result dict."""
from __future__ import annotations


def pct(n: int, d: int) -> str:
    return '-' if not d else f'{100.0 * n / d:.1f} %'


def f3(v) -> str:
    return '-' if v is None else f'{v:.3f}'


def conf(c: dict) -> str:
    return ', '.join(f'{k} {v}' for k, v in sorted(c.items()))


def part1(P: dict) -> list[str]:
    L = ['## 1. The profile against the lab', '',
         'The run\'s `CaptureSteps` fact scored with `measure/e049_blind_steps/score_steps.py` against the lab\'s '
         'v1 list (k = 2). "centre" is the fact as stored (native px by centre, the lab\'s convention); "edge" is the '
         'fact spelled back as the detector\'s px edges (+1/2 px), the spelling of the port\'s standalone list that '
         'the record scored on 2026-11-21 (the last two rows per axis, read from `scratch/e049-score/`).', '',
         '| list, spelling, rule | axis | lab items | fact items | found | at place | missed | false | axis constant px | '
         'per-line MAD px | pairs off > p/4 | confusion (measured cls \\| lab family) | joints found / at place / missed / false | '
         'lab joints unpaired px |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    rows = list(P['scores'].items()) + [(f'port standalone, edge, {r}', v) for r, v in P['port'].items()
                                        if 'missing' not in v]
    for ax in ('rows', 'cols'):
        for name, v in rows:
            a = v[ax]; j = a['joints']
            L.append(f"| {name} | {ax} | {a['truth_lines']} | {a['measured_lines']} | {a['found']} | "
                     f"{a['found_at_place']} | {a['missed']} | {a['false']} | {f3(a['axis_constant_px'])} | "
                     f"{f3(a['per_line_mad_px'])} | {a['off_constant_pairs_gt_quarter_cell']} | {conf(a['confusion'])} | "
                     f"{j['found']} / {j['found_at_place']} / {j['missed']} / {j['false']} of {j['truth_count']} | "
                     f"{', '.join(f'{x:.1f}' for x in j['truth_unpaired_px']) or '-'} |")
    F = P['fact']
    L += ['', 'The fact: ' + '; '.join(
        f"{ax} {F[ax]['lines']} lines (signs {F[ax]['signs']}, kinds {F[ax]['kinds']}), {F[ax]['joints']} joints"
        + (f" at {', '.join(f'{x:.1f}' for x in F[ax]['joint_positions_px'])} px" if F[ax]['joints'] else '')
        for ax in ('rows', 'cols')) + '.', '',
          'The profile\'s errors (the centre spelling, the spacing rule; one row per item):', '',
          '| axis | class | lab index | lab item | fact item | position px | off the constant, cells (joint_on_line_found: the fact\'s line less the lab\'s printer line) |',
          '|---|---|---|---|---|---|---|']
    for e in P['errors']:
        pos = e.get('x_px', e.get('median_position_px'))
        L.append(f"| {e['axis']} | {e['class']} | {e.get('lab_index') if e.get('lab_index') is not None else '-'} | "
                 f"{e.get('truth_id', '-')} | {e.get('measured_id', '-')} | {f3(pos) if pos is not None else '-'} | "
                 f"{f3(e.get('off_constant_cells', e.get('fact_line_minus_lab_printer_line_cells')))} |")
    L += ['', f"Counted once per physical item: {P['physical_errors']}.", '']
    sc = P['self_check']
    c = sc['scores']['centre/spacing']
    L += [f"Self-check (the lab's list made into the fact by `inject.lab_steps` and scored the same way): rows found "
          f"{c['rows']['found']}, at place {c['rows']['found_at_place']}, constant {c['rows']['axis_constant_px']:.1e} px; "
          f"cols found {c['cols']['found']}, at place {c['cols']['found_at_place']}, constant "
          f"{c['cols']['axis_constant_px']:.1e} px, joints {c['cols']['joints_found']} found, "
          f"{c['cols']['joints_missed']} missed; errors {sc['physical_errors'] or 'none'}.", '']
    return L


def part2(S: dict) -> list[str]:
    L = ['## 2. The slices against the lab, per window', '',
         'Each placement\'s `print_steps` mapped to page cells through its frame, against the lab\'s thinned cells '
         'inside its page extent; pairs one to one within 3 cells.', '',
         '| level, axis | windows | lab lines in extents | slice entries | exact | one cell off | 2 to 3 off | '
         'missed (inside / at the boundary) | invented |',
         '|---|---|---|---|---|---|---|---|---|']
    for k, t in S['tally'].items():
        lab = t.get('lab lines in extent', 0)
        L.append(f"| {k} | {t.get('windows', 0)} | {lab} | {t.get('slice entries', 0)} | "
                 f"{t.get('exact', 0)} ({pct(t.get('exact', 0), lab)}) | {t.get('one_off', 0)} ({pct(t.get('one_off', 0), lab)}) | "
                 f"{t.get('far', 0)} | {t.get('missed', 0)} ({t.get('missed inside', 0)} / "
                 f"{t.get('missed at the extent boundary', 0)}) | {t.get('invented', 0)} |")
    L += ['', 'Where the wrong entries come from (the lab line a profile error of part 1, or not; an invented '
          'column entry at a lab joint the profile wrote as a line; an invented row entry at the field edge):', '',
          '| level, axis | one off: on a profile error / not | 2-3 off: on a profile error / not | missed: on a profile error / not | '
          'invented: joint written as a line / field edge / other |',
          '|---|---|---|---|---|']
    for k, t in S['tally'].items():
        def on(cls):
            yes = sum(v for kk, v in t.items() if kk.startswith(f'{cls}: lab line a profile error') and not kk.endswith('(no)'))
            no = t.get(f'{cls}: lab line a profile error (no)', 0)
            return f'{yes} / {no}'
        L.append(f"| {k} | {on('one_off')} | {on('far')} | {on('missed')} | "
                 f"{t.get('invented: a lab joint the profile wrote as a line', 0)} / {t.get('invented: at the field edge', 0)} / "
                 f"{t.get('invented: no', 0)} |")
    L += ['', 'One cell off by the window\'s lab joints (column axis and row axis alike, per window class: no lab joint in '
          'the window\'s span, every lab joint in span carried by the profile, one not carried):', '',
          '| level, axis | none in span: one off / paired | all carried | one not carried |', '|---|---|---|---|']
    for k, t in S['tally'].items():
        cells = []
        for c in ('none in span', 'all carried', 'one not carried'):
            n = t.get(f"one_off: window's lab joints {c}", 0); d = t.get(f"paired lines: window's lab joints {c}", 0)
            cells.append(f'{n} / {d} ({pct(n, d)})')
        L.append(f'| {k} | ' + ' | '.join(cells) + ' |')
    L += ['', 'The offset (slice minus lab, cells) histogram:', '', '| level, axis | offsets |', '|---|---|']
    for k, v in S['offsets'].items():
        L.append(f"| {k} | {', '.join(f'{d}: {n}' for d, n in v.items())} |")
    L += ['', 'The offset\'s sign by where the lab line lies in the window (fifths of the local axis from local cell 0):', '',
          '| level, axis | ' + ' | '.join(f'fifth {i} (- / 0 / +)' for i in range(1, 6)) + ' |',
          '|---|' + '---|' * 5]
    for k, v in S['offset_sign_by_fifth_of_the_window'].items():
        L.append(f'| {k} | ' + ' | '.join(f"{c['-']} / {c['0']} / {c['+']}" for c in v.values()) + ' |')
    L += ['', f"Per lab line, the share of the placements holding it in their extent that carry it exact: median "
          f"rows {f3(S['per_lab_line']['rows']['median_exact_share'])}, cols {f3(S['per_lab_line']['cols']['median_exact_share'])}. "
          f"The lines held exact by under half of them:", '',
          '| axis | lab index | placements holding it | exact | one off | farther | missed | exact share | profile error |',
          '|---|---|---|---|---|---|---|---|---|']
    for ax in ('rows', 'cols'):
        for r in S['per_lab_line'][ax]['poorly_held']:
            L.append(f"| {ax} | {r['lab_index']} | {r['held']} | {r.get('exact', 0)} | {r.get('one_off', 0)} | "
                     f"{r.get('far', 0)} | {r.get('missed', 0)} | {r['exact_share']:.3f} | {r['profile_error'] or '-'} |")
    L += ['', 'Signs and dots carried by the slices:', '', '| level, axis | counts |', '|---|---|']
    for k, v in S['signs'].items():
        L.append(f'| {k} | {conf(v)} |')
    L += ['', 'The joints (`scan_joints`, the level\'s x axis; the y axis held none on any window):', '',
          '| level | windows | slice joints on x / on y | profile joints in span | windows whose slice count equals it | '
          'lab joints in span | windows with a lab joint in span | of them with no slice joint |',
          '|---|---|---|---|---|---|---|---|']
    for k, J in S['joints'].items():
        L.append(f"| {k} | {J['windows']} | {J['slice joints on x']} / {J['slice joints on y']} | "
                 f"{J['profile joints in span']} | {J['windows: slice count = profile joints in span']} | "
                 f"{J['lab joints in span']} | {J['windows with a lab joint in span']} | "
                 f"{J['windows with a lab joint in span and none in the slice']} |")
    j = S['joint_slice_minus_lab_native_px']
    L += ['', f"A slice joint's device position (level px back to native) minus the nearest lab joint's scan x: "
          f"n {j['n']}, median {f3(j['median'])}, min {f3(j['min'])}, max {f3(j['max'])} px (the device position "
          f"carries the joints' sizes up to it and the window's gauge, so this is no position error).", '']
    return L


def part3(W: dict, T: dict) -> list[str]:
    L = ['## 3. The residue on lines', '', '### Windows', '',
         'Per level (region 0), the share of placed and of unplaced windows that a profile error of each class '
         'crosses (count / windows).', '']
    classes = W['classes'] + ['any']
    L += ['| level | planned | placed | unplaced | state | ' + ' | '.join(classes) + ' |',
          '|---|---|---|---|---|' + '---|' * len(classes)]
    for lv, R in W['levels'].items():
        for state in ('placed', 'unplaced'):
            cells = [f'{n} / {d} ({pct(n, d)})' for n, d in (R['crossed_by_class'][state][c] for c in classes)]
            L.append(f"| {lv} | {R['planned']} | {R['placed']} | {R['unplaced']} | {state} | " + ' | '.join(cells) + ' |')
    s = W['small_regions']
    L += ['', f"The small regions 1 to 7: {s['planned']} planned, {s['placed']} placed ({s['note']}).", '',
          '### Tiles', '',
          f"{T['tiles']} tiles, {T['tile_planes']} tile-planes; certified {T['certified']}; the placed windows' "
          f"extents cover {100 * T['cells_covered_share']:.1f} % of the page's cells; tiles fully covered "
          f"{T['fully_covered_tiles']} (by level alone {T['fully_covered_tiles_by_level']}).", '',
          '| tile state | tiles | C certified | M certified | Y certified |', '|---|---|---|---|---|']
    for s, d in T['by_state'].items():
        L.append(f"| {s} | {d['tiles']} | " + ' | '.join(f"{d[pl]} ({pct(d[pl], d['tiles'])})" for pl in 'CMY') + ' |')
    L += ['', 'By the distance (page cells, along the error\'s axis) from the tile to the nearest profile error of '
          'each class; certified share per plane, over all tiles of the bin and (after the slash) over its fully '
          'covered tiles:', '',
          '| nearest error | distance cells | tiles (covered) | C | M | Y |', '|---|---|---|---|---|---|']
    for cls, rows in T['by_distance'].items():
        for name, d in rows.items():
            if not d['tiles']:
                continue
            L.append(f"| {cls} | {name} | {d['tiles']} ({d['covered']}) | " + ' | '.join(
                f"{pct(d[pl], d['tiles'])} / {pct(d[pl + ' covered'], d['covered'])}" for pl in 'CMY') + ' |')
    L += ['', f"Tiles an error of a class runs through, against the tiles at least {T['far_cells']} cells from every "
          "error of that class (the baseline): uncertified there, all uncertified of the plane, and the excess "
          "(the baseline's certified share times the tiles through, less the certified through):", '',
          '| nearest error | plane | tiles through | certified through | uncertified through / of the plane | '
          'baseline certified share | excess uncertified |', '|---|---|---|---|---|---|---|']
    for cls, acc in T['through_vs_far'].items():
        for pl, a in acc.items():
            b = a['baseline_share_at_or_past_far']
            L.append(f"| {cls} | {pl} | {a['tiles_through']} | {a['certified_through']} | "
                     f"{a['uncertified_through']} / {a['uncertified_total']} | {f3(b)} | "
                     f"{f3(a['excess_uncertified_through'])} |")
    L += ['', f"Lab lines through a tile (rows, cols: tiles): {T['lab_lines_through_a_tile']}.", '',
          'The tile map (52 tile rows, 36 tile columns). A fully covered tile whose every lab line some overlapping '
          'placement holds exact shows the number of planes certified (0 to 3); a fully covered tile with a line '
          'held only wrong shows a to d (0 to 3 planes); a tile not fully covered shows . : + # (0 to 3 planes). The '
          'first line marks per tile column a lab joint the profile wrote as a line (J), a column line it placed a '
          'cell off (o), a lab joint it holds (j), none (-).', '',
          '```', T['map_column_header']] + T['map'] + ['```', '']
    return L


def part4(Z: dict) -> list[str]:
    L = ['## 4. The 2 px level', '', 'Settled events of the unplaced level-0 windows (one per rung refusal):', '',
         '| state | events |', '|---|---|']
    L += [f'| {k} | {v} |' for k, v in Z['unplaced_settled_events'].items()]
    L += ['', 'Their combinations (one row per distinct walk):', '', '| states walked | windows |', '|---|---|']
    L += [f'| {k or "(none)"} | {v} |' for k, v in Z['unplaced_settled_combinations'].items()]
    L += ['', 'Placed against unplaced level-0 windows (region 0) by feature:', '',
          '| feature | placed | unplaced | unplaced share |', '|---|---|---|---|']
    for k, c in Z['placed_vs_unplaced_by_feature'].items():
        p, u = c.get('placed', 0), c.get('unplaced', 0)
        L.append(f'| {k} | {p} | {u} | {pct(u, p + u)} |')
    L += ['', 'The lab lines inside the windows\' page boxes, per 100 cells: ' + '; '.join(
        f"{st} {d['windows']} windows, rows {d['rows_per_100_mean']:.3f}, cols {d['cols_per_100_mean']:.3f}"
        for st, d in Z['lab_line_density'].items()) + '.']
    L += ['', 'The level-0 parent windows (200 x 200 at a 160-cell step, region cells): P placed, q not placed but a '
          'quarter of it placed, x neither; the first line marks the grid columns a lab joint crosses (| held by the '
          'profile, # written by it as a line, - none).', '', '```'] + Z['map'] + ['```', '']
    return L


def markdown(out: dict) -> str:
    I = out['inputs']
    L = ['# The residue on lines (STEP-TERMS-PLAN F7)', '',
         f"Written by `measure/e049_steps_residue/residue.py` from `{I['run_dir']}` (facts sha256 "
         f"`{I['facts_sha256'][:16]}`, tree `{I['tree']}`), read with the receiver at `{I['holo_read_from']}`, and the "
         f"lab's list `{I['lab']}` (sha256 `{I['lab_sha256'][:16]}`); page {I['page']}; {I['placements']} placements, "
         f"{I['planned_windows']} planned windows, {I['placed_windows']} placed, {I['certificates']} certificates.", '']
    L += part1(out['part1_profile'])
    L += part2(out['part2_slices'])
    L += part3(out['part3_windows'], out['part3_tiles'])
    L += part4(out['part4_level0'])
    L += ['## 5. The pilots\' estimator', '', f"Not run: {out['part5_pilots']['why']}.", '']
    return '\n'.join(L)
