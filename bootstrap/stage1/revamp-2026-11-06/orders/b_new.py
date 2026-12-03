def d(y,r):
 m,s,u,i=len(r),0,{},0
 while y:
  for x in range(8):
   z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in(0,1,2,3,4,6)]
   g=[1+sum(c[y]<<q+(c[~y]<1)for(q,c)in enumerate(z))for y in[0,1]]
   if m>i:h=r[i]>>7-x&1
   else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
   for c in z:c[h]+=1;c[~h]=min(c[~h]//4+2,c[~h])
   s+=s+h
  i+=1
 return s.to_bytes(i)[m:]
n,b=0,{}
def de():
 c=min(z[::97])+max(z[::97])>>1
 s=e(z.translate(bytes(c>s for s in range(256))))
 k,k,m,n=max((sum(abs(ss(sz(x,y,p,r,t)))for k,x,y,p in s),-abs(r)
  ,r,t)for r in range(-640,641,64)for t in range(4))
 return s[0][3]if s else 0,[s+[ss(s)<0,((x,y),0,0)]
 for k,x,y,p in s for s in[sz(x,y,p,m,n)]]
def en(s,r):
 m=n=0
 for i in(r>>5,r>>6,r>>7,r>>8):
  k,k,m,n=max((ss([s[0]+r,s[1]+t]+s[2:])*(1-2*s[4]),-abs(r-m)-abs(t-n)
  ,r,t)for r in(m-i,m,m+i)for t in(n-i,n,n+i))
 s[0]+=m
 s[1]+=n
def bs(s,x,y):
 s,r=s[0]+(s[2][0]*x+s[3][0]*y)//17,s[1]+(s[2][1]*x+s[3][1]*y)//17
 q,c,i=s&15,r&15,(r>>4)*h+(s>>4)
 return((z[i]*(16-q)+z[i+1]*q)*(16-c)+(z[i+h]*(16-q)+z[i+h+1]*q)*c)>>8
t=[(x,y)for y in range(-8,8)for x in range(-8,8)]
def ss(s):
 return sum(bs(s,x,y)*(1-2*k)for x,y,k in i)
y=[(x,y,1&sum(x*x+y*y>s*s+s for s in range(7))<1)for x,y in t if x*x+y*y<57]
i=[(x,y,1&x+y)for y in range(-9,9)for x in range(-9,9)if{x,y}&{-9,8}]
def f(s):
 z={(x,y):
 bs(s,x,y)for y in range(-9,9)for x in range(-9,9)}
 x=sorted(z[x,y]
 for x,y,k in i)
 r=x[8]+x[59]>>1
 s=0
 for x,y in t:s+=s+(1<2*r+z[x-1,y]+z[x+1,y]+z[x,y-1]+z[x,y+1]-6*z[x,y])
 for r in range(257):
  r=s^1<<r>>1
  if r%4294965721<1:return r>>32
def sz(x,y,p,r,t):
 s=4096-(r*r>>13)
 for i in range(t):s,r=-r,s
 return[x,y,[17*p*s>>16,17*p*r>>16],[-17*p*r>>16,17*p*s>>16]]
def e(c):
 s=[]
 for i in range(a):
  for k,x in w(c[h*i:h*i+h]):
   sz=k+2>>2
   if any(16*(abs(s[1]-4*k)+abs(s[2]-16*i))<6*s[3]
 for s in s):continue
   q,b=max(0,i-x//2-2),min(a,i+x//2+3)
   m,r,t=min([(abs(r-4*(i-q))
  ,r,t)for r,t in w(c[h*q+sz:b*h:h])]+[(x,0,0)])
   if x<6*m:continue
   p,sz,z=(x+t)*16//3,4*k,4*(r+4*q)
   if min(sz,z,16*h-32-sz,16*a-32-z)<p>>1:continue
   n=sum(c[(z+(y*p>>4)+8>>4)*h+(sz+(x*p>>4)+8>>4)]==k
 for x,y,k in y)
   if n>132:s+=[(n,sz,z,p)]
 return s
def w(s):
 z=[0]
 n=0
 while n>=0:
  n=s.find(1-s[n],n)
  z+=[n]
 z[-1]=len(s)
 return[(r+z[x+12]+z[x+13]-2,m)for x in range(1+s[0],len(z)-14,2)for r,m in[(z[x]+z[x+1],z[x+12]+z[x+13]-z[x]-z[x+1])]
   if m>23 and m<=96*min(z[x]-z[x-1],z[x+14]-z[x+13])
  and max(abs((z[x+y+6]+z[x+y+7]-r)*12-m*(y+6))for y in(-5,5,-4,4,-3,3,-2,2))<=(3*m+144)//10]
def ge(r,t):
 z=[]
 k,sz=5*r>>4,{}
 for s in t:
  n=s[0]//k,s[1]//k
  if n in z:continue
  z+=[n]
  if min(s[0],s[1],16*h-32-s[0],16*a-32-s[1])<5*r>>3:continue
  q,c,i=s[5]
  n=0
  if c or i:
   en(s,r)
   for x,y in(2,i),(3,c):
    m=(y>0)-(y<0)
    g=sz.get((q,c-m*(x>2),i-m*(x<3)))
    if g and m:s[x]=[m*(s[0]-g[0]),m*(s[1]-g[1])]
   n=f(s)
  if n:b[2**208-n//2**208]=n%2**208
  if n!=None:
   sz[q,c,i]=s
   t+=[[s[0]+y*s[x][0],s[1]+y*s[x][1],s[2],s[3],1-s[4],(q,c+y*(x>2),i+y*(x<3))]
 for x in(2,3)for y in(1,-1)]
while n<1:
 s=0
 try:
  s=input('file: ').strip()
  z=open(s,'rb').read()
  h,a=[int(y)for y in z.split()[1:3]]
  z=z[-a*h:]+a*bytes([128])*h
  c=de()
  k=len(c[1])
  ge(*c)
  a=1
  for x in b:a*=x
  r=sum(a*b[y]//y*pow(a//y,-1,y)for y in b)
  for x in[1,*b]:
   m=a//x
   n=m>>128>r%m
   if n:break
  print('%d@'%k,len(b))
 except:
  if not s:break
  print('cannot read')
if n:
 c=open('b.py','rb').read()
 open('c.py','wb').write(c[:3237]+d(r%m,c))
