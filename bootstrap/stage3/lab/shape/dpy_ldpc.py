"""dpy_ldpc.py -- the owner's two questions on c.py's LDPC table (r0547):
how large is d.py's pure-Python regenerator (bootstrap/stage4), and what does
c.py cost with that regenerator stripped to r0547 alone (ldpc_r0547.py) in
place of LDPC_TABLE and its unpack, against the shape pass's replay variant
(ldpc_from_seed: 35 written-in skip counts).  Snapshot c.py only; priced with
judge_lib (make_c.Scorer under the whole b.py at (0,1,2,3,4,6); exact bytes
through typed/cm2_enc).  Writes build/stage3-revamp/shape/dpy-ldpc/.  One
process.

  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/dpy_ldpc.py
"""
import ast
import json
import random
import statistics
import sys
import time
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
BOOT = HERE.parents[2]
ROOT = BOOT.parent
OUT = BOOT / "build" / "stage3-revamp" / "shape" / "dpy-ldpc"
OUT.mkdir(parents=True, exist_ok=True)
SNAP = BOOT / "build" / "stage3-revamp" / "shape" / "snapshot"
LOG = open(OUT / "dpy_ldpc.log", "w")
T0 = time.time()


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def med3(f):
    ts = []
    for _ in range(3):
        t = time.perf_counter()
        r = f()
        ts.append(time.perf_counter() - t)
    return r, [round(x, 4) for x in ts], round(statistics.median(ts), 4)


res = {}

# ---- 1. sizes of d.py's ldpc() --------------------------------------------------
def fn_src(path, name):
    src = path.read_text()
    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            seg = "\n".join(src.splitlines()[node.lineno - 1:node.end_lineno]) + "\n"
            return seg, node.lineno, node.end_lineno
    raise KeyError(name)


DT = BOOT / "stage4" / "d_template.py"
DB = BOOT / "build" / "stage4" / "d.py"
sizes = {}
for tag, p in (("d_template.py", DT), ("build/stage4/d.py", DB)):
    s, a, b = fn_src(p, "ldpc")
    sizes["ldpc() in " + tag] = dict(lines=f"{a}-{b}", n_lines=b - a + 1, chars=len(s),
                                    chars_without_indent_runs=len("\n".join(x.strip() for x in s.splitlines())))
LD_T = fn_src(DT, "ldpc")[0]
assert LD_T == fn_src(DB, "ldpc")[0], "d_template and built d.py differ in ldpc()"
sizes["d_template == built d.py (ldpc text)"] = True
# the six-rid tuple, the JSON writer: the parts the stripped version drops
SR = (HERE / "ldpc_r0547.py").read_text()
LD_S = SR[SR.index("def ldpc():"):]
sizes["ldpc_r0547.py ldpc()"] = dict(n_lines=LD_S.count("\n"), chars=len(LD_S))
res["sizes"] = sizes

# ---- 2. d.py's ldpc() for r0547 alone ------------------------------------------
i = LD_T.index("('r0547'")
j = LD_T.index("),", i) + 1
k = LD_T.index("9259)):") + len("9259)")
LD_ONE = LD_T[:j] + ",)" + LD_T[k + 1:]
ns = {}
exec(compile(LD_ONE, "d_ldpc_r0547_only", "exec"), ns)
(out_d,), tl, tm = med3(ns["ldpc"])
name, js = out_d
J = json.loads(js)
REF = json.loads((ROOT / "src/holo/receiver/lib/ldpc_data/r0547.json").read_text())
eq_json = {f: J[f] == REF[f] for f in ("n_bits", "z", "k_bits", "pi", "heavy_rows", "heavy_shifts",
                                       "light_rows", "light_shifts")}
res["d_py_r0547_only"] = dict(file_name=name, json_bytes=len(js), timing_s=tl, median_s=tm,
                              fields_equal_to_r0547_json=eq_json,
                              r0547_json_extra_fields=sorted(set(REF) - set(J)))
log("d.py ldpc() r0547 only:", tl, "median", tm, eq_json)

# the snapshot's table, unpacked as c_readable's _ldpc_checks does
CR_NS = {"__name__": "snapshot_readable", "b": zlib.crc32, "d": None}
exec(compile((SNAP / "c_readable.py").read_text(), "c_readable.py", "exec"), CR_NS)
NC, KI, SH = CR_NS["N_CHECKS"], CR_NS["K_INFO"], CR_NS["SHORT"]


def unpack(x):
    def take(r):
        nonlocal x
        x, dd = divmod(x, r)
        return dd
    pool = list(range(NC))
    pi = [pool.pop(take(NC - i)) for i in range(NC)]
    rows, shifts = [], []
    for deg in [10] * 10 + [3] * 25:
        rows.append([take(29) for _ in range(deg)])
        shifts.append([take(64) for _ in range(deg)])
    return pi, rows, shifts, x


def checks_from(pi, rows, shifts):
    """c_readable's _ldpc_checks after its unpack, verbatim."""
    checks = [[] for _ in range(NC)]
    for j, (rr, ss) in enumerate(zip(rows, shifts)):
        for r, s in zip(rr, ss):
            for a in range(64):
                checks[pi[r * 64 + a]].append(j * 64 + (a + s) % 64)
    for q in range(NC):
        checks[q] += [KI + q] + ([KI + q - 1] if q else [])
    return [[v for v in c if not SH[0] <= v < SH[1]] for c in checks]


C0 = (SNAP / "c.py").read_text()
TAB = CR_NS["LDPC_TABLE"]
aa = C0[C0.index("Aa=int('") + 8:C0.index("',16)", C0.index("Aa=int('"))]
assert int(aa, 16) == TAB
t_pi, t_rows, t_shifts, rest = unpack(TAB)
C_NS = {"__name__": "snapshot_c", "b": zlib.crc32, "d": None}
exec(compile(C0, "c.py", "exec"), C_NS)
CHECKS_C = C_NS["v"]
d_pi = J["pi"]
d_rows, d_shifts = J["heavy_rows"] + J["light_rows"], J["heavy_shifts"] + J["light_shifts"]
eq_table = dict(pi=d_pi == t_pi, rows=d_rows == t_rows, shifts=d_shifts == t_shifts,
                table_rest_after_unpack=rest, table_rows_sorted=all(r == sorted(r) for r in t_rows),
                table_hex_digits=len(aa), table_bits=TAB.bit_length())
eq_checks = dict(c_readable_CHECKS_eq_c_py_v=CR_NS["CHECKS"] == CHECKS_C,
                 checks_from_table_eq_c_py_v=checks_from(t_pi, t_rows, t_shifts) == CHECKS_C,
                 checks_from_d_py_eq_c_py_v=checks_from(d_pi, d_rows, d_shifts) == CHECKS_C,
                 n_checks=len(CHECKS_C), n_edges=sum(map(len, CHECKS_C)))
res["d_py_r0547_only"].update(equal_to_snapshot_table=eq_table, checks=eq_checks)
log("vs table:", eq_table)
log("CHECKS:", eq_checks)

# ---- 3. the stripped version ---------------------------------------------------
import ldpc_r0547  # noqa: E402
(s_pi, s_rows, s_shifts), tl, tm = med3(ldpc_r0547.ldpc)
res["stripped"] = dict(timing_s=tl, median_s=tm,
                       equal_to_d_py=dict(pi=s_pi == d_pi, rows=s_rows == d_rows, shifts=s_shifts == d_shifts),
                       equal_to_table=dict(pi=s_pi == t_pi, rows=s_rows == t_rows, shifts=s_shifts == t_shifts),
                       checks_eq_c_py_v=checks_from(s_pi, s_rows, s_shifts) == CHECKS_C)
_, tl2, tm2 = med3(lambda: checks_from(*ldpc_r0547.ldpc()))
res["stripped"].update(with_checks_timing_s=tl2, with_checks_median_s=tm2)
log("stripped:", res["stripped"])

# ---- the cycle test, respelled: a pure respelling? -----------------------------
def p_d(x, d):
    return min(x[i + 1] - x[i] for i in range(d - 1)) > 1 and sum(x[i + 1] - x[i] for i in range(0, d, 2)) > 23


def p_c(x, d):
    return min(b - a for a, b in zip(x, x[1:d])) > 1 and sum(x[1:d + 1:2]) - sum(x[:d:2]) > 23


rnd = random.Random(547)
nt = ndis = 0
for d in (3, 10):
    for _ in range(100000):
        span = rnd.choice((30, 60, 200, 1856))
        x = sorted(rnd.sample(range(span), d)) + [1856]
        nt += 1
        ndis += p_d(x, d) != p_c(x, d)
res["cycle_respelling_random_check"] = dict(trials=nt, disagreements=ndis)
log("cycle respelling random check:", nt, ndis)

# ---- 4. the variant texts -------------------------------------------------------
PRE_I, SUF_I = C0.index("Aa=int('"), C0.index("v=Ab()\n")
HEAD, TAIL = C0[:PRE_I], C0[SUF_I:]
SEG0 = C0[PRE_I:SUF_I]

STRIPPED_VERBATIM = LD_S + """def Ab():
\tE,L0,G0=ldpc();D=[[]for A in range(W)]
\tfor(J,(L,G))in enumerate(zip(L0,G0)):
\t\tfor(I,R)in zip(L,G):
\t\t\tfor B in range(64):D[E[I*64+B]].append(J*64+(B+R)%64)
\tfor A in range(W):D[A]+=[V+A]+([V+A-1]if A else[])
\treturn[[A for A in A if not Q[0]<=A<Q[1]]for A in D]
"""

STRIPPED_MIN = """def Ab():
\tH,K,N=2**64-1,@KEY,W//64
\tdef P(C=0):
\t\twhile 1:
\t\t\tC+=1;B,F,G=[C,0,0,0],K&H,K>>64
\t\t\tfor A in range(10):M,O=@M0*B[0],@M1*B[2];B=[O>>64^B[1]^F,O&H,M>>64^B[3]^G,M&H];F,G=F+@W0&H,G+@W1&H
\t\t\tfor A in B:yield A&@L32;yield A>>32
\tS=P()
\tdef R(B):
\t\twhile 1:
\t\t\tA=next(S)*B
\t\t\tif A&@L32>=2**32%B:return A>>32
\tE=list(range(W))
\tfor B in range(W-1,0,-1):F=R(B+1);E[B],E[F]=E[F],E[B]
\tF=[10]*10+[3]*25;X=-(-D(F)//N);U,T,Y=set(),[0]*N,[]
\tfor J in F:
\t\twhile 1:
\t\t\tL,G=[R(N)for B in range(J)],[R(64)for B in range(J)]
\t\t\tif A(set(L))==J:
\t\t\t\tL,G=zip(*sorted(zip(L,G)));Z={(L[a],L[b],(G[a]-G[b])%64)for a in range(J)for b in range(a+1,J)}
\t\t\t\tif max(T[B]for B in L)<=X and not Z&U and all(@CYC for B in(sorted(E[I*64+(t-s)%64]for I,s in zip(L,G))+[W]for t in range(64))):break
\t\tU|=Z
\t\tfor B in L:T[B]+=1
\t\tY.append((L,G))
\tO=[[]for B in range(W)]
\tfor J,(L,G)in enumerate(Y):
\t\tfor(I,s)in zip(L,G):
\t\t\tfor B in range(64):O[E[I*64+B]].append(J*64+(B+s)%64)
\tfor B in range(W):O[B]+=[V+B]+([V+B-1]if B else[])
\treturn[[B for B in B if not Q[0]<=B<Q[1]]for B in O]
"""
CYC_D = "min(B[C+1]-B[C]for C in range(J-1))>1 and D(B[C+1]-B[C]for C in range(0,J,2))>23"
CYC_C = "min(b-a for a,b in zip(B,B[1:J]))>1 and D(B[1:J+1:2])-D(B[:J:2])>23"
KEY = 0xa00ddf6c379149cb7fe9d6919bea814f
CONST = dict(M0=0xD2E7470EE14C6C93, M1=0xCA5A826395121157, W0=0x9E3779B97F4A7C15, W1=0xBB67AE8584CAA73B,
             L32=0xFFFFFFFF, KEY=KEY)


def mk_min(fmt, cyc):
    t = STRIPPED_MIN.replace("@CYC", cyc)
    for k, v in CONST.items():
        if fmt == "hex":
            s = {"KEY": "0xa00ddf6c379149cb7fe9d6919bea814f", "L32": "0xFFFFFFFF", "M0": "0xD2E7470EE14C6C93",
                 "M1": "0xCA5A826395121157", "W0": "0x9E3779B97F4A7C15", "W1": "0xBB67AE8584CAA73B"}[k]
        else:
            s = "%d" % v
        t = t.replace("@" + k, s)
    assert "@" not in t
    return t


from judge_lib import X, rt  # noqa: E402
import judge_lib  # noqa: E402

SEGS = {
    "snapshot (table + unpack)": SEG0,
    "replay dec (judge ldpc_from_seed)": rt("ldpc_from_seed")(C0)[PRE_I:-len(TAIL)],
    "replay hex (judge ldpc_from_seed_hex)": rt("ldpc_from_seed_hex")(C0)[PRE_I:-len(TAIL)],
    "stripped verbatim (d.py text, spaces)": STRIPPED_VERBATIM,
    "stripped min, d.py hex constants": mk_min("hex", CYC_D),
    "stripped min, decimal constants": mk_min("dec", CYC_D),
    "stripped min hex, cycle test respelled": mk_min("hex", CYC_C),
    "stripped min dec, cycle test respelled": mk_min("dec", CYC_C),
}
assert rt("ldpc_from_seed")(C0) == HEAD + SEGS["replay dec (judge ldpc_from_seed)"] + TAIL
vdir = OUT / "variants"
vdir.mkdir(exist_ok=True)
base_ideal = X.ib(C0)
log("baseline ideal %.2f B" % base_ideal)
var = {}
for tag, seg in SEGS.items():
    text = HEAD + seg + TAIL
    fn = tag.split(" (")[0].replace(", ", "_").replace(" ", "_") + ".py"
    (vdir / fn).write_text(text)
    (vdir / ("segment_" + fn)).write_text(seg)
    compile(text, "c.py", "exec")
    vns = {"__name__": "variant", "b": zlib.crc32, "d": None}
    t = time.perf_counter()
    exec(compile(text, "c.py", "exec"), vns)
    load_s = time.perf_counter() - t
    same = vns["v"] == CHECKS_C
    _, tl, tm = med3(vns["Ab"])
    ideal = X.ib(text)
    r = dict(file=str(vdir / fn), text_chars=len(text), text_delta_chars=len(text) - len(C0),
             segment_chars=len(seg), segment_lines=seg.count("\n"), checks_identical=same,
             load_s=round(load_s, 4), Ab_timing_s=tl, Ab_median_s=tm, ideal_B=round(ideal, 2),
             ideal_saving_B=round(base_ideal - ideal, 2))
    var[tag] = r
    log(tag, json.dumps(r))
res["variants"] = var
res["baseline_ideal_B"] = round(base_ideal, 2)
(OUT / "dpy_ldpc.json").write_text(json.dumps(res, indent=1))
log("exact pass")
res["baseline_exact_B"] = X.exact(C0)
log("baseline exact", res["baseline_exact_B"])
for tag, seg in SEGS.items():
    if tag.startswith("snapshot"):
        var[tag]["exact_B"] = res["baseline_exact_B"]
        continue
    e = X.exact(HEAD + seg + TAIL)
    var[tag]["exact_B"] = e
    var[tag]["exact_saving_B"] = res["baseline_exact_B"] - e
    log(tag, "exact", e)
    (OUT / "dpy_ldpc.json").write_text(json.dumps(res, indent=1))
res["harness"] = dict(scorer="judge_lib X.ib (make_c.Scorer under the whole b.py)", orders=list(X.ORDERS),
                      exact="cm2_enc.encode(text, b.py, orders)", snapshot_c_sha256=X.sha(C0.encode()),
                      python=sys.version.split()[0])
res["wall_s"] = round(time.time() - T0, 1)
(OUT / "dpy_ldpc.json").write_text(json.dumps(res, indent=1))
log("done", res["wall_s"], "s")
