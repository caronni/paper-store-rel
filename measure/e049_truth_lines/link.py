"""link.py: v1's call of a line from its bands, re-expressed for one line's window of cells.

The k-band table (score.k_bands) asks what the lab's finder calls when a line is seen by k bands
only.  The finder's call is the middle of v1's `detect_axis` (reinsert_lines.py lines 509 to 605:
pass 1, pass 2, the merge of pieces, the absorption of short pieces, keep_min, the one-band
correction and the fill) and the index rule of its line table (line 633: the most common index of
the track's located bands).  That code is not a function of its own: it runs inline on the whole
axis, after the per-band Viterbi and before the line fits, so it cannot be called on k drawn
bands.  `tracks_from_thins` below is that code's text, statement for statement, on the bands'
thinned cells as given, with two differences, both stated:

- it runs on the thinned cells of one window of cells (a line's index +- WINDOW_CELLS) rather
  than the whole axis; the linking reaches 2 cells a band and the merge 3, and the next printer
  line stands about 23 cells away, so a window of 6 holds everything that can join the line;
- the index of a kept track is the most common index over all its bands (found and filled), where
  v1 counts the bands whose line fit succeeded (`raw`); a band whose fit fails is not seen here.

kbands.validate checks both against the finder itself: on each variant's own per-band data (every band,
the axis's own denominator) the call here is compared, line by line, with the finder's list.
"""
from __future__ import annotations

from collections import Counter

#: v1's thresholds, as its text has them (reinsert_lines.py lines 513, 523, 526, 553, 571, 578).
PASS1_SHARE: float = 0.5
LINK_MAX_DQ: int = 2
LINK_MAX_GAP_BANDS: int = 3
MERGE_MAX_DQ: int = 3
ABSORB_BELOW_BANDS: int = 12
KEEP_MIN: int = 8
#: The window of cells around a line handed to the call (module doc).
WINDOW_CELLS: int = 6


def tracks_from_thins(thins: dict[int, list[int]], nbands_data: int) -> list[dict[int, int]]:
    """The kept tracks from the bands' thinned cells (band -> sorted cells), v1's lines 509 to 605:
    each track maps band -> cell, a filled band stored as -1 - cell as v1 stores it."""
    bands_sorted = sorted(b for b, t in thins.items() if t)
    # pass 1: lines at one index, found by at least half the bands with data (v1 iterates the
    # cells in ascending order; cells no band thinned cannot reach a positive threshold)
    cnt: Counter[int] = Counter(q for b in bands_sorted for q in thins[b])
    fixed_q = [q for q in sorted(cnt) if cnt[q] >= PASS1_SHARE * nbands_data]
    tracks = [{b: q for b in bands_sorted if q in thins[b]} for q in fixed_q]
    claimed = {b: set(fixed_q) & set(thins[b]) for b in bands_sorted}
    # pass 2: the rest linked from band to band (|index change| <= 2, gaps of up to 3 bands);
    # a band without thinned cells adds nothing in v1's loop, so only the bands with cells run
    wtr: list[dict[int, int]] = []
    for b in bands_sorted:
        rest = [q for q in thins[b] if q not in claimed[b]]
        pairs = []
        for ti, tr in enumerate(wtr):
            lb = max(tr)
            if 1 <= b - lb <= LINK_MAX_GAP_BANDS:
                for q in rest:
                    dq = abs(q - tr[lb])
                    if dq <= LINK_MAX_DQ:
                        pairs.append((dq, b - lb, ti, q))
        pairs.sort()
        used_t: set[int] = set(); used_q: set[int] = set()
        for dq, gap, ti, q in pairs:
            if ti in used_t or q in used_q:
                continue
            wtr[ti][b] = q; used_t.add(ti); used_q.add(q)
        for q in rest:
            if q not in used_q:
                wtr.append({b: q})
    # merge pieces of one line: band sets disjoint and ordered, the end of one within 3 cells of
    # the start of the next (nearest in bands first); two lines at one index each are never merged
    allt: list[dict] = [dict(t, _fixed=True) for t in tracks] + [dict(t, _fixed=False) for t in wtr]

    def bands(t: dict) -> list[int]:
        return sorted(k for k in t if k != '_fixed')
    while True:
        best = None
        for i, A_ in enumerate(allt):
            ba = bands(A_)
            for j, B_ in enumerate(allt):
                if i == j or (A_['_fixed'] and B_['_fixed']):
                    continue
                bb = bands(B_)
                if not ba or not bb or ba[-1] >= bb[0]:
                    continue
                gap = bb[0] - ba[-1]; dq = abs(A_[ba[-1]] - B_[bb[0]])
                if dq <= MERGE_MAX_DQ:
                    key = (gap, dq, -len(ba) - len(bb))
                    if best is None or key < best[0]:
                        best = (key, i, j)
        if best is None:
            break
        _, i, j = best
        A_, B_ = allt[i], allt[j]
        C_ = {k: v for k, v in A_.items() if k != '_fixed'}; C_.update({k: v for k, v in B_.items() if k != '_fixed'})
        C_['_fixed'] = A_['_fixed'] or B_['_fixed']
        allt = [t for k, t in enumerate(allt) if k not in (i, j)] + [C_]
    # a short piece (< 12 bands) wholly within one cell of a line at one index: absorbed as noise
    fixed_t = [t for t in allt if t['_fixed']]
    rest_t = []
    for t in allt:
        bt = bands(t)
        if not t['_fixed'] and len(bt) < ABSORB_BELOW_BANDS:
            host = [f for f in fixed_t if all(abs(t[b] - f[bands(f)[len(bands(f)) // 2]]) <= 1 for b in bt)]
            if host:
                continue
        rest_t.append(t)
    kept = [{b: t[b] for b in bands(t)} for t in rest_t if len(bands(t)) >= KEEP_MIN]
    # one band off by one cell from its two neighbours, which agree (or, at an end, from the next
    # two): set to theirs
    for tr in kept:
        bs = sorted(tr)
        for k in range(len(bs)):
            if 0 < k < len(bs) - 1:
                a_, c_ = tr[bs[k - 1]], tr[bs[k + 1]]
            elif k == 0 and len(bs) > 2:
                a_, c_ = tr[bs[1]], tr[bs[2]]
            elif k == len(bs) - 1 and len(bs) > 2:
                a_, c_ = tr[bs[-2]], tr[bs[-3]]
            else:
                continue
            if a_ == c_ and abs(tr[bs[k]] - a_) == 1:
                tr[bs[k]] = a_
    # fill a band where the line was not found but its neighbours on both sides agree
    for tr in kept:
        bs = sorted(tr)
        for b in range(bs[0], bs[-1] + 1):
            if b in tr:
                continue
            lo = max(x for x in bs if x < b); hi = min(x for x in bs if x > b)
            if tr[lo] == tr[hi]:
                tr[b] = -1 - tr[lo]
    return kept


def track_index(tr: dict[int, int]) -> int:
    """The track's index: its most common cell over its bands, the smallest on a tie (np.unique
    and argmax, as v1's line table takes it)."""
    c = Counter((-1 - q) if q < 0 else q for q in tr.values())
    top = max(c.values())
    return min(q for q, n in c.items() if n == top)


def call(thins_by_band: dict[int, list[int]], nbands_data: int) -> list[int]:
    """The indices the finder calls from these bands' thinned cells (one per kept track)."""
    return [track_index(t) for t in tracks_from_thins(thins_by_band, nbands_data)]


def window(thins: list[list[int]], bands: list[int] | tuple[int, ...], q: int,
           half: int = WINDOW_CELLS) -> dict[int, list[int]]:
    """The given bands' thinned cells within q - half .. q + half."""
    lo, hi = q - half, q + half
    return {int(b): [c for c in thins[b] if lo <= c <= hi] for b in bands}
