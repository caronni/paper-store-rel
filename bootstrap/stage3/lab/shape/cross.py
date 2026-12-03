"""cross.py -- the cross-cutting reader of the shape pass (bootstrap/STAGE3-REVAMP-2026-11-03.md
section 2 item 10): spelling consistency, the fit with the primer, unique names,
string formats, single-use units, the prefix inventory.  Each candidate is a
hand-made text change of the SNAPSHOT c.py (build/stage3-revamp/shape/snapshot/),
scored in ideal bytes under the whole b.py with make_c.Scorer, checked for
behaviour with cross_lib.fingerprint (and, for sampling changes, timed with
cross_lib.bench).  Writes build/stage3-revamp/shape/cross.json.

  cd <worktree> && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/cross.py [ids...]
"""
import ast
import json
import re
import string
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cross_lib as X  # noqa: E402
from cross_lib import rep  # noqa: E402

C0 = X.C
T, N4 = "\t", "\n"


def t(n):
    return "\t" * n


# ---------------------------------------------------------------- candidates
def big_default(src):
    """'big' is the default byte order since Python 3.11 (the chain's floor);
    drop the hoist G='big' and every ',G' argument it feeds."""
    sp = X.spans(src)[(0, "G")]
    b = src.encode()
    out, last = [], 0
    for s, e in sorted(sp):
        if b[s - 1:s] == b",":
            out.append(b[last:s - 1])
            last = e
        else:
            assert b[s:e + 7] == b"G='big'\n", b[s:e + 7]
            out.append(b[last:s])
            last = e + 7
    out.append(b[last:])
    return b"".join(out).decode()


def hoist_true(src):
    s = X.subst_binding(src, (0, "c"), "1")
    return rep(s, "1=True\n", "")


def hoist_zero(src):
    s = X.subst_binding(src, (0, "I"), "0")
    return rep(s, "0=.0\n", "")


def lfsr_mul(src):
    s = rep(src, "def f(A):return(A<<1^(283 if A&128 else 0))&255", "def f(A):return(A<<1^283*(A>>7))&255")
    s = rep(s, "B=B<<1^(137 if B&64 else 0)", "B=B<<1^137*(B>>6)")
    return rep(s, "j.append(B<<1&16777215^(27 if B&8388608 else 0))", "j.append(B<<1&16777215^27*(B>>23))")


def pow2_masks(src):
    return rep(src, "4294967295", "2**32-1", 5)


def pow2_masks_all(src):
    s = rep(src, "4294967295", "2**32-1", 5)
    return rep(s, "16777215", "2**24-1")


TE3 = ("X=[(A>>8|A<<24)&4294967295 for A in J]\nY=[(A>>16|A<<16)&4294967295 for A in J]\n"
       "Z=[(A>>24|A<<8)&4294967295 for A in J]\n")


def te_loop(src):
    return rep(src, TE3, "X,Y,Z=[[(A>>r|A<<32-r)&4294967295 for A in J]for r in(8,16,24)]\n")


def te_ror(src):
    """sha256's ror lifted to module level and used for TE1..TE3 too."""
    s = rep(src, TE3, "X,Y,Z=[[H(A,r)for A in J]for r in(8,16,24)]\n")
    s = rep(s, "\tK=g;L=4294967295\n\tdef H(A,r):return(A>>r|A<<32-r)&L\n", "\tK=g;L=4294967295\n")
    return rep(s, "def s(g):\n", "def H(A,r):return(A>>r|A<<32-r)&4294967295\ndef s(g):\n")


def bit_count(src):
    s = rep(src, "bin(M&AD(J)).count('1')&1", "(M&AD(J)).bit_count()&1")
    return rep(s, "bin(M&B).count('1')%2", "(M&B).bit_count()&1")


def bits01(src):
    return rep(src, "K=''.join('1'if L[A]<0 else'0'for A in range(Q[0]))", "K=''.join('01'[L[A]<0]for A in range(Q[0]))")


def at_reuse(src):
    """site_reads and tile_llrs sample through Scan.at with the tile's frame as the lattice."""
    s = rep(src, "def g(N,lat,tile,dd):A,D,F,G,T,U=N.i(lat,tile,dd);return[N.l(A+W*F+C*T,D+W*G+C*U)for(W,C)in i]",
            "def g(N,lat,tile,dd):A=N.i(lat,tile,dd);return[N.at(A,*W)for W in i]")
    return rep(s, "def u(N,lat,tile,dd,p):O,P,F,E,T,U=N.i(lat,tile,dd);V=N.l;K=[V(O+A*F+C*T,P+A*E+C*U)for A in range(64)for C in range(64)];",
               "def u(N,lat,tile,dd,p):O=N.i(lat,tile,dd);K=[N.at(O,A,C)for A in range(64)for C in range(64)];")


def point_fn(src):
    """at_reuse plus one module-level point function Am(lat,i,j) for at and track."""
    s = at_reuse(src)
    s = rep(s, "def at(M,lat,U,W):A,C,D,E,F,G=lat;return M.l(A+U*D+W*F,C+U*E+W*G)",
            "def at(M,lat,U,W):return M.l(*Am(lat,U,W))")
    s = rep(s, "(Y,T,U,Y),(H,I,B,C,D,E)=L;F=[(0,0,H+T*B+U*D,I+T*C+U*E)];G=F[0][2],F[0][3],B,C,D,E;K,N=4,0",
            "(Y,T,U,Y),G=L;F=[(0,0,*Am(G,T,U))];G=F[0][2:]+G[2:];K,N=4,0")
    s = rep(s, "J=t.n(G,O,P,8,1)\n" + t(6) + "if J and J[3]>1.2 and abs(J[1])<.35 and abs(J[2])<.35:H,I,B,C,D,E=G;W,Z=O+J[1],P+J[2];F.append((O,P,H+W*B+Z*D,I+W*C+Z*E));break",
            "J=t.n(G,O,P,8,1)\n" + t(6) + "if J and J[3]>1.2 and abs(J[1])<.35 and abs(J[2])<.35:F.append((O,P,*Am(G,O+J[1],P+J[2])));break")
    return rep(s, "class Ae:\n", "def Am(lat,U,W):A,C,D,E,F,G=lat;return A+U*D+W*F,C+U*E+W*G\nclass Ae:\n")


ROT = "A9=[((1,0),(0,1)),((0,1),(-1,0)),((-1,0),(0,-1)),((0,-1),(1,0))]\nAA=[(0,0),(0,63),(63,63),(63,0)]\n"


def rot_merge(src):
    s = rep(src, ROT, "A9=[((1,0),(0,1),(0,0)),((0,1),(-1,0),(0,63)),((-1,0),(0,-1),(63,63)),((0,-1),(1,0),(63,0))]\n")
    s = rep(s, "(W,H),(U,Z)=A9[y];R,g=AA[y]", "(W,H),(U,Z),(R,g)=A9[y]")
    return rep(s, "(G,H),(U,Z)=A9[A.P];Q,R=AA[A.P]", "(G,H),(U,Z),(Q,R)=A9[A.P]")


def rot_gen(src):
    s = rep(src, ROT, "A9=[((B,C),(-C,B),(63*(B+C<0),63*(B<C)))for(B,C)in((1,0),(0,1),(-1,0),(0,-1))]\n")
    s = rep(s, "(W,H),(U,Z)=A9[y];R,g=AA[y]", "(W,H),(U,Z),(R,g)=A9[y]")
    return rep(s, "(G,H),(U,Z)=A9[A.P];Q,R=AA[A.P]", "(G,H),(U,Z),(Q,R)=A9[A.P]")


def main_strip(src):
    s = rep(src, "r=input('scan (PGM file; empty line ends): ').split()", "r=input('scan (PGM file; empty line ends): ').strip()")
    s = rep(s, "print(L.v(r[0]))", "print(L.v(r))")
    return rep(s, "print('%s: %s'%(r[0],t))", "print('%s: %s'%(r,t))")


def main_except_all(src):
    return rep(src, "except(OSError,ValueError,IndexError)as t:", "except Exception as t:")


ENTER = "\tdef h(A,t,r,p):\n\t\tB=t\n\t\tif Ag(A.S.M,B)!=r:A.t+=1\n\t\telse:A.S.add(B,p)\n"


def inline_enter(src):
    s = rep(src, ENTER, "")
    return rep(s, "for X in Q:B.h(*X)", "for(D,r,X)in Q:\n" + t(5) + "if Ag(E.M,D)!=r:B.t+=1\n" + t(5) + "else:E.add(D,X)")


def inline_enter_metabit(src):
    s = inline_enter(src)
    s = rep(s, "def Ag(M,J):return bin(M&AD(J)).count('1')&1\n", "")
    return rep(s, "if Ag(E.M,D)!=r:", "if bin(E.M&AD(D)).count('1')&1!=r:")


REFUSAL_TXT = ("%s REFUSED (%s): it has the size of the volume but not its content, so it or one of the scans %s "
               "is from another volume of that size; its tiles are not used")


def inline_refusal(src):
    s = rep(src, "\tdef c(A,t,r):return'" + REFUSAL_TXT + "'%(t,r,', '.join(A.S.G))\n", "")
    return rep(s, "M='; '+B.c(F,U)", "M='; " + REFUSAL_TXT + "'%(F,U,', '.join(E.G))")


def inline_rollback(src):
    s = rep(src, "\tdef a(A):A.B,A.C,A.I=A.N;A.G.pop()\n", "")
    return rep(s, "except k as U:E.a();", "except k as U:E.B,E.C,E.I=E.N;E.G.pop();")


def inline_coeffs(src):
    s = rep(src, "\tdef A(B,r):A=(B.K+127)//128;E=int.from_bytes(b''.join(g(h,7,0,0,r,t)for t in range(A)),G);"
            "return int(bin(E|1<<128*A)[3:][::-1],2)&(1<<B.K)-1\n", "")
    return rep(s, "M=1<<K if K<B.K else B.A(K);N=L",
               "W=(B.K+127)//128;M=1<<K if K<B.K else int(bin(int.from_bytes(b''.join(g(h,7,0,0,K,t)for t in range(W)),G)"
               "|1<<128*W)[3:][::-1],2)&(1<<B.K)-1;N=L")


STARTS = "((.5,.5),(.35,.5),(.65,.5),(.5,.3),(.5,.7),(.3,.3),(.7,.7),(.3,.7),(.7,.3))"


def inline_find_lattice(src):
    s = rep(src, "\tdef f(A):\n\t\tfor(F,C)in" + STARTS + ":\n\t\t\tB=A.U(A.H*F,A.W*C,A.y)\n\t\t\tif B:yield B\n", "")
    return rep(s, "for(r,I)in enumerate(G.f()):",
               "for(r,I)in enumerate(filter(None,(G.U(G.H*F,G.W*C,G.y)for(F,C)in" + STARTS + "))):")


def gcd_factors(src):
    s = rep(src, "def AU(C,n):\n\twhile n:C,n=n,C%n\n\treturn C\n", "")
    return rep(s, "(C or AU(B%R,R)==1)", "(C or all(B%A for A in(2,3,37)))")


def guard_drop(src):
    return rep(src, "if __name__=='__main__':Ak()", "Ak()")


def class_attrs(src):
    return rep(src, "class Aj:\n\tdef __init__(A):A.S=C;A.z=[];A.t=0\n", "class Aj:\n\tS=C;z=[];t=0\n")


def mean_fn(src):
    s = rep(src, "N=D(B)/A(B);G[E][F]=D((A-N)**2 for A in B)/A(B)", "N=Al(B);G[E][F]=Al([(A-N)**2 for A in B])")
    s = rep(s, "V=(D(B)/A(B)+D(S)/A(S))/2", "V=(Al(B)+Al(S))/2")
    s = rep(s, "L,M=D(G)/A(G),D(J)/A(J)", "L,M=Al(G),Al(J)")
    s = rep(s, "V=(D(A[0]for A in S)/A(S),D(A[1]for A in S)/A(S))if S else(0,0)",
            "V=(Al([A[0]for A in S]),Al([A[1]for A in S]))if S else(0,0)")
    return rep(s, "class Ae:\n", "def Al(B):return D(B)/A(B)\nclass Ae:\n")


ELIM_AH = ("\tfor(L,I)in j.items():\n\t\tM=AD(L)\n\t\twhile M:\n\t\t\tJ=(M&-M).bit_length()-1\n"
           "\t\t\tif J not in C:C[J]=M,I;break\n\t\t\tM^=C[J][0];I^=C[J][1]\n"
           "\t\tif not M and I:raise ValueError('metadata bits contradict each other')\n")
ELIM_ADD = ("\t\tM=1<<K if K<B.K else B.A(K);N=L\n\t\twhile M:\n\t\t\tJ=(M&-M).bit_length()-1;E=B.C.get(J)\n"
            "\t\t\tif E is C:\n\t\t\t\tB.C[J]=M,N\n\t\t\t\tif A(B.C)==B.K:B.k()\n\t\t\t\treturn\n\t\t\tM^=E[0];N^=E[1]\n"
            "\t\tif N:raise k('tile %d contradicts the tiles read before'%K)\n")


def elim_fn(src):
    s = rep(src, ELIM_AH, "\tfor(L,I)in j.items():\n\t\tif Al(C,AD(L),I):raise ValueError('metadata bits contradict each other')\n")
    s = rep(s, ELIM_ADD, "\t\tif Al(B.C,1<<K if K<B.K else B.A(K),L):raise k('tile %d contradicts the tiles read before'%K)\n"
                         "\t\tif A(B.C)==B.K:B.k()\n")
    return rep(s, "def Ah(j):\n", "def Al(B,M,N):\n\twhile M:\n\t\tJ=(M&-M).bit_length()-1\n\t\tif J not in B:B[J]=M,N;return\n"
                                  "\t\tM^=B[J][0];N^=B[J][1]\n\treturn N\ndef Ah(j):\n")


def words_join(src):
    s = rep(src, "return b''.join(A.to_bytes(4,G)for A in O)", "return Al(O)", 2)
    return rep(s, "def s(g):\n", "def Al(O):return b''.join(A.to_bytes(4,G)for A in O)\ndef s(g):\n")


def for_unparen(src):
    """'for(A,B)in' -> 'for A,B in' (the primer's spelling) where the target is flat."""
    return re.sub(r"for\(([A-Za-z0-9_]+(?:,[A-Za-z0-9_]+)+)\)in", r"for \1 in", src)


def hex_literal(src):
    i = src.index("Aa=int('")
    j = src.index("',16)", i)
    return src[:i] + "Aa=0x" + src[i + 8:j] + src[j + 5:]


TERSE = [
    ("'%s REFUSED (%s): it has the size of the volume but not its content, so it or one of the scans %s is from another "
     "volume of that size; its tiles are not used'", "'%s REFUSED (%s): another volume of that size (scans %s); tiles not used'"),
    ("'%s: no tile address found (wrong FORMAT_ID, a mirror-image scan, or not this row?)'", "'%s: no tile address found'"),
    ("'K = %d: a multi-block volume (> 4.3 MB), not handled here'", "'K = %d: a multi-block volume'"),
    ("'metadata: unsupported version or reserved bits set'", "'metadata: unsupported'"),
    ("'%s: no cell lattice found (one page, whole?)'", "'%s: no cell lattice found'"),
]


def terse_messages(src):
    s = src
    for a, b in TERSE:
        s = rep(s, a, b)
    return s


def message_cost(src):
    """each message of TERSE alone"""
    return None


def cb_reader(src):
    """the prefix's cb (P5, width/height from tokens 1..2, 8-bit, no comments) for Scan.__init__."""
    i = src.index("\tdef __init__(C,c):\n\t\tt=b'")
    j = src.index("\tdef r(A,B):", i)
    s = src[:i] + "\tdef __init__(C,c):C.W,C.H,C.L=cb(c)\n" + src[j:]
    return rep(s, "L,I,B=A.L,A.F,A.E;t=A.O+F*A.Q+G*B;return D(D(L[A:A+C*B:I*B])for A in range(t,t+C*A.Q,I*A.Q))",
               "L,I,Q=A.L,A.F,A.W;t=F*Q+G;return D(D(L[A:A+C:I])for A in range(t,t+C*Q,I*Q))")


def main_module(src):
    """main() as module-level code under the guard (no def, no call); fresh names for its locals."""
    i = src.index("def Ak():\n")
    new = ("if __name__=='__main__':\n"
           "\tL=Aj()\n"
           "\twhile c:\n"
           "\t\ttry:F=input('scan (PGM file; empty line ends): ').split()\n"
           "\t\texcept EOFError:break\n"
           "\t\tif not F:break\n"
           "\t\ttry:print(L.v(F[0]))\n"
           "\t\texcept(OSError,ValueError,IndexError)as N:print('%s: %s'%(F[0],N))\n"
           "\t\tE=L.S\n"
           "\t\tif E and E.I is not C:break\n"
           "\tE=L.S\n"
           "\tif E and E.I is not C:B=E.I;print('volume complete: %d bytes, SHA-256 %s'%(A(B),s(B).hex()));U=B[0];"
           "H=3+U+int.from_bytes(B[1+U:3+U],G);open('d.py','wb').write(d(int.from_bytes(B[3+U:H],G),b'',B[1:1+U]));"
           "open('d.ata','wb').write(B[H:]);print('d.py and d.ata written; next: python3 d.py FOLDER')\n"
           "\telif E:print('volume not complete (scans %s): %s'%(', '.join(E.G),E.D()))\n"
           "\telse:print('no volume found')")
    return src[:i] + new


def point_fn2(src):
    """at_reuse plus Am for track only; Scan.at keeps its own arithmetic (no extra call per sample)."""
    s = at_reuse(src)
    s = rep(s, "(Y,T,U,Y),(H,I,B,C,D,E)=L;F=[(0,0,H+T*B+U*D,I+T*C+U*E)];G=F[0][2],F[0][3],B,C,D,E;K,N=4,0",
            "(Y,T,U,Y),G=L;F=[(0,0,*Am(G,T,U))];G=F[0][2:]+G[2:];K,N=4,0")
    s = rep(s, "J=t.n(G,O,P,8,1)\n" + t(6) + "if J and J[3]>1.2 and abs(J[1])<.35 and abs(J[2])<.35:H,I,B,C,D,E=G;W,Z=O+J[1],P+J[2];F.append((O,P,H+W*B+Z*D,I+W*C+Z*E));break",
            "J=t.n(G,O,P,8,1)\n" + t(6) + "if J and J[3]>1.2 and abs(J[1])<.35 and abs(J[2])<.35:F.append((O,P,*Am(G,O+J[1],P+J[2])));break")
    return rep(s, "class Ae:\n", "def Am(lat,U,W):A,C,D,E,F,G=lat;return A+U*D+W*F,C+U*E+W*G\nclass Ae:\n")


def name_prefix(src):
    """read_scan returns its lines without the scan's name; main prints '%s: %s' once for both outcomes."""
    s = rep(src, "return'%s: no cell lattice found (one page, whole?)'%F", "return'no cell lattice found (one page, whole?)'")
    s = rep(s, "return'%s: no tile address found (wrong FORMAT_ID, a mirror-image scan, or not this row?)'%F",
            "return'no tile address found (wrong FORMAT_ID, a mirror-image scan, or not this row?)'")
    s = rep(s, "V='%s: page %d, turn %d, tiles placed %d/%d, decoded %d, certified %d; '%(F,R,",
            "V='page %d, turn %d, tiles placed %d/%d, decoded %d, certified %d; '%(R,")
    return rep(s, "try:print(L.v(r[0]))\n\t\texcept(OSError,ValueError,IndexError)as t:print('%s: %s'%(r[0],t))",
               "try:t=L.v(r[0])\n\t\texcept(OSError,ValueError,IndexError)as N:t=N\n\t\tprint('%s: %s'%(r[0],t))")


def nb_table(src):
    """one neighbour table: place_page's four steps are the first four of track's eight
    (track's probe order becomes place_page's; its points are summed in another order)."""
    s = rep(src, "for(M,r)in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):", "for(M,r)in AF:")
    s = rep(s, "for(W,X)in((0,1),(1,0),(0,-1),(-1,0)):", "for(W,X)in AF[:4]:")
    return rep(s, "class Ae:\n", "AF=(0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)\nclass Ae:\n")


def conflict_valueerror(src):
    """Conflict is raised and caught only inside read_scan's enter loop, where nothing else raises
    ValueError; ValueError takes its place and the class goes."""
    s = rep(src, "class k(Exception):0\n", "")
    s = rep(s, "raise k(", "raise ValueError(", 3)
    return rep(s, "except k as U:", "except ValueError as U:")


def none_eq(src):
    """'X is C' / 'X is not C' (C=None) spelled '==C' / '!=C': the same for the ints, floats,
    tuples, lists and bytes compared here."""
    b = src.encode()
    sp = sorted(X.spans(src)[(0, "C")])
    out, last, n = [], 0, 0
    for s0, e0 in sp:
        if b[s0 - 8:s0] == b" is not ":
            out += [b[last:s0 - 8], b"!=C"]
            last, n = e0, n + 1
        elif b[s0 - 4:s0] == b" is ":
            out += [b[last:s0 - 4], b"==C"]
            last, n = e0, n + 1
    out.append(b[last:])
    return b"".join(out).decode()


def small_idioms(src):
    """the primer's small spellings together: int.bit_count, '01'[..], 'for A,B in', a 0x literal."""
    return hex_literal(for_unparen(bits01(bit_count(src))))


def inline_units(src):
    """the five single-use units inlined at their one call: enter (with meta_bit), refusal,
    rollback, coefficients, find_lattice."""
    return inline_find_lattice(inline_coeffs(inline_rollback(inline_refusal(inline_enter_metabit(src)))))


CANDS = {
    "small_idioms": (small_idioms, "identical"),
    "inline_units": (inline_units, "identical"),
    "point_fn2": (point_fn2, "identical"),
    "name_prefix": (name_prefix, "identical output"),
    "nb_table": (nb_table, "float order"),
    "conflict_valueerror": (conflict_valueerror, "identical"),
    "none_eq": (none_eq, "identical"),
    "big_default": (big_default, "identical"),
    "hoist_true": (hoist_true, "identical"),
    "hoist_zero": (hoist_zero, "identical"),
    "lfsr_mul": (lfsr_mul, "identical"),
    "pow2_masks": (pow2_masks, "identical"),
    "pow2_masks_all": (pow2_masks_all, "identical"),
    "te_loop": (te_loop, "identical"),
    "te_ror": (te_ror, "identical"),
    "bit_count": (bit_count, "identical"),
    "bits01": (bits01, "identical"),
    "at_reuse": (at_reuse, "identical"),
    "point_fn": (point_fn, "identical"),
    "rot_merge": (rot_merge, "identical"),
    "rot_gen": (rot_gen, "identical"),
    "main_strip": (main_strip, "input parsing"),
    "main_except_all": (main_except_all, "error handling"),
    "inline_enter": (inline_enter, "identical"),
    "inline_enter_metabit": (inline_enter_metabit, "identical"),
    "inline_refusal": (inline_refusal, "identical"),
    "inline_rollback": (inline_rollback, "identical"),
    "inline_coeffs": (inline_coeffs, "identical"),
    "inline_find_lattice": (inline_find_lattice, "identical"),
    "gcd_factors": (gcd_factors, "identical"),
    "guard_drop": (guard_drop, "test contract"),
    "class_attrs": (class_attrs, "shared class list"),
    "mean_fn": (mean_fn, "identical"),
    "elim_fn": (elim_fn, "identical in use"),
    "words_join": (words_join, "identical"),
    "for_unparen": (for_unparen, "identical"),
    "hex_literal": (hex_literal, "identical"),
    "terse_messages": (terse_messages, "messages"),
    "cb_reader": (cb_reader, "quality"),
    "main_module": (main_module, "test contract"),
}
BENCH = {"at_reuse", "point_fn", "point_fn2", "mean_fn", "cb_reader", "nb_table"}


def main():
    ids = sys.argv[1:] or list(CANDS)
    base = X.ib(C0)
    fp0, _ = X.fingerprint(C0)
    fp0nc, _ = X.fingerprint(C0, pgm=X.SYN_NC)
    out_p = X.OUT / "cross.json"
    res = json.loads(out_p.read_text()) if out_p.exists() else {}
    res["_base"] = dict(ideal_B=round(base, 2), bytes=len(C0))
    b0 = None
    for cid in ids:
        fn, beh = CANDS[cid]
        t0 = time.time()
        try:
            txt = fn(C0)
            ast.parse(txt)
        except Exception as e:  # noqa: BLE001
            res[cid] = dict(error=repr(e))
            print(cid, "ERROR", e, flush=True)
            continue
        ib = X.ib(txt)
        pgm = X.SYN_NC if cid == "cb_reader" else X.SYN
        fp, _ = X.fingerprint(txt, pgm=pgm)
        d = X.diff(fp0nc if cid == "cb_reader" else fp0, fp)
        r = dict(ideal_B=round(ib, 2), saving_B=round(base - ib, 2), chars=len(txt), dchars=len(txt) - len(C0),
                 fingerprint_diff=d, behaviour=beh)
        if cid in BENCH:
            if b0 is None:
                b0 = X.bench(C0, pgm=X.SYN_NC)
                res["_base"]["bench_s"] = round(b0, 4)
            r["bench_s"] = round(X.bench(txt, pgm=X.SYN_NC), 4)
            r["bench_ratio"] = round(r["bench_s"] / b0, 3)
        r["wall_s"] = round(time.time() - t0, 1)
        res[cid] = r
        (X.OUT / "cross_texts").mkdir(exist_ok=True)
        (X.OUT / "cross_texts" / (cid + ".py")).write_text(txt)
        print("%-22s %+8.2f B  dchars %+5d  diff %s %s" % (cid, base - ib, len(txt) - len(C0), sorted(d),
                                                          r.get("bench_ratio", "")), flush=True)
    out_p.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
