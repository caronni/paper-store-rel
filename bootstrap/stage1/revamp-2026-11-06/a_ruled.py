def d(y,r,o=(0,1,2,3,4,6)):
 m,s,u,i=len(r),0,{},0
 while(x:=i%8)|y:
  z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in o]
  g=[1+sum(c[y]<<q+(c[~y]<1)for(q,c)in enumerate(z))for y in[0,1]]
  if m>i//8:h=r[i//8]>>7-x&1
  else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
  for c in z:c[h]+=1;c[h-1]=min(c[h-1]//4+2,c[h-1])
  s+=s+h;i+=1
 return s.to_bytes(i//8)[m:]
c=open('a.py').read().strip().encode()
i,m,n=0,'0123456789ABCDEFGHJKMNPQRSTVWXYZ',1
def f(t,r):
 for x in r:t=(x+t)*1000003
 return''.join(m[t>>r&31]for r in(15,10,5,0))
for t in c.splitlines()+[c]:print(n,f(n,t));n+=1
while n<55:
 s=input([n]).replace(' ','');t=s[-4:]==f(n,s[:-4].encode());n+=t
 for j in s[:-4]*t:i=32*i+m.find(j)
assert'G6RZ'==f(0,y:=d(i,c))
open('b.py','wb').write(c[:368]+y)
