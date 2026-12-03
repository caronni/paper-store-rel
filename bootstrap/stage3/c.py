j=True
G=divmod
H=max
AH=abs
D=sum
C=None
B=len
E=64
a,M=35,24
Q=a*M
A,O=4096,2240
S=A-O
R=O-100-33
c=O-100,O
k=A-100
T,P=50,.8
F=[r for r in range(2,312)if all(r%A for A in range(2,r))]
I=[int((A<<64)**.5)&4294967295 for A in F[:8]]
z=[int((A<<96)**(1/3))&4294967295 for A in F]
def w(G):
	x=4294967295
	def U(A,r):return(A>>r|A<<32-r)&x
	s=I;m=B(G);G+=b'\x80'+bytes((55-m)%64)+(8*m).to_bytes(8)
	for r in range(0,B(G),64):
		C=[int.from_bytes(G[A:A+4])for A in range(r,r+64,4)]
		for E in range(16,64):Q,R=C[E-15],C[E-2];C+=[C[E-16]+C[E-7]+(U(Q,7)^U(Q,18)^Q>>3)+(U(R,17)^U(R,19)^R>>10)&x]
		D,K,L,S,Z,N,O,M=s
		for E in range(64):F=M+(U(Z,6)^U(Z,11)^U(Z,25))+(Z&N^~Z&O)+z[E]+C[E];A=(U(D,2)^U(D,13)^U(D,22))+(D&K^D&L^K&L);M,O,N,Z,S,L,K,D=O,N,Z,S+F&x,L,K,D,F+A&x
		s=[A+B&x for(A,B)in zip(s,(D,K,L,S,Z,N,O,M))]
	return b''.join(A.to_bytes(4)for A in s)
def e(A):return A<<1^(283 if A&128 else 0)
def Z():
	C,D,A=[0]*255,[0]*256,1
	for E in range(255):C[E],D[A]=A,E;A^=e(A)
	return[(A>>4^A>>5^A>>6^A>>7^A>>8)&255^99 for E in range(256)for A in[(C[-D[E]%255]if E else 0)*257]]
K=Z()
L=[e(A)<<24|A<<16|A<<8|e(A)^A for A in K]
W=[(A>>8|A<<24)&4294967295 for A in L]
V=[(A>>16|A<<16)&4294967295 for A in L]
X=[(A>>24|A<<8)&4294967295 for A in L]
def x(G):
	C=[int.from_bytes(G[A:A+4])for A in range(0,16,4)];A=1
	for E in range(4,44):
		F=C[E-1]
		if E%4==0:F=(K[F>>16&255]<<24|K[F>>8&255]<<16|K[F&255]<<8|K[F>>24])^A<<24;A=e(A)
		C+=[C[E-4]^F]
	return C
def b(B,I,J,Z,H):
	C,D,E,F=I<<24^J<<16^B[0],Z>>8^B[1],(Z&255)<<24^B[2],H<<24^B[3]
	for U in range(4,40,4):C,D,E,F=L[C>>24]^W[D>>16&255]^V[E>>8&255]^X[F&255]^B[U],L[D>>24]^W[E>>16&255]^V[F>>8&255]^X[C&255]^B[U+1],L[E>>24]^W[F>>16&255]^V[C>>8&255]^X[D&255]^B[U+2],L[F>>24]^W[C>>16&255]^V[D>>8&255]^X[E&255]^B[U+3]
	return b''.join(A.to_bytes(4)for A in[(K[C>>24]<<24|K[D>>16&255]<<16|K[E>>8&255]<<8|K[F&255])^B[40+A]for(A,(C,D,E,F))in enumerate(((C,D,E,F),(D,E,F,C),(E,F,C,D),(F,C,D,E)))])
g=x(bytes.fromhex('977c20934b3baadd3fba262d171e5f5c'))
s=x(bytes.fromhex('d19c41a875197a796528fe0f1cff1198'))
def U(Z,s,r):
	B,C,D,F,G,a=g,L,W,V,X,K;v=B[40]>>24;A=(1<<24|3<<16|Z>>8)^B[0];M=B[3];b=[C[A&255^M>>24]^G[A>>8^B[2]&255]for A in range(r,r+E)];z=[]
	for y in range(s,s+E):
		T=((Z&255)<<24|y>>8)^B[1];O=(y&255)<<24^B[2];R=C[A>>24]^D[T>>16&255]^F[O>>8&255]^G[M&255]^B[4];N=C[T>>24]^D[O>>16&255]^F[M>>8&255]^G[A&255]^B[5];S=C[O>>24]^D[M>>16&255]^F[A>>8&255]^G[T&255]^B[6];c=D[A>>16&255]^F[T>>8&255]^B[7];m=C[R>>24]^D[N>>16&255]^F[S>>8&255]^B[8];j=C[N>>24]^D[S>>16&255]^G[R&255]^B[9];k=C[S>>24]^F[R>>8&255]^G[N&255]^B[10];h=D[R>>16&255]^F[N>>8&255]^G[S&255]^B[11]
		for x in b:
			P=c^x;Q,I,J,H=m^G[P&255],j^F[P>>8&255],k^D[P>>16&255],h^C[P>>24]
			for U in range(12,36,4):Q,I,J,H=C[Q>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[U],C[I>>24]^D[J>>16&255]^F[H>>8&255]^G[Q&255]^B[U+1],C[J>>24]^D[H>>16&255]^F[Q>>8&255]^G[I&255]^B[U+2],C[H>>24]^D[Q>>16&255]^F[I>>8&255]^G[J&255]^B[U+3]
			e=C[Q>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[36];z+=[(a[e>>24]^v)>>7]
	return z
def AB(G):
	x=16*k;C,Q=[],0
	while B(C)<2:
		F=b(g,6,0,G,Q)
		for A in range(0,16,2):
			D=F[A]<<8|F[A+1]
			if D<x and(C or all(D%A for A in(2,3,37))):C+=[D%k]
		Q+=1
	return C[:2]
def l(G,r):
	C=r*E//10;k=(r+1)*E//10-C;Q=0
	while j:
		for A in b(s,4,0,G,Q):
			if A<256-256%k:return C+A%k
		Q+=1
h=[(l(2*A,A//10),l(2*A+1,A%10))for A in range(100)]
N=[A for A in range(E*E)if G(A,E)not in h]
m=[b(g,2,3,A,0)[0]>>7 for A in range(100)]
def n(s):
	H=D((s>>17-A&1)<<A for A in range(18));E=H<<77
	for A in range(99,76,-1):
		if E>>A&1:E^=0x2c9352aa6cc054468311<<A-77
	e=E|H<<77;return[e>>A&1^m[A]for A in range(100)]
def r():
	s=2**64-1;x=0xa00ddf6c379149cb7fe9d6919bea814f
	def r():
		for A in range(1,s):
			D=E=F=0;O,M=x&s,x>>64
			for U in range(10):H=0xd2e7470ee14c6c93*A;I=0xca5a826395121157*E;A,D,E,F=I>>64^D^O,I&s,H>>64^F^M,H&s;O=O+0x9e3779b97f4a7c15&s;M=M+0xbb67ae8584caa73b&s
			for r in(A,D,E,F):yield r&4294967295;yield r>>32
	D=r()
	def e(A):
		C=next(D)*A
		while C&4294967295<2**32%A:C=next(D)*A
		return C>>32
	C=list(range(S))
	for U in range(S-1,0,-1):H=e(U+1);C[U],C[H]=C[H],C[U]
	L=[[]for A in range(S)]
	for(G,Q)in enumerate([6,73,20,212,167,270,49,194,131,1075,1,0,2,3,3,2,1,1,0,1,0,0,1,0,2,3,1,0,0,4,0,0,7,2,0]):
		M=10 if G<10 else 3
		for y in range(Q+1):I=[e(29)for A in range(M)];z=[e(64)for A in range(M)]
		for(A,B)in zip(I,z):
			for F in range(64):L[C[A*64+F]]+=[G*64+(F+B)%64]
	for E in range(S):L[E]+=[O+E,O+E-1]
	return[[A for A in A if not c[0]<=A<c[1]]for A in L]
J=r()
def Y(C):
	H=[[.0]*B(A)for A in J]
	for U in range(T+1):
		if all(D(C[A]<0 for A in A)%2==0 for A in J):return C
		for(K,L)in zip(J,H):
			s=[C[A]-B for(A,B)in zip(K,L)];O=F=1e30;N=E=0
			for(G,A)in enumerate(s):
				if A<0:E^=1;A=-A
				if A<O:O,F,N=A,O,G
				elif A<F:F=A
			O,F=O*P,F*P
			for(G,Q)in enumerate(K):
				A=s[G];I=F if G==N else O
				if E^(A<0):I=-I
				L[G]=I;C[Q]=A+I
def AG(I):
	s=2**32-1
	for E in I:
		s=E^s
		for A in range(8):s=s>>1^3988292384*(s&1)
	return s^2**32-1
def q(C):
	H=int(''.join('01'[C[A]<0]for A in range(c[0])),2);A,I=G(H,2**32)
	if AG((A<<4).to_bytes(264))!=I:return
	return G(A,1<<R)
o=[((1,0),(0,1),(0,0)),((0,1),(-1,0),(0,63)),((-1,0),(0,-1),(63,63)),((0,-1),(1,0),(63,0))]
class AI:
	def __init__(H,s):
		F=b' \t\r\n';C=open(s,'rb').read();I,Q=[],2
		if C[:2]!=b'P5':raise Exception('not a binary PGM (P5)')
		while B(I)<3:
			while C[Q]in F:Q+=1
			if C[Q]==35:
				while C[Q]not in b'\r\n':Q+=1
				continue
			P=Q
			while C[Q]not in F:Q+=1
			I+=[int(C[P:Q])]
		H.X,H.W,A=I;H.V=1+(A>255);H.F,H.T,H.S=C,Q+1,H.X*H.V
	def n(F,Q):F.E=H(2,round(.7*Q));F.R=H(1,F.E//4)
	def b(F,K,L,R):
		M,O,P=K;z=M+L*O+R*P;E=F.E;A,B=int(z.real-E/2+.5),int(z.imag-E/2+.5)
		if A<0 or B<0 or A+E>F.W or B+E>F.X:return
		Q=F.V;s=F.T+A*F.S+B*Q;return D(D(F.F[A:A+E*Q:F.R*Q])for A in range(s,s+E*F.S,F.R*F.S))
	def D(F):
		C=[.0]*51
		for(Q,V,Y,W)in((F.V,F.S,F.X,F.W),(F.S,F.V,F.W,F.X)):
			X,T=min(1500,Y-2),min(1500,W-2)
			for U in range(16):
				P=F.T+(Y-X)//2*Q+((W-T)//2+(2*U+1)*T//32)*V;s=F.F[P:P+X*Q:Q];K=[AH(A-B)for(A,B)in zip(s,s[1:])];h=D(K)/(B(K)or 1);K=[A-h for A in K]
				for E in range(51):C[E]+=D(A*B for(A,B)in zip(K,K[E:]))
		if not C[0]:return
		C=[A/C[0]for A in C];z=[B+H(0,C[A-1]*(A>2),C[A+1])for(A,B)in enumerate(C[:50])];I=[A for A in range(2,49)if C[A-1]<=C[A]>=C[A+1]]
		if not I:return
		x=.4*H(z[A]for A in I)
		for E in I:
			if z[E]>=x and all(H(z[int(y*E*.94):int(y*E*1.06)+2])>=x for y in(2,3)if y*E*1.06+1<=48):break
		else:return
		x=.2*H(C[A]for A in I);M,O,N=E,0,0
		for U in range(1,48//E+1):
			A=round(U*M)
			if A>48:break
			A=H((A-1,A,A+1),key=lambda A:C[A]-9*(A>48))
			if A<2:break
			S,L,R=C[A-1:A+2];y=S-2*L+R
			if y>=0 or L<x:break
			O+=U*U;N+=U*(A+.5*(S-R)/y);M=N/O
		return M
	def l(F,N,O,P):
		s=[[.0]*8 for U in range(8)]
		for A in range(8):
			for E in range(8):
				I=[F.b(N,O+U+A/8-.5,P+B+E/8-.5)for U in range(-8,9)for B in range(-8,9)];I=[A for A in I if A is not C]
				if B(I)<20:return
				Q=D(I)/B(I);s[A][E]=D((A-Q)**2 for A in I)/B(I)
		M,A,E=H((s[A][E],A,E)for A in range(8)for E in range(8))
		def U(S,L,R):y=S-2*L+R;return .0 if y>=0 else H(-.5,min(.5,.5*(S-R)/y))/8
		S=A/8-.5+U(s[A-1][E],s[A][E],s[A-7][E]);L=E/8-.5+U(s[A][E-1],s[A][E],s[A][E-7]);T=min(min(A)for A in s);return M,S,L,M/H(T,1e-09)
	def r(H,C,D):
		H.n(D);s=()
		for U in range(-20,21):
			Q=D*1j**(-U/180);E=C,Q,1j*Q;A=H.l(E,0,0)
			if A and(not s or A[0]>s[0][0]):s=A,E
		if s and s[0][3]>1.2:
			(X,Y,V,X),(F,Q,L)=s;F=F+Y*Q+V*L;I=[(0,0,F)];E=F,Q,L;j,M=4,0
			while j<4000 and M<2:
				N=B(I)
				for(S,r)in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
					for W in(0,.25,-.25,.5,-.5):
						O,P=round(j*(S-r*W)),round(j*(r+S*W));A=H.l(E,O,P)
						if A and A[3]>1.2 and AH(A[1])<.35 and AH(A[2])<.35:I+=[(O,P,F+(O+A[1])*Q+(P+A[2])*L)];break
				M=M+1 if B(I)==N else 0;F,Q,L=E=p(I,E);j*=2
			I=[A for A in I for E in[F+A[0]*Q+A[1]*L-A[2]]if E.real**2+E.imag**2<(.3*D)**2];F,Q,L=E=p(I,E);T,R=AH(Q),AH(L)
			if B(I)>=12 and AH(T/D-1)<.06 and AH(R/D-1)<.06 and AH((Q*L.conjugate()).real)<.035*T*R:H.n((T+R)/2);return E
	def q(H,N,O,P):
		M=192;b=[[H.b(N,O+F,P+B)for B in range(M)]for F in range(M)];I=sorted(A for B in b for A in B if A is not C)
		if B(I)<M*M//2:return
		T=(I[B(I)//10]+I[B(I)*9//10])/2;K=[[2 if A is C else A<T for A in B]for B in b];A=C
		for E in range(4):
			(V,X),(G,W),(q,a)=o[E];J=[(q+V*K+X*L,a+G*K+W*L)for(K,L)in h];z=[(J[E],m[E])for E in range(95,100)]
			for F in range(128):
				for r in range(128):
					if any(K[F+A][r+B]!=C for((A,B),C)in z):continue
					s=0
					for y in range(77,95):Q,R=J[y];s=s<<1|(K[F+Q][r+R]^m[y])&1
					S=n(s);L=D(K[F+A][r+B]!=C for((A,B),C)in zip(J,S))
					if L<=13 and(A is C or L<A[0]):A=L,E,O+F,P+r,s
		return A
	def Y(H,x,s,A):C,Q,M=x;(V,X),(G,W),(F,P)=o[H.Q];K,L=E*(s[0]-H.c[0]),E*(s[1]-H.c[1]);T=H.P[0]+V*K+X*L+F+A[0];J=H.P[1]+G*K+W*L+P+A[1];return C+T*Q+J*M,V*Q+G*M,X*Q+W*M
	def G(M,O,P,S,I,A=C):
		for E in I:
			s=M.Y(O,P,E);J=[M.b(s,A,B)for(A,B)in h]
			if C not in J:
				L=D(A-2*A*B for(A,B)in zip(J,S))
				if A is C or L>A[0]:A=L,E,J
		return A
	def U(H,N,O,P,S):
		for(Q,W)in((2,.25),(5,.5)):
			A=H.G(N,O,S,[(P[0]+y*W,P[1]+r*W)for y in range(-Q,Q+1)for r in range(-Q,Q+1)])
			if A is C:return
			for r in(W/2,W/4):s=A[1];A=H.G(N,O,S,((s[0]-r,s[1]),(s[0]+r,s[1]),(s[0],s[1]-r),(s[0],s[1]+r)),A)
			M,J=A[1:];F=[A for(A,B)in zip(J,S)if B];I=[A for(A,B)in zip(J,S)if not B];T=(D(F)/B(F)+D(I)/B(I))/2
			if D((A<T)!=B for(A,B)in zip(J,S))<=20:return M
	def f(M,O,P,S,r):s=M.Y(O,P,S);J=[M.b(s,A,B)for A in range(E)for B in range(E)];A=[(J[A*E+B],C)for((A,B),C)in zip(h,r)];F=[A for(A,B)in A if B];I=[A for(A,B)in A if not B];Q,L=D(F)/B(F),D(I)/B(I);T=(D((A-Q)**2 for A in F)+D((A-L)**2 for A in I))/B(A);W,R=(L-Q)/H(T,1e-09),(L+Q)/2;return[.0 if A is C else H(-2e1,min(2e1,(A-R)*W))for A in J]
def p(I,z):
	C=[[.0]*4 for A in range(3)]
	for M in I:
		s=(1.,)+M
		for A in range(3):
			for E in range(4):C[A][E]+=s[A]*s[E]
	def D(F):s=[[C[M][3 if A==F else A]for A in range(3)]for M in range(3)];return s[0][0]*(s[1][1]*s[2][2]-s[1][2]*s[2][1])-s[0][1]*(s[1][0]*s[2][2]-s[1][2]*s[2][0])+s[0][2]*(s[1][0]*s[2][1]-s[1][1]*s[2][0])
	L=D(3)
	if AH(L)<1e-06*(C[1][1]*C[2][2]+1):return z
	return tuple(D(F)/L for F in range(3))
def f(F):
	s=1
	for M in range(F):s=s<<1^16777243*(s>>23)
	return s
def v(F):
	C={}
	for(K,L)in F.items():
		A=f(K)
		while A:
			M=A&-A
			if M not in C:C[M]=A,L;break
			A^=C[M][0];L^=C[M][1]
		if L>A:raise Exception('bad metadata')
	if B(C)<24 or B(F)<48:return
	s=0
	for M in sorted(C,reverse=j):A,L=C[M];s|=(L^(A&s).bit_count()&1)*M
	return s
class AJ:
	def __init__(H,s):
		L=D((s>>1+A&1)<<17-A for A in range(18))
		if s&1|s>>19 or not 0<L<16385:raise Exception('unsupported volume')
		H.J,H.A=s,L;H.I={};H.L={};H.K=C
	def add(D,E,s):
		Y='tile %d contradicts the tiles read before';K=D.I.get(E)
		if K is not C:
			if K!=s:raise Exception(Y%E)
			return
		D.I[E]=s
		if D.K is not C:return
		if E<D.A:A=1<<D.A-1-E
		else:c=D.A+127>>7;A=int.from_bytes(b''.join(b(g,7,0,E,y)for y in range(c)))>>128*c-D.A
		I=s
		while A:
			M=A&-A;L=D.L.get(M)
			if L is C:
				D.L[M]=A,I
				if B(D.L)==D.A:D.B()
				return
			A^=L[0];I^=L[1]
		if I:raise Exception(Y%E)
	def B(D):
		X,E=D.A,R;L={};s=0
		for M in sorted(D.L,reverse=j):
			A,I=D.L[M];A^=M
			while A:C=A&-A;I^=L[C];A^=C
			L[M]=I;s=s<<E|I
		T=-X*E%8;b=(s<<T).to_bytes(X*E+T>>3);v=int.from_bytes(b[32:36])
		if w(b[36:36+v])!=b[:32]:raise Exception('the volume solves, but its SHA-256 is wrong')
		D.K=b[36:36+v]
	def e(D):return'%d / %d symbols, %s'%(B(D.I),D.A,'done'if D.K is not C else'more')
class y:
	def __init__(D):D.C=C;D.N=[]
	def v(D,E):
		Y='   ';F=AI(E);K=I=C;s=F.D();print('%s: pitch estimate %.2f px'%(E,s)if s else'%s: no pitch estimate'%E);s=s or 3.
		for y in sorted((1.4*1.08**s for s in range(29)),key=lambda A:AH(A-s)):
			for(h,K)in enumerate(s for(A,E)in((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3))for s in[F.r(F.W*A+1j*F.X*E,y)]if s):
				I=D.p(F,K)
				if I or h:break
			if I:break
			print('%s: trial pitch %.2f px: no tile placed'%(E,y))
		if K is C:return'%s: no cell lattice found'%E
		if I is C:return'%s: no tile address found (another row, or a mirror image?)'%E
		X,T,R=K;O=AH(R);print('%s: cell lattice, pitch %.3f px, angle %.1f deg, turn %d; %d tiles placed, decoding'%(E,(O+AH(T))/2,R.real/O*57.3,90*F.Q,B(I)));N,L=D.O,D.C;J=H=0
		for(P,k)in I.items():
			if(J,H)==(16,0):break
			x=N*Q+P[0]*M+P[1]
			if L is not C:
				if L.K is not C:break
				if x in L.I:continue
			J+=1;c=D.w(F,P,k,x,I,K)
			if J%20==0:print('.',end='',flush=j)
			if not c:continue
			H+=1;b=[(x,)+c]
			if L is C:
				D.N+=b;m=v({A:B for(A,B,C)in D.N})
				if m is C:continue
				L=D.C=AJ(m);b=D.N
			for(S,z,r)in b:
				if(L.J&f(S)).bit_count()&1==z:L.add(S,r)
		e=L.I if L else{};G=sorted({A//Q for A in e}|{N})
		for A in range(0,B(G),2):
			print('\n'+Y.join('page %-19d'%A for A in G[A:A+2]))
			for W in range(a):print(Y.join(''.join('#'if x*Q+W*M+A in e else'o'if x==N and(W,A)in I else'.'for A in range(M))for x in G[A:A+2]))
		return'%s: page %d, %d/%d tiles placed, %d decoded, %d certified; %s'%(E,N,B(I),Q,J,H,L.e()if L else'more')
	def p(D,F,H):
		for(K,L)in((-96,-96),(-300,-96),(108,-96),(-96,-300),(-96,108),(-500,-96),(308,-96),(-96,-500),(-96,308)):
			I=F.q(H,K,L)
			if not I:continue
			O,F.Q,*F.P,J=I;D.O,E=G(J,Q);F.c=G(E,M);A,z,C={},[],[F.c]
			for s in C:
				if not D.t(F,H,s,A):z+=[s]
				for(P,k)in((0,1),(1,0),(0,-1),(-1,0)):
					x=s[0]+P,s[1]+k
					if 0<=x[0]<a and 0<=x[1]<M and x not in C:C+=[x]
			for s in z:D.t(F,H,s,A)
			if B(A)>=3:return A
	def t(X,Y,V,P,F,J=C):
		s=p([B[3]for(A,B)in F.items()if H(AH(A[0]-P[0]),AH(A[1]-P[1]))<3],C)
		for r in(1,2,3,4):
			I=[F[P[0]+W,P[1]+A]for W in range(-r,r+1)for A in range(-r,r+1)if(P[0]+W,P[1]+A)in F]
			if I:break
		x=4 if J==0 else 0;T=(D(A[x]for A in I)/B(I),D(A[x+1]for A in I)/B(I))if I else(0,0)
		if J==1 and not s:return
		O,T=(s,(0,0))if s and J!=0 else(V,T);A=Y.U(O,P,T,n(X.O*Q+P[0]*M+P[1]))
		if A:E,G=[s[0]+31.5*(s[1]+s[2])for s in(Y.Y((0,1,1j),P,(0,0)),Y.Y(O,P,A))];K,L,S=V;W,R=G-K-E.real*L-E.imag*S,(L.conjugate()*S).imag;F[P]=A+(O,(E.real,E.imag,G),(W.conjugate()*S).imag/R,(L.conjugate()*W).imag/R)
		return A
	def w(D,F,H,s,G,I=C,J=C):
		M,T=s[2],n(G);m=U(D.O,E*H[0],E*H[1]);W,R=AB(G);b=[N[(W*M+R)%k]for M in range(k)]
		for x in((0,0),(.125,0),(-.125,0),(0,.125),(0,-.125)):
			P=F.f(M,H,(s[0]+x[0],s[1]+x[1]),T);A=[-P[x]if m[x]else P[x]for x in b];A[c[0]:c[0]]=[.0]*(c[1]-c[0]);A=Y(A);C=A and q(A)
			if C:return C
		if I:
			L={A:B for(A,B)in I.items()if A!=H}
			if D.t(F,J,H,L,M is J):return D.w(F,H,L[H],G)
def t():
	D=y()
	while j:
		try:c=input('scan (PGM file; empty line ends): ').split()
		except EOFError:break
		if not c:break
		try:print(D.v(c[0]))
		except Exception as v:print('%s: %s'%(c[0],v))
		L=D.C
		if L and L.K is not C:s=L.K;print('volume complete: %d bytes, SHA-256 %s'%(B(s),w(s).hex()));A=s[0]+3;E=A+int.from_bytes(s[A-2:A]);open('d.py','wb').write(d(int.from_bytes(s[A:E]),b'',s[1:A-2]));open('d.ata','wb').write(s[E:]);print('d.py and d.ata written; next: python3 d.py FOLDER');return
	print('volume not complete: '+D.C.e()if D.C else'no volume found')
t()
