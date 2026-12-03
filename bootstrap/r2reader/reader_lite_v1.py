# reader_lite_v1.py -- the typed stage-2 reader b.py: the text the finder
# types as base-32 data lines (a.py writes it out as b.py).  GENERATED, do
# not edit: written 2026-11-06 by bootstrap/r2reader/gen_reader_lite.py from
# bootstrap/r2reader/reader_template.py's TEMPLATE, every role replaced by
# its letter of record (ROLE_TABLE), byte for byte.  The long form beside
# it, reader_long_v1.py, is generated from the same TEMPLATE by
# gen_reader_long.py, and test_reader_identity.py proves the two the same
# program.  To change the reader, change TEMPLATE and generate both.  The
# history of this text until 2026-11-05 (the 10-20 diet, the 10-22 change
# set and its searches, the grey padding, the convergences, the close of
# 2026-11-03) is in NOTES.md.
#
# The page is R2-FORMAT v2's (bootstrap/R2-FORMAT.md; the design and its
# measurements in bootstrap/STAGE2-REVAMP-2026-11-05.md): no header, no
# CRC-32.  Every data slot holds one 256-bit block: its offset number c,
# the payload's residue modulo 2^208 - c, and 32 check bits that make the
# block divisible by the prime 4294965721.  ft reads a block plain and with
# each single module flipped and returns offset<<208|residue at the first
# read that passes; a white slot reads 0 and passes (the white test is
# gone: arm C7 of build/stage2-revamp/cuts/); a block that fails is a wall
# of the walk.  The finder, the pose and the walk are the 2026-10-22 change
# set's.
#
# The session pools the residues by modulus over every frame and page,
# rebuilds the payload by the Chinese remainder theorem after each frame,
# and closes when, leaving out none or one of the moduli held, the value
# modulo the product of the others is below that product >> 128: the
# leave-one-out guard with a margin of 128 bits (64 until 2026-11-06; the
# headerless finding).  Then it decodes the payload with a.py's d (the
# shared block below), primed with b.py's own bytes, and writes c.py as
# b.py[:S2] followed by the decoded block; S2 is the build's token for the
# slice bound (stage1/make_typed.py bakes it).  The progress line is N@ H:
# the bullseyes found in the frame, the residues held.
#
# Only the region between the READER markers is typed, minus the shared
# block (a.py's d, here so the file runs on its own).  Run: python3
# reader_lite_v1.py beside b.py (the primer), one P5 PGM frame per line; an
# empty line or the end of input stops; each file is answered with the
# line N@ H, a file that cannot be read with 'cannot read', and skipped.
# BEGIN READER
#--- shared with the loader (not typed) ---
def d(y,r,o=(0,1,2,3,4,6)):
 m,s,u,i=len(r),0,{},0
 while(x:=i%8)|y:
  z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in o]
  g=[2+sum(c[y]<<q+(c[~y]<1)for(q,c)in enumerate(z))for y in[0,1]]
  if m>i//8:h=r[i//8]>>7-x&1
  else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
  for c in z:c[h]+=4;c[h-1]=min(c[h-1]//9+7,c[h-1])
  s+=s+h;i+=1
 return s.to_bytes(i//8)[m:]
#--- end shared ---
j,b=0,{}
def de():
 a=min(z[::97])+max(z[::97])>>1
 s=e(z.translate(bytes(a>s for s in range(256))))
 m,m,k,j=max((sum(abs(ss(q(x,y,p,r,v)))for m,x,y,p in s),-abs(r)
  ,r,v)for r in range(-640,641,64)for v in range(4))
 return s[0][3]if s else 0,[s+[ss(s)<0,((x,y),0,0)]
 for m,x,y,p in s for s in[q(x,y,p,k,j)]]
def en(s,r):
 k=j=0
 for h in(r>>5,r>>6,r>>7,r>>8):
  m,m,k,j=max((ss([r+s[0],s[1]+v]+s[2:])*(1-s[4]*2),-abs(r-k)-abs(v-j)
  ,r,v)for r in(k,k-h,h+k)for v in(j-h,h+j,j))
 s[0]+=k
 s[1]+=j
v=[(x,y)for y in range(-8,8)for x in range(-8,8)]
def ss(s):
 return sum(bs(s,x,y)*(1-m*2)for x,y,m in h)
y=[(x,y,1&sum(x*x+y*y>s+s*s for s in range(7))<1)for x,y in v if x*x+y*y<57]
h=[(x,y,1&x+y)for y in range(-9,9)for x in range(-9,9)if{x,y}&{-9,8}]
def n(s):
 z={(x,y):
 bs(s,x,y)for y in range(-9,9)for x in range(-9,9)}
 x=sorted(z[x,y]
 for x,y,m in h)
 r=x[8]+x[59]>>1
 s=0
 for x,y in v:s+=s+(1<2*r-6*z[x,y]+z[x-1,y]+z[x+1,y]+z[x,y+1]+z[x,y-1])
 for r in range(257):
  r=1<<r>>1^s
  if r%4294965721<1:return r>>32
def q(x,y,p,r,v):
 s=4096-(r*r>>13)
 for h in range(v):s,r=-r,s
 return[x,y,[17*p*s>>16,17*p*r>>16],[-17*p*r>>16,17*p*s>>16]]
def e(b):
 z=[]
 for h in range(c):
  for m,j in w(b[g*h:g*h+g]):
   s=2+m>>2
   if any(16*(abs(s[1]-4*m)+abs(s[2]-16*h))<6*s[3]
 for s in z):continue
   q,a=max(0,h-2-j//2),min(c,h+j//2+3)
   k,p,v=min([(abs(r-4*(h-q))
  ,r,v)for r,v in w(b[g*q+s:g*a:g])]+[(j,0,0)])
   if j<6*k:continue
   r=16*(j+v)//3
   s=4*m
   ss=4*(4*q+p)
   if min(s,ss,16*c-32-ss,16*g-32-s)<r>>1:continue
   x=sum(m==b[(ss+(y*r>>4)+8>>4)*g+(s+(x*r>>4)+8>>4)]
 for x,y,m in y)
   if x>132:z+=[(x,s,ss,r)]
 return z
def p(r,v):
 z=[]
 bs,ss=5*r>>4,{}
 for s in v:
  j=s[0]//bs,s[1]//bs
  if j in z:continue
  z+=[j]
  if min(s[0],s[1],16*c-32-s[1],16*g-32-s[0])<5*r>>3:continue
  q,a,h=s[5]
  j=0
  if a or h:
   en(s,r)
   for x,y in(2,h),(3,a):
    k=(y>0)-(y<0)
    m=ss.get((q,a-k*(x>2),h-k*(x<3)))
    if m and k:s[x]=[k*(s[0]-m[0]),k*(s[1]-m[1])]
   j=n(s)
  if j:b[2**208-j//2**208]=j%2**208
  if j!=None:
   ss[q,a,h]=s
   v+=[[s[0]+y*s[x][0],s[1]+y*s[x][1],s[2],s[3],1-s[4],(q,a+y*(x>2),h+y*(x<3))]
 for x in(2,3)for y in(1,-1)]
def w(s):
 z=[0]
 j=0
 while j>=0:
  j=s.find(1-s[j],j)
  z+=[j]
 z[-1]=len(s)
 return[(z[x+12]+z[x+13]-2+m,j)for x in range(s[0]+1,len(z)-14,2)for m,j in[(z[x+1]+z[x],z[x+12]+z[x+13]-z[x]-z[x+1])]
   if j>23 and j<=96*min(z[x+14]-z[x+13],z[x]-z[x-1])
  and max(abs((z[x+y+7]+z[x+y+6]-m)*12-j*(y+6))for y in(2,3,4,-2,5,-5,-4,-3))<=(3*j+144)//10]
def bs(s,x,y):
 s,r=s[0]+(s[2][0]*x+s[3][0]*y)//17,s[1]+(s[2][1]*x+s[3][1]*y)//17
 m,k,j=s&15,r&15,(r>>4)*g+(s>>4)
 return((z[j]*(16-m)+z[j+1]*m)*(16-k)+k*(z[j+g]*(16-m)+z[j+g+1]*m))>>8
while j<1:
 s=0
 try:
  s=input('file: ').strip()
  z=open(s,'rb').read()
  g,c=[int(y)for y in z.split()[1:3]]
  z=z[-c*g:]+bytes([128])*c*g
  m=de()
  a=len(m[1])
  p(*m)
  c=1
  for x in b:c*=x
  r=sum(b[y]*c//y*pow(c//y,-1,y)for y in b)
  for x in[1,*b]:
   k=c//x
   j=k>>128>r%k
   if j:break
  print('%d@'%a,len(b))
 except:
  if not s:break
  print('cannot read')
if j:
 z=open('b.py','rb').read()
 open('c.py','wb').write(z[:S2]+d(r%k,z))
# END READER
