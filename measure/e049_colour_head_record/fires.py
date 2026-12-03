"""Item 1: colour-fire timeline per run and lane from parsed_<tag>.pkl.
usage: fires.py <tag> [lane] [n_first] [n_after_refit]"""
import pickle, sys, os
D = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1]
d = pickle.load(open(D + '/parsed_%s.pkl' % tag, 'rb'))
lanes = [int(sys.argv[2])] if len(sys.argv) > 2 and sys.argv[2] != 'all' else [0, 1, 2]
nfirst = int(sys.argv[3]) if len(sys.argv) > 3 else 10
nafter = int(sys.argv[4]) if len(sys.argv) > 4 else 0
T = d['total_cpu']
for L in lanes:
    fs = [f for f in d['fires'] if f['lane'] == L]
    print('== %s lane %d: %d fires' % (tag, L, len(fs)))
    if not fs: continue
    first_refit = next((k for k, f in enumerate(fs) if f['cost'] >= 160), None)
    show = set(range(min(nfirst, len(fs))))
    for k, f in enumerate(fs):
        if f['cost'] >= 160: show.add(k)
    if first_refit is not None and nafter:
        show |= set(range(0, min(len(fs), first_refit + nafter + 1)))
    print('| # | event | reason | cost | cpu_s | cum cpu before (s) | share of run cpu | lane windows | all windows | certs C/M/Y before | new lane tile seats in merge |')
    print('|---|---|---|---|---|---|---|---|---|---|---|')
    for k in sorted(show):
        f = fs[k]; c = f['certs']
        print('| %d | %d | %s | %d | %.3f | %.1f | %.4f | %d | %d | %d/%d/%d | %d |' % (
            k + 1, f['idx'], f['reason'], f['cost'], f['cpu'], f['cum_cpu'], f['cum_cpu'] / T,
            f['placed'].get(L, 0), f['npos'], c.get('C', 0), c.get('M', 0), c.get('Y', 0), len(f['seats'])))
    print('first refit-priced fire:', None if first_refit is None else first_refit + 1)
