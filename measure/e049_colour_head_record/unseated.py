"""For a lane's first colour fire: the footprint tiles of windows 1..n (lane commit order)
that got no tiles.scan seat, with the planes certified on them before the fire.
usage: unseated.py <tag> <lane> <n>"""
import pickle, sys, os
D = os.path.dirname(os.path.abspath(__file__))
tag, L, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
d = pickle.load(open(D + '/parsed_%s.pkl' % tag, 'rb')); T = 64
f = [f for f in d['fires'] if f['lane'] == L][0]
seats = {(s[0], s[1], s[2]) for s in f['seats']}
prev = [p for p in d['poses'] if p['level'] == L and p['idx'] < f['idx']][:n]
fp = set()
for p in prev:
    oy, ox = p['origin']; h, w = p['shape']
    fp |= {(p['page'], ty, tx) for ty in range(oy // T, (oy + h - 1) // T + 1) for tx in range(ox // T, (ox + w - 1) // T + 1) if 0 <= ty < 52 and 0 <= tx < 36}
for t in sorted(fp - seats):
    planes = sorted(k[3] for k, m in d['minted'].items() if k[:3] == t and m['idx'] < f['idx'])
    print(tag, L, 'unseated', t, 'certified before the fire:', planes)
print(tag, L, 'footprint', len(fp), 'seated', len(fp & seats), 'seats total', len(seats))
