"""Items 4, 5, 7 from parsed_<tag>.pkl.  usage: totals.py <tag>..."""
import pickle, sys, os, collections, statistics as st
D = os.path.dirname(os.path.abspath(__file__))
CK = [100, 200, 300, 453, 600, 798, 1000, 1200]
def assembled(r): return r.startswith('assembled')
for tag in sys.argv[1:]:
    d = pickle.load(open(D + '/parsed_%s.pkl' % tag, 'rb'))
    T = d['total_cpu']; fires = d['fires']; npos_end = len(d['poses'])
    print('=== %s: %d placements, run cpu %.1f s (sum of JobDone cpu_s), %d colour fires' % (tag, npos_end, T, len(fires)))
    # item 5
    print('| lane | fires | fit at calibrate price (reason) | assembly fires | refit-priced | colour cpu s | mean | max | share of run cpu | windows per assembly fire (PoseCommitted between fires): min/median/mean/max | histogram 0/1/2-3/4-7/8-15/16+ |')
    print('|---|---|---|---|---|---|---|---|---|---|---|')
    allc = []
    for L in (0, 1, 2):
        fs = [f for f in fires if f['lane'] == L]
        if not fs: print('| %d | 0 |' % L); continue
        cal = collections.Counter(f['reason'] for f in fs if f['cost'] < 160 and not assembled(f['reason']))
        asm = [f for f in fs if assembled(f['reason'])]
        ref = [f for f in fs if f['cost'] >= 160]
        cpus = [f['cpu'] for f in fs]; allc += cpus
        # windows placed in the lane between the previous lane fire's JobDone and this one's
        wins = []
        for k, f in enumerate(fs):
            if assembled(f['reason']):
                prev = fs[k - 1]['placed'].get(L, 0) if k else 0
                wins.append(f['placed'].get(L, 0) - prev)
        h = [sum(1 for w in wins if lo <= w <= hi) for lo, hi in ((0, 0), (1, 1), (2, 3), (4, 7), (8, 15), (16, 10**9))]
        asm_r = collections.Counter(f['reason'] for f in asm)
        print('| %d | %d | %s | %d %s | %d | %.1f | %.3f | %.2f | %.4f | %s | %s |' % (
            L, len(fs), dict(cal), len(asm), dict(asm_r), len(ref), sum(cpus), st.mean(cpus), max(cpus), sum(cpus) / T,
            '%d/%g/%.2f/%d' % (min(wins), st.median(wins), st.mean(wins), max(wins)) if wins else '-', '/'.join(map(str, h))))
    print('| all | %d | | | | %.1f | %.3f | %.2f | %.4f | | |' % (len(allc), sum(allc), st.mean(allc), max(allc), sum(allc) / T))
    refs = [f for f in fires if f['cost'] >= 160]
    print('refit-priced fires:', [(f['lane'], f['cost'], f['npos'], f['idx']) for f in refs])
    # item 4
    mint = sorted(d['minted'].items(), key=lambda kv: kv[1]['order'])
    if refs:
        print('| lane | cost | event | placements (lane) | cpu_s | cum cpu before / share | certs C/M/Y minted: the 50 placements before (n-50, n] | the 50 placements after (n, n+50] | after the fire to the next refit-priced fire or run end |')
        print('|---|---|---|---|---|---|---|---|---|')
        ridx = sorted(f['idx'] for f in refs)
        for f in refs:
            n = f['npos']
            nxt = min([i for i in ridx if i > f['idx']] + [10**12])
            b = collections.Counter(m['stream'] if 0 else k[3] for k, m in mint if m['idx'] < f['idx'] and m['poses'] > n - 50)
            a = collections.Counter(k[3] for k, m in mint if m['idx'] > f['idx'] and m['poses'] <= n + 50)
            z = collections.Counter(k[3] for k, m in mint if f['idx'] < m['idx'] < nxt)
            fmt = lambda c: '%d/%d/%d' % (c['C'], c['M'], c['Y'])
            print('| %d | %d | %d | %d (%d) | %.1f | %.0f / %.3f | %s | %s | %s |' % (
                f['lane'], f['cost'], f['idx'], n, f['placed'].get(f['lane'], 0), f['cpu'], f['cum_cpu'], f['cum_cpu'] / T,
                fmt(b), fmt(a) if n + 1 <= npos_end else 'no placements after', fmt(z)))
    # item 7
    print('certs by lane and plane at N placements (mints with placements <= N):')
    print('| N | ' + ' | '.join('l%s %s' % (L, s) for L in (0, 1, 2) for s in 'CMY') + ' | other-lane | total C/M/Y |')
    print('|---' * 12 + '|')
    for N in CK:
        if N > npos_end: break
        c = collections.Counter((m['lane'], k[3]) for k, m in mint if m['poses'] <= N)
        oth = sum(v for (L, s), v in c.items() if L not in (0, 1, 2))
        tot = collections.Counter(k[3] for k, m in mint if m['poses'] <= N)
        print('| %d | ' % N + ' | '.join(str(c[(L, s)]) for L in (0, 1, 2) for s in 'CMY') + ' | %d | %d/%d/%d |' % (oth, tot['C'], tot['M'], tot['Y']))
    print('minting plugins:', dict(collections.Counter(m['plugin'] for k, m in mint)))
