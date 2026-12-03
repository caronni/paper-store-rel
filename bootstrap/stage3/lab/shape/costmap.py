"""costmap.py -- where c.py's bytes go: the cost map of the shape pass
(bootstrap/STAGE3-REVAMP-2026-11-03.md, section 2 item 10, 'After the
functionality, the shape').  Read-only on the tree: it reads the SNAPSHOT
under build/stage3-revamp/shape/snapshot/ (manifest.json holds the sha256 of
every file) and writes build/stage3-revamp/shape/costmap.{json,md}.

The price of c.py is its cm2-coded size under the primer the chain codes it
under: b.py's last lines read b.py whole (c=open('b.py','rb').read()) and
decode the R2 payload with d(int.from_bytes(g), c), so the primer is the
whole b.py (4,463 B), at the chain's tuple (0,1,2,3,4,6) -- the same primer
make_c.py's Scorer is given (make_c.primer() returns b.py whole).  The
ideal bits come from make_c.Scorer (the C mirror of the model, ev.py); the
exact bytes once from typed/cm2_enc.encode.  b.py[:s2] (the inherited
prefix only) is scored too, for comparison.

Per unit (each module-level statement, each class header, each method, by
ast on the minified text; a unit's span runs to the next unit's start):
  removal  = ideal(c.py) - ideal(c.py without the unit)   (the attributed cost;
             it does not sum to the total: removing a unit also takes away the
             context it gives the units after it)
  in_place = ideal(c.py[:end]) - ideal(c.py[:start])      (sums to the total)
Units are mapped to the readable source by aligning the two module bodies
(DP over the similarity of the unparsed, normalised ast, a pair kept above 0.35, a bare constant or builtin
only with an identical one; names abstracted, constants kept), and
methods by order inside the aligned class; the readable's line gives the
section 1..10.  Literals: the text with the literal's source replaced by
'0' (a one-character stand-in), the cost = the difference.  Duplication:
maximal repeated substrings of >= 24 characters inside c.py (suffix sort),
and greedy longest matches of c.py's text in the primer.

  cd bootstrap/.. && PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/costmap.py
"""
import ast
import hashlib
import importlib.util
import json
import sys
import time
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = HERE.parents[2]
OUT = BOOT / "build" / "stage3-revamp" / "shape"
SNAP = OUT / "snapshot"
sys.path.insert(0, str(BOOT / "stage3" / "lab"))
sys.path.insert(0, str(BOOT / "r3"))
sys.path.insert(0, str(BOOT / "typed"))
T0 = time.time()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---- the snapshot ------------------------------------------------------------
man = json.loads((SNAP / "manifest.json").read_text())
for f, r in man["files"].items():
    assert sha((SNAP / f).read_bytes()) == r["sha256"], f
MC = load("make_c_snapshot", SNAP / "make_c.py")
import cm2_enc  # noqa: E402

C = (SNAP / "c.py").read_bytes()
RD = (SNAP / "c_readable.py").read_text()
MJ = json.loads((SNAP / "make_c.json").read_text())
BJ = json.loads((SNAP / "build.json").read_text())
BPY = (SNAP / "b.py").read_bytes()
S2 = BJ["s2"]
ORDERS = tuple(BJ["orders"])
assert ORDERS == MC.ORDERS == (0, 1, 2, 3, 4, 6)
assert sha(C) == BJ["bundle_sha256"] == MJ["c_py"]["sha256"]
PRIMER = BPY
SC = MC.Scorer(PRIMER)
SC2 = MC.Scorer(BPY[:S2])


def ib(text):
    """ideal bytes of text under the whole b.py."""
    return SC(text) / 8


t = time.time()
TOTAL = ib(C)
t_call = time.time() - t
TOTAL_S2 = SC2(C) / 8
t = time.time()
EXACT = len(cm2_enc.encode(C, PRIMER, ORDERS))
t_exact = time.time() - t
EXACT_S2 = len(cm2_enc.encode(C, BPY[:S2], ORDERS))
print(f"c.py {len(C)} B; ideal {TOTAL:.1f} B (call {t_call*1000:.0f} ms); exact {EXACT} B ({t_exact:.1f} s); "
      f"under b.py[:s2]: ideal {TOTAL_S2:.1f}, exact {EXACT_S2}", flush=True)

# ---- line offsets, units -------------------------------------------------------
LINE0 = [0]
for i, ch in enumerate(C):
    if ch == 10:
        LINE0.append(i + 1)


def off(line, col):
    return LINE0[line - 1] + col


TREE = ast.parse(C)
units = []   # dict(kind, cname, start, node)
for n in TREE.body:
    if isinstance(n, ast.ClassDef):
        meths = [m for m in n.body if isinstance(m, ast.FunctionDef)]
        units.append(dict(kind="class", cname=n.name, start=off(n.lineno, n.col_offset), node=n))
        for m in meths:
            units.append(dict(kind="method", cname=f"{n.name}.{m.name}", start=off(m.lineno, 0), node=m,
                              cls=n.name))
    else:
        kind = "def" if isinstance(n, ast.FunctionDef) else "stmt"
        name = n.name if kind == "def" else ast.unparse(n.targets[0] if isinstance(n, ast.Assign) else n)[:40]
        units.append(dict(kind=kind, cname=name, start=off(n.lineno, n.col_offset), node=n))
for i, u in enumerate(units):
    u["end"] = units[i + 1]["start"] if i + 1 < len(units) else len(C)
assert units[0]["start"] == 0

# ---- the readable side and the alignment ----------------------------------------
RT = ast.parse(RD)
RLINES = RD.splitlines()
SECTIONS = []
for i, l in enumerate(RLINES, 1):
    if l.startswith("# ====") and l.rstrip()[-1:] != "=":
        lab = l.split("=")[-1].strip()
        SECTIONS.append((i, lab))


def section_of(line):
    s = None
    for a, lab in SECTIONS:
        if a <= line:
            s = lab
    return s


import builtins  # noqa: E402
BUILTINS = set(dir(builtins))


class Norm(ast.NodeTransformer):
    def visit_Name(self, n):     # builtins kept (M1 inlined the minifier's aliases of them)
        return n if n.id in BUILTINS else ast.copy_location(ast.Name(id="_", ctx=n.ctx), n)

    def visit_Constant(self, n):
        # values kept (a long string or bytes cut to its type and length):
        # the minifier's hoisted literals (G='big', A=len) must not pair with
        # the readable's inlined constants (CELL_DOTS = 3)
        v = n.value
        if isinstance(v, (str, bytes)) and len(v) > 40:
            v = f"{type(v).__name__}:{len(v)}"
        return ast.copy_location(ast.Constant(value=v), n)

    def visit_arg(self, n):
        n.arg = "_"
        return n

    def visit_Attribute(self, n):
        self.generic_visit(n)
        n.attr = "_"
        return n

    def visit_FunctionDef(self, n):
        self.generic_visit(n)
        n.name = "_"
        n.body = [b for b in n.body if not (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant)
                                            and isinstance(b.value.value, str))] or [ast.Pass()]
        return n

    def visit_ClassDef(self, n):
        self.generic_visit(n)
        n.name = "_"
        n.body = [b for b in n.body if not (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant)
                                            and isinstance(b.value.value, str))] or [ast.Pass()]
        return n


def norm(n):
    import copy
    return ast.unparse(Norm().visit(copy.deepcopy(n)))


rbody = [n for n in RT.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
cbody = [n for n in TREE.body]
rn = [norm(n) for n in rbody]
cn = [norm(n) for n in cbody]


def bare(n):
    """an Assign of a bare constant or builtin: the minifier's hoists (c=True,
    G='big', A=len) and the readable's plain constants (CELL_DOTS = 3)."""
    return isinstance(n, ast.Assign) and (isinstance(n.value, ast.Constant) or (
        isinstance(n.value, ast.Name) and n.value.id in BUILTINS))


def sim(a, b):
    if type(rbody[a]) is not type(cbody[b]):
        return -1.0
    if bare(rbody[a]) or bare(cbody[b]):        # these pair only when identical
        return 1.0 if rn[a] == cn[b] else -1.0
    s = SequenceMatcher(None, rn[a], cn[b], autojunk=False)
    return s.quick_ratio() if max(len(rn[a]), len(cn[b])) > 4000 else s.ratio()


R_, C_ = len(rbody), len(cbody)
GAP = 0.0
dp = [[0.0] * (C_ + 1) for _ in range(R_ + 1)]
bt = [[None] * (C_ + 1) for _ in range(R_ + 1)]
for a in range(1, R_ + 1):
    bt[a][0] = "r"
for b in range(1, C_ + 1):
    bt[0][b] = "c"
SIM = {}
for a in range(1, R_ + 1):
    for b in range(1, C_ + 1):
        s = sim(a - 1, b - 1)
        SIM[a - 1, b - 1] = s
        best = (dp[a - 1][b - 1] + (s - 0.35 if s >= 0 else -9), "m")
        best = max(best, (dp[a - 1][b] + GAP, "r"), (dp[a][b - 1] + GAP, "c"))
        dp[a][b], bt[a][b] = best
pairs, a, b = {}, R_, C_
r_unmatched, c_unmatched = [], []
while a or b:
    m = bt[a][b]
    if m == "m":
        pairs[b - 1] = a - 1
        a, b = a - 1, b - 1
    elif m == "r":
        r_unmatched.append(a - 1)
        a -= 1
    else:
        c_unmatched.append(b - 1)
        b -= 1


def rname(n):
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
        return n.name
    if isinstance(n, ast.Assign):
        return ast.unparse(n.targets[0])
    return ast.unparse(n).splitlines()[0][:40]


cmap = {}   # c top-level index -> (readable name, readable line, sim)
for b, a in pairs.items():
    cmap[b] = (rname(rbody[a]), rbody[a].lineno, round(SIM[a, b], 3), rbody[a])
M3 = MJ["m3"]["map"]
alignment = []
for b, n in enumerate(cbody):
    if b in cmap:
        alignment.append(dict(c=rname(n), c_line=n.lineno, readable=cmap[b][0], r_line=cmap[b][1], sim=cmap[b][2]))
    else:
        alignment.append(dict(c=rname(n), c_line=n.lineno, readable=None))
for u in units:
    top = next(i for i, n in enumerate(cbody) if n is u["node"] or (u["kind"] == "method" and
                                                                  isinstance(n, ast.ClassDef) and n.name == u["cls"]))
    if top in cmap:
        name, line, s, rnode = cmap[top]
        if u["kind"] == "method":
            cm = [m for m in cbody[top].body if isinstance(m, ast.FunctionDef)]
            rm = [m for m in rnode.body if isinstance(m, ast.FunctionDef)]
            assert len(cm) == len(rm), (u["cname"], len(cm), len(rm))
            k = [m.name for m in cm].index(u["node"].name)
            name, line = f"{rnode.name}.{rm[k].name}", rm[k].lineno
            mm = M3.get(rm[k].name)
            u["m3_check"] = (mm == u["node"].name) if mm else ("dunder/unmapped" if rm[k].name.startswith("__") else None)
        u["readable"], u["r_line"], u["sim"] = name, line, s
        u["section"] = section_of(line)
    else:
        u["readable"] = f"(no readable statement: minifier hoist {ast.unparse(u['node'])[:30]})"
        u["r_line"], u["section"] = None, "0. minifier hoists"
for a in alignment:
    print("  align", a, flush=True)
r_inlined = [dict(readable=rname(rbody[a]), r_line=rbody[a].lineno, section=section_of(rbody[a].lineno))
             for a in sorted(r_unmatched)]

# ---- per-unit costs ---------------------------------------------------------------
t = time.time()
bounds = sorted({u["start"] for u in units} | {len(C)})
pre = {x: ib(C[:x]) for x in bounds}
for u in units:
    u["chars"] = u["end"] - u["start"]
    u["in_place"] = pre[u["end"]] - pre[u["start"]]
    u["removal"] = TOTAL - ib(C[:u["start"]] + C[u["end"]:])
print(f"units: {len(units)} in {time.time()-t:.1f} s", flush=True)
assert abs(sum(u["in_place"] for u in units) - TOTAL) < 0.01

# ---- literals ----------------------------------------------------------------------
parents = {}
for p in ast.walk(TREE):
    for ch in ast.iter_child_nodes(p):
        parents[ch] = p


def is_num(n):
    if isinstance(n, ast.Constant):
        return isinstance(n.value, (int, float, complex)) and not isinstance(n.value, bool)
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
        return is_num(n.operand)
    if isinstance(n, (ast.Tuple, ast.List, ast.Set)):
        return len(n.elts) >= 2 and all(is_num(e) for e in n.elts)
    return False


def enclosing_unit(pos):
    return next(u for u in units if u["start"] <= pos < u["end"])


strs, nums = [], []
for n in ast.walk(TREE):
    p = parents.get(n)
    if isinstance(n, ast.JoinedStr) or (isinstance(n, ast.Constant) and isinstance(n.value, (str, bytes))
                                        and not isinstance(p, (ast.JoinedStr, ast.FormattedValue))):
        strs.append(n)
    elif is_num(n) and not is_num(p) and not (isinstance(p, ast.UnaryOp) and is_num(p)):
        nums.append(n)


def lit_cost(n):
    a, z = off(n.lineno, n.col_offset), off(n.end_lineno, n.end_col_offset)
    src = C[a:z].decode()
    u = enclosing_unit(a)
    return dict(src=src, chars=z - a, cost=TOTAL - ib(C[:a] + b"0" + C[z:]), line=n.lineno,
                unit=u["cname"], readable=u["readable"], section=u["section"])


t = time.time()
S_L = sorted((lit_cost(n) for n in strs), key=lambda d: -d["cost"])
N_L = sorted((lit_cost(n) for n in nums), key=lambda d: -d["cost"])
print(f"literals: {len(S_L)} strings, {len(N_L)} numeric in {time.time()-t:.1f} s", flush=True)

# ---- duplication ---------------------------------------------------------------------
t = time.time()
txt = C.decode()
K = 400
sa = sorted(range(len(txt)), key=lambda i: txt[i:i + K])


def lcp(i, j):
    k = 0
    while k < K and i + k < len(txt) and j + k < len(txt) and txt[i + k] == txt[j + k]:
        k += 1
    return k


rep = {}
for x, y in zip(sa, sa[1:]):
    L = lcp(x, y)
    if L >= 24:
        s = txt[x:x + L]
        rep.setdefault(s, set()).update((x, y))
# keep maximal ones: drop s if every occurrence of s lies inside an occurrence of a longer kept string
items = sorted(rep.items(), key=lambda kv: -len(kv[0]))
kept = []
for s, occ in items:
    occ = sorted(occ)
    covered = all(any(o2 <= o and o + len(s) <= o2 + len(s2) for s2, occ2 in kept for o2 in occ2) for o in occ)
    if not covered:
        kept.append((s, occ))
DUP = []
for s, occ in kept:
    cnt = txt.count(s)
    DUP.append(dict(text=s, length=len(s), count=cnt, lines=sorted({txt.count("\n", 0, o) + 1 for o in occ}),
                    units=sorted({enclosing_unit(o)["cname"] for o in occ})))
DUP.sort(key=lambda d: -d["length"] * (d["count"] - 1))
prim = PRIMER.decode()
PM, i = [], 0
while i < len(txt):
    L = 0
    while i + L < len(txt) and txt[i:i + L + 1] in prim:
        L += 1
    if L >= 8:
        PM.append(dict(text=txt[i:i + L], length=L, line=txt.count("\n", 0, i) + 1,
                       unit=enclosing_unit(i)["cname"], in_s2=txt[i:i + L] in prim[:S2]))
        i += L
    else:
        i += 1
print(f"duplication: {len(DUP)} repeats >= 24, {len(PM)} primer matches >= 8 in {time.time()-t:.1f} s", flush=True)

# ---- sections ------------------------------------------------------------------------
sec = {}
for u in units:
    d = sec.setdefault(u["section"], dict(section=u["section"], units=0, chars=0, removal=0.0, in_place=0.0))
    d["units"] += 1
    d["chars"] += u["chars"]
    d["removal"] += u["removal"]
    d["in_place"] += u["in_place"]


def secnum(s):
    return int(s.split(".")[0])


SEC = sorted(sec.values(), key=lambda d: secnum(d["section"]))

# ---- the LDPC table: its information against its price ------------------------------
import math  # noqa: E402
TAB = S_L[0]
assert TAB["readable"] == "LDPC_TABLE" and TAB["chars"] > 4000
hexd = TAB["src"].strip("'")
LDPC = dict(hex_digits=len(hexd), integer_bytes=round(int(hexd, 16).bit_length() / 8, 3),
            info_bytes_pi=round(sum(math.log2(k) for k in range(1, 1857)) / 8, 1),
            info_bytes_rows_shifts=round((10 * 10 + 25 * 3) * (math.log2(29) + 6) / 8, 1),
            literal_cost=round(TAB["cost"], 1), unit_removal=round(next(u["removal"] for u in units
                                                                    if u["readable"] == "LDPC_TABLE"), 1),
            bits_per_hex_digit=round(8 * TAB["cost"] / len(hexd), 3))
LDPC["info_bytes"] = round(LDPC["info_bytes_pi"] + LDPC["info_bytes_rows_shifts"], 1)
LDPC["over_integer"] = round(TAB["cost"] - int(hexd, 16).bit_length() / 8, 1)
print("ldpc table", LDPC, flush=True)

# ---- records -------------------------------------------------------------------------
U = [{k: (round(v, 2) if isinstance(v, float) else v) for k, v in u.items() if k not in ("node",)} for u in units]
rec = dict(
    snapshot=dict(manifest=man, c_py_sha256=sha(C), c_readable_sha256=sha(RD.encode()), primer_sha256=sha(PRIMER),
                  primer="b.py whole (what b.py's tail passes to d as the primer)", primer_bytes=len(PRIMER),
                  s2=S2, orders=ORDERS),
    whole=dict(c_py_bytes=len(C), ideal_bytes=round(TOTAL, 3), exact_bytes=EXACT,
               ideal_bytes_under_s2_prefix=round(TOTAL_S2, 3), exact_bytes_under_s2_prefix=EXACT_S2,
               record_r2_payload_bytes=MJ["primer"]["r2_payload_bytes"],
               scorer_call_ms=round(t_call * 1000, 1), exact_s=round(t_exact, 1)),
    alignment=alignment, readable_without_c_statement=r_inlined,
    units=U, sections=[{k: (round(v, 2) if isinstance(v, float) else v) for k, v in d.items()} for d in SEC],
    strings=[dict(d, cost=round(d["cost"], 2)) for d in S_L],
    numerics=[dict(d, cost=round(d["cost"], 2)) for d in N_L],
    ldpc_table=LDPC, repeats=DUP, primer_matches=PM,
    primer_match_chars=sum(d["length"] for d in PM),
    wall_s=round(time.time() - T0, 1))
(OUT / "costmap.json").write_text(json.dumps(rec, indent=1))


def esc(s, n=60):
    s = s.replace("\\", "\\\\").replace("|", "\\|").replace("\n", "\\n").replace("\t", "\\t")
    return "`" + (s if len(s) <= n else s[:n] + "...") + "`"


md = [f"# c.py cost map ({time.strftime('%Y-%m-%d')})", "",
      f"Snapshot c.py {len(C)} B sha256 {sha(C)[:16]}; c_readable.py sha256 {sha(RD.encode())[:16]}; "
      f"primer b.py whole {len(PRIMER)} B sha256 {sha(PRIMER)[:16]} (s2 = {S2}), orders {ORDERS}.", "",
      f"Whole: ideal {TOTAL:.1f} B, exact (cm2_enc.encode) {EXACT} B (the record's r2_payload_bytes "
      f"{MJ['primer']['r2_payload_bytes']}); under b.py[:s2] alone: ideal {TOTAL_S2:.1f} B, exact {EXACT_S2} B.", "",
      "removal = ideal(c.py) - ideal(c.py without the unit); in place = the unit's own bits where it stands "
      "(sums to the total). Bytes are ideal bytes (bits/8).", "",
      "## Per section", "", "| section | units | chars | removal B | in place B | share (in place) |", "|---|---:|---:|---:|---:|---:|"]
for d in SEC:
    md.append(f"| {d['section']} | {d['units']} | {d['chars']} | {d['removal']:.1f} | {d['in_place']:.1f} | "
              f"{100*d['in_place']/TOTAL:.1f} % |")
md += ["", "## Per unit (c.py order)", "", "| c.py unit | readable | section | chars | removal B | in place B | share | bits/char |",
       "|---|---|---|---:|---:|---:|---:|---:|"]
for u in units:
    md.append(f"| {esc(u['cname'],30)} | {u['readable']} | {u['section'].split('.')[0]} | {u['chars']} | "
              f"{u['removal']:.1f} | {u['in_place']:.1f} | {100*u['in_place']/TOTAL:.1f} % | "
              f"{8*u['in_place']/max(1,u['chars']):.2f} |")
md += ["", "Readable statements with no c.py statement (inlined by the minifier or M1): " +
       ", ".join(f"{d['readable']} (l.{d['r_line']})" for d in r_inlined), ""]
md += ["## The LDPC table", "",
       f"LDPC_TABLE is one hex literal of {LDPC['hex_digits']} digits, an integer of {LDPC['integer_bytes']} B "
       f"(the interleaver's Lehmer code, log2(1856!) = {LDPC['info_bytes_pi']} B, and 175 rows and shifts in "
       f"radix 29 and 64, {LDPC['info_bytes_rows_shifts']} B: {LDPC['info_bytes']} B of information as packed). "
       f"cm2 prices the literal at {LDPC['literal_cost']} B ({LDPC['bits_per_hex_digit']} bits a hex digit, "
       f"4 the information), {LDPC['over_integer']} B over the integer it spells; the statement's removal "
       f"cost {LDPC['unit_removal']} B. The interleaver is a Fisher-Yates draw from a seeded generator "
       "(src/paperholo/ldpc.py _draw_h_blocks: BLAKE2b -> numpy Philox; frozen into "
       "src/holo/core/ldpc/data/r0547.json).", ""]
md += ["## The 30 costliest string literals", "", "| # | literal | chars | cost B | c.py line | readable unit |",
       "|---:|---|---:|---:|---:|---|"]
for k, d in enumerate(S_L[:30], 1):
    md.append(f"| {k} | {esc(d['src'])} | {d['chars']} | {d['cost']:.1f} | {d['line']} | {d['readable']} |")
md += ["", f"All {len(S_L)} string literals: {sum(d['cost'] for d in S_L):.1f} B by the stand-in rule, "
       f"{sum(d['chars'] for d in S_L)} chars.", ""]
md += ["## The 30 costliest numeric and tuple literals", "", "| # | literal | chars | cost B | c.py line | readable unit |",
       "|---:|---|---:|---:|---:|---|"]
for k, d in enumerate(N_L[:30], 1):
    md.append(f"| {k} | {esc(d['src'])} | {d['chars']} | {d['cost']:.1f} | {d['line']} | {d['readable']} |")
md += ["", f"All {len(N_L)} numeric literals: {sum(d['cost'] for d in N_L):.1f} B by the stand-in rule.", ""]
md += ["## Repeated substrings inside c.py (>= 24 chars, maximal)", "",
       "| text | len | count | units |", "|---|---:|---:|---|"]
for d in DUP[:60]:
    md.append(f"| {esc(d['text'],70)} | {d['length']} | {d['count']} | {', '.join(d['units'])[:80]} |")
md += ["", f"{len(DUP)} maximal repeats in all.", "",
       "## c.py text found in the primer (greedy longest match, >= 8 chars)", "",
       f"{len(PM)} matches, {sum(d['length'] for d in PM)} chars of c.py's {len(C)}; "
       f"those >= 12 chars:", "", "| text | len | c.py line | unit | in b.py[:s2] |", "|---|---:|---:|---|---|"]
for d in sorted(PM, key=lambda d: -d["length"]):
    if d["length"] >= 12:
        md.append(f"| {esc(d['text'],70)} | {d['length']} | {d['line']} | {d['unit']} | {d['in_s2']} |")
(OUT / "costmap.md").write_text("\n".join(md) + "\n")
print(f"wall {time.time()-T0:.1f} s", flush=True)
