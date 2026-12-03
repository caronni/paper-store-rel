"""judge_stack.py -- the merged candidates stacked on the SNAPSHOT c.py.

  group 1  behaviour identical, no ruling: applied in a fixed order, each step's
           cumulative ideal delta recorded; then the coordinated renames (the
           generator's M2 over equal parameter names) and the unit-order search
           (cross_order's greedy pass, re-run on the stacked text).
  group 2  the rulings, on top of group 1 (before renames and order).
  group 3  the prefix reuse (cb), on top of both.
Exact bytes from cm2_enc.encode for every group total.  Writes
build/stage3-revamp/shape/judge/stack.json and the texts judge/g*.py.

  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/judge_stack.py
"""
import ast
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from judge_lib import X, CR, CM, CO, RV, RT, C0, OUT, rs, rt, rep  # noqa: E402
from judge_singles import coeffs_after_elim  # noqa: E402


def keystream_nomajor_any(t):
    t = rep(t, "def g(C,n,k,t,a,E):A=t;O=AR(C,n<<24|k<<16|A>>8,(A&255)<<24|a>>8,",
            "def g(C,n,k,a,E):O=AR(C,n<<24|k<<16,a>>8,")
    t2, n = re.subn(r"\bg\((h|AS),(\d),(\d),0,", r"g(\1,\2,\3,", t)
    assert n == 4, n
    return t2


def bit_count_after_inline(t):
    t = rep(t, "bin(E.M&AD(D)).count('1')&1", "(E.M&AD(D)).bit_count()&1")
    return rep(t, "bin(M&B).count('1')%2", "(M&B).bit_count()&1")


def gcd_divisors(t):
    t = rep(t, "def AU(C,n):\n\twhile n:C,n=n,C%n\n\treturn C\n", "")
    return rep(t, "AU(B%R,R)==1", "all(B%A for A in range(2,R)if R%A<1)")


def pow2(t):
    return t.replace("4294967295", "2**32-1").replace("16777215", "2**24-1")


def no_walrus(t):
    return rep(t, "F=[A for A in F if(S:=H+A[0]*B+A[1]*E-A[2]).real**2+S.imag**2<(.3*p)**2]",
               "F=[A for A in F for S in[H+A[0]*B+A[1]*E-A[2]]if S.real**2+S.imag**2<(.3*p)**2]")


G1 = [  # (candidate id, step label, function)
    ("scan_lattice_complex", "scan lattice as complex numbers (read_scan set)",
     rs("phase_args", "cos_complex", "frame_as_lat", "argmax_score", "fit_merge", "complex_lattice")),
    ("scan_lattice_complex", "track's filter without the walrus (make_c's names2 refuses NamedExpr)", no_walrus),
    ("aes_round_same_text", "aes_encrypt's round = payload_scramble's text", rt("aes_round_same_text")),
    ("gf2_insert_shared", "one GF(2) insert helper (elim_fn)", CR.elim_fn),
    ("inline_units", "enter+meta_bit, refusal, rollback, coefficients, find_lattice inlined",
     lambda t: rs("inline_find")(coeffs_after_elim(CR.inline_rollback(CR.inline_refusal(CR.inline_enter_metabit(t)))))),
    ("conflict_valueerror", "Conflict -> ValueError", CR.conflict_valueerror),
    ("te_ror", "module ror; TE1..3 in one comprehension", CR.te_ror),
    ("lfsr_mul", "x<<1^P*(x>>k) in _xtime, BCH, lfsr", CR.lfsr_mul),
    ("small_spellings", "bit_count", bit_count_after_inline),
    ("small_spellings", "certify '01'[..], one int", rt("certify_01")),
    ("small_spellings", "keystream's dead 'major'", keystream_nomajor_any),
    ("small_spellings", "gcd by the divisors of SLOTS", gcd_divisors),
    ("small_spellings", "ROT_T folded into ROT_M", CR.rot_merge),
    ("pow2_masks_all", "2**32-1, 2**24-1", pow2),
    ("big_default", "default byte order", CR.big_default),
    ("small_spellings", "hoist c=True -> 1", CR.hoist_true),
    ("small_spellings", "hoist I=.0 -> 0", CR.hoist_zero),
    ("small_spellings", "0x table literal", CR.hex_literal),
]


def renames(src):
    base = X.ib(src)
    cur, cur_b = src, base
    out = {}
    for name in CM.LONG + ("at", "add"):
        best = None
        for L in CM.LETTERS:
            try:
                if name in ("at", "add"):
                    txt = (CM.rename_at if name == "at" else CM.rename_add)(cur, L)
                else:
                    txt = CM.rename_group(cur, name, L)
            except (AssertionError, KeyError, IndexError):
                txt = None
            if txt is None:
                continue
            ast.parse(txt)
            b = X.ib(txt)
            if best is None or b < best[0]:
                best = (b, L, txt)
        if best is None:
            out[name] = None
            continue
        out[name] = dict(letter=best[1], saving_B=round(cur_b - best[0], 2))
        if best[0] < cur_b:
            cur, cur_b = best[2], best[0]
        print("rename %-5s -> %s %+.2f" % (name, best[1], out[name]["saving_B"]), flush=True)
    return cur, round(base - cur_b, 2), out


def order(src):
    base = X.ib(src)
    pieces = CO.split_top(src)
    assert CO.join(pieces) == src and CO.valid(pieces)
    cur, cur_b = pieces, base
    log, ncall = [], 0
    for k in sorted(range(len(pieces)), key=lambda k: -len(pieces[k])):
        p = pieces[k]
        if p not in cur:
            continue
        i = cur.index(p)
        rest = cur[:i] + cur[i + 1:]
        best = None
        for j in range(len(rest) + 1):
            if j == i:
                continue
            cand = rest[:j] + [p] + rest[j:]
            if not CO.valid(cand):
                continue
            b = X.ib(CO.join(cand))
            ncall += 1
            if best is None or b < best[0]:
                best = (b, j, cand)
        if best and cur_b - best[0] >= CO.MIN_GAIN:
            log.append(dict(unit=p.split("\n")[0][:50], frm=i, to=best[1], gain_B=round(cur_b - best[0], 2)))
            cur, cur_b = best[2], best[0]
    txt = CO.join(cur)
    for cls in ("Ae", "Ai", "Aj"):
        tree = ast.parse(txt)
        lines = txt.split("\n")
        cn = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls][0]
        ms = [m for m in cn.body if isinstance(m, ast.FunctionDef)]
        if len(cn.body) != len(ms):
            continue
        a, z = ms[0].lineno - 1, cn.end_lineno
        st = [m.lineno - 1 for m in ms] + [z]
        meth = ["\n".join(lines[st[k]:st[k + 1]]) + "\n" for k in range(len(ms))]
        head, tail = "\n".join(lines[:a]) + "\n", "\n".join(lines[z:])
        assert head + "".join(meth) + tail == txt
        for p in sorted(meth, key=lambda s: -len(s)):
            i = meth.index(p)
            rest = meth[:i] + meth[i + 1:]
            best = None
            for j in range(len(rest) + 1):
                if j == i:
                    continue
                cand = rest[:j] + [p] + rest[j:]
                b = X.ib(head + "".join(cand) + tail)
                ncall += 1
                if best is None or b < best[0]:
                    best = (b, j, cand)
            if best and cur_b - best[0] >= CO.MIN_GAIN:
                log.append(dict(unit=cls + "." + p.split("(")[0].strip()[4:], frm=i, to=best[1],
                                gain_B=round(cur_b - best[0], 2)))
                meth, cur_b = best[2], best[0]
        txt = head + "".join(meth) + tail
    return txt, round(base - cur_b, 2), dict(moves=log, scorer_calls=ncall)


def build_g1():
    t, prev = C0, X.ib(C0)
    steps = []
    for cid, lab, f in G1:
        t = f(t)
        compile(t, "c.py", "exec")
        v = X.ib(t)
        steps.append(dict(id=cid, step=lab, delta_B=round(prev - v, 2), ideal_B=round(v, 2), chars=len(t)))
        print("%-22s %-55s %+7.2f -> %.2f" % (cid, lab, prev - v, v), flush=True)
        prev = v
    return t, steps


def main():
    t0 = time.time()
    res = dict(base_ideal_B=round(X.ib(C0), 2), base_exact_B=8653)
    g1, steps = build_g1()
    (OUT / "g1_pre.py").write_text(g1)
    res["g1_steps"] = steps
    per = {}
    for s in steps:
        per[s["id"]] = round(per.get(s["id"], 0) + s["delta_B"], 2)
    res["g1_in_stack_by_id"] = per
    res["g1_pre"] = dict(ideal_B=round(X.ib(g1), 2), exact_B=X.exact(g1), chars=len(g1))
    print("g1_pre", res["g1_pre"], flush=True)
    g1r, sv, rmap = renames(g1)
    (OUT / "g1_renamed.py").write_text(g1r)
    res["g1_renamed"] = dict(saving_ideal_B=sv, map=rmap, ideal_B=round(X.ib(g1r), 2), exact_B=X.exact(g1r),
                             chars=len(g1r))
    print("g1_renamed", {k: v for k, v in res["g1_renamed"].items() if k != "map"}, flush=True)
    (OUT / "stack.json").write_text(json.dumps(res, indent=1))
    g1o, sv, oinfo = order(g1r)
    (OUT / "g1_ordered.py").write_text(g1o)
    res["g1_ordered"] = dict(saving_ideal_B=sv, ideal_B=round(X.ib(g1o), 2), exact_B=X.exact(g1o), chars=len(g1o),
                             **oinfo)
    print("g1_ordered", {k: v for k, v in res["g1_ordered"].items() if k != "moves"}, flush=True)
    res["wall_s"] = round(time.time() - t0, 1)
    (OUT / "stack.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
