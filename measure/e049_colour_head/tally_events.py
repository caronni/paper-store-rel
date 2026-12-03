"""Tally both runs' events up to the N-th PoseCommitted: jobs per plugin
(and level), tile outcomes per source and result and stream, calibrate
reasons per pool.  Read-only on the run records."""
import json, sys, collections
N = int(sys.argv[1]) if len(sys.argv) > 1 else 453
R = 'scratch/e049-placement/'
for run in ['run-p7-unrepaired-2400-steps-1ad387ee.76787',
            'run-p7-unrepaired-2400-steps-3b62faf9.94812']:
    jobs = collections.Counter(); out = collections.Counter()
    cal = collections.Counter(); poses = 0; lv = collections.Counter()
    cert_stream = collections.Counter()
    for line in open(R + run + '/events.jsonl'):
        e = json.loads(line); t = e['type']
        if t == 'PoseCommitted':
            poses += 1; lv[e['level_index']] += 1
            if poses > N:
                break
        elif t == 'JobDone':
            s = e['subject']
            lvl = s[1] if isinstance(s, list) and len(s) > 1 else None
            jobs[(e['plugin'], lvl)] += 1
        elif t == 'TileOutcome':
            out[(e['source'], e['result'])] += 1
            if e['result'] == 'certified':
                cert_stream[e['stream_id']] += 1
        elif t == 'CalibrateAdopted':
            cal[(e['pool_id'], e['reason'], e['adopted'])] += 1
    print('==', run, 'poses', min(poses, N), dict(lv))
    print(' jobs', sorted(jobs.items(), key=str))
    print(' outcomes', sorted(out.items()))
    print(' certified by stream', dict(cert_stream))
    print(' calibrate', sorted(cal.items()))
