"""read_scan.py -- the shape pass's reader of section 7 (the scan): class Scan
(box, at, phase, find_lattice, sweep, track, first_tile, frame, site_reads,
score, place, tile_llrs) and the free functions cos_sin, fit_lattice, solve3.
Read-only on the tree: it reads the SNAPSHOT under
build/stage3-revamp/shape/snapshot/ (manifest.json's sha256 checked) and writes
build/stage3-revamp/shape/read_scan.{json,log} (read_scan.md is written by hand
from the json).

Every candidate is a hand-minified text change of the snapshot c.py (the
equivalent of a change to c_readable.py, in c.py's own names; a new name is
an unused two-character one, which M2 would only make cheaper).  Price: ideal
bytes from make_c.Scorer under the whole b.py at (0,1,2,3,4,6), as costmap.py;
the delta is ideal(variant) - ideal(c.py).  Standalone deltas are on the
snapshot alone; the cumulative ones apply the candidates in order; the full
set and its subsets are priced exactly with cm2_enc.encode.

Checks: each variant compiles; the 'identical' set is executed beside the
snapshot (both module texts exec'd, no prefix: d and b are only read by main
and certify) and compared value for value: fit_lattice on random points,
sweep on the material, and the whole placement of a real scan
(build/stage3/e2e/material/free_p1_600.pgm: the ladder, the lattices, the
first tile, every tile placed) and the soft bits of five placed tiles; with
the wall time of each.  One process.

  cd bootstrap/.. && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/read_scan.py [--no-material]
"""
import hashlib
import importlib.util
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = HERE.parents[2]
OUT = BOOT / "build" / "stage3-revamp" / "shape"
SNAP = OUT / "snapshot"
MAT = BOOT / "build" / "stage3" / "e2e" / "material" / "free_p1_600.pgm"
sys.path.insert(0, str(BOOT / "stage3" / "lab"))
sys.path.insert(0, str(BOOT / "r3"))
sys.path.insert(0, str(BOOT / "typed"))
LOG = open(OUT / "read_scan.log", "w")


def log(m):
    print(m, flush=True)
    LOG.write(m + "\n")
    LOG.flush()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sha(b):
    return hashlib.sha256(b).hexdigest()


man = json.loads((SNAP / "manifest.json").read_text())
for f, r in man["files"].items():
    assert sha((SNAP / f).read_bytes()) == r["sha256"], f
MC = load("make_c_snapshot", SNAP / "make_c.py")
import cm2_enc  # noqa: E402

C0 = (SNAP / "c.py").read_text()
BPY = (SNAP / "b.py").read_bytes()
ORDERS = (0, 1, 2, 3, 4, 6)
SC = MC.Scorer(BPY)


def ib(text):
    return SC(text.encode()) / 8


def sub(text, old, new):
    n = text.count(old)
    assert n == 1, (n, old[:80])
    return text.replace(old, new)


# ---- the candidates: each a function text -> text --------------------------------
T = "\t"

AF_DEF = ("def Af(L):\n\tK=L*3.141592653589793/180;D=E=I;J=1.\n\tfor A in range(30):\n"
          "\t\tif A%4==0:D+=J\n\t\telif A%4==1:E+=J\n\t\telif A%4==2:D-=J\n\t\telse:E-=J\n"
          "\t\tJ*=K/(A+1)\n\treturn D,E\n")


def k_cos(t):
    """cos_sin's series -> Python's complex power: the sweep's lattice at angle
    A/2 degrees is p * 1j ** (A / 180)."""
    t = sub(t, AF_DEF, "")
    return sub(t, "\t\t\tD,B=Af(A*.5);G=cy,cx,p*D,-p*B,p*B,p*D;",
               "\t\t\tB=p*1j**(A/180);G=cy,cx,B.real,-B.imag,B.imag,B.real;")


def k_phase_args(t):
    """phase(lat, ci, cj, n, step): every caller passes n=8, step=1."""
    t = sub(t, "\tdef n(M,lat,ci,i,k,p):\n", "\tdef n(M,lat,ci,i):\n")
    t = sub(t, "for A in range(-k,k+1,p)for C in range(-k,k+1,p)", "for A in range(-8,9)for C in range(-8,9)")
    t = sub(t, "J=t.n(G,0,0,8,1)", "J=t.n(G,0,0)")
    return sub(t, "J=t.n(G,O,P,8,1)", "J=t.n(G,O,P)")


def k_rot(t):
    """ROT_M and ROT_T -> one table of (a, b), the turn's first row; the second
    row is (-b, a) and the corner (63*(a+b<0), 63*(a<b))."""
    t = sub(t, "A9=[((1,0),(0,1)),((0,1),(-1,0)),((-1,0),(0,-1)),((0,-1),(1,0))]\n",
            "A9=[(1,0),(0,1),(-1,0),(0,-1)]\n")
    t = sub(t, "AA=[(0,0),(0,63),(63,63),(63,0)]\n", "")
    t = sub(t, "(W,H),(U,Z)=A9[y];R,g=AA[y];", "W,H=A9[y];U,Z=-H,W;R,g=63*(W+H<0),63*(W<H);")
    return sub(t, "(G,H),(U,Z)=A9[A.P];Q,R=AA[A.P];", "G,H=A9[A.P];U,Z=-H,G;Q,R=63*(G+H<0),63*(G<H);")


def k_rot_keep_t(t):
    """ROT_M -> the (a, b) table only; ROT_T kept."""
    t = sub(t, "A9=[((1,0),(0,1)),((0,1),(-1,0)),((-1,0),(0,-1)),((0,-1),(1,0))]\n",
            "A9=[(1,0),(0,1),(-1,0),(0,-1)]\n")
    t = sub(t, "(W,H),(U,Z)=A9[y];", "W,H=A9[y];U,Z=-H,W;")
    return sub(t, "(G,H),(U,Z)=A9[A.P];", "G,H=A9[A.P];U,Z=-H,G;")


AT_OLD = "\tdef at(M,lat,U,W):A,C,D,E,F,G=lat;return M.l(A+U*D+W*F,C+U*E+W*G)\n"
TRACK_OLD = ("\t\t\t(Y,T,U,Y),(H,I,B,C,D,E)=L;F=[(0,0,H+T*B+U*D,I+T*C+U*E)];G=F[0][2],F[0][3],B,C,D,E;K,N=4,0\n")
TRACK_PT_OLD = (":H,I,B,C,D,E=G;W,Z=O+J[1],P+J[2];F.append((O,P,H+W*B+Z*D,I+W*C+Z*E));break\n")
TRACK_END_OLD = ("\t\t\tH,I,B,C,D,E=G;F=[A for A in F if(H+A[0]*B+A[1]*D-A[2])**2+(I+A[0]*C+A[1]*E-A[3])**2<(.3*p)**2];"
                 "H,I,B,C,D,E=G=AB(F,G);Q,R=(B*B+C*C)**.5,(D*D+E*E)**.5\n"
                 "\t\t\tif A(F)>=12 and abs(Q/p-1)<.06 and abs(R/p-1)<.06 and abs(B*D+C*E)<.035*Q*R:t.r((Q+R)/2);return G\n")
CELL_DEF = "def Al(L,i,j):A,B,C,D,E,F=L;return A+i*C+j*E,B+i*D+j*F\n"


def k_cell(t):
    """One helper cell(lat, i, j) -> (y, x), the lattice's pixel of cell (i, j),
    for at, track's three spellings of it and frame (frame's two steps are
    cell() of the lattice's own vectors)."""
    t = sub(t, "class Ae:\n", CELL_DEF + "class Ae:\n")
    t = sub(t, AT_OLD, "\tdef at(M,lat,U,W):return M.l(*Al(lat,U,W))\n")
    t = sub(t, TRACK_OLD, "\t\t\t(Y,T,U,Y),G=L;F=[(0,0)+Al(G,T,U)];G=F[0][2:]+G[2:];K,N=4,0\n")
    t = sub(t, TRACK_PT_OLD, ":F.append((O,P)+Al(G,O+J[1],P+J[2]));break\n")
    t = sub(t, TRACK_END_OLD,
            "\t\t\tF=[A for A in F if D((B-C)**2 for(B,C)in zip(Al(G,A[0],A[1]),A[2:]))<(.3*p)**2];"
            "H,I,B,C,S,E=G=AB(F,G);Q,R=(B*B+C*C)**.5,(S*S+E*E)**.5\n"
            "\t\t\tif A(F)>=12 and abs(Q/p-1)<.06 and abs(R/p-1)<.06 and abs(B*S+C*E)<.035*Q*R:t.r((Q+R)/2);return G\n")
    t = sub(t, "def i(A,t,c,J):O,I,B,C,D,F=t;", "def i(A,t,c,J):")
    return sub(t, "return O+W*B+N*D,I+W*C+N*F,G*B+U*D,G*C+U*F,H*B+Z*D,H*C+Z*F",
               "O=(0,0)+t[2:];return Al(t,W,N)+Al(O,G,U)+Al(O,H,Z)")


G_OLD = "\tdef g(N,lat,tile,dd):A,D,F,G,T,U=N.i(lat,tile,dd);return[N.l(A+W*F+C*T,D+W*G+C*U)for(W,C)in i]\n"
U_HEAD_OLD = "\tdef u(N,lat,tile,dd,p):O,P,F,E,T,U=N.i(lat,tile,dd);V=N.l;K=[V(O+A*F+C*T,P+A*E+C*U)for A in range(64)for C in range(64)];"


def k_frame_as_lat(t):
    """frame() returns a lattice of the tile's own cells: site_reads and
    tile_llrs read it through at() instead of unpacking it and spelling the
    pixel again."""
    t = sub(t, G_OLD, "\tdef g(N,lat,tile,dd):F=N.i(lat,tile,dd);return[N.at(F,*A)for A in i]\n")
    return sub(t, U_HEAD_OLD, "\tdef u(N,lat,tile,dd,p):F=N.i(lat,tile,dd);K=[N.at(F,A,C)for A in range(64)for C in range(64)];")


L_OLD = ("\tdef l(A,n,r):\n\t\tC=A.R;F,G=int(n-C/2+.5),int(r-C/2+.5)\n"
         "\t\tif F<0 or G<0 or F+C>A.H or G+C>A.W:return\n"
         "\t\tL,I,B=A.L,A.F,A.E;t=A.O+F*A.Q+G*B;return D(D(L[A:A+C*B:I*B])for A in range(t,t+C*A.Q,I*A.Q))\n")


def k_box_in_at(t):
    """(needs cell and frame-as-lattice) box has one caller left, at: one
    method."""
    t = sub(t, L_OLD, "")
    return sub(t, "\tdef at(M,lat,U,W):return M.l(*Al(lat,U,W))\n",
               "\tdef at(A,lat,U,W):\n\t\tn,r=Al(lat,U,W);C=A.R;F,G=int(n-C/2+.5),int(r-C/2+.5)\n"
               "\t\tif F<0 or G<0 or F+C>A.H or G+C>A.W:return\n"
               "\t\tL,I,B=A.L,A.F,A.E;t=A.O+F*A.Q+G*B;return D(D(L[A:A+C*B:I*B])for A in range(t,t+C*A.Q,I*A.Q))\n")


J_OLD = ("\tdef j(N,lat,tile,dd,word):\n\t\tF=0\n\t\tfor(A,B)in zip(N.g(lat,tile,dd),word):\n"
         "\t\t\tif A is C:return\n\t\t\tF+=-A if B else A\n\t\treturn F\n")
X_SEARCH_OLD = ("\t\t\tE=C\n\t\t\tfor y in range(-k,k+1):\n\t\t\t\tfor U in range(-k,k+1):\n"
                "\t\t\t\t\tF=s[0]+y*G,s[1]+U*G;I=N.j(J,L,F,f)\n"
                "\t\t\t\t\tif I is not C and(E is C or I>E[0]):E=I,F\n"
                "\t\t\tif E is C:return\n"
                "\t\t\tfor X in(G/2,G/4):\n\t\t\t\tc=E[1]\n"
                "\t\t\t\tfor F in((c[0]-X,c[1]),(c[0]+X,c[1]),(c[0],c[1]-X),(c[0],c[1]+X)):\n"
                "\t\t\t\t\tI=N.j(J,L,F,f)\n\t\t\t\t\tif I is not C and I>E[0]:E=I,F\n")
REFINE_NEW = "\t\t\tfor X in(G/2,G/4):c=E[1];E=N.j(J,L,f,((c[0]-X,c[1]),(c[0]+X,c[1]),(c[0],c[1]-X),(c[0],c[1]+X)),E)\n"


def k_argmax(t):
    """place's two argmax loops (the grid, then the four neighbours twice) and
    score -> one method best(lat, tile, word, residuals, best=None)."""
    t = sub(t, J_OLD, "\tdef j(N,J,L,f,s,E=C):\n\t\tfor F in s:\n\t\t\tB=N.g(J,L,F)\n"
                      "\t\t\tif C not in B:\n\t\t\t\tI=D(-A if B else A for(A,B)in zip(B,f))\n"
                      "\t\t\t\tif E is C or I>E[0]:E=I,F\n\t\treturn E\n")
    return sub(t, X_SEARCH_OLD, "\t\t\tE=N.j(J,L,f,[(s[0]+y*G,s[1]+U*G)for y in range(-k,k+1)for U in range(-k,k+1)])\n"
                                "\t\t\tif E is C:return\n" + REFINE_NEW)


PLACE_GATE_OLD = "B=[A for(A,B)in zip(Q,f)if B];S=[A for(A,B)in zip(Q,f)if not B];V=(D(B)/A(B)+D(S)/A(S))/2"
LLR_CAL_OLD = ("B=[(K[A*64+B],C)for((A,B),C)in zip(i,p)];G=[A for(A,B)in B if B];J=[A for(A,B)in B if not B];"
               "L,M=D(G)/A(G),D(J)/A(J);t=(D((A-L)**2 for A in G)+D((A-M)**2 for A in J))/A(B);")
CAL_DEF = ("def Am(R,W):B=[A for(A,B)in zip(R,W)if B];C=[A for(A,B)in zip(R,W)if not B];return B,C,D(B)/A(B),D(C)/A(C)\n")


def k_calib(t):
    """place's gate and tile_llrs's calibration split the sites' reads into ink
    and paper and take their means the same way: one helper."""
    t = sub(t, "class Ae:\n", CAL_DEF + "class Ae:\n")
    t = sub(t, PLACE_GATE_OLD, "B,S,V,y=Am(Q,f);V=(V+y)/2")
    return sub(t, LLR_CAL_OLD, "G,J,L,M=Am([K[A*64+B]for(A,B)in i],p);t=(D((A-L)**2 for A in G)+D((A-M)**2 for A in J))/100;")


PH_OLD1 = "\t\tG=[[I]*8 for A in range(8)]\n"
PH_OLD2 = "N=D(B)/A(B);G[E][F]=D((A-N)**2 for A in B)/A(B)\n\t\tJ=max((G[E][F],E,F)for E in range(8)for F in range(8));R,E,F=J\n"
PH_OLD3 = "O=E/8-.5+H(G[E-1][F],G[E][F],G[(E+1)%8][F]);P=F/8-.5+H(G[E][F-1],G[E][F],G[E][(F+1)%8]);t=min(min(F)for F in G);"


def k_phase_dict(t):
    """phase's 8 x 8 table -> a dict keyed (a, b): the max and the min run over
    it, the neighbours wrap with % 8."""
    t = sub(t, PH_OLD1, "\t\tG={}\n")
    t = sub(t, PH_OLD2, "N=D(B)/A(B);G[E,F]=D((A-N)**2 for A in B)/A(B)\n\t\tJ=max((G[A],)+A for A in G);R,E,F=J\n")
    return sub(t, PH_OLD3, "O=E/8-.5+H(G[(E-1)%8,F],G[E,F],G[(E+1)%8,F]);P=F/8-.5+H(G[E,(F-1)%8],G[E,F],G[E,(F+1)%8]);t=min(G.values());")


FIT_OLD_START = "def AB(t,D):\n"
FIT_OLD_END = "j=[1]\n"
FIT_NEW = ("def AB(t,L):\n\tG=[[I]*5 for A in range(3)]\n\tfor B in t:\n\t\tB=(1.,)+B\n"
           "\t\tfor A in range(3):\n\t\t\tfor F in range(5):G[A][F]+=B[A]*B[F]\n"
           "\tdef f(k,q):M=[[G[A][q if F==k else F]for F in range(3)]for A in range(3)];"
           "return M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])-M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])"
           "+M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0])\n"
           "\tB=f(0,0)\n\tif abs(B)<1e-06*(G[1][1]*G[2][2]+1):return L\n"
           "\treturn tuple(f(A,F)/B for A in range(3)for F in(3,4))\n")


def k_fit(t):
    """fit_lattice + solve3 -> one function: the normal equations accumulated
    as one 3 x 5 table (y and x as columns 3, 4), det(A) once, Cramer by
    column swap, the determinant as its cyclic sum; solve3's unit goes."""
    a = t.index(FIT_OLD_START)
    b = t.index(FIT_OLD_END, a)
    return t[:a] + FIT_NEW + t[b:]


FL_OLD = ("\tdef f(A):\n\t\tfor(F,C)in((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3)):\n"
          "\t\t\tB=A.U(A.H*F,A.W*C,A.y)\n\t\t\tif B:yield B\n")


def k_fit_cyclic(t):
    """fit_merge with the determinant as its cyclic sum through sum(): shorter,
    but sum() of floats is compensated since CPython 3.12, so the last bit
    can differ (151 of 200 random fits differ in the last place)."""
    t = k_fit(t)
    return sub(t, "return M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])-M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])"
                  "+M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0])\n",
               "return D(M[0][A]*(M[1][A-2]*M[2][A-1]-M[1][A-1]*M[2][A-2])for A in range(3))\n")


def k_inline_find(t):
    """find_lattice (a generator with one caller, read_scan) -> a generator
    expression in read_scan's loop."""
    t = sub(t, FL_OLD, "")
    return sub(t, "\t\t\tfor(r,I)in enumerate(G.f()):\n",
               "\t\t\tfor(r,I)in enumerate(A for A in(G.U(G.H*A,G.W*B,G.y)for(A,B)in((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3)))if A):\n")


DIRS_DEF = "Ao=(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)\n"


def k_dirs(t):
    """(needs argmax) one table of the eight directions: track's ring, place's
    refinement (its first four as (-b, -a)), decode_tile's retries (as
    (b, a) / 8): the same order as each spells today."""
    t = sub(t, "class Ae:\n", DIRS_DEF + "class Ae:\n")
    t = sub(t, "for(M,r)in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):", "for(M,r)in Ao:")
    t = sub(t, REFINE_NEW, "\t\t\tfor X in(G/2,G/4):c=E[1];E=N.j(J,L,f,((c[0]-X*B,c[1]-X*A)for(A,B)in Ao[:4]),E)\n")
    return sub(t, "\t\tfor X in((0,0),(.125,0),(-.125,0),(0,.125),(0,-.125)):\n",
               "\t\tfor X in[(0,0)]+[(B/8,A/8)for(A,B)in Ao[:4]]:\n")


FT_OLD_PADS = ";c=[(Q[A],t[A])for A in range(95,100)]\n"
FT_OLD_ANY = "\t\t\t\t\tif any(E[I+A][G+B]!=C for((A,B),C)in c):continue\n"
FT_OLD_CNT = "\t\t\t\t\tfor x in range(77,95):O,S=Q[x];J=J<<1|(E[I+O][G+S]^t[x])&1\n"
FT_OLD_ERR = "f=u(J);N=D(E[I+A][G+B]!=C for((A,B),C)in zip(Q,f))\n"


def k_first_cell(t):
    """first_tile: one lambda for 'the hard bit of site k at (R, C)' in the pad
    test, the counter and the error count."""
    t = sub(t, FT_OLD_PADS, ";h=lambda k:E[I+Q[k][0]][G+Q[k][1]]\n")
    t = sub(t, FT_OLD_ANY, "\t\t\t\t\tif any(h(A)!=t[A]for A in range(95,100)):continue\n")
    t = sub(t, FT_OLD_CNT, "\t\t\t\t\tfor x in range(77,95):J=J<<1|(h(x)^t[x])&1\n")
    return sub(t, FT_OLD_ERR, "f=u(J);N=D(h(A)!=f[A]for A in range(100))\n")


def k_maxpages(t):
    """RULING: first_tile's gate counter // TILES_PER_PAGE >= MAX_PAGES goes,
    and MAX_PAGES with it (its only reader)."""
    t = sub(t, "AK=(1<<18)//P\n", "")
    return sub(t, "\t\t\t\t\tif J//P>=AK:continue\n", "")


def k_8bit(t):
    """RULING: 16-bit PGM support goes (bpp): box reads one byte a pixel."""
    t = sub(t, "C.W,C.H,B=E;C.E=2 if B>255 else 1;C.L,C.O,C.Q=D,F+1,C.W*C.E", "C.W,C.H,B=E;C.L,C.O,C.Q=D,F+1,C.W")
    return sub(t, "L,I,B=A.L,A.F,A.E;t=A.O+F*A.Q+G*B;return D(D(L[A:A+C*B:I*B])for A in range(t,t+C*A.Q,I*A.Q))",
               "L,I=A.L,A.F;t=A.O+F*A.Q+G;return D(D(L[A:A+C:I])for A in range(t,t+C*A.Q,I*A.Q))")


CPLX_DEPS = ("phase_args", "cos_complex", "frame_as_lat", "argmax_score", "fit_merge", "inline_find")
FRAME_OLD = ("\tdef i(A,t,c,J):O,I,B,C,D,F=t;(G,H),(U,Z)=A9[A.P];Q,R=AA[A.P];E,V=64*(c[0]-A.X[0]),64*(c[1]-A.X[1]);"
             "W=A.J[0]+G*E+H*V+Q+J[0];N=A.J[1]+U*E+Z*V+R+J[1];return O+W*B+N*D,I+W*C+N*F,G*B+U*D,G*C+U*F,H*B+Z*D,H*C+Z*F\n")


def k_complex(t):
    """(on phase_args, cos_complex, frame_as_lat, argmax_score, fit_merge,
    inline_find) the lattice as three complex numbers (o, a, b), y the real
    part and x the imaginary: cell (i, j) at o + i a + j b.  at() spells it
    once (and takes box's body), the sweep builds (cy+1j*cx, a, 1j*a) with
    a = p*1j**(-A/180), track keeps complex points, frame returns
    (o', u-step, v-step), fit_lattice solves y and x at once with a complex
    right-hand side.  Products are real * complex and sums componentwise, so
    every coordinate is the same float as the 6-tuple's (signed zeros aside);
    the two step lengths become abs() (hypot) instead of sqrt(y*y+x*x)."""
    t = sub(t, L_OLD, "")
    t = sub(t, AT_OLD, "\tdef at(A,lat,U,W):\n\t\tB,C,E=lat;B=B+U*C+W*E;n,r=B.real,B.imag;C=A.R;F,G=int(n-C/2+.5),int(r-C/2+.5)\n"
                       "\t\tif F<0 or G<0 or F+C>A.H or G+C>A.W:return\n"
                       "\t\tL,I,B=A.L,A.F,A.E;t=A.O+F*A.Q+G*B;return D(D(L[A:A+C*B:I*B])for A in range(t,t+C*A.Q,I*A.Q))\n")
    t = sub(t, "\t\t\tB=p*1j**(A/180);G=cy,cx,B.real,-B.imag,B.imag,B.real;", "\t\t\tB=p*1j**(-A/180);G=cy+1j*cx,B,1j*B;")
    t = sub(t, TRACK_OLD, "\t\t\t(Y,T,U,Y),(H,B,E)=L;H=H+T*B+U*E;F=[(0,0,H)];G=H,B,E;K,N=4,0\n")
    t = sub(t, TRACK_PT_OLD, ":H,B,E=G;F.append((O,P,H+(O+J[1])*B+(P+J[2])*E));break\n")
    t = sub(t, TRACK_END_OLD,
            "\t\t\tH,B,E=G;F=[A for A in F if(S:=H+A[0]*B+A[1]*E-A[2]).real**2+S.imag**2<(.3*p)**2];"
            "H,B,E=G=AB(F,G);Q,R=abs(B),abs(E)\n"
            "\t\t\tif A(F)>=12 and abs(Q/p-1)<.06 and abs(R/p-1)<.06 and abs((B*E.conjugate()).real)<.035*Q*R:t.r((Q+R)/2);return G\n")
    t = sub(t, FRAME_OLD, "\tdef i(A,t,c,J):O,B,D=t;(G,H),(U,Z)=A9[A.P];Q,R=AA[A.P];E,V=64*(c[0]-A.X[0]),64*(c[1]-A.X[1]);"
                          "W=A.J[0]+G*E+H*V+Q+J[0];N=A.J[1]+U*E+Z*V+R+J[1];return O+W*B+N*D,G*B+U*D,H*B+Z*D\n")
    return sub(t, FIT_NEW, "def AB(t,L):\n\tG=[[I]*4 for A in range(3)]\n\tfor B in t:\n\t\tB=(1.,)+B\n"
                           "\t\tfor A in range(3):\n\t\t\tfor F in range(4):G[A][F]+=B[A]*B[F]\n"
                           "\tdef f(k):M=[[G[A][3 if F==k else F]for F in range(3)]for A in range(3)];"
                           "return M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])-M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])"
                           "+M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0])\n"
                           "\tB=f(3)\n\tif abs(B)<1e-06*(G[1][1]*G[2][2]+1):return L\n"
                           "\treturn tuple(f(A)/B for A in range(3))\n")


ALL = [  # (id, function, behaviour class, depends on)
    ("phase_args", k_phase_args, "identical", ()),
    ("cos_complex", k_cos, "rounding", ()),
    ("rot_table", k_rot, "identical", ()),
    ("rot_table_keep_T", k_rot_keep_t, "identical", ()),
    ("cell_helper", k_cell, "identical", ()),
    ("frame_as_lat", k_frame_as_lat, "identical", ()),
    ("box_in_at", k_box_in_at, "identical", ("cell_helper", "frame_as_lat")),
    ("argmax_score", k_argmax, "identical", ()),
    ("calib_helper", k_calib, "identical", ()),
    ("phase_dict", k_phase_dict, "identical", ()),
    ("fit_merge", k_fit, "identical", ()),
    ("fit_merge_cyclic", k_fit_cyclic, "rounding", ()),
    ("inline_find", k_inline_find, "identical", ()),
    ("dirs_table", k_dirs, "identical", ("argmax_score",)),
    ("first_cell_lambda", k_first_cell, "runtime", ()),
    ("maxpages_gate", k_maxpages, "ruling", ()),
    ("pgm_8bit_only", k_8bit, "ruling", ()),
    ("complex_lattice", k_complex, "rounding", CPLX_DEPS),
]
F = {k: (f, cls, dep) for k, f, cls, dep in ALL}
SEQ = ["phase_args", "cos_complex", "rot_table", "cell_helper", "frame_as_lat", "box_in_at", "argmax_score",
       "calib_helper", "phase_dict", "fit_merge", "inline_find", "dirs_table", "first_cell_lambda",
       "maxpages_gate", "pgm_8bit_only"]


def apply(names, base=C0):
    t = base
    for n in names:
        t = F[n][0](t)
    compile(t, "c_variant.py", "exec")
    return t


rec = dict(snapshot_c_py_sha256=sha(C0.encode()), primer="b.py whole", orders=ORDERS)
t0 = time.time()
BASE = ib(C0)
rec["base_ideal_B"] = round(BASE, 2)
rec["base_exact_B"] = len(cm2_enc.encode(C0.encode(), BPY, ORDERS))
log(f"c.py {len(C0)} B, ideal {BASE:.2f} B, exact {rec['base_exact_B']} B")

# standalone
rec["standalone"] = {}
for name, f, cls, dep in ALL:
    t = apply(list(dep) + [name])
    tdep = apply(list(dep)) if dep else C0
    d = ib(t) - ib(tdep)
    rec["standalone"][name] = dict(delta_ideal_B=round(d, 2), delta_chars=len(t) - len(tdep), cls=cls,
                                   on_top_of=list(dep))
    log(f"  {name:20s} {d:+8.2f} B  {len(t) - len(tdep):+5d} chars  ({cls}{', on ' + '+'.join(dep) if dep else ''})")

# cumulative
rec["cumulative"] = []
cur, prev = C0, BASE
for name in SEQ:
    cur = F[name][0](cur)
    compile(cur, "c_variant.py", "exec")
    v = ib(cur)
    rec["cumulative"].append(dict(name=name, delta_ideal_B=round(v - prev, 2), total_ideal_B=round(v, 2),
                                  chars=len(cur)))
    log(f"  cum {name:20s} {v - prev:+8.2f} B  -> {v:.2f} B, {len(cur)} chars")
    prev = v

IDENT = ["phase_args", "cell_helper", "frame_as_lat", "box_in_at", "argmax_score", "fit_merge", "inline_find"]
SETS = {
    "identical": IDENT,
    "identical+cos": IDENT[:1] + ["cos_complex"] + IDENT[1:],
    "complex": list(CPLX_DEPS) + ["complex_lattice"],
    "complex+rulings": list(CPLX_DEPS) + ["complex_lattice", "maxpages_gate", "pgm_8bit_only"],
    "every_candidate_in_sequence": SEQ,
}
rec["sets"] = {}
for k, names in SETS.items():
    t = apply(names)
    ex = len(cm2_enc.encode(t.encode(), BPY, ORDERS))
    rec["sets"][k] = dict(names=names, chars=len(t), ideal_B=round(ib(t), 2), exact_B=ex,
                          saving_exact_B=rec["base_exact_B"] - ex)
    log(f"  set {k:30s} {len(t)} chars, ideal {ib(t):.2f}, exact {ex} B, saving {rec['base_exact_B'] - ex} B")
    (OUT / f"read_scan_variant_{k.replace('+', '_')}.py").write_text(t)


# ---- behaviour checks ---------------------------------------------------------------
def module(text, name):
    ns = {"__name__": name}
    exec(compile(text, name, "exec"), ns)
    return ns


chk = rec["checks"] = {}
t = time.time()
NS = {"snapshot": module(C0, "c_snapshot")}
for k in ("identical", "identical+cos", "complex"):
    NS[k] = module(apply(SETS[k]), "c_" + k)
chk["module_exec_s"] = round(time.time() - t, 1)


def lat6(lat):
    if len(lat) == 3:
        return tuple(v for z in lat for v in (z.real, z.imag))
    return tuple(lat)


rng = random.Random(7)
same = {k: True for k in ("identical", "complex")}
for trial in range(200):
    lat = tuple(rng.uniform(-50, 50) for _ in range(6))
    pts = [(rng.randint(-40, 40), rng.randint(-40, 40), rng.uniform(-500, 500), rng.uniform(-500, 500))
           for _ in range(rng.randint(1, 30))]
    a = tuple(NS["snapshot"]["AB"](pts, lat))
    same["identical"] &= a == tuple(NS["identical"]["AB"](pts, lat))
    cl = (complex(lat[0], lat[1]), complex(lat[2], lat[3]), complex(lat[4], lat[5]))
    same["complex"] &= a == lat6(NS["complex"]["AB"]([(i, j, complex(y, x)) for i, j, y, x in pts], cl))
chk["fit_lattice_random_200_equal"] = same
d = max(max(abs(x - y) for x, y in zip(NS["snapshot"]["Af"](A * .5), ((1j ** (A / 180)).real, (1j ** (A / 180)).imag)))
        for A in range(-20, 21))
chk["cos_sin_vs_complex_max_abs_diff"] = d
log(f"checks: fit equal {same}; cos/sin max |diff| {d:.3g}")

if "--no-material" not in sys.argv:
    def place(ns):
        sc = ns["Ae"](str(MAT))
        rx = ns["Aj"]()
        found = placed = None
        t = time.time()
        for sc.y in sorted((1.4 * 1.08 ** A for A in range(29)), reverse=True,
                           key=lambda C: (sc.m(sc.H / 2, sc.W / 2, C) or [[0] * 4])[0][3]):
            starts = (sc.U(sc.H * fy, sc.W * fx, sc.y) for fy, fx in
                      ((.5, .5), (.35, .5), (.65, .5), (.5, .3), (.5, .7), (.3, .3), (.7, .7), (.3, .7), (.7, .3)))
            for n, lat in enumerate(L for L in starts if L):
                found = lat
                placed = rx.s(sc, lat)
                if placed or n:
                    break
            if placed:
                break
        wall = time.time() - t
        t = time.time()
        llrs = [sc.u(found, tile, dd, ns["u"](rx.T * 840 + tile[0] * 24 + tile[1]))
                for tile, dd in list(placed.items())[:5]]
        t_llr = time.time() - t
        t = time.time()
        ft = sc.e(found, -96, -96)
        t_ft = time.time() - t
        return dict(pitch=sc.y, lat=lat6(found), placed=placed, rot=sc.P, anchor=sc.J, t0=sc.X, page=rx.T, llrs=llrs,
                    first=ft, ap=(sc.R, sc.F), wall=wall, t_llr=t_llr, t_first=t_ft)

    chk["material"] = str(MAT.relative_to(BOOT.parent))
    res = {}
    KEYS = ("pitch", "lat", "placed", "rot", "anchor", "t0", "page", "llrs", "first", "ap")
    for tag in ("snapshot", "identical", "identical+cos", "complex"):
        r = res[tag] = place(NS[tag])
        row = dict(placed_tiles=len(r["placed"]), pitch=r["pitch"], rot=r["rot"], placement_s=round(r["wall"], 1),
                   llrs_5_tiles_s=round(r["t_llr"], 2), first_tile_s=round(r["t_first"], 2))
        if tag != "snapshot":
            a = res["snapshot"]
            row["equal"] = {k: a[k] == r[k] for k in KEYS}
            row["lat_max_abs_diff"] = max(abs(x - y) for x, y in zip(a["lat"], r["lat"]))
            row["llr_max_abs_diff"] = max(abs(x - y) for p, q in zip(a["llrs"], r["llrs"]) for x, y in zip(p, q))
        chk["material_" + tag] = row
        log(f"  {tag}: {row}")

rec["wall_s"] = round(time.time() - t0, 1)
(OUT / "read_scan.json").write_text(json.dumps(rec, indent=1, default=str))
log(f"wrote read_scan.json in {rec['wall_s']} s")
