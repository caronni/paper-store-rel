"""Run A: FieldSolved events, the placements' position in events and cpu at checkpoints,
and certs by minting lane between consecutive refit-priced fires.  usage: extra.py <tag> <run-dir>"""
import pickle, sys, os, json, collections
D = os.path.dirname(os.path.abspath(__file__))
R = 'scratch/e049-placement/'
tag, run = sys.argv[1], sys.argv[2]
d = pickle.load(open(D + '/parsed_%s.pkl' % tag, 'rb')); T = d['total_cpu']
for i, l in enumerate(open(R + run + '/events.jsonl')):
    if '"FieldSolved"' in l:
        e = json.loads(l); print('FieldSolved event', i, 'revision', e['revision'], 'converged', e['converged'], 'passes', e['passes'])
P = d['poses']
for N in (100, 200, 300, 453, 600, 700, 798, 799, 800, 900, 1000, 1100, 1200):
    if N <= len(P):
        p = P[N - 1]; print('placement %d: event %d, cum cpu %.0f s (%.3f of run)' % (N, p['idx'], p['cum_cpu'], p['cum_cpu'] / T))
refs = sorted((f for f in d['fires'] if f['cost'] >= 160), key=lambda f: f['idx'])
bounds = [f['idx'] for f in refs] + [10**12]
for k, f in enumerate(refs):
    c = collections.Counter((m['lane'], kk[3]) for kk, m in d['minted'].items() if bounds[k] < m['idx'] < bounds[k + 1])
    print('after lane %d cost %d (event %d) to event %s: by minting lane' % (f['lane'], f['cost'], f['idx'], bounds[k + 1] if bounds[k+1] < 10**12 else 'end'),
          {L: '%d/%d/%d' % (c[(L, 'C')], c[(L, 'M')], c[(L, 'Y')]) for L in (0, 1, 2)})
