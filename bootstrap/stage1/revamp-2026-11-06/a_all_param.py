def d(y,r,o=(0,1,2,3,4,6)):
 m,s,u,i=len(r),0,{},0
 while y:
  for x in range(8):
   z=[u.setdefault((s&(1<<8*q+x)-1,x),[0,0])for q in o]
   g=[1+sum(c[y]<<q+(c[~y]<1)for(q,c)in enumerate(z))for y in[0,1]]
   if m>i:h=r[i]>>7-x&1
   else:a=sum(g);n=y%a;h=n>=g[0];y=y//a*g[h]+n-g[0]*h
   for c in z:c[h]+=1;c[~h]=min(c[~h]//4+2,c[~h])
   s+=s+h
  i+=1
 return s.to_bytes(i)[m:]
c=open('a.py').read().strip().encode()
i,m,n=0,'0123456789ABCDEFGHJKMNPQRSTVWXYZ',1
def f(t,r):
 for x in r:t=(x+t)*1000003
 return''.join(m[t>>r&31]for r in(15,10,5,0))
for t in c.splitlines():print(n,f(n,t));n+=1
print(f(0,c))
while n<60:
 s=input([n]).replace(' ','')
 if s[-4:]==f(n,s[:-4].encode()):
  n+=1
  for j in s[:-4]:i=32*i+m.find(j)
y=d(i,c)
assert'G6RZ'==f(0,y)
open('b.py','wb').write(c[:377]+y)
