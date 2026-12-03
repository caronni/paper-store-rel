"""Print events a..b (0-based line indices, inclusive) of a run, abridged.  usage: span.py <run> a b"""
import json, sys
R = 'scratch/e049-placement/'
run, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for n, l in enumerate(open(R + run + '/events.jsonl')):
    if n < a: continue
    if n > b: break
    e = json.loads(l); t = e['type']; s = e.get('subject')
    if isinstance(s, list): s = [x[:6] if isinstance(x, str) and len(x) > 20 else x for x in s]
    if t == 'TileOutcome': d = '%s %s %s %s' % (e['ty'], e['tx'], e['stream_id'], e['result'])
    elif t == 'JobDone': d = '%s %s c%s %.3f poses %s' % (e['plugin'], s, e['cost'], e['cpu_s'], e['n_poses'])
    elif t == 'WorkerSeated': d = '%s %s %s c%s' % (e['plugin'], s, e['stage'], e['cost'])
    elif t == 'WorkerRetired': d = '%s %s %s' % (e['plugin'], s, e['cause'])
    elif t == 'PoseCommitted': d = 'L%s %s' % (e['level_index'], e['extent_cells'])
    elif t == 'WindowSettled': d = 'L%s %s %s' % (e['level_index'], e['extent_cells'], e['state'])
    elif t == 'CalibrateAdopted': d = '%s %s' % (e['pool_id'], e['reason'])
    else: d = ''
    print(n, t, d)
