"""Certificates minted between two event indices, by minting plugin, lane and plane.  usage: by_plugin.py <tag> a b"""
import pickle, sys, os, collections
D = os.path.dirname(os.path.abspath(__file__))
d = pickle.load(open(D + '/parsed_%s.pkl' % sys.argv[1], 'rb')); a, b = int(sys.argv[2]), int(sys.argv[3])
c = collections.Counter((m['plugin'], m['lane'], k[3]) for k, m in d['minted'].items() if a < m['idx'] < b)
for p in sorted({k[0] for k in c}):
    print(sys.argv[1], a, b, p, {L: '%d/%d/%d' % (c[(p, L, 'C')], c[(p, L, 'M')], c[(p, L, 'Y')]) for L in (0, 1, 2)})
