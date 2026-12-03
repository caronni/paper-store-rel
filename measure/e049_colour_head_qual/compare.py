"""Read qualification decodes off their records: for each run folder given,
the colour fires per lane (reason, cost, cpu, the lane's windows placed at
the fire, growth fits recognised as 'accepted' at the assembly price after
the lane's first fire), the certificates by plane at N placements, and the
cumulative cpu at those placements.  One pass over events.jsonl per run,
read only.  usage: compare.py <run-dir> [<run-dir> ...]"""
import json, sys, collections, pathlib

MARKS = (100, 200, 300, 453, 600, 798, 1000, 1200)


def read(run):
    placed = 0; placed_lane = collections.Counter(); certs = collections.Counter()
    cum = 0.0; reason = None; fires = collections.defaultdict(list)
    at = {}; stall = None
    for line in open(pathlib.Path(run) / 'events.jsonl'):
        e = json.loads(line); t = e['type']
        if t == 'PoseCommitted':
            placed += 1; placed_lane[e['level_index']] += 1
            if placed in MARKS:
                at[placed] = (dict(certs), cum)
        elif t == 'TileOutcome' and e['result'] == 'certified':
            certs[e['stream_id']] += 1
        elif t == 'CalibrateAdopted':
            reason = e['reason']
        elif t == 'JobDone':
            cum += float(e['cpu_s'])
            if e['plugin'] == 'color':
                lvl = e['subject'][1]
                fires[lvl].append((reason, e['cost'], float(e['cpu_s']), placed_lane[lvl], placed, dict(certs), cum))
    return dict(placed=placed, certs=dict(certs), cum=cum, fires=fires, at=at)


def cmy(c):
    return f"{c.get('C', 0)} / {c.get('M', 0)} / {c.get('Y', 0)}"


def main():
    for run in sys.argv[1:]:
        r = read(run)
        print(f"== {run}: {r['placed']} placements, certified {cmy(r['certs'])}, cpu {r['cum']:.0f} s")
        print("| placements | C / M / Y | cum cpu s |")
        print("|---|---|---|")
        for n in MARKS:
            if n in r['at']:
                c, cum = r['at'][n]
                print(f"| {n} | {cmy(c)} | {cum:.0f} |")
        print(f"| end ({r['placed']}) | {cmy(r['certs'])} | {r['cum']:.0f} |")
        for lvl in sorted(r['fires']):
            rows = r['fires'][lvl]
            fits = [x for x in rows if x[0] in ('accepted', 'pooled_head', 'accepted_growth', 'pooled_head_growth')]
            refits = [x for x in rows if x[1] >= 160]
            growth = [x for x in fits if x[0].endswith('_growth')]
            print(f"lane {lvl}: {len(rows)} fires, {len(fits)} fits ({len(growth)} growth at the assembly price, {len(refits)} refit-priced), "
                  f"colour cpu {sum(x[2] for x in rows):.1f} s")
            print("| fit # | reason | cost | cpu s | lane windows | all placements | C / M / Y before | cum cpu |")
            print("|---|---|---|---|---|---|---|---|")
            for i, x in enumerate(fits[:14]):
                print(f"| {i + 1} | {x[0]} | {x[1]} | {x[2]:.2f} | {x[3]} | {x[4]} | {cmy(x[5])} | {x[6]:.0f} |")


if __name__ == '__main__':
    main()
