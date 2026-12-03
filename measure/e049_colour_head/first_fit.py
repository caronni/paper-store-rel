"""Per run and lane: the color fires in order (the CalibrateAdopted
reason, which precedes its JobDone; cpu; cost), with the number of
windows committed in that lane and the certificates minted before each."""
import json, collections
R = 'scratch/e049-placement/'
for run in ['run-p7-unrepaired-2400-steps-1ad387ee.76787',
            'run-p7-unrepaired-2400-steps-3b62faf9.94812']:
    placed = collections.Counter(); certs = collections.Counter(); poses = 0
    seen = collections.defaultdict(list); reason = None
    for line in open(R + run + '/events.jsonl'):
        e = json.loads(line); t = e['type']
        if t == 'PoseCommitted':
            placed[e['level_index']] += 1; poses += 1
        elif t == 'TileOutcome' and e['result'] == 'certified':
            certs[e['stream_id']] += 1
        elif t == 'CalibrateAdopted':
            reason = e['reason']
        elif t == 'JobDone' and e['plugin'] == 'color':
            lvl = e['subject'][1]
            seen[lvl].append((reason, e['cpu_s'], e['cost'], placed[lvl],
                              dict(certs), poses))
        if poses > 453:
            break
    print('==', run)
    for lvl in sorted(seen):
        rows = seen[lvl]
        print(' lane', lvl, 'fires', len(rows), 'total cpu %.1f' % sum(r[1] for r in rows))
        for r in rows[:5]:
            print('   ', r[0], 'cpu %.2f cost %s lane-windows %s certs %s poses %s' % r[1:])
