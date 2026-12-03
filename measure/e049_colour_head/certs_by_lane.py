"""Per run, up to the N-th placement: tile jobs and certificates by
plugin and lane level (JobDone subjects of tiles.* carry
(page, ty, tx, capture, level)), and certified tiles by tile row."""
import json, sys, collections
N = int(sys.argv[1]) if len(sys.argv) > 1 else 453
R = 'scratch/e049-placement/'
for run in ['run-p7-unrepaired-2400-steps-1ad387ee.76787',
            'run-p7-unrepaired-2400-steps-3b62faf9.94812']:
    jobs = collections.Counter(); certs = collections.Counter()
    rows = collections.Counter(); poses = 0
    for line in open(R + run + '/events.jsonl'):
        e = json.loads(line); t = e['type']
        if t == 'PoseCommitted':
            poses += 1
            if poses > N:
                break
        elif t == 'JobDone' and e['plugin'].startswith('tiles'):
            s = e['subject']
            key = (e['plugin'], s[4] if len(s) > 4 else None)
            jobs[key] += 1; certs[key] += e['n_certificates']
            if e['n_certificates']:
                rows[(s[4] if len(s) > 4 else None, s[1] // 8)] += e['n_certificates']
    print('==', run)
    for k in sorted(jobs, key=str):
        print('  ', k, 'jobs', jobs[k], 'certs', certs[k])
    print('   certs by (level, tile-row band of 8)', sorted(rows.items(), key=str))
