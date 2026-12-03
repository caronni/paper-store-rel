import numpy as np
from holo.receiver.format import identity
from holo.receiver.plugins import color_model
from holo.receiver.plugins.color_region_head import deterministic_fit_split
from holo.receiver.lib import geometry as g
row = identity.resolve_format_ref('1i300-cmy8-r0775x0850x0700-p120-v1@52x36')
geo = identity.build_site_geometry(row)
for page in (6,7):
    fs=[];hs=[];fi=[];hi=[];W=[];CM=[];D=[]
    for y0 in g.window_starts(row.cells_yx[0]):
        for x0 in g.window_starts(row.cells_yx[1]):
            yy,xx = np.mgrid[y0:y0+200, x0:x0+200]
            cells = np.stack([yy.ravel(), xx.ravel()],1)
            st, kd = color_model.reference_states(row, geo, page, cells)
            k = st>=0
            keys = np.concatenate([np.full((k.sum(),1),page), cells[k]],1)
            search = deterministic_fit_split(st[k], keys)
            interior = ((cells[:,0]>y0)&(cells[:,0]<y0+199)&(cells[:,1]>x0)&(cells[:,1]<x0+199))[k]
            s=st[k]
            W.append((s==0).sum()); CM.append((s==3).sum()); D.append((kd==1).sum())
            for r in (1,2,4,5,6,7):
                fs.append(((s==r)&search).sum()); hs.append(((s==r)&~search).sum())
                fi.append(((s==r)&search&interior).sum()); hi.append(((s==r)&~search&interior).sum())
    fs,hs,fi,hi=map(np.array,(fs,hs,fi,hi))
    print('page',page,'W',min(W),max(W),'CM',min(CM),max(CM),'dust',min(D),max(D))
    print(' rare fit',fs.min(),fs.max(),'p5-p95',np.percentile(fs,[5,95]),' held',hs.min(),hs.max(),np.percentile(hs,[5,95]))
    print(' interior fit<20 frac',(fi<20).mean(),' >=20 frac',(fi>=20).mean(),' held<10 frac',(hi<10).mean())
