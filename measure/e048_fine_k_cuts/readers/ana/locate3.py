# locate chips of one capture in the uncut 600-dpi whole-sheet scan by FFT correlation (read-only)
import sys, json, numpy as np, collections, pickle
import scipy.fft as sfft
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
B='build/'
cap_ord=int(sys.argv[1]); regs=sys.argv[2]
rep=json.load(open(B+'fine-cmy-cuts-all3/rundir.41151/report.json'))
c=rep['capture_facts'][cap_ord]; sha=c['capture'][:12]; s=c['dpi']/600
cap=[np.load(B+f'fine-cmy-cuts-all3/rundir.41151/{sha}/l00-{ch}.npy',mmap_mode='r') for ch in 'rgb']
WH=[np.load(B+f'fine-cmy-cuts-600-whole/rundir.38437/ec43bc939aac/l00-{ch}.npy',mmap_mode='r') for ch in 'rgb']
Y0,X0=2050,1050; H=2860
Wc=np.stack([np.asarray(w[Y0:Y0+H,X0:X0+H],np.float32) for w in WH])
Wc-=Wc.mean(axis=(1,2),keepdims=True)
FW=sfft.rfft2(Wc,workers=3)
def minrect_angle(mask):
    pts=np.column_stack(np.nonzero(mask)).astype(float)
    hull=pts[ConvexHull(pts).vertices]; best=(np.inf,0)
    for i in range(len(hull)):
        e=hull[(i+1)%len(hull)]-hull[i]; n=np.hypot(*e)
        if n==0: continue
        u=e/n; v=np.array([-u[1],u[0]]); pu=hull@u; pv=hull@v
        a=(pu.max()-pu.min())*(pv.max()-pv.min())
        if a<best[0]: best=(a,np.degrees(np.arctan2(u[0],u[1])))
    return best[1]
out={}
R={r['region_index']:r for r in c['regions']}
sel=sorted(R) if regs=='all' else [int(x) for x in regs.split(',')]
for ri in sel:
    r=R[ri]; y,x=r['origin_yx']; h,w=r['shape_cells']; p=r['pitch_px']
    y0,x0,y1,x1=int(y/s)-4,int(x/s)-4,int((y+h*p)/s)+4,int((x+w*p)/s)+4
    crop=np.stack([np.asarray(cc[y0:y1,x0:x1],np.float32) for cc in cap])
    if crop.shape[1]*crop.shape[2]>200*200*4: continue  # skip strips/block
    ink=crop.min(0)<200
    ink=ndi.binary_closing(ink,np.ones((7,7))); ink=ndi.binary_fill_holes(ink); ink=ndi.binary_opening(ink,np.ones((3,3)))
    lab,n=ndi.label(ink)
    if n==0: continue
    sz=ndi.sum(ink,lab,range(1,n+1)); m=lab==(1+int(np.argmax(sz)))
    ang=minrect_angle(m)
    best=None
    for da in (0,-0.75,0.75,-1.5,1.5):
        if best is not None and best[0]>25: break
        rc=np.stack([ndi.rotate(ch,ang+da,reshape=True,order=1,cval=255) for ch in crop])
        rm=ndi.rotate(m.astype(np.float32),ang+da,reshape=True,order=1)>0.5
        rm=ndi.binary_erosion(rm,np.ones((5,5)))
        if rm.sum()<50: continue
        for k in range(4):
            t=np.rot90(rc,k,axes=(1,2)); mm=np.rot90(rm,k)
            t=t-np.array([t[i][mm].mean() for i in range(3)])[:,None,None]; t=t*mm
            pad=np.zeros((3,H,H),np.float32); pad[:,:t.shape[1],:t.shape[2]]=t
            cc_=sfft.irfft2(FW*np.conj(sfft.rfft2(pad,workers=3)),s=(H,H),workers=3).sum(0)
            pk=np.unravel_index(np.argmax(cc_),cc_.shape); v=cc_[pk]
            sd=cc_.std(); z=(v-cc_.mean())/sd
            if best is None or z>best[0]:
                best=(z,pk,k,da,mm.shape,np.packbits(mm),mm.shape)
    if best is None: continue
    z,(py,px),k,da,shp,pm,ms=best
    # centre of template in whole-scan l00 coords
    cy=Y0+py+shp[0]/2; cx=X0+px+shp[1]/2
    pcy=(cy-2196)/2; pcx=(cx-1186)/2   # page cell coords, approx
    out[ri]=dict(pm=pm,ms=ms,y0=Y0+py,x0=X0+px,z=float(z),cy=pcy,cx=pcx,ty=pcy/64,tx=pcx/64,ang=ang,da=da,k=k)
    print(ri,'z=%.1f'%z,'page cell (%.0f,%.0f) tile (%.2f,%.2f) ang %.1f+%.2f k%d'%(pcy,pcx,pcy/64,pcx/64,ang,da,k),flush=True)
pickle.dump(out,open(f'<tmp>','wb'))
