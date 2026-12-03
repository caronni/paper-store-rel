"""steplog.py -- the reader search's step log (card 18 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding H2, 2026-11-08): every move
the winner took, written by run_search.search as it applies them, and the
way to apply a move to a text again (r2reader/changeset/land_reader.py
--replay).  Standard library only, so land_reader loads it by path.

Until 2026-11-08 the rewrites were replayed on reader_template.TEMPLATE from
a scratchpad replay.py whose labels were the rewrites' line:col on
intermediate texts, and search.json kept only the final text: a rename that
changed a name's length moved every later column.  Here a move is keyed by a
token's text and its occurrence index on the text it was applied to (the
k-th token with that text, counting every token but the layout ones: NL,
NEWLINE, INDENT, DEDENT), never by line:col.

  a rename move (one per rename phase: the Searcher's net renames)
      {"kind": "rename", "phase": P, "bits": B, "before_sha256": H0, "after_sha256": H1,
       "edits": [{"at": [TEXT, OCC], "new": TEXT2}, ...]}
      every NAME token that changed, applied at once on the phase's text;
  a rewrite move (one per greedy step)
      {"kind": "rewrite", "phase": P, "label": L, "bits": B, "before_sha256": H0, "after_sha256": H1,
       "at": [TEXT, OCC] or null, "skip": K, "old": S, "new": S2}
      the text's one changed span (the common prefix and suffix of the two
      texts cut off): it starts K characters after the start of the anchor
      token (the last token starting at or before it; null: K from the
      text's start), reads S and becomes S2.  The label is the rewrite's own
      (rewrites.gen's line:col, a record only, never used to apply).

apply(text, move) refuses (StepRefused) when a move's token is not on the
text (fewer than OCC + 1 tokens of TEXT) or the span after it does not read
S; record(before, after) checks that its move applied to before gives after
byte for byte.

Since 2026-11-09 (card 17 of the same review): a phase the owner's key
refuses is taken back (Log.mark before the phase, Log.revert after it), so
the log keeps only the moves of the winner, and its replay still gives the
candidate byte for byte."""
from __future__ import annotations

import hashlib
import io
import json
import os
import tokenize

FORMAT = 'reader-steps/1'
LAYOUT = frozenset((tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT,
                    tokenize.ENCODING, tokenize.ENDMARKER))


class StepRefused(Exception):
    """A move does not find its token, or its span, on the text."""


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def toks(text: str) -> list[tuple[str, int, int, int]]:
    """The tokens but the layout ones: (text, start, end, type), as character offsets."""
    offs = [0]
    for ln in text.split('\n'):
        offs.append(offs[-1] + len(ln) + 1)
    out = []
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        if t.type in LAYOUT or not t.string:
            continue
        out.append((t.string, offs[t.start[0] - 1] + t.start[1], offs[t.end[0] - 1] + t.end[1], t.type))
    return out


def keys(tt: list[tuple[str, int, int, int]]) -> list[list]:
    """[text, occurrence index] of each token of tt."""
    seen: dict[str, int] = {}
    out = []
    for s, *_ in tt:
        out.append([s, seen.get(s, 0)])
        seen[s] = seen.get(s, 0) + 1
    return out


def find(tt: list[tuple[str, int, int, int]], at: list) -> int:
    """The index in tt of the token keyed at = [text, occ]; StepRefused when it is not there."""
    s, occ = at
    hits = [i for i, t in enumerate(tt) if t[0] == s]
    if occ >= len(hits):
        raise StepRefused(f'the token {s!r} #{occ} is not on the text ({len(hits)} of them)')
    return hits[occ]


def rename_move(before: str, after: str) -> list[dict]:
    """The edits of a pure rename: every NAME token whose text changed."""
    a, b = toks(before), toks(after)
    assert len(a) == len(b), 'a rename that changes the token count'
    ka = keys(a)
    edits = []
    for k, (x, y) in enumerate(zip(a, b)):
        if x[0] != y[0]:
            assert x[3] == y[3] == tokenize.NAME, ('a rename that changes a token other than a name', x, y)
            edits.append(dict(at=ka[k], new=y[0]))
    return edits


def rewrite_move(before: str, after: str) -> dict:
    """The one changed span of a rewrite, keyed by its anchor token."""
    n = min(len(before), len(after))
    p = 0
    while p < n and before[p] == after[p]:
        p += 1
    s = 0
    while s < n - p and before[-1 - s] == after[-1 - s]:
        s += 1
    tt = toks(before)
    ka = keys(tt)
    anchor = max((i for i, t in enumerate(tt) if t[1] <= p), default=None)
    at, skip = (None, p) if anchor is None else (ka[anchor], p - tt[anchor][1])
    return dict(at=at, skip=skip, old=before[p:len(before) - s], new=after[p:len(after) - s])


def span(text: str, move: dict) -> tuple[int, int]:
    """The character span a rewrite move replaces on text; StepRefused when not found."""
    p = move['skip'] if move['at'] is None else toks(text)[find(toks(text), move['at'])][1] + move['skip']
    q = p + len(move['old'])
    if text[p:q] != move['old']:
        where = 'the text\'s start' if move['at'] is None else f'the token {move["at"][0]!r} #{move["at"][1]}'
        raise StepRefused(f'{move.get("label", "a rewrite")}: {move["skip"]} characters after {where} the text '
                          f'reads {text[p:q]!r}, the move expects {move["old"]!r}')
    return p, q


def apply(text: str, move: dict) -> str:
    """text with the move applied; StepRefused when a token or span is not found."""
    if move['kind'] == 'rewrite':
        p, q = span(text, move)
        return text[:p] + move['new'] + text[q:]
    if move['kind'] != 'rename':
        raise StepRefused(f'a move of kind {move["kind"]!r}')
    tt = toks(text)
    put = []
    for e in move['edits']:
        k = find(tt, e['at'])
        if tt[k][3] != tokenize.NAME:
            raise StepRefused(f'the token {e["at"][0]!r} #{e["at"][1]} is not a name')
        put.append((tt[k][1], tt[k][2], e['new']))
    for a, b, new in sorted(put, reverse=True):
        text = text[:a] + new + text[b:]
    return text


def record(before: str, after: str, kind: str, **info) -> dict:
    """The move from before to after, checked: apply(before, move) == after."""
    move = dict(kind=kind, **info, before_sha256=sha(before), after_sha256=sha(after))
    if kind == 'rename':
        move['edits'] = rename_move(before, after)
    else:
        move.update(rewrite_move(before, after))
    assert apply(before, move) == after, ('the step log does not reproduce its move', kind, info)
    return move


class Log:
    """The step log of one search, rewritten to path after every move."""

    def __init__(s, path: str, start: str, reader: str):
        s.path = path
        s.doc = dict(format=FORMAT, reader=reader, start_sha256=sha(start), start_bytes=len(start.encode()),
                     moves=[], final_sha256=sha(start), candidate_sha256=None)
        s.cur = start
        s.dump()

    def add(s, after: str, kind: str, **info) -> None:
        if after == s.cur:
            return
        s.doc['moves'].append(record(s.cur, after, kind, **info))
        s.cur = after
        s.doc['final_sha256'] = sha(after)
        s.dump()

    def mark(s) -> tuple[int, str]:
        """The log's state before a phase (card 17, 2026-11-09): revert(mark) takes the phase back."""
        return len(s.doc['moves']), s.cur

    def revert(s, mark: tuple[int, str]) -> None:
        """Drop every move logged after mark (a phase the owner's key refused) and rewrite the log."""
        n, text = mark
        del s.doc['moves'][n:]
        s.cur = text
        s.doc['final_sha256'] = sha(text)
        s.dump()

    def candidate(s, text: str) -> None:
        s.doc['candidate_sha256'] = sha(text)
        s.dump()

    def dump(s) -> None:
        tmp = s.path + '.tmp'
        with open(tmp, 'w') as f:
            json.dump(s.doc, f, indent=1)
            f.write('\n')
        os.replace(tmp, s.path)


def replay(start: str, doc: dict) -> str:
    """start with every move of the log doc applied in order."""
    if doc.get('format') != FORMAT:
        raise StepRefused(f'not a step log of format {FORMAT}: {doc.get("format")!r}')
    text = start
    for n, m in enumerate(doc['moves']):
        try:
            text = apply(text, m)
        except StepRefused as e:
            raise StepRefused(f'move {n} ({m["kind"]}{" " + m["label"] if "label" in m else ""}): {e}') from None
    return text
