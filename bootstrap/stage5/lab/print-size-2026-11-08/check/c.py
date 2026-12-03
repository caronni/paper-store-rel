import re,zlib,numpy as np
B='bootstrap/build/sheets-run4/stage5/k-r0850-q07/'
t=open(B+'ps/page000.ps','rb').read()
m=re.search(rb'4608 6656 true \[[^\]]*\]\ncurrentfile /ASCIIHexDecode filter imagemask\n',t)
s=m.end(); e=t.index(b'>',s)
raw=bytes.fromhex(t[s:e].decode().replace('\n',''))
print('raw',len(raw))
a=np.unpackbits(np.frombuffer(raw,np.uint8)).reshape(6656,4608)
print('ink',a.mean(),'nonuniform2x2',int((a.reshape(3328,2,2304,2).sum((1,3))%4!=0).sum()))
print('zlib600',len(zlib.compress(raw,9)))
q=a[0::2,0::2]; assert (np.repeat(np.repeat(q,2,0),2,1)==a).all()
r3=np.packbits(q,axis=1).tobytes(); print('raw300',len(r3),'zlib300',len(zlib.compress(r3,9)))
# gt
gt=np.load('bootstrap/build/sheets-run4/stage5/k-r0850-q07-vol/page000_gt.npy')
print('gt eq',(np.unpackbits(gt,axis=1)==a).all())
# pdf streams in current print.pdf
p=open(B+'print.pdf','rb').read()
for mm in list(re.finditer(rb'/Width 4608\s*/Height 6656',p))[:2]+list(re.finditer(rb'/Height 6656\s*/Width 4608',p))[:2]:
    print(mm.start(), p[max(0,mm.start()-300):mm.end()+400].decode('latin1').replace('\n',' ')[:700])
