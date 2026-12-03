"""read_volume.py -- the shape pass's reader for c.py's sections 8 to 10 (the
volume, the reader scan by scan, the main loop) and every message string
(bootstrap/STAGE3-REVAMP-2026-11-03.md, section 2 item 10).  Read-only on the
tree: it reads the SNAPSHOT under build/stage3-revamp/shape/snapshot/ and writes
build/stage3-revamp/shape/read_volume.{json,log}.

Each candidate is a list of exact text replacements on the snapshot c.py (the
minified form b.py writes), each with its expected count.  Per candidate:
  delta     = ideal bytes(variant) - ideal bytes(c.py), make_c.Scorer under the
              whole b.py (the chain's primer, orders (0,1,2,3,4,6));
  static    = it parses, and every global name it reads is bound at module
              level, by b.py[:s2] or a builtin;
  functional checks (one process, sequential), each against the snapshot c.py
              loaded the way b.py writes it (b.py[:s2] in front):
    meta    solve_metadata, k_of, lfsr on random metadata words (valid, with a
            flipped bit, too few tiles, version bit, K > 16384);
    volume  Volume on synthetic envelopes (payload 3,000 and 50,000 bytes, source
            and repair tiles shuffled, duplicates; a differing duplicate; a wrong
            source tile at rank K);
    main    unit_c's stand-in drive: the synthetic payload and the stage-4
            payload closed through main(), d.py and d.ata byte-exact;
    scan    (--scan) the combined variants on the e2e material
            free_p1_1200_quarter then free_p1_600 in one Receiver: placed,
            decoded, certified per scan and the volume's SHA-256.
The exact bytes (cm2_enc.encode) for the combined variants.

  cd bootstrap/.. && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/read_volume.py [--scan]
"""
import ast
import builtins
import contextlib
import hashlib
import importlib.util
import io
import json
import random
import symtable
import sys
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = HERE.parents[2]
OUT = BOOT / "build" / "stage3-revamp" / "shape"
SNAP = OUT / "snapshot"
sys.path.insert(0, str(BOOT / "stage3" / "lab"))
sys.path.insert(0, str(BOOT / "r3"))
sys.path.insert(0, str(BOOT / "typed"))
sys.path.insert(0, str(BOOT / "stage3"))
LOG = open(OUT / "read_volume.log", "w")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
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

C = (SNAP / "c.py").read_text()
BJ = json.loads((SNAP / "build.json").read_text())
BPY = (SNAP / "b.py").read_bytes()
S2 = BJ["s2"]
ORDERS = tuple(BJ["orders"])
SC = MC.Scorer(BPY)


def ib(text):
    return SC(text.encode() if isinstance(text, str) else text) / 8


BASE = ib(C)
log(f"c.py {len(C)} B, ideal {BASE:.1f} B")

# ---- the candidates ---------------------------------------------------------
# (old, new, count); count None = every occurrence, at least one
R = {}

# ---- messages ----
R["msg_refusal_short"] = [(
    "'%s REFUSED (%s): it has the size of the volume but not its content, so it or one of the scans %s is from another volume of that size; its tiles are not used'",
    "'%s REFUSED (%s): another volume of this size? (scans %s)'", 1)]
R["msg_no_address_short"] = [(
    "'%s: no tile address found (wrong FORMAT_ID, a mirror-image scan, or not this row?)'",
    "'%s: no tile address found'", 1)]
R["msg_no_lattice_short"] = [("'%s: no cell lattice found (one page, whole?)'", "'%s: no cell lattice found'", 1)]
R["msg_nothing_placed_merged"] = [  # one message for both failures; `found` goes
    ("F=p;G=Ae(F);N=H=C", "F=p;G=Ae(F);H=C", 1),
    ("N=I;H=B.s(G,I)", "H=B.s(G,I)", 1),
    ("\t\tif N is C:return'%s: no cell lattice found (one page, whole?)'%F\n", "", 1),
    ("'%s: no tile address found (wrong FORMAT_ID, a mirror-image scan, or not this row?)'",
     "'%s: no tile placed'", 1)]
R["msg_meta_merged"] = [  # the three metadata ValueErrors: one condition, one text
    ("raise ValueError('metadata bits contradict each other')", "raise ValueError('bad metadata')", 1),
    ("\tif B&1 or B>>19 or not K:raise ValueError('metadata: unsupported version or reserved bits set')\n"
     "\tif K>16384:raise ValueError('K = %d: a multi-block volume (> 4.3 MB), not handled here'%K)\n",
     "\tif B&1 or B>>19 or not K or K>16384:raise ValueError('bad metadata')\n", 1)]
R["msg_multiblock_merged"] = [  # only the K check joins the version check, its text kept general
    ("\tif B&1 or B>>19 or not K:raise ValueError('metadata: unsupported version or reserved bits set')\n"
     "\tif K>16384:raise ValueError('K = %d: a multi-block volume (> 4.3 MB), not handled here'%K)\n",
     "\tif B&1 or B>>19 or not K or K>16384:raise ValueError('metadata: unsupported version, size or reserved bits')\n", 1)]
R["msg_progress_short"] = [(
    "'%s: page %d, turn %d, tiles placed %d/%d, decoded %d, certified %d; '%(F,R,90*G.P,A(H),P,J,K)",
    "'%s: page %d, turn %d, %d placed, %d decoded, %d certified; '%(F,R,90*G.P,A(H),J,K)", 1)]
R["msg_too_few"] = [("'too few to tell the volume, kept'", "'more'", 1)]
R["msg_state_short"] = [("'symbols held %d / needed %d; %s'", "'%d / %d symbols, %s'", 1)]
R["msg_sha_short"] = [("'the volume solves, but its SHA-256 is wrong'", "'SHA-256 wrong'", 1)]
R["msg_conflict_merged"] = [("'tile %d differs from the one read before'", "'tile %d contradicts the tiles read before'", 1)]
R["msg_prompt_short"] = [("'scan (PGM file; empty line ends): '", "'scan: '", 1)]
R["msg_next_short"] = [("'d.py and d.ata written; next: python3 d.py FOLDER'", "'next: python3 d.py FOLDER'", 1)]
R["msg_not_complete_short"] = [("'volume not complete (scans %s): %s'%(', '.join(L.S.G),L.S.D())", "L.S.D()", 1)]
R["msg_end_lines_dropped"] = [
    ("\tif L.S:print('volume not complete (scans %s): %s'%(', '.join(L.S.G),L.S.D()))\n\telse:print('no volume found')\n", "", 1)]
R["msg_p5_short"] = [("'not a binary PGM (P5)'", "'not P5'", 1)]
R["msg_all"] = (R["msg_refusal_short"] + R["msg_nothing_placed_merged"] + R["msg_meta_merged"]
                + R["msg_progress_short"] + R["msg_too_few"] + R["msg_state_short"] + R["msg_sha_short"]
                + R["msg_conflict_merged"] + R["msg_prompt_short"] + R["msg_next_short"]
                + R["msg_not_complete_short"] + R["msg_p5_short"])

# ---- structure ----
# default byte order ('big' since Python 3.11, the chain's floor, ruling 53): sections 8-10 only
BIG_810 = [
    ("int.from_bytes(b''.join(g(h,7,0,0,r,t)for t in range(A)),G)", "int.from_bytes(b''.join(g(h,7,0,0,r,t)for t in range(A)))", 1),
    ("C=(J<<L).to_bytes((B*V+L)//8,G);K=int.from_bytes(C[32:36],G)", "C=(J<<L).to_bytes((B*V+L)//8);K=int.from_bytes(C[32:36])", 1),
    ("H=3+R+int.from_bytes(B[1+R:3+R],G)", "H=3+R+int.from_bytes(B[1+R:3+R])", 1),
    ("d(int.from_bytes(B[3+R:H],G),b''", "d(int.from_bytes(B[3+R:H]),b''", 1)]
R["big_default_810"] = BIG_810
# the whole file: built below by ast (every to_bytes/from_bytes whose byteorder is the global G) + the hoist


def big_whole(src):
    t = ast.parse(src)
    lines = src.split("\n")
    edits = []
    funcs = [n for n in ast.walk(t) if isinstance(n, (ast.FunctionDef, ast.Lambda))]

    def binds_g(fn):
        return any(isinstance(x, ast.Name) and x.id == "G" and isinstance(x.ctx, ast.Store) for x in ast.walk(fn)) or \
            any(a.arg == "G" for a in fn.args.args)

    for n in ast.walk(t):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("to_bytes", "from_bytes") \
                and n.args and isinstance(n.args[-1], ast.Name) and n.args[-1].id == "G":
            enc = [f for f in funcs if f.lineno <= n.lineno and f.end_lineno >= n.end_lineno]
            if any(binds_g(f) for f in enc):
                continue
            a = n.args[-1]
            assert a.lineno == a.end_lineno
            edits.append((a.lineno, a.col_offset, a.end_col_offset))
    for ln, c0, c1 in sorted(edits, reverse=True):
        s = lines[ln - 1]
        assert s[c0 - 1] == ",", s[c0 - 5:c1 + 2]
        lines[ln - 1] = s[:c0 - 1] + s[c1:]
    out = "\n".join(lines)
    t2 = ast.parse(out)
    glob_g = [x for x in ast.walk(t2) if isinstance(x, ast.Name) and x.id == "G"]
    return out, len(edits)


# the truthiness spellings: payload (never empty), vol, rows' tuples, placements
TRUTH = [
    ("\t\tif B.I is not C:return\n", "\t\tif B.I:return\n", 1),
    ("'done'if E.I is not C else'more'", "'done'if E.I else'more'", 1),
    ("\t\tif N is C:return'%s: no cell", "\t\tif not N:return'%s: no cell", 1),
    ("\t\tif H is C:return'%s: no tile", "\t\tif not H:return'%s: no tile", 1),
    ("\t\tif E is not C:E.V(F)\n", "\t\tif E:E.V(F)\n", 1),
    ("\t\t\tif E is not C:\n\t\t\t\tif E.I is not C:break\n", "\t\t\tif E:\n\t\t\t\tif E.I:break\n", 1),
    ("\t\t\tif E is C:\n\t\t\t\tB.z+=Q", "\t\t\tif not E:\n\t\t\t\tB.z+=Q", 1),
    ("\t\tif E is C:return V+", "\t\tif not E:return V+", 1),
    ("\t\tif E is not C:H[B]=E\n\t\treturn E is not C\n", "\t\tif E:H[B]=E\n\t\treturn E\n", 1),
    ("if E and E.I is not C:", "if E and E.I:", 1),
]
R["truthiness_810"] = TRUTH + [("\t\t\tif E is C:\n\t\t\t\tB.C[J]=M,N", "\t\t\tif not E:\n\t\t\t\tB.C[J]=M,N", 1)]

LFSR_SHIFT = [("B<<1&16777215^(27 if B&8388608 else 0)", "B<<1^(B>>23)*16777243", 1)]
R["lfsr_shift"] = LFSR_SHIFT
R["lfsr_nomemo"] = [("j=[1]\ndef AD(J):\n\twhile A(j)<=J:B=j[-1];j.append(B<<1&16777215^(27 if B&8388608 else 0))\n\treturn j[J]\n",
                     "def AD(J):\n\tB=1\n\tfor M in range(J):B=B<<1^(B>>23)*16777243\n\treturn B\n", 1)]
KOF_BIN = [("def AE(B):return D((B>>1+A&1)<<17-A for A in range(18))", "def AE(B):return int(bin(B&524286|524288)[3:][::-1],2)", 1)]
R["kof_bin"] = KOF_BIN
R["rev_helper"] = [
    ("def AE(B):return D((B>>1+A&1)<<17-A for A in range(18))",
     "def Ax(B,n):return int(bin(B|1<<n)[3:][::-1],2)\ndef AE(B):return Ax(B&524286,19)", 1),
    ("return int(bin(E|1<<128*A)[3:][::-1],2)&(1<<B.K)-1", "return Ax(E,128*A)&(1<<B.K)-1", 1)]

GF2_HELPERS = ("def Ay(B,M,N):\n\twhile M:\n\t\tJ=(M&-M).bit_length()-1;E=B.get(J)\n\t\tif E is C:B[J]=M,N;return 0\n"
               "\t\tM^=E[0];N^=E[1]\n\treturn N\n"
               "def Az(E,B):\n\tH=[0]*B\n\tfor U in sorted(E,reverse=c):\n\t\tO,M=E[U];I=O>>U+1\n"
               "\t\twhile I:N=I&-I;M^=H[U+N.bit_length()];I^=N\n\t\tH[U]=M\n\treturn H\n")
GF2 = [
    ("def Ah(j):\n\tC={}\n\tfor(L,I)in j.items():\n\t\tM=AD(L)\n\t\twhile M:\n\t\t\tJ=(M&-M).bit_length()-1\n"
     "\t\t\tif J not in C:C[J]=M,I;break\n\t\t\tM^=C[J][0];I^=C[J][1]\n"
     "\t\tif not M and I:raise ValueError('metadata bits contradict each other')\n",
     GF2_HELPERS + "def Ah(j):\n\tC={}\n\tfor(L,I)in j.items():\n"
     "\t\tif Ay(C,AD(L),I):raise ValueError('metadata bits contradict each other')\n", 1),
    ("\tB=0\n\tfor J in sorted(C,reverse=c):M,I=C[J];B|=(I^bin(M&B).count('1')%2)<<J\n",
     "\tB=D(A<<J for(J,A)in enumerate(Az(C,24)))\n", 1),
    ("\t\tM=1<<K if K<B.K else B.A(K);N=L\n\t\twhile M:\n\t\t\tJ=(M&-M).bit_length()-1;E=B.C.get(J)\n"
     "\t\t\tif E is C:\n\t\t\t\tB.C[J]=M,N\n\t\t\t\tif A(B.C)==B.K:B.k()\n\t\t\t\treturn\n\t\t\tM^=E[0];N^=E[1]\n"
     "\t\tif N:raise k('tile %d contradicts the tiles read before'%K)\n",
     "\t\tif Ay(B.C,1<<K if K<B.K else B.A(K),L):raise k('tile %d contradicts the tiles read before'%K)\n"
     "\t\tif A(B.C)==B.K:B.k()\n", 1),
    ("\t\tB,V=E.K,r;H=[0]*B\n\t\tfor U in sorted(E.C,reverse=c):\n\t\t\tO,M=E.C[U];I=O>>U+1\n"
     "\t\t\twhile I:N=I&-I;M^=H[U+N.bit_length()];I^=N\n\t\t\tH[U]=M\n",
     "\t\tB,V=E.K,r;H=Az(E.C,B)\n", 1)]
R["gf2_shared"] = GF2
GATES = [("\t\tL=-B*V%8;C=(J<<L).to_bytes((B*V+L)//8,G);K=int.from_bytes(C[32:36],G);Y=8*(36+K)\n"
          "\t\tif 36+K>A(C)or-(-Y//V)!=B or J&(1<<B*V-Y)-1 or s(C[36:36+K])!=C[:32]:",
          "\t\tL=-B*V%8;C=(J<<L).to_bytes((B*V+L)//8,G);K=int.from_bytes(C[32:36],G)\n"
          "\t\tif s(C[36:36+K])!=C[:32]:", 1)]
R["close_sha_only"] = GATES
DROPPED = [
    ("def __init__(A):A.S=C;A.z=[];A.t=0", "def __init__(A):A.S=C;A.z=[]", 1),
    ("\t\tB=t\n\t\tif Ag(A.S.M,B)!=r:A.t+=1\n\t\telse:A.S.add(B,p)\n", "\t\tif Ag(A.S.M,t)==r:A.S.add(t,p)\n", 1),
    ("return V+E.D()+(', %d tiles of another volume dropped'%B.t if B.t else'')+M", "return V+E.D()+M", 1)]
R["dropped_count_gone"] = DROPPED
ENTER_INLINE = [
    ("\tdef h(A,t,r,p):\n\t\tB=t\n\t\tif Ag(A.S.M,B)!=r:A.t+=1\n\t\telse:A.S.add(B,p)\n", "", 1),
    ("\t\t\t\tfor X in Q:B.h(*X)\n", "\t\t\t\tfor(D,X,S)in Q:\n\t\t\t\t\tif Ag(E.M,D)!=X:B.t+=1\n\t\t\t\t\telse:E.add(D,S)\n", 1)]
R["enter_inline"] = ENTER_INLINE
R["enter_inline_dropped_gone"] = [
    ("def __init__(A):A.S=C;A.z=[];A.t=0", "def __init__(A):A.S=C;A.z=[]", 1),
    ("\tdef h(A,t,r,p):\n\t\tB=t\n\t\tif Ag(A.S.M,B)!=r:A.t+=1\n\t\telse:A.S.add(B,p)\n", "", 1),
    ("\t\t\t\tfor X in Q:B.h(*X)\n", "\t\t\t\tfor(D,X,S)in Q:\n\t\t\t\t\tif Ag(E.M,D)==X:E.add(D,S)\n", 1),
    ("return V+E.D()+(', %d tiles of another volume dropped'%B.t if B.t else'')+M", "return V+E.D()+M", 1)]
REFUSAL_INLINE = [
    ("\tdef c(A,t,r):return'%s REFUSED (%s): it has the size of the volume but not its content, so it or one of the scans %s is from another volume of that size; its tiles are not used'%(t,r,', '.join(A.S.G))\n", "", 1),
    ("M='; '+B.c(F,U)", "M='; %s REFUSED (%s): it has the size of the volume but not its content, so it or one of the scans %s is from another volume of that size; its tiles are not used'%(F,U,', '.join(E.G))", 1)]
R["refusal_inline"] = REFUSAL_INLINE
R["refusal_inline_short"] = [REFUSAL_INLINE[0], ("M='; '+B.c(F,U)", "M='; refused: %s'%U", 1)]
CONFLICT_GONE = [
    ("class k(Exception):0\n", "", 1),
    ("raise k(", "raise ValueError(", 3),
    ("A.G=[];A.I=C", "A.I=C", 1),
    ("\tdef V(A,B):A.N=dict(A.B),dict(A.C),A.I;A.G.append(B)\n\tdef a(A):A.B,A.C,A.I=A.N;A.G.pop()\n", "", 1),
    ("\tdef c(A,t,r):return'%s REFUSED (%s): it has the size of the volume but not its content, so it or one of the scans %s is from another volume of that size; its tiles are not used'%(t,r,', '.join(A.S.G))\n", "", 1),
    ("R,E,M=B.T,B.S,''\n\t\tif E is not C:E.V(F)\n", "R,E=B.T,B.S\n", 1),
    ("E=B.S=Ai(g);E.V(F);Q,B.z=B.z,[]", "E=B.S=Ai(g);Q,B.z=B.z,[]", 1),
    ("\t\t\ttry:\n\t\t\t\tfor X in Q:B.h(*X)\n\t\t\texcept k as U:E.a();M='; '+B.c(F,U);break\n", "\t\t\tfor X in Q:B.h(*X)\n", 1),
    ("if B.t else'')+M", "if B.t else'')", 1),
    ("'volume not complete (scans %s): %s'%(', '.join(L.S.G),L.S.D())", "'volume not complete: %s'%L.S.D()", 1)]
R["conflict_machinery_gone"] = CONFLICT_GONE
MAXP = [("AK=(1<<18)//P\n", "", 1), ("\t\t\t\t\tif J//P>=AK:continue\n", "", 1)]
R["max_pages_gone"] = MAXP
BIT16 = [("C.W,C.H,B=E;C.E=2 if B>255 else 1;C.L,C.O,C.Q=D,F+1,C.W*C.E", "C.W,C.H,B=E;C.L,C.O=D,F+1", 1),
         ("L,I,B=A.L,A.F,A.E;t=A.O+F*A.Q+G*B;return D(D(L[A:A+C*B:I*B])for A in range(t,t+C*A.Q,I*A.Q))",
          "L,I=A.L,A.F;t=A.O+F*A.W+G;return D(D(L[A:A+C:I])for A in range(t,t+C*A.W,I*A.W))", 1)]
R["pgm16_gone"] = BIT16
R["pgm16_gone_refused"] = [("C.W,C.H,B=E;C.E=2 if B>255 else 1;C.L,C.O,C.Q=D,F+1,C.W*C.E",
                            "C.W,C.H,B=E;C.L,C.O=D,F+1\n\t\tif B>255:raise ValueError('not 8-bit')", 1), BIT16[1]]
SEEDS = [("for(L,I)in((-96,-96),(-300,-96),(108,-96),(-96,-300),(-96,108),(-500,-96),(308,-96),(-96,-500),(-96,308)):",
          "for(L,I)in[(-96,-96)]+[(-96+W*s,-96+X*s)for s in(204,404)for(W,X)in((-1,0),(1,0),(0,-1),(0,1))]:", 1)]
R["seeds_generated"] = SEEDS
D0 = [("V=(D(A[0]for A in S)/A(S),D(A[1]for A in S)/A(S))if S else(0,0)", "V=[D(F)/A(S)for F in zip(*S)]if S else(0,0)", 1)]
R["d0_zip"] = D0
LINS = [("B=[I]*q\n\t\t\tfor A in range(R):E=AX[(U*A+V)%R];D=S[E];B[A if A<Q[0]else A+Q[1]-Q[0]]=-D if H[E]else D\n",
         "B=[-S[E]if H[E]else S[E]for E in(AX[(U*A+V)%R]for A in range(R))];B[Q[0]:Q[0]]=[I]*(Q[1]-Q[0])\n", 1)]
R["decode_insert"] = LINS
R["except_exception"] = [("except(OSError,ValueError,IndexError)as t", "except Exception as t", 1)]
WRITE_LOOP = [(":B=E.I;print('volume complete: %d bytes, SHA-256 %s'%(A(B),s(B).hex()));R=B[0];H=3+R+int.from_bytes(B[1+R:3+R],G);open('d.py','wb').write(d(int.from_bytes(B[3+R:H],G),b'',B[1:1+R]));open('d.ata','wb').write(B[H:]);print(",
               ":\n\t\t\tB=E.I;print('volume complete: %d bytes, SHA-256 %s'%(A(B),s(B).hex()));R=B[0];H=3+R+int.from_bytes(B[1+R:3+R],G)\n\t\t\tfor(t,X)in('py',d(int.from_bytes(B[3+R:H],G),b'',B[1:1+R])),('ata',B[H:]):open('d.'+t,'wb').write(X)\n\t\t\tprint(", 1)]
R["write_loop"] = WRITE_LOOP
PARSE = [("R=B[0];H=3+R+int.from_bytes(B[1+R:3+R],G);open('d.py','wb').write(d(int.from_bytes(B[3+R:H],G),b'',B[1:1+R]))",
          "R=B[0]+1;H=R+2+int.from_bytes(B[R:R+2],G);open('d.py','wb').write(d(int.from_bytes(B[R+2:H],G),b'',B[1:R]))", 1)]
R["parse_respelled"] = PARSE
R["close_sha_only_payload_once"] = GATES + [("\t\tif s(C[36:36+K])!=C[:32]:raise k('the volume solves, but its SHA-256 is wrong')\n\t\tE.I=C[36:36+K]\n",
                      "\t\tE.I=C[36:36+K]\n\t\tif s(E.I)!=C[:32]:raise k('the volume solves, but its SHA-256 is wrong')\n", 1)]

R["main_iter"] = [("\twhile c:\n\t\ttry:r=input('scan (PGM file; empty line ends): ').split()\n\t\texcept EOFError:break\n\t\tif not r:break\n\t\ttry:print(L.v(r[0]))\n\t\texcept(OSError,ValueError,IndexError)as t:print('%s: %s'%(r[0],t))\n",
                   "\tfor r in iter(lambda:input('scan (PGM file; empty line ends): ').strip(),''):\n\t\ttry:print(L.v(r))\n\t\texcept(OSError,ValueError,IndexError)as t:print('%s: %s'%(r,t))\n", 1)]
R["state_no_done"] = [("'symbols held %d / needed %d; %s'%(A(E.B),E.K,'done'if E.I is not C else'more')", "'symbols held %d / needed %d'%(A(E.B),E.K)", 1)]
R["pgm_comments_gone"] = [("\t\t\tif D[F]==35:\n\t\t\t\twhile D[F]not in b'\\r\\n':F+=1\n\t\t\t\tcontinue\n", "", 1)]

R["scans_list_gone"] = R["refusal_inline_short"] + R["msg_not_complete_short"] + [
    ("\tdef V(A,B):A.N=dict(A.B),dict(A.C),A.I;A.G.append(B)\n\tdef a(A):A.B,A.C,A.I=A.N;A.G.pop()\n",
     "\tdef V(A):A.N=dict(A.B),dict(A.C),A.I\n\tdef a(A):A.B,A.C,A.I=A.N\n", 1),
    ("A.G=[];A.I=C", "A.I=C", 1), ("if E is not C:E.V(F)", "if E is not C:E.V()", 1), ("E=B.S=Ai(g);E.V(F)", "E=B.S=Ai(g);E.V()", 1)]
R["main_guard_gone"] = [("if __name__=='__main__':Ak()", "Ak()", 1)]

# ---- the combined variants (applied in order; each step's olds match the text the steps before leave)
IDENT = GF2 + R["big_default_810"][1:] + R["big_default_810"][:1] + LFSR_SHIFT + ENTER_INLINE + REFUSAL_INLINE
COMBOS = {
    "combo_identical_810": IDENT,
    "combo_identical_810+bigwhole": "IDENT+BIGWHOLE",
    "combo_ruling_810": None,     # built below
}


def apply(src, reps):
    for old, new, cnt in reps:
        n = src.count(old)
        if cnt is None:
            assert n >= 1, ("missing", old[:80])
        else:
            assert n == cnt, ("count", n, cnt, old[:80])
        src = src.replace(old, new)
    return src


PREFIX_NAMES = None


def module_names(src):
    t = ast.parse(src)
    s = set()
    for n in t.body:
        for x in ast.walk(n) if not isinstance(n, (ast.FunctionDef, ast.ClassDef)) else [n]:
            if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store):
                s.add(x.id)
            if isinstance(x, (ast.FunctionDef, ast.ClassDef)):
                s.add(x.name)
    return s


PREFIX_NAMES = module_names(BPY[:S2].decode())


def static_check(src):
    ast.parse(src)
    bound = module_names(src) | PREFIX_NAMES | set(dir(builtins)) | {"__name__"}
    bad = set()

    def walk(tb):
        for sym in tb.get_symbols():
            if (sym.is_global() or (tb.get_type() == "module")) and sym.is_referenced() and sym.get_name() not in bound:
                bad.add(sym.get_name())
        for ch in tb.get_children():
            walk(ch)
    walk(symtable.symtable(src, "c.py", "exec"))
    return sorted(bad)


# ---- scoring ----------------------------------------------------------------
results = {}
texts = {}
for k, reps in R.items():
    v = apply(C, reps)
    texts[k] = v
    bad = static_check(v)
    results[k] = dict(chars=len(v) - len(C), ideal=round(ib(v), 1), delta=round(ib(v) - BASE, 1), unbound=bad)
    log(f"{k:30s} chars {len(v)-len(C):+5d}  delta {ib(v)-BASE:+7.1f} B  unbound {bad}")

bw, nbw = big_whole(C)
texts["big_default_whole"] = bw
results["big_default_whole"] = dict(edits=nbw, chars=len(bw) - len(C), delta=round(ib(bw) - BASE, 1),
                                    unbound=static_check(bw))
log("big_default_whole edits", nbw, results["big_default_whole"])
# is the global G still read anywhere (a local G does not count): check by symtable
def reads_global_g(src):
    found = []

    def walk(tb):
        if tb.get_type() == "module":
            pass
        for sym in tb.get_symbols():
            if sym.get_name() == "G" and sym.is_referenced() and (sym.is_global() or tb.get_type() == "module"):
                found.append(tb.get_name())
        for ch in tb.get_children():
            walk(ch)
    walk(symtable.symtable(src, "c.py", "exec"))
    return found


rg = reads_global_g(bw)
log("global G still read in:", rg)
if not rg:
    bwh = bw.replace("G='big'\n", "", 1)
    texts["big_default_whole_hoist_gone"] = bwh
    results["big_default_whole_hoist_gone"] = dict(chars=len(bwh) - len(C), delta=round(ib(bwh) - BASE, 1),
                                                   unbound=static_check(bwh))
    log("big_default_whole_hoist_gone", results["big_default_whole_hoist_gone"])

# combos
ident = apply(C, IDENT)
texts["combo_identical_810"] = ident
RULING = (DROPPED[:1] + [("\t\t\t\tfor(D,X,S)in Q:\n\t\t\t\t\tif Ag(E.M,D)!=X:B.t+=1\n\t\t\t\t\telse:E.add(D,S)\n",
                          "\t\t\t\tfor(D,X,S)in Q:\n\t\t\t\t\tif Ag(E.M,D)==X:E.add(D,S)\n", 1),
                         ("return V+E.D()+(', %d tiles of another volume dropped'%B.t if B.t else'')+M", "return V+E.D()+M", 1)]
          + [("\t\tif 36+K>A(C)or-(-Y//V)!=B or J&(1<<B*V-Y)-1 or s(C[36:36+K])!=C[:32]:", "\t\tif s(C[36:36+K])!=C[:32]:", 1),
             (";K=int.from_bytes(C[32:36]);Y=8*(36+K)\n", ";K=int.from_bytes(C[32:36])\n", 1)]
          + MAXP + BIT16 + R["msg_nothing_placed_merged"][:2]
          + [("\t\tif N is C:return'%s: no cell lattice found (one page, whole?)'%F\n", "", 1),
             ("\t\tif H is C:return'%s: no tile address found (wrong FORMAT_ID, a mirror-image scan, or not this row?)'%F",
              "\t\tif H is C:return'%s: no tile placed'%F", 1)]
          + [("j=[1]\ndef AD(J):\n\twhile A(j)<=J:B=j[-1];j.append(B<<1^(B>>23)*16777243)\n\treturn j[J]\n",
              "def AD(J):\n\tB=1\n\tfor M in range(J):B=B<<1^(B>>23)*16777243\n\treturn B\n", 1)]
          + [("raise ValueError('metadata bits contradict each other')", "raise ValueError('bad metadata')", 1),
             ("\tif B&1 or B>>19 or not K:raise ValueError('metadata: unsupported version or reserved bits set')\n"
              "\tif K>16384:raise ValueError('K = %d: a multi-block volume (> 4.3 MB), not handled here'%K)\n",
              "\tif B&1 or B>>19 or not K or K>16384:raise ValueError('bad metadata')\n", 1)]
          + R["msg_progress_short"] + R["msg_too_few"] + R["msg_state_short"] + R["msg_sha_short"]
          + R["msg_conflict_merged"] + R["msg_prompt_short"] + R["msg_next_short"] + R["msg_not_complete_short"]
          + R["msg_p5_short"]
          + [("M='; %s REFUSED (%s): it has the size of the volume but not its content, so it or one of the scans %s is from another volume of that size; its tiles are not used'%(F,U,', '.join(E.G))",
              "M='; refused: %s'%U", 1)])
ruling = apply(ident, RULING)
texts["combo_ruling_810"] = ruling
rb = big_whole(ruling)[0]
if not reads_global_g(rb):
    rb = rb.replace("G='big'\n", "", 1)
texts["combo_ruling_810+bigwhole"] = rb
ib_ = big_whole(ident)[0]
if not reads_global_g(ib_):
    ib_ = ib_.replace("G='big'\n", "", 1)
texts["combo_identical_810+bigwhole"] = ib_
for k in ("combo_identical_810", "combo_identical_810+bigwhole", "combo_ruling_810", "combo_ruling_810+bigwhole"):
    v = texts[k]
    t = time.time()
    ex = len(cm2_enc.encode(v.encode(), BPY, ORDERS))
    results[k] = dict(chars=len(v) - len(C), ideal=round(ib(v), 1), delta=round(ib(v) - BASE, 1),
                      exact=ex, exact_delta=ex - 8653, unbound=static_check(v), exact_s=round(time.time() - t, 1))
    log(k, results[k])
(OUT / "read_volume_variants").mkdir(exist_ok=True)
for k in ("combo_identical_810", "combo_identical_810+bigwhole", "combo_ruling_810", "combo_ruling_810+bigwhole"):
    (OUT / "read_volume_variants" / (k.replace("+", "_") + ".py")).write_text(texts[k])

# ---- functional checks --------------------------------------------------------
PRE = BPY[:S2]


def mod_of(src, name):
    m = types.ModuleType(name)
    m.__file__ = name
    exec(compile(PRE + src.encode(), name, "exec"), m.__dict__)
    return m


t = time.time()
ORIG = mod_of(C, "orig")
log(f"orig module loaded in {time.time()-t:.1f} s")
SYM = 2107


def M_of(K, ver=0, res=0):
    M = ver | sum(((K >> (17 - j)) & 1) << (1 + j) for j in range(18)) | (res << 19)
    return M


def outcome(f, *a):
    try:
        return ("ok", f(*a))
    except Exception as e:
        return ("err", type(e).__name__, str(e))


def check_meta(m):
    rnd = random.Random(1)
    bad = []
    for c in list(range(3000)) + [rnd.randrange(1 << 18) for _ in range(200)]:
        if m.AD(c) != ORIG.AD(c):
            bad.append(("lfsr", c))
    for _ in range(3000):
        M = rnd.randrange(1 << 24) & ~1
        M2 = M & ((1 << 19) - 1)
        if m.AE(M2) != ORIG.AE(M2):
            bad.append(("kof", M2))
    cases = []
    for trial in range(300):
        K = rnd.choice([1, 2, 766, 16384, 16385, 200000, rnd.randrange(1, 16385)])
        M = M_of(K, ver=rnd.random() < 0.05, res=rnd.random() < 0.05 and rnd.randrange(1, 32))
        n = rnd.choice([10, 47, 48, 60, 200])
        cs = rnd.sample(range(0, 5000), n)
        meta = {c: ORIG.Ag(M, c) for c in cs}
        if rnd.random() < 0.2:
            c0 = rnd.choice(cs)
            meta[c0] ^= 1
        a, b = outcome(ORIG.Ah, dict(meta)), outcome(m.Ah, dict(meta))
        cases.append((a[0], b[0]))
        if a[0] == "ok" and a != b:
            bad.append(("meta", K, a, b))
        if a[0] == "err" and b[0] != "err":
            bad.append(("meta_err", K, a, b))
    return dict(bad=bad[:10], nbad=len(bad), ok_cases=sum(1 for a, _ in cases if a == "ok"),
                err_cases=sum(1 for a, _ in cases if a == "err"))


def envelope(payload):
    data = hashlib.sha256(payload).digest() + len(payload).to_bytes(4, "big") + payload
    K = -(-8 * len(data) // SYM)
    stream = int.from_bytes(data, "big") << (K * SYM - 8 * len(data))
    src = [(stream >> (K - 1 - c) * SYM) & ((1 << SYM) - 1) for c in range(K)]
    return K, src


def repair(K, src, c):
    v = ORIG.Ai(M_of(K))
    mask = v.A(c)
    x = 0
    for k in range(K):
        if mask >> k & 1:
            x ^= src[k]
    return x


def check_volume(m, conflict_cls):
    out = []
    rnd = random.Random(2)
    for n in (3000, 50000):
        payload = bytes(rnd.randrange(256) for _ in range(n))
        K, src = envelope(payload)
        order = list(range(K // 2)) + list(range(K, K + K))
        rnd.shuffle(order)
        tiles = [(c, src[c] if c < K else repair(K, src, c)) for c in order]
        tiles = tiles[:5] + tiles[:3] + tiles[5:]          # duplicates
        v = m.Ai(M_of(K))
        if hasattr(v, "V"):
            try:
                v.V("x")
            except TypeError:
                v.V()
        used = 0
        for c, s in tiles:
            v.add(c, s)
            used += 1
            if v.I is not None:
                break
        out.append(dict(n=n, K=K, ok=v.I == payload, tiles_used=used))
        # a differing duplicate
        v = m.Ai(M_of(K))
        v.add(0, src[0])
        r = outcome(v.add, 0, src[0] ^ 1)
        out.append(dict(case="differs", got=r[:2], ok=r[0] == "err" and r[1] == conflict_cls))
        # a wrong source tile: at rank K the SHA-256 fails
        v = m.Ai(M_of(K))
        if hasattr(v, "V"):
            try:
                v.V("x")
            except TypeError:
                v.V()
        r = ("ok", None)
        for c in range(K):
            r = outcome(v.add, c, src[c] ^ (1 if c == 1 else 0))
            if r[0] == "err":
                break
        out.append(dict(case="wrong tile", got=r[:2], ok=r[0] == "err" and r[1] == conflict_cls and v.I is None))
    return out


import unit_c  # noqa: E402  (the stand-in drive; nothing at import)


def check_main(src, tag):
    m3 = json.loads((SNAP / "make_c.json").read_text())["m3"]["map"]
    p = OUT / "read_volume_variants" / ("main_" + tag + ".py")
    p.write_text(src)
    rx, mn = unit_c.names_of(p, m3)
    mod = mod_of(src, "main_" + tag)
    syn = unit_c.synthetic_payload()
    s4 = BOOT / "build" / "stage4"
    rows = []
    for name, (pay, wp, wa) in (("synthetic", (syn, unit_c.SYN_D_PY, unit_c.SYN_D_ATA)),
                                ("stage4", ((s4 / "payload.bin").read_bytes(), (s4 / "d.py").read_bytes(),
                                            (s4 / "d.ata").read_bytes()))):
        work = OUT / "read_volume_work" / (tag + "_" + name)
        r = unit_c.close_case(mod, rx, mn, m3, pay, wp, wa, work)
        rows.append(dict(name=name, ok=r["ok"], messages=r["messages"], seconds=r["seconds"]))
    p.unlink()
    return rows


FUNC = {}
for k in list(R) + ["big_default_whole", "combo_identical_810", "combo_identical_810+bigwhole",
                    "combo_ruling_810", "combo_ruling_810+bigwhole"]:
    if k not in texts or k == "main_guard_gone":
        continue
    t = time.time()
    try:
        m = mod_of(texts[k], k)
    except Exception as e:
        FUNC[k] = dict(load_error=repr(e))
        log(k, "LOAD ERROR", e)
        continue
    cc = "ValueError" if k in ("conflict_machinery_gone",) or k.startswith("combo_ruling") and False else "k"
    if k == "conflict_machinery_gone":
        cc = "ValueError"
    f = dict(meta=check_meta(m), volume=check_volume(m, cc))
    f["volume_ok"] = all(x["ok"] for x in f["volume"])
    f["main"] = check_main(texts[k], k.replace("+", "_"))
    f["main_ok"] = all(x["ok"] for x in f["main"])
    f["seconds"] = round(time.time() - t, 1)
    FUNC[k] = f
    log(f"{k:30s} meta bad {f['meta']['nbad']} (ok {f['meta']['ok_cases']}, err {f['meta']['err_cases']}), "
        f"volume {f['volume_ok']}, main {f['main_ok']}  {f['seconds']} s")
    if not f["volume_ok"]:
        log("   ", f["volume"])
    if not f["main_ok"]:
        log("   ", f["main"])

# the lfsr runtime: the memo against the loop, counters as print d's volume reaches
t = time.time()
for c in range(10075):
    ORIG.Ag(12345678, c)
t_memo = time.time() - t
mn = mod_of(texts["lfsr_nomemo"], "nomemo")
t = time.time()
for c in range(10075):
    mn.Ag(12345678, c)
t_loop = time.time() - t
log(f"lfsr: 10,075 tiles' meta bits: memo {t_memo:.3f} s, no memo {t_loop:.3f} s")
FUNC["lfsr_runtime"] = dict(tiles=10075, memo_s=round(t_memo, 3), nomemo_s=round(t_loop, 3))

# ---- the scans ----------------------------------------------------------------
SCAN = {}
if "--scan" in sys.argv:
    mat = BOOT / "build" / "stage3" / "e2e" / "material"
    for k in ("combo_identical_810+bigwhole", "combo_ruling_810+bigwhole"):
        m = mod_of(texts[k], k + "_scan")
        rx = m.Aj()
        rows = []
        for f in ("free_p1_1200_quarter.pgm", "free_p1_600.pgm"):
            t = time.time()
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                line = rx.v(str(mat / f))
            rows.append(dict(scan=f, line=line, printed=out.getvalue().strip(), seconds=round(time.time() - t, 1)))
            log(k, rows[-1])
            if rx.S is not None and rx.S.I is not None:
                break
        vol = rx.S
        SCAN[k] = dict(rows=rows, closed=bool(vol and vol.I),
                       sha256=sha(vol.I) if vol and vol.I else None,
                       want="3f96e5811d9d2dcd08777ee845aad363a8d221cb3d827e71e24b287a1a3738bd")
        log(k, "closed", SCAN[k]["closed"], SCAN[k]["sha256"])

json.dump(dict(snapshot_c_py_sha256=sha(C.encode()), base_ideal=round(BASE, 1), base_exact=8653,
               candidates=results, functional=FUNC, scans=SCAN,
               replacements={k: [[o, n, c] for o, n, c in v] for k, v in R.items()},
               combos=dict(identical=[[o, n, c] for o, n, c in IDENT], ruling_on_top=[[o, n, c] for o, n, c in RULING])),
          open(OUT / "read_volume.json", "w"), indent=1)
log("written", OUT / "read_volume.json")
