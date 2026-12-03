import numpy as np
from holo.receiver.format import identity
from holo.receiver.plugins import color_model
from holo.receiver.plugins.color_region_head import deterministic_fit_split
from holo.receiver.lib import geometry as g
row = identity.resolve_format_ref('1i300-cmy8-r0775x0850x0700-p120-v1@52x36')
geo = identity.build_site_geometry(row)
print('family', row.family, 'tiles', row.tiles_yx, 'cells', row.cells_yx, 'payload', row.payload_cells)
print('word', geo.word_cells_yx.shape, 'dust', geo.extra_cells_yx.shape)
print('starts', len(g.window_starts(row.cells_yx[0])), len(g.window_starts(row.cells_yx[1])))
page = 0
for (y0,x0) in [(0,0),(640,640),(1280,0),(160,160)]:
    yy,xx = np.mgrid[y0:y0+200, x0:x0+200]
    cells = np.stack([yy.ravel(), xx.ravel()],1)
    for page in (0,6):
        st, kd = color_model.reference_states(row, geo, page, cells)
        k = st>=0
        keys = np.concatenate([np.full((k.sum(),1),page), cells[k]],1)
        search = deterministic_fit_split(st[k], keys)
        out = []
        for s in range(8):
            m = st[k]==s
            out.append((s, int(m.sum()), int((m&search).sum()), int((m&~search).sum())))
        nW = int((kd==0).sum()); nD=int((kd==1).sum())
        # interior (complete neighbourhood) within window
        interior = (cells[:,0]>y0)&(cells[:,0]<y0+199)&(cells[:,1]>x0)&(cells[:,1]<x0+199)
        ints = [(s,int(((st==s)&interior)[k][search].sum()) if False else int(((st[k]==s)&interior[k]&search).sum()), int(((st[k]==s)&interior[k]&~search).sum())) for s in range(8)]
        print((y0,x0), 'page', page, 'known', int(k.sum()), 'word', nW, 'dust', nD)
        print('  state,total,search,held', out)
        print('  interior search/held', ints)
        print('  shrink', [round(min(1,5/c[2]),3) if c[2] else None for c in out])
