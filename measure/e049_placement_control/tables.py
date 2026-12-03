"""tables.py: the placement outcomes of receiver runs, from their records.

    PYTHONPATH=src:. env/bin/python -m measure.e049_placement_control.tables RUN_DIR [RUN_DIR ...] --out T.md --json T.json

Reads each run folder's `events.jsonl` (streamed line by line: CaptureOpen, WorkerSeated,
PoseCommitted, WindowSettled, JobDone, Contradiction, RunDone), `report.json`, `argv` and `tree`, and writes one
table per run with one row per capture, and one comparison table over all captures of all runs.
No number is typed: every cell comes from the files.

Columns: planned = distinct place subjects seated (capture, level, region, extent), the children of
quartered windows included; placed = distinct windows with an accepted PoseCommitted; share =
placed / planned; by level in the order of CaptureOpen's `levels_ppc` (the last is the native
level); routes = the route string of the accepted commit (chain, word, correlation); word locks =
placed by the word route; settled = WindowSettled events by state (one per rung refusal, so more
than one per window); place jobs, cpu and poses from JobDone of the place plugin, cross-checked
against report.json's scheduler row; mismatch = the accepted commits' `mismatch` (median, p90);
wall = report.json's file time less argv's; cap = the line the runner wrote when it stopped the
decode, if any. A capture is named by the basename of the argv argument at its ordinal.

contradictions = the `Contradiction` events of the capture (`plugins/contradiction.py` `check`, the
address-word alarm of ruling D1, 2026-09-04: one event per standing neighbour that an adopted
WORD-routed placement disagrees with by a whole cell or a page; chain placements never raise it),
cross-checked per run against report.json's `contradictions` total. The event and that report key
shipped together (eb85bee9, 2026-09-04); a run whose report.json carries no `contradictions` key and
whose journal holds no such event predates the alarm or lost its report, and its column says so
(`CONTRADICTIONS_UNKNOWN`), never 0.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import time
from collections import Counter, defaultdict

IMAGE_SUFFIXES = ('.tiff', '.tif', '.png', '.pgm', '.jpg', '.jpeg', '.jxl')
#: The event the address-word alarm writes into events.jsonl: `type(event).__name__` of
#: `data.Contradiction` (diag/report.py `_event_dict`; test_h3_contradiction's events-file round trip).
CONTRADICTION_EVENT = 'Contradiction'
#: The report.json key of the run's contradiction total (diag/report.py `build_report`).
CONTRADICTIONS_REPORT_KEY = 'contradictions'
#: What a contradictions cell says when the record cannot tell (no report key, no event).
CONTRADICTIONS_UNKNOWN = 'not in this record'


def stream(path):
    with open(path, 'rb') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except ValueError:
                continue


def argv_captures(argv_text: str) -> list[str]:
    """The positional image arguments of the decode's argv, in order."""
    out = []
    for token in argv_text.split():
        if token.lower().endswith(IMAGE_SUFFIXES):
            out.append(os.path.basename(token))
    return out


def percentile(values, q):
    if not values:
        return None
    ordered = sorted(values)
    k = (len(ordered) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (k - lo)


def analyse(run_dir: str) -> dict:
    run_dir = run_dir.rstrip('/')
    out: dict = {'run_dir': run_dir, 'captures': {}}
    argv_path, events_path = os.path.join(run_dir, 'argv'), os.path.join(run_dir, 'events.jsonl')
    report_path, tree_path = os.path.join(run_dir, 'report.json'), os.path.join(run_dir, 'tree')
    argv_text = open(argv_path).read() if os.path.exists(argv_path) else ''
    names = argv_captures(argv_text)
    out['argv'] = argv_text.strip()
    out['tree'] = open(tree_path).read().split('\n')[0].strip() if os.path.exists(tree_path) else None
    out['workers'] = None
    tokens = argv_text.split()
    if '--workers' in tokens:
        out['workers'] = int(tokens[tokens.index('--workers') + 1])
    if os.path.exists(argv_path) and os.path.exists(report_path):
        out['wall_s'] = os.path.getmtime(report_path) - os.path.getmtime(argv_path)
    else:
        out['wall_s'] = None
    caps: dict[str, dict] = {}

    def cap(cid):
        if cid not in caps:
            caps[cid] = dict(id=cid, name=None, dpi=None, levels_ppc=None, ordinal=None,
                             planned=defaultdict(set), placed=defaultdict(dict), routes=Counter(),
                             settled=Counter(), place_jobs=0, place_cpu_s=0.0, place_poses=0,
                             place_words=0, mismatch=[], seats=0, contradictions=0,
                             contradiction_routes=Counter())
        return caps[cid]

    run_done = None
    n_contradiction_events = 0
    if os.path.exists(events_path):
        for ev in stream(events_path):
            kind = ev.get('type')
            if kind == 'CaptureOpen':
                c = cap(ev['capture'])
                c['dpi'] = ev.get('dpi'); c['levels_ppc'] = ev.get('levels_ppc'); c['ordinal'] = ev.get('ordinal')
                if c['ordinal'] is not None and c['ordinal'] < len(names):
                    c['name'] = names[c['ordinal']]
            elif kind == 'WorkerSeated':
                if ev.get('plugin') != 'place':
                    continue
                subject = ev.get('subject')
                if not isinstance(subject, list) or len(subject) < 4:
                    continue
                c = cap(subject[0])
                c['seats'] += 1
                c['planned'][int(subject[1])].add((int(subject[2]), tuple(subject[3])))
            elif kind == 'PoseCommitted':
                if not ev.get('accepted', False):
                    continue
                c = cap(ev['capture'])
                level = int(ev.get('level_index', ev.get('level', -1)))
                key = (int(ev.get('region_index', ev.get('region', 0))), tuple(ev['extent_cells']))
                if key in c['placed'][level]:
                    continue
                c['placed'][level][key] = ev.get('route')
                c['routes'][(level, ev.get('route'))] += 1
                if ev.get('mismatch') is not None:
                    c['mismatch'].append(float(ev['mismatch']))
            elif kind == 'WindowSettled':
                cap(ev['capture'])['settled'][ev.get('state')] += 1
            elif kind == CONTRADICTION_EVENT:
                c = cap(ev['capture'])
                c['contradictions'] += 1
                c['contradiction_routes'][f"{ev.get('route')}|{ev.get('standing_route')}"] += 1
                n_contradiction_events += 1
            elif kind == 'JobDone':
                if ev.get('plugin') != 'place':
                    continue
                subject = ev.get('subject')
                cid = subject[0] if isinstance(subject, list) and subject else None
                if cid is None:
                    continue
                c = cap(cid)
                c['place_jobs'] += 1
                c['place_cpu_s'] += float(ev.get('cpu_s', 0.0))
                c['place_poses'] += int(ev.get('n_poses', 0))
                c['place_words'] += int(ev.get('n_words', 0))
            elif kind == 'RunDone':
                run_done = dict(status=ev.get('status'), certified=ev.get('certified'))
    out['run_done'] = run_done
    report = json.load(open(report_path)) if os.path.exists(report_path) else None
    out['report_run_done'] = report.get('run_done') if report else None
    place_row = None
    if report:
        plugins = report.get('scheduler', {}).get('plugins')
        rows = plugins.values() if isinstance(plugins, dict) else (plugins or [])
        for row in rows:
            if isinstance(row, dict) and row.get('name', row.get('plugin')) == 'place':
                place_row = row
        if place_row is None and isinstance(plugins, dict) and 'place' in plugins:
            place_row = plugins['place']
    out['report_place'] = place_row
    report_contradictions = report.get(CONTRADICTIONS_REPORT_KEY) if report else None
    known = report_contradictions is not None or n_contradiction_events > 0
    out['contradictions'] = dict(
        known=known, events=n_contradiction_events if known else CONTRADICTIONS_UNKNOWN,
        report=report_contradictions if report_contradictions is not None else CONTRADICTIONS_UNKNOWN,
        agree=(report_contradictions == n_contradiction_events) if report_contradictions is not None else None)
    for cid, c in caps.items():
        levels = sorted(set(c['planned']) | set(c['placed']))
        planned = {lv: len(c['planned'][lv]) for lv in levels}
        placed = {lv: len(c['placed'][lv]) for lv in levels}
        n_planned, n_placed = sum(planned.values()), sum(placed.values())
        out['captures'][cid] = dict(
            name=c['name'], id=cid[:12], dpi=c['dpi'], levels_ppc=c['levels_ppc'], ordinal=c['ordinal'],
            planned=n_planned, placed=n_placed, share=(n_placed / n_planned if n_planned else None),
            planned_by_level=planned, placed_by_level=placed,
            share_by_level={lv: (placed[lv] / planned[lv] if planned[lv] else None) for lv in levels},
            routes={f'L{lv}:{route}': n for (lv, route), n in sorted(c['routes'].items(), key=lambda kv: (kv[0][0], str(kv[0][1])))},
            word_locks=sum(n for (lv, route), n in c['routes'].items() if route == 'word'),
            settled=dict(c['settled'].most_common()),
            place_seats=c['seats'], place_jobs=c['place_jobs'], place_cpu_s=c['place_cpu_s'],
            place_poses=c['place_poses'], place_words=c['place_words'],
            jobs_per_placed=(c['place_jobs'] / n_placed if n_placed else None),
            mismatch_median=(statistics.median(c['mismatch']) if c['mismatch'] else None),
            mismatch_p90=percentile(c['mismatch'], 0.9), n_commits=len(c['mismatch']),
            contradictions=c['contradictions'] if known else CONTRADICTIONS_UNKNOWN,
            contradiction_routes=dict(c['contradiction_routes']) if known else CONTRADICTIONS_UNKNOWN)
    out['totals'] = dict(
        planned=sum(v['planned'] for v in out['captures'].values()),
        placed=sum(v['placed'] for v in out['captures'].values()),
        place_jobs=sum(v['place_jobs'] for v in out['captures'].values()),
        place_cpu_s=sum(v['place_cpu_s'] for v in out['captures'].values()),
        place_poses=sum(v['place_poses'] for v in out['captures'].values()))
    return out


def fmt(value, digits=3):
    if value is None:
        return '-'
    if isinstance(value, float):
        return f'{value:.{digits}f}'
    return str(value)


def pct(value):
    return '-' if value is None else f'{100 * value:.1f} %'


def hms(seconds):
    if seconds is None:
        return '-'
    seconds = int(round(seconds))
    return f'{seconds // 3600}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}'


def contradiction_cell(c: dict) -> str:
    """The count, with its route pairs (word|standing route) when there are any."""
    n = c['contradictions']
    if not isinstance(n, int) or not n:
        return str(n)
    return f"{n} ({', '.join(f'{k} {v}' for k, v in sorted(c['contradiction_routes'].items()))})"


def run_table(result: dict) -> list[str]:
    lines = [f"## {result['run_dir']}", '',
             f"tree `{result['tree']}`; workers {result['workers']}; wall {hms(result['wall_s'])}; "
             f"run_done {json.dumps(result['report_run_done'] or result['run_done'])}; "
             f"report place row {json.dumps(result['report_place'])}; "
             f"events place jobs {result['totals']['place_jobs']}, cpu {result['totals']['place_cpu_s']:.0f} s, "
             f"poses {result['totals']['place_poses']}; contradictions: events "
             f"{result['contradictions']['events']}, report.json {result['contradictions']['report']}.", '',
             '| capture | dpi | levels ppc | planned (by level) | placed (by level) | share (by level) | word locks | routes | settled states | place jobs | cpu s | jobs per placed | mismatch median / p90 | contradictions |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for cid, c in sorted(result['captures'].items(), key=lambda kv: (kv[1]['ordinal'] if kv[1]['ordinal'] is not None else 1e9)):
        lv = sorted(c['planned_by_level'])
        lines.append('| ' + ' | '.join([
            f"{c['name'] or '?'} ({c['id']})", fmt(c['dpi']), ','.join(c['levels_ppc'] or []),
            f"{c['planned']} ({'/'.join(str(c['planned_by_level'][k]) for k in lv)})",
            f"{c['placed']} ({'/'.join(str(c['placed_by_level'][k]) for k in lv)})",
            f"{pct(c['share'])} ({'/'.join(pct(c['share_by_level'][k]).replace(' %', '') for k in lv)})",
            str(c['word_locks']), ', '.join(f'{k} {v}' for k, v in c['routes'].items()) or '-',
            ', '.join(f'{k} {v}' for k, v in list(c['settled'].items())[:6]) or '-',
            str(c['place_jobs']), f"{c['place_cpu_s']:.0f}", fmt(c['jobs_per_placed'], 1),
            f"{fmt(c['mismatch_median'])} / {fmt(c['mismatch_p90'])}", contradiction_cell(c)]) + ' |')
    return lines


def comparison(results: list[dict]) -> list[str]:
    lines = ['## Every capture of every run', '',
             '| run | capture | tree | dpi | planned | placed | share | share by level | word locks | place jobs | jobs per placed | mismatch median | contradictions | wall |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in results:
        for cid, c in sorted(r['captures'].items(), key=lambda kv: (kv[1]['ordinal'] if kv[1]['ordinal'] is not None else 1e9)):
            lv = sorted(c['planned_by_level'])
            lines.append('| ' + ' | '.join([
                os.path.basename(r['run_dir']), c['name'] or '?', (r['tree'] or '-')[:24], fmt(c['dpi']),
                str(c['planned']), str(c['placed']), pct(c['share']),
                '/'.join(pct(c['share_by_level'][k]).replace(' %', '') for k in lv),
                str(c['word_locks']), str(c['place_jobs']), fmt(c['jobs_per_placed'], 1),
                fmt(c['mismatch_median']), contradiction_cell(c), hms(r['wall_s'])]) + ' |')
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('runs', nargs='+')
    ap.add_argument('--out', required=True)
    ap.add_argument('--json', required=True)
    a = ap.parse_args()
    results = []
    for run in a.runs:
        t0 = time.time()
        result = analyse(run)
        result['analysed_in_s'] = time.time() - t0
        results.append(result)
        print(f"{run}: {len(result['captures'])} captures, planned {result['totals']['planned']}, "
              f"placed {result['totals']['placed']}, place jobs {result['totals']['place_jobs']}, "
              f"contradictions {result['contradictions']['events']} (report.json "
              f"{result['contradictions']['report']}), {result['analysed_in_s']:.0f} s", flush=True)
    lines = ['# Placement outcomes', '', f'Written by `measure/e049_placement_control/tables.py` on '
             f'{time.strftime("%Y-%m-%d %H:%M %Z")} from the run records named below.', '']
    for result in results:
        lines += run_table(result) + ['']
    lines += comparison(results) + ['']
    with open(a.out, 'w') as handle:
        handle.write('\n'.join(lines))
    with open(a.json, 'w') as handle:
        json.dump(results, handle, indent=1, default=str)
    print(f'wrote {a.out} and {a.json}')


if __name__ == '__main__':
    main()
