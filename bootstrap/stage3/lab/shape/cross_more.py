"""cross_more.py -- the cross-cutting reader's second harness: coordinated renames of
the parameter names the generator left long (lat, tile, dd, ci, cy, cx, word, key)
and of the methods Scan.at and Volume.add; the generator's M1 alias inlining
re-run on the final text; the combination of the identical-behaviour candidates of
cross.py (ideal and exact bytes, fingerprint).  Writes
build/stage3-revamp/shape/cross_more.json and cross_texts/combo*.py.

  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/cross_more.py [renames|m1|combo]...
"""
import ast
import json
import string
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cross_lib as X  # noqa: E402
import cross as CR  # noqa: E402
from cross_lib import rep  # noqa: E402

C0 = X.C
LONG = ("lat", "tile", "dd", "ci", "cy", "cx", "word", "key")
LETTERS = string.ascii_letters


def fn_nodes(src):
    tree = ast.parse(src)
    b = src.encode()
    lines = b.split(b"\n")
    offs = [0]
    for L in lines:
        offs.append(offs[-1] + len(L) + 1)
    out = []
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.Lambda)):
            s = offs[n.lineno - 1] + n.col_offset
            e = offs[n.end_lineno - 1] + n.end_col_offset
            names = {x.id for x in ast.walk(n) if isinstance(x, ast.Name)} | \
                    {a.arg for x in ast.walk(n) if isinstance(x, ast.arguments)
                     for a in x.args + x.posonlyargs + x.kwonlyargs}
            out.append((s, e, names))
    return out


def fn_names(src, fname):
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.FunctionDef) and n.name == fname:
            return {x.id for x in ast.walk(n) if isinstance(x, ast.Name)} | {a.arg for a in n.args.args}
    return set()


def owner(fns, off):
    """innermost function containing off"""
    best = None
    for s, e, names in fns:
        if s <= off < e and (best is None or e - s < best[1] - best[0]):
            best = (s, e, names)
    return best


def rename_group(src, name, letter):
    if name == "key":   # names2 leaves the use inside AQ's comprehension unattributed: by hand
        if "def AQ(key):" not in src or letter in {x.id for x in ast.walk(ast.parse(src)) if isinstance(x, ast.Name)
                                                   and False} or letter in fn_names(src, "AQ"):
            return None
        s = rep(src, "def AQ(key):", "def AQ(%s):" % letter)
        return rep(s, "int.from_bytes(key[A:A+4]", "int.from_bytes(%s[A:A+4]" % letter)
    sp = X.spans(src)
    keys = [k for k in sp if k[1] == name and k[0] != 0]
    fns = fn_nodes(src)
    for k in keys:
        o = owner(fns, sp[k][0][0])
        if letter in o[2]:
            return None
    allsp = [x for k in keys for x in sp[k]]
    return X.S.subst(src.encode(), allsp, letter.encode()).decode()


def attrs(src):
    return {n.attr for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Attribute)}


def rename_at(src, letter):
    if letter in attrs(src):
        return None
    s = rep(src, "def at(", "def %s(" % letter)
    return s.replace(".at(", ".%s(" % letter)


def rename_add(src, letter):
    if letter in attrs(src):
        return None
    s = rep(src, "def add(B,r,t)", "def %s(B,r,t)" % letter)
    if "A.S.add(" in s:
        return rep(s, "A.S.add(", "A.S.%s(" % letter)
    return rep(s, "E.add(D,X)", "E.%s(D,X)" % letter)


def renames(src, tag, res):
    base = X.ib(src)
    out = {}
    cur, cur_b = src, base
    for name in LONG + ("at", "add"):
        best = None
        tried = 0
        for L in LETTERS:
            if name in ("at", "add"):
                txt = (rename_at if name == "at" else rename_add)(cur, L)
            else:
                txt = rename_group(cur, name, L)
            if txt is None:
                continue
            ast.parse(txt)
            tried += 1
            b = X.ib(txt)
            if best is None or b < best[0]:
                best = (b, L, txt)
        if best is None:
            out[name] = dict(tried=0)
            continue
        fpa, _ = X.fingerprint(cur)
        fpb, _ = X.fingerprint(best[2])
        out[name] = dict(tried=tried, best_letter=best[1], saving_B=round(cur_b - best[0], 2),
                         fingerprint_diff=X.diff(fpa, fpb))
        print("%s %-5s -> %s  %+.2f B (%d letters)" % (tag, name, best[1], cur_b - best[0], tried), flush=True)
        if best[0] < cur_b:
            cur, cur_b = best[2], best[0]
    fp0, _ = X.fingerprint(src)
    fp, _ = X.fingerprint(cur)
    out["_total"] = dict(saving_B=round(base - cur_b, 2), fingerprint_diff=X.diff(fp0, fp))
    print(tag, "renames total %+.2f B, diff %s" % (base - cur_b, sorted(X.diff(fp0, fp))), flush=True)
    res["renames_" + tag] = out
    return cur


def m1(src, tag, res):
    base = X.ib(src)
    out = []
    for lab, txt in X.MI.candidates(src):
        out.append((lab, round(base - X.ib(txt), 2)))
    out.sort(key=lambda r: -r[1])
    print(tag, "M1 singles:", out, flush=True)
    res["m1_" + tag] = out


def combo(src):
    s = CR.elim_fn(src)
    s = rep(s, "\tdef A(B,r):A=(B.K+127)//128;E=int.from_bytes(b''.join(g(h,7,0,0,r,t)for t in range(A)),G);"
            "return int(bin(E|1<<128*A)[3:][::-1],2)&(1<<B.K)-1\n", "")
    s = rep(s, "\t\tif Al(B.C,1<<K if K<B.K else B.A(K),L):",
            "\t\tW=(B.K+127)//128\n\t\tif Al(B.C,1<<K if K<B.K else int(bin(int.from_bytes(b''.join(g(h,7,0,0,K,t)"
            "for t in range(W)),G)|1<<128*W)[3:][::-1],2)&(1<<B.K)-1,L):")
    s = CR.te_ror(s)
    s = CR.lfsr_mul(s)
    s = s.replace("4294967295", "2**32-1").replace("16777215", "2**24-1")
    s = CR.big_default(s)
    s = CR.hoist_true(s)
    s = CR.hoist_zero(s)
    s = CR.inline_enter_metabit(s)
    s = rep(s, "bin(E.M&AD(D)).count('1')&1", "(E.M&AD(D)).bit_count()&1")
    s = rep(s, "bin(M&B).count('1')%2", "(M&B).bit_count()&1")
    s = CR.bits01(s)
    s = CR.point_fn2(s)
    s = CR.rot_merge(s)
    s = CR.inline_refusal(s)
    s = CR.inline_rollback(s)
    s = rep(s, "class k(Exception):0\n", "")
    s = rep(s, "raise k(", "raise ValueError(", 3)
    s = rep(s, "except k as U:", "except ValueError as U:")
    s = CR.inline_find_lattice(s)
    s = CR.gcd_factors(s)
    s = CR.hex_literal(s)
    s = CR.for_unparen(s)
    return s


def main():
    modes = sys.argv[1:] or ["renames", "m1", "combo"]
    p = X.OUT / "cross_more.json"
    res = json.loads(p.read_text()) if p.exists() else {}
    base = X.ib(C0)
    (X.OUT / "cross_texts").mkdir(exist_ok=True)
    if "renames" in modes:
        renames(C0, "base", res)
    if "m1" in modes:
        m1(C0, "base", res)
    if "combo" in modes:
        t0 = time.time()
        s = combo(C0)
        ast.parse(s)
        b1 = X.ib(s)
        fp0, _ = X.fingerprint(C0)
        fp, _ = X.fingerprint(s)
        r = dict(ideal_B=round(b1, 2), saving_B=round(base - b1, 2), chars=len(s),
                 fingerprint_diff=X.diff(fp0, fp))
        print("combo %+.2f B, %d chars, diff %s" % (base - b1, len(s), sorted(r["fingerprint_diff"])), flush=True)
        (X.OUT / "cross_texts" / "combo.py").write_text(s)
        m1(s, "combo", res)
        s2 = renames(s, "combo", res)
        b2 = X.ib(s2)
        (X.OUT / "cross_texts" / "combo_renamed.py").write_text(s2)
        e0 = X.exact(C0)
        e2 = X.exact(s2)
        fp2, _ = X.fingerprint(s2)
        r.update(renamed_ideal_B=round(b2, 2), renamed_saving_B=round(base - b2, 2), renamed_chars=len(s2),
                 exact_base=e0, exact_combo_renamed=e2, exact_saving=e0 - e2,
                 renamed_fingerprint_diff=X.diff(fp0, fp2), bench_base=round(X.bench(C0), 4),
                 bench_combo=round(X.bench(s2), 4), wall_s=round(time.time() - t0, 1))
        print("combo+renames %+.2f B ideal; exact %d -> %d (%+d); bench %.3f -> %.3f s" % (
            base - b2, e0, e2, e0 - e2, r["bench_base"], r["bench_combo"]), flush=True)
        res["combo"] = r
    p.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
