"""seeds.py (2026-11-06) -- a past c.py's letters carried onto the current M1 form.

make_c.py's pipeline restarted from the minifier's letters on every run; this
module lets it start from any past configuration instead (the tree's c.py, the
seeds of stage3/seeds/).  transfer(cur, seed, pool, inherited) takes CUR, the
current M1 form (the minified source after M0 and M1), and SEED, a past c.py:
the same program, possibly of an older source, with other alias inlines and
other letters.  -> (text, report).

The alignment:
  - scopes (def, class, lambda, comprehension; names2's creation order) by a
    rename-invariant fingerprint, the ast dump of the scope's node with every
    binding numbered by first occurrence, every module alias (a module line
    X=builtin or X=constant, bound once: what M1 may inline) written as its
    value, builtins and keyword names kept, own attributes numbered, constants
    kept.  Equal fingerprints match in order, a scope inside a matched parent
    first among the children of the parent's partner; unmatched scopes keep
    their current names;
  - within matched scopes, the scope's bindings by order of first occurrence;
  - module scope: defs and classes by their scope's match, aliases by their
    value (in order among equal values), the rest by order of first
    occurrence among what is left, defs, classes and other bindings apart;
  - attributes and method names: by order of first occurrence within every
    matched scope pair, kept only where all pairs agree and the map stays a
    bijection (make_c.attr_build, M3's primitive, applies them).
A seed letter is taken only when it is a letter of POOL and not an inherited
name; the renames go through fresh temporary names first (names2.rename), so no
transient collision breaks a sound target assignment; whatever names2
refuses is skipped and recorded (it keeps its current name, or, where a
transferred letter took that, the first sound free one: displaced).  The proof:
make_c.rename_equivalent(cur, out, with_map=True).
"""
from __future__ import annotations

import ast
import hashlib
import importlib.util
import string
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ev  # noqa: E402
import names2 as nm  # noqa: E402

MAKE_C = Path(__file__).resolve().parent.parent / "make_c.py"
Binding = tuple  # (scope number, name) or ('builtin', name), names2's key
COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
SKIP_FIELDS = ("type_comment", "kind", "type_params")


def make_c() -> Any:
    """make_c.py as a module: the running one when it is __main__, else loaded once."""
    for m in (sys.modules.get("__main__"), sys.modules.get("make_c")):
        f = getattr(m, "__file__", None)
        if f and Path(f).resolve() == MAKE_C:
            return m
    spec = importlib.util.spec_from_file_location("make_c", MAKE_C)
    m = importlib.util.module_from_spec(spec)
    sys.modules["make_c"] = m
    spec.loader.exec_module(m)
    return m


def scope_nodes(tree: ast.Module) -> list[tuple[ast.AST, str, int | None]]:
    """[(node, kind, parent scope number)] in names2.bindings' creation order
    (its visit, replayed), so index n is names2's scope n."""
    out: list[tuple[ast.AST, str, int | None]] = [(tree, "module", None)]

    def new(node: ast.AST, kind: str, parent: int) -> int:
        out.append((node, kind, parent))
        return len(out) - 1

    def visit(node: ast.AST, sc: int) -> None:
        if isinstance(node, ast.FunctionDef):
            for d in node.decorator_list + node.args.defaults + [k for k in node.args.kw_defaults if k]:
                visit(d, sc)
            fs = new(node, "def", sc)
            for st in node.body:
                visit(st, fs)
            return
        if isinstance(node, ast.ClassDef):
            for d in node.decorator_list + node.bases + [k.value for k in node.keywords]:
                visit(d, sc)
            cs = new(node, "class", sc)
            for st in node.body:
                visit(st, cs)
            return
        if isinstance(node, ast.Lambda):
            for d in node.args.defaults:
                visit(d, sc)
            visit(node.body, new(node, "lambda", sc))
            return
        if isinstance(node, COMPS):
            gens = node.generators
            visit(gens[0].iter, sc)
            cs = new(node, "comp", sc)
            for k, g in enumerate(gens):
                if k:
                    visit(g.iter, cs)
                visit(g.target, cs)
                for c in g.ifs:
                    visit(c, cs)
            if isinstance(node, ast.DictComp):
                visit(node.key, cs)
                visit(node.value, cs)
            else:
                visit(node.elt, cs)
            return
        if isinstance(node, (ast.Nonlocal, ast.Name)):
            return
        for ch in ast.iter_child_nodes(node):
            visit(ch, sc)

    for st in tree.body:
        visit(st, 0)
    return out


class Text:
    """One program's names2 resolution, scopes, aliases, own attributes and
    per-scope fingerprints."""

    def __init__(self, src: str, battrs: set[str], own_attrs: Callable[[ast.AST, set[str]], set[str]]):
        self.src = src
        self.occ, self.frozen, self.kws = nm.bindings(src)
        self.tree: ast.Module = nm._ROOT[0]
        self.scopes = scope_nodes(self.tree)
        self.of: dict[tuple[int, str, str], Binding] = {}
        self.first: dict[Binding, int] = {}
        self.kind: dict[Binding, str] = {}
        self.arg_names: set[Binding] = set()
        stores: dict[Binding, int] = defaultdict(int)
        for i, (node, kind, name, b) in enumerate(self.occ):
            self.of[(id(node), kind, name)] = b
            if b[0] == "builtin":
                continue
            self.first.setdefault(b, i)
            if kind == "arg":
                self.arg_names.add(b)
            if kind != "name" or isinstance(node.ctx, ast.Store):
                stores[b] += 1
                self.kind.setdefault(b, kind)
        for node, kind, name, b in self.occ:          # names2's scope numbering == the replayed one
            if kind == "arg" and b[0] != "builtin":
                sn = self.scopes[b[0]][0]
                a = sn.args
                assert any(x is node for x in a.posonlyargs + a.args + a.kwonlyargs), ("scope replay", name, b)
        self.own = own_attrs(self.tree, battrs)
        self.aliases: dict[Binding, ast.AST] = {}     # module alias -> its value node
        for st in self.tree.body:
            if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                b = self.of[(id(st.targets[0]), "name", st.targets[0].id)]
                v = st.value
                if stores[b] != 1:
                    continue
                if isinstance(v, ast.Name) and self.of[(id(v), "name", v.id)][0] == "builtin" \
                        or isinstance(v, ast.Constant):
                    self.aliases[b] = v
        self.alias_key = {b: self.canon(v, {}, {}) for b, v in self.aliases.items()}
        self.fp: list[str] = []
        self.order: list[list[Binding]] = []          # the scope's own bindings by first occurrence
        self.attr_order: list[list[str]] = []         # own attributes in the subtree by first occurrence
        for n, (node, kind, parent) in enumerate(self.scopes):
            if n == 0:
                self.fp.append("")
                self.order.append(sorted((b for b in self.first if b[0] == 0), key=self.first.get))
                self.attr_order.append([])
                continue
            num: dict[Binding, int] = {}
            attrs: dict[str, int] = {}
            self.fp.append(self.canon(node, num, attrs))
            self.order.append([b for b in num if b[0] == n])
            self.attr_order.append(list(attrs))

    def tok(self, b: Binding, name: str, num: dict[Binding, int], attrs: dict[str, int]) -> str:
        if b[0] == "builtin":
            return "B:" + name
        if b in self.frozen:                          # a class-body name: an attribute when own
            return self.atok(name, attrs) if name in self.own else "F:" + name
        if b in self.aliases:
            return "K" + self.alias_key[b]
        return "V%d" % num.setdefault(b, len(num))

    def atok(self, a: str, attrs: dict[str, int]) -> str:
        return "A%d" % attrs.setdefault(a, len(attrs)) if a in self.own else "L:" + a

    def canon(self, node: ast.AST, num: dict[Binding, int], attrs: dict[str, int]) -> str:
        out: list[str] = []
        self._canon(node, num, attrs, out)
        return "".join(out)

    def _canon(self, node: ast.AST, num: dict[Binding, int], attrs: dict[str, int], out: list[str]) -> None:
        if isinstance(node, ast.Name):
            b = self.of[(id(node), "name", node.id)]
            if b in self.aliases and isinstance(node.ctx, ast.Load):
                self._canon(self.aliases[b], num, attrs, out)     # as the inlined form spells it
                return
            out.append(f"(Name {self.tok(b, node.id, num, attrs)} {type(node.ctx).__name__})")
            return
        if isinstance(node, ast.Constant):
            out.append(f"(C {type(node.value).__name__} {node.value!r})")
            return
        out.append("(" + type(node).__name__)
        for f, v in ast.iter_fields(node):
            if f in SKIP_FIELDS:
                continue
            if isinstance(node, ast.arg) and f == "arg":
                out.append(" " + self.tok(self.of[(id(node), "arg", v)], v, num, attrs))
            elif isinstance(node, (ast.FunctionDef, ast.ClassDef)) and f == "name":
                k = "def" if isinstance(node, ast.FunctionDef) else "class"
                out.append(" " + self.tok(self.of[(id(node), k, v)], v, num, attrs))
            elif isinstance(node, ast.ExceptHandler) and f == "name" and v:
                out.append(" " + self.tok(self.of[(id(node), "except", v)], v, num, attrs))
            elif isinstance(node, ast.Nonlocal) and f == "names":
                out.append(" " + ",".join(self.tok(self.of[(id(node), "nonlocal", x)], x, num, attrs) for x in v))
            elif isinstance(node, ast.Attribute) and f == "attr":
                out.append(" " + self.atok(v, attrs))
            elif isinstance(v, ast.AST):
                out.append(" ")
                self._canon(v, num, attrs, out)
            elif isinstance(v, list):
                out.append(" [")
                for x in v:
                    if isinstance(x, ast.AST):
                        self._canon(x, num, attrs, out)
                    else:
                        out.append(repr(x))
                    out.append(",")
                out.append("]")
            else:
                out.append(" " + repr(v))
        out.append(")")


def match_scopes(a: Text, b: Text) -> dict[int, int]:
    """cur scope -> seed scope: equal fingerprints in order, a scope whose
    parent is matched first among the children of the parent's partner, then
    among the seed scopes whose parent is unmatched, then any."""
    by_fp: dict[str, list[int]] = defaultdict(list)
    for n in range(1, len(b.scopes)):
        by_fp[b.fp[n]].append(n)
    match, used = {0: 0}, {0}
    for n in range(1, len(a.scopes)):
        cands = [t for t in by_fp.get(a.fp[n], ()) if t not in used]
        if not cands:
            continue
        p = match.get(a.scopes[n][2])
        seed_matched = set(match.values())
        pick = next((t for t in cands if p is not None and b.scopes[t][2] == p), None)
        if pick is None:
            pick = next((t for t in cands if b.scopes[t][2] not in seed_matched), cands[0])
        match[n] = pick
        used.add(pick)
    return match


def pair_bindings(a: Text, b: Text, match: dict[int, int]) -> tuple[list[tuple[Binding, Binding]], dict]:
    """[(cur binding, seed binding)] and the counts by rule."""
    pairs: list[tuple[Binding, Binding]] = []
    rec = dict(scope_pairs=0, scope_count_mismatch=0, module_defs=0, module_aliases=0, module_rest=0)
    for n, t in match.items():
        if n == 0:
            continue
        x, y = a.order[n], b.order[t]
        if a.scopes[n][1] == "class":                 # class bodies: frozen, the attributes' business
            continue
        if len(x) != len(y):
            rec["scope_count_mismatch"] += 1
            continue
        rec["scope_pairs"] += 1
        pairs += list(zip(x, y))
    # module scope
    done_a, done_b = set(), set()
    for n, t in match.items():
        node, kind, parent = a.scopes[n]
        if n == 0 or parent != 0 or kind not in ("def", "class"):
            continue
        u = b.scopes[t][0]
        ba, bb = a.of[(id(node), kind, node.name)], b.of[(id(u), kind, u.name)]
        pairs.append((ba, bb))
        done_a.add(ba)
        done_b.add(bb)
        rec["module_defs"] += 1
    by_val: dict[str, list[Binding]] = defaultdict(list)
    for v in sorted(b.aliases, key=b.first.get):
        by_val[b.alias_key[v]].append(v)
    for v in sorted(a.aliases, key=a.first.get):
        q = by_val.get(a.alias_key[v])
        if q:
            w = q.pop(0)
            pairs.append((v, w))
            done_a.add(v)
            done_b.add(w)
            rec["module_aliases"] += 1
    for k in ("def", "class", "other"):
        def rest(T: Text, done: set) -> list[Binding]:
            return [x for x in T.order[0] if x not in done and x not in T.aliases
                    and (T.kind.get(x) if T.kind.get(x) in ("def", "class") else "other") == k]
        for p in zip(rest(a, done_a), rest(b, done_b)):
            pairs.append(p)
            rec["module_rest"] += 1
    return pairs, rec


def pair_attrs(a: Text, b: Text, match: dict[int, int]) -> tuple[dict[str, str], list[str], int]:
    """{cur attribute: seed attribute} where every matched scope pair agrees,
    the conflicts, and how many of cur's own attributes were paired at all."""
    fwd: dict[str, set[str]] = defaultdict(set)
    for n, t in match.items():
        x, y = a.attr_order[n], b.attr_order[t]
        if n == 0 or len(x) != len(y):
            continue
        for u, v in zip(x, y):
            fwd[u].add(v)
    m = {u: next(iter(v)) for u, v in fwd.items() if len(v) == 1}
    bad = sorted(u for u, v in fwd.items() if len(v) > 1)
    back: dict[str, list[str]] = defaultdict(list)
    for u, v in m.items():
        back[v].append(u)
    for v, us in back.items():
        if len(us) > 1:
            for u in us:
                m.pop(u)
                bad.append(u)
    return m, sorted(bad), len(fwd)


def fresh_names(src: str, n: int, stem: str) -> list[str]:
    """N identifiers that occur nowhere in src (as a word)."""
    words = _idents(src)
    out, i = [], 0
    while len(out) < n:
        c = f"{stem}{i}q"
        if c not in words:
            out.append(c)
        i += 1
    return out


def _idents(src: str) -> set[str]:
    out = set()
    for x in ast.walk(ast.parse(src)):
        for f in ("id", "arg", "name", "attr"):
            v = getattr(x, f, None)
            if isinstance(v, str):
                out.add(v)
    return out


def blame(src: str, m: dict[Binding, str]) -> tuple[str | None, set[Binding]]:
    """names2.rename's edit and re-resolution of M, the refusals named: ->
    (the text, set()) when every occurrence re-resolves as M says, else
    (None, the bindings of M on either side of a refused resolution)."""
    occ, frozen, kws = nm.bindings(src)
    lines = src.encode().split(b"\n")
    edits: dict[int, list[tuple[int, int, bytes]]] = {}
    for (node, kind, name, b), (ln, c0, c1) in zip(occ, nm._spans(lines, occ)):
        if b in m and m[b] != name:
            assert b[0] != "builtin" and b not in frozen, b
            edits.setdefault(ln, []).append((c0, c1, m[b].encode()))
    for ln, es in edits.items():
        t = lines[ln - 1]
        for c0, c1, new in sorted(es, reverse=True):
            t = t[:c0] + new + t[c1:]
        lines[ln - 1] = t
    out = b"\n".join(lines).decode()
    try:
        new = nm.bindings(out)[0]
    except SyntaxError:
        return None, set(m)
    if len(new) != len(occ):
        return None, set(m)
    final: dict[Binding, Binding] = {}               # the binding a final key belongs to
    for _, _, _, b0 in occ:
        if b0[0] != "builtin":
            final.setdefault((b0[0], m.get(b0, b0[1])), b0)
    bad: set[Binding] = set()
    back: dict[Binding, Binding] = {}
    for (_, k0, _, b0), (_, k1, _, b1) in zip(occ, new):
        want = b0 if b0[0] == "builtin" else (b0[0], m.get(b0, b0[1]))
        if k0 != k1 or b1 != want:
            bad |= {b0, final.get(b1)}
        if back.setdefault(b1, b0) != b0:
            bad |= {b0, back[b1]}
    if not bad:
        return out, set()
    bad &= set(m)
    return None, bad or set(m)


def apply_names(src: str, want: dict[Binding, str], pool: Sequence[str]) -> tuple[str, dict[str, str], dict[str, str]]:
    """names2.rename of WANT: the whole map at once when it is sound.  Else
    every binding of WANT to a fresh name first (so no binding's current name
    stands in the way of another's target), then the targets as one map with
    the bindings on either side of a refused resolution taken out until the
    rest is sound (blame), those given their targets back one at a time while
    any is accepted, then the rest at once (a swap); a binding still refused
    goes back to its name, or, if that is now taken, to the first name of the
    pool (then of its two-letter names) that is sound for it, those absent
    from the binding's scope tried first (recorded as displaced).
    -> (text, skipped {'scope:name': why}, displaced {'scope:name': new name})."""
    if not want:
        return src, {}, {}
    if blame(src, want)[0] is not None:
        return nm.rename(src, want), {}, {}
    tmp = dict(zip(want, fresh_names(src, len(want), "tq")))
    key = {b: (b[0], tmp[b]) for b in want}
    cur = nm.rename(src, {b: tmp[b] for b in want})
    m = {key[b]: want[b] for b in want}
    while m:
        txt, bad = blame(cur, m)
        if txt is not None:
            break
        for k in bad:
            m.pop(k)
    if m:
        cur = nm.rename(cur, m)                      # names2's own proof of the kept map
    rest = [b for b in want if key[b] not in m]
    moved = True
    while moved and rest:
        moved = False
        for b in list(rest):
            try:
                cur = nm.rename(cur, {key[b]: want[b]})
            except (nm.Unsound, SyntaxError):
                continue
            rest.remove(b)
            moved = True
    if len(rest) > 1:
        try:
            cur = nm.rename(cur, {key[b]: want[b] for b in rest})
            rest = []
        except (nm.Unsound, SyntaxError):
            pass
    skipped: dict[str, str] = {}
    for b in rest:
        try:
            nm.rename(cur, {key[b]: want[b]})
            skipped[f"{b[0]}:{b[1]}"] = f"{want[b]}: refused with the others"
        except (nm.Unsound, SyntaxError) as e:
            skipped[f"{b[0]}:{b[1]}"] = f"{want[b]}: {e}"
    displaced: dict[str, str] = {}
    try:                                              # every refused binding back to its name at once
        cur = nm.rename(cur, {key[b]: b[1] for b in rest})
        rest = []
    except (nm.Unsound, SyntaxError):
        pass
    for b in rest:
        tree = ast.parse(cur)                         # names2's scope b[0], replayed: its identifiers
        taken = _idents(ast.unparse(scope_nodes(tree)[b[0]][0])) if b[0] else _idents(cur)
        free = [x for x in list(pool) + [x + y for x in pool for y in pool] if x not in taken]
        for c in [b[1]] + free:
            try:
                cur = nm.rename(cur, {key[b]: c})
            except (nm.Unsound, SyntaxError):
                continue
            if c != b[1]:
                displaced[f"{b[0]}:{b[1]}"] = c
            break
        else:
            raise AssertionError(f"no name is sound for {b}")
    return cur, skipped, displaced


def apply_attrs(src: str, amap: dict[str, str], attr_build: Callable[[str, str, str], str]) -> str:
    """Every attribute of AMAP to a fresh name, then to its target (attr_build)."""
    tmp = dict(zip(amap, fresh_names(src, len(amap), "ta")))
    cur = src
    for a in amap:
        cur = attr_build(cur, a, tmp[a])
    for a, t in amap.items():
        cur = attr_build(cur, tmp[a], t)
    return cur


def sha(t: str | bytes) -> str:
    return hashlib.sha256(t.encode() if isinstance(t, str) else t).hexdigest()


def transfer(cur: str, seed: str, pool: Sequence[str], inherited: Sequence[str], primer: bytes | None = None,
             orders: tuple[int, ...] | None = None, maxbytes: int = 48000) -> tuple[str, dict]:
    """SEED's letters on CUR (the module docstring's alignment).  -> (text,
    report); the report counts scopes, bindings and attributes matched,
    transferred, kept and skipped, and with PRIMER the full ideal bits of CUR
    and the text (ev.Handle at ORDERS, which PRIMER requires: ev has no default
    tuple since 2026-11-08, card 15; it was ev.ORD before)."""
    assert primer is None or orders is not None, 'transfer: a PRIMER is priced at an explicit ORDERS tuple'

    mc = make_c()
    battrs = mc.builtin_attrs()
    a, b = Text(cur, battrs, mc.own_attrs), Text(seed, battrs, mc.own_attrs)
    match = match_scopes(a, b)
    pairs, prec = pair_bindings(a, b, match)
    pool_ok = set(pool) - set(inherited)
    total = set(nm.table(cur))
    want: dict[Binding, str] = {}
    same, skipped = 0, {}
    seen: set[Binding] = set()
    for x, y in pairs:
        if x in seen or x not in total:
            continue
        seen.add(x)
        t = y[1]
        if t == x[1]:
            same += 1
        elif t not in pool_ok:
            skipped[f"{x[0]}:{x[1]}"] = f"{t}: not a letter of the pool"
        elif x in a.arg_names and (x[1] in a.kws or t in a.kws):
            skipped[f"{x[0]}:{x[1]}"] = f"{t}: a keyword argument"
        else:
            want[x] = t
    out, refused, displaced = apply_names(cur, want, [c for c in pool if c in pool_ok])
    skipped.update(refused)
    # attributes
    amap, conflicts, apaired = pair_attrs(a, b, match)
    used = {n.attr for n in ast.walk(ast.parse(out)) if isinstance(n, ast.Attribute)} | {
        st.name for n in ast.walk(ast.parse(out)) if isinstance(n, ast.ClassDef) for st in n.body
        if isinstance(st, ast.FunctionDef)}
    askip: dict[str, str] = {u: "the matched scopes disagree" for u in conflicts}
    asame = sum(1 for u, v in amap.items() if u == v)
    amap = {u: v for u, v in amap.items() if u != v}
    for u, v in list(amap.items()):
        if v not in pool_ok or v in battrs:
            askip[u] = f"{v}: not a letter of the pool, or a builtin type's attribute"
            amap.pop(u)
    while True:                                       # the final attribute names a bijection
        keep = used - set(amap)
        bad = [u for u, v in amap.items() if v in keep]
        if not bad:
            break
        for u in bad:
            askip[u] = f"{amap.pop(u)}: taken by an attribute that stays"
    out = apply_attrs(out, amap, mc.attr_build)
    e = mc.rename_equivalent(cur, out, with_map=True)
    assert e["renamed_attributes"] == amap, ("the attribute map", e["renamed_attributes"], amap)
    ob, _ = mc.inherited_bindings(out, tuple(inherited))
    assert not ob, ("an inherited name bound", ob)
    matched = sum(1 for n in match if n)
    rep = dict(
        scopes=dict(cur=len(a.scopes) - 1, seed=len(b.scopes) - 1, matched=matched,
                    unmatched=len(a.scopes) - 1 - matched, **prec),
        bindings=dict(total=len(total), matched=len(seen), transferred=len(want) - len(refused), same=same,
                      kept=len(total) - len(seen), skipped=len(skipped), displaced=len(displaced),
                      transferred_or_same_fraction=round((len(want) - len(refused) + same) / len(total), 4),
                      skips=skipped, displacements=displaced),
        attributes=dict(own=len(a.own), matched=apaired, transferred=len(amap), same=asame,
                        kept=len(a.own) - apaired, skipped=len(askip), skips=askip),
        equivalence=dict(bindings=e["bindings"], renamed_bindings=e["renamed_bindings"],
                         renamed_attributes=len(e["renamed_attributes"])),
        cur=dict(bytes=len(cur.encode()), sha256=sha(cur)), seed=dict(bytes=len(seed.encode()), sha256=sha(seed)),
        out=dict(bytes=len(out.encode()), sha256=sha(out)))
    if primer is not None:
        h = ev.Handle(maxbytes, orders)
        rep["cur"]["bits"] = h.bits(cur, primer)
        rep["out"]["bits"] = h.bits(out, primer)
    return out, rep
