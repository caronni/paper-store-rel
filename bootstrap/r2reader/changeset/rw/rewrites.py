"""rewrites.py -- compression-aware equivalent spellings, generated per site.

Each generator yields (label, new_text) for ONE site of the text; the text edit
is checked by re-parsing and comparing ast.dump with the intended transformed
tree (built on a fresh parse), so a candidate is exactly the transform asked
for (parenthesised where precedence needs it).  Semantic preconditions:
  flip      A<B -> B>A (one op of < > <= >= == !=), both sides pure
  comm      A*B, A&B, A|B, A^B -> B op A, both sides pure (ints; seq*int commutes)
  tperm     a,b=x,y -> b,a=y,x (distinct plain names, pure values)
  merge     a=x / b=y -> a,b=x,y (same block, consecutive, y does not read a, b not in x, pure)
  split     a,b=x,y -> a=x / b=y (y does not read a, pure)
  shift     x>>k <-> x//2**k (k int literal) and x&(2**k-1) <-> x%2**k, x*2**k <-> x<<k : ints only
            (applied only where the operand is not a float literal; the reader and the
            monolith's operands at these sites are ints -- the chain run is the proof)
  aug       x=x op e <-> x op=e for op in - // >> << & | ^ (Name targets; no + or *, which
            mutate lists in place)
  The order families (2026-11-07; same-length permutations of operands, arguments or
  elements; ints proved by intkinds.Kinds, whose precondition -- a text that makes no
  float -- every family needs; every reordered operand pure):
  assoc     a chain of one of * & | ^ (the left spine, 3 to 6 operands) -> any order,
            left-associated: for * every operand an int (never seq * int: bytes*a*h is
            not bytes*(h*a) for a, h < 0), for & | ^ one operand an int (then any
            successful run has only ints)
  sub       a chain of + and - (the left spine, 2 to 6 terms, each term with its sign)
            -> any order whose first term is a + term, one term an int (then any
            successful run adds and subtracts ints only)
  minmax    min/max(a1, ..., an), 2 to 5 positional arguments, no key or default, one
            a number -> any order (a run that returns compared numbers only); a tie
            between True and 1 is equal but not the same value, so either every
            argument is an int that is never a bool, or the result is consumed where
            the two are alike (erases(): an operand of a comparison but is / is not,
            of + - * // << >> **, the left of %, of a unary operator)
  iter      max/min/sum(g) of one generator expression, no key: a tuple literal that is
            one of g's iterables -> any order (up to 5 elements; more: every move of one
            element); the whole generator pure (its element, if-clauses and every
            iterable run in the new order) and consuming nothing (consumes_nothing():
            no inner for-clause, in test, call argument or starred value meets a
            value a run can use up, such as a name bound to iter() or map()); for sum the elements numbers, for max/min
            ints (never bools) or tuples of them, or numbers where erases() holds, so
            equal elements are the same value.  any and all are left out: they stop
            early, so an element that raises could be reached in one order and not in
            the other.
  Booleans are numbers for assoc and sub (True+1, True&1 and their reorders agree in
  value and type).
  For these, the reordered pieces are the top-level pieces of the site's text
  (tokenize), separators (commas, operators with their spaces and line breaks) kept in
  place, so the text keeps its length and layout; the parse must equal the intended tree.
'pure' = no call to a name in IMPURE, no attribute call other than PURE_ATTR."""
import ast, copy, io, itertools, keyword, tokenize

import intkinds as IK

IMPURE = {'input', 'print', 'open', 'next', 'exec', 'eval'}
PURE_ATTR = {'from_bytes', 'to_bytes', 'join', 'find', 'get', 'split', 'strip', 'translate',
             'index', 'count', 'replace', 'bit_length', 'items', 'keys', 'values', 'lstrip', 'hex', 'decode', 'encode'}
FLIP = {ast.Lt: ast.Gt, ast.Gt: ast.Lt, ast.LtE: ast.GtE, ast.GtE: ast.LtE, ast.Eq: ast.Eq, ast.NotEq: ast.NotEq}
OPS = {ast.Lt: '<', ast.Gt: '>', ast.LtE: '<=', ast.GtE: '>=', ast.Eq: '==', ast.NotEq: '!=',
       ast.Mult: '*', ast.BitAnd: '&', ast.BitOr: '|', ast.BitXor: '^', ast.Sub: '-', ast.FloorDiv: '//',
       ast.RShift: '>>', ast.LShift: '<<', ast.Mod: '%', ast.Add: '+'}


def pure(node, impure_fns=()):
    for x in ast.walk(node):
        if isinstance(x, (ast.Yield, ast.Await, ast.NamedExpr)): return False
        if isinstance(x, ast.Call):
            f = x.func
            if isinstance(f, ast.Name) and (f.id in IMPURE or f.id in impure_fns): return False
            if isinstance(f, ast.Attribute) and f.attr not in PURE_ATTR: return False
            if not isinstance(f, (ast.Name, ast.Attribute)): return False
    return True


def names_read(node):
    return {x.id for x in ast.walk(node) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)}


class Text:
    def __init__(s, src):
        s.src = src; s.b = src.encode(); s.lines = s.b.split(b'\n')
        s.offs = [0]
        for L in s.lines: s.offs.append(s.offs[-1] + len(L) + 1)

    def off(s, ln, col): return s.offs[ln - 1] + col

    def seg(s, n): return s.b[s.off(n.lineno, n.col_offset):s.off(n.end_lineno, n.end_col_offset)]

    def span(s, n): return s.off(n.lineno, n.col_offset), s.off(n.end_lineno, n.end_col_offset)


def _locate(tree, path):
    n = tree
    for f, i in path:
        n = getattr(n, f) if i is None else getattr(n, f)[i]
    return n


def _paths(tree):
    out = []
    def rec(n, p):
        out.append((n, p))
        for f, v in ast.iter_fields(n):
            if isinstance(v, list):
                for i, c in enumerate(v):
                    if isinstance(c, ast.AST): rec(c, p + [(f, i)])
            elif isinstance(v, ast.AST): rec(v, p + [(f, None)])
    rec(tree, [])
    return out


def _try_edit(T, s0, s1, pieces, intended_dump):
    """pieces: list of alternatives; first whose parse equals intended wins."""
    for rep in pieces:
        nb = T.b[:s0] + rep + T.b[s1:]
        try:
            t = ast.parse(nb.decode())
        except SyntaxError:
            continue
        if ast.dump(t) == intended_dump:
            return nb.decode()
    return None


ORDER_KINDS = ('assoc', 'sub', 'minmax', 'iter')
ALL_KINDS = ('flip', 'comm', 'tperm', 'merge', 'split', 'shift', 'aug') + ORDER_KINDS
CHAIN_OPS = (ast.Mult, ast.BitAnd, ast.BitOr, ast.BitXor)
REDUCERS = ('max', 'min', 'sum')
_ATOMS = (ast.Name, ast.Constant, ast.Call, ast.Subscript, ast.Attribute, ast.Tuple, ast.List, ast.Dict,
          ast.Set, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.UnaryOp)


def _pieces(src: str, s0: int, s1: int, is_sep) -> tuple[list[tuple[int, int]], list[tuple[int, int, int]]] | None:
    """the top-level pieces of src[s0:s1] between the separator tokens is_sep(tok, binary)
    accepts: ([(core start, core end)], [(sep start, sep end, token offset)]), offsets
    absolute, cores without surrounding white space; None if the text does not tokenize
    as one bracket-balanced expression."""
    frag = '(' + src[s0:s1] + ')'
    rows = [0]
    for L in frag.split('\n'): rows.append(rows[-1] + len(L) + 1)
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(frag).readline))
    except (tokenize.TokenError, SyntaxError):
        return None
    depth, prev, cuts = 0, None, []
    for tk in toks:
        if tk.type in (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT, tokenize.ENDMARKER, tokenize.INDENT,
                       tokenize.DEDENT):
            continue
        a = rows[tk.start[0] - 1] + tk.start[1] - 1 + s0     # offset in src ('(' prepended)
        if tk.type == tokenize.OP and tk.string in '([{':
            depth += 1
        elif tk.type == tokenize.OP and tk.string in ')]}':
            depth -= 1
            if depth < 0 or (depth == 0 and a != s1): return None
        elif depth == 1:
            binary = prev is not None and (
                prev.type in (tokenize.NUMBER, tokenize.STRING)
                or prev.type == tokenize.NAME and (not keyword.iskeyword(prev.string)
                                                   or prev.string in ('True', 'False', 'None'))
                or prev.type == tokenize.OP and prev.string in ')]}')
            if is_sep(tk, binary): cuts.append((a, a + len(tk.string)))
        prev = None if (depth == 1 and tk.type == tokenize.OP and tk.string == '(' and a == s0 - 1) else tk
    if depth != 0: return None
    bounds = [s0] + [x for c in cuts for x in c] + [s1]
    cores = []
    for i in range(0, len(bounds), 2):
        a, b = bounds[i], bounds[i + 1]
        seg = src[a:b]
        lead = len(seg) - len(seg.lstrip()); trail = len(seg) - len(seg.rstrip())
        if b - trail <= a + lead: return None
        cores.append((a + lead, b - trail))
    seps = [(cores[i][1], cores[i + 1][0], a) for i, (a, _) in enumerate(cuts)]
    return cores, seps


def _orders(n: int, full_max: int) -> list[tuple[int, ...]]:
    """every permutation of range(n) but the identity (n <= full_max), else every move of one element."""
    if n <= full_max:
        return [p for p in itertools.permutations(range(n)) if list(p) != sorted(p)]
    out: list[tuple[int, ...]] = []
    for i in range(n):
        for j in range(n):
            if i == j: continue
            o = list(range(n)); o.insert(j, o.pop(i))
            if tuple(o) not in out: out.append(tuple(o))
    return out


def _spine(n: ast.AST, ops: tuple) -> list[tuple[type | None, ast.AST]]:
    """the left spine of a chain of ops: [(None, first), (op, operand), ...]."""
    out = []
    while isinstance(n, ast.BinOp) and type(n.op) in ops:
        out.append((type(n.op), n.right)); n = n.left
    out.append((None, n)); out.reverse()
    return out


def _replace(tree: ast.AST, path: list, new: ast.AST) -> None:
    par = _locate(tree, path[:-1]); f, i = path[-1]
    if i is None: setattr(par, f, new)
    else: getattr(par, f)[i] = new


def _joined(src: str, cores: list[tuple[int, int]], seps: list[tuple[int, int, int]], perm: tuple[int, ...],
            core_text=None, sep_text=None) -> str:
    """the cores in perm's order, the separators in place."""
    out = []
    for k, i in enumerate(perm):
        if k:
            a, b, at = seps[k - 1]
            out.append(sep_text(k - 1, i) if sep_text else src[a:b])
        out.append(core_text(k, i) if core_text else src[cores[i][0]:cores[i][1]])
    return ''.join(out)


ERASING_OPS = (ast.Add, ast.Sub, ast.Mult, ast.FloorDiv, ast.LShift, ast.RShift, ast.Pow)


FRESH_CALLS = ('range', 'sorted', 'list', 'tuple', 'set', 'len', 'abs', 'sum', 'ord', 'int', 'bytes', 'str')


def _fresh(K: IK.Kinds, e: ast.AST) -> bool:
    """e is a value that iterating, testing with in or passing on cannot use up: a literal,
    a comprehension (its own iterables are checked as consuming places), arithmetic, a
    slice (a new sequence), a value of known kind (ints, tuples, the non-escaping
    containers intkinds types), or a builtin call that returns a new value.  A name
    bound to a call result or unknown (iter(), zip(), map(), a generator) is not."""
    if isinstance(e, (ast.Constant, ast.Tuple, ast.List, ast.Set, ast.Dict, ast.ListComp, ast.SetComp,
                      ast.DictComp, ast.GeneratorExp, ast.BinOp, ast.UnaryOp, ast.Compare)):
        return True
    if isinstance(e, ast.IfExp): return _fresh(K, e.body) and _fresh(K, e.orelse)
    if isinstance(e, ast.Subscript) and isinstance(e.slice, ast.Slice): return True
    if K.kind(e) is not None: return True
    return isinstance(e, ast.Call) and K._builtin(e.func) in FRESH_CALLS


def consumes_nothing(K: IK.Kinds, g: ast.GeneratorExp) -> bool:
    """no part of the generator g that runs once per element (all but its first iterable,
    which runs once) iterates, tests with in, unpacks or passes on a value that a run can
    use up: every iterable of an inner for-clause (of g and of comprehensions inside it),
    every right side of in / not in, every call argument and every starred value is
    _fresh.  Else a stateful iterator would be consumed across the elements, and the
    reordered tuple would change what each element sees."""
    first = {id(x) for x in ast.walk(g.generators[0].iter)}
    for x in ast.walk(g):
        if id(x) in first: continue
        places: list[ast.AST] = []
        if isinstance(x, (ast.GeneratorExp, ast.ListComp, ast.SetComp, ast.DictComp)):
            places += [c.iter for c in x.generators if not (x is g and c is g.generators[0])]
        elif isinstance(x, ast.Compare):
            places += [c for o, c in zip(x.ops, x.comparators) if isinstance(o, (ast.In, ast.NotIn))]
        elif isinstance(x, ast.Call):
            places += list(x.args) + [k.value for k in x.keywords]
        elif isinstance(x, ast.Starred):
            places.append(x.value)
        places = [p.value if isinstance(p, ast.Starred) else p for p in places]
        if not all(_fresh(K, p) for p in places): return False
    return True


def erases(K: IK.Kinds, n: ast.AST) -> bool:
    """n's value (a number) is consumed where True and 1 act alike: an operand of a
    comparison other than is / is not, of + - * // << >> **, the left operand of %
    ('%s' % True is 'True'), or of a unary operator."""
    p = K.par.get(id(n))
    if isinstance(p, ast.Compare):
        return not any(isinstance(o, (ast.Is, ast.IsNot)) for o in p.ops)
    if isinstance(p, ast.BinOp):
        return isinstance(p.op, ERASING_OPS) or isinstance(p.op, ast.Mod) and p.left is n
    return isinstance(p, ast.UnaryOp)


def gen_order(src: str, kinds: tuple[str, ...] = ORDER_KINDS, impure_fns=()):
    """the order families (module docstring): (label, new text) per site and order."""
    if not src.isascii(): return
    K = IK.Kinds(src)
    if not K.ok: return
    T = Text(src)
    P = lambda n: pure(n, impure_fns)
    comma = lambda tk, bi: tk.type == tokenize.OP and tk.string == ','
    for node, path in _paths(K.tree):
        par = _locate(K.tree, path[:-1]) if path else None
        # ---- assoc and sub: the left spine of a chain, not itself the left operand of a longer one
        for fam in ('assoc', 'sub'):
            if fam not in kinds or not isinstance(node, ast.BinOp): continue
            if fam == 'assoc':
                if type(node.op) not in CHAIN_OPS: continue
                ops = (type(node.op),)
            else:
                ops = (ast.Add, ast.Sub)
                if type(node.op) not in ops: continue
            if isinstance(par, ast.BinOp) and par.left is node and type(par.op) in ops: continue
            sp = _spine(node, ops)
            n = len(sp)
            if not (3 if fam == 'assoc' else 2) <= n <= 6: continue
            terms = [x for _, x in sp]
            if not all(P(x) for x in terms): continue
            ints = [K.is_num(x) for x in terms]
            if fam == 'assoc' and not (all(ints) if ops[0] is ast.Mult else any(ints)): continue
            if fam == 'sub' and not any(ints): continue
            sym = {OPS[o] for o in ops}
            s0, s1 = T.span(node)
            pc = _pieces(src, s0, s1, lambda tk, bi: bi and tk.type == tokenize.OP and tk.string in sym)
            if pc is None or len(pc[0]) != n: continue
            cores, seps = pc
            neg = [o is ast.Sub for o, _ in sp]
            for perm in _orders(n, 6):
                if neg[perm[0]]: continue
                t2 = ast.parse(src); sp2 = _spine(_locate(t2, path), ops)
                new = sp2[perm[0]][1]
                for i in perm[1:]:
                    op = (ast.Sub if neg[i] else ast.Add) if fam == 'sub' else ops[0]
                    new = ast.BinOp(new, op(), sp2[i][1])
                _replace(t2, path, new)

                def signed(j: int, i: int) -> str:
                    a, b, at = seps[j]
                    return src[a:at] + ('-' if neg[i] else '+') + src[at + 1:b]

                def paren(k: int, i: int) -> str:
                    c = src[cores[i][0]:cores[i][1]]
                    return '(' + c + ')' if k and not isinstance(terms[i], _ATOMS) else c
                st = signed if fam == 'sub' else None
                variants = [_joined(src, cores, seps, perm, None, st).encode(),
                            _joined(src, cores, seps, perm, paren, st).encode()]
                r = _try_edit(T, s0, s1, variants, ast.dump(t2))
                if r: yield (f'{fam}@{node.lineno}:{node.col_offset}:{perm}', r)
        # ---- minmax: positional arguments
        if 'minmax' in kinds and isinstance(node, ast.Call) and K._builtin(node.func) in ('min', 'max') \
                and not node.keywords and 2 <= len(node.args) <= 5 \
                and not any(isinstance(a, ast.Starred) for a in node.args) \
                and all(P(a) for a in node.args) and any(K.is_num(a) for a in node.args) \
                and (all(K.is_int(a) for a in node.args) or erases(K, node)):
            f1 = T.span(node.func)[1]; s1 = T.span(node)[1]
            pc = _pieces(src, src.index('(', f1) + 1, s1 - 1, comma)
            if pc is not None and len(pc[0]) == len(node.args):
                cores, seps = pc
                for perm in _orders(len(cores), 5):
                    t2 = ast.parse(src); n2 = _locate(t2, path)
                    n2.args = [n2.args[i] for i in perm]
                    r = _try_edit(T, cores[0][0], cores[-1][1], [_joined(src, cores, seps, perm).encode()],
                                  ast.dump(t2))
                    if r: yield (f'minmax@{node.lineno}:{node.col_offset}:{perm}', r)
        # ---- iter: a tuple literal iterable of the generator a reduction consumes
        if 'iter' in kinds and isinstance(node, ast.GeneratorExp) and isinstance(par, ast.Call) \
                and K._builtin(par.func) in REDUCERS and par.args == [node] and not par.keywords:
            ek = K.kind(node.elt)
            if K._builtin(par.func) == 'sum':
                if ek not in IK.NUMS: continue
            elif not (IK.int_valued(ek) or ek in IK.NUMS and erases(K, par)):
                continue
            if not P(node): continue                 # the element, the if-clauses, every iterable
            if not consumes_nothing(K, node): continue
            for gi, g in enumerate(node.generators):
                it = g.iter
                if not (isinstance(it, ast.Tuple) and 2 <= len(it.elts) <= 8) \
                        or any(isinstance(e, ast.Starred) for e in it.elts):
                    continue
                s0, s1 = T.span(it)
                pc = _pieces(src, s0 + 1, s1 - 1, comma) if src[s0] == '(' and src[s1 - 1] == ')' else None
                if pc is None or len(pc[0]) != len(it.elts):
                    pc = _pieces(src, s0, s1, comma)
                if pc is None or len(pc[0]) != len(it.elts): continue
                cores, seps = pc
                for perm in _orders(len(cores), 5):
                    t2 = ast.parse(src); g2 = _locate(t2, path).generators[gi]
                    g2.iter.elts = [g2.iter.elts[i] for i in perm]
                    r = _try_edit(T, cores[0][0], cores[-1][1], [_joined(src, cores, seps, perm).encode()],
                                  ast.dump(t2))
                    if r: yield (f'iter@{it.lineno}:{it.col_offset}:{perm}', r)


def gen(src, kinds=('flip', 'comm', 'tperm', 'merge', 'split', 'shift', 'aug'), impure_fns=()):
    T = Text(src)
    tree = ast.parse(src)
    P = lambda n: pure(n, impure_fns)
    if any(k in kinds for k in ORDER_KINDS):
        yield from gen_order(src, tuple(k for k in kinds if k in ORDER_KINDS), impure_fns)
    for node, path in _paths(tree):
        # ---- flip
        if 'flip' in kinds and isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in FLIP \
                and P(node.left) and P(node.comparators[0]):
            t2 = ast.parse(src); n2 = _locate(t2, path)
            a, b = n2.left, n2.comparators[0]
            n2.left, n2.comparators, n2.ops = b, [a], [FLIP[type(n2.ops[0])]()]
            A, B = T.seg(node.left), T.seg(node.comparators[0]); op = OPS[FLIP[type(node.ops[0])]].encode()
            s0, s1 = T.span(node)
            r = _try_edit(T, s0, s1, [B + op + A, b'(' + B + b')' + op + A, B + op + b'(' + A + b')',
                                      b'(' + B + b')' + op + b'(' + A + b')'], ast.dump(t2))
            if r: yield (f'flip@{node.lineno}:{node.col_offset}', r)
        # ---- comm
        if 'comm' in kinds and isinstance(node, ast.BinOp) and type(node.op) in (ast.Mult, ast.BitAnd, ast.BitOr, ast.BitXor) \
                and P(node.left) and P(node.right):
            t2 = ast.parse(src); n2 = _locate(t2, path)
            n2.left, n2.right = n2.right, n2.left
            A, B = T.seg(node.left), T.seg(node.right); op = OPS[type(node.op)].encode()
            s0, s1 = T.span(node)
            r = _try_edit(T, s0, s1, [B + op + A, b'(' + B + b')' + op + A, B + op + b'(' + A + b')',
                                      b'(' + B + b')' + op + b'(' + A + b')'], ast.dump(t2))
            if r: yield (f'comm@{node.lineno}:{node.col_offset}', r)
        # ---- shift
        if 'shift' in kinds and isinstance(node, ast.BinOp) and isinstance(node.right, ast.Constant) \
                and type(node.right.value) is int and not isinstance(node.left, ast.Constant):
            k = node.right.value; op = type(node.op); alt = None
            if op is ast.RShift and 0 < k < 64: alt = (ast.FloorDiv, 1 << k)
            elif op is ast.LShift and 0 < k < 64: alt = (ast.Mult, 1 << k)
            elif op is ast.FloorDiv and k > 1 and k & (k - 1) == 0: alt = (ast.RShift, k.bit_length() - 1)
            elif op is ast.Mult and k > 1 and k & (k - 1) == 0 and False: alt = None   # seq*int: unsafe
            elif op is ast.BitAnd and k > 0 and (k + 1) & k == 0: alt = (ast.Mod, k + 1)
            elif op is ast.Mod and k > 1 and k & (k - 1) == 0: alt = (ast.BitAnd, k - 1)
            if alt:
                t2 = ast.parse(src); n2 = _locate(t2, path)
                n2.op = alt[0](); n2.right = ast.Constant(alt[1])
                A = T.seg(node.left); s0, s1 = T.span(node)
                rep = OPS[alt[0]].encode() + str(alt[1]).encode()
                r = _try_edit(T, s0, s1, [A + rep, b'(' + A + b')' + rep, b'(' + A + rep + b')'], ast.dump(t2))
                if r: yield (f'shift@{node.lineno}:{node.col_offset}', r)
        # ---- tuple assignment: permute (swap adjacent pairs) / split
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Tuple) \
                and isinstance(node.value, ast.Tuple) and len(node.targets[0].elts) == len(node.value.elts) \
                and all(isinstance(e, ast.Name) for e in node.targets[0].elts) \
                and len({e.id for e in node.targets[0].elts}) == len(node.targets[0].elts) \
                and all(P(v) for v in node.value.elts) and not any(isinstance(v, ast.Starred) for v in node.value.elts):
            tg, vs = node.targets[0].elts, node.value.elts
            n = len(tg)
            if 'tperm' in kinds:
                for i in range(n - 1):
                    t2 = ast.parse(src); n2 = _locate(t2, path)
                    e2, v2 = n2.targets[0].elts, n2.value.elts
                    e2[i], e2[i + 1] = e2[i + 1], e2[i]; v2[i], v2[i + 1] = v2[i + 1], v2[i]
                    order = list(range(n)); order[i], order[i + 1] = order[i + 1], order[i]
                    lhs = b','.join(T.seg(tg[j]) for j in order); rhs = b','.join(T.seg(vs[j]) for j in order)
                    s0, s1 = T.span(node)
                    r = _try_edit(T, s0, s1, [lhs + b'=' + rhs], ast.dump(t2))
                    if r: yield (f'tperm{i}@{node.lineno}:{node.col_offset}', r)
            if 'split' in kinds:
                tnames = [e.id for e in tg]
                ok = all(not (names_read(vs[j]) & set(tnames[:j])) for j in range(n))
                parent = _locate(tree, path[:-1]); fld, idx = path[-1]
                if ok and idx is not None and node.lineno == node.end_lineno:
                    line = T.lines[node.lineno - 1]
                    ind = line[:len(line) - len(line.lstrip())]
                    s0, s1 = T.span(node)
                    simple = T.b[T.offs[node.lineno - 1]:s0].strip() == b''   # statement starts the line
                    t2 = ast.parse(src); par2 = _locate(t2, path[:-1]); body = getattr(par2, fld)
                    new = [ast.Assign(targets=[copy.deepcopy(tg[j])], value=copy.deepcopy(vs[j]), lineno=0) for j in range(n)]
                    body[idx:idx + 1] = new
                    for sep in ([b';'] + ([b'\n' + ind] if simple else [])):
                        rep = sep.join(T.seg(tg[j]) + b'=' + T.seg(vs[j]) for j in range(n))
                        r = _try_edit(T, s0, s1, [rep], ast.dump(t2))
                        if r: yield (f'split{"nl" if sep != b";" else ""}@{node.lineno}:{node.col_offset}', r)
        # ---- merge consecutive single-name assignments
        if 'merge' in kinds:
            for fld, v in ast.iter_fields(node):
                if not (isinstance(v, list) and fld in ('body', 'orelse', 'finalbody')): continue
                for i in range(len(v) - 1):
                    a, b = v[i], v[i + 1]
                    def simple1(x):
                        return isinstance(x, ast.Assign) and len(x.targets) == 1 and isinstance(x.targets[0], ast.Name) \
                               and P(x.value) and not isinstance(x.value, ast.Tuple)
                    if not (simple1(a) and simple1(b)): continue
                    an, bn = a.targets[0].id, b.targets[0].id
                    if an == bn or an in names_read(b.value): continue
                    t2 = ast.parse(src); par2 = _locate(t2, path); body = getattr(par2, fld)
                    m = ast.Assign(targets=[ast.Tuple(elts=[copy.deepcopy(a.targets[0]), copy.deepcopy(b.targets[0])], ctx=ast.Store())],
                                   value=ast.Tuple(elts=[copy.deepcopy(a.value), copy.deepcopy(b.value)], ctx=ast.Load()), lineno=0)
                    body[i:i + 2] = [m]
                    s0 = T.span(a)[0]; s1 = T.span(b)[1]
                    rep = T.seg(a.targets[0]) + b',' + T.seg(b.targets[0]) + b'=' + T.seg(a.value) + b',' + T.seg(b.value)
                    r = _try_edit(T, s0, s1, [rep], ast.dump(t2))
                    if r: yield (f'merge@{a.lineno}:{a.col_offset}', r)
        # ---- aug
        if 'aug' in kinds and isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) \
                and type(node.op) in (ast.Sub, ast.FloorDiv, ast.RShift, ast.LShift, ast.BitAnd, ast.BitOr, ast.BitXor):
            t2 = ast.parse(src); n2 = _locate(t2, path); par2 = _locate(t2, path[:-1]); fld, idx = path[-1]
            if idx is not None:
                new = ast.Assign(targets=[ast.Name(node.target.id, ast.Store())],
                                 value=ast.BinOp(ast.Name(node.target.id, ast.Load()), type(node.op)(), copy.deepcopy(node.value)), lineno=0)
                getattr(par2, fld)[idx] = new
                s0, s1 = T.span(node); N = T.seg(node.target); E = T.seg(node.value); op = OPS[type(node.op)].encode()
                r = _try_edit(T, s0, s1, [N + b'=' + N + op + E, N + b'=' + N + op + b'(' + E + b')'], ast.dump(t2))
                if r: yield (f'unaug@{node.lineno}:{node.col_offset}', r)
        if 'aug' in kinds and isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and isinstance(node.value, ast.BinOp) and isinstance(node.value.left, ast.Name) \
                and node.value.left.id == node.targets[0].id \
                and type(node.value.op) in (ast.Sub, ast.FloorDiv, ast.RShift, ast.LShift, ast.BitAnd, ast.BitOr, ast.BitXor):
            t2 = ast.parse(src); par2 = _locate(t2, path[:-1]); fld, idx = path[-1]
            if idx is not None:
                getattr(par2, fld)[idx] = ast.AugAssign(target=ast.Name(node.targets[0].id, ast.Store()), op=type(node.value.op)(),
                                                        value=copy.deepcopy(node.value.right), lineno=0)
                s0, s1 = T.span(node); N = T.seg(node.targets[0]); E = T.seg(node.value.right); op = OPS[type(node.value.op)].encode()
                r = _try_edit(T, s0, s1, [N + op + b'=' + E], ast.dump(t2))
                if r: yield (f'aug@{node.lineno}:{node.col_offset}', r)


def top_moves(src, movable=lambda st: isinstance(st, ast.FunctionDef)):
    """Move one top-level def to another position among the top-level statements
    (line-granular).  Defs only: moving a def is safe as long as nothing CALLS it
    before its new position at module level -- checked: every module-level statement
    before the new position must not reference the def's name."""
    tree = ast.parse(src); T = Text(src); body = tree.body
    segs = []
    for i, st in enumerate(body):
        s0 = T.offs[st.lineno - 1]; s1 = T.offs[st.end_lineno]
        segs.append((s0, s1))
    head = T.b[:segs[0][0]]; tail = T.b[segs[-1][1]:]
    pieces = [T.b[a:b] for a, b in segs]
    for i, st in enumerate(body):
        if not movable(st): continue
        for j in range(len(body)):
            if j == i: continue
            order = [k for k in range(len(body)) if k != i]
            order.insert(j, i)
            pos = order.index(i)
            before = [body[k] for k in order[:pos] if not isinstance(body[k], ast.FunctionDef)]
            # a module-level (non-def) statement that runs before the def must not use it
            if any(st.name in names_read(b) for b in before): continue
            # and defs it relies on at call time are bound before any module-level call: the
            # calls happen in non-def statements; require all non-def statements to keep order
            nondef = [k for k in order if not isinstance(body[k], ast.FunctionDef)]
            if nondef != sorted(nondef): continue
            # a non-def statement after which the def is placed must not be needed... (defs are
            # only called from module statements; any module statement calling `st` must come after it)
            defs = {b.name for b in body if isinstance(b, ast.FunctionDef)}
            callers = [k for k in range(len(body)) if not isinstance(body[k], ast.FunctionDef) and names_read(body[k]) & defs]
            if callers and pos > min(order.index(u) for u in callers): continue
            nb = head + b''.join(pieces[k] for k in order) + tail
            yield (f'move {st.name} {i}->{j}', nb.decode())
