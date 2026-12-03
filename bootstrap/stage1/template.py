"""template.py -- the ONE source of stage 1's a.py (decided 2026-10-21).

TEMPLATE is the typed program in its typed spelling, with every identifier
written as a ROLE (a capitalised word: the typed program has no capital, so
a role that escapes substitution is caught by the audit).  Three things are
derived from it, and nothing else is a source:
  - the typed a.py: the role names replaced by single letters (a letter map,
    searched by search.py), after the frozen rewrite candidates chosen by
    the search and the order tuple;
  - the long form readable.py (gen_readable.py): the SAME text, the roles
    replaced by descriptive names, laid out one statement per line by the
    ast, with comments;
  - the search's candidate texts (search.py).
Placeholders: @A@ the alphabet (--case), @O@ the default order tuple (the
order-spelling edits select another marker from ORDER_MARKERS), @C1@
the loop bound (first data line + C), @R@ the reader's check code, @E@ the
end of the b.py slice (bake(); the fixed point is make_typed.py's).  One
space per indent level.

The text is the one the owner ruled on 2026-11-06 (the working document
bootstrap/STAGE1-REVAMP-2026-11-06.md; stage1/revamp-2026-11-06/a_ruled.py
is this template under BASE_LETTERS with no edits, the constants of that
night baked: 744 characters on 21 lines):
  - d first, and b.py's slice a[:E] runs from the start of the text to the
    end of d: b.py receives d alone (k and the alphabet line are a.py's
    own, below d; the reader carries what else it needs);
  - d is the flat walrus decoder over a bit history, one loop over bits:
    `while(x:=i%8)|y:` binds the position in the byte and runs while a
    byte is unfinished or the state is not zero, so it stops only at a
    byte end, where the zero-state byte loop stopped.  The history s is
    every bit so far as one integer, and a counter's key is
    (s&(1<<8*q+x)-1,x): the last q bytes and the bits of this byte so far,
    with their count.  That is the partition of the contexts the byte
    history and the partial byte behind a leading 1 made, so the counters
    and the predictions are the same (typed/kat_v2.json stays valid); the
    masks line and the partial byte went (Astra's form, measured -27/-25
    on 2026-11-06, the flat one ruled that night);
  - the partner count c[h-1] (h the bit: -1 is c[1], 0 is c[0]) and the
    boost's c[~y] (y from the list [0,1], an int).  `~` on a bool is
    deprecated in Python 3.12 and removed in 3.16, and the decoded h is a
    bool in the rANS branch: no spelling here applies `~` to it;
  - o stays a parameter with the chain's tuple as its default (the
    owner's preference of 2026-11-06 evening, the flexibility kept at four
    characters);
  - the self-dump counts with the data counter and prints the whole file's
    code as its last entry, seeded by the number after the listing's last
    line, so the data lines start at the listing's line count + 2;
  - the input loop folds the line check into a boolean, the line's truth:
    it advances the counter and multiplies the glyphs, so a refused line
    adds nothing;
  - the decoded reader is bound by the walrus inside the assert.
d is the zero-state decoder (bootstrap/STAGE3-REVAMP-2026-11-03.md card 5.4,
2026-11-03): it takes no count and yields the text up to its last byte that
holds a one bit (the rANS state is zero exactly when every bit still to come
is zero); a text ending in zero bytes loses them, which none of the chain's
texts does, each ending in a newline.  d's to_bytes takes the default byte
order, 'big' (the ,'big' argument removed 2026-10-23, 6 characters): a.py,
and the b.py it writes, which carries d, need Python 3.11 or later.
Known limits (the review of 2026-11-06): the candidate 'index' differs from
the base's find only on a line that holds a glyph outside the alphabet and
still passes its 20-bit check, where find decodes on into a wrong number and
index raises (the old candidate set offered the same pair); and under
python -O the assert is stripped with the walrus inside it, so the reader is
never bound and the write raises NameError where the old text wrote b.py
unchecked (the chain never runs with -O).
"""
import ast
import io
import itertools
import re
import tokenize

LOWER = '0123456789abcdefghjkmnpqrstvwxyz'          # Crockford, lowercase
UPPER = LOWER.upper()                                # the same set, uppercase (the print's case)
ALPHABETS = {'lower': LOWER, 'upper': UPPER}
FRONTIER = ((0, 1, 2, 3, 4, 6), (0, 1, 2, 3, 4, 6, 8), (0, 1, 2, 3, 4, 6, 8, 12),
            (0, 1, 2, 3, 4, 6, 8, 12, 16))           # the order-tuple frontier (record 10-20, panel 18)
LONG_TUPLE = FRONTIER[-1]                            # typed/cm2_dec.py's tuple, the KATs'

TEMPLATE = """def Dec(State,Primer,Orders=@O@):
 Len,Hist,Table,Pos=len(Primer),0,{},0
 while(Bit:=Pos%8)|State:
  Pairs=[Table.setdefault((Hist&(1<<8*Order+Bit)-1,Bit),[0,0])for Order in Orders]
  Weights=[2+sum(Pair[Yc]<<Index+(Pair[~Yc]<1)for(Index,Pair)in enumerate(Pairs))for Yc in[0,1]]
  if Len>Pos//8:Y=Primer[Pos//8]>>7-Bit&1
  else:Sum=sum(Weights);Slot=State%Sum;Y=Slot>=Weights[0];State=State//Sum*Weights[Y]+Slot-Weights[0]*Y
  for PairU in Pairs:PairU[Y]+=4;PairU[Y-1]=min(PairU[Y-1]//9+7,PairU[Y-1])
  Hist+=Hist+Y;Pos+=1
 return Hist.to_bytes(Pos//8)[Len:]
Prog=open('a.py').read().strip().encode()
Num,Alpha,Line=0,'@A@',1
def Check(Seed,Text):
 for Byte in Text:Seed=(Byte+Seed)*1000003
 return''.join(Alpha[Seed>>Shift&31]for Shift in(15,10,5,0))
for Td in Prog.splitlines()+[Prog]:print(Line,Check(Line,Td));Line+=1
while Line<@C1@:
 Typed=input([Line]).replace(' ','');Ok=Typed[-4:]==Check(Line,Typed[:-4].encode());Line+=Ok
 for Glyph in Typed[:-4]*Ok:Num=32*Num+Alpha.find(Glyph)
assert'@R@'==Check(0,Out:=Dec(Num,Prog))
open('b.py','wb').write(Prog[:@E@]+Out)"""

# The letters of the ruled text (stage1/revamp-2026-11-06/a_ruled.py), the search's start.
BASE_LETTERS = {
    'Dec': 'd', 'State': 'y', 'Primer': 'r', 'Orders': 'o', 'Len': 'm', 'Hist': 's',
    'Table': 'u', 'Pos': 'i', 'Bit': 'x', 'Pairs': 'z', 'Order': 'q', 'Weights': 'g',
    'Pair': 'c', 'Index': 'q', 'Yc': 'y', 'Y': 'h', 'Sum': 'a', 'Slot': 'n', 'PairU': 'c',
    'Prog': 'c', 'Num': 'i', 'Alpha': 'm', 'Line': 'n', 'Check': 'f', 'Seed': 't',
    'Text': 'r', 'Byte': 'x', 'Shift': 'r', 'Td': 't', 'Typed': 's', 'Ok': 't',
    'Glyph': 'j', 'Out': 'y'}
FIXED = {'Dec': 'd'}          # b.py and c.py call d(...): the one name the later stages need
ROLES = tuple(BASE_LETTERS)
LETTERS = tuple(c for c in 'abcdefghijkmnopqrstuvwxyz')     # no l (the typed-subset rule)

# The long form's names (gen_readable.py), one per role.
LONG_NAMES = {
    'Dec': 'decode', 'State': 'state', 'Primer': 'primer', 'Orders': 'orders',
    'Len': 'primer_length', 'Hist': 'history', 'Table': 'counters', 'Pos': 'bit_position',
    'Bit': 'bit_in_byte', 'Pairs': 'pairs', 'Order': 'order', 'Weights': 'weights',
    'Pair': 'pair', 'Index': 'index', 'Yc': 'outcome', 'Y': 'bit', 'Sum': 'total',
    'Slot': 'slot', 'PairU': 'counter_pair', 'Prog': 'program', 'Num': 'number',
    'Alpha': 'alphabet', 'Line': 'line_number', 'Check': 'check', 'Seed': 'code',
    'Text': 'text', 'Byte': 'byte', 'Shift': 'shift', 'Td': 'listing_entry',
    'Typed': 'typed', 'Ok': 'line_ok', 'Glyph': 'glyph', 'Out': 'reader'}
assert set(LONG_NAMES) == set(BASE_LETTERS) == set(ROLES)


# ---- the rewrite candidates, frozen by search.py ------------------------------
# Each is (id, what, fn): fn(text) -> the rewritten template, or None when it
# does not apply (its target was rewritten by another candidate).  Every
# candidate is an equivalent spelling: the same statements in the same order
# of effects (proved for the chosen set by make_typed's proofs and
# test_identity.py, which run the typed program).  Re-cut on 2026-11-06 for
# the ruled text: the spellings whose target went with the old d (the masks,
# the partial byte, the parallel counter update, the enumerate self-dump, the
# if of the input loop) went with it; the ones the new text still offers
# stayed, and the new statements brought theirs.

def _sub(old, new, count=1):
    def f(t):
        if t.count(old) != count:
            return None
        return t.replace(old, new)
    return f


def _seq(*fs):
    def f(t):
        for g in fs:
            t = g(t)
            if t is None:
                return None
        return t
    return f


def _tokens_all(old, new):
    """Every occurrence (at least one)."""
    def f(t):
        return t.replace(old, new) if old in t else None
    return f


ORDER_MARKERS = {'tuple': '@O@', 'tuple-prefix': '@OP@', 'list': '@OL@',
                 'list-prefix': '@OLP@', 'range': '@OR@'}


def order_spelling(orders, style='tuple'):
    """Spell the same reusable context sequence, preserving order and repeats.

    Prefix forms expand only the initial 0,1,... run, leaving every later
    value in place. A bare range is possible only for a complete such run;
    otherwise it falls back to the tuple literal. No model tuple is changed.
    """
    orders = tuple(orders)
    assert style in ORDER_MARKERS, f'unknown order spelling {style}'
    literal = str(list(orders) if style.startswith('list') else orders).replace(' ', '')
    prefix = next((i for i, value in enumerate(orders) if value != i), len(orders))
    if style == 'range':
        return f'range({prefix})' if prefix == len(orders) else literal
    if style.endswith('-prefix') and prefix:
        parts = [f'*range({prefix})'] + [str(v) for v in orders[prefix:]]
        body = ','.join(parts)
        return f'[{body}]' if style.startswith('list') else '(' + body + (',' if len(parts) == 1 else '') + ')'
    return literal


def _fill_orders(text, orders):
    orders = tuple(orders)
    for style, marker in ORDER_MARKERS.items():
        if marker in text:
            text = text.replace(marker, order_spelling(orders, style))
    return text


def _order_style(style):
    """Set the spelling directly, including from another spelling edit.

    Edits retain their normal ordered-list semantics: the latest style
    wins. There are five selectors, each usable once, so history is bounded.
    No normalization or new search budget is introduced.
    """
    marker = ORDER_MARKERS[style]

    def f(text):
        present = [m for m in ORDER_MARKERS.values() if m in text]
        if len(present) != 1 or present[0] == marker or text.count(present[0]) != 1:
            return None
        return text.replace(present[0], marker)
    return f


def _re(pat, repl, count=1):
    """The regular expression matched exactly count times, each replaced."""
    def f(t):
        if len(re.findall(pat, t)) != count:
            return None
        return re.sub(pat, repl, t)
    return f


def _perm(line_re, order):
    """Permute a parallel assignment 'A,B,C=x,y,z' (the line matched by
    line_re, its indentation kept) into the given order of its targets."""
    def f(t):
        lines = t.split('\n')
        hits = [i for i, s in enumerate(lines) if re.fullmatch(line_re, s.strip())]
        if len(hits) != 1:
            return None
        s = lines[hits[0]]
        ind = s[:len(s) - len(s.lstrip())]
        lhs, rhs = s.strip().split('=', 1)
        tv = lhs.split(',')
        vals = _split_top(rhs)
        if len(tv) != len(vals) or len(tv) != len(order):
            return None
        lines[hits[0]] = ind + ','.join(tv[k] for k in order) + '=' + ','.join(vals[k] for k in order)
        return '\n'.join(lines)
    return f


def _split_top(s):
    out, depth, cur, q = [], 0, '', None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in '\'"':
            q = ch
        elif ch in '([{':
            depth += 1
        elif ch in ')]}':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur)
            cur = ''
        else:
            cur += ch
    return out + [cur]


HEAD = 'PAK'          # the module's head below d: the Prog line, the alphabet line, def Check


def _head_order(order):
    """The three statements of the module's head below d (P the program's
    text, A the alphabet line, K the check's def with its body) in the given
    order, from the base order PAK: each only binds a name, k reads the
    alphabet only when called, and the self-dump below them is the first to
    use any of them."""
    def f(t):
        lines = t.split('\n')

        def block(pred):
            hits = [i for i, s in enumerate(lines) if pred(s)]
            if len(hits) != 1:
                return None
            j = hits[0] + 1
            while j < len(lines) and lines[j].startswith(' '):
                j += 1
            return hits[0], j
        b = {'P': block(lambda s: s.startswith('Prog=')),
             'A': block(lambda s: not s.startswith(' ') and "'@A@'" in s),
             'K': block(lambda s: s.startswith('def Check('))}
        if None in b.values() or not b['P'][0] < b['A'][0] < b['K'][0]:
            return None
        lo, hi = b['P'][0], b['K'][1]
        if b['P'][1] != b['A'][0] or b['A'][1] != b['K'][0]:
            return None
        return '\n'.join(lines[:lo] + [x for k in order for x in lines[b[k][0]:b[k][1]]] + lines[hi:])
    return f


INIT_RE = r'Len,Hist,Table,Pos=len\(Primer\),0,\{\},0'
ALPHA_RE = r"Num,Alpha,Line=0,'@A@',1"
_BYTE = r'Pos(?://8|>>3)'      # the byte index, either spelling
CANDIDATES = [
    ('orders-tuple', 'the context sequence as its original tuple literal', _order_style('tuple')),
    ('orders-prefix', 'the context sequence as a tuple with its initial range expanded', _order_style('tuple-prefix')),
    ('orders-list', 'the context sequence as a list literal', _order_style('list')),
    ('orders-list-prefix', 'the context sequence as a list with its initial range expanded', _order_style('list-prefix')),
    ('orders-range', 'a wholly contiguous context sequence as range (otherwise the tuple literal)', _order_style('range')),
    ('partner-1my', 'the partner count c[h-1] as c[1-h]', _sub('PairU[Y-1]', 'PairU[1-Y]', 3)),
    ('partner-xor', 'the partner count c[h-1] as c[h^1]', _sub('PairU[Y-1]', 'PairU[Y^1]', 3)),
    ('boost-xor', "the boost's c[~y] as c[y^1]", _sub('Pair[~Yc]', 'Pair[Yc^1]')),
    ('boost-1my', "the boost's c[~y] as c[1-y]", _sub('Pair[~Yc]', 'Pair[1-Yc]')),
    ('boost-gt', '(c[~y]<1) as (1>c[~y])', _re(r'\((Pair\[[^\]]+\])<1\)', r'(1>\1)')),
    ('boost-first', 'c[y]<<q+(c[~y]<1) as c[y]<<(c[~y]<1)+q',
     _re(r'Pair\[Yc\]<<Index\+(\([^()]*\))for', r'Pair[Yc]<<\1+Index for')),
    ('enum-paren', 'for(q,c)in as for q,c in (inside the weights)',
     _sub('for(Index,Pair)in', 'for Index,Pair in')),
    ('yc-tuple', 'for y in[0,1] as for y in(0,1)', _sub('for Yc in[0,1]', 'for Yc in(0,1)')),
    ('min-order', 'min(c//9+7,c) as min(c,c//9+7)',
     _re(r'min\((PairU\[[^\]]+\])//9\+7,\1\)', r'min(\1,\1//9+7)')),
    ('update-swap', 'the counter update with the partner first: c[h-1]=min(...);c[h]+=4',
     _re(r'(?m)^(  for PairU in Pairs:)(PairU\[Y\]\+=4);(.*)$', r'\1\3;\2')),
    ('walrus-swap', 'while(x:=i%8)|y: as while y|(x:=i%8): (the walrus binds either way)',
     _re(r'while\((Bit:=[^()]*)\)\|State:', r'while State|(\1):')),
    ('bit-and', 'i%8 as i&7 (the position in the byte)', _sub('Bit:=Pos%8', 'Bit:=Pos&7')),
    ('byte-shift', 'i//8 as i>>3 (the byte index, every occurrence)', _tokens_all('Pos//8', 'Pos>>3')),
    ('byte-primer', "the primer's byte index alone: r[i//8] as r[i>>3]", _sub('Primer[Pos//8]', 'Primer[Pos>>3]')),
    ('byte-out', "the output's byte index alone: to_bytes(i//8) as to_bytes(i>>3)",
     _sub('to_bytes(Pos//8)', 'to_bytes(Pos>>3)')),
    ('hist-double', 's+=s+h as s=2*s+h', _sub('Hist+=Hist+Y', 'Hist=2*Hist+Y')),
    ('hist-double-b', 's+=s+h as s=s*2+h', _sub('Hist+=Hist+Y', 'Hist=Hist*2+Y')),
    ('hist-shift', 's+=s+h as s=s<<1|h', _sub('Hist+=Hist+Y', 'Hist=Hist<<1|Y')),
    ('pos-lt', 'if m>i//8 as if i//8<m', _re(rf'if Len>({_BYTE}):', r'if \1<Len:')),
    ('pos-times', 'if m>i//8 as if i<8*m (for integers i//8<m exactly when i<8*m)',
     _re(rf'if Len>{_BYTE}:', 'if Pos<8*Len:')),
    ('pos-times-b', 'if m>i//8 as if 8*m>i', _re(rf'if Len>{_BYTE}:', 'if 8*Len>Pos:')),
    ('bit-shift', 'r[i//8]>>7-x&1 as r[i//8]<<x>>7&1 (the byte shifted left first)',
     _re(rf'(Primer\[{_BYTE}\])>>7-Bit&1', r'\1<<Bit>>7&1')),
    ('slot-cmp', 'h=n>=g[0] as h=g[0]<=n', _sub('Y=Slot>=Weights[0]', 'Y=Weights[0]<=Slot')),
    ('state-order', '...-g[0]*h as ...-h*g[0]', _sub('+Slot-Weights[0]*Y', '+Slot-Y*Weights[0]')),
    ('key-swap', 'the key (s&...,x) as (x,s&...)',
     _re(r'setdefault\(\((.+?),Bit\),(\[0,0\]|\[0\]\*2)\)', r'setdefault((Bit,\1),\2)')),
    ('zero-pair', "the new counter pair [0,0] as [0]*2 (the setdefault's default)", _sub('[0,0])', '[0]*2)')),
    ('key-order', '8*q+x as x+8*q in the key', _re(r'<<8\*Order\+Bit\)', '<<Bit+8*Order)')),
    ('key-mul', '8*q as q*8 in the key', _sub('8*Order', 'Order*8')),
    ('mask-tilde', '(1<<...)-1 as ~-(1<<...) in the key (an int, not the bit)',
     _re(r'&\((1<<[^()]*)\)-1', r'&~-(\1)')),
    ('check-order', 't=(x+t)*K as t=(t+x)*K', _sub('Seed=(Byte+Seed)', 'Seed=(Seed+Byte)')),
    ('selfdump-star', "the self-dump's list c.splitlines()+[c] as [*c.splitlines(),c]",
     _sub('Prog.splitlines()+[Prog]', '[*Prog.splitlines(),Prog]')),
    ('ok-swap', 't=s[-4:]==f(...) as t=f(...)==s[-4:]',
     _sub('Ok=Typed[-4:]==Check(Line,Typed[:-4].encode())',
          'Ok=Check(Line,Typed[:-4].encode())==Typed[-4:]')),
    ('num-order', 'i=32*i+... as i=i*32+...', _sub('Num=32*Num+', 'Num=Num*32+')),
    ('index', 'm.find(j) as m.index(j) (the glyphs of a line that passed its check)',
     _sub('Alpha.find(Glyph)', 'Alpha.index(Glyph)')),
    ('assert-call-first', "assert'...'==f(0,...) as assert f(0,...)=='...'",
     _re(r"(?m)^assert'@R@'==(Check\(0,.*\))$", r"assert \1=='@R@'")),
    ('out-is-num', 'the decoded reader bound to i (y:=d(i,..) as i:=d(i,..))',
     _seq(_sub('Out:=Dec(Num,', 'Num:=Dec(Num,'), _sub('+Out)', '+Num)'))),
] + [(f'head-{"".join(o)}', f'the head below d in the order {"".join(o)} (P program, A alphabet, K check)',
      _head_order(o)) for o in itertools.permutations(HEAD) if ''.join(o) != HEAD] + [
    (f'init-perm-{"".join(map(str, o))}', f'm,s,u,i=... in the order {o}', _perm(INIT_RE, o))
    for o in itertools.permutations(range(4)) if o != (0, 1, 2, 3)] + [
    (f'alpha-perm-{"".join(map(str, o))}', f'i,m,n=... in the order {o}', _perm(ALPHA_RE, o))
    for o in itertools.permutations(range(3)) if o != (0, 1, 2)]
CAND = {c[0]: c for c in CANDIDATES}
assert len(CAND) == len(CANDIDATES)


def apply_edits(edits, text=TEMPLATE):
    for e in edits:
        assert e in CAND, f'candidate {e} unknown'
        t = CAND[e][2](text)
        assert t is not None, f'candidate {e} does not apply'
        text = t
    return text


def first_data_line(text):
    """The number of the first data line of a ROLE text (the template with
    its edits, before the renaming): the listing's line count + 2.  The
    self-dump counts with the data counter from 1: one entry per line of
    the listing, then the whole file's (the owner, 2026-11-06), so the
    counter stands at the line count + 2 when the data begin."""
    assert 'Prog' in text, 'first_data_line needs the role text'
    assert '+[Prog]' in text or ',Prog]' in text, 'the self-dump has no whole-file entry'
    return text.count('\n') + 3


def fill(text, case, orders):
    return _fill_orders(text.replace('@A@', ALPHABETS[case]), orders)


def rename(text, names):
    """Replace every NAME token that is a role by names[role] (strings and
    comments untouched).  Placeholders (@C1@ ...) may stand in the text."""
    toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
    lines = text.split('\n')
    for t in reversed(toks):
        if t.type == tokenize.NAME and t.string in names:
            (r, c0), (_, c1) = t.start, t.end
            lines[r - 1] = lines[r - 1][:c0] + names[t.string] + lines[r - 1][c1:]
    return '\n'.join(lines)


def placeholder_free(text):
    """The text with the numeric placeholders set to stand-in values, for the
    parser and the symbol tables."""
    return (_fill_orders(text, (0,)).replace('@C1@', '9').replace('@R@', 'xxxx')
            .replace('@E@', '9'))


COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _scopes(src):
    """The scopes of a program by its ast (the module, every def, every
    comprehension -- each comprehension its own scope, as the language
    defines it; symtable merges inlined comprehensions into the function
    since 3.12, which would forbid legal reuse).  Per scope: the names bound
    in it, the names used in it, and the free names of its inner scopes
    passing through.  -> [(path, sorted identifiers)] in a fixed order."""
    out = []

    def visit(node, path):
        bound, used, kids = set(), set(), []

        def walk(n, top=False):
            if not top and isinstance(n, (ast.FunctionDef, ast.Lambda) + COMPS):
                if isinstance(n, ast.FunctionDef):
                    bound.add(n.name)
                    for dflt in n.args.defaults:
                        walk(dflt)
                elif isinstance(n, COMPS):
                    walk(n.generators[0].iter)          # evaluated in the enclosing scope
                kids.append(n)
                return
            if isinstance(n, ast.Name):
                (bound if isinstance(n.ctx, ast.Store) else used).add(n.id)
            elif isinstance(n, ast.arg):
                bound.add(n.arg)
            for c in ast.iter_child_nodes(n):
                if top and isinstance(node, ast.FunctionDef) and c in node.args.defaults:
                    continue
                if top and isinstance(node, COMPS) and c is node.generators[0].iter:
                    continue
                walk(c)

        if isinstance(node, COMPS):
            for g in node.generators:
                for n in ast.walk(g.target):
                    if isinstance(n, ast.Name):
                        bound.add(n.id)
                for i, g in enumerate(node.generators):
                    if i:
                        walk(g.iter)
                    for c in g.ifs:
                        walk(c)
            for part in ((node.key, node.value) if isinstance(node, ast.DictComp) else (node.elt,)):
                walk(part)
        else:
            walk(node, top=True)
        me = len(out)
        out.append(None)
        free = set()
        for i, k in enumerate(kids):
            kid_ids, kid_bound = visit(k, path + (i,))
            free |= kid_ids - kid_bound
        ids = bound | used | free
        out[me] = (path, sorted(ids))
        return ids, bound

    visit(ast.parse(src), ())
    return out


# Roles of one scope that may share a letter because their lives do not
# overlap (sequential reuse, as the ruled text's t serves the self-dump and
# the line's truth): the self-dump's entry with every role of the input loop
# and the decoded reader; the input loop's roles with the decoded reader,
# bound after the loop; the glyph with the typed line and with the line's
# truth, both read for the last time in the glyph loop's iterable, which is
# evaluated once before the first glyph is bound, and both written again
# before they are read in the next round.  (A candidate that moved the
# counter's increment after the glyph loop, on a line of its own, was dropped
# on 2026-11-06: a line more for 0.3 of a glyph; the owner wants fewer lines.)
# The order tuple no longer shares: d reads it at every bit since 2026-11-06.
_MOD_EARLY, _MOD_LATE = ('Td',), ('Typed', 'Ok', 'Glyph')
SHAREABLE = {frozenset(p) for p in
             [(a, b) for a in _MOD_EARLY for b in _MOD_LATE + ('Out',)] +
             [(b, 'Out') for b in _MOD_LATE] +
             [('Glyph', 'Typed'), ('Glyph', 'Ok')]}


def conflicts(text):
    """Pairs of roles that share a scope (by the ast's scopes) and are not
    SHAREABLE in this text: they must get different letters.  Everything
    else may share one."""
    src = placeholder_free(text)
    share = SHAREABLE
    out = set()
    for _, ids in _scopes(src):
        rs = [i for i in ids if i in BASE_LETTERS]
        for a in rs:
            for b in rs:
                if a < b and frozenset((a, b)) not in share:
                    out.add((a, b))
    return out


def valid_letters(text, letters, conf=None):
    """A letter map is valid when the fixed names are kept, no role is l or a
    capital, and no two conflicting roles share a letter (the renamed
    program is then the template's program: each scope keeps its bindings
    apart; make_typed's proofs and test_identity.py run it)."""
    for r, c in FIXED.items():
        if letters[r] != c:
            return False
    if any(letters[r] not in LETTERS for r in ROLES):
        return False
    for a, b in (conflicts(text) if conf is None else conf):
        if letters[a] == letters[b]:
            return False
    return True


def typed_text(edits, letters, case, orders):
    """The typed program with the placeholders @C1@ @R@ @E@ still in."""
    t = apply_edits(edits)
    t = rename(t, letters)
    return fill(t, case, orders)


def bake(text, N, C1, R):
    """Set the print's constants.  The slice a[:E] that a.py writes in front
    of the reader is d alone since 2026-11-06 (d first, the owner's ruling
    that night): from the start of the text to the end of d's body, the
    first unindented line after line 1, which is the Prog line or another
    statement of the head.  N (the reader's length) is not baked since the
    zero-state decoder (2026-11-03) and is taken for the callers' sake.
    -> (the program, 0, E)."""
    lines = text.split('\n')
    assert lines[0].startswith('def '), 'the text does not start with d'
    m = next(i for i, s in enumerate(lines) if i > 0 and not s.startswith(' '))
    end = sum(len(s) + 1 for s in lines[:m])
    assert '@' not in text[:end], 'a placeholder inside d'
    t = text.replace('@E@', str(end)).replace('@C1@', str(C1)).replace('@R@', R)
    assert t[:end] == text[:end], 'a placeholder before the end of d'
    return t, 0, end


def check_ast_equal(a, b, inverse_a=None, inverse_b=None):
    """ast dumps of two programs equal after mapping each one's names back to
    roles (inverse maps letter/long name -> role are scope-blind, so they are
    applied only where unambiguous: used for the long form, whose names are
    all distinct)."""
    def norm(src, inv):
        tree = ast.parse(src)
        if inv:
            for n in ast.walk(tree):
                if isinstance(n, ast.Name) and n.id in inv:
                    n.id = inv[n.id]
                elif isinstance(n, ast.arg) and n.arg in inv:
                    n.arg = inv[n.arg]
                elif isinstance(n, ast.FunctionDef) and n.name in inv:
                    n.name = inv[n.name]
        return ast.dump(tree, include_attributes=False)
    return norm(a, inverse_a) == norm(b, inverse_b)
