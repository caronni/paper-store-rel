a=True
U=divmod
H=max
G=abs
D=sum
C=None
B=len
k,M=35,24
Q=k*M
A,N=4096,2240
i=A-N
I=N-100-33
P=N-100,N
c=A-100
y,J=50,.8
t=[y for y in range(2,312)if all(y%A for A in range(2,y))]
s=[int((A<<64)**.5)&4294967295 for A in t[:8]]
r=[int((A<<96)**(1/3))&4294967295 for A in t]
def w(G):
	J=4294967295
	def A(A,B):return(A>>B|A<<32-B)&J
	N=s;c=B(G);G+=b'\x80'+bytes((55-c)%64)+(8*c).to_bytes(8)
	for y in range(0,B(G),64):
		C=[int.from_bytes(G[A:A+4])for A in range(y,y+64,4)]
		for E in range(16,64):Q,R=C[E-15],C[E-2];C+=[C[E-16]+C[E-7]+(A(Q,7)^A(Q,18)^Q>>3)+(A(R,17)^A(R,19)^R>>10)&J]
		D,K,L,S,Z,V,W,M=N
		for E in range(64):F=M+(A(Z,6)^A(Z,11)^A(Z,25))+(Z&V^~Z&W)+r[E]+C[E];Y=(A(D,2)^A(D,13)^A(D,22))+(D&K^D&L^K&L);M,W,V,Z,S,L,K,D=W,V,Z,S+F&J,L,K,D,F+Y&J
		N=[A+B&J for(A,B)in zip(N,(D,K,L,S,Z,V,W,M))]
	return b''.join(A.to_bytes(4)for A in N)
def e(A):return A<<1^(283 if A&128 else 0)
def E():
	C,L,A=[0]*255,[0]*256,1
	for E in range(255):C[E],L[A]=A,E;A^=e(A)
	return[(A>>4^A>>5^A>>6^A>>7^A>>8)&255^99 for E in range(256)for A in[(C[-L[E]%255]if E else 0)*257]]
K=E()
L=[e(A)<<24|A<<16|A<<8|e(A)^A for A in K]
V=[(A>>8|A<<24)&4294967295 for A in L]
W=[(A>>16|A<<16)&4294967295 for A in L]
X=[(A>>24|A<<8)&4294967295 for A in L]
def x(G):
	C=[int.from_bytes(G[A:A+4])for A in range(0,16,4)];A=1
	for E in range(4,44):
		F=C[E-1]
		if E%4==0:F=(K[F>>16&255]<<24|K[F>>8&255]<<16|K[F&255]<<8|K[F>>24])^A<<24;A=e(A)
		C+=[C[E-4]^F]
	return C
def f(B,I,J,Z,H):
	C,D,E,F=I<<24^J<<16^B[0],Z>>8^B[1],(Z&255)<<24^B[2],H<<24^B[3]
	for U in range(4,40,4):C,D,E,F=L[C>>24]^V[D>>16&255]^W[E>>8&255]^X[F&255]^B[U],L[D>>24]^V[E>>16&255]^W[F>>8&255]^X[C&255]^B[U+1],L[E>>24]^V[F>>16&255]^W[C>>8&255]^X[D&255]^B[U+2],L[F>>24]^V[C>>16&255]^W[D>>8&255]^X[E&255]^B[U+3]
	return b''.join(A.to_bytes(4)for A in[(K[C>>24]<<24|K[D>>16&255]<<16|K[E>>8&255]<<8|K[F&255])^B[40+A]for(A,(C,D,E,F))in enumerate(((C,D,E,F),(D,E,F,C),(E,F,C,D),(F,C,D,E)))])
b=x(bytes.fromhex('977c20934b3baadd3fba262d171e5f5c'))
g=x(bytes.fromhex('d19c41a875197a796528fe0f1cff1198'))
def AA(Z,y,r):
	B,C,D,F,G,c=b,L,V,W,X,K;N=B[40]>>24;A=(1<<24|3<<16|Z>>8)^B[0];M=B[3];z=[C[E&255^M>>24]^G[E>>8^B[2]&255]for E in range(r,r+64)];s=[]
	for x in range(y,y+64):
		P=((Z&255)<<24|x>>8)^B[1];Y=(x&255)<<24^B[2];Q=C[A>>24]^D[P>>16&255]^F[Y>>8&255]^G[M&255]^B[4];R=C[P>>24]^D[Y>>16&255]^F[M>>8&255]^G[A&255]^B[5];S=C[Y>>24]^D[M>>16&255]^F[A>>8&255]^G[P&255]^B[6];h=D[A>>16&255]^F[P>>8&255]^B[7];n=C[Q>>24]^D[R>>16&255]^F[S>>8&255]^B[8];i=C[R>>24]^D[S>>16&255]^G[Q&255]^B[9];k=C[S>>24]^F[Q>>8&255]^G[R&255]^B[10];m=D[Q>>16&255]^F[R>>8&255]^G[S&255]^B[11]
		for t in z:
			T=h^t;E,I,J,H=n^G[T&255],i^F[T>>8&255],k^D[T>>16&255],m^C[T>>24]
			for U in range(12,36,4):E,I,J,H=C[E>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[U],C[I>>24]^D[J>>16&255]^F[H>>8&255]^G[E&255]^B[U+1],C[J>>24]^D[H>>16&255]^F[E>>8&255]^G[I&255]^B[U+2],C[H>>24]^D[E>>16&255]^F[I>>8&255]^G[J&255]^B[U+3]
			a=C[E>>24]^D[I>>16&255]^F[J>>8&255]^G[H&255]^B[36];s+=[(c[a>>24]^N)>>7]
	return s
def AB(G):
	J=16*c;C,E=[],0
	while B(C)<2:
		F=f(b,6,0,G,E)
		for A in range(0,16,2):
			D=F[A]<<8|F[A+1]
			if D<J and(C or all(D%A for A in(2,3,37))):C+=[D%c]
		E+=1
	return C[:2]
def F(G,A):
	B=A*64//10;C=(A+1)*64//10-B;E=0
	while a:
		for F in f(g,4,0,G,E):
			if F<256-256%C:return B+F%C
		E+=1
h=[(F(2*A,A//10),F(2*A+1,A%10))for A in range(100)]
v=[A for A in range(64*64)if U(A,64)not in h]
m=[f(b,2,3,A,0)[0]>>7 for A in range(100)]
def n(C):
	A=D((C>>17-A&1)<<A for A in range(18));B=A<<77
	for r in range(99,76,-1):
		if B>>r&1:B^=0x2c9352aa6cc054468311<<r-77
	F=B|A<<77;return[F>>A&1^m[A]for A in range(100)]
def AE():
	B=2**64-1;r=0xa00ddf6c379149cb7fe9d6919bea814f
	def n():
		for A in range(1,B):
			D=E=F=0;C,H=r&B,r>>64
			for U in range(10):I=0xd2e7470ee14c6c93*A;J=0xca5a826395121157*E;A,D,E,F=J>>64^D^C,J&B,I>>64^F^H,I&B;C=C+0x9e3779b97f4a7c15&B;H=H+0xbb67ae8584caa73b&B
			for t in(A,D,E,F):yield t&4294967295;yield t>>32
	D=n()
	def e(A):
		B=next(D)*A
		while B&4294967295<2**32%A:B=next(D)*A
		return B>>32
	C=list(range(i))
	for A in range(i-1,0,-1):K=e(A+1);C[A],C[K]=C[K],C[A]
	F=[[]for A in range(i)]
	for(G,c)in enumerate([6,73,20,212,167,270,49,194,131,1075,1,0,2,3,3,2,1,1,0,1,0,0,1,0,2,3,1,0,0,4,0,0,7,2,0]):
		a=10 if G<10 else 3
		for U in range(c+1):o=[e(29)for A in range(a)];H=[e(64)for A in range(a)]
		for(J,R)in zip(o,H):
			for L in range(64):F[C[J*64+L]]+=[G*64+(L+R)%64]
	for E in range(i):F[E]+=[N+E,N+E-1]
	return[[A for A in A if not P[0]<=A<P[1]]for A in F]
o=AE()
def l(C):
	H=[[.0]*B(A)for A in o]
	for U in range(y+1):
		if all(D(C[A]<0 for A in A)%2==0 for A in o):return C
		for(K,L)in zip(o,H):
			M=[C[A]-B for(A,B)in zip(K,L)];E=F=1e30;N=P=0
			for(G,A)in enumerate(M):
				if A<0:P^=1;A=-A
				if A<E:E,F,N=A,E,G
				elif A<F:F=A
			E,F=E*J,F*J
			for(G,c)in enumerate(K):
				A=M[G];I=F if G==N else E
				if P^(A<0):I=-I
				L[G]=I;C[c]=A+I
def AG(C):
	B=2**32-1
	for A in C:
		B=A^B
		for E in range(8):B=B>>1^3988292384*(B&1)
	return B^2**32-1
def AH(C):
	H=int(''.join('01'[C[A]<0]for A in range(P[0])),2);A,F=U(H,2**32)
	if AG((A<<4).to_bytes(264))!=F:return
	return U(A,1<<I)
z=[((1,0),(0,1),(0,0)),((0,1),(-1,0),(0,63)),((-1,0),(0,-1),(63,63)),((0,-1),(1,0),(63,0))]
class AI:
	def __init__(H,s):
		F=b' \t\r\n';C=open(s,'rb').read();K,A=[],2
		if C[:2]!=b'P5':raise Exception('not a binary PGM (P5)')
		while B(K)<3:
			while C[A]in F:A+=1
			if C[A]==35:
				while C[A]not in b'\r\n':A+=1
				continue
			R=A
			while C[A]not in F:A+=1
			K+=[int(C[R:A])]
		H.W,H.X,P=K;H.P=1+(P>255);H.C,H.T,H.R=C,A+1,H.W*H.P
	def D(A,B):A.V=H(2,round(.7*B));A.Q=H(1,A.V//4)
	def U(B,K,L,Y):
		M,O,P=K;I=M+L*O+Y*P;Q=B.V;A,F=int(I.real-Q/2+.5),int(I.imag-Q/2+.5)
		if A<0 or F<0 or A+Q>B.X or F+Q>B.W:return
		E=B.P;r=B.T+A*B.R+F*E;return D(D(B.C[A:A+Q*E:B.Q*E])for A in range(r,r+Q*B.R,B.Q*B.R))
	def t(A):
		C=[.0]*51
		for(Q,Z,V,W)in((A.P,A.R,A.W,A.X),(A.R,A.P,A.X,A.W)):
			X,T=min(1500,V-2),min(1500,W-2)
			for U in range(16):
				R=A.T+(V-X)//2*Q+((W-T)//2+(2*U+1)*T//32)*Z;J=A.C[R:R+X*Q:Q];K=[G(A-B)for(A,B)in zip(J,J[1:])];m=D(K)/(B(K)or 1);K=[A-m for A in K]
				for E in range(51):C[E]+=D(A*B for(A,B)in zip(K,K[E:]))
		if not C[0]:return
		C=[A/C[0]for A in C];z=[B+H(0,C[A-1]*(A>2),C[A+1])for(A,B)in enumerate(C[:50])];I=[A for A in range(2,49)if C[A-1]<=C[A]>=C[A+1]]
		if not I:return
		N=.4*H(z[A]for A in I)
		for E in I:
			if z[E]>=N and all(H(z[int(A*E*.94):int(A*E*1.06)+2])>=N for A in(2,3)if A*E*1.06+1<=48):break
		else:return
		N=.2*H(C[A]for A in I);M,O,P=E,0,0
		for U in range(1,48//E+1):
			F=round(U*M)
			if F>48:break
			F=H((F-1,F,F+1),key=lambda A:C[A]-9*(A>48))
			if F<2:break
			S,L,Y=C[F-1:F+2];s=S-2*L+Y
			if s>=0 or L<N:break
			O+=U*U;P+=U*(F+.5*(S-Y)/s);M=P/O
		return M
	def f(L,O,P,r):
		F=[[.0]*8 for A in range(8)]
		for A in range(8):
			for E in range(8):
				I=[L.U(O,P+F+A/8-.5,r+U+E/8-.5)for F in range(-8,9)for U in range(-8,9)];I=[A for A in I if A is not C]
				if B(I)<20:return
				a=D(I)/B(I);F[A][E]=D((A-a)**2 for A in I)/B(I)
		J,A,E=H((F[A][E],A,E)for A in range(8)for E in range(8))
		def Y(S,L,Y):s=S-2*L+Y;return .0 if s>=0 else H(-.5,min(.5,.5*(S-Y)/s))/8
		R=A/8-.5+Y(F[A-1][E],F[A][E],F[A-7][E]);N=E/8-.5+Y(F[A][E-1],F[A][E],F[A][E-7]);Q=min(min(A)for A in F);return J,R,N,J/H(Q,1e-09)
	def r(L,K,D):
		L.D(D);J=()
		for W in range(-20,21):
			T=D*1j**(-W/180);E=K,T,1j*T;A=L.f(E,0,0)
			if A and(not J or A[0]>J[0][0]):J=A,E
		if J and J[0][3]>1.2:
			(X,Y,V,X),(F,T,H)=J;F=F+Y*T+V*H;I=[(0,0,F)];E=F,T,H;n,N=4,0
			while n<4000 and N<2:
				a=B(I)
				for(S,r)in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
					for U in(0,.25,-.25,.5,-.5):
						O,P=round(n*(S-r*U)),round(n*(r+S*U));A=L.f(E,O,P)
						if A and A[3]>1.2 and G(A[1])<.35 and G(A[2])<.35:I+=[(O,P,F+(O+A[1])*T+(P+A[2])*H)];break
				N=N+1 if B(I)==a else 0;F,T,H=E=p(I,E);n*=2
			I=[A for A in I for E in[F+A[0]*T+A[1]*H-A[2]]if E.real**2+E.imag**2<(.3*D)**2];F,T,H=E=p(I,E);Q,R=G(T),G(H)
			if B(I)>=12 and G(Q/D-1)<.06 and G(R/D-1)<.06 and G((T*H.conjugate()).real)<.035*Q*R:L.D((Q+R)/2);return E
	def e(H,T,O,P):
		A=192;s=[[H.U(T,O+F,P+E)for E in range(A)]for F in range(A)];I=sorted(A for F in s for A in F if A is not C)
		if B(I)<A*A//2:return
		R=(I[B(I)//10]+I[B(I)*9//10])/2;K=[[2 if A is C else A<R for A in F]for F in s];E=C
		for L in range(4):
			(Q,X),(r,Y),(q,c)=z[L];M=[(q+Q*A+X*B,c+r*A+Y*B)for(A,B)in h];o=[(M[A],m[A])for A in range(95,100)]
			for F in range(128):
				for G in range(128):
					if any(K[F+A][G+B]!=C for((A,B),C)in o):continue
					J=0
					for y in range(77,95):S,t=M[y];J=J<<1|(K[F+S][G+t]^m[y])&1
					a=n(J);N=D(K[F+A][G+B]!=C for((A,B),C)in zip(M,a))
					if N<=13 and(E is C or N<E[0]):E=N,L,O+F,P+G,J
		return E
	def Y(E,J,s,C):S,B,A=J;(G,F),(y,X),(r,Y)=z[E.E];K,L=64*(s[0]-E.L[0]),64*(s[1]-E.L[1]);Q=E.J[0]+G*K+F*L+r+C[0];h=E.J[1]+y*K+X*L+Y+C[1];return S+Q*B+h*A,G*B+y*A,F*B+X*A
	def F(E,O,P,R,I,J=C):
		for F in I:
			T=E.Y(O,P,F);N=[E.U(T,A,B)for(A,B)in h]
			if C not in N:
				A=D(A-2*A*B for(A,B)in zip(N,R))
				if J is C or A>J[0]:J=A,F,N
		return J
	def G(M,T,O,P,R):
		for(H,J)in((2,.25),(5,.5)):
			A=M.F(T,O,R,[(P[0]+G*J,P[1]+y*J)for G in range(-H,H+1)for y in range(-H,H+1)])
			if A is C:return
			for r in(J/2,J/4):s=A[1];A=M.F(T,O,R,((s[0]-r,s[1]),(s[0]+r,s[1]),(s[0],s[1]-r),(s[0],s[1]+r)),A)
			S,L=A[1:];I=[A for(A,B)in zip(L,R)if B];K=[A for(A,B)in zip(L,R)if not B];E=(D(I)/B(I)+D(K)/B(K))/2
			if D((A<E)!=B for(A,B)in zip(L,R))<=20:return S
	def A(E,O,P,R,r):T=E.Y(O,P,R);F=[E.U(T,A,F)for A in range(64)for F in range(64)];I=[(F[A*64+B],C)for((A,B),C)in zip(h,r)];A=[A for(A,B)in I if B];J=[A for(A,B)in I if not B];K,L=D(A)/B(A),D(J)/B(J);Q=(D((A-K)**2 for A in A)+D((A-L)**2 for A in J))/B(I);M,a=(L-K)/H(Q,1e-09),(L+K)/2;return[.0 if A is C else H(-2e1,min(2e1,(A-a)*M))for A in F]
def p(N,J):
	C=[[.0]*4 for A in range(3)]
	for K in N:
		M=(1.,)+K
		for A in range(3):
			for E in range(4):C[A][E]+=M[A]*M[E]
	def D(N):J=[[C[K][3 if A==N else A]for A in range(3)]for K in range(3)];return J[0][0]*(J[1][1]*J[2][2]-J[1][2]*J[2][1])-J[0][1]*(J[1][0]*J[2][2]-J[1][2]*J[2][0])+J[0][2]*(J[1][0]*J[2][1]-J[1][1]*J[2][0])
	I=D(3)
	if G(I)<1e-06*(C[1][1]*C[2][2]+1):return J
	return tuple(D(A)/I for A in range(3))
def Y(A):
	J=1
	for K in range(A):J=J<<1^16777243*(J>>23)
	return J
def q(I):
	C={}
	for(H,J)in I.items():
		A=Y(H)
		while A:
			K=A&-A
			if K not in C:C[K]=A,J;break
			A^=C[K][0];J^=C[K][1]
		if J>A:raise Exception('bad metadata')
	if B(C)<24 or B(I)<48:return
	E=0
	for K in sorted(C,reverse=a):A,J=C[K];E|=(J^(A&E).bit_count()&1)*K
	return E
class AK:
	def __init__(H,E):
		K=D((E>>1+A&1)<<17-A for A in range(18))
		if E&1|E>>19 or not 0<K<16385:raise Exception('unsupported volume')
		H.g,H.H=E,K;H.I={};H.z={};H.s=C
	def add(D,E,F):
		h='tile %d contradicts the tiles read before';K=D.I.get(E)
		if K is not C:
			if K!=F:raise Exception(h%E)
			return
		D.I[E]=F
		if D.s is not C:return
		if E<D.H:A=1<<D.H-1-E
		else:a=D.H+127>>7;A=int.from_bytes(b''.join(f(b,7,0,E,A)for A in range(a)))>>128*a-D.H
		H=F
		while A:
			I=A&-A;J=D.z.get(I)
			if J is C:
				D.z[I]=A,H
				if B(D.z)==D.H:D.y()
				return
			A^=J[0];H^=J[1]
		if H:raise Exception(h%E)
	def y(D):
		X,B=D.H,I;s={};J=0
		for E in sorted(D.z,reverse=a):
			A,H=D.z[E];A^=E
			while A:K=A&-A;H^=s[K];A^=K
			s[E]=H;J=J<<B|H
		R=-X*B%8;C=(J<<R).to_bytes(X*B+R>>3);Q=int.from_bytes(C[32:36])
		if w(C[36:36+Q])!=C[:32]:raise Exception('the volume solves, but its SHA-256 is wrong')
		D.s=C[36:36+Q]
	def B(D):return'%d / %d symbols, %s'%(B(D.I),D.H,'done'if D.s is not C else'more')
class S:
	def __init__(D):D.N=C;D.v=[]
	def x(D,E):
		h='   ';F=AI(E);K=J=C;H=F.t();print('%s: pitch estimate %.2f px'%(E,H)if H else'%s: no pitch estimate'%E);H=H or 3.
		for y in sorted((1.4*1.08**A for A in range(29)),key=lambda A:G(A-H)):
			for(t,K)in enumerate(A for(H,J)in((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3))for A in[F.r(F.X*H+1j*F.W*J,y)]if A):
				J=D.n(F,K)
				if J or t:break
			if J:break
			print('%s: trial pitch %.2f px: no tile placed'%(E,y))
		if K is C:return'%s: no cell lattice found'%E
		if J is C:return'%s: no tile address found (another row, or a mirror image?)'%E
		X,g,b=K;O=G(b);print('%s: cell lattice, pitch %.3f px, angle %.1f deg, turn %d; %d tiles placed, decoding'%(E,(O+G(g))/2,b.real/O*57.3,90*F.E,B(J)));N,A=D.O,D.N;T=I=0
		for(P,c)in J.items():
			if(T,I)==(16,0):break
			S=N*Q+P[0]*M+P[1]
			if A is not C:
				if A.s is not C:break
				if S in A.I:continue
			T+=1;s=D.w(F,P,c,S,J,K)
			if T%20==0:print('.',end='',flush=a)
			if not s:continue
			I+=1;V=[(S,)+s]
			if A is C:
				D.v+=V;U=q({A:B for(A,B,c)in D.v})
				if U is C:continue
				A=D.N=AK(U);V=D.v
			for(i,m,n)in V:
				if(A.g&Y(i)).bit_count()&1==m:A.add(i,n)
		R=A.I if A else{};r=sorted({A//Q for A in R}|{N})
		for L in range(0,B(r),2):
			print('\n'+h.join('page %-19d'%A for A in r[L:L+2]))
			for W in range(k):print(h.join(''.join('#'if G*Q+W*M+A in R else'o'if G==N and(W,A)in J else'.'for A in range(M))for G in r[L:L+2]))
		return'%s: page %d, %d/%d tiles placed, %d decoded, %d certified; %s'%(E,N,B(J),Q,T,I,A.B()if A else'more')
	def n(D,A,F):
		for(K,L)in((-96,-96),(-300,-96),(108,-96),(-96,-300),(-96,108),(-500,-96),(308,-96),(-96,-500),(-96,308)):
			I=A.e(F,K,L)
			if not I:continue
			X,A.E,*A.J,H=I;D.O,E=U(H,Q);A.L=U(E,M);C,r,t={},[],[A.L]
			for s in t:
				if not D.p(A,F,s,C):r+=[s]
				for(J,R)in((0,1),(1,0),(0,-1),(-1,0)):
					N=s[0]+J,s[1]+R
					if 0<=N[0]<k and 0<=N[1]<M and N not in t:t+=[N]
			for s in r:D.p(A,F,s,C)
			if B(C)>=3:return C
	def p(S,J,V,P,F,N=C):
		K=p([B[3]for(A,B)in F.items()if H(G(A[0]-P[0]),G(A[1]-P[1]))<3],C)
		for r in(1,2,3,4):
			A=[F[P[0]+E,P[1]+A]for E in range(-r,r+1)for A in range(-r,r+1)if(P[0]+E,P[1]+A)in F]
			if A:break
		h=4 if N==0 else 0;R=(D(A[h]for A in A)/B(A),D(A[h+1]for A in A)/B(A))if A else(0,0)
		if N==1 and not K:return
		O,R=(K,(0,0))if K and N!=0 else(V,R);E=J.G(O,P,R,n(S.O*Q+P[0]*M+P[1]))
		if E:I,X=[s[0]+31.5*(s[1]+s[2])for s in(J.Y((0,1,1j),P,(0,0)),J.Y(O,P,E))];W,L,T=V;U,Y=X-W-I.real*L-I.imag*T,(L.conjugate()*T).imag;F[P]=E+(O,(I.real,I.imag,X),(U.conjugate()*T).imag/Y,(L.conjugate()*U).imag/Y)
		return E
	def w(D,S,E,C,G,I=C,J=C):
		O,R=C[2],n(G);B=AA(D.O,64*E[0],64*E[1]);r,Y=AB(G);h=[v[(r*A+Y)%c]for A in range(c)]
		for s in((0,0),(.125,0),(-.125,0),(0,.125),(0,-.125)):
			F=S.A(O,E,(C[0]+s[0],C[1]+s[1]),R);A=[-F[A]if B[A]else F[A]for A in h];A[P[0]:P[0]]=[.0]*(P[1]-P[0]);A=l(A);K=A and AH(A)
			if K:return K
		if I:
			L={K:L for(K,L)in I.items()if K!=E}
			if D.p(S,J,E,L,O is J):return D.w(S,E,L[E],G)
def T():
	D=S()
	while a:
		try:s=input('scan (PGM file; empty line ends): ').split()
		except EOFError:break
		if not s:break
		try:print(D.x(s[0]))
		except Exception as t:print('%s: %s'%(s[0],t))
		J=D.N
		if J and J.s is not C:G=J.s;print('volume complete: %d bytes, SHA-256 %s'%(B(G),w(G).hex()));A=G[0]+3;E=A+int.from_bytes(G[A-2:A]);open('d.py','wb').write(d(int.from_bytes(G[A:E]),b'',G[1:A-2]));open('d.ata','wb').write(G[E:]);print('d.py and d.ata written; next: python3 d.py FOLDER');return
	print('volume not complete: '+D.N.B()if D.N else'no volume found')
T()
