"""read_tables.py -- the shape pass's reader of c.py sections 1 to 6 (the row
constants and the derived tables: SHA-256, the AES keystream and kdf, the
payload scramble, the slot parameters, the BCH word, the LDPC checks and
decoder, certify).  Read-only on the tree: it reads the SNAPSHOT under
build/stage3-revamp/shape/snapshot/ (manifest.json's sha256s checked) and
writes build/stage3-revamp/shape/read_tables.json.

Each candidate is a hand edit of the snapshot c.py (the minified form, the
text the chain prices), scored with make_c.Scorer under the whole b.py at
(0,1,2,3,4,6) (the cost map's primer); the saving is ideal(c.py) -
ideal(edited).  Every edit is executed (module level, with b = zlib.crc32)
and its tables and functions compared with the snapshot's on fixed inputs;
a candidate whose outputs differ is marked so.  The payload scramble and
the LDPC table build are timed (one process).  The chosen ones get the
exact size from cm2_enc.encode.

  cd bootstrap/.. && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/read_tables.py
"""
import ast
import hashlib
import importlib.util
import json
import random
import sys
import time
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = HERE.parents[2]
OUT = BOOT / "build" / "stage3-revamp" / "shape"
SNAP = OUT / "snapshot"
sys.path.insert(0, str(BOOT / "stage3" / "lab"))
sys.path.insert(0, str(BOOT / "r3"))
sys.path.insert(0, str(BOOT / "typed"))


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
REPLAY = json.loads((OUT / "ldpc_replay.json").read_text())


def ib(text):
    return SC(text.encode()) / 8


def rep(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, (old[:80], text.count(old))
        text = text.replace(old, new)
    return text


# ---- the probe: tables and functions on fixed inputs -------------------------
def probe(text, timing=False):
    ns = {"__name__": "probe", "b": zlib.crc32, "d": None}
    t = time.time()
    exec(compile(text, "c_variant", "exec"), ns)
    t_load = time.time() - t
    out = {}
    out["CHECKS"] = ns["v"]
    out["SITES"] = ns["i"]
    out["NONSITE"] = ns["AX"]
    out["WSCR"] = ns["t"]
    out["ROWKEY"] = ns["h"]
    out["SITESKEY"] = ns["AS"]
    out["SBOX"] = ns["K"]
    out["TE"] = [ns["J"], ns["X"], ns["Y"], ns["Z"]]
    out["word"] = [ns["u"](c) for c in (0, 1, 839, 5000, 262143)]
    out["slots"] = [ns["AV"](c) for c in range(0, 3000, 97)]
    out["sha"] = [ns["s"](m) for m in (b"", b"abc", bytes(range(200)))]
    out["aes"] = ns["AR"](ns["h"], 1, 2, 3, 4)
    ts = []
    for _ in range(7):
        t = time.time()
        out["scr"] = ns["AT"](3, 128, 192)
        ts.append(time.time() - t)
    rnd = random.Random(7)
    Ls = []
    for _ in range(4):
        user = rnd.getrandbits(2108)
        crc = zlib.crc32((user << 4).to_bytes(264, "big"))
        bits = (user << 32 | crc)
        Ls.append([(-1.0 if bits >> (2139 - j) & 1 else 1.0) for j in range(2140)] + [1.0] * (4096 - 2140))
        Ls.append([rnd.uniform(-3, 3) for _ in range(4096)])
    out["certify"] = [ns["Ad"](L) for L in Ls]
    out["synd"] = [ns["A8"](L) for L in Ls[:2]] + [ns["A8"]([1.0] * 4096)]
    # a noisy all-zero codeword, decoded
    t = time.time()
    noisy = [2.0 + rnd.gauss(0, 1.2) for _ in range(4096)]
    out["ldpc"] = ns["Ac"](noisy)
    t_ldpc = time.time() - t
    tim = dict(load_s=round(t_load, 3), scramble_tile_s=round(min(ts), 4), ldpc_decode_s=round(t_ldpc, 3))
    if timing:
        t = time.time()
        ns["Ab"]()
        tim["ldpc_checks_s"] = round(time.time() - t, 3)
    return out, tim


# ---- candidates --------------------------------------------------------------
V = {}


def cand(cid):
    def deco(f):
        V[cid] = f
        return f
    return deco


ROUND = ("C[B>>24]^D[I>>16&255]^F[L>>8&255]^G[M&255]^A[U],C[I>>24]^D[L>>16&255]^F[M>>8&255]^G[B&255]^A[U+1],"
         "C[L>>24]^D[M>>16&255]^F[B>>8&255]^G[I&255]^A[U+2],C[M>>24]^D[B>>16&255]^F[I>>8&255]^G[L&255]^A[U+3]")
assert C0.count(ROUND) == 1
AR_OLD = C0[C0.index("def AR(s,t,r,p,g):"):C0.index("def g(C,n,k,t,a,E)")]
FINAL_NEW = ("return[(K[B>>24]<<24|K[C>>16&255]<<16|K[D>>8&255]<<8|K[E&255])^A[40+H]for(H,(B,C,D,E))in "
             "enumerate(((B,I,L,M),(I,L,M,B),(L,M,B,I),(M,B,I,L)))]")


@cand("aes_round_same_text")
def _(t):
    """aes_encrypt respelled so its 9 rounds are payload_scramble's round text
    verbatim (same local aliases C,D,F,G of TE0..TE3, state B,I,L,M, key A,
    counter U); the parameters are the state names (no B=g;D=p;C=r;A=t)."""
    new = ("def AR(A,B,I,L,M):\n\tC,D,F,G=J,X,Y,Z;B,I,L,M=B^A[0],I^A[1],L^A[2],M^A[3]\n"
           "\tfor U in range(4,40,4):B,I,L,M=" + ROUND + "\n\t" + FINAL_NEW + "\n")
    return rep(t, [(AR_OLD, new)])


@cand("aes_round_shared")
def _(t):
    """One round function AH(key, 4 words, from, to) holds the round text once;
    aes_encrypt runs it 4..40, payload_scramble's per-cell rounds 12..36 call
    it (one call per cell)."""
    new = ("def AH(A,B,I,L,M,a,b):\n\tC,D,F,G=J,X,Y,Z\n\tfor U in range(a,b,4):B,I,L,M=" + ROUND +
           "\n\treturn B,I,L,M\n"
           "def AR(A,B,I,L,M):\n\tB,I,L,M=AH(A,B^A[0],I^A[1],L^A[2],M^A[3],4,40)\n\t" + FINAL_NEW + "\n")
    t = rep(t, [(AR_OLD, new)])
    return rep(t, [("N=P^x;B,I,L,M=o^G[N&255],m^F[N>>8&255],i^D[N>>16&255],j^C[N>>24]\n\t\t\tfor U in range(12,36,4):B,I,L,M=" + ROUND,
                    "N=P^x;B,I,L,M=AH(A,o^G[N&255],m^F[N>>8&255],i^D[N>>16&255],j^C[N>>24],12,36)")])


@cand("te_one_comprehension")
def _(t):
    """TE1..TE3 in one comprehension over the three rotations."""
    return rep(t, [("X=[(A>>8|A<<24)&4294967295 for A in J]\nY=[(A>>16|A<<16)&4294967295 for A in J]\n"
                    "Z=[(A>>24|A<<8)&4294967295 for A in J]\n",
                    "X,Y,Z=[[(A>>B|A<<32-B)&4294967295 for A in J]for B in(8,16,24)]\n")])


@cand("keystream_no_major")
def _(t):
    """keystream's 'major' argument is 0 at all four call sites (WORD_SCRAMBLE,
    slot_params, _bounded, Volume.coefficients): dropped, with its two counter
    terms."""
    return rep(t, [("def g(C,n,k,t,a,E):A=t;O=AR(C,n<<24|k<<16|A>>8,(A&255)<<24|a>>8,",
                    "def g(C,n,k,a,E):O=AR(C,n<<24|k<<16,a>>8,"),
                   ("g(h,6,0,0,r,t)", "g(h,6,0,r,t)"), ("g(AS,4,0,0,r,t)", "g(AS,4,0,r,t)"),
                   ("g(h,2,3,0,A,0)", "g(h,2,3,A,0)"), ("g(h,7,0,0,r,t)", "g(h,7,0,r,t)")])


@cand("gcd_by_factors")
def _(t):
    """slot_params' coprimality test: gcd(w % 3996, 3996) == 1 is w % 2, w % 3,
    w % 37 all non-zero (3996 = 2^2 3^3 37); gcd goes."""
    return rep(t, [("def AU(C,n):\n\twhile n:C,n=n,C%n\n\treturn C\n", ""),
                   ("AU(B%R,R)==1", "B%2*(B%3)*(B%37)")])


@cand("gcd_by_divisors")
def _(t):
    """the same test without the factorisation written in: no divisor >= 2 of
    SLOTS divides w (all(w % q for q in range(2, SLOTS) if SLOTS % q < 1))."""
    return rep(t, [("def AU(C,n):\n\twhile n:C,n=n,C%n\n\treturn C\n", ""),
                   ("AU(B%R,R)==1", "all(B%A for A in range(2,R)if R%A<1)")])


@cand("bch_g_literal")
def _(t):
    """BCH_G as its 78-bit value (hex) in place of _bch_generator."""
    ns = {"__name__": "x", "b": zlib.crc32, "d": None}
    exec(compile(t[:t.index("def u(C):")], "x", "exec"), ns)
    s, e = t.index("def AY():"), t.index("AZ=AY()\n") + len("AZ=AY()\n")
    return t[:s] + "AZ=%s\n" % hex(ns["AZ"]) + t[e:]


@cand("bch_g_literal_dec")
def _(t):
    ns = {"__name__": "x", "b": zlib.crc32, "d": None}
    exec(compile(t[:t.index("def u(C):")], "x", "exec"), ns)
    s, e = t.index("def AY():"), t.index("AZ=AY()\n") + len("AZ=AY()\n")
    return t[:s] + "AZ=%d\n" % ns["AZ"] + t[e:]


@cand("word_reverse_bin")
def _(t):
    """printed_word's 18-bit reversal spelled as Volume.coefficients spells its
    own: int(bin(x | 1 << n)[3:][::-1], 2)."""
    return rep(t, [("B=D((C>>17-A&1)<<A for A in range(18))", "B=int(bin(C|1<<18)[3:][::-1],2)")])


@cand("certify_01")
def _(t):
    """certify: the hard bits as b.py's a() spells them, '01'[x < 0], one int,
    the CRC its low 32 bits."""
    return rep(t, [("K=''.join('1'if L[A]<0 else'0'for A in range(Q[0]));A,E=int(K[:e],2),int(K[e:],2)",
                    "K=int(''.join('01'[L[A]<0]for A in range(Q[0])),2);A,E=K>>32,K&4294967295")])


@cand("syndrome_any")
def _(t):
    return rep(t, [("def A8(L):return all(D(L[A]<0 for A in A)%2==0 for A in v)",
                    "def A8(L):return not any(D(L[A]<0 for A in A)%2 for A in v)")])


def big_calls(t):
    tree = ast.parse(t)
    lines = t.splitlines(keepends=True)
    off = [0]
    for ln in lines:
        off.append(off[-1] + len(ln))
    cuts = []
    for n in ast.walk(tree):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("to_bytes", "from_bytes")
                and len(n.args) == 2 and isinstance(n.args[1], ast.Name) and n.args[1].id == "G"):
            a0, a1 = n.args
            cuts.append((off[a0.end_lineno - 1] + a0.end_col_offset, off[a1.end_lineno - 1] + a1.end_col_offset))
    return sorted(cuts)


@cand("default_byteorder")
def _(t):
    """every to_bytes/from_bytes(..., 'big') loses the 'big' (the default since
    Python 3.11, the chain's floor, ruling 53; d() in b.py's prefix already
    relies on it), and the minifier's hoist G='big' goes."""
    for s, e in reversed(big_calls(t)):
        assert t[s:e] == ",G", t[s - 10:e + 10]
        t = t[:s] + t[e:]
    return rep(t, [("G='big'\n", "")])


@cand("row_literals")
def _(t):
    """section 1: TILES_Y, TILES_X and FORMAT_ID as their values (35, 24, the
    c3 id string) in place of A4_DOTS, MARGIN_DOTS and the two divisions."""
    return rep(t, [("A0=7016,4960\nA1=3600/25.4\np=int((A0[0]-2*A1)//(64*3))\nO=int((A0[1]-2*A1)//(64*3))\n"
                    "AI='holo/v2/1i%d-k-r0547-p100-v1@%dx%d'%(600//3,p,O)\n",
                    "p,O=35,24\nAI='holo/v2/1i200-k-r0547-p100-v1@35x24'\n")])


def keys_hex(t):
    ns = {"__name__": "x", "b": zlib.crc32, "d": None}
    exec(compile(t[:t.index("def AT(")], "x", "exec"), ns)
    s = ns["s"]
    return (s(b"holo/v1|" + ns["AI"].encode())[:16].hex(), s(b"holo/v1|holo/v1/sites/p100")[:16].hex())


@cand("kdf_keys_literal")
def _(t):
    """the two AES keys as their 16 bytes (hex) in place of kdf(FORMAT_ID) and
    kdf(SITES_ID): kdf, the two id strings and 'holo/v1|' go (SHA-256 stays,
    for the volume)."""
    k1, k2 = keys_hex(t)
    t = rep(t, [("def A6(A):return AQ(s(b'holo/v1|'+A.encode())[:16])\nh=A6(AI)\nAS=A6('holo/v1/sites/p100')\n",
                 "h=AQ(bytes.fromhex('%s'))\nAS=AQ(bytes.fromhex('%s'))\n" % (k1, k2))])
    for line in ("AI='holo/v2/1i%d-k-r0547-p100-v1@%dx%d'%(600//3,p,O)\n", "AI='holo/v2/1i200-k-r0547-p100-v1@35x24'\n"):
        if line in t:
            return rep(t, [(line, "")])
    raise AssertionError("no AI line")


# ---- the LDPC table ----------------------------------------------------------
TAB_S = C0.index("Aa=int('")
TAB_E = C0.index("\n", TAB_S) + 1
AB_S = C0.index("def Ab():")
AB_E = C0.index("v=Ab()\n")


def table_value(t):
    return int(t[TAB_S + len("Aa=int('"):t.index("'", TAB_S + len("Aa=int('"))], 16)


TABLE = table_value(C0)


def table_respelled(t, line):
    s = t.index("Aa=int('")
    return t[:s] + line + t[t.index("\n", s) + 1:]


def digits(x, base):
    out = []
    while x:
        x, r = divmod(x, base)
        out.append(r)
    return out[::-1]


# (a decimal literal is not possible: its 5,800-odd digits exceed CPython's
# 4,300-digit limit for int <-> str in a base that is not a power of two)


@cand("table_hex_literal")
def _(t):
    return table_respelled(t, "Aa=%s\n" % hex(TABLE))


@cand("table_base36")
def _(t):
    al = "0123456789abcdefghijklmnopqrstuvwxyz"
    return table_respelled(t, "Aa=int('%s',36)\n" % "".join(al[d] for d in digits(TABLE, 36)))


@cand("table_octal_literal")
def _(t):
    return table_respelled(t, "Aa=%s\n" % oct(TABLE))


@cand("table_base4")
def _(t):
    return table_respelled(t, "Aa=int('%s',4)\n" % "".join(map(str, digits(TABLE, 4))))


@cand("table_binary_literal")
def _(t):
    return table_respelled(t, "Aa=%s\n" % bin(TABLE))


@cand("table_base57")
def _(t):
    s = "".join(chr(35 + d) for d in digits(TABLE, 57))
    assert '"' not in s and "\\" not in s
    return table_respelled(t, 'Aa=0\nfor AF in"%s":Aa=Aa*57+ord(AF)-35\n' % s)


@cand("table_base91")
def _(t):
    s = "".join(chr(35 + d + (d >= 57)) for d in digits(TABLE, 91))
    assert '"' not in s and "\\" not in s
    return table_respelled(t, 'Aa=0\nfor AF in"%s":Aa=Aa*91+ord(AF)-35-(AF>"[")\n' % s)


@cand("table_utf8_base1024")
def _(t):
    s = "".join(chr(256 + d) for d in digits(TABLE, 1024))
    return table_respelled(t, "Aa=0\nfor AF in'%s':Aa=Aa*1024+ord(AF)-256\n" % s)


K128 = int(REPLAY["philox_key_hex"], 16)
K0, K1 = K128 & (2 ** 64 - 1), K128 >> 64
PM0, PM1, PW0, PW1 = 0xD2E7470EE14C6C93, 0xCA5A826395121157, 0x9E3779B97F4A7C15, 0xBB67AE8584CAA73B
SKIPS = REPLAY["skips"]
REGEN = """def Ab():
\tH=2**64-1
\tdef P():
\t\tE=0
\t\twhile c:
\t\t\tE+=1;A,B,C,D=E,0,0,0;F,G=@K0,@K1
\t\t\tfor I in range(10):
\t\t\t\tif I:F=F+@W0&H;G=G+@W1&H
\t\t\t\tJ=@M0*A;K=@M1*C;A,B,C,D=K>>64^B^F,K&H,J>>64^D^G,J&H
\t\t\tfor A in(A,B,C,D):yield A&4294967295;yield A>>32
\tS=P()
\tdef R(B):
\t\tA=next(S)*B
\t\twhile A&4294967295<2**32%B:A=next(S)*B
\t\treturn A>>32
\tE=list(range(W))
\tfor A in range(W-1,0,-1):B=R(A+1);E[A],E[B]=E[B],E[A]
\tD=[[]for A in range(W)]
\tfor(J,(F,K))in enumerate(zip([10]*10+[3]*25,[@SKIPS])):
\t\tfor A in range(K+1):L=[R(29)for A in range(F)];G=[R(64)for A in range(F)]
\t\tfor(I,T)in zip(L,G):
\t\t\tfor B in range(64):D[E[I*64+B]].append(J*64+(B+T)%64)
\tfor A in range(W):D[A]+=[V+A]+([V+A-1]if A else[])
\treturn[[A for A in A if not Q[0]<=A<Q[1]]for A in D]
"""


def regen_text(fmt):
    f = (lambda x: "%d" % x) if fmt == "dec" else hex
    t = REGEN
    for k, v in (("@K0", K0), ("@K1", K1), ("@W0", PW0), ("@W1", PW1), ("@M0", PM0), ("@M1", PM1)):
        t = t.replace(k, f(v))
    return t.replace("@SKIPS", ",".join(map(str, SKIPS)))


@cand("ldpc_from_seed")
def _(t):
    """r0547 regenerated from its seed as paperholo.ldpc draws it: numpy's
    Philox-4x64-10 under the 128-bit key BLAKE2b(b'ldpc-v1/r0547' +
    b'eira-H/restart0') (the key written in, not BLAKE2b), Generator.integers'
    int64 path (Lemire on 32-bit halves), the Fisher-Yates interleaver, then per
    column block the drawn (rows, shifts) attempts, the rejected ones skipped by
    a written-in count (35 numbers; ldpc_replay.json) instead of re-running the
    four construction rules.  LDPC_TABLE goes, and the Lehmer decoding."""
    return t[:t.index("Aa=int('")] + regen_text("dec") + t[t.index("v=Ab()\n"):]


@cand("ldpc_from_seed_hex")
def _(t):
    return t[:t.index("Aa=int('")] + regen_text("hex") + t[t.index("v=Ab()\n"):]


@cand("scramble_generic")
def _(t):
    """payload_scramble as one full aes_encrypt per cell (the top bit of word 0)
    in place of its cut-down rounds: a runtime question."""
    s, e = t.index("def AT(s,t,r):"), t.index("\treturn W\n", t.index("def AT(s,t,r):")) + len("\treturn W\n")
    return t[:s] + ("def AT(s,t,r):return[AR(h,1<<24|3<<16|s>>8,(s&255)<<24|a>>8,(a&255)<<24|x>>8,(x&255)<<24)[0]>>31"
                    "for a in range(t,t+64)for x in range(r,r+64)]\n") + t[e:]


# ---- run ---------------------------------------------------------------------
T0 = time.time()
base_ideal = ib(C0)
base_out, base_tim = probe(C0, timing=True)
print(f"baseline ideal {base_ideal:.1f} B, {base_tim}", flush=True)
res = {}
texts = {}
for cid, f in V.items():
    t = f(C0)
    texts[cid] = t
    sv = base_ideal - ib(t)
    try:
        out, tim = probe(t, timing=cid.startswith("ldpc") or cid.startswith("aes"))
        diff = sorted(k for k in base_out if out[k] != base_out[k])
        err = None
    except Exception as ex:  # noqa: BLE001
        diff, tim, err = ["(exec failed)"], {}, repr(ex)[:300]
    res[cid] = dict(doc=(f.__doc__ or "").strip(), chars_before=len(C0), chars_after=len(t),
                    saving_ideal_B=round(sv, 1), identical_outputs=not diff, differs=diff, error=err, timing=tim)
    print(f"{cid:24s} {sv:+8.1f} B  chars {len(t) - len(C0):+6d}  identical={not diff} {diff} {err or ''} {tim}",
          flush=True)

# the identical-behaviour edits together (the LDPC regeneration and the kdf
# literals are rulings; scored with and without them)
SAFE = ["aes_round_same_text", "te_one_comprehension", "keystream_no_major", "bch_g_literal",
        "certify_01", "default_byteorder"]


def stack(ids):
    t = C0
    for cid in ids:
        t = V[cid](t)
    return t


combos = {
    "safe_set": SAFE,
    "safe_set+ldpc_from_seed": SAFE + ["ldpc_from_seed"],
    "safe_set+ldpc_from_seed+row_literals+kdf_keys_literal+gcd_by_factors":
        SAFE + ["ldpc_from_seed", "row_literals", "kdf_keys_literal", "gcd_by_factors"],
}
comb = {}
for name, ids in combos.items():
    t = stack(ids)
    out, tim = probe(t, timing=True)
    diff = sorted(k for k in base_out if out[k] != base_out[k])
    ideal = ib(t)
    exact = len(cm2_enc.encode(t.encode(), BPY, ORDERS))
    comb[name] = dict(ids=ids, chars=len(t), ideal_B=round(ideal, 1), saving_ideal_B=round(base_ideal - ideal, 1),
                      exact_B=exact, identical_outputs=not diff, differs=diff, timing=tim,
                      sum_of_single_savings=round(sum(res[i]["saving_ideal_B"] for i in ids), 1))
    (OUT / ("read_tables-%s.py" % name.replace("+", "_"))).write_text(t)
    print(name, comb[name], flush=True)
base_exact = len(cm2_enc.encode(C0.encode(), BPY, ORDERS))
for cid in ("ldpc_from_seed", "bch_g_literal", "default_byteorder", "aes_round_same_text", "aes_round_shared"):
    res[cid]["exact_B"] = len(cm2_enc.encode(texts[cid].encode(), BPY, ORDERS))
    res[cid]["exact_saving_B"] = base_exact - res[cid]["exact_B"]
rec = dict(snapshot_c_py_sha256=sha(C0.encode()), primer="b.py whole (snapshot)", orders=ORDERS,
           baseline=dict(chars=len(C0), ideal_B=round(base_ideal, 1), exact_B=base_exact, timing=base_tim),
           candidates=res, combinations=comb, wall_s=round(time.time() - T0, 1))
(OUT / "read_tables.json").write_text(json.dumps(rec, indent=1) + "\n")
print("wall", rec["wall_s"])
