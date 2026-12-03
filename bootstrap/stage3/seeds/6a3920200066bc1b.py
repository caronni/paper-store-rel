a=True
E=divmod
r=Exception
H=max
G=abs
D=sum
C=None
B=len
A=range
q,M=35,24
Q=q*M
F,N=4096,2240
b=F-N
i=N-100-33
k=N-100,N
c=F-100
t,s=50,.8
v=[i for i in A(2,312)if all(i%A for A in A(2,i))]
U=[int((A<<64)**.5)&4294967295 for A in v[:8]]
m=[int((A<<96)**(1/3))&4294967295 for A in v]
def w(M):
	x=4294967295
	def I(A,B):return(A>>B|A<<32-B)&x
	N=U;a=B(M);M+=b'\x80'+bytes((55-a)%64)+(8*a).to_bytes(8)
	for i in A(0,B(M),64):
		C=[int.from_bytes(M[A:A+4])for A in A(i,i+64,4)]
		for E in A(16,64):Q,R=C[E-15],C[E-2];C+=[C[E-16]+C[E-7]+(I(Q,7)^I(Q,18)^Q>>3)+(I(R,17)^I(R,19)^R>>10)&x]
		J,K,L,S,V,O,P,F=N
		for E in A(64):W=F+(I(V,6)^I(V,11)^I(V,25))+(V&O^~V&P)+m[E]+C[E];D=(I(J,2)^I(J,13)^I(J,22))+(J&K^J&L^K&L);F,P,O,V,S,L,K,J=P,O,V,S+W&x,L,K,J,W+D&x
		N=[A+B&x for(A,B)in zip(N,(J,K,L,S,V,O,P,F))]
	return b''.join(A.to_bytes(4)for A in N)
def I(A):return A<<1^(283 if A&128 else 0)
def J():
	K,L,B=[0]*255,[0]*256,1
	for E in A(255):K[E],L[B]=B,E;B^=I(B)
	return[(A>>4^A>>5^A>>6^A>>7^A>>8)&255^99 for E in A(256)for A in[(K[-L[E]%255]if E else 0)*257]]
K=J()
L=[I(A)<<24|A<<16|A<<8|I(A)^A for A in K]
V=[(A>>8|A<<24)&4294967295 for A in L]
W=[(A>>16|A<<16)&4294967295 for A in L]
X=[(A>>24|A<<8)&4294967295 for A in L]
def x(M):
	C=[int.from_bytes(M[A:A+4])for A in A(0,16,4)];B=1
	for E in A(4,44):
		F=C[E-1]
		if E%4==0:F=(K[F>>16&255]<<24|K[F>>8&255]<<16|K[F&255]<<8|K[F>>24])^B<<24;B=I(B)
		C+=[C[E-4]^F]
	return C
def f(B,I,J,H,M):
	C,D,E,F=I<<24^J<<16^B[0],H>>8^B[1],(H&255)<<24^B[2],M<<24^B[3]
	for U in A(4,40,4):C,D,E,F=L[C>>24]^V[D>>16&255]^W[E>>8&255]^X[F&255]^B[U],L[D>>24]^V[E>>16&255]^W[F>>8&255]^X[C&255]^B[U+1],L[E>>24]^V[F>>16&255]^W[C>>8&255]^X[D&255]^B[U+2],L[F>>24]^V[C>>16&255]^W[D>>8&255]^X[E&255]^B[U+3]
	return b''.join(A.to_bytes(4)for A in[(K[C>>24]<<24|K[D>>16&255]<<16|K[E>>8&255]<<8|K[F&255])^B[40+A]for(A,(C,D,E,F))in enumerate(((C,D,E,F),(D,E,F,C),(E,F,C,D),(F,C,D,E)))])
e=x(bytes.fromhex('977c20934b3baadd3fba262d171e5f5c'))
T=x(bytes.fromhex('d19c41a875197a796528fe0f1cff1198'))
def AA(r,a,b):
	B,C,D,F,G,z=e,L,V,W,X,K;Y=B[40]>>24;M=(1<<24|3<<16|r>>8)^B[0];N=B[3];t=[C[E&255^N>>24]^G[E>>8^B[2]&255]for E in A(b,b+64)];c=[]
	for y in A(a,a+64):
		O=((r&255)<<24|y>>8)^B[1];P=(y&255)<<24^B[2];Q=C[M>>24]^D[O>>16&255]^F[P>>8&255]^G[N&255]^B[4];R=C[O>>24]^D[P>>16&255]^F[N>>8&255]^G[M&255]^B[5];S=C[P>>24]^D[N>>16&255]^F[M>>8&255]^G[O&255]^B[6];x=D[M>>16&255]^F[O>>8&255]^B[7];s=C[Q>>24]^D[R>>16&255]^F[S>>8&255]^B[8];k=C[R>>24]^D[S>>16&255]^G[Q&255]^B[9];h=C[S>>24]^F[Q>>8&255]^G[R&255]^B[10];m=D[Q>>16&255]^F[R>>8&255]^G[S&255]^B[11]
		for i in t:
			T=x^i;E,I,J,H=s^G[T&255],k^F[T>>8&255],h^D[T>>16&255],m^C[T>>24]
			for U in A(12,36,4):E,I,J,H=C[E>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[U],C[I>>24]^D[J>>16&255]^F[H>>8&255]^G[E&255]^B[U+1],C[J>>24]^D[H>>16&255]^F[E>>8&255]^G[I&255]^B[U+2],C[H>>24]^D[E>>16&255]^F[I>>8&255]^G[J&255]^B[U+3]
			p=C[E>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[36];c+=[(z[p>>24]^Y)>>7]
	return c
def AB(G):
	x=16*c;C,D=[],0
	while B(C)<2:
		F=f(e,6,0,G,D)
		for U in A(0,16,2):
			i=F[U]<<8|F[U+1]
			if i<x and(C or all(i%A for A in(2,3,37))):C+=[i%c]
		D+=1
	return C[:2]
def l(G,E):
	B=E*64//10;C=(E+1)*64//10-B;D=0
	while a:
		for i in f(T,4,0,G,D):
			if i<256-256%C:return B+i%C
		D+=1
h=[(l(2*A,A//10),l(2*A+1,A%10))for A in A(100)]
S=[A for A in A(64*64)if E(A,64)not in h]
Y=[f(e,2,3,A,0)[0]>>7 for A in A(100)]
def n(C):
	I=D((C>>17-A&1)<<A for A in A(18));B=I<<77
	for E in A(99,76,-1):
		if B>>E&1:B^=0x2c9352aa6cc054468311<<E-77
	F=B|I<<77;return[F>>A&1^Y[A]for A in A(100)]
def O():
	B=2**64-1;J=0xa00ddf6c379149cb7fe9d6919bea814f
	def f():
		for C in A(1,B):
			D=E=F=0;K,H=J&B,J>>64
			for y in A(10):I=0xd2e7470ee14c6c93*C;O=0xca5a826395121157*E;C,D,E,F=O>>64^D^K,O&B,I>>64^F^H,I&B;K=K+0x9e3779b97f4a7c15&B;H=H+0xbb67ae8584caa73b&B
			for r in(C,D,E,F):yield r&4294967295;yield r>>32
	D=f()
	def e(C):
		B=next(D)*C
		while B&4294967295<2**32%C:B=next(D)*C
		return B>>32
	C=list(A(b))
	for E in A(b-1,0,-1):K=e(E+1);C[E],C[K]=C[K],C[E]
	F=[[]for A in A(b)]
	for(n,i)in enumerate([6,73,20,212,167,270,49,194,131,1075,1,0,2,3,3,2,1,1,0,1,0,0,1,0,2,3,1,0,0,4,0,0,7,2,0]):
		a=10 if n<10 else 3
		for X in A(i+1):o=[e(29)for A in A(a)];Q=[e(64)for A in A(a)]
		for(O,W)in zip(o,Q):
			for U in A(64):F[C[O*64+U]]+=[n*64+(U+W)%64]
	for G in A(b):F[G]+=[N+G,N+G-1]
	return[[A for A in A if not k[0]<=A<k[1]]for A in F]
o=O()
def P(c):
	Q=[[.0]*B(A)for A in o]
	for U in A(t+1):
		if all(D(c[A]<0 for A in A)%2==0 for A in o):return c
		for(K,L)in zip(o,Q):
			M=[c[A]-B for(A,B)in zip(K,L)];E=F=1e30;H=O=0
			for(G,C)in enumerate(M):
				if C<0:O^=1;C=-C
				if C<E:E,F,H=C,E,G
				elif C<F:F=C
			E,F=E*s,F*s
			for(G,i)in enumerate(K):
				C=M[G];I=F if G==H else E
				if O^(C<0):I=-I
				L[G]=I;c[i]=C+I
def AG(C):
	B=2**32-1
	for E in C:
		B=E^B
		for U in A(8):B=B>>1^3988292384*(B&1)
	return B^2**32-1
def AH(C):
	Q=int(''.join('01'[C[A]<0]for A in A(k[0])),2);B,I=E(Q,2**32)
	if AG((B<<4).to_bytes(264))!=I:return
	return E(B,1<<i)
z=[((1,0),(0,1),(0,0)),((0,1),(-1,0),(0,63)),((-1,0),(0,-1),(63,63)),((0,-1),(1,0),(63,0))]
class AI:
	def __init__(C,s):
		F=b' \t\r\n';D=open(s,'rb').read();E,G=[],2
		if D[:2]!=b'P5':raise r('not a binary PGM (P5)')
		while B(E)<3:
			while D[G]in F:G+=1
			if D[G]==35:
				while D[G]not in b'\r\n':G+=1
				continue
			I=G
			while D[G]not in F:G+=1
			E+=[int(D[I:G])]
		C.W,C.X,H=E;C.P=1+(H>255);C.C,C.U,C.T=D,G+1,C.W*C.P
	def f(B,D):B.R=H(2,round(.7*D));B.Q=H(1,B.R//4)
	def l(B,K,L,M):
		N,O,H=K;E=N+L*O+M*H;Q=B.R;C,G=int(E.real-Q/2+.5),int(E.imag-Q/2+.5)
		if C<0 or G<0 or C+Q>B.X or G+Q>B.W:return
		F=B.P;a=B.U+C*B.T+G*F;return D(D(B.C[A:A+Q*F:B.Q*F])for A in A(a,a+Q*B.T,B.Q*B.T))
	def D(E):
		C=[.0]*51
		for(K,h,V,W)in((E.P,E.T,E.W,E.X),(E.T,E.P,E.X,E.W)):
			Q,R=min(1500,V-2),min(1500,W-2)
			for U in A(16):
				O=E.U+(V-Q)//2*K+((W-R)//2+(2*U+1)*R//32)*h;J=E.C[O:O+Q*K:K];M=[G(A-B)for(A,B)in zip(J,J[1:])];x=D(M)/(B(M)or 1);M=[A-x for A in M]
				for F in A(51):C[F]+=D(A*B for(A,B)in zip(M,M[F:]))
		if not C[0]:return
		C=[A/C[0]for A in C];L=[B+H(0,C[A-1]*(A>2),C[A+1])for(A,B)in enumerate(C[:50])];I=[A for A in A(2,49)if C[A-1]<=C[A]>=C[A+1]]
		if not I:return
		N=.4*H(L[A]for A in I)
		for F in I:
			if L[F]>=N and all(H(L[int(U*F*.94):int(U*F*1.06)+2])>=N for U in(2,3)if U*F*1.06+1<=48):break
		else:return
		N=.2*H(C[A]for A in I);S,p,a=F,0,0
		for U in A(1,48//F+1):
			T=round(U*S)
			if T>48:break
			T=H((T-1,T,T+1),key=lambda A:C[A]-9*(A>48))
			if T<2:break
			r,i,k=C[T-1:T+2];P=r-2*i+k
			if P>=0 or i<N:break
			p+=U*U;a+=U*(T+.5*(r-k)/P);S=a/p
		return S
	def Y(T,U,N,P):
		V=[[.0]*8 for U in A(8)]
		for E in A(8):
			for F in A(8):
				I=[T.l(U,N+G+E/8-.5,P+B+F/8-.5)for G in A(-8,9)for B in A(-8,9)];I=[A for A in I if A is not C]
				if B(I)<20:return
				a=D(I)/B(I);V[E][F]=D((A-a)**2 for A in I)/B(I)
		J,E,F=H((V[E][F],E,F)for E in A(8)for F in A(8))
		def Y(A,C,F):P=A-2*C+F;return .0 if P>=0 else H(-.5,min(.5,.5*(A-F)/P))/8
		O=E/8-.5+Y(V[E-1][F],V[E][F],V[E-7][F]);S=F/8-.5+Y(V[E][F-1],V[E][F],V[E][F-7]);R=min(min(y)for y in V);return J,O,S,J/H(R,1e-09)
	def r(b,V,M):
		b.f(M);J=()
		for x in A(-20,21):
			C=M*1j**(-x/180);E=V,C,1j*C;D=b.Y(E,0,0)
			if D and(not J or D[0]>J[0][0]):J=D,E
		if J and J[0][3]>1.2:
			(W,X,Y,W),(F,C,H)=J;F=F+X*C+Y*H;I=[(0,0,F)];E=F,C,H;n,K=4,0
			while n<4000 and K<2:
				a=B(I)
				for(S,T)in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
					for U in(0,.25,-.25,.5,-.5):
						O,P=round(n*(S-T*U)),round(n*(T+S*U));D=b.Y(E,O,P)
						if D and D[3]>1.2 and G(D[1])<.35 and G(D[2])<.35:I+=[(O,P,F+(O+D[1])*C+(P+D[2])*H)];break
				K=K+1 if B(I)==a else 0;F,C,H=E=p(I,E);n*=2
			I=[A for A in I for E in[F+A[0]*C+A[1]*H-A[2]]if E.real**2+E.imag**2<(.3*M)**2];F,C,H=E=p(I,E);Q,R=G(C),G(H)
			if B(I)>=12 and G(Q/M-1)<.06 and G(R/M-1)<.06 and G((C*H.conjugate()).real)<.035*Q*R:b.f((Q+R)/2);return E
	def t(T,U,N,P):
		I=192;K=[[T.l(U,N+F,P+B)for B in A(I)]for F in A(I)];E=sorted(A for I in K for A in I if A is not C)
		if B(E)<I*I//2:return
		O=(E[B(E)//10]+E[B(E)*9//10])/2;L=[[2 if A is C else A<O for A in A]for A in K];S=C
		for x in A(4):
			(W,X),(r,Q),(q,c)=z[x];M=[(q+W*A+X*B,c+r*A+Q*B)for(A,B)in h];s=[(M[A],Y[A])for A in A(95,100)]
			for F in A(128):
				for G in A(128):
					if any(L[F+A][G+B]!=C for((A,B),C)in s):continue
					H=0
					for y in A(77,95):b,R=M[y];H=H<<1|(L[F+b][G+R]^Y[y])&1
					i=n(H);J=D(L[F+A][G+B]!=C for((A,B),C)in zip(M,i))
					if J<=13 and(S is C or J<S[0]):S=J,x,N+F,P+G,H
		return S
	def n(E,F,s,D):T,B,C=F;(G,H),(I,J),(O,P)=z[E.E];K,L=64*(s[0]-E.S[0]),64*(s[1]-E.S[1]);S=E.V[0]+G*K+H*L+O+D[0];M=E.V[1]+I*K+J*L+P+D[1];return T+S*B+M*C,G*B+I*C,H*B+J*C
	def G(E,I,J,K,L,S=C):
		for B in L:
			T=E.n(I,J,B);M=[E.l(T,A,B)for(A,B)in h]
			if C not in M:
				a=D(A-2*A*B for(A,B)in zip(M,K))
				if S is C or a>S[0]:S=a,B,M
		return S
	def y(M,N,O,V,E):
		for(H,J)in((2,.25),(5,.5)):
			F=M.G(N,O,E,[(V[0]+G*J,V[1]+C*J)for G in A(-H,H+1)for C in A(-H,H+1)])
			if F is C:return
			for r in(J/2,J/4):s=F[1];F=M.G(N,O,E,((s[0]-r,s[1]),(s[0]+r,s[1]),(s[0],s[1]-r),(s[0],s[1]+r)),F)
			S,K=F[1:];I=[A for(A,B)in zip(K,E)if B];L=[A for(A,B)in zip(K,E)if not B];R=(D(I)/B(I)+D(L)/B(L))/2
			if D((A<R)!=B for(A,B)in zip(K,E))<=20:return S
	def x(M,N,O,P,Q):T=M.n(N,O,P);v=[M.l(T,B,C)for B in A(64)for C in A(64)];I=[(v[A*64+B],C)for((A,B),C)in zip(h,Q)];E=[A for(A,B)in I if B];F=[A for(A,B)in I if not B];K,L=D(E)/B(E),D(F)/B(F);R=(D((A-K)**2 for A in E)+D((A-L)**2 for A in F))/B(I);W,a=(L-K)/H(R,1e-09),(L+K)/2;return[.0 if A is C else H(-2e1,min(2e1,(A-a)*W))for A in v]
def p(I,c):
	C=[[.0]*4 for A in A(3)]
	for K in I:
		V=(1.,)+K
		for B in A(3):
			for E in A(4):C[B][E]+=V[B]*V[E]
	def D(H):J=[[C[B][3 if G==H else G]for G in A(3)]for B in A(3)];return J[0][0]*(J[1][1]*J[2][2]-J[1][2]*J[2][1])-J[0][1]*(J[1][0]*J[2][2]-J[1][2]*J[2][0])+J[0][2]*(J[1][0]*J[2][1]-J[1][1]*J[2][0])
	F=D(3)
	if G(F)<1e-06*(C[1][1]*C[2][2]+1):return c
	return tuple(D(E)/F for E in A(3))
def y(b):
	F=1
	for E in A(b):F=F<<1^16777243*(F>>23)
	return F
def AJ(E):
	C={}
	for(H,J)in E.items():
		I=y(H)
		while I:
			K=I&-I
			if K not in C:C[K]=I,J;break
			I^=C[K][0];J^=C[K][1]
		if J>I:raise r('bad metadata')
	if B(C)<24 or B(E)<48:return
	F=0
	for K in sorted(C,reverse=a):I,J=C[K];F|=(J^(I&F).bit_count()&1)*K
	return F
class AK:
	def __init__(B,E):
		F=D((E>>1+B&1)<<17-B for B in A(18))
		if E&1|E>>19 or not 0<F<16385:raise r('unsupported volume')
		B.O,B.H=E,F;B.s={};B.L={};B.I=C
	def add(D,E,H):
		h='tile %d contradicts the tiles read before';K=D.s.get(E)
		if K is not C:
			if K!=H:raise r(h%E)
			return
		D.s[E]=H
		if D.I is not C:return
		if E<D.H:F=1<<D.H-1-E
		else:L=D.H+127>>7;F=int.from_bytes(b''.join(f(e,7,0,E,F)for F in A(L)))>>128*L-D.H
		I=H
		while F:
			i=F&-F;J=D.L.get(i)
			if J is C:
				D.L[i]=F,I
				if B(D.L)==D.H:D.A()
				return
			F^=J[0];I^=J[1]
		if I:raise r(h%E)
	def A(b):
		Q,B=b.H,i;s={};D=0
		for E in sorted(b.L,reverse=a):
			F,H=b.L[E];F^=E
			while F:G=F&-F;H^=s[G];F^=G
			s[E]=H;D=D<<B|H
		I=-Q*B%8;C=(D<<I).to_bytes(Q*B+I>>3);S=int.from_bytes(C[32:36])
		if w(C[36:36+S])!=C[:32]:raise r('the volume solves, but its SHA-256 is wrong')
		b.I=C[36:36+S]
	def B(D):return'%d / %d symbols, %s'%(B(D.s),D.H,'done'if D.I is not C else'more')
class R:
	def __init__(F):F.F=C;F.v=[]
	def q(F,E):
		h='   ';T=AI(E);K=J=C;H=T.D();print('%s: pitch estimate %.2f px'%(E,H)if H else'%s: no pitch estimate'%E);H=H or 3.
		for X in sorted((1.4*1.08**B for B in A(29)),key=lambda A:G(A-H)):
			for(i,K)in enumerate(E for(A,B)in((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3))for E in[T.r(T.X*A+1j*T.W*B,X)]if E):
				J=F.w(T,K)
				if J or i:break
			if J:break
			print('%s: trial pitch %.2f px: no tile placed'%(E,X))
		if K is C:return'%s: no cell lattice found'%E
		if J is C:return'%s: no tile address found (another row, or a mirror image?)'%E
		r,Y,R=K;W=G(R);print('%s: cell lattice, pitch %.3f px, angle %.1f deg, turn %d; %d tiles placed, decoding'%(E,(W+G(Y))/2,R.real/W*57.3,90*T.E,B(J)));N,D=F.g,F.F;O=P=0
		for(S,p)in J.items():
			if(O,P)==(16,0):break
			I=N*Q+S[0]*M+S[1]
			if D is not C:
				if D.I is not C:break
				if I in D.s:continue
			O+=1;s=F.e(T,S,p,I,J,K)
			if O%20==0:print('.',end='',flush=a)
			if not s:continue
			P+=1;t=[(I,)+s]
			if D is C:
				F.v+=t;k=AJ({A:B for(A,B,C)in F.v})
				if k is C:continue
				D=F.F=AK(k);t=F.v
			for(b,m,n)in t:
				if(D.O&y(b)).bit_count()&1==m:D.add(b,n)
		V=D.s if D else{};L=sorted({x//Q for x in V}|{N})
		for x in A(0,B(L),2):
			print('\n'+h.join('page %-19d'%A for A in L[x:x+2]))
			for U in A(q):print(h.join(''.join('#'if G*Q+U*M+B in V else'o'if G==N and(U,B)in J else'.'for B in A(M))for G in L[x:x+2]))
		return'%s: page %d, %d/%d tiles placed, %d decoded, %d certified; %s'%(E,N,B(J),Q,O,P,D.B()if D else'more')
	def w(b,T,U):
		for(K,L)in((-96,-96),(-300,-96),(108,-96),(-96,-300),(-96,108),(-500,-96),(308,-96),(-96,-500),(-96,308)):
			I=T.t(U,K,L)
			if not I:continue
			O,T.E,*T.V,P=I;b.g,V=E(P,Q);T.S=E(V,M);D,F,t={},[],[T.S]
			for C in t:
				if not b.p(T,U,C,D):F+=[C]
				for(G,H)in((0,1),(1,0),(0,-1),(-1,0)):
					J=C[0]+G,C[1]+H
					if 0<=J[0]<q and 0<=J[1]<M and J not in t:t+=[J]
			for C in F:b.p(T,U,C,D)
			if B(D)>=3:return D
	def p(Y,J,P,E,I,c=C):
		O=p([B[3]for(A,B)in I.items()if H(G(A[0]-E[0]),G(A[1]-E[1]))<3],C)
		for r in(1,2,3,4):
			F=[I[E[0]+G,E[1]+C]for G in A(-r,r+1)for C in A(-r,r+1)if(E[0]+G,E[1]+C)in I]
			if F:break
		x=4 if c==0 else 0;R=(D(A[x]for A in F)/B(F),D(A[x+1]for A in F)/B(F))if F else(0,0)
		if c==1 and not O:return
		N,R=(O,(0,0))if O and c!=0 else(P,R);K=J.y(N,E,R,n(Y.g*Q+E[0]*M+E[1]))
		if K:L,S=[C[0]+31.5*(C[1]+C[2])for C in(J.n((0,1,1j),E,(0,0)),J.n(N,E,K))];b,T,U=P;W,V=S-b-L.real*T-L.imag*U,(T.conjugate()*U).imag;I[E]=K+(N,(L.real,L.imag,S),(W.conjugate()*U).imag/V,(T.conjugate()*W).imag/V)
		return K
	def e(D,F,E,C,H,I=C,s=C):
		Q,R=C[2],n(H);L=AA(D.g,64*E[0],64*E[1]);W,a=AB(H);v=[S[(W*A+a)%c]for A in A(c)]
		for x in((0,0),(.125,0),(-.125,0),(0,.125),(0,-.125)):
			M=F.x(Q,E,(C[0]+x[0],C[1]+x[1]),R);J=[-M[A]if L[A]else M[A]for A in v];J[k[0]:k[0]]=[.0]*(k[1]-k[0]);J=P(J);K=J and AH(J)
			if K:return K
		if I:
			O={K:L for(K,L)in I.items()if K!=E}
			if D.p(F,s,E,O,Q is s):return D.e(F,E,O[E],H)
def g():
	F=R()
	while a:
		try:s=input('scan (PGM file; empty line ends): ').split()
		except EOFError:break
		if not s:break
		try:print(F.q(s[0]))
		except r as t:print('%s: %s'%(s[0],t))
		D=F.F
		if D and D.I is not C:M=D.I;print('volume complete: %d bytes, SHA-256 %s'%(B(M),w(M).hex()));A=M[0]+3;L=A+int.from_bytes(M[A-2:A]);open('d.py','wb').write(d(int.from_bytes(M[A:L]),b'',M[1:A-2]));open('d.ata','wb').write(M[L:]);print('d.py and d.ata written; next: python3 d.py FOLDER');return
	print('volume not complete: '+F.F.B()if F.F else'no volume found')
g()
