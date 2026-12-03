"""Item 5, second estimator (inferred): each lane window is assigned to the colour fire (committed after it)
whose merge seated the most of its interior tiles (earliest on ties); per-fire window counts, split by fire kind.
usage: assign.py <tag>..."""
import pickle, sys, os, collections, statistics as st
D = os.path.dirname(os.path.abspath(__file__)); T = 64
for tag in sys.argv[1:]:
    d = pickle.load(open(D + '/parsed_%s.pkl' % tag, 'rb'))
    for L in (0, 1, 2):
        fs = [f for f in d['fires'] if f['lane'] == L]
        if not fs: continue
        seats = [{(s[0], s[1], s[2]) for s in f['seats']} for f in fs]
        cnt = collections.Counter(); un = 0
        for p in (p for p in d['poses'] if p['level'] == L):
            oy, ox = p['origin']; h, w = p['shape']
            full = {(p['page'], ty, tx) for ty in range(-(-oy // T), (oy + h) // T) for tx in range(-(-ox // T), (ox + w) // T) if 0 <= ty < 52 and 0 <= tx < 36}
            best = max(((len(full & seats[k]), -k) for k, f in enumerate(fs) if f['idx'] > p['idx']), default=(0, 0))
            if best[0] == 0: un += 1
            else: cnt[-best[1]] += 1
        def dist(ks):
            v = [cnt[k] for k in ks]
            return '%d fires, windows min/median/mean/max %d/%g/%.2f/%d, sum %d' % (len(v), min(v), st.median(v), st.mean(v), max(v), sum(v)) if v else '-'
        fit = [k for k, f in enumerate(fs) if f['cost'] < 160 and not f['reason'].startswith('assembled')]
        asm = [k for k, f in enumerate(fs) if f['reason'].startswith('assembled')]
        ref = [k for k, f in enumerate(fs) if f['cost'] >= 160]
        print(tag, 'lane', L, '| first fit:', [cnt[k] for k in fit], '| assembly:', dist(asm), '| refit-priced:', [cnt[k] for k in ref],
              '| windows never assigned:', un, 'of', sum(1 for p in d['poses'] if p['level'] == L))
