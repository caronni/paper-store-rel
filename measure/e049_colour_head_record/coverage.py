"""Item 2 (inferred): the windows a colour fire covered, from the lane's
tiles.scan seats emitted in that fire's merge (a tile seat is born by the
fire's evidence rows) against the page footprints (page_origin_yx, shape_yx)
of the lane's windows committed before the fire's JobDone.
usage: coverage.py <tag> <lane> <fire-number (1-based)>"""
import pickle, sys, os, collections
D = os.path.dirname(os.path.abspath(__file__))
tag, L, k = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
d = pickle.load(open(D + '/parsed_%s.pkl' % tag, 'rb'))
T = 64
fs = [f for f in d['fires'] if f['lane'] == L]
if len(fs) < k:
    print(tag, 'lane', L, 'no fire', k); sys.exit(0)
f = fs[k - 1]
seats = {(s[0], s[1], s[2]) for s in f['seats']}
prev = [p for p in d['poses'] if p['level'] == L and p['idx'] < f['idx']]
print(tag, 'lane', L, 'fire', k, 'event', f['idx'], 'lane windows committed before', len(prev),
      'seats', len(seats), 'rot_k', collections.Counter(p['rot_k'] for p in prev), 'pages', collections.Counter(p['page'] for p in prev))
covered = []; explained = set(); cov_fp = set()
for j, p in enumerate(prev):
    oy, ox = p['origin']; h, w = p['shape']
    if p['rot_k'] % 2: h, w = w, h
    full = {(p['page'], ty, tx) for ty in range(-(-oy // T), (oy + h) // T) for tx in range(-(-ox // T), (ox + w) // T)
            if 0 <= ty < 52 and 0 <= tx < 36}
    part = {(p['page'], ty, tx) for ty in range(oy // T, (oy + h - 1) // T + 1) for tx in range(ox // T, (ox + w - 1) // T + 1)
            if 0 <= ty < 52 and 0 <= tx < 36}
    si = len(full & seats); sp = len(part & seats)
    if full and si == len(full):
        covered.append(j); explained |= part & seats; cov_fp |= part
    print('  #%d ev %d %s origin %s interior seated %d/%d footprint seated %d/%d%s' % (
        j + 1, p['idx'], p['wid'][2], p['origin'], si, len(full), sp, len(part), '  COVERED' if (full and si == len(full)) else (' (partial: neighbour overlap)' if sp else '')))
print('covered windows (every interior tile seated):', len(covered), 'ordinal in lane commit order', [c + 1 for c in covered],
      '| seats outside the covered footprints:', len(seats - cov_fp), '| covered-footprint tiles not seated:', len(cov_fp - seats))
