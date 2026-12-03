a=True
r=divmod
H=max
G=abs
D=sum
C=None
B=len
E=64
l,M=35,24
Q=l*M
A,N=4096,2240
S=A-N
F=N-100-33
P=N-100,N
U=A-100
T,R=50,.8
s=[t for t in range(2,312)if all(t%A for A in range(2,t))]
i=[int((A<<64)**.5)&4294967295 for A in s[:8]]
m=[int((A<<96)**(1/3))&4294967295 for A in s]
def x(G):
	H=4294967295
	def A(A,B):return(A>>B|A<<32-B)&H
	N=i;r=B(G);G+=b'\x80'+bytes((55-r)%64)+(8*r).to_bytes(8)
	for t in range(0,B(G),64):
		C=[int.from_bytes(G[A:A+4])for A in range(t,t+64,4)]
		for E in range(16,64):Q,R=C[E-15],C[E-2];C+=[C[E-16]+C[E-7]+(A(Q,7)^A(Q,18)^Q>>3)+(A(R,17)^A(R,19)^R>>10)&H]
		D,K,J,I,Z,O,P,M=N
		for E in range(64):F=M+(A(Z,6)^A(Z,11)^A(Z,25))+(Z&O^~Z&P)+m[E]+C[E];y=(A(D,2)^A(D,13)^A(D,22))+(D&K^D&J^K&J);M,P,O,Z,I,J,K,D=P,O,Z,I+F&H,J,K,D,F+y&H
		N=[A+B&H for(A,B)in zip(N,(D,K,J,I,Z,O,P,M))]
	return b''.join(A.to_bytes(4)for A in N)
def f(A):return A<<1^(283 if A&128 else 0)
def g():
	C,D,B=[0]*255,[0]*256,1
	for E in range(255):C[E],D[B]=B,E;B^=f(B)
	return[(A>>4^A>>5^A>>6^A>>7^A>>8)&255^99 for E in range(256)for A in[(C[-D[E]%255]if E else 0)*257]]
K=g()
L=[f(A)<<24|A<<16|A<<8|f(A)^A for A in K]
V=[(A>>8|A<<24)&4294967295 for A in L]
W=[(A>>16|A<<16)&4294967295 for A in L]
X=[(A>>24|A<<8)&4294967295 for A in L]
def y(G):
	C=[int.from_bytes(G[A:A+4])for A in range(0,16,4)];B=1
	for E in range(4,44):
		F=C[E-1]
		if E%4==0:F=(K[F>>16&255]<<24|K[F>>8&255]<<16|K[F&255]<<8|K[F>>24])^B<<24;B=f(B)
		C+=[C[E-4]^F]
	return C
def Y(B,I,J,Z,M):
	C,D,E,F=I<<24^J<<16^B[0],Z>>8^B[1],(Z&255)<<24^B[2],M<<24^B[3]
	for U in range(4,40,4):C,D,E,F=L[C>>24]^V[D>>16&255]^W[E>>8&255]^X[F&255]^B[U],L[D>>24]^V[E>>16&255]^W[F>>8&255]^X[C&255]^B[U+1],L[E>>24]^V[F>>16&255]^W[C>>8&255]^X[D&255]^B[U+2],L[F>>24]^V[C>>16&255]^W[D>>8&255]^X[E&255]^B[U+3]
	return b''.join(A.to_bytes(4)for A in[(K[C>>24]<<24|K[D>>16&255]<<16|K[E>>8&255]<<8|K[F&255])^B[40+A]for(A,(C,D,E,F))in enumerate(((C,D,E,F),(D,E,F,C),(E,F,C,D),(F,C,D,E)))])
e=y(bytes.fromhex('977c20934b3baadd3fba262d171e5f5c'))
u=y(bytes.fromhex('d19c41a875197a796528fe0f1cff1198'))
def AB(Z,t,r):
	B,C,D,F,G,z=e,L,V,W,X,K;f=B[40]>>24;M=(1<<24|3<<16|Z>>8)^B[0];N=B[3];c=[C[A&255^N>>24]^G[A>>8^B[2]&255]for A in range(r,r+E)];s=[]
	for x in range(t,t+E):
		P=((Z&255)<<24|x>>8)^B[1];O=(x&255)<<24^B[2];Q=C[M>>24]^D[P>>16&255]^F[O>>8&255]^G[N&255]^B[4];R=C[P>>24]^D[O>>16&255]^F[N>>8&255]^G[M&255]^B[5];S=C[O>>24]^D[N>>16&255]^F[M>>8&255]^G[P&255]^B[6];i=D[M>>16&255]^F[P>>8&255]^B[7];n=C[Q>>24]^D[R>>16&255]^F[S>>8&255]^B[8];y=C[R>>24]^D[S>>16&255]^G[Q&255]^B[9];o=C[S>>24]^F[Q>>8&255]^G[R&255]^B[10];m=D[Q>>16&255]^F[R>>8&255]^G[S&255]^B[11]
		for a in c:
			T=i^a;A,I,J,H=n^G[T&255],y^F[T>>8&255],o^D[T>>16&255],m^C[T>>24]
			for U in range(12,36,4):A,I,J,H=C[A>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[U],C[I>>24]^D[J>>16&255]^F[H>>8&255]^G[A&255]^B[U+1],C[J>>24]^D[H>>16&255]^F[A>>8&255]^G[I&255]^B[U+2],C[H>>24]^D[A>>16&255]^F[I>>8&255]^G[J&255]^B[U+3]
			g=C[A>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[36];s+=[(z[g>>24]^f)>>7]
	return s
def J(G):
	H=16*U;C,Q=[],0
	while B(C)<2:
		F=Y(e,6,0,G,Q)
		for A in range(0,16,2):
			D=F[A]<<8|F[A+1]
			if D<H and(C or all(D%A for A in(2,3,37))):C+=[D%U]
		Q+=1
	return C[:2]
def v(G,t):
	B=t*E//10;A=(t+1)*E//10-B;Q=0
	while a:
		for F in Y(u,4,0,G,Q):
			if F<256-256%A:return B+F%A
		Q+=1
c=[(v(2*A,A//10),v(2*A+1,A%10))for A in range(100)]
h=[A for A in range(E*E)if r(A,E)not in c]
n=[Y(e,2,3,A,0)[0]>>7 for A in range(100)]
def o(s):
	I=D((s>>17-A&1)<<A for A in range(18));E=I<<77
	for A in range(99,76,-1):
		if E>>A&1:E^=0x2c9352aa6cc054468311<<A-77
	F=E|I<<77;return[F>>A&1^n[A]for A in range(100)]
def t():
	B=2**64-1;J=0xa00ddf6c379149cb7fe9d6919bea814f
	def y():
		for A in range(1,B):
			D=E=F=0;C,H=J&B,J>>64
			for U in range(10):I=0xd2e7470ee14c6c93*A;M=0xca5a826395121157*E;A,D,E,F=M>>64^D^C,M&B,I>>64^F^H,I&B;C=C+0x9e3779b97f4a7c15&B;H=H+0xbb67ae8584caa73b&B
			for y in(A,D,E,F):yield y&4294967295;yield y>>32
	D=y()
	def f(A):
		C=next(D)*A
		while C&4294967295<2**32%A:C=next(D)*A
		return C>>32
	C=list(range(S))
	for A in range(S-1,0,-1):K=f(A+1);C[A],C[K]=C[K],C[A]
	F=[[]for A in range(S)]
	for(G,t)in enumerate([6,73,20,212,167,270,49,194,131,1075,1,0,2,3,3,2,1,1,0,1,0,0,1,0,2,3,1,0,0,4,0,0,7,2,0]):
		M=10 if G<10 else 3
		for U in range(t+1):p=[f(29)for A in range(M)];Q=[f(64)for A in range(M)]
		for(O,R)in zip(p,Q):
			for L in range(64):F[C[O*64+L]]+=[G*64+(L+R)%64]
	for E in range(S):F[E]+=[N+E,N+E-1]
	return[[A for A in A if not P[0]<=A<P[1]]for A in F]
p=t()
def AG(G):
	Q=[[.0]*B(A)for A in p]
	for U in range(T+1):
		if all(D(G[A]<0 for A in A)%2==0 for A in p):return G
		for(K,L)in zip(p,Q):
			M=[G[A]-B for(A,B)in zip(K,L)];E=F=1e30;N=O=0
			for(A,C)in enumerate(M):
				if C<0:O^=1;C=-C
				if C<E:E,F,N=C,E,A
				elif C<F:F=C
			E,F=E*R,F*R
			for(A,t)in enumerate(K):
				C=M[A];I=F if A==N else E
				if O^(C<0):I=-I
				L[A]=I;G[t]=C+I
def AH(G):
	Q=int(''.join('01'[G[A]<0]for A in range(P[0])),2);A,I=r(Q,2**32)
	if b((A<<4).to_bytes(264))!=I:return
	return r(A,1<<F)
z=[((1,0),(0,1),(0,0)),((0,1),(-1,0),(0,63)),((-1,0),(0,-1),(63,63)),((0,-1),(1,0),(63,0))]
class AI:
	def __init__(Q,c):
		G=b' \t\r\n';C=open(c,'rb').read();M,A=[],2
		if C[:2]!=b'P5':raise Exception('not a binary PGM (P5)')
		while B(M)<3:
			while C[A]in G:A+=1
			if C[A]==35:
				while C[A]not in b'\r\n':A+=1
				continue
			R=A
			while C[A]not in G:A+=1
			M+=[int(C[R:A])]
		Q.W,Q.H,H=M;Q.I=1+(H>255);Q.V,Q.Q,Q.C=C,A+1,Q.W*Q.I
	def Y(A,B):A.T=H(2,round(.7*B));A.X=H(1,A.T//4)
	def F(B,I,K,M):
		N,O,P=I;A=N+K*O+M*P;Q=B.T;C,G=int(A.real-Q/2+.5),int(A.imag-Q/2+.5)
		if C<0 or G<0 or C+Q>B.H or G+Q>B.W:return
		F=B.I;r=B.Q+C*B.C+G*F;return D(D(B.V[A:A+Q*F:B.X*F])for A in range(r,r+Q*B.C,B.X*B.C))
	def D(A):
		C=[.0]*51
		for(Q,P,V,W)in((A.I,A.C,A.W,A.H),(A.C,A.I,A.H,A.W)):
			X,r=min(1500,V-2),min(1500,W-2)
			for U in range(16):
				R=A.Q+(V-X)//2*Q+((W-r)//2+(2*U+1)*r//32)*P;s=A.V[R:R+X*Q:Q];K=[G(A-B)for(A,B)in zip(s,s[1:])];y=D(K)/(B(K)or 1);K=[A-y for A in K]
				for E in range(51):C[E]+=D(A*B for(A,B)in zip(K,K[E:]))
		if not C[0]:return
		C=[A/C[0]for A in C];N=[B+H(0,C[A-1]*(A>2),C[A+1])for(A,B)in enumerate(C[:50])];I=[A for A in range(2,49)if C[A-1]<=C[A]>=C[A+1]]
		if not I:return
		t=.4*H(N[A]for A in I)
		for E in I:
			if N[E]>=t and all(H(N[int(A*E*.94):int(A*E*1.06)+2])>=t for A in(2,3)if A*E*1.06+1<=48):break
		else:return
		t=.2*H(C[A]for A in I);S,M,J=E,0,0
		for U in range(1,48//E+1):
			F=round(U*S)
			if F>48:break
			F=H((F-1,F,F+1),key=lambda A:C[A]-9*(A>48))
			if F<2:break
			T,k,m=C[F-1:F+2];O=T-2*k+m
			if O>=0 or k<t:break
			M+=U*U;J+=U*(F+.5*(T-m)/O);S=J/M
		return S
	def o(T,O,P,M):
		F=[[.0]*8 for A in range(8)]
		for A in range(8):
			for E in range(8):
				I=[T.F(O,P+B+A/8-.5,M+F+E/8-.5)for B in range(-8,9)for F in range(-8,9)];I=[A for A in I if A is not C]
				if B(I)<20:return
				N=D(I)/B(I);F[A][E]=D((A-N)**2 for A in I)/B(I)
		W,A,E=H((F[A][E],A,E)for A in range(8)for E in range(8))
		def Y(A,C,B):O=A-2*C+B;return .0 if O>=0 else H(-.5,min(.5,.5*(A-B)/O))/8
		R=A/8-.5+Y(F[A-1][E],F[A][E],F[A-7][E]);J=E/8-.5+Y(F[A][E-1],F[A][E],F[A][E-7]);Q=min(min(A)for A in F);return W,R,J,W/H(Q,1e-09)
	def G(T,M,K):
		T.Y(K);J=()
		for L in range(-20,21):
			C=K*1j**(-L/180);E=M,C,1j*C;A=T.o(E,0,0)
			if A and(not J or A[0]>J[0][0]):J=A,E
		if J and J[0][3]>1.2:
			(W,X,Y,W),(F,C,H)=J;F=F+X*C+Y*H;I=[(0,0,F)];E=F,C,H;n,N=4,0
			while n<4000 and N<2:
				t=B(I)
				for(S,r)in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
					for U in(0,.25,-.25,.5,-.5):
						O,P=round(n*(S-r*U)),round(n*(r+S*U));A=T.o(E,O,P)
						if A and A[3]>1.2 and G(A[1])<.35 and G(A[2])<.35:I+=[(O,P,F+(O+A[1])*C+(P+A[2])*H)];break
				N=N+1 if B(I)==t else 0;F,C,H=E=q(I,E);n*=2
			I=[A for A in I for B in[F+A[0]*C+A[1]*H-A[2]]if B.real**2+B.imag**2<(.3*K)**2];F,C,H=E=q(I,E);Q,R=G(C),G(H)
			if B(I)>=12 and G(Q/K-1)<.06 and G(R/K-1)<.06 and G((C*H.conjugate()).real)<.035*Q*R:T.Y((Q+R)/2);return E
	def e(T,N,O,P):
		E=192;s=[[T.F(N,O+F,P+B)for B in range(E)]for F in range(E)];I=sorted(A for F in s for A in F if A is not C)
		if B(I)<E*E//2:return
		t=(I[B(I)//10]+I[B(I)*9//10])/2;K=[[2 if A is C else A<t for A in A]for A in s];A=C
		for U in range(4):
			(Q,X),(Y,R),(r,S)=z[U];L=[(r+Q*A+X*B,S+Y*A+R*B)for(A,B)in c];y=[(L[A],n[A])for A in range(95,100)]
			for F in range(128):
				for G in range(128):
					if any(K[F+A][G+B]!=C for((A,B),C)in y):continue
					H=0
					for x in range(77,95):h,M=L[x];H=H<<1|(K[F+h][G+M]^n[x])&1
					W=o(H);J=D(K[F+A][G+B]!=C for((A,B),C)in zip(L,W))
					if J<=13 and(A is C or J<A[0]):A=J,U,O+F,P+G,H
		return A
	def r(A,J,P,F):T,M,B=J;(G,C),(Y,X),(r,S)=z[A.B];K,L=E*(P[0]-A.U[0]),E*(P[1]-A.U[1]);Q=A.P[0]+G*K+C*L+r+F[0];R=A.P[1]+Y*K+X*L+S+F[1];return T+Q*M+R*B,G*M+Y*B,C*M+X*B
	def A(N,O,P,W,G,A=C):
		for F in G:
			M=N.r(O,P,F);L=[N.F(M,A,B)for(A,B)in c]
			if C not in L:
				J=D(A-2*A*B for(A,B)in zip(L,W))
				if A is C or J>A[0]:A=J,F,L
		return A
	def g(T,N,O,P,W):
		for(H,J)in((2,.25),(5,.5)):
			F=T.A(N,O,W,[(P[0]+G*J,P[1]+y*J)for G in range(-H,H+1)for y in range(-H,H+1)])
			if F is C:return
			for G in(J/2,J/4):A=F[1];F=T.A(N,O,W,((A[0]-G,A[1]),(A[0]+G,A[1]),(A[0],A[1]-G),(A[0],A[1]+G)),F)
			E,L=F[1:];I=[A for(A,B)in zip(L,W)if B];K=[A for(A,B)in zip(L,W)if not B];y=(D(I)/B(I)+D(K)/B(K))/2
			if D((A<y)!=B for(A,B)in zip(L,W))<=20:return E
	def f(T,O,P,R,S):M=T.r(O,P,R);s=[T.F(M,A,B)for A in range(E)for B in range(E)];I=[(s[A*E+B],C)for((A,B),C)in zip(c,S)];A=[A for(A,B)in I if B];F=[A for(A,B)in I if not B];K,L=D(A)/B(A),D(F)/B(F);Q=(D((A-K)**2 for A in A)+D((A-L)**2 for A in F))/B(I);G,N=(L-K)/H(Q,1e-09),(L+K)/2;return[.0 if A is C else H(-2e1,min(2e1,(A-N)*G))for A in s]
def q(I,S):
	C=[[.0]*4 for A in range(3)]
	for K in I:
		F=(1.,)+K
		for A in range(3):
			for E in range(4):C[A][E]+=F[A]*F[E]
	def D(N):A=[[C[K][3 if A==N else A]for A in range(3)]for K in range(3)];return A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1])-A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0])+A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0])
	B=D(3)
	if G(B)<1e-06*(C[1][1]*C[2][2]+1):return S
	return tuple(D(A)/B for A in range(3))
def w(F):
	A=1
	for K in range(F):A=A<<1^16777243*(A>>23)
	return A
def AJ(F):
	C={}
	for(H,J)in F.items():
		A=w(H)
		while A:
			K=A&-A
			if K not in C:C[K]=A,J;break
			A^=C[K][0];J^=C[K][1]
		if J>A:raise Exception('bad metadata')
	if B(C)<24 or B(F)<48:return
	E=0
	for K in sorted(C,reverse=a):A,J=C[K];E|=(J^(A&E).bit_count()&1)*K
	return E
class AK:
	def __init__(A,E):
		J=D((E>>1+A&1)<<17-A for A in range(18))
		if E&1|E>>19 or not 0<J<16385:raise Exception('unsupported volume')
		A.E,A.K=E,J;A.s={};A.z={};A.t=C
	def add(D,E,H):
		t='tile %d contradicts the tiles read before';K=D.s.get(E)
		if K is not C:
			if K!=H:raise Exception(t%E)
			return
		D.s[E]=H
		if D.t is not C:return
		if E<D.K:A=1<<D.K-1-E
		else:F=D.K+127>>7;A=int.from_bytes(b''.join(Y(e,7,0,E,B)for B in range(F)))>>128*F-D.K
		I=H
		while A:
			s=A&-A;J=D.z.get(s)
			if J is C:
				D.z[s]=A,I
				if B(D.z)==D.K:D.y()
				return
			A^=J[0];I^=J[1]
		if I:raise Exception(t%E)
	def y(D):
		X,B=D.K,F;s={};J=0
		for E in sorted(D.z,reverse=a):
			A,H=D.z[E];A^=E
			while A:K=A&-A;H^=s[K];A^=K
			s[E]=H;J=J<<B|H
		I=-X*B%8;C=(J<<I).to_bytes(X*B+I>>3);Q=int.from_bytes(C[32:36])
		if x(C[36:36+Q])!=C[:32]:raise Exception('the volume solves, but its SHA-256 is wrong')
		D.t=C[36:36+Q]
	def x(D):return'%d / %d symbols, %s'%(B(D.s),D.K,'done'if D.t is not C else'more')
class I:
	def __init__(D):D.J=C;D.N=[]
	def p(D,E):
		t='   ';F=AI(E);K=J=C;H=F.D();print('%s: pitch estimate %.2f px'%(E,H)if H else'%s: no pitch estimate'%E);H=H or 3.
		for X in sorted((1.4*1.08**B for B in range(29)),key=lambda A:G(A-H)):
			for(r,K)in enumerate(B for(Q,W)in((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3))for B in[F.G(F.H*Q+1j*F.W*W,X)]if B):
				J=D.v(F,K)
				if J or r:break
			if J:break
			print('%s: trial pitch %.2f px: no tile placed'%(E,X))
		if K is C:return'%s: no cell lattice found'%E
		if J is C:return'%s: no tile address found (another row, or a mirror image?)'%E
		h,j,z=K;O=G(z);print('%s: cell lattice, pitch %.3f px, angle %.1f deg, turn %d; %d tiles placed, decoding'%(E,(O+G(j))/2,z.real/O*57.3,90*F.B,B(J)));N,A=D.O,D.J;T=I=0
		for(P,R)in J.items():
			if(T,I)==(16,0):break
			x=N*Q+P[0]*M+P[1]
			if A is not C:
				if A.t is not C:break
				if x in A.s:continue
			T+=1;c=D.q(F,P,R,x,J,K)
			if T%20==0:print('.',end='',flush=a)
			if not c:continue
			I+=1;y=[(x,)+c]
			if A is C:
				D.N+=y;g=AJ({A:B for(A,B,C)in D.N})
				if g is C:continue
				A=D.J=AK(g);y=D.N
			for(q,k,n)in y:
				if(A.E&w(q)).bit_count()&1==k:A.add(q,n)
		p=A.s if A else{};s=sorted({A//Q for A in p}|{N})
		for L in range(0,B(s),2):
			print('\n'+t.join('page %-19d'%A for A in s[L:L+2]))
			for U in range(l):print(t.join(''.join('#'if x*Q+U*M+B in p else'o'if x==N and(U,B)in J else'.'for B in range(M))for x in s[L:L+2]))
		return'%s: page %d, %d/%d tiles placed, %d decoded, %d certified; %s'%(E,N,B(J),Q,T,I,A.x()if A else'more')
	def v(D,A,E):
		for(K,L)in((-96,-96),(-300,-96),(108,-96),(-96,-300),(-96,108),(-500,-96),(308,-96),(-96,-500),(-96,308)):
			I=A.e(E,K,L)
			if not I:continue
			X,A.B,*A.P,p=I;D.O,T=r(p,Q);A.U=r(T,M);C,F,G={},[],[A.U]
			for U in G:
				if not D.a(A,E,U,C):F+=[U]
				for(P,R)in((0,1),(1,0),(0,-1),(-1,0)):
					N=U[0]+P,U[1]+R
					if 0<=N[0]<l and 0<=N[1]<M and N not in G:G+=[N]
			for U in F:D.a(A,E,U,C)
			if B(C)>=3:return C
	def a(z,t,p,P,F,N=C):
		I=q([C[3]for(A,C)in F.items()if H(G(A[0]-P[0]),G(A[1]-P[1]))<3],C)
		for E in(1,2,3,4):
			A=[F[P[0]+G,P[1]+A]for G in range(-E,E+1)for A in range(-E,E+1)if(P[0]+G,P[1]+A)in F]
			if A:break
		U=4 if N==0 else 0;y=(D(A[U]for A in A)/B(A),D(A[U+1]for A in A)/B(A))if A else(0,0)
		if N==1 and not I:return
		O,y=(I,(0,0))if I and N!=0 else(p,y);n=t.g(O,P,y,o(z.O*Q+P[0]*M+P[1]))
		if n:J,X=[A[0]+31.5*(A[1]+A[2])for A in(t.r((0,1,1j),P,(0,0)),t.r(O,P,n))];S,L,K=p;r,R=X-S-J.real*L-J.imag*K,(L.conjugate()*K).imag;F[P]=n+(O,(J.real,J.imag,X),(r.conjugate()*K).imag/R,(L.conjugate()*r).imag/R)
		return n
	def q(D,A,B,C,H,F=C,I=C):
		t,R=C[2],o(H);O=AB(D.O,E*B[0],E*B[1]);Q,X=J(H);s=[h[(Q*A+X)%U]for A in range(U)]
		for G in((0,0),(.125,0),(-.125,0),(0,.125),(0,-.125)):
			L=A.f(t,B,(C[0]+G[0],C[1]+G[1]),R);y=[-L[A]if O[A]else L[A]for A in s];y[P[0]:P[0]]=[.0]*(P[1]-P[0]);y=AG(y);n=y and AH(y)
			if n:return n
		if F:
			K={A:C for(A,C)in F.items()if A!=B}
			if D.a(A,I,B,K,t is I):return D.q(A,B,K[B],H)
def O():
	D=I()
	while a:
		try:c=input('scan (PGM file; empty line ends): ').split()
		except EOFError:break
		if not c:break
		try:print(D.p(c[0]))
		except Exception as n:print('%s: %s'%(c[0],n))
		J=D.J
		if J and J.t is not C:G=J.t;print('volume complete: %d bytes, SHA-256 %s'%(B(G),x(G).hex()));A=G[0]+3;Q=A+int.from_bytes(G[A-2:A]);open('d.py','wb').write(d(int.from_bytes(G[A:Q]),b'',G[1:A-2]));open('d.ata','wb').write(G[Q:]);print('d.py and d.ata written; next: python3 d.py FOLDER');return
	print('volume not complete: '+D.J.x()if D.J else'no volume found')
O()
