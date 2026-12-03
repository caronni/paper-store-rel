"""cross_order.py -- does the order of c.py's units matter to its coded size?  One
greedy pass over the SNAPSHOT c.py: each top-level statement (largest first) is
tried at every position where the module still runs (a static check: every global
a statement needs when it executes, through the functions it calls, is bound by an
earlier statement of c.py, by d or b of the prefix, or is a builtin); each method
at every position inside its class.  A move is kept when it saves >= 0.5 B ideal.
The final order is checked with cross_lib.fingerprint.  Writes
build/stage3-revamp/shape/cross_order.json and cross_texts/order.py.
"""
import ast
import builtins
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cross_lib as X  # noqa: E402

C0 = X.C
MIN_GAIN = 0.5
DEBUG = False


def split_top(src):
    lines = src.splitlines(keepends=True)
    tree = ast.parse(src)
    starts = [n.lineno - 1 for n in tree.body] + [len(lines)]
    return ["".join(lines[a:b]) for a, b in zip(starts, starts[1:])]


def join(pieces):
    return "".join(pieces)


def loads(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


def gloads(fn):
    """names a function or class reads from the module (its loads minus its own locals)."""
    if isinstance(fn, ast.ClassDef):
        out = set()
        for m in fn.body:
            if isinstance(m, ast.FunctionDef):
                out |= gloads(m)
        return out
    local = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            local.add(n.id)
        elif isinstance(n, ast.arg):
            local.add(n.arg)
        elif isinstance(n, (ast.FunctionDef, ast.Lambda)) and n is not fn and isinstance(n, ast.FunctionDef):
            local.add(n.name)
    return loads(fn) - local


def binds(node):
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
        return {node.name}
    out = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            out.add(n.id)
    return out


def valid(pieces):
    nodes = [ast.parse(p).body[0] for p in pieces]
    defs = {}
    for n in nodes:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            defs[n.name] = n
    bound = set()
    for n in nodes:
        if not isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            cv = {x.id for c in ast.walk(n) if isinstance(c, ast.comprehension) for x in ast.walk(c.target)
                  if isinstance(x, ast.Name)} | {a.arg for x in ast.walk(n) if isinstance(x, ast.Lambda)
                                                 for a in x.args.args}
            need, seen, todo = set(), set(), list(loads(n) - cv)
            while todo:
                x = todo.pop()
                if x in seen:
                    continue
                seen.add(x)
                need.add(x)
                if x in defs:
                    todo += list(gloads(defs[x]))
            for x in need:
                if x in bound or x in ("d", "b") or (hasattr(builtins, x) and x not in defs):
                    continue
                if x in defs or any(x in binds(m) for m in nodes):
                    if DEBUG:
                        print("needs", x, "at", ast.unparse(n)[:60])
                    return False
        elif isinstance(n, ast.ClassDef):
            for x in loads(ast.Module(body=n.bases, type_ignores=[])):
                if not (x in bound or hasattr(builtins, x)):
                    return False
        bound |= binds(n)
    return True


def main():
    t0 = time.time()
    base = X.ib(C0)
    pieces = split_top(C0)
    assert join(pieces) == C0 and valid(pieces)
    cur, cur_b = pieces, base
    log = []
    order = sorted(range(len(pieces)), key=lambda k: -len(pieces[k]))
    ncall = 0
    for k in order:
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
            if not valid(cand):
                continue
            b = X.ib(join(cand))
            ncall += 1
            if best is None or b < best[0]:
                best = (b, j, cand)
        if best and cur_b - best[0] >= MIN_GAIN:
            log.append(dict(unit=p.split("\n")[0][:50], frm=i, to=best[1], gain_B=round(cur_b - best[0], 2)))
            print("top %-50s %3d -> %3d  %+.2f B" % (p.split("\n")[0][:50], i, best[1], cur_b - best[0]), flush=True)
            cur, cur_b = best[2], best[0]
    top_gain = base - cur_b
    # methods inside each class
    txt = join(cur)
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
            if best and cur_b - best[0] >= MIN_GAIN:
                log.append(dict(unit=cls + "." + p.split("(")[0].strip()[4:], frm=i, to=best[1],
                                gain_B=round(cur_b - best[0], 2)))
                print("meth %s %-30s %2d -> %2d  %+.2f B" % (cls, p.split("\n")[0][:30], i, best[1], cur_b - best[0]),
                      flush=True)
                meth, cur_b = best[2], best[0]
        txt = head + "".join(meth) + tail
    fp0, _ = X.fingerprint(C0)
    fp, _ = X.fingerprint(txt)
    res = dict(base_B=round(base, 2), top_gain_B=round(top_gain, 2), total_gain_B=round(base - cur_b, 2),
               moves=log, scorer_calls=ncall, wall_s=round(time.time() - t0, 1), fingerprint_diff=X.diff(fp0, fp),
               exact_base=X.exact(C0), exact_order=X.exact(txt))
    (X.OUT / "cross_texts").mkdir(exist_ok=True)
    (X.OUT / "cross_texts" / "order.py").write_text(txt)
    (X.OUT / "cross_order.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "moves"}), flush=True)


if __name__ == "__main__":
    main()
