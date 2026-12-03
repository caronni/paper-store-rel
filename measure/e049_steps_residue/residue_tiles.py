"""residue_tiles.py: part 3's tiles, the certified tile-planes against the uncertified ones.

A tile-plane is (tile row, tile col, plane) of the page's 52 x 36 tiles of 64 cells; every tile of
every plane carries a symbol (the print manifest: n_symbols_total 39,312 = 7 pages x 3 planes x
1,872); it is certified where a `Certificate` fact of the page names it.

Per tile, three readings:

- COVERAGE: the share of its cells inside the union of the placed windows' page extents (each
  window's own frame, `CellFrame.window_cells`), any level; a tile is covered when every cell is.
- THE SLICES ON ITS LINES: for every lab line through the tile, whether some placement whose
  extent overlaps the tile and holds the line's cell carries it EXACT (part 2's pairs, offset 0);
  a covered tile is "held exact" when every one of its lines is, "held wrong" when at least one of
  its lines is held by overlapping placements only off by a cell or more, or missed.
- THE DISTANCE to the nearest profile error of each class (part 1's physical items), in page
  cells along the error's axis (0: through the tile); a row error's page row and a column error's
  page col at the tile's centre, through the lab's index where the item is a lab line and through
  the lab's mean-lattice affine otherwise (its rms is 9 px, about a cell).
"""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from holo.receiver.lib import page_map
from measure.e049_steps_residue.record import TILE_CELLS, LabTruth, RunRecord
from measure.e049_steps_residue.residue_lines import level_name, position_on
from measure.e049_steps_residue.slices import window_extent

PLANES = ('C', 'M', 'Y')
#: The distance bins (page cells): 0 an error through the tile; a tile is 64 cells, a 200-cell
#: window's step 160.
DIST_BINS_CELLS = (0, 1, 33, 65, 161, 321, 10 ** 6)
#: A tile this far (cells) from every error of a class is its baseline: past a tile's width beside
#: the tile's own edge, so that no window holding both the error and the tile is ruled out by it alone.
FAR_CELLS = 65


def error_page_position(e: dict, lab: LabTruth, tile_centre_rc: tuple[float, float]) -> float:
    """The error's page position (cells, by edge) along its axis at a tile's centre."""
    if e.get('lab_index') is not None:
        return float(e['lab_index']) + 1.0           # the END: the edge after the thinned cell
    r, c = tile_centre_rc
    y, x = lab.native_of_page(np.array([r]), np.array([c]))
    v = position_on(e, e['axis'], float(x[0] if e['axis'] == 'rows' else y[0]))
    if e['axis'] == 'rows':
        pr, _ = lab.page_of_native(np.array([v]), x)
        return float(pr[0])
    _, pc = lab.page_of_native(y, np.array([v]))
    return float(pc[0])


def bin_labels() -> list[str]:
    b = DIST_BINS_CELLS
    labels = [f'{b[i]}..{b[i + 1] - 1}' if b[i + 1] < 10 ** 6 else f'>= {b[i]}' for i in range(len(b) - 1)]
    labels[0] = '0 (through the tile)'
    return labels


def tiles_part(run: RunRecord, lab: LabTruth, errs: list[dict], slice_windows: list[dict],
               page: int) -> dict:
    n_rows, n_cols = lab.field_cells_yx
    ty_n, tx_n = n_rows // TILE_CELLS, n_cols // TILE_CELLS
    certified = {(int(c.ty), int(c.tx), str(c.stream_id)) for c in run.certificates if int(c.page) == page}
    union = np.zeros((n_rows, n_cols), bool)
    union_by_level = np.zeros((len(run.levels_ppc), n_rows, n_cols), bool)
    by_key = {(w['key'][0], w['key'][1], tuple(w['key'][2])): w for w in slice_windows}
    # per tile, per axis, per lab line: held exact by some overlapping placement / held at all
    held_exact: dict = defaultdict(set)
    held: dict = defaultdict(set)
    for p in run.placements:
        if int(p.page) != page:
            continue
        ext = p.window_id[3]
        shape = (int(ext[2]) - int(ext[0]), int(ext[3]) - int(ext[1]))
        frame = page_map.CellFrame.window_cells(p.rot_k, shape, p.page_origin_yx)
        lo, hi = window_extent(frame, shape)
        r0, c0 = max(int(lo[0]), 0), max(int(lo[1]), 0)
        r1, c1 = min(int(hi[0]) + 1, n_rows), min(int(hi[1]) + 1, n_cols)
        if r1 <= r0 or c1 <= c0:
            continue
        union[r0:r1, c0:c1] = True
        union_by_level[int(p.level_index), r0:r1, c0:c1] = True
        w = by_key[(int(p.level_index), int(p.region_index), tuple(int(v) for v in ext))]
        exact = {ax: {l for s, l in w['axes'][ax]['pairs'] if s == l} for ax in ('rows', 'cols')}
        inside = {ax: set(w['axes'][ax]['lab_in_extent']) for ax in ('rows', 'cols')}
        for ty in range(r0 // TILE_CELLS, (r1 - 1) // TILE_CELLS + 1):
            for tx in range(c0 // TILE_CELLS, (c1 - 1) // TILE_CELLS + 1):
                band = {'rows': (ty * TILE_CELLS, (ty + 1) * TILE_CELLS),
                        'cols': (tx * TILE_CELLS, (tx + 1) * TILE_CELLS)}
                for ax in ('rows', 'cols'):
                    a0, a1 = band[ax]
                    for t in inside[ax]:
                        if a0 <= t < a1:
                            held[(ty, tx)].add((ax, t))
                            if t in exact[ax]:
                                held_exact[(ty, tx)].add((ax, t))
    cover = union.reshape(ty_n, TILE_CELLS, tx_n, TILE_CELLS).mean(axis=(1, 3))
    covered = cover >= 1.0
    state = np.empty((ty_n, tx_n), object)
    for ty in range(ty_n):
        for tx in range(tx_n):
            if not covered[ty, tx]:
                state[ty, tx] = 'not fully covered'
            elif held[(ty, tx)] and held[(ty, tx)] == held_exact[(ty, tx)]:
                state[ty, tx] = 'covered, every line held exact'
            else:
                state[ty, tx] = 'covered, a line held only wrong'
    classes = sorted({e['class'] for e in errs})
    dist = {cls: np.full((ty_n, tx_n), np.inf) for cls in classes + ['any']}
    for ty in range(ty_n):
        r0, r1 = ty * TILE_CELLS, (ty + 1) * TILE_CELLS
        for tx in range(tx_n):
            c0, c1 = tx * TILE_CELLS, (tx + 1) * TILE_CELLS
            centre = (0.5 * (r0 + r1), 0.5 * (c0 + c1))
            for e in errs:
                v = error_page_position(e, lab, centre)
                a0, a1 = (r0, r1) if e['axis'] == 'rows' else (c0, c1)
                d = max(0.0, a0 - v, v - a1)
                dist[e['class']][ty, tx] = min(dist[e['class']][ty, tx], d)
                dist['any'][ty, tx] = min(dist['any'][ty, tx], d)
    cert = {pl: np.array([[(ty, tx, pl) in certified for tx in range(tx_n)] for ty in range(ty_n)])
            for pl in PLANES}
    states = ('not fully covered', 'covered, a line held only wrong', 'covered, every line held exact')
    out: dict = {'tiles': int(ty_n * tx_n), 'tile_planes': int(3 * ty_n * tx_n),
                 'certified': {pl: int(cert[pl].sum()) for pl in PLANES},
                 'fully_covered_tiles': int(covered.sum()),
                 'fully_covered_tiles_by_level': {
                     level_name(run, i): int((union_by_level[i].reshape(ty_n, TILE_CELLS, tx_n, TILE_CELLS)
                                              .mean(axis=(1, 3)) >= 1.0).sum()) for i in range(len(run.levels_ppc))},
                 'cells_covered_share': float(union.mean()),
                 'by_state': {s: {'tiles': int((state == s).sum()),
                                  **{pl: int((cert[pl] & (state == s)).sum()) for pl in PLANES}} for s in states},
                 'by_distance': {}, 'through_vs_far': {}, 'far_cells': FAR_CELLS}
    labels = bin_labels()
    b = DIST_BINS_CELLS
    for cls in classes + ['any']:
        D = dist[cls]
        rows = {}
        for i, name in enumerate(labels):
            m = (D >= b[i]) & (D < b[i + 1])
            rows[name] = {'tiles': int(m.sum()), 'covered': int((m & covered).sum()),
                          **{pl: int((cert[pl] & m).sum()) for pl in PLANES},
                          **{f'{pl} covered': int((cert[pl] & m & covered).sum()) for pl in PLANES}}
        out['by_distance'][cls] = rows
        through = D == 0
        far = D >= FAR_CELLS
        acc = {}
        for pl in PLANES:
            base = float(cert[pl][far].mean()) if far.any() else None
            n_through = int(through.sum())
            got = int((cert[pl] & through).sum())
            acc[pl] = {'tiles_through': n_through, 'certified_through': got,
                       'uncertified_through': n_through - got,
                       'uncertified_total': int((~cert[pl]).sum()),
                       'baseline_share_at_or_past_far': base,
                       'excess_uncertified_through': None if base is None else base * n_through - got}
        out['through_vs_far'][cls] = acc
    lines_per_tile = Counter()
    for ty in range(ty_n):
        nr = int(((lab.rows_index >= ty * TILE_CELLS) & (lab.rows_index < (ty + 1) * TILE_CELLS)).sum())
        for tx in range(tx_n):
            nc = int(((lab.cols_index >= tx * TILE_CELLS) & (lab.cols_index < (tx + 1) * TILE_CELLS)).sum())
            lines_per_tile[f'{nr} rows, {nc} cols'] += 1
    out['lab_lines_through_a_tile'] = dict(lines_per_tile.most_common())
    out['map'] = tile_map(state, cert)
    out['map_column_header'] = column_header(lab, errs, tx_n)
    return out


def tile_map(state: np.ndarray, cert: dict) -> list[str]:
    """One character per tile: the number of planes certified (0 to 3) on a fully covered tile whose
    every line some overlapping placement holds exact; 'a' to 'd' (0 to 3 planes) on a fully covered
    tile with a line held only wrong; '.', ':', '+', '#' (0 to 3 planes) on a tile not fully covered."""
    out = []
    for ty in range(state.shape[0]):
        s = ''
        for tx in range(state.shape[1]):
            n = sum(int(cert[pl][ty, tx]) for pl in PLANES)
            st = state[ty, tx]
            s += ('.:+#'[n] if st == 'not fully covered' else 'abcd'[n] if st == 'covered, a line held only wrong'
                  else '0123'[n])
        out.append(s)
    return out


def column_header(lab: LabTruth, errs: list[dict], tx_n: int) -> str:
    """Per tile column: 'J' a lab joint the profile wrote as a line crosses it, 'o' a column line the
    profile placed off the constant, 'j' a lab joint the profile holds, '-' none (first match wins)."""
    s = ''
    mid_r = 0.5 * lab.field_cells_yx[0]
    as_line = [e for e in errs if e['class'] == 'joint_as_line']
    off = [e for e in errs if e['class'] == 'off_constant' and e['axis'] == 'cols']
    for tx in range(tx_n):
        c0, c1 = tx * TILE_CELLS, (tx + 1) * TILE_CELLS
        centre = (mid_r, 0.5 * (c0 + c1))

        def through(e: dict) -> bool:
            v = error_page_position(e, lab, centre)
            return c0 <= v < c1
        joints_here = []
        for x in lab.joints_x_px:
            y, _ = lab.native_of_page(np.array([mid_r]), np.array([0.5 * (c0 + c1)]))
            _, pc = lab.page_of_native(y, np.array([x]))
            joints_here.append(c0 <= pc[0] < c1)
        s += ('J' if any(through(e) for e in as_line) else 'o' if any(through(e) for e in off)
              else 'j' if any(joints_here) else '-')
    return s
