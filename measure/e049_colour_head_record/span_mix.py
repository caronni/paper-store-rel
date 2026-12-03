"""JobDone plugins (with lane) between the lane's first colour seat and its first colour JobDone,
split at the JobDone that carried the last covered window.  usage: span_mix.py <tag> <lane> <n_covered>"""
import pickle, sys, os, collections
D = os.path.dirname(os.path.abspath(__file__))
tag, L, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
d = pickle.load(open(D + '/parsed_%s.pkl' % tag, 'rb'))
f = [f for f in d['fires'] if f['lane'] == L][0]
lp = [p for p in d['poses'] if p['level'] == L]
first, last_cov = lp[0]['idx'], lp[n - 1]['idx']
js = [j for j in d['jobs'] if first < j[0] < f['idx']]
a = collections.Counter('%s/l%s' % (j[1], j[2]) for j in js if j[0] <= last_cov + 3)
b = collections.Counter('%s/l%s' % (j[1], j[2]) for j in js if j[0] > last_cov + 3)
print(tag, 'lane', L, 'first lane pose ev', first, 'last covered pose ev', last_cov, 'colour JobDone ev', f['idx'],
      '| jobs merged through the last covered window:', sum(a.values()), dict(a), '| after it, before the colour JobDone:', sum(b.values()), dict(b),
      '| cum cpu at first lane pose %.1f, at colour JobDone %.1f' % (lp[0]['cum_cpu'], f['cum_cpu']))
