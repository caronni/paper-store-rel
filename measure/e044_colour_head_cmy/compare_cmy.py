"""Read cmy-family decodes off their records and print markdown tables, side
by side where the runs share a mark: the headline, certificates (hi / lo
label streams, deduplicated by tile-stream, first certification counts) at
placement marks and at cumulative-cpu marks, the per-plugin JobDone sums
(checked against the plugin table at the end of each run's decode.log), the
colour lane's fires and fits (each CalibrateAdopted reason paired by its
pool_id with the colour JobDone of its own lane-page; the pooled context's
CalibrateAdopted are counted apart),
certified tile-streams by tile column and by bands of tile rows, and the
close.  One pass over events.jsonl per run, read only, standard library.
usage: compare_cmy.py <run-dir> [<run-dir> ...]"""
import json, sys, collections, pathlib

PLACE_MARKS = (100, 200, 300, 400, 500, 600, 700, 800, 900)
CPU_MARKS = (500, 1000, 1500, 2000, 3000, 4000, 5000, 8000, 12000, 16000, 20000)
FITS = ('accepted', 'pooled_head', 'accepted_growth', 'pooled_head_growth')
REFIT_PRICE = 160
TILE_CELLS = 64                                  # holo.format.pilots.TILE_CELLS
# Column bands.  Sheet A (c2-cmy-r0775x0700, 37 columns of 128 dots = 5.43 mm):
# tx 0-6 against the rest (the band as first estimated), then the four groups
# of experiments/044 section 044.4's left-band table with the record's own mm
# (tx 0-5 is x 4-36 mm there).  Any other format: bands of six columns,
# labelled in mm from the page's first tile edge (TILE_CELLS x pitch_in x 25.4
# a column).
BANDS_C2 = (('tx 0-6', range(0, 7)), ('tx 7-36', range(7, 37)),
            ('tx 0-5 (044.4: 4-36 mm)', range(0, 6)), ('tx 6-18 (37-107 mm)', range(6, 19)),
            ('tx 19-22 (107-129 mm)', range(19, 23)), ('tx 23-36 (129-204 mm)', range(23, 37)))
ROW_BAND = 5


def bands_of(open_event):
    if open_event['display_id'].startswith('c2-cmy-r0775x0700'):
        return BANDS_C2
    ntx = open_event['tiles_yx'][1]
    col_mm = TILE_CELLS * open_event['pitch_in'] * 25.4
    out = []
    for a in range(0, ntx, 6):
        b = min(a + 6, ntx) - 1
        out.append((f"tx {a}-{b} ({a * col_mm:.0f}-{(b + 1) * col_mm:.0f} mm)", range(a, b + 1)))
    return tuple(out)


def read(run):
    run = pathlib.Path(run)
    r = dict(name=run.name, placed=0, accepted=0, jobs=0, cpu=0.0,
             plugins=collections.defaultdict(lambda: [0, 0.0, 0, 0, 0]),
             reasons=collections.Counter(), fires=collections.defaultdict(list),
             at_place={}, at_cpu={}, cells={}, first_close=None, at_done=None,
             dup=0, open=None, done=None, solves=[], switches=[])
    certs = collections.Counter()               # stream_id -> tile-streams
    placed_lane = collections.Counter()
    pending = {}                                # pool_id -> the CalibrateAdopted reason not yet paired
    plug_certs = collections.Counter()          # plugin -> certificates minted so far (JobDone)
    r['pooled'] = collections.Counter()         # the pooled context's (pool, reason, adopted)
    cpu_i = 0
    for line in open(run / 'events.jsonl'):
        e = json.loads(line); t = e['type']
        if t == 'RunOpen':
            r['open'] = e
        elif t == 'PoseCommitted':
            r['placed'] += 1; r['accepted'] += bool(e.get('accepted'))
            placed_lane[(e['capture'][:12], e['level_index'], e['page'])] += 1
            r['at_last_place'] = (dict(certs), r['cpu'], r['jobs'])
            if r['placed'] in PLACE_MARKS:
                r['at_place'][r['placed']] = (dict(certs), r['cpu'], r['jobs'])
        elif t == 'TileOutcome' and e['result'] == 'certified':
            k = (e['page'], e['ty'], e['tx'], e['stream_id'])
            if k in r['cells']:
                r['dup'] += 1
            else:
                r['cells'][k] = 1; certs[e['stream_id']] += 1
        elif t == 'CalibrateAdopted':
            # A colour lane's pool_id is color/<capture12>/l<level:02d>/p<page>; the
            # pooled context's (page-<p>/ppc-<n>) are counted apart, never paired.
            pending[e['pool_id']] = e['reason']
            if e['pool_id'].startswith('color/'):
                r['reasons'][(e['reason'], e['adopted'])] += 1
            else:
                r['pooled'][(e['pool_id'].split('/')[0], e['reason'], e['adopted'])] += 1
        elif t == 'JobDone':
            c = float(e['cpu_s']); r['jobs'] += 1; r['cpu'] += c
            p = r['plugins'][e['plugin']]
            p[0] += 1; p[1] += c; p[2] += e['n_certificates']; p[3] += e['n_poses']; p[4] += e['n_words']
            plug_certs[e['plugin']] += e['n_certificates']
            while cpu_i < len(CPU_MARKS) and r['cpu'] >= CPU_MARKS[cpu_i]:
                r['at_cpu'][CPU_MARKS[cpu_i]] = (dict(certs), r['placed'], r['jobs'])
                cpu_i += 1
            if e['plugin'] == 'color':
                lane = (e['subject'][0][:12], e['subject'][1], e['subject'][2])
                pool = f"color/{lane[0]}/l{lane[1]:02d}/p{lane[2]}"
                r['fires'][lane].append(dict(reason=pending.pop(pool, None), cost=e['cost'], cpu=c,
                                             lane_placed=placed_lane[lane], placed=r['placed'],
                                             certs=dict(certs), cum=r['cpu']))
        elif t == 'FieldSolved':
            r['solves'].append((r['cpu'], r['placed'], sum(certs.values())))
        elif t == 'PluginSwitched':
            # The operator's switches on the diag pane (cause "operator"): what is
            # off after the switch, and the certificates per plugin so far.
            r['switches'].append(dict(cum=r['cpu'], placed=r['placed'], certs=sum(certs.values()),
                                      jobs=r['jobs'], off=list(e.get('off', [])),
                                      cause=e.get('cause'), snap=dict(plug_certs)))
        elif t == 'CloseCheck':
            if r['first_close'] is None and e['status'] != 'open':
                r['first_close'] = (e['status'], e['certified'], e['symbols_used'], r['placed'], r['cpu'])
        elif t == 'RunDone':
            r['done'] = e; r['at_done'] = (dict(certs), r['placed'], r['cpu'], r['jobs'])
    r['certs'] = dict(certs)
    r['plug_certs_end'] = dict(plug_certs)
    r['log_table'] = read_log_table(run / 'decode.log')
    return r


def read_log_table(path):
    rows = {}; on = False
    try:
        lines = open(path, errors='replace').read().splitlines()
    except OSError:
        return None
    for ln in lines:
        s = ln.split()
        if s[:6] == ['plugin', 'jobs', 'cpu_s', 'certs', 'poses', 'words']:
            on = True; rows = {}; continue
        if on:
            if len(s) == 6 and s[1].isdigit():
                rows[s[0]] = (int(s[1]), float(s[2]), int(s[3]), int(s[4]), int(s[5]))
            else:
                on = False
    return rows


def hl(c):
    h, l = c.get('hi', 0), c.get('lo', 0)
    return f"{h} / {l} / {h + l}"


def table(head, rows):
    print('| ' + ' | '.join(head) + ' |')
    print('|' + '---|' * len(head))
    for row in rows:
        print('| ' + ' | '.join(str(x) for x in row) + ' |')
    print()


def main():
    runs = [read(a) for a in sys.argv[1:]]
    names = [r['name'] for r in runs]

    print('## 1. Headline\n')
    rows = []
    for r in runs:
        o, d = r['open'], r['done'] or {}
        tiles = collections.Counter((k[0], k[1], k[2]) for k in r['cells'])
        rows.append((r['name'], o['display_id'], o['family'], o['workers'], o['n_captures'],
                     r['placed'], r['accepted'], r['jobs'], f"{r['cpu']:.1f}", hl(r['certs']),
                     d.get('status'), (d.get('payload_sha256') or '')[:16],
                     sum(1 for v in tiles.values() if v == 2), r['dup']))
    table(('run', 'display_id', 'family', 'workers', 'captures', 'placements', 'accepted',
           'jobs', 'cpu s', 'certified hi / lo / total', 'RunDone', 'sha16',
           'tiles both streams', 'repeat certifications (not counted)'), rows)

    print('## 2. At placement marks (certificates hi / lo / total, cum cpu s, jobs)\n')
    rows = []
    for n in PLACE_MARKS + ('last', 'end'):
        row = [n]
        for r in runs:
            if n == 'last':
                v = r.get('at_last_place')
            elif n == 'end':
                v = (r['certs'], r['cpu'], r['jobs'])
            else:
                v = r['at_place'].get(n)
            row += [hl(v[0]), f"{v[1]:.0f}", v[2]] if v else ['', '', '']
        if n == 'last':
            row[0] = 'at the last placement (' + ', '.join(str(r['placed']) for r in runs) + ')'
        elif n == 'end':
            row[0] = 'end of run (placements ' + ', '.join(str(r['placed']) for r in runs) + ')'
        rows.append(row)
    table(['placements'] + [f"{n} {x}" for n in names for x in ('certs', 'cpu', 'jobs')], rows)

    print('## 3. At cumulative cpu marks (certificates hi / lo / total, placements, jobs; the first JobDone at or past the mark)\n')
    rows = []
    for m in CPU_MARKS:
        if not any(m in r['at_cpu'] for r in runs):
            continue
        row = [m]
        for r in runs:
            v = r['at_cpu'].get(m)
            row += [hl(v[0]), v[1], v[2]] if v else ['', '', '']
        rows.append(row)
    table(['cpu s'] + [f"{n} {x}" for n in names for x in ('certs', 'placed', 'jobs')], rows)

    print('## 4. Per plugin (JobDone sums), checked against decode.log\n')
    plugins = sorted(set().union(*(r['plugins'] for r in runs)))
    for r in runs:
        print(f"### {r['name']}\n")
        log = r['log_table']; rows = []; bad = []
        for p in plugins:
            if p not in r['plugins']:
                continue
            j, c, n, po, w = r['plugins'][p]
            lv = (log or {}).get(p)
            ok = lv is not None and lv[0] == j and abs(lv[1] - c) < 0.006 and lv[2:] == (n, po, w)
            if not ok:
                bad.append(p)
            rows.append((p, j, f"{c:.2f}", n, po, w, 'yes' if ok else f"no: log {lv}"))
        if log:
            bad += [p for p in log if p not in r['plugins']]
        table(('plugin', 'jobs', 'cpu s', 'certs', 'poses', 'words', 'matches decode.log'), rows)
        print(f"decode.log plugin table reproduced: {'yes, every row' if log and not bad else 'NO ' + str(bad)}\n")
    print('Side by side:\n')
    rows = []
    for p in plugins:
        row = [p]
        for r in runs:
            v = r['plugins'].get(p)
            row += [v[0], f"{v[1]:.1f}", v[2]] if v else ['', '', '']
        rows.append(row)
    table(['plugin'] + [f"{n} {x}" for n in names for x in ('jobs', 'cpu', 'certs')], rows)

    print('## 5. The colour lane\n')
    print('CalibrateAdopted reasons (reason, adopted):\n')
    keys = sorted(set().union(*(r['reasons'] for r in runs)), key=str)
    table(['reason', 'adopted'] + names, [[k[0], k[1]] + [r['reasons'].get(k, 0) for r in runs] for k in keys])
    if any(r['pooled'] for r in runs):
        print("The pooled context's CalibrateAdopted (pool, reason, adopted), counted apart, paired with no lane:\n")
        keys = sorted(set().union(*(r['pooled'] for r in runs)), key=str)
        table(['pool', 'reason', 'adopted'] + names,
              [[k[0], k[1], k[2]] + [r['pooled'].get(k, 0) for r in runs] for k in keys])
    for r in runs:
        print(f"### {r['name']}\n")
        rows = []
        for lane in sorted(r['fires']):
            fs = r['fires'][lane]
            by = collections.Counter(f['reason'] for f in fs)
            rows.append(('/'.join(str(x) for x in lane), len(fs),
                         sum(f['reason'] in FITS for f in fs),
                         ', '.join(f"{k} {v}" for k, v in sorted(by.items(), key=str)),
                         sum(f['cost'] >= REFIT_PRICE for f in fs),
                         sum(f['reason'] in FITS and f['cost'] >= REFIT_PRICE for f in fs),
                         sum(1 for f in fs if (f['reason'] or '').endswith('_growth')),
                         f"{sum(f['cpu'] for f in fs):.2f}"))
        table(('lane capture/level/page', 'fires', 'fits', 'by reason', 'refit-priced fires (cost >= 160)',
               'refit-priced fits', 'growth fits', 'lane cpu s'), rows)
        rows = []
        for lane in sorted(r['fires']):
            k = 0
            for i, f in enumerate(r['fires'][lane]):
                if f['reason'] not in FITS:
                    continue
                k += 1
                rows.append(('/'.join(str(x) for x in lane), k, i + 1, f['reason'], f['cost'],
                             f"{f['cpu']:.2f}", f['lane_placed'], f['placed'],
                             f"{f['certs'].get('hi', 0)} / {f['certs'].get('lo', 0)}", f"{f['cum']:.0f}"))
        table(('lane', 'fit #', 'fire #', 'reason', 'cost', 'cpu s', "lane-page placements at the fire's end",
               'all placements', 'certs hi / lo before', 'cum cpu s (incl. this job)'), rows)

    print('## 6. Spatial: certified tile-streams\n')
    ntx = max(r['open']['tiles_yx'][1] for r in runs)
    nty = max(r['open']['tiles_yx'][0] for r in runs)
    pages = sorted(set(k[0] for r in runs for k in r['cells']))
    def count(r, sel):
        return collections.Counter(k[3] for k in r['cells'] if sel(k))
    for pg in pages:
        if len(pages) > 1:
            print(f"### page {pg}\n")
        rows = []
        for tx in range(ntx):
            row = [tx]
            for r in runs:
                c = count(r, lambda k: k[0] == pg and k[2] == tx)
                row += [c.get('hi', 0), c.get('lo', 0)]
            rows.append(row)
        table(['tx'] + [f"{n} {s}" for n in names for s in ('hi', 'lo')], rows)
        rows = []
        for label, cols in bands_of(runs[0]['open']):
            row = [label]
            for r in runs:
                cs = [tx for tx in cols if tx < r['open']['tiles_yx'][1]]
                cap = len(cs) * r['open']['tiles_yx'][0] * 2
                c = count(r, lambda k: k[0] == pg and k[2] in cs)
                tot = c.get('hi', 0) + c.get('lo', 0)
                row += [hl(c), f"{tot} / {cap} = {100 * tot / cap:.1f} %" if cap else '']
            rows.append(row)
        table(['tile columns'] + [f"{n} {s}" for n in names for s in ('hi / lo / total', 'of tile-streams')], rows)
        rows = []
        for y0 in range(0, nty, ROW_BAND):
            y1 = min(y0 + ROW_BAND, nty) - 1
            row = [f"{y0}-{y1}"]
            for r in runs:
                c = count(r, lambda k: k[0] == pg and y0 <= k[1] <= y1)
                cap = (y1 - y0 + 1) * r['open']['tiles_yx'][1] * 2
                tot = c.get('hi', 0) + c.get('lo', 0)
                row += [hl(c), f"{100 * tot / cap:.1f} %"]
            rows.append(row)
        table(['ty'] + [f"{n} {s}" for n in names for s in ('hi / lo / total', 'of tile-streams')], rows)

    print('## 7. The close\n')
    rows = []
    for r in runs:
        fc = r['first_close']; d = r['at_done']
        rows.append((r['name'], fc[0] if fc else '', fc[1] if fc else '', fc[2] if fc else '',
                     fc[3] if fc else '', f"{fc[4]:.0f}" if fc else '',
                     hl(d[0]) if d else '', d[1] if d else '', f"{d[2]:.0f}" if d else '',
                     (r['done'] or {}).get('certified')))
    table(('run', 'first non-open CloseCheck', 'its certified', 'its symbols_used', 'placements then',
           'cum cpu s then', 'certs at RunDone hi / lo / total', 'placements', 'cum cpu s',
           'RunDone.certified'), rows)

    print('## 8. The page field: FieldSolved events (cumulative cpu s, placements, certificates then)\n')
    for r in runs:
        print(f"### {r['name']}: {len(r['solves'])} solves\n")
        table(('solve #', 'cum cpu s', 'placements', 'certified'),
              [(i + 1, f"{s[0]:.1f}", s[1], s[2]) for i, s in enumerate(r['solves'])])

    print("## 9. Switches (PluginSwitched: what is off after the switch, and the certificates per plugin minted in each window)\n")
    for r in runs:
        sw = r['switches']
        if not sw:
            print(f"### {r['name']}: no PluginSwitched event\n")
            continue
        print(f"### {r['name']}: {len(sw)} switches\n")
        table(('switch #', 'cause', 'cum cpu s', 'placements', 'certified', 'jobs', 'off after the switch'),
              [(i + 1, s['cause'], f"{s['cum']:.1f}", s['placed'], s['certs'], s['jobs'],
                ', '.join(s['off']) or '(none)') for i, s in enumerate(sw)])
        snaps = [dict()] + [s['snap'] for s in sw] + [r['plug_certs_end']]
        marks = ['start'] + [f"switch {i + 1} ({s['cum']:.0f} s)" for i, s in enumerate(sw)] + ['end']
        plugs = [p for p in sorted(r['plug_certs_end']) if r['plug_certs_end'][p]]
        rows = []
        for i in range(len(snaps) - 1):
            a, b = snaps[i], snaps[i + 1]
            rows.append([f"{marks[i]} to {marks[i + 1]}"] + [b.get(p, 0) - a.get(p, 0) for p in plugs])
        table(['window'] + plugs, rows)


if __name__ == '__main__':
    main()
