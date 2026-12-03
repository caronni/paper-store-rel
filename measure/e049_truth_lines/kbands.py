"""kbands.py: what a line seen by k bands is called, the vote stand-in and the finder's own call.

For k = 1, 2, 3, 5, 8, 12, DRAWS draws of k bands among a printer line's bands with data (without
replacement), each draw judged under two calls from the same draws:

- the VOTE, a stand-in: at least half of the k drawn bands have a thinned cell at the cell (cnt >=
  0.5 k).  It is the rule of v1's pass 1 with the k drawn bands as its denominator; the finder's
  own denominator is the axis's bands with data (26 of 52 for the columns of page 7), so the vote
  is what a finder with a per-line denominator and no keep_min would call, not what v1 calls;
- the FINDER: v1's own call (link.tracks_from_thins, its pass 1 with the variant axis's own
  denominator, pass 2, the merge, the absorption, keep_min = 8, the one-band correction, the fill
  and the track's most common index) on the drawn bands' thinned cells within the line's window.
  A kept track needs keep_min distinct bands, each with a thinned cell in the window, so from fewer
  than 8 bands the finder calls nothing: for k < 8 it is not run and its rates are that (0 right).

right = a call at the line's index; wrong = no call there, a call at index - 1 or + 1; none =
neither; double = a call at the index and one at a neighbour (two lines where one stands).  The
printer lines whose index lies within JOINT_REACH cells of a joint's index range are left out (a
joint beside a line is a second, true line in the same window) and listed.  False lines: for the
cells examined for false lines (score.exclusion), DRAWS draws of k among each cell's bands with
data; false = the cell called (the vote: cnt >= 0.5 k at the cell; the finder: a kept track whose
index is the cell).  A track's cells come only from thinned cells (the correction and the fill copy
a neighbour's cell), so a draw with no thinned cell at the cell cannot call it: such draws and cells
are counted without running the call.

Each variant and axis draws from its own generator, numpy default_rng(SeedSequence([seed,
crc32(variant name), axis number])), so a variant's rates do not depend on which variants were
scored before it.
"""
from __future__ import annotations

import zlib

import numpy as np

from measure.e049_truth_lines import link

KS: tuple[int, ...] = (1, 2, 3, 5, 8, 12)
JOINT_REACH: int = 2


def generator(seed: int, variant: str, axis_number: int) -> np.random.Generator:
    """The variant and axis's own generator (module doc)."""
    return np.random.default_rng(np.random.SeedSequence([seed, zlib.crc32(variant.encode()), axis_number]))


def near_joint(q: int, joints: list[dict]) -> bool:
    return any(j['index_range'][0] - JOINT_REACH <= q <= j['index_range'][1] + JOINT_REACH for j in joints)


def k_bands(printer: list[dict], joints: list[dict], D: np.ndarray, Tm: np.ndarray, thins: list[list[int]],
            nbands_data: int, ex: np.ndarray, rng: np.random.Generator, draws: int) -> dict[str, object]:
    """The k-band table of the module doc for one variant and axis.  D [bands, N] the bands with
    data (score.has_data), Tm [bands, N] the thinned cells, thins the same as lists, ex [N] the
    cells excluded from the false-line count (score.exclusion)."""
    nb, N = D.shape
    scored = [l for l in printer if not near_joint(l['index'], joints)]
    left_out = [l['index'] for l in printer if near_joint(l['index'], joints)]
    rows: dict[str, object] = {}
    for k in KS:
        n_lines = 0
        tally = {r: dict(right=0, wrong=0, none=0, double=0) for r in ('vote', 'finder')}
        for l in scored:
            q = l['index']
            bands = np.where(D[:, q])[0]
            if len(bands) < k:
                continue
            n_lines += 1
            ind = np.stack([Tm[bands, q - 1], Tm[bands, q], Tm[bands, q + 1] if q + 1 < N
                            else np.zeros(len(bands), bool)], 1)
            pick = np.argsort(rng.random((draws, len(bands))), axis=1)[:, :k]
            cnt = ind[pick].sum(1)                                     # [draws, 3]
            r = cnt[:, 1] >= 0.5 * k
            nb_ = (cnt[:, 0] >= 0.5 * k) | (cnt[:, 2] >= 0.5 * k)
            t = tally['vote']
            t['right'] += int(r.sum()); t['wrong'] += int((~r & nb_).sum()); t['none'] += int((~r & ~nb_).sum())
            t['double'] += int((r & nb_).sum())
            t = tally['finder']
            if k < link.KEEP_MIN:
                t['none'] += draws
                continue
            win = link.window(thins, bands.tolist(), q)
            for d in range(draws):
                called = set(link.call({int(bands[i]): win[int(bands[i])] for i in pick[d]}, nbands_data))
                right = q in called; nbr = (q - 1) in called or (q + 1) in called
                t['right'] += int(right); t['wrong'] += int(not right and nbr)
                t['none'] += int(not right and not nbr); t['double'] += int(right and nbr)
        tot = n_lines * draws
        # false lines: every examined cell with at least k bands with data
        cells = np.where(~ex & (D.sum(0) >= k))[0]
        n_false = dict(vote=0, finder=0); finder_runs = 0
        for c in cells:
            bands = np.where(D[:, c])[0]
            at_c = Tm[bands, c]
            pick = np.argsort(rng.random((draws, len(bands))), axis=1)[:, :k]
            s = at_c[pick].sum(1)
            n_false['vote'] += int((s >= 0.5 * k).sum())
            if k < link.KEEP_MIN or not at_c.any():
                continue
            win = link.window(thins, bands.tolist(), int(c))
            for d in np.where(s > 0)[0]:
                finder_runs += 1
                if int(c) in link.call({int(bands[i]): win[int(bands[i])] for i in pick[d]}, nbands_data):
                    n_false['finder'] += 1
        row: dict[str, object] = dict(k=k, lines=n_lines, draws=tot, false_cells=int(len(cells)),
                                      false_draws=int(len(cells) * draws), finder_false_draws_run=finder_runs)
        for rule in ('vote', 'finder'):
            t = tally[rule]; pre = '' if rule == 'vote' else 'finder_'
            row.update({pre + 'right_rate': round(t['right'] / tot, 4) if tot else None,
                        pre + 'wrong_rate': round(t['wrong'] / tot, 4) if tot else None,
                        pre + 'none_rate': round(t['none'] / tot, 4) if tot else None,
                        pre + 'double_rate': round(t['double'] / tot, 4) if tot else None,
                        pre + 'false_rate': round(n_false[rule] / (len(cells) * draws), 5) if len(cells) else None,
                        pre + 'false_per_100_cells': round(100 * n_false[rule] / (len(cells) * draws), 3) if len(cells) else None})
        row['need_bands_vote'] = 0.5 * k
        rows[str(k)] = row
    return dict(rows=rows, lines_left_out_beside_a_joint=left_out, finder_denominator_bands=nbands_data,
                finder_pass1_threshold_bands=link.PASS1_SHARE * nbands_data)


def validate(printer: list[dict], var_lines: list[dict], thins: list[list[int]], D: np.ndarray,
             nbands_data: int) -> dict[str, object]:
    """link's call against the finder itself on the variant's own per-band data: for every
    reference printer line, the call from every band's thinned cells in the line's window with the
    axis's own denominator ('all bands') and from the bands with data at the line only ('bands with
    data', the population the draws take from), each against whether the finder's list holds a line
    at that index."""
    listed = {int(v['index']) for v in var_lines}
    out: dict[str, object] = {}
    for name in ('all_bands', 'bands_with_data'):
        agree = 0; differ = []
        for l in printer:
            q = l['index']
            bands = list(range(len(thins))) if name == 'all_bands' else np.where(D[:, q])[0].tolist()
            called = q in link.call(link.window(thins, bands, q), nbands_data)
            if called == (q in listed):
                agree += 1
            else:
                differ.append(dict(index=q, called_here=called, in_finder_list=q in listed))
        out[name] = dict(lines=len(printer), agree=agree, differ=differ)
    return out
