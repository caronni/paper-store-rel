def T(buf,off,W,H,z=1,N=56):
	r=[0]*(N+2)
	for s,t,n,m in((z,W*z,W,H),(W*z,z,H,W)):
		a,b=min(1500,n-2),min(1500,m-2)
		for k in range(16):
			q=off+(n-a)//2*s+((m-b)//2+(2*k+1)*b//32)*t;v=buf[q:q+a*s:s];d=[x-y for(x,y)in zip(v[1:],v)]
			for L in range(N+2):r[L]+=sum(map(int.__mul__,d,d[L:]))
	if r[0]<=0:return
	r=[x/r[0]for x in r];h=min(r[1:N+1])/2
	for L in range(1,N+1):
		if r[L-1]>=r[L]<=r[L+1]and r[L]<=h:break
	else:return
	def V(c):e=r[c-1]-2*r[c]+r[c+1];return c+(max(-.5,min(.5,.5*(r[c-1]-r[c+1])/e))if e>0 else 0)
	p=V(L);a,b=1,p
	for k in(2,3,4):
		c=round(k*p)
		if c>=N:break
		c=min((c-1,c,c+1),key=lambda j:r[j])
		if r[c-1]>=r[c]<=r[c+1]and r[c]<=r[L]/4:a+=k*k;b+=k*V(c)
	u=sum(r[1:N+1])/N;return b/a,(u-r[L])/max(1e-9,(sum((x-u)**2 for x in r[1:N+1])/N)**.5)
