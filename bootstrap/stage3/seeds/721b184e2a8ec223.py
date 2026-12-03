a=True
AH=divmod
H=max
G=abs
D=sum
C=None
B=len
E=64
c,M=35,24
Q=c*M
k,O=4096,2240
v=k-O
R=O-100-33
N=O-100,O
j=k-100
S,P=50,.8
F=[r for r in range(2,312)if all(r%A for A in range(2,r))]
I=[int((A<<64)**.5)&4294967295 for A in F[:8]]
z=[int((A<<96)**(1/3))&4294967295 for A in F]
def r(G):
	x=4294967295
	def A(A,r):return(A>>r|A<<32-r)&x
	s=I;m=B(G);G+=b'\x80'+bytes((55-m)%64)+(8*m).to_bytes(8)
	for y in range(0,B(G),64):
		C=[int.from_bytes(G[A:A+4])for A in range(y,y+64,4)]
		for E in range(16,64):Q,R=C[E-15],C[E-2];C+=[C[E-16]+C[E-7]+(A(Q,7)^A(Q,18)^Q>>3)+(A(R,17)^A(R,19)^R>>10)&x]
		D,K,L,S,Z,X,O,M=s
		for E in range(64):F=M+(A(Z,6)^A(Z,11)^A(Z,25))+(Z&X^~Z&O)+z[E]+C[E];N=(A(D,2)^A(D,13)^A(D,22))+(D&K^D&L^K&L);M,O,X,Z,S,L,K,D=O,X,Z,S+F&x,L,K,D,F+N&x
		s=[A+B&x for(A,B)in zip(s,(D,K,L,S,Z,X,O,M))]
	return b''.join(A.to_bytes(4)for A in s)
def e(A):return A<<1^(283 if A&128 else 0)
def A():
	C,L,A=[0]*255,[0]*256,1
	for E in range(255):C[E],L[A]=A,E;A^=e(A)
	return[(A>>4^A>>5^A>>6^A>>7^A>>8)&255^99 for E in range(256)for A in[(C[-L[E]%255]if E else 0)*257]]
K=A()
L=[e(A)<<24|A<<16|A<<8|e(A)^A for A in K]
X=[(A>>8|A<<24)&4294967295 for A in L]
V=[(A>>16|A<<16)&4294967295 for A in L]
W=[(A>>24|A<<8)&4294967295 for A in L]
def x(G):
	C=[int.from_bytes(G[A:A+4])for A in range(0,16,4)];A=1
	for E in range(4,44):
		F=C[E-1]
		if E%4==0:F=(K[F>>16&255]<<24|K[F>>8&255]<<16|K[F&255]<<8|K[F>>24])^A<<24;A=e(A)
		C+=[C[E-4]^F]
	return C
def b(B,I,A,Z,S):
	C,D,E,F=I<<24^A<<16^B[0],Z>>8^B[1],(Z&255)<<24^B[2],S<<24^B[3]
	for U in range(4,40,4):C,D,E,F=L[C>>24]^X[D>>16&255]^V[E>>8&255]^W[F&255]^B[U],L[D>>24]^X[E>>16&255]^V[F>>8&255]^W[C&255]^B[U+1],L[E>>24]^X[F>>16&255]^V[C>>8&255]^W[D&255]^B[U+2],L[F>>24]^X[C>>16&255]^V[D>>8&255]^W[E&255]^B[U+3]
	return b''.join(A.to_bytes(4)for A in[(K[C>>24]<<24|K[D>>16&255]<<16|K[E>>8&255]<<8|K[F&255])^B[40+A]for(A,(C,D,E,F))in enumerate(((C,D,E,F),(D,E,F,C),(E,F,C,D),(F,C,D,E)))])
g=x(bytes.fromhex('977c20934b3baadd3fba262d171e5f5c'))
s=x(bytes.fromhex('d19c41a875197a796528fe0f1cff1198'))
def AA(Z,y,r):
	B,C,D,G,F,s=g,L,X,V,W,K;t=B[40]>>24;A=(1<<24|3<<16|Z>>8)^B[0];M=B[3];b=[C[A&255^M>>24]^F[A>>8^B[2]&255]for A in range(r,r+E)];z=[]
	for x in range(y,y+E):
		T=((Z&255)<<24|x>>8)^B[1];O=(x&255)<<24^B[2];R=C[A>>24]^D[T>>16&255]^G[O>>8&255]^F[M&255]^B[4];N=C[T>>24]^D[O>>16&255]^G[M>>8&255]^F[A&255]^B[5];P=C[O>>24]^D[M>>16&255]^G[A>>8&255]^F[T&255]^B[6];c=D[A>>16&255]^G[T>>8&255]^B[7];m=C[R>>24]^D[N>>16&255]^G[P>>8&255]^B[8];h=C[N>>24]^D[P>>16&255]^F[R&255]^B[9];j=C[P>>24]^G[R>>8&255]^F[N&255]^B[10];k=D[R>>16&255]^G[N>>8&255]^F[P&255]^B[11]
		for v in b:
			S=c^v;Q,J,I,H=m^F[S&255],h^G[S>>8&255],j^D[S>>16&255],k^C[S>>24]
			for U in range(12,36,4):Q,J,I,H=C[Q>>24]^D[J>>16&255]^G[I>>8&255]^F[H&255]^B[U],C[J>>24]^D[I>>16&255]^G[H>>8&255]^F[Q&255]^B[U+1],C[I>>24]^D[H>>16&255]^G[Q>>8&255]^F[J&255]^B[U+2],C[H>>24]^D[Q>>16&255]^G[J>>8&255]^F[I&255]^B[U+3]
			e=C[Q>>24]^D[J>>16&255]^G[I>>8&255]^F[H&255]^B[36];z+=[(s[e>>24]^t)>>7]
	return z
def AB(G):
	x=16*j;C,Q=[],0
	while B(C)<2:
		D=b(g,6,0,G,Q)
		for A in range(0,16,2):
			F=D[A]<<8|D[A+1]
			if F<x and(C or all(F%A for A in(2,3,37))):C+=[F%j]
		Q+=1
	return C[:2]
def n(G,A):
	C=A*E//10;k=(A+1)*E//10-C;Q=0
	while a:
		for F in b(s,4,0,G,Q):
			if F<256-256%k:return C+F%k
		Q+=1
h=[(n(2*A,A//10),n(2*A+1,A%10))for A in range(100)]
t=[A for A in range(E*E)if AH(A,E)not in h]
m=[b(g,2,3,A,0)[0]>>7 for A in range(100)]
def w(s):
	I=D((s>>17-A&1)<<A for A in range(18));E=I<<77
	for A in range(99,76,-1):
		if E>>A&1:E^=0x2c9352aa6cc054468311<<A-77
	H=E|I<<77;return[H>>A&1^m[A]for A in range(100)]
def y():
	s=2**64-1;H=0xa00ddf6c379149cb7fe9d6919bea814f
	def y():
		for A in range(1,s):
			D=E=F=0;O,M=H&s,H>>64
			for U in range(10):I=0xd2e7470ee14c6c93*A;N=0xca5a826395121157*E;A,D,E,F=N>>64^D^O,N&s,I>>64^F^M,I&s;O=O+0x9e3779b97f4a7c15&s;M=M+0xbb67ae8584caa73b&s
			for r in(A,D,E,F):yield r&4294967295;yield r>>32
	D=y()
	def e(A):
		C=next(D)*A
		while C&4294967295<2**32%A:C=next(D)*A
		return C>>32
	C=list(range(v))
	for A in range(v-1,0,-1):x=e(A+1);C[A],C[x]=C[x],C[A]
	L=[[]for A in range(v)]
	for(G,Q)in enumerate([6,73,20,212,167,270,49,194,131,1075,1,0,2,3,3,2,1,1,0,1,0,0,1,0,2,3,1,0,0,4,0,0,7,2,0]):
		M=10 if G<10 else 3
		for U in range(Q+1):J=[e(29)for A in range(M)];I=[e(64)for A in range(M)]
		for(K,B)in zip(J,I):
			for F in range(64):L[C[K*64+F]]+=[G*64+(F+B)%64]
	for E in range(v):L[E]+=[O+E,O+E-1]
	return[[A for A in A if not N[0]<=A<N[1]]for A in L]
J=y()
def Y(C):
	H=[[.0]*B(A)for A in J]
	for U in range(S+1):
		if all(D(C[A]<0 for A in A)%2==0 for A in J):return C
		for(K,L)in zip(J,H):
			s=[C[A]-B for(A,B)in zip(K,L)];M=F=1e30;N=E=0
			for(G,A)in enumerate(s):
				if A<0:E^=1;A=-A
				if A<M:M,F,N=A,M,G
				elif A<F:F=A
			M,F=M*P,F*P
			for(G,Q)in enumerate(K):
				A=s[G];I=F if G==N else M
				if E^(A<0):I=-I
				L[G]=I;C[Q]=A+I
def AG(I):
	s=2**32-1
	for A in I:
		s=A^s
		for U in range(8):s=s>>1^3988292384*(s&1)
	return s^2**32-1
def l(C):
	H=int(''.join('01'[C[A]<0]for A in range(N[0])),2);A,E=AH(H,2**32)
	if AG((A<<4).to_bytes(264))!=E:return
	return AH(A,1<<R)
T=[((1,0),(0,1),(0,0)),((0,1),(-1,0),(0,63)),((-1,0),(0,-1),(63,63)),((0,-1),(1,0),(63,0))]
class AI:
	def __init__(F,s):
		D=b' \t\r\n';C=open(s,'rb').read();I,Q=[],2
		if C[:2]!=b'P5':raise Exception('not a binary PGM (P5)')
		while B(I)<3:
			while C[Q]in D:Q+=1
			if C[Q]==35:
				while C[Q]not in b'\r\n':Q+=1
				continue
			R=Q
			while C[Q]not in D:Q+=1
			I+=[int(C[R:Q])]
		F.W,F.X,A=I;F.V=1+(A>255);F.F,F.U,F.S=C,Q+1,F.W*F.V
	def n(F,Q):F.R=H(2,round(.7*Q));F.T=H(1,F.R//4)
	def b(F,K,L,H):
		M,O,P=K;t=M+L*O+H*P;I=F.R;A,E=int(t.real-I/2+.5),int(t.imag-I/2+.5)
		if A<0 or E<0 or A+I>F.X or E+I>F.W:return
		Q=F.V;y=F.U+A*F.S+E*Q;return D(D(F.F[A:A+I*Q:F.T*Q])for A in range(y,y+I*F.S,F.T*F.S))
	def D(F):
		C=[.0]*51
		for(Q,Y,V,W)in((F.V,F.S,F.W,F.X),(F.S,F.V,F.X,F.W)):
			X,T=min(1500,V-2),min(1500,W-2)
			for U in range(16):
				R=F.U+(V-X)//2*Q+((W-T)//2+(2*U+1)*T//32)*Y;s=F.F[R:R+X*Q:Q];K=[G(A-B)for(A,B)in zip(s,s[1:])];N=D(K)/(B(K)or 1);K=[A-N for A in K]
				for E in range(51):C[E]+=D(A*B for(A,B)in zip(K,K[E:]))
		if not C[0]:return
		C=[A/C[0]for A in C];z=[B+H(0,C[A-1]*(A>2),C[A+1])for(A,B)in enumerate(C[:50])];I=[A for A in range(2,49)if C[A-1]<=C[A]>=C[A+1]]
		if not I:return
		e=.4*H(z[A]for A in I)
		for E in I:
			if z[E]>=e and all(H(z[int(A*E*.94):int(A*E*1.06)+2])>=e for A in(2,3)if A*E*1.06+1<=48):break
		else:return
		e=.2*H(C[A]for A in I);M,O,P=E,0,0
		for U in range(1,48//E+1):
			A=round(U*M)
			if A>48:break
			A=H((A-1,A,A+1),key=lambda A:C[A]-9*(A>48))
			if A<2:break
			S,L,J=C[A-1:A+2];j=S-2*L+J
			if j>=0 or L<e:break
			O+=U*U;P+=U*(A+.5*(S-J)/j);M=P/O
		return M
	def l(L,N,O,P):
		s=[[.0]*8 for U in range(8)]
		for A in range(8):
			for E in range(8):
				I=[L.b(N,O+F+A/8-.5,P+U+E/8-.5)for F in range(-8,9)for U in range(-8,9)];I=[A for A in I if A is not C]
				if B(I)<20:return
				Q=D(I)/B(I);s[A][E]=D((A-Q)**2 for A in I)/B(I)
		M,A,E=H((s[A][E],A,E)for A in range(8)for E in range(8))
		def G(S,L,J):j=S-2*L+J;return .0 if j>=0 else H(-.5,min(.5,.5*(S-J)/j))/8
		F=A/8-.5+G(s[A-1][E],s[A][E],s[A-7][E]);J=E/8-.5+G(s[A][E-1],s[A][E],s[A][E-7]);T=min(min(E)for E in s);return M,F,J,M/H(T,1e-09)
	def y(F,C,E):
		F.n(E);J=()
		for U in range(-20,21):
			Q=E*1j**(-U/180);A=C,Q,1j*Q;s=F.l(A,0,0)
			if s and(not J or s[0]>J[0][0]):J=s,A
		if J and J[0][3]>1.2:
			(X,Y,V,X),(H,Q,L)=J;H=H+Y*Q+V*L;I=[(0,0,H)];A=H,Q,L;j,M=4,0
			while j<4000 and M<2:
				N=B(I)
				for(S,r)in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
					for W in(0,.25,-.25,.5,-.5):
						O,P=round(j*(S-r*W)),round(j*(r+S*W));s=F.l(A,O,P)
						if s and s[3]>1.2 and G(s[1])<.35 and G(s[2])<.35:I+=[(O,P,H+(O+s[1])*Q+(P+s[2])*L)];break
				M=M+1 if B(I)==N else 0;H,Q,L=A=p(I,A);j*=2
			I=[A for A in I for F in[H+A[0]*Q+A[1]*L-A[2]]if F.real**2+F.imag**2<(.3*E)**2];H,Q,L=A=p(I,A);q,R=G(Q),G(L)
			if B(I)>=12 and G(q/E-1)<.06 and G(R/E-1)<.06 and G((Q*L.conjugate()).real)<.035*q*R:F.n((q+R)/2);return A
	def e(L,N,O,P):
		M=192;b=[[L.b(N,O+F,P+E)for E in range(M)]for F in range(M)];K=sorted(A for F in b for A in F if A is not C)
		if B(K)<M*M//2:return
		e=(K[B(K)//10]+K[B(K)*9//10])/2;t=[[2 if A is C else A<e for A in F]for F in b];A=C
		for E in range(4):
			(V,X),(G,W),(q,a)=T[E];J=[(q+V*K+X*L,a+G*K+W*L)for(K,L)in h];z=[(J[E],m[E])for E in range(95,100)]
			for F in range(128):
				for r in range(128):
					if any(t[F+A][r+B]!=C for((A,B),C)in z):continue
					s=0
					for x in range(77,95):Q,R=J[x];s=s<<1|(t[F+Q][r+R]^m[x])&1
					S=w(s);I=D(t[F+A][r+B]!=C for((A,B),C)in zip(J,S))
					if I<=13 and(A is C or I<A[0]):A=I,E,O+F,P+r,s
		return A
	def Y(A,I,s,r):C,O,M=I;(V,X),(G,W),(q,a)=T[A.Q];K,L=E*(s[0]-A.E[0]),E*(s[1]-A.E[1]);F=A.P[0]+V*K+X*L+q+r[0];H=A.P[1]+G*K+W*L+a+r[1];return C+F*O+H*M,V*O+G*M,X*O+W*M
	def f(M,O,P,S,L,A=C):
		for E in L:
			N=M.Y(O,P,E);J=[M.b(N,A,B)for(A,B)in h]
			if C not in J:
				I=D(A-2*A*B for(A,B)in zip(J,S))
				if A is C or I>A[0]:A=I,E,J
		return A
	def G(L,N,O,P,S):
		for(H,I)in((2,.25),(5,.5)):
			A=L.f(N,O,S,[(P[0]+F*I,P[1]+E*I)for F in range(-H,H+1)for E in range(-H,H+1)])
			if A is C:return
			for r in(I/2,I/4):s=A[1];A=L.f(N,O,S,((s[0]-r,s[1]),(s[0]+r,s[1]),(s[0],s[1]-r),(s[0],s[1]+r)),A)
			M,J=A[1:];K=[A for(A,B)in zip(J,S)if B];F=[A for(A,B)in zip(J,S)if not B];T=(D(K)/B(K)+D(F)/B(F))/2
			if D((A<T)!=B for(A,B)in zip(J,S))<=20:return M
	def q(M,O,P,S,r):N=M.Y(O,P,S);J=[M.b(N,A,r)for A in range(E)for r in range(E)];A=[(J[A*E+B],C)for((A,B),C)in zip(h,r)];I=[A for(A,B)in A if B];F=[A for(A,B)in A if not B];Q,L=D(I)/B(I),D(F)/B(F);T=(D((A-Q)**2 for A in I)+D((A-L)**2 for A in F))/B(A);W,K=(L-Q)/H(T,1e-09),(L+Q)/2;return[.0 if A is C else H(-2e1,min(2e1,(A-K)*W))for A in J]
def p(I,s):
	C=[[.0]*4 for A in range(3)]
	for A in I:
		T=(1.,)+A
		for M in range(3):
			for E in range(4):C[M][E]+=T[M]*T[E]
	def D(F):s=[[C[M][3 if A==F else A]for A in range(3)]for M in range(3)];return s[0][0]*(s[1][1]*s[2][2]-s[1][2]*s[2][1])-s[0][1]*(s[1][0]*s[2][2]-s[1][2]*s[2][0])+s[0][2]*(s[1][0]*s[2][1]-s[1][1]*s[2][0])
	H=D(3)
	if G(H)<1e-06*(C[1][1]*C[2][2]+1):return s
	return tuple(D(F)/H for F in range(3))
def q(F):
	s=1
	for A in range(F):s=s<<1^16777243*(s>>23)
	return s
def AJ(F):
	C={}
	for(H,I)in F.items():
		A=q(H)
		while A:
			M=A&-A
			if M not in C:C[M]=A,I;break
			A^=C[M][0];I^=C[M][1]
		if I>A:raise Exception('bad metadata')
	if B(C)<24 or B(F)<48:return
	s=0
	for M in sorted(C,reverse=a):A,I=C[M];s|=(I^(A&s).bit_count()&1)*M
	return s
class AK:
	def __init__(F,s):
		I=D((s>>1+A&1)<<17-A for A in range(18))
		if s&1|s>>19 or not 0<I<16385:raise Exception('unsupported volume')
		F.H,F.g=s,I;F.z={};F.C={};F.t=C
	def add(D,E,s):
		T='tile %d contradicts the tiles read before';H=D.z.get(E)
		if H is not C:
			if H!=s:raise Exception(T%E)
			return
		D.z[E]=s
		if D.t is not C:return
		if E<D.g:A=1<<D.g-1-E
		else:S=D.g+127>>7;A=int.from_bytes(b''.join(b(g,7,0,E,y)for y in range(S)))>>128*S-D.g
		I=s
		while A:
			M=A&-A;J=D.C.get(M)
			if J is C:
				D.C[M]=A,I
				if B(D.C)==D.g:D.B()
				return
			A^=J[0];I^=J[1]
		if I:raise Exception(T%E)
	def B(D):
		X,S=D.g,R;C={};s=0
		for M in sorted(D.C,reverse=a):
			A,I=D.C[M];A^=M
			while A:x=A&-A;I^=C[x];A^=x
			C[M]=I;s=s<<S|I
		T=-X*S%8;J=(s<<T).to_bytes(X*S+T>>3);v=int.from_bytes(J[32:36])
		if r(J[36:36+v])!=J[:32]:raise Exception('the volume solves, but its SHA-256 is wrong')
		D.t=J[36:36+v]
	def x(D):return'%d / %d symbols, %s'%(B(D.z),D.g,'done'if D.t is not C else'more')
class U:
	def __init__(D):D.J=C;D.I=[]
	def s(D,E):
		T='   ';F=AI(E);A=I=C;s=F.D();print('%s: pitch estimate %.2f px'%(E,s)if s else'%s: no pitch estimate'%E);s=s or 3.
		for y in sorted((1.4*1.08**A for A in range(29)),key=lambda A:G(A-s)):
			for(h,A)in enumerate(s for(A,E)in((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3))for s in[F.y(F.X*A+1j*F.W*E,y)]if s):
				I=D.p(F,A)
				if I or h:break
			if I:break
			print('%s: trial pitch %.2f px: no tile placed'%(E,y))
		if A is C:return'%s: no cell lattice found'%E
		if I is C:return'%s: no tile address found (another row, or a mirror image?)'%E
		X,Y,R=A;L=G(R);print('%s: cell lattice, pitch %.3f px, angle %.1f deg, turn %d; %d tiles placed, decoding'%(E,(L+G(Y))/2,R.real/L*57.3,90*F.Q,B(I)));p,J=D.A,D.J;N=O=0
		for(P,k)in I.items():
			if(N,O)==(16,0):break
			x=p*Q+P[0]*M+P[1]
			if J is not C:
				if J.t is not C:break
				if x in J.z:continue
			N+=1;t=D.w(F,P,k,x,I,A)
			if N%20==0:print('.',end='',flush=a)
			if not t:continue
			O+=1;v=[(x,)+t]
			if J is C:
				D.I+=v;H=AJ({A:B for(A,B,I)in D.I})
				if H is C:continue
				J=D.J=AK(H);v=D.I
			for(S,z,r)in v:
				if(J.H&q(S)).bit_count()&1==z:J.add(S,r)
		e=J.z if J else{};K=sorted({A//Q for A in e}|{p})
		for U in range(0,B(K),2):
			print('\n'+T.join('page %-19d'%A for A in K[U:U+2]))
			for W in range(c):print(T.join(''.join('#'if x*Q+W*M+A in e else'o'if x==p and(W,A)in I else'.'for A in range(M))for x in K[U:U+2]))
		return'%s: page %d, %d/%d tiles placed, %d decoded, %d certified; %s'%(E,p,B(I),Q,N,O,J.x()if J else'more')
	def p(D,F,O):
		for(K,L)in((-96,-96),(-300,-96),(108,-96),(-96,-300),(-96,108),(-500,-96),(308,-96),(-96,-500),(-96,308)):
			C=F.e(O,K,L)
			if not C:continue
			S,F.Q,*F.P,H=C;D.A,E=AH(H,Q);F.E=AH(E,M);A,I,v={},[],[F.E]
			for s in v:
				if not D.r(F,O,s,A):I+=[s]
				for(P,k)in((0,1),(1,0),(0,-1),(-1,0)):
					J=s[0]+P,s[1]+k
					if 0<=J[0]<c and 0<=J[1]<M and J not in v:v+=[J]
			for s in I:D.r(F,O,s,A)
			if B(A)>=3:return A
	def r(J,Y,O,P,F,N=C):
		s=p([B[3]for(A,B)in F.items()if H(G(A[0]-P[0]),G(A[1]-P[1]))<3],C)
		for y in(1,2,3,4):
			I=[F[P[0]+U,P[1]+A]for U in range(-y,y+1)for A in range(-y,y+1)if(P[0]+U,P[1]+A)in F]
			if I:break
		x=4 if N==0 else 0;T=(D(A[x]for A in I)/B(I),D(A[x+1]for A in I)/B(I))if I else(0,0)
		if N==1 and not s:return
		X,T=(s,(0,0))if s and N!=0 else(O,T);A=Y.G(X,P,T,w(J.A*Q+P[0]*M+P[1]))
		if A:U,S=[s[0]+31.5*(s[1]+s[2])for s in(Y.Y((0,1,1j),P,(0,0)),Y.Y(X,P,A))];K,L,R=O;W,E=S-K-U.real*L-U.imag*R,(L.conjugate()*R).imag;F[P]=A+(X,(U.real,U.imag,S),(W.conjugate()*R).imag/E,(L.conjugate()*W).imag/E)
		return A
	def w(D,F,P,s,G,I=C,O=C):
		X,T=s[2],w(G);J=AA(D.A,E*P[0],E*P[1]);q,R=AB(G);K=[t[(q*U+R)%j]for U in range(j)]
		for r in((0,0),(.125,0),(-.125,0),(0,.125),(0,-.125)):
			L=F.q(X,P,(s[0]+r[0],s[1]+r[1]),T);C=[-L[A]if J[A]else L[A]for A in K];C[N[0]:N[0]]=[.0]*(N[1]-N[0]);C=Y(C);A=C and l(C)
			if A:return A
		if I:
			S={A:B for(A,B)in I.items()if A!=P}
			if D.r(F,O,P,S,X is O):return D.w(F,P,S[P],G)
def f():
	D=U()
	while a:
		try:s=input('scan (PGM file; empty line ends): ').split()
		except EOFError:break
		if not s:break
		try:print(D.s(s[0]))
		except Exception as v:print('%s: %s'%(s[0],v))
		J=D.J
		if J and J.t is not C:G=J.t;print('volume complete: %d bytes, SHA-256 %s'%(B(G),r(G).hex()));A=G[0]+3;E=A+int.from_bytes(G[A-2:A]);open('d.py','wb').write(d(int.from_bytes(G[A:E]),b'',G[1:A-2]));open('d.ata','wb').write(G[E:]);print('d.py and d.ata written; next: python3 d.py FOLDER');return
	print('volume not complete: '+D.J.x()if D.J else'no volume found')
f()
