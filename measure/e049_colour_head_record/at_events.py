"""Run A: certificates by minting lane and plane minted before given event indices.  usage: at_events.py <tag> idx..."""
import pickle, sys, os, collections
D = os.path.dirname(os.path.abspath(__file__))
d = pickle.load(open(D + '/parsed_%s.pkl' % sys.argv[1], 'rb'))
for a in sys.argv[2:]:
    x = int(a); c = collections.Counter((m['lane'], k[3]) for k, m in d['minted'].items() if m['idx'] < x)
    print('| before event %d | ' % x + ' | '.join(str(c[(L, s)]) for L in (0, 1, 2) for s in 'CMY') + ' |')
