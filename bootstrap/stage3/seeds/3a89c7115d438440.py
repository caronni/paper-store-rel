a=True
Z=divmod
P=.0
n=max
D=sum
C=None
B=len
p,M=35,24
Q=p*M
R,S=4096,2240
F=R-S
u=S-100-33
N=S-100,S
t=R-100
x,c=50,.8
G=[i for i in range(2,312)if all(i%A for A in range(2,i))]
i=[int((A<<64)**.5)&4294967295 for A in G[:8]]
K=[int((A<<96)**(1/3))&4294967295 for A in G]
def y(G):
	N=4294967295
	def A(A,r):return(A>>r|A<<32-r)&N
	L=i;r=B(G);G+=b'\x80'+bytes((55-r)%64)+(8*r).to_bytes(8)
	for y in range(0,B(G),64):
		C=[int.from_bytes(G[A:A+4])for A in range(y,y+64,4)]
		for E in range(16,64):R,Q=C[E-15],C[E-2];C+=[C[E-16]+C[E-7]+(A(R,7)^A(R,18)^R>>3)+(A(Q,17)^A(Q,19)^Q>>10)&N]
		F,J,I,S,Z,O,M,c=L
		for E in range(64):P=c+(A(Z,6)^A(Z,11)^A(Z,25))+(Z&O^~Z&M)+K[E]+C[E];D=(A(F,2)^A(F,13)^A(F,22))+(F&J^F&I^J&I);c,M,O,Z,S,I,J,F=M,O,Z,S+P&N,I,J,F,P+D&N
		L=[A+B&N for(A,B)in zip(L,(F,J,I,S,Z,O,M,c))]
	return b''.join(A.to_bytes(4)for A in L)
def I(A):return A<<1^(283 if A&128 else 0)
def AA():
	C,D,A=[0]*255,[0]*256,1
	for E in range(255):C[E],D[A]=A,E;A^=I(A)
	return[(A>>4^A>>5^A>>6^A>>7^A>>8)&255^99 for E in range(256)for A in[(C[-D[E]%255]if E else 0)*257]]
L=AA()
b=[I(A)<<24|A<<16|A<<8|I(A)^A for A in L]
O=[(A>>8|A<<24)&4294967295 for A in b]
W=[(A>>16|A<<16)&4294967295 for A in b]
T=[(A>>24|A<<8)&4294967295 for A in b]
def e(G):
	C=[int.from_bytes(G[A:A+4])for A in range(0,16,4)];A=1
	for E in range(4,44):
		D=C[E-1]
		if E%4==0:D=(L[D>>16&255]<<24|L[D>>8&255]<<16|L[D&255]<<8|L[D>>24])^A<<24;A=I(A)
		C+=[C[E-4]^D]
	return C
def m(B,I,S,Z,c):
	C,D,E,F=I<<24^S<<16^B[0],Z>>8^B[1],(Z&255)<<24^B[2],c<<24^B[3]
	for U in range(4,40,4):C,D,E,F=b[C>>24]^O[D>>16&255]^W[E>>8&255]^T[F&255]^B[U],b[D>>24]^O[E>>16&255]^W[F>>8&255]^T[C&255]^B[U+1],b[E>>24]^O[F>>16&255]^W[C>>8&255]^T[D&255]^B[U+2],b[F>>24]^O[C>>16&255]^W[D>>8&255]^T[E&255]^B[U+3]
	return b''.join(A.to_bytes(4)for A in[(L[F>>24]<<24|L[C>>16&255]<<16|L[D>>8&255]<<8|L[E&255])^B[40+A]for(A,(F,C,D,E))in enumerate(((C,D,E,F),(D,E,F,C),(E,F,C,D),(F,C,D,E)))])
h=e(bytes.fromhex('977c20934b3baadd3fba262d171e5f5c'))
k=e(bytes.fromhex('d19c41a875197a796528fe0f1cff1198'))
def U(Z,y,r):
	B,C,D,F,G,z=h,b,O,W,T,L;a=B[40]>>24;V=(1<<24|3<<16|Z>>8)^B[0];A=B[3];t=[C[E&255^A>>24]^G[E>>8^B[2]&255]for E in range(r,r+64)];s=[]
	for x in range(y,y+64):
		N=((Z&255)<<24|x>>8)^B[1];S=(x&255)<<24^B[2];R=C[V>>24]^D[N>>16&255]^F[S>>8&255]^G[A&255]^B[4];Q=C[N>>24]^D[S>>16&255]^F[A>>8&255]^G[V&255]^B[5];P=C[S>>24]^D[A>>16&255]^F[V>>8&255]^G[N&255]^B[6];c=D[V>>16&255]^F[N>>8&255]^B[7];n=C[R>>24]^D[Q>>16&255]^F[P>>8&255]^B[8];m=C[Q>>24]^D[P>>16&255]^G[R&255]^B[9];k=C[P>>24]^F[R>>8&255]^G[Q&255]^B[10];j=D[R>>16&255]^F[Q>>8&255]^G[P&255]^B[11]
		for i in t:
			M=c^i;E,I,J,H=n^G[M&255],m^F[M>>8&255],k^D[M>>16&255],j^C[M>>24]
			for U in range(12,36,4):E,I,J,H=C[E>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[U],C[I>>24]^D[J>>16&255]^F[H>>8&255]^G[E&255]^B[U+1],C[J>>24]^D[H>>16&255]^F[E>>8&255]^G[I&255]^B[U+2],C[H>>24]^D[E>>16&255]^F[I>>8&255]^G[J&255]^B[U+3]
			K=C[E>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[36];s+=[(z[K>>24]^a)>>7]
	return s
def g(u):
	M=16*t;C,Q=[],0
	while B(C)<2:
		L=m(h,6,0,u,Q)
		for A in range(0,16,2):
			i=L[A]<<8|L[A+1]
			if i<M and(C or all(i%A for A in(2,3,37))):C+=[i%t]
		Q+=1
	return C[:2]
def w(u,r):
	C=r*64//10;s=(r+1)*64//10-C;Q=0
	while a:
		for A in m(k,4,0,u,Q):
			if A<256-256%s:return C+A%s
		Q+=1
v=[(w(2*A,A//10),w(2*A+1,A%10))for A in range(100)]
V=[A for A in range(64*64)if Z(A,64)not in v]
j=[m(h,2,3,A,0)[0]>>7 for A in range(100)]
def f(s):
	I=D((s>>17-A&1)<<A for A in range(18));E=I<<77
	for A in range(99,76,-1):
		if E>>A&1:E^=0x2c9352aa6cc054468311<<A-77
	C=E|I<<77;return[C>>A&1^j[A]for A in range(100)]
def q():
	M=2**64-1;s=0xa00ddf6c379149cb7fe9d6919bea814f
	def q():
		for A in range(1,M):
			D=E=F=0;C,r=s&M,s>>64
			for U in range(10):P=0xd2e7470ee14c6c93*A;I=0xca5a826395121157*E;A,D,E,F=I>>64^D^C,I&M,P>>64^F^r,P&M;C=C+0x9e3779b97f4a7c15&M;r=r+0xbb67ae8584caa73b&M
			for L in(A,D,E,F):yield L&4294967295;yield L>>32
	r=q()
	def f(s):
		L=next(r)*s
		while L&4294967295<2**32%s:L=next(r)*s
		return L>>32
	C=list(range(F))
	for A in range(F-1,0,-1):P=f(A+1);C[A],C[P]=C[P],C[A]
	G=[[]for U in range(F)]
	for(Z,x)in enumerate([6,73,20,212,167,270,49,194,131,1075,1,0,2,3,3,2,1,1,0,1,0,0,1,0,2,3,1,0,0,4,0,0,7,2,0]):
		t=10 if Z<10 else 3
		for U in range(x+1):R=[f(29)for U in range(t)];Q=[f(64)for U in range(t)]
		for(V,W)in zip(R,Q):
			for L in range(64):G[C[V*64+L]]+=[Z*64+(L+W)%64]
	for E in range(F):G[E]+=[S+E,S+E-1]
	return[[A for A in A if not N[0]<=A<N[1]]for A in G]
s=q()
def H(C):
	r=[[P]*B(E)for E in s]
	for U in range(x+1):
		if all(D(C[A]<0 for A in L)%2==0 for L in s):return C
		for(V,W)in zip(s,r):
			G=[C[A]-B for(A,B)in zip(V,W)];E=I=1e30;H=F=0
			for(A,Z)in enumerate(G):
				if Z<0:F^=1;Z=-Z
				if Z<E:E,I,H=Z,E,A
				elif Z<I:I=Z
			E,I=E*c,I*c
			for(A,J)in enumerate(V):
				Z=G[A];S=I if A==H else E
				if F^(Z<0):S=-S
				W[A]=S;C[J]=Z+S
def E(I):
	C=2**32-1
	for E in I:
		C=E^C
		for A in range(8):C=C>>1^3988292384*(C&1)
	return C^2**32-1
def l(C):
	L=int(''.join('01'[C[A]<0]for A in range(N[0])),2);A,I=Z(L,2**32)
	if E((A<<4).to_bytes(264))!=I:return
	return Z(A,1<<u)
z=[((1,0),(0,1),(0,0)),((0,1),(-1,0),(0,63)),((-1,0),(0,-1),(63,63)),((0,-1),(1,0),(63,0))]
class AI:
	def __init__(C,s):
		L=b' \t\r\n';R=open(s,'rb').read();E,A=[],2
		if R[:2]!=b'P5':raise Exception('not a binary PGM (P5)')
		while B(E)<3:
			while R[A]in L:A+=1
			if R[A]==35:
				while R[A]not in b'\r\n':A+=1
				continue
			Z=A
			while R[A]not in L:A+=1
			E+=[int(R[Z:A])]
		C.I,C.H,I=E;C.P=1+(I>255);C.R,C.U,C.Q=R,A+1,C.I*C.P
	def x(C,r):C.L=n(2,round(.7*r));C.W=n(1,C.L//4)
	def l(C,M,N,O):
		Z,r,t=M;I=Z+N*r+O*t;H=C.L;E,L=int(I.real-H/2+.5),int(I.imag-H/2+.5)
		if E<0 or L<0 or E+H>C.H or L+H>C.I:return
		G=C.P;y=C.U+E*C.Q+L*G;return D(D(C.R[A:A+H*G:C.W*G])for A in range(y,y+H*C.Q,C.W*C.Q))
	def t(C):
		G=[P]*51
		for(V,W,T,U)in((C.P,C.Q,C.I,C.H),(C.Q,C.P,C.H,C.I)):
			H,Q=min(1500,T-2),min(1500,U-2)
			for L in range(16):
				Z=C.U+(T-H)//2*V+((U-Q)//2+(2*L+1)*Q//32)*W;s=C.R[Z:Z+H*V:V];M=[abs(A-B)for(A,B)in zip(s,s[1:])];J=D(M)/(B(M)or 1);M=[A-J for A in M]
				for E in range(51):G[E]+=D(A*B for(A,B)in zip(M,M[E:]))
		if not G[0]:return
		G=[A/G[0]for A in G];R=[B+n(0,G[A-1]*(A>2),G[A+1])for(A,B)in enumerate(G[:50])];I=[A for A in range(2,49)if G[A-1]<=G[A]>=G[A+1]]
		if not I:return
		t=.4*n(R[A]for A in I)
		for E in I:
			if R[E]>=t and all(n(R[int(I*E*.94):int(I*E*1.06)+2])>=t for I in(2,3)if I*E*1.06+1<=48):break
		else:return
		t=.2*n(G[A]for A in I);c,O,F=E,0,0
		for L in range(1,48//E+1):
			A=round(L*c)
			if A>48:break
			A=n((A-1,A,A+1),key=lambda A:G[A]-9*(A>48))
			if A<2:break
			N,j,r=G[A-1:A+2];S=N-2*j+r
			if S>=0 or j<t:break
			O+=L*L;F+=L*(A+.5*(N-r)/S);c=F/O
		return c
	def y(R,U,N,O):
		G=[[P]*8 for A in range(8)]
		for A in range(8):
			for E in range(8):
				I=[R.l(U,N+L+A/8-.5,O+I+E/8-.5)for L in range(-8,9)for I in range(-8,9)];I=[A for A in I if A is not C]
				if B(I)<20:return
				Z=D(I)/B(I);G[A][E]=D((A-Z)**2 for A in I)/B(I)
		J,A,E=n((G[A][E],A,E)for A in range(8)for E in range(8))
		def y(N,j,r):S=N-2*j+r;return P if S>=0 else n(-.5,min(.5,.5*(N-r)/S))/8
		L=A/8-.5+y(G[A-1][E],G[A][E],G[A-7][E]);S=E/8-.5+y(G[A][E-1],G[A][E],G[A][E-7]);Q=min(min(E)for E in G);return J,L,S,J/n(Q,1e-09)
	def w(F,D,E):
		F.x(E);G=()
		for x in range(-20,21):
			L=E*1j**(-x/180);J=D,L,1j*L;s=F.y(J,0,0)
			if s and(not G or s[0]>G[0][0]):G=s,J
		if G and G[0][3]>1.2:
			(T,H,K,T),(C,L,Q)=G;C=C+H*L+K*Q;I=[(0,0,C)];J=C,L,Q;N,A=4,0
			while N<4000 and A<2:
				Z=B(I)
				for(V,W)in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
					for U in(0,.25,-.25,.5,-.5):
						O,P=round(N*(V-W*U)),round(N*(W+V*U));s=F.y(J,O,P)
						if s and s[3]>1.2 and abs(s[1])<.35 and abs(s[2])<.35:I+=[(O,P,C+(O+s[1])*L+(P+s[2])*Q)];break
				A=A+1 if B(I)==Z else 0;C,L,Q=J=r(I,J);N*=2
			I=[A for A in I for I in[C+A[0]*L+A[1]*Q-A[2]]if I.real**2+I.imag**2<(.3*E)**2];C,L,Q=J=r(I,J);S,R=abs(L),abs(Q)
			if B(I)>=12 and abs(S/E-1)<.06 and abs(R/E-1)<.06 and abs((L*Q.conjugate()).real)<.035*S*R:F.x((S+R)/2);return J
	def e(R,U,O,P):
		F=192;r=[[R.l(U,O+I,P+y)for y in range(F)]for I in range(F)];G=sorted(A for I in r for A in I if A is not C)
		if B(G)<F*F//2:return
		t=(G[B(G)//10]+G[B(G)*9//10])/2;N=[[2 if A is C else A<t for A in A]for A in r];A=C
		for E in range(4):
			(T,H),(V,W),(S,Q)=z[E];M=[(S+T*A+H*B,Q+V*A+W*B)for(A,B)in v];y=[(M[A],j[A])for A in range(95,100)]
			for I in range(128):
				for x in range(128):
					if any(N[I+A][x+B]!=C for((A,B),C)in y):continue
					s=0
					for K in range(77,95):J,L=M[K];s=s<<1|(N[I+J][x+L]^j[K])&1
					c=f(s);Z=D(N[I+A][x+B]!=C for((A,B),C)in zip(M,c))
					if Z<=13 and(A is C or Z<A[0]):A=Z,E,O+I,P+x,s
		return A
	def m(I,M,s,P):J,U,C=M;(V,W),(T,H),(S,Q)=z[I.J];A,B=64*(s[0]-I.M[0]),64*(s[1]-I.M[1]);Z=I.N[0]+V*A+W*B+S+P[0];E=I.N[1]+T*A+H*B+Q+P[1];return J+Z*U+E*C,V*U+T*C,W*U+H*C
	def n(t,O,W,c,I,A=C):
		for E in I:
			s=t.m(O,W,E);M=[t.l(s,A,B)for(A,B)in v]
			if C not in M:
				Z=D(A-2*A*B for(A,B)in zip(M,c))
				if A is C or Z>A[0]:A=Z,E,M
		return A
	def g(t,M,O,P,Z):
		for(V,W)in((2,.25),(5,.5)):
			G=t.n(M,O,Z,[(P[0]+E*W,P[1]+A*W)for E in range(-V,V+1)for A in range(-V,V+1)])
			if G is C:return
			for r in(W/2,W/4):s=G[1];G=t.n(M,O,Z,((s[0]-r,s[1]),(s[0]+r,s[1]),(s[0],s[1]-r),(s[0],s[1]+r)),G)
			J,L=G[1:];I=[A for(A,B)in zip(L,Z)if B];F=[A for(A,B)in zip(L,Z)if not B];Q=(D(I)/B(I)+D(F)/B(F))/2
			if D((A<Q)!=B for(A,B)in zip(L,Z))<=20:return J
	def f(t,O,W,E,y):s=t.m(O,W,E);M=[t.l(s,x,y)for x in range(64)for y in range(64)];I=[(M[A*64+B],C)for((A,B),C)in zip(v,y)];G=[A for(A,B)in I if B];F=[A for(A,B)in I if not B];Z,S=D(G)/B(G),D(F)/B(F);Q=(D((A-Z)**2 for A in G)+D((A-S)**2 for A in F))/B(I);c,r=(S-Z)/n(Q,1e-09),(S+Z)/2;return[P if A is C else n(-2e1,min(2e1,(A-r)*c))for A in M]
def r(I,J):
	G=[[P]*4 for A in range(3)]
	for K in I:
		C=(1.,)+K
		for A in range(3):
			for E in range(4):G[A][E]+=C[A]*C[E]
	def t(C):s=[[G[E][3 if A==C else A]for A in range(3)]for E in range(3)];return s[0][0]*(s[1][1]*s[2][2]-s[1][2]*s[2][1])-s[0][1]*(s[1][0]*s[2][2]-s[1][2]*s[2][0])+s[0][2]*(s[1][0]*s[2][1]-s[1][1]*s[2][0])
	s=t(3)
	if abs(s)<1e-06*(G[1][1]*G[2][2]+1):return J
	return tuple(t(r)/s for r in range(3))
def AB(F):
	s=1
	for A in range(F):s=s<<1^16777243*(s>>23)
	return s
def AJ(G):
	C={}
	for(I,J)in G.items():
		A=AB(I)
		while A:
			K=A&-A
			if K not in C:C[K]=A,J;break
			A^=C[K][0];J^=C[K][1]
		if J>A:raise Exception('bad metadata')
	if B(C)<24 or B(G)<48:return
	s=0
	for K in sorted(C,reverse=a):A,J=C[K];s|=(J^(A&s).bit_count()&1)*K
	return s
class AK:
	def __init__(F,s):
		J=D((s>>1+A&1)<<17-A for A in range(18))
		if s&1|s>>19 or not 0<J<16385:raise Exception('unsupported volume')
		F.F,F.E=s,J;F.z={};F.C={};F.A=C
	def add(D,E,s):
		x='tile %d contradicts the tiles read before';Z=D.z.get(E)
		if Z is not C:
			if Z!=s:raise Exception(x%E)
			return
		D.z[E]=s
		if D.A is not C:return
		if E<D.E:A=1<<D.E-1-E
		else:F=D.E+127>>7;A=int.from_bytes(b''.join(m(h,7,0,E,y)for y in range(F)))>>128*F-D.E
		J=s
		while A:
			K=A&-A;G=D.C.get(K)
			if G is C:
				D.C[K]=A,J
				if B(D.C)==D.E:D.Z()
				return
			A^=G[0];J^=G[1]
		if J:raise Exception(x%E)
	def Z(D):
		Z,j=D.E,u;C={};s=0
		for E in sorted(D.C,reverse=a):
			A,J=D.C[E];A^=E
			while A:K=A&-A;J^=C[K];A^=K
			C[E]=J;s=s<<j|J
		r=-Z*j%8;G=(s<<r).to_bytes(Z*j+r>>3);c=int.from_bytes(G[32:36])
		if y(G[36:36+c])!=G[:32]:raise Exception('the volume solves, but its SHA-256 is wrong')
		D.A=G[36:36+c]
	def D(D):return'%d / %d symbols, %s'%(B(D.z),D.E,'done'if D.A is not C else'more')
class A:
	def __init__(D):D.G=C;D.s=[]
	def q(D,E):
		x='   ';I=AI(E);J=G=C;Z=I.t();print('%s: pitch estimate %.2f px'%(E,Z)if Z else'%s: no pitch estimate'%E);Z=Z or 3.
		for i in sorted((1.4*1.08**A for A in range(29)),key=lambda A:abs(A-Z)):
			for(V,J)in enumerate(A for(V,W)in((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3))for A in[I.w(I.H*V+1j*I.I*W,i)]if A):
				G=D.r(I,J)
				if G or V:break
			if G:break
			print('%s: trial pitch %.2f px: no tile placed'%(E,i))
		if J is C:return'%s: no cell lattice found'%E
		if G is C:return'%s: no tile address found (another row, or a mirror image?)'%E
		e,S,R=J;y=abs(R);print('%s: cell lattice, pitch %.3f px, angle %.1f deg, turn %d; %d tiles placed, decoding'%(E,(y+abs(S))/2,R.real/y*57.3,90*I.J,B(G)));H,F=D.O,D.G;N=O=0
		for(P,U)in G.items():
			if(N,O)==(16,0):break
			K=H*Q+P[0]*M+P[1]
			if F is not C:
				if F.A is not C:break
				if K in F.z:continue
			N+=1;c=D.B(I,P,U,K,G,J)
			if N%20==0:print('.',end='',flush=a)
			if not c:continue
			O+=1;t=[(K,)+c]
			if F is C:
				D.s+=t;k=AJ({A:B for(A,B,J)in D.s})
				if k is C:continue
				F=D.G=AK(k);t=D.s
			for(W,m,n)in t:
				if(F.F&AB(W)).bit_count()&1==m:F.add(W,n)
		s=F.z if F else{};r=sorted({x//Q for x in s}|{H})
		for A in range(0,B(r),2):
			print('\n'+x.join('page %-19d'%A for A in r[A:A+2]))
			for L in range(p):print(x.join(''.join('#'if A*Q+L*M+U in s else'o'if A==H and(L,U)in G else'.'for U in range(M))for A in r[A:A+2]))
		return'%s: page %d, %d/%d tiles placed, %d decoded, %d certified; %s'%(E,H,B(G),Q,N,O,F.D()if F else'more')
	def r(D,F,J):
		for(V,W)in((-96,-96),(-300,-96),(108,-96),(-96,-300),(-96,108),(-500,-96),(308,-96),(-96,-500),(-96,308)):
			c=F.e(J,V,W)
			if not c:continue
			O,F.J,*F.N,L=c;D.O,I=Z(L,Q);F.M=Z(I,M);C,s,A={},[],[F.M]
			for E in A:
				if not D.p(F,J,E,C):s+=[E]
				for(P,U)in((0,1),(1,0),(0,-1),(-1,0)):
					G=E[0]+P,E[1]+U
					if 0<=G[0]<p and 0<=G[1]<M and G not in A:A+=[G]
			for E in s:D.p(F,J,E,C)
			if B(C)>=3:return C
	def p(W,t,J,P,F,A=C):
		s=r([B[3]for(A,B)in F.items()if n(abs(A[0]-P[0]),abs(A[1]-P[1]))<3],C)
		for V in(1,2,3,4):
			G=[F[P[0]+E,P[1]+A]for E in range(-V,V+1)for A in range(-V,V+1)if(P[0]+E,P[1]+A)in F]
			if G:break
		x=4 if A==0 else 0;Z=(D(A[x]for A in G)/B(G),D(A[x+1]for A in G)/B(G))if G else(0,0)
		if A==1 and not s:return
		O,Z=(s,(0,0))if s and A!=0 else(J,Z);c=t.g(O,P,Z,f(W.O*Q+P[0]*M+P[1]))
		if c:I,H=[s[0]+31.5*(s[1]+s[2])for s in(t.m((0,1,1j),P,(0,0)),t.m(O,P,c))];N,E,L=J;S,R=H-N-I.real*E-I.imag*L,(E.conjugate()*L).imag;F[P]=c+(O,(I.real,I.imag,H),(S.conjugate()*L).imag/R,(E.conjugate()*S).imag/R)
		return c
	def B(D,F,E,s,W,G=C,J=C):
		Z,n=s[2],f(W);M=U(D.O,64*E[0],64*E[1]);S,R=g(W);r=[V[(S*U+R)%t]for U in range(t)]
		for A in((0,0),(.125,0),(-.125,0),(0,.125),(0,-.125)):
			L=F.f(Z,E,(s[0]+A[0],s[1]+A[1]),n);C=[-L[A]if M[A]else L[A]for A in r];C[N[0]:N[0]]=[P]*(N[1]-N[0]);C=H(C);c=C and l(C)
			if c:return c
		if G:
			O={A:B for(A,B)in G.items()if A!=E}
			if D.p(F,J,E,O,Z is J):return D.B(F,E,O[E],W)
def J():
	D=A()
	while a:
		try:s=input('scan (PGM file; empty line ends): ').split()
		except EOFError:break
		if not s:break
		try:print(D.q(s[0]))
		except Exception as c:print('%s: %s'%(s[0],c))
		G=D.G
		if G and G.A is not C:L=G.A;print('volume complete: %d bytes, SHA-256 %s'%(B(L),y(L).hex()));E=L[0]+3;F=E+int.from_bytes(L[E-2:E]);open('d.py','wb').write(d(int.from_bytes(L[E:F]),b'',L[1:E-2]));open('d.ata','wb').write(L[F:]);print('d.py and d.ata written; next: python3 d.py FOLDER');return
	print('volume not complete: '+D.G.D()if D.G else'no volume found')
J()
