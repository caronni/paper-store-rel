a=True
Y=divmod
H=max
G=abs
D=sum
C=None
B=len
E=64
j,M=35,24
Q=j*M
k,O=4096,2240
S=k-O
R=O-100-33
N=O-100,O
c=k-100
t,P=50,.8
F=[t for t in range(2,312)if all(t%A for A in range(2,t))]
I=[int((A<<64)**.5)&4294967295 for A in F[:8]]
z=[int((A<<96)**(1/3))&4294967295 for A in F]
def w(G):
	H=4294967295
	def A(A,B):return(A>>B|A<<32-B)&H
	N=I;r=B(G);G+=b'\x80'+bytes((55-r)%64)+(8*r).to_bytes(8)
	for t in range(0,B(G),64):
		C=[int.from_bytes(G[A:A+4])for A in range(t,t+64,4)]
		for E in range(16,64):Q,R=C[E-15],C[E-2];C+=[C[E-16]+C[E-7]+(A(Q,7)^A(Q,18)^Q>>3)+(A(R,17)^A(R,19)^R>>10)&H]
		D,K,L,S,Z,O,P,M=N
		for E in range(64):F=M+(A(Z,6)^A(Z,11)^A(Z,25))+(Z&O^~Z&P)+z[E]+C[E];y=(A(D,2)^A(D,13)^A(D,22))+(D&K^D&L^K&L);M,P,O,Z,S,L,K,D=P,O,Z,S+F&H,L,K,D,F+y&H
		N=[A+B&H for(A,B)in zip(N,(D,K,L,S,Z,O,P,M))]
	return b''.join(A.to_bytes(4)for A in N)
def e(A):return A<<1^(283 if A&128 else 0)
def y():
	C,L,B=[0]*255,[0]*256,1
	for E in range(255):C[E],L[B]=B,E;B^=e(B)
	return[(A>>4^A>>5^A>>6^A>>7^A>>8)&255^99 for E in range(256)for A in[(C[-L[E]%255]if E else 0)*257]]
K=y()
L=[e(A)<<24|A<<16|A<<8|e(A)^A for A in K]
V=[(A>>8|A<<24)&4294967295 for A in L]
W=[(A>>16|A<<16)&4294967295 for A in L]
X=[(A>>24|A<<8)&4294967295 for A in L]
def x(G):
	C=[int.from_bytes(G[A:A+4])for A in range(0,16,4)];B=1
	for E in range(4,44):
		F=C[E-1]
		if E%4==0:F=(K[F>>16&255]<<24|K[F>>8&255]<<16|K[F&255]<<8|K[F>>24])^B<<24;B=e(B)
		C+=[C[E-4]^F]
	return C
def b(B,I,J,Z,H):
	C,D,E,F=I<<24^J<<16^B[0],Z>>8^B[1],(Z&255)<<24^B[2],H<<24^B[3]
	for U in range(4,40,4):C,D,E,F=L[C>>24]^V[D>>16&255]^W[E>>8&255]^X[F&255]^B[U],L[D>>24]^V[E>>16&255]^W[F>>8&255]^X[C&255]^B[U+1],L[E>>24]^V[F>>16&255]^W[C>>8&255]^X[D&255]^B[U+2],L[F>>24]^V[C>>16&255]^W[D>>8&255]^X[E&255]^B[U+3]
	return b''.join(A.to_bytes(4)for A in[(K[C>>24]<<24|K[D>>16&255]<<16|K[E>>8&255]<<8|K[F&255])^B[40+A]for(A,(C,D,E,F))in enumerate(((C,D,E,F),(D,E,F,C),(E,F,C,D),(F,C,D,E)))])
g=x(bytes.fromhex('977c20934b3baadd3fba262d171e5f5c'))
s=x(bytes.fromhex('d19c41a875197a796528fe0f1cff1198'))
def AA(Z,t,r):
	B,C,D,F,G,z=g,L,V,W,X,K;y=B[40]>>24;M=(1<<24|3<<16|Z>>8)^B[0];N=B[3];c=[C[A&255^N>>24]^G[A>>8^B[2]&255]for A in range(r,r+E)];s=[]
	for x in range(t,t+E):
		P=((Z&255)<<24|x>>8)^B[1];O=(x&255)<<24^B[2];Q=C[M>>24]^D[P>>16&255]^F[O>>8&255]^G[N&255]^B[4];R=C[P>>24]^D[O>>16&255]^F[N>>8&255]^G[M&255]^B[5];S=C[O>>24]^D[N>>16&255]^F[M>>8&255]^G[P&255]^B[6];i=D[M>>16&255]^F[P>>8&255]^B[7];h=C[Q>>24]^D[R>>16&255]^F[S>>8&255]^B[8];o=C[R>>24]^D[S>>16&255]^G[Q&255]^B[9];k=C[S>>24]^F[Q>>8&255]^G[R&255]^B[10];m=D[Q>>16&255]^F[R>>8&255]^G[S&255]^B[11]
		for a in c:
			T=i^a;A,I,J,H=h^G[T&255],o^F[T>>8&255],k^D[T>>16&255],m^C[T>>24]
			for U in range(12,36,4):A,I,J,H=C[A>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[U],C[I>>24]^D[J>>16&255]^F[H>>8&255]^G[A&255]^B[U+1],C[J>>24]^D[H>>16&255]^F[A>>8&255]^G[I&255]^B[U+2],C[H>>24]^D[A>>16&255]^F[I>>8&255]^G[J&255]^B[U+3]
			e=C[A>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[36];s+=[(z[e>>24]^y)>>7]
	return s
def AB(G):
	H=16*c;C,Q=[],0
	while B(C)<2:
		F=b(g,6,0,G,Q)
		for A in range(0,16,2):
			D=F[A]<<8|F[A+1]
			if D<H and(C or all(D%A for A in(2,3,37))):C+=[D%c]
		Q+=1
	return C[:2]
def n(G,A):
	B=A*E//10;C=(A+1)*E//10-B;Q=0
	while a:
		for F in b(s,4,0,G,Q):
			if F<256-256%C:return B+F%C
		Q+=1
i=[(n(2*A,A//10),n(2*A+1,A%10))for A in range(100)]
u=[A for A in range(E*E)if Y(A,E)not in i]
m=[b(g,2,3,A,0)[0]>>7 for A in range(100)]
def f(s):
	I=D((s>>17-A&1)<<A for A in range(18));B=I<<77
	for A in range(99,76,-1):
		if B>>A&1:B^=0x2c9352aa6cc054468311<<A-77
	e=B|I<<77;return[e>>A&1^m[A]for A in range(100)]
def A():
	B=2**64-1;J=0xa00ddf6c379149cb7fe9d6919bea814f
	def n():
		for A in range(1,B):
			D=E=F=0;M,N=J&B,J>>64
			for U in range(10):I=0xd2e7470ee14c6c93*A;H=0xca5a826395121157*E;A,D,E,F=H>>64^D^M,H&B,I>>64^F^N,I&B;M=M+0x9e3779b97f4a7c15&B;N=N+0xbb67ae8584caa73b&B
			for C in(A,D,E,F):yield C&4294967295;yield C>>32
	s=n()
	def e(A):
		C=next(s)*A
		while C&4294967295<2**32%A:C=next(s)*A
		return C>>32
	C=list(range(S))
	for A in range(S-1,0,-1):K=e(A+1);C[A],C[K]=C[K],C[A]
	F=[[]for A in range(S)]
	for(G,Q)in enumerate([6,73,20,212,167,270,49,194,131,1075,1,0,2,3,3,2,1,1,0,1,0,0,1,0,2,3,1,0,0,4,0,0,7,2,0]):
		M=10 if G<10 else 3
		for U in range(Q+1):I=[e(29)for A in range(M)];r=[e(64)for A in range(M)]
		for(H,R)in zip(I,r):
			for L in range(64):F[C[H*64+L]]+=[G*64+(L+R)%64]
	for E in range(S):F[E]+=[O+E,O+E-1]
	return[[A for A in A if not N[0]<=A<N[1]]for A in F]
J=A()
def l(C):
	H=[[.0]*B(A)for A in J]
	for U in range(t+1):
		if all(D(C[A]<0 for A in A)%2==0 for A in J):return C
		for(K,L)in zip(J,H):
			s=[C[A]-B for(A,B)in zip(K,L)];E=F=1e30;N=O=0
			for(G,A)in enumerate(s):
				if A<0:O^=1;A=-A
				if A<E:E,F,N=A,E,G
				elif A<F:F=A
			E,F=E*P,F*P
			for(G,Q)in enumerate(K):
				A=s[G];I=F if G==N else E
				if O^(A<0):I=-I
				L[G]=I;C[Q]=A+I
def AG(c):
	s=2**32-1
	for A in c:
		s=A^s
		for E in range(8):s=s>>1^3988292384*(s&1)
	return s^2**32-1
def AH(G):
	H=int(''.join('01'[G[A]<0]for A in range(N[0])),2);A,I=Y(H,2**32)
	if AG((A<<4).to_bytes(264))!=I:return
	return Y(A,1<<R)
o=[((1,0),(0,1),(0,0)),((0,1),(-1,0),(0,63)),((-1,0),(0,-1),(63,63)),((0,-1),(1,0),(63,0))]
class AI:
	def __init__(H,c):
		F=b' \t\r\n';C=open(c,'rb').read();E,A=[],2
		if C[:2]!=b'P5':raise Exception('not a binary PGM (P5)')
		while B(E)<3:
			while C[A]in F:A+=1
			if C[A]==35:
				while C[A]not in b'\r\n':A+=1
				continue
			R=A
			while C[A]not in F:A+=1
			E+=[int(C[R:A])]
		H.W,H.U,I=E;H.V=1+(I>255);H.o,H.T,H.S=C,A+1,H.W*H.V
	def n(A,B):A.R=H(2,round(.7*B));A.X=H(1,A.R//4)
	def b(B,K,L,H):
		M,O,P=K;s=M+L*O+H*P;I=B.R;A,F=int(s.real-I/2+.5),int(s.imag-I/2+.5)
		if A<0 or F<0 or A+I>B.U or F+I>B.W:return
		Q=B.V;r=B.T+A*B.S+F*Q;return D(D(B.o[A:A+I*Q:B.X*Q])for A in range(r,r+I*B.S,B.X*B.S))
	def D(A):
		C=[.0]*51
		for(Q,Y,V,W)in((A.V,A.S,A.W,A.U),(A.S,A.V,A.U,A.W)):
			X,T=min(1500,V-2),min(1500,W-2)
			for U in range(16):
				R=A.T+(V-X)//2*Q+((W-T)//2+(2*U+1)*T//32)*Y;s=A.o[R:R+X*Q:Q];K=[G(A-B)for(A,B)in zip(s,s[1:])];r=D(K)/(B(K)or 1);K=[A-r for A in K]
				for E in range(51):C[E]+=D(A*B for(A,B)in zip(K,K[E:]))
		if not C[0]:return
		C=[A/C[0]for A in C];N=[B+H(0,C[A-1]*(A>2),C[A+1])for(A,B)in enumerate(C[:50])];I=[A for A in range(2,49)if C[A-1]<=C[A]>=C[A+1]]
		if not I:return
		t=.4*H(N[A]for A in I)
		for E in I:
			if N[E]>=t and all(H(N[int(A*E*.94):int(A*E*1.06)+2])>=t for A in(2,3)if A*E*1.06+1<=48):break
		else:return
		t=.2*H(C[A]for A in I);M,O,P=E,0,0
		for U in range(1,48//E+1):
			F=round(U*M)
			if F>48:break
			F=H((F-1,F,F+1),key=lambda A:C[A]-9*(A>48))
			if F<2:break
			S,L,J=C[F-1:F+2];n=S-2*L+J
			if n>=0 or L<t:break
			O+=U*U;P+=U*(F+.5*(S-J)/n);M=P/O
		return M
	def a(L,M,N,r):
		F=[[.0]*8 for A in range(8)]
		for A in range(8):
			for E in range(8):
				I=[L.b(M,N+F+A/8-.5,r+B+E/8-.5)for F in range(-8,9)for B in range(-8,9)];I=[A for A in I if A is not C]
				if B(I)<20:return
				Q=D(I)/B(I);F[A][E]=D((A-Q)**2 for A in I)/B(I)
		J,A,E=H((F[A][E],A,E)for A in range(8)for E in range(8))
		def Y(A,L,Q):F=A-2*L+Q;return .0 if F>=0 else H(-.5,min(.5,.5*(A-Q)/F))/8
		R=A/8-.5+Y(F[A-1][E],F[A][E],F[A-7][E]);S=E/8-.5+Y(F[A][E-1],F[A][E],F[A][E-7]);T=min(min(A)for A in F);return J,R,S,J/H(T,1e-09)
	def y(L,K,D):
		L.n(D);J=()
		for W in range(-20,21):
			M=D*1j**(-W/180);E=K,M,1j*M;A=L.a(E,0,0)
			if A and(not J or A[0]>J[0][0]):J=A,E
		if J and J[0][3]>1.2:
			(X,Y,V,X),(F,M,H)=J;F=F+Y*M+V*H;I=[(0,0,F)];E=F,M,H;n,N=4,0
			while n<4000 and N<2:
				s=B(I)
				for(S,r)in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
					for U in(0,.25,-.25,.5,-.5):
						O,P=round(n*(S-r*U)),round(n*(r+S*U));A=L.a(E,O,P)
						if A and A[3]>1.2 and G(A[1])<.35 and G(A[2])<.35:I+=[(O,P,F+(O+A[1])*M+(P+A[2])*H)];break
				N=N+1 if B(I)==s else 0;F,M,H=E=p(I,E);n*=2
			I=[A for A in I for B in[F+A[0]*M+A[1]*H-A[2]]if B.real**2+B.imag**2<(.3*D)**2];F,M,H=E=p(I,E);Q,R=G(M),G(H)
			if B(I)>=12 and G(Q/D-1)<.06 and G(R/D-1)<.06 and G((M*H.conjugate()).real)<.035*Q*R:L.n((Q+R)/2);return E
	def e(H,N,O,P):
		E=192;t=[[H.b(N,O+F,P+E)for E in range(E)]for F in range(E)];I=sorted(A for F in t for A in F if A is not C)
		if B(I)<E*E//2:return
		T=(I[B(I)//10]+I[B(I)*9//10])/2;K=[[2 if A is C else A<T for A in A]for A in t];A=C
		for M in range(4):
			(V,X),(r,W),(q,c)=o[M];J=[(q+V*A+X*B,c+r*A+W*B)for(A,B)in i];y=[(J[A],m[A])for A in range(95,100)]
			for F in range(128):
				for G in range(128):
					if any(K[F+A][G+B]!=C for((A,B),C)in y):continue
					s=0
					for x in range(77,95):Q,R=J[x];s=s<<1|(K[F+Q][G+R]^m[x])&1
					S=f(s);L=D(K[F+A][G+B]!=C for((A,B),C)in zip(J,S))
					if L<=13 and(A is C or L<A[0]):A=L,M,O+F,P+G,s
		return A
	def Y(A,n,s,r):N,B,C=n;(V,X),(F,W),(O,P)=o[A.E];K,L=E*(s[0]-A.c[0]),E*(s[1]-A.c[1]);R=A.A[0]+V*K+X*L+O+r[0];I=A.A[1]+F*K+W*L+P+r[1];return N+R*B+I*C,V*B+F*C,X*B+W*C
	def f(E,O,P,S,L,A=C):
		for B in L:
			M=E.Y(O,P,B);I=[E.b(M,A,B)for(A,B)in i]
			if C not in I:
				F=D(A-2*A*B for(A,B)in zip(I,S))
				if A is C or F>A[0]:A=F,B,I
		return A
	def G(M,N,O,P,R):
		for(H,I)in((2,.25),(5,.5)):
			A=M.f(N,O,R,[(P[0]+F*I,P[1]+E*I)for F in range(-H,H+1)for E in range(-H,H+1)])
			if A is C:return
			for r in(I/2,I/4):s=A[1];A=M.f(N,O,R,((s[0]-r,s[1]),(s[0]+r,s[1]),(s[0],s[1]-r),(s[0],s[1]+r)),A)
			E,J=A[1:];F=[A for(A,B)in zip(J,R)if B];K=[A for(A,B)in zip(J,R)if not B];T=(D(F)/B(F)+D(K)/B(K))/2
			if D((A<T)!=B for(A,B)in zip(J,R))<=20:return E
	def t(M,O,P,R,r):N=M.Y(O,P,R);J=[M.b(N,B,A)for B in range(E)for A in range(E)];I=[(J[A*E+B],C)for((A,B),C)in zip(i,r)];A=[A for(A,B)in I if B];F=[A for(A,B)in I if not B];K,L=D(A)/B(A),D(F)/B(F);T=(D((A-K)**2 for A in A)+D((A-L)**2 for A in F))/B(I);W,Q=(L-K)/H(T,1e-09),(L+K)/2;return[.0 if A is C else H(-2e1,min(2e1,(A-Q)*W))for A in J]
def p(I,s):
	C=[[.0]*4 for A in range(3)]
	for K in I:
		J=(1.,)+K
		for A in range(3):
			for E in range(4):C[A][E]+=J[A]*J[E]
	def D(E):J=[[C[M][3 if A==E else A]for A in range(3)]for M in range(3)];return J[0][0]*(J[1][1]*J[2][2]-J[1][2]*J[2][1])-J[0][1]*(J[1][0]*J[2][2]-J[1][2]*J[2][0])+J[0][2]*(J[1][0]*J[2][1]-J[1][1]*J[2][0])
	H=D(3)
	if G(H)<1e-06*(C[1][1]*C[2][2]+1):return s
	return tuple(D(A)/H for A in range(3))
def v(E):
	s=1
	for A in range(E):s=s<<1^16777243*(s>>23)
	return s
def AJ(E):
	C={}
	for(H,I)in E.items():
		A=v(H)
		while A:
			M=A&-A
			if M not in C:C[M]=A,I;break
			A^=C[M][0];I^=C[M][1]
		if I>A:raise Exception('bad metadata')
	if B(C)<24 or B(E)<48:return
	s=0
	for M in sorted(C,reverse=a):A,I=C[M];s|=(I^(A&s).bit_count()&1)*M
	return s
class AK:
	def __init__(A,E):
		I=D((E>>1+A&1)<<17-A for A in range(18))
		if E&1|E>>19 or not 0<I<16385:raise Exception('unsupported volume')
		A.g,A.H=E,I;A.I={};A.C={};A.s=C
	def add(D,E,H):
		h='tile %d contradicts the tiles read before';K=D.I.get(E)
		if K is not C:
			if K!=H:raise Exception(h%E)
			return
		D.I[E]=H
		if D.s is not C:return
		if E<D.H:A=1<<D.H-1-E
		else:t=D.H+127>>7;A=int.from_bytes(b''.join(b(g,7,0,E,A)for A in range(t)))>>128*t-D.H
		I=H
		while A:
			M=A&-A;J=D.C.get(M)
			if J is C:
				D.C[M]=A,I
				if B(D.C)==D.H:D.B()
				return
			A^=J[0];I^=J[1]
		if I:raise Exception(h%E)
	def B(D):
		X,B=D.H,R;J={};s=0
		for M in sorted(D.C,reverse=a):
			A,H=D.C[M];A^=M
			while A:K=A&-A;H^=J[K];A^=K
			J[M]=H;s=s<<B|H
		T=-X*B%8;C=(s<<T).to_bytes(X*B+T>>3);S=int.from_bytes(C[32:36])
		if w(C[36:36+S])!=C[:32]:raise Exception('the volume solves, but its SHA-256 is wrong')
		D.s=C[36:36+S]
	def x(D):return'%d / %d symbols, %s'%(B(D.I),D.H,'done'if D.s is not C else'more')
class U:
	def __init__(D):D.J=C;D.N=[]
	def v(D,E):
		h='   ';F=AI(E);K=J=C;H=F.D();print('%s: pitch estimate %.2f px'%(E,H)if H else'%s: no pitch estimate'%E);H=H or 3.
		for X in sorted((1.4*1.08**A for A in range(29)),key=lambda A:G(A-H)):
			for(r,K)in enumerate(A for(Q,C)in((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3))for A in[F.y(F.U*Q+1j*F.W*C,X)]if A):
				J=D.p(F,K)
				if J or r:break
			if J:break
			print('%s: trial pitch %.2f px: no tile placed'%(E,X))
		if K is C:return'%s: no cell lattice found'%E
		if J is C:return'%s: no tile address found (another row, or a mirror image?)'%E
		S,Y,R=K;O=G(R);print('%s: cell lattice, pitch %.3f px, angle %.1f deg, turn %d; %d tiles placed, decoding'%(E,(O+G(Y))/2,R.real/O*57.3,90*F.E,B(J)));N,A=D.F,D.J;T=I=0
		for(P,k)in J.items():
			if(T,I)==(16,0):break
			t=N*Q+P[0]*M+P[1]
			if A is not C:
				if A.s is not C:break
				if t in A.I:continue
			T+=1;c=D.w(F,P,k,t,J,K)
			if T%20==0:print('.',end='',flush=a)
			if not c:continue
			I+=1;V=[(t,)+c]
			if A is C:
				D.N+=V;U=AJ({A:B for(A,B,C)in D.N})
				if U is C:continue
				A=D.J=AK(U);V=D.N
			for(q,m,n)in V:
				if(A.g&v(q)).bit_count()&1==m:A.add(q,n)
		e=A.I if A else{};s=sorted({A//Q for A in e}|{N})
		for L in range(0,B(s),2):
			print('\n'+h.join('page %-19d'%A for A in s[L:L+2]))
			for W in range(j):print(h.join(''.join('#'if G*Q+W*M+A in e else'o'if G==N and(W,A)in J else'.'for A in range(M))for G in s[L:L+2]))
		return'%s: page %d, %d/%d tiles placed, %d decoded, %d certified; %s'%(E,N,B(J),Q,T,I,A.x()if A else'more')
	def p(F,A,E):
		for(K,L)in((-96,-96),(-300,-96),(108,-96),(-96,-300),(-96,108),(-500,-96),(308,-96),(-96,-500),(-96,308)):
			I=A.e(E,K,L)
			if not I:continue
			J,A.E,*A.A,H=I;F.F,N=Y(H,Q);A.c=Y(N,M);D,R,V={},[],[A.c]
			for C in V:
				if not F.r(A,E,C,D):R+=[C]
				for(P,k)in((0,1),(1,0),(0,-1),(-1,0)):
					s=C[0]+P,C[1]+k
					if 0<=s[0]<j and 0<=s[1]<M and s not in V:V+=[s]
			for C in R:F.r(A,E,C,D)
			if B(D)>=3:return D
	def r(R,Y,V,E,F,N=C):
		t=p([B[3]for(A,B)in F.items()if H(G(A[0]-E[0]),G(A[1]-E[1]))<3],C)
		for r in(1,2,3,4):
			A=[F[E[0]+G,E[1]+A]for G in range(-r,r+1)for A in range(-r,r+1)if(E[0]+G,E[1]+A)in F]
			if A:break
		s=4 if N==0 else 0;O=(D(A[s]for A in A)/B(A),D(A[s+1]for A in A)/B(A))if A else(0,0)
		if N==1 and not t:return
		P,O=(t,(0,0))if t and N!=0 else(V,O);J=Y.G(P,E,O,f(R.F*Q+E[0]*M+E[1]))
		if J:I,X=[A[0]+31.5*(A[1]+A[2])for A in(Y.Y((0,1,1j),E,(0,0)),Y.Y(P,E,J))];S,L,K=V;W,U=X-S-I.real*L-I.imag*K,(L.conjugate()*K).imag;F[E]=J+(P,(I.real,I.imag,X),(W.conjugate()*K).imag/U,(L.conjugate()*W).imag/U)
		return J
	def w(D,F,B,C,G,I=C,P=C):
		M,Q=C[2],f(G);O=AA(D.F,E*B[0],E*B[1]);W,R=AB(G);K=[u[(W*L+R)%c]for L in range(c)]
		for r in((0,0),(.125,0),(-.125,0),(0,.125),(0,-.125)):
			J=F.t(M,B,(C[0]+r[0],C[1]+r[1]),Q);A=[-J[A]if O[A]else J[A]for A in K];A[N[0]:N[0]]=[.0]*(N[1]-N[0]);A=l(A);s=A and AH(A)
			if s:return s
		if I:
			L={A:C for(A,C)in I.items()if A!=B}
			if D.r(F,P,B,L,M is P):return D.w(F,B,L[B],G)
def r():
	D=U()
	while a:
		try:c=input('scan (PGM file; empty line ends): ').split()
		except EOFError:break
		if not c:break
		try:print(D.v(c[0]))
		except Exception as t:print('%s: %s'%(c[0],t))
		J=D.J
		if J and J.s is not C:s=J.s;print('volume complete: %d bytes, SHA-256 %s'%(B(s),w(s).hex()));A=s[0]+3;L=A+int.from_bytes(s[A-2:A]);open('d.py','wb').write(d(int.from_bytes(s[A:L]),b'',s[1:A-2]));open('d.ata','wb').write(s[L:]);print('d.py and d.ata written; next: python3 d.py FOLDER');return
	print('volume not complete: '+D.J.x()if D.J else'no volume found')
r()
