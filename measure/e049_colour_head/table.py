"""The per-window table: bit error (C/M/Y) of the ten test windows for
E1 (lane fitted on the ten: tree A on A's placements, tree B on B's,
tree B on A's) and E2 (each run's own first-fit head applied by
assembly: A's first seven windows, B's first window), plus the max
point shift between A's and B's placements of the window."""
import sys, pickle
import numpy as np
sys.path.insert(0, 'scratch/bisect-read')
from score import score
SP = sys.argv[1]
e1a = pickle.load(open(SP + '/e1_treeA.pkl', 'rb'))
e1b = pickle.load(open(SP + '/e1_treeB.pkl', 'rb'))
e2b = pickle.load(open(SP + '/e2_treeB.pkl', 'rb'))
cols = [('E1 treeA/plA', e1a['E1_geomA']['fit']), ('E1 treeB/plB', e1b['E1_geomB']['fit']),
        ('E1 treeB/plA', e1b['E1_geomA']['fit']),
        ('E2 A-head(7)/plA', e2b['E2_fitA_n7_geomA']['test']),
        ('E2 B-head(1)/plB', e2b['E2_fitB_n1_geomB']['test']),
        ('E2 B-head(1)/plA', e2b['E2_fitB_n1_geomA']['test']),
        ('E2 B-lane(7)/plB', e2b['E2_fitB_n7_geomB']['test'])]
print('| window (l1 extent) | dpts A-B px max/med | ' + ' | '.join(c[0] for c in cols) + ' |')
print('|---|---|' + '---|' * len(cols))
for w in e1a['E1_geomA']['fit']:
    pa = e1a['E1_geomA']['fit'][w]; pb = e1b['E1_geomB']['fit'][w]
    # points of the same page cells
    ia = {tuple(c): i for i, c in enumerate(pa['page_cells'])}
    pairs = [(ia[tuple(c)], j) for j, c in enumerate(pb['page_cells']) if tuple(c) in ia]
    d = np.hypot(*(pa['points'][[p[0] for p in pairs]] - pb['points'][[p[1] for p in pairs]]).T)
    cells = []
    for _n, part in cols:
        s = score(part[w]['ev'])
        cells.append('%.3f/%.3f/%.3f' % tuple(s['err']))
    print(f'| {w[3]} | {d.max():.2f}/{np.median(d):.2f} | ' + ' | '.join(cells) + ' |')
