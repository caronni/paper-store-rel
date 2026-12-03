"""intkinds.py -- which expressions of a typed text are ints, by construction
(2026-11-07, for rewrites.py's order families assoc, sub, minmax, iter).

The families reorder operands, arguments or elements, which is exact only
where the values are ints: int + and * and & | ^ are commutative and
associative, and equal ints are interchangeable as min/max ties.  A float
(rounding) or a sequence (bytes * a * h != bytes * (h * a) for a, h < 0) breaks
it.  This module proves int-ness from the text alone.

Precondition (program_ok): the text makes no float or complex at all -- no
true division (/ or /=), no float or complex literal, a ** only with a
non-negative int literal exponent, no reference at all (a call, or the name
passed as a value: map(float, ...), g = round) to float, complex, round,
memoryview, eval, exec, compile, getattr, setattr, __import__, globals,
locals, vars or type, pow only as the callee of a three-argument call, no
dunder name or attribute, no class or lambda, and no free name but builtins
and TRUSTED_FREE (the reader's d, a.py's int-only decoder, and S2, baked as
digits).  Then every number the program computes is an int or a bool, and the builtin
types that remain support the operators as follows: unary - + ~, //, << and
>> only numbers; + and - with one number operand only numbers; & | ^ with one
number operand only numbers; % with a number left operand only numbers;
min/max compare only within one class (numbers, sequences of one type, sets),
so with one number argument a run that returns compared numbers only.

A kind is 'int' (the value is an int and not a bool, or the evaluation
raises), 'bool', 'num' (an int or a bool: the two compare and add alike, but
min(True, 1) is True and min(1, True) is 1, so a min/max tie between them is
not interchangeable where the result is kept as it is), ('tuple',
kinds) for a tuple of known length, ('list', k) or ('dict', k) for a
container whose elements (values) are k, or None (unknown).  Names get the
greatest fixed point over their binding sites (names2's scope-exact
bindings): every site that stores into a binding stores a value of its kind
(an Assign value, a tuple unpacking of a tuple of known kinds, an AugAssign
of the binding's own kind, a for or comprehension target over range(), a
tuple or list literal or a list of known element kind); a parameter, an
except name, a with target is unknown.  A container kind is given only to a
binding that never escapes (every load is the value of a subscript, the
argument of len, the right of `in`, or the iterable of a for), so no alias
can store a non-int into it; its element stores (z[i] = v, z[i] op= v) are
sites too; a component of a tuple, list or dict is never given a container
kind (inner()), so no container kind reaches a second name through one, and
a chained assignment (a = b = [...], also into unpacking targets) gives no
target a container kind: its targets are aliases of one object.  A user function that is bound once, by its def, has no yield
and ends in a return, returns the meet of its returns' kinds (int or tuples
of int only).  Builtins are names names2 resolves as free (a rebound len is
not len).

  K = Kinds(src); K.ok; K.kind(node) for a node of K.tree; K.is_num(node), K.is_int(node)"""
from __future__ import annotations

import ast
import builtins

import names2 as nm

INT = 'int'
BOOL = 'bool'
NUM = 'num'                                  # an int or a bool
TOP = 'top'                                  # the fixed point's optimistic start
Kind = object                                # INT | BOOL | NUM | TOP | ('tuple', tuple) | ('list', k) | ('dict', k) | None
NUMS = (INT, BOOL, NUM)

INT_BUILTINS = {'len', 'ord', 'int', 'abs', 'hash'}
INT_METHODS = {'bit_length', 'find', 'rfind', 'index', 'rindex', 'count'}
FLOAT_NAMES = {'float', 'complex', 'round', 'memoryview', 'eval', 'exec', 'compile', 'getattr', 'setattr',
               '__import__', 'globals', 'locals', 'vars', 'type'}
TRUSTED_FREE = ('d', 'S2')                   # the reader's free names: a.py's decoder (ints only), the baked S2


def meet(a: Kind, b: Kind) -> Kind:
    if a == TOP: return b
    if b == TOP: return a
    if a == b: return a
    if a in NUMS and b in NUMS: return NUM
    if isinstance(a, tuple) and isinstance(b, tuple) and a[0] == b[0]:
        if a[0] == 'tuple':
            if len(a[1]) != len(b[1]): return None
            return ('tuple', tuple(meet(x, y) for x, y in zip(a[1], b[1])))
        return (a[0], meet(a[1], b[1]))
    return None


def intish(k: Kind) -> bool:
    """a number (int or bool), or TOP in the optimistic start."""
    return k in NUMS or k == TOP


def strict(k: Kind) -> bool:
    """an int, not a bool (or TOP in the optimistic start)."""
    return k == INT or k == TOP


def int_valued(k: Kind, top: bool = False) -> bool:
    """k is an int (not a bool), or a tuple whose components are int_valued (equal values interchangeable);
    top: TOP counts as one (the fixed point's optimistic start)."""
    if k == INT or top and k == TOP: return True
    return isinstance(k, tuple) and k[0] == 'tuple' and all(int_valued(x, top) for x in k[1])


def num_valued(k: Kind, top: bool = False) -> bool:
    """k is a number (int or bool), or a tuple whose components are num_valued."""
    if k in NUMS or top and k == TOP: return True
    return isinstance(k, tuple) and k[0] == 'tuple' and all(num_valued(x, top) for x in k[1])


def _settle(k: Kind) -> Kind:
    """TOP (never stored) -> None, inside containers too."""
    if k == TOP: return None
    if isinstance(k, tuple):
        if k[0] == 'tuple': return ('tuple', tuple(_settle(x) for x in k[1]))
        return (k[0], _settle(k[1]))
    return k


class Kinds:
    def __init__(s, src: str, trusted_free: tuple[str, ...] = TRUSTED_FREE) -> None:
        s.trusted_free = set(trusted_free)
        occ, frozen, _ = nm.bindings(src)
        s.tree: ast.Module = nm._ROOT[0]
        s.par: dict[int, ast.AST] = {}
        for p in ast.walk(s.tree):
            for c in ast.iter_child_nodes(p):
                s.par[id(c)] = p
        s.res: dict[int, tuple] = {}          # id(Name node) -> binding
        s.sites: dict[tuple, list] = {}       # binding -> store sites
        s.elems: dict[tuple, list] = {}       # binding -> element store sites
        s.loads: dict[tuple, list] = {}
        s.defs: dict[tuple, ast.FunctionDef] = {}
        for node, kind, name, b in occ:
            if kind == 'name':
                s.res[id(node)] = b
                if isinstance(node.ctx, ast.Load): s.loads.setdefault(b, []).append(node)
                else: s.sites.setdefault(b, []).append(s._site(node))
            elif kind == 'def':
                s.defs[b] = node
                s.sites.setdefault(b, []).append(('def',))
            elif kind in ('arg', 'except', 'class'):
                s.sites.setdefault(b, []).append(('unknown',))
        for x in ast.walk(s.tree):
            if isinstance(x, ast.Subscript) and isinstance(x.ctx, ast.Store) and isinstance(x.value, ast.Name) \
                    and id(x.value) in s.res:
                p = s.par[id(x)]
                if isinstance(p, ast.Assign) and x in p.targets: st = ('elem', p)
                elif isinstance(p, ast.AugAssign) and p.target is x: st = ('elem-aug', p)
                else: st = ('unknown',)
                s.elems.setdefault(s.res[id(x.value)], []).append(st)
        s.ok = s._program_ok()
        s.env: dict = {}
        s.ret: dict = {}
        s.escapes = {b for b in s.sites if s._escapes(b)}
        if s.ok: s._solve()

    # ---- the precondition
    def _program_ok(s) -> bool:
        for x in ast.walk(s.tree):
            if isinstance(x, (ast.ClassDef, ast.Lambda)): return False
            if isinstance(x, (ast.BinOp, ast.AugAssign)):
                if isinstance(x.op, (ast.Div, ast.MatMult)): return False
                if isinstance(x.op, ast.Pow):
                    r = x.right if isinstance(x, ast.BinOp) else x.value
                    if not (isinstance(r, ast.Constant) and type(r.value) is int and r.value >= 0): return False
            if isinstance(x, ast.Constant) and isinstance(x.value, (float, complex)): return False
            if isinstance(x, ast.Attribute) and x.attr.startswith('__'): return False
            if isinstance(x, ast.Name):
                if x.id.startswith('__'): return False
                bi = s._builtin(x)
                if bi is None: continue
                if bi in FLOAT_NAMES: return False
                if not hasattr(builtins, bi) and bi not in s.trusted_free: return False
                if bi == 'pow':
                    p = s.par.get(id(x))
                    if not (isinstance(p, ast.Call) and p.func is x and len(p.args) == 3 and not p.keywords):
                        return False
        return True

    def _builtin(s, n: ast.AST) -> str | None:
        if isinstance(n, ast.Name) and s.res.get(id(n), (None,))[0] == 'builtin': return n.id
        return None

    # ---- the binding sites
    def _site(s, node: ast.Name) -> tuple:
        path, x = [], node
        while True:
            p = s.par[id(x)]
            if isinstance(p, (ast.Tuple, ast.List)) and isinstance(p.ctx, ast.Store) and not any(
                    isinstance(e, ast.Starred) for e in p.elts):
                path.append(p.elts.index(x)); x = p; continue
            break
        path.reverse()
        if isinstance(p, ast.Assign) and x in p.targets: return ('expr', p.value, path, len(p.targets) > 1)
        if isinstance(p, ast.AugAssign) and p.target is x and not path: return ('aug', p)
        if isinstance(p, (ast.For, ast.comprehension)) and p.target is x: return ('iter', p.iter, path)
        return ('unknown',)

    def _escapes(s, b: tuple) -> bool:
        for n in s.loads.get(b, []):
            p = s.par[id(n)]
            if isinstance(p, ast.Subscript) and p.value is n: continue
            if isinstance(p, ast.Call) and s._builtin(p.func) == 'len' and p.args == [n] and not p.keywords: continue
            if isinstance(p, ast.Compare) and n in p.comparators and all(
                    isinstance(o, (ast.In, ast.NotIn)) for o in p.ops): continue
            if isinstance(p, (ast.For, ast.comprehension)) and p.iter is n: continue
            return True
        return False

    def _solve(s) -> None:
        bs = list(s.sites)
        for b in bs: s.env[b] = TOP
        fns = [b for b in s.defs if s.sites[b] == [('def',)]]
        for b in fns: s.ret[b] = TOP
        for final in (False, True):
            for _ in range(200):
                old = (dict(s.env), dict(s.ret))
                for b in bs: s.env[b] = s._binding(b)
                for b in fns: s.ret[b] = s._returns(s.defs[b])
                if final:
                    s.env = {b: _settle(k) for b, k in s.env.items()}
                    s.ret = {b: _settle(k) for b, k in s.ret.items()}
                if (s.env, s.ret) == old: break
            else:
                raise AssertionError('intkinds: no fixed point')

    def _binding(s, b: tuple) -> Kind:
        k = TOP
        for st in s.sites[b]:
            k = meet(k, s._site_kind(b, st))
            if k is None: return None
        if isinstance(k, tuple) and k[0] in ('list', 'dict'):
            if b in s.escapes: return None
            e = k[1]
            for st in s.elems.get(b, []):
                if st[0] == 'elem': e = meet(e, s._noalias(s.kind(st[1].value)))
                elif st[0] == 'elem-aug': e = meet(e, s._binop(type(st[1].op), e, s.kind(st[1].value), st[1].value))
                else: e = None
            k = (k[0], e)
        elif s.elems.get(b) and k not in (None, TOP):
            return None                       # an element store into a non-container kind
        return k

    def _site_kind(s, b: tuple, st: tuple) -> Kind:
        if st[0] == 'expr':
            k = s._unpack(s.kind(st[1]), st[2], st[1])
            return s._noalias(k) if st[3] else k
        if st[0] == 'aug':
            return s._binop(type(st[1].op), s.env.get(b, TOP), s.kind(st[1].value), st[1].value)
        if st[0] == 'iter':
            return s._unpack(s._elem(st[1]), st[2], None)
        return None

    def _unpack(s, k: Kind, path: list[int], node: ast.AST | None) -> Kind:
        for i in path:
            if k == TOP: return TOP
            if isinstance(node, ast.Tuple) and len(node.elts) > i:
                node = node.elts[i]; k = s.kind(node); continue
            if isinstance(k, tuple) and k[0] == 'tuple' and i < len(k[1]):
                k = k[1][i]; node = None; continue
            return None
        return k

    def _elem(s, it: ast.AST) -> Kind:
        """the kind of the elements an iterable expression yields."""
        if isinstance(it, ast.Call) and s._builtin(it.func) == 'range' and not it.keywords: return INT
        if isinstance(it, (ast.Tuple, ast.List, ast.Set)):
            if any(isinstance(e, ast.Starred) for e in it.elts) or not it.elts: return None
            k = TOP
            for e in it.elts: k = meet(k, s.kind(e))
            return k
        if isinstance(it, ast.GeneratorExp): return s.kind(it.elt)
        k = s.kind(it)
        if k == TOP: return TOP
        if isinstance(k, tuple) and k[0] == 'list': return k[1]
        return None

    def _returns(s, f: ast.FunctionDef) -> Kind:
        if not f.body or not isinstance(f.body[-1], ast.Return): return None
        k = TOP
        stack = list(f.body)
        while stack:
            x = stack.pop()
            if isinstance(x, (ast.FunctionDef, ast.Lambda, ast.ClassDef)): continue
            if isinstance(x, (ast.Yield, ast.YieldFrom, ast.Await)): return None
            if isinstance(x, ast.Return):
                k = meet(k, s.kind(x.value) if x.value is not None else None)
            stack.extend(ast.iter_child_nodes(x))
        return k if num_valued(k, True) else None

    @staticmethod
    def _noalias(k: Kind) -> Kind:
        """k unless a container: a value that one more name (or element) also holds."""
        return None if isinstance(k, tuple) and k[0] in ('list', 'dict') else k

    # ---- expressions
    def _binop(s, op: type, L: Kind, R: Kind, right: ast.AST) -> Kind:
        if op in (ast.FloorDiv, ast.LShift, ast.RShift): return INT
        islist = lambda k: isinstance(k, tuple) and k[0] == 'list'
        if op is ast.Add and (islist(L) or islist(R)) and (L == TOP or R == TOP or islist(L) and islist(R)):
            k = meet(L, R)                    # list + list (a new list); TOP + list in the optimistic start
            return k if isinstance(k, tuple) and k[0] == 'list' else None
        if op in (ast.Add, ast.Sub):
            return INT if intish(L) or intish(R) else None
        if op in (ast.BitAnd, ast.BitOr, ast.BitXor):          # bool & bool is a bool, with an int an int
            if strict(L) or strict(R): return INT
            return NUM if intish(L) or intish(R) else None
        if op is ast.Mult: return INT if intish(L) and intish(R) else None
        if op is ast.Mod: return INT if intish(L) else None
        if op is ast.Pow:
            ok = isinstance(right, ast.Constant) and type(right.value) is int and right.value >= 0
            return INT if intish(L) and ok else None
        return None

    def kind(s, n: ast.AST | None) -> Kind:
        if n is None: return None
        if isinstance(n, ast.Constant):
            return BOOL if type(n.value) is bool else INT if type(n.value) is int else None
        if isinstance(n, ast.Name):
            b = s.res.get(id(n))
            if b is None or b[0] == 'builtin' or b in s.defs: return None
            return s.env.get(b)
        if isinstance(n, ast.UnaryOp): return BOOL if isinstance(n.op, ast.Not) else INT
        if isinstance(n, ast.Compare): return BOOL
        if isinstance(n, ast.BoolOp):
            k = TOP
            for v in n.values: k = meet(k, s.kind(v))
            return k
        if isinstance(n, ast.IfExp): return meet(s.kind(n.body), s.kind(n.orelse))
        if isinstance(n, ast.BinOp): return s._binop(type(n.op), s.kind(n.left), s.kind(n.right), n.right)
        if isinstance(n, ast.Tuple):
            if any(isinstance(e, ast.Starred) for e in n.elts): return None
            return ('tuple', tuple(s.inner(e) for e in n.elts))
        if isinstance(n, ast.List):
            if any(isinstance(e, ast.Starred) for e in n.elts): return None
            k = TOP
            for e in n.elts: k = meet(k, s.inner(e))
            return ('list', k)
        if isinstance(n, ast.ListComp): return ('list', s.inner(n.elt))
        if isinstance(n, ast.Dict):
            if None in n.keys: return None
            k = TOP
            for v in n.values: k = meet(k, s.inner(v))
            return ('dict', k)
        if isinstance(n, ast.DictComp): return ('dict', s.inner(n.value))
        if isinstance(n, ast.Subscript):
            V = s.kind(n.value)
            if V == TOP: return TOP
            if not isinstance(V, tuple): return None
            if V[0] == 'list':
                if isinstance(n.slice, ast.Slice): return V
                return V[1] if intish(s.kind(n.slice)) else None
            if V[0] == 'dict': return V[1]
            if V[0] == 'tuple' and isinstance(n.slice, ast.Constant) and type(n.slice.value) is int \
                    and -len(V[1]) <= n.slice.value < len(V[1]):
                return V[1][n.slice.value]
            return None
        if isinstance(n, ast.Call): return s._call(n)
        return None

    def _call(s, n: ast.Call) -> Kind:
        f = n.func
        bi = s._builtin(f)
        if any(isinstance(a, ast.Starred) for a in n.args): return None
        if bi:
            if bi in INT_BUILTINS: return INT
            if bi == 'bool': return BOOL
            if bi == 'sum':                   # 0 + a bool is an int; a bool start stays one when empty
                if n.keywords: return None
                if len(n.args) == 1: return INT
                st = s.kind(n.args[1]) if len(n.args) == 2 else None
                return INT if strict(st) else NUM if intish(st) else None
            if bi == 'pow' and len(n.args) == 3: return INT
            if bi in ('min', 'max'):
                if n.keywords: return None
                if len(n.args) == 1:
                    e = s._elem(n.args[0])
                    return e if num_valued(e, True) else None
                k = TOP
                for a in n.args: k = meet(k, s.kind(a))
                if num_valued(k, True): return k
                return NUM if any(intish(s.kind(a)) for a in n.args) else None
            if bi == 'sorted' and len(n.args) == 1 and not n.keywords:
                e = s._elem(n.args[0])
                return ('list', e) if num_valued(e, True) else None
            return None
        if isinstance(f, ast.Name):
            b = s.res.get(id(f))
            if b in s.ret: return s.ret[b]
            return None
        if isinstance(f, ast.Attribute):
            if f.attr in INT_METHODS: return INT
            if f.attr == 'from_bytes' and s._builtin(f.value) == 'int': return INT
        return None

    def inner(s, n: ast.AST) -> Kind:
        """the kind of a component of a tuple, list or dict: never a container (a list kept
        inside another value could be reached, and changed, through an alias)."""
        k = s.kind(n)
        if isinstance(k, tuple) and k[0] in ('list', 'dict'): return None
        if isinstance(k, tuple) and k[0] == 'tuple' and not num_valued(k, True): return None
        return k

    def is_num(s, n: ast.AST) -> bool:
        """n is an int or a bool (or raises)."""
        return s.ok and s.kind(n) in NUMS

    def is_int(s, n: ast.AST) -> bool:
        """n is an int and never a bool (or raises)."""
        return s.ok and s.kind(n) == INT

