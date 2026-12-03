c=True
Z=divmod
P=.0
H=max
D=sum
C=None
B=len
n,N=35,24
Q=n*N
u,S=4096,2240
e=u-S
v=S-100-33
O=S-100,S
f=u-100
A5,w=50,.8
x=[t for t in range(2,312)if all(t%A for A in range(2,t))]
A8=[int((A<<64)**.5)&4294967295 for A in x[:8]]
A9=[int((A<<96)**(1/3))&4294967295 for A in x]
def y(c):
	g=c;y=4294967295
	def A(s,r):return(s>>r|s<<32-r)&y
	O=A8;r=B(g);g+=b'\x80'+bytes((55-r)%64)+(8*r).to_bytes(8,'big')
	for t in range(0,B(g),64):
		C=[int.from_bytes(g[A:A+4],'big')for A in range(t,t+64,4)]
		for G in range(16,64):R,S=C[G-15],C[G-2];C.append(C[G-16]+C[G-7]+(A(R,7)^A(R,18)^R>>3)+(A(S,17)^A(S,19)^S>>10)&y)
		D,W,M,T,E,V,Q,U=O
		for G in range(64):P=U+(A(E,6)^A(E,11)^A(E,25))+(E&V^~E&Q)+A9[G]+C[G];N=(A(D,2)^A(D,13)^A(D,22))+(D&W^D&M^W&M);U,Q,V,E,T,M,W,D=Q,V,E,T+P&y,M,W,D,P+N&y
		O=[A+B&y for(A,B)in zip(O,(D,W,M,T,E,V,Q,U))]
	return b''.join(A.to_bytes(4,'big')for A in O)
def g(A):return A<<1^(283 if A&128 else 0)
def AA():
	C,M,A=[0]*255,[0]*256,1
	for E in range(255):C[E],M[A]=A,E;A^=g(A)
	return[(A>>4^A>>5^A>>6^A>>7^A>>8)&255^99 for G in range(256)for A in[(C[-M[G]%255]if G else 0)*257]]
L=AA()
M=[g(A)<<24|A<<16|A<<8|g(A)^A for A in L]
W=[(A>>8|A<<24)&4294967295 for A in M]
X=[(A>>16|A<<16)&4294967295 for A in M]
Y=[(A>>24|A<<8)&4294967295 for A in M]
def z(key):
	C=[int.from_bytes(key[A:A+4],'big')for A in range(0,16,4)];A=1
	for G in range(4,44):
		D=C[G-1]
		if G%4==0:D=(L[D>>16&255]<<24|L[D>>8&255]<<16|L[D&255]<<8|L[D>>24])^A<<24;A=g(A)
		C.append(C[G-4]^D)
	return C
def h(G,A,s,t,r):
	B,C,D,E=A<<24^s<<16^G[0],t>>8^G[1],(t&255)<<24^G[2],r<<24^G[3]
	for U in range(4,40,4):B,C,D,E=M[B>>24]^W[C>>16&255]^X[D>>8&255]^Y[E&255]^G[U],M[C>>24]^W[D>>16&255]^X[E>>8&255]^Y[B&255]^G[U+1],M[D>>24]^W[E>>16&255]^X[B>>8&255]^Y[C&255]^G[U+2],M[E>>24]^W[B>>16&255]^X[C>>8&255]^Y[D&255]^G[U+3]
	return b''.join(A.to_bytes(4,'big')for A in[(L[B>>24]<<24|L[C>>16&255]<<16|L[D>>8&255]<<8|L[E&255])^G[40+A]for(A,(B,C,D,E))in enumerate(((B,C,D,E),(C,D,E,B),(D,E,B,C),(E,B,C,D)))])
i=z(bytes.fromhex('977c20934b3baadd3fba262d171e5f5c'))
AB=z(bytes.fromhex('d19c41a875197a796528fe0f1cff1198'))
def AC(t,u,r):
	B,C,D,F,G,z=i,M,W,X,Y,L;c=B[40]>>24;N=(1<<24|3<<16|t>>8)^B[0];O=B[3];y=[C[E&255^O>>24]^G[E>>8^B[2]&255]for E in range(r,r+64)];Z=[]
	for x in range(u,u+64):
		P=((t&255)<<24|x>>8)^B[1];V=(x&255)<<24^B[2];Q=C[N>>24]^D[P>>16&255]^F[V>>8&255]^G[O&255]^B[4];R=C[P>>24]^D[V>>16&255]^F[O>>8&255]^G[N&255]^B[5];S=C[V>>24]^D[O>>16&255]^F[N>>8&255]^G[P&255]^B[6];e=D[N>>16&255]^F[P>>8&255]^B[7];o=C[Q>>24]^D[R>>16&255]^F[S>>8&255]^B[8];m=C[R>>24]^D[S>>16&255]^G[Q&255]^B[9];h=C[S>>24]^F[Q>>8&255]^G[R&255]^B[10];j=D[Q>>16&255]^F[R>>8&255]^G[S&255]^B[11]
		for s in y:
			H=e^s;E,A,J,K=o^G[H&255],m^F[H>>8&255],h^D[H>>16&255],j^C[H>>24]
			for U in range(12,36,4):E,A,J,K=C[E>>24]^D[A>>16&255]^F[J>>8&255]^G[K&255]^B[U],C[A>>24]^D[J>>16&255]^F[K>>8&255]^G[E&255]^B[U+1],C[J>>24]^D[K>>16&255]^F[E>>8&255]^G[A&255]^B[U+2],C[K>>24]^D[E>>16&255]^F[A>>8&255]^G[J&255]^B[U+3]
			I=C[E>>24]^D[A>>16&255]^F[J>>8&255]^G[K&255]^B[36];Z.append((z[I>>24]^c)>>7)
	return Z
def AD(u):
	A=16*f;C,Q=[],0
	while B(C)<2:
		F=h(i,6,0,u,Q)
		for G in range(0,16,2):
			D=F[G]<<8|F[G+1]
			if D<A and(C or all(D%A for A in(2,3,37))):C.append(D%f)
		Q+=1
	return C[:2]
def A0(u,r):
	C=r*64//10;B=(r+1)*64//10-C;Q=0
	while c:
		for A in h(AB,4,0,u,Q):
			if A<256-256%B:return C+A%B
		Q+=1
j=[(A0(2*A,A//10),A0(2*A+1,A%10))for A in range(100)]
AE=[A for A in range(64*64)if Z(A,64)not in j]
o=[h(i,2,3,A,0)[0]>>7 for A in range(100)]
def p(s):
	A=D((s>>17-A&1)<<A for A in range(18));E=A<<77
	for G in range(99,76,-1):
		if E>>G&1:E^=0x2c9352aa6cc054468311<<G-77
	C=E|A<<77;return[C>>A&1^o[A]for A in range(100)]
def AG():
	A=2**64-1;J=0xa00ddf6c379149cb7fe9d6919bea814f
	def z():
		for C in range(1,A):
			D=E=B=0;Z,H=J&A,J>>64
			for G in range(10):I=0xd2e7470ee14c6c93*C;N=0xca5a826395121157*E;C,D,E,B=N>>64^D^Z,N&A,I>>64^B^H,I&A;Z=Z+0x9e3779b97f4a7c15&A;H=H+0xbb67ae8584caa73b&A
			for L in(C,D,E,B):yield L&4294967295;yield L>>32
	D=z()
	def Z(B):
		A=next(D)*B
		while A&4294967295<2**32%B:A=next(D)*B
		return A>>32
	C=list(range(e))
	for E in range(e-1,0,-1):P=Z(E+1);C[E],C[P]=C[P],C[E]
	F=[[]for A in range(e)]
	for(L,Q)in enumerate([6,73,20,212,167,270,49,194,131,1075,1,0,2,3,3,2,1,1,0,1,0,0,1,0,2,3,1,0,0,4,0,0,7,2,0]):
		t=10 if L<10 else 3
		for X in range(Q+1):s=[Z(29)for A in range(t)];r=[Z(64)for A in range(t)]
		for(V,W)in zip(s,r):
			for U in range(64):F[C[V*64+U]].append(L*64+(U+W)%64)
	for G in range(e):F[G]+=[S+G,S+G-1]
	return[[A for A in A if not O[0]<=A<O[1]]for A in F]
q=AG()
def AH(C):
	r=[[P]*B(A)for A in q]
	for U in range(A5+1):
		if all(D(C[A]<0 for A in A)%2==0 for A in q):return C
		for(L,W)in zip(q,r):
			F=[C[A]-B for(A,B)in zip(L,W)];E=A=1e30;J=V=0
			for(G,Z)in enumerate(F):
				if Z<0:V^=1;Z=-Z
				if Z<E:E,A,J=Z,E,G
				elif Z<A:A=Z
			E,A=E*w,A*w
			for(G,Q)in enumerate(L):
				Z=F[G];S=A if G==J else E
				if V^(Z<0):S=-S
				W[G]=S;C[Q]=Z+S
def AI(G):
	C=int(''.join('01'[G[A]<0]for A in range(O[0])),2);A,J=Z(C,2**32)
	if b((A<<4).to_bytes(264,'big'))!=J:return
	return Z(A,1<<v)
A1=[((1,0),(0,1),(0,0)),((0,1),(-1,0),(0,63)),((-1,0),(0,-1),(63,63)),((0,-1),(1,0),(63,0))]
class AJ:
	def __init__(C,c):
		t=b' \t\r\n';R=open(c,'rb').read();E,A=[],2
		if R[:2]!=b'P5':raise ValueError('not a binary PGM (P5)')
		while B(E)<3:
			while R[A]in t:A+=1
			if R[A]==35:
				while R[A]not in b'\r\n':A+=1
				continue
			I=A
			while R[A]not in t:A+=1
			E.append(int(R[I:A]))
		C.W,C.H,J=E;C.V=1+(J>255);C.R,C.U,C.Q=R,A+1,C.W*C.V
	def a(C,B):C.L=H(2,round(.7*B));C.I=H(1,C.L//4)
	def at(B,J,N,r):
		K,L,p=J;I=K+N*L+r*p;H=B.L;E,G=int(I.real-H/2+.5),int(I.imag-H/2+.5)
		if E<0 or G<0 or E+H>B.H or G+H>B.W:return
		t=B.V;A=B.U+E*B.Q+G*t;return D(D(B.R[A:A+H*t:B.I*t])for A in range(A,A+H*B.Q,B.I*B.Q))
	def t(C):
		G=[P]*51
		for(V,T,Q,W)in((C.V,C.Q,C.W,C.H),(C.Q,C.V,C.H,C.W)):
			f,U=min(1500,Q-2),min(1500,W-2)
			for L in range(16):
				Z=C.U+(Q-f)//2*V+((W-U)//2+(2*L+1)*U//32)*T;O=C.R[Z:Z+f*V:V];M=[abs(A-B)for(A,B)in zip(O,O[1:])];y=D(M)/(B(M)or 1);M=[A-y for A in M]
				for E in range(51):G[E]+=D(A*B for(A,B)in zip(M,M[E:]))
		if not G[0]:return
		G=[A/G[0]for A in G];R=[B+H(0,G[A-1]*(A>2),G[A+1])for(A,B)in enumerate(G[:50])];I=[A for A in range(2,49)if G[A-1]<=G[A]>=G[A+1]]
		if not I:return
		t=.4*H(R[A]for A in I)
		for E in I:
			if R[E]>=t and all(H(R[int(A*E*.94):int(A*E*1.06)+2])>=t for A in(2,3)if A*E*1.06+1<=48):break
		else:return
		t=.2*H(G[A]for A in I);n,k,J=E,0,0
		for L in range(1,48//E+1):
			A=round(L*n)
			if A>48:break
			A=H((A-1,A,A+1),key=lambda A:G[A]-9*(A>48))
			if A<2:break
			N,j,r=G[A-1:A+2];S=N-2*j+r
			if S>=0 or j<t:break
			k+=L*L;J+=L*(A+.5*(N-r)/S);n=J/k
		return n
	def y(R,lat,ci,cj):
		G=[[P]*8 for A in range(8)]
		for A in range(8):
			for E in range(8):
				I=[R.at(lat,ci+I+A/8-.5,cj+B+E/8-.5)for I in range(-8,9)for B in range(-8,9)];I=[A for A in I if A is not C]
				if B(I)<20:return
				Z=D(I)/B(I);G[A][E]=D((A-Z)**2 for A in I)/B(I)
		J,A,E=H((G[A][E],A,E)for A in range(8)for E in range(8))
		def h(N,j,r):S=N-2*j+r;return P if S>=0 else H(-.5,min(.5,.5*(N-r)/S))/8
		N=A/8-.5+h(G[A-1][E],G[A][E],G[A-7][E]);O=E/8-.5+h(G[A][E-1],G[A][E],G[A][E-7]);Q=min(min(A)for A in G);return J,N,O,J/H(Q,1e-09)
	def x(t,u,j):
		t.a(j);A=()
		for U in range(-20,21):
			G=j*1j**(-U/180);E=u,G,1j*G;C=t.y(E,0,0)
			if C and(not A or C[0]>A[0][0]):A=C,E
		if A and A[0][3]>1.2:
			(T,W,X,T),(D,G,H)=A;D=D+W*G+X*H;I=[(0,0,D)];E=D,G,H;L,Z=4,0
			while L<4000 and Z<2:
				s=B(I)
				for(V,Q)in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
					for y in(0,.25,-.25,.5,-.5):
						N,O=round(L*(V-Q*y)),round(L*(Q+V*y));C=t.y(E,N,O)
						if C and C[3]>1.2 and abs(C[1])<.35 and abs(C[2])<.35:I.append((N,O,D+(N+C[1])*G+(O+C[2])*H));break
				Z=Z+1 if B(I)==s else 0;D,G,H=E=r(I,E);L*=2
			I=[A for A in I for I in[D+A[0]*G+A[1]*H-A[2]]if I.real**2+I.imag**2<(.3*j)**2];D,G,H=E=r(I,E);J,K=abs(G),abs(H)
			if B(I)>=12 and abs(J/j-1)<.06 and abs(K/j-1)<.06 and abs((G*H.conjugate()).real)<.035*J*K:t.a((J+K)/2);return E
	def e(R,lat,ci,cj):
		A=192;F=[[R.at(lat,ci+I,cj+B)for B in range(A)]for I in range(A)];E=sorted(A for I in F for A in I if A is not C)
		if B(E)<A*A//2:return
		t=(E[B(E)//10]+E[B(E)*9//10])/2;z=[[2 if A is C else A<t for A in A]for A in F];G=C
		for L in range(4):
			(T,H),(V,W),(U,Q)=A1[L];M=[(U+T*A+H*B,Q+V*A+W*B)for(A,B)in j];y=[(M[A],o[A])for A in range(95,100)]
			for I in range(128):
				for J in range(128):
					if any(z[I+A][J+B]!=C for((A,B),C)in y):continue
					s=0
					for x in range(77,95):K,O=M[x];s=s<<1|(z[I+K][J+O]^o[x])&1
					Z=p(s);N=D(z[I+A][J+B]!=C for((A,B),C)in zip(M,Z))
					if N<=13 and(G is C or N<G[0]):G=N,L,ci+I,cj+J,s
		return G
	def z(E,t,s,r):Z,B,C=t;(D,W),(G,H),(U,Q)=A1[E.E];A,J=64*(s[0]-E.O[0]),64*(s[1]-E.O[1]);N=E.A[0]+D*A+W*J+U+r[0];O=E.A[1]+G*A+H*J+Q+r[1];return Z+N*B+O*C,D*B+G*C,W*B+H*C
	def g(R,lat,t,Z,I,S=C):
		G=S
		for L in I:
			H=R.z(lat,t,L);M=[R.at(H,A,B)for(A,B)in j]
			if C not in M:
				N=D(A-2*A*B for(A,B)in zip(M,Z))
				if G is C or N>G[0]:G=N,L,M
		return G
	def B(R,lat,tile,s,r):
		F=r
		for(H,J)in((2,.25),(5,.5)):
			G=R.g(lat,tile,F,[(s[0]+E*J,s[1]+G*J)for E in range(-H,H+1)for G in range(-H,H+1)])
			if G is C:return
			for E in(J/2,J/4):A=G[1];G=R.g(lat,tile,F,((A[0]-E,A[1]),(A[0]+E,A[1]),(A[0],A[1]-E),(A[0],A[1]+E)),G)
			Z,O=G[1:];I=[A for(A,B)in zip(O,F)if B];N=[A for(A,B)in zip(O,F)if not B];Q=(D(I)/B(I)+D(N)/B(N))/2
			if D((A<Q)!=B for(A,B)in zip(O,F))<=20:return Z
	def f(t,lat,tile,s,r):A=t.z(lat,tile,s);M=[t.at(A,B,C)for B in range(64)for C in range(64)];I=[(M[A*64+B],C)for((A,B),C)in zip(j,r)];G=[A for(A,B)in I if B];N=[A for(A,B)in I if not B];E,L=D(G)/B(G),D(N)/B(N);Q=(D((A-E)**2 for A in G)+D((A-L)**2 for A in N))/B(I);R,Z=(L-E)/H(Q,1e-09),(L+E)/2;return[P if A is C else H(-2e1,min(2e1,(A-Z)*R))for A in M]
def r(M,Z):
	C=[[P]*4 for A in range(3)]
	for D in M:
		G=(1.,)+D
		for A in range(3):
			for E in range(4):C[A][E]+=G[A]*G[E]
	def e(c):A=[[C[D][3 if A==c else A]for A in range(3)]for D in range(3)];return A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1])-A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0])+A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0])
	H=e(3)
	if abs(H)<1e-06*(C[1][1]*C[2][2]+1):return Z
	return tuple(e(A)/H for A in range(3))
def A2(c):
	A=1
	for D in range(c):A=A<<1^16777243*(A>>23)
	return A
def AK(I):
	C={}
	for(H,L)in I.items():
		A=A2(H)
		while A:
			D=A&-A
			if D not in C:C[D]=A,L;break
			A^=C[D][0];L^=C[D][1]
		if L>A:raise ValueError('bad metadata')
	if B(C)<24 or B(I)<48:return
	Z=0
	for D in sorted(C,reverse=c):A,L=C[D];Z|=(L^(A&Z).bit_count()&1)*D
	return Z
class AL:
	def __init__(B,L):
		A=D((L>>1+A&1)<<17-A for A in range(18))
		if L&1|L>>19 or not 0<A<16385:raise ValueError('unsupported volume')
		B.M,B.K=L,A;B.s={};B.C={};B.J=C
	def add(D,p,r):
		K='tile %d contradicts the tiles read before';H=r;E=p;G=D.s.get(E)
		if G is not C:
			if G!=H:raise ValueError(K%E)
			return
		D.s[E]=H
		if D.J is not C:return
		if E<D.K:A=1<<D.K-1-E
		else:j=D.K+127>>7;A=int.from_bytes(b''.join(h(i,7,0,E,B)for B in range(j)),'big')>>128*j-D.K
		M=H
		while A:
			F=A&-A;J=D.C.get(F)
			if J is C:
				D.C[F]=A,M
				if B(D.C)==D.K:D.Z()
				return
			A^=J[0];M^=J[1]
		if M:raise ValueError(K%E)
	def Z(B):
		K,L=B.K,v;s={};Z=0
		for E in sorted(B.C,reverse=c):
			A,H=B.C[E];A^=E
			while A:D=A&-A;H^=s[D];A^=D
			s[E]=H;Z=Z<<L|H
		G=-K*L%8;C=(Z<<G).to_bytes(K*L+G>>3,'big');h=int.from_bytes(C[32:36],'big')
		if y(C[36:36+h])!=C[:32]:raise ValueError('the volume solves, but its SHA-256 is wrong')
		B.J=C[36:36+h]
	def D(A):return'%d / %d symbols, %s'%(B(A.s),A.K,'done'if A.J is not C else'more')
class AM:
	def __init__(D):D.G=C;D.w=[]
	def v(D,p):
		t='   ';E=p;G=AJ(E);H=J=C;L=G.t();print('%s: pitch estimate %.2f px'%(E,L)if L else'%s: no pitch estimate'%E);L=L or 3.
		for U in sorted((1.4*1.08**A for A in range(29)),key=lambda A:abs(A-L)):
			for(V,H)in enumerate(A for(L,Q)in((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3))for A in[G.x(G.H*L+1j*G.W*Q,U)]if A):
				J=D.r(G,H)
				if J or V:break
			if J:break
			print('%s: trial pitch %.2f px: no tile placed'%(E,U))
		if H is C:return'%s: no cell lattice found'%E
		if J is C:return'%s: no tile address found (another row, or a mirror image?)'%E
		i,j,r=H;Z=abs(r);print('%s: cell lattice, pitch %.3f px, angle %.1f deg, turn %d; %d tiles placed, decoding'%(E,(Z+abs(j))/2,r.real/Z*57.3,90*G.E,B(J)));T,A=D.T,D.G;M=P=0
		for(K,W)in J.items():
			if(M,P)==(16,0):break
			O=T*Q+K[0]*N+K[1]
			if A is not C:
				if A.J is not C:break
				if O in A.s:continue
			M+=1;h=D.h(G,K,W,O,J,H)
			if M%20==0:print('.',end='',flush=c)
			if not h:continue
			P+=1;y=[(O,)+h]
			if A is C:
				D.w+=y;S=AK({A:B for(A,B,C)in D.w})
				if S is C:continue
				A=D.G=AL(S);y=D.w
			for(R,k,m)in y:
				if(A.M&A2(R)).bit_count()&1==k:A.add(R,m)
		s=A.s if A else{};F=sorted({A//Q for A in s}|{T})
		for I in range(0,B(F),2):
			print('\n'+t.join('page %-19d'%A for A in F[I:I+2]))
			for X in range(n):print(t.join(''.join('#'if A*Q+X*N+B in s else'o'if A==T and(X,B)in J else'.'for B in range(N))for A in F[I:I+2]))
		return'%s: page %d, %d/%d tiles placed, %d decoded, %d certified; %s'%(E,T,B(J),Q,M,P,A.D()if A else'more')
	def r(A,E,c):
		M=c;R=E
		for(H,J)in((-96,-96),(-300,-96),(108,-96),(-96,-300),(-96,108),(-500,-96),(308,-96),(-96,-500),(-96,308)):
			G=R.e(M,H,J)
			if not G:continue
			f,R.E,*R.A,L=G;A.T,O=Z(L,Q);R.O=Z(O,N);I,r,t={},[],[R.O]
			for C in t:
				if not A.p(R,M,C,I):r.append(C)
				for(V,W)in((0,1),(1,0),(0,-1),(-1,0)):
					D=C[0]+V,C[1]+W
					if 0<=D[0]<n and 0<=D[1]<N and D not in t:t.append(D)
			for C in r:A.p(R,M,C,I)
			if B(I)>=3:return I
	def p(t,J,lat,tile,s,c=C):
		M=c;F=s;E=tile;L=r([B[3]for(A,B)in F.items()if H(abs(A[0]-E[0]),abs(A[1]-E[1]))<3],C)
		for A in(1,2,3,4):
			G=[F[E[0]+D,E[1]+B]for D in range(-A,A+1)for B in range(-A,A+1)if(E[0]+D,E[1]+B)in F]
			if G:break
		P=4 if M==0 else 0;V=(D(A[P]for A in G)/B(G),D(A[P+1]for A in G)/B(G))if G else(0,0)
		if M==1 and not L:return
		K,V=(L,(0,0))if L and M!=0 else(lat,V);Z=J.B(K,E,V,p(t.T*Q+E[0]*N+E[1]))
		if Z:I,j=[C[0]+31.5*(C[1]+C[2])for C in(J.z((0,1,1j),E,(0,0)),J.z(K,E,Z))];U,R,S=lat;T,O=j-U-I.real*R-I.imag*S,(R.conjugate()*S).imag;F[E]=Z+(K,(I.real,I.imag,j),(T.conjugate()*S).imag/O,(R.conjugate()*T).imag/O)
		return Z
	def h(D,K,tile,s,r,t=C,H=C):
		A=H;Z=t;C=r;E=tile;I,j=s[2],p(C);L=AC(D.T,64*E[0],64*E[1]);T,W=AD(C);N=[AE[(T*A+W)%f]for A in range(f)]
		for G in((0,0),(.125,0),(-.125,0),(0,.125),(0,-.125)):
			F=K.f(I,E,(s[0]+G[0],s[1]+G[1]),j);y=[-F[A]if L[A]else F[A]for A in N];y[O[0]:O[0]]=[P]*(O[1]-O[0]);y=AH(y);n=y and AI(y)
			if n:return n
		if Z:
			M={A:B for(A,B)in Z.items()if A!=E}
			if D.p(K,A,E,M,I is A):return D.h(K,E,M[E],C)
def AN():
	D=AM()
	while c:
		try:G=input('scan (PGM file; empty line ends): ').split()
		except EOFError:break
		if not G:break
		try:print(D.v(G[0]))
		except Exception as t:print('%s: %s'%(G[0],t))
		J=D.G
		if J and J.J is not C:A=J.J;print('volume complete: %d bytes, SHA-256 %s'%(B(A),y(A).hex()));K=A[0]+3;I=K+int.from_bytes(A[K-2:K],'big');open('d.py','wb').write(d(int.from_bytes(A[K:I],'big'),b'',A[1:K-2]));open('d.ata','wb').write(A[I:]);print('d.py and d.ata written; next: python3 d.py FOLDER');return
	print('volume not complete: '+D.G.D()if D.G else'no volume found')
AN()
