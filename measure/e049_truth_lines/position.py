"""position.py: which reference line a variant's line stands at, by its points in scan px.

The score matches lines by cell index (score.match).  An index alone does not say whether a
variant's line is the scanner's joint or the printer line beside it: on page 7 the joint of cell
columns 741 to 746 stands about 4 px (half a cell) from the printer line 744, and v1 can give
either the index 743 or 744.  So every measured point of a variant's line is put to the nearest
reference line of its axis, printer line or joint, and a line's IDENTITY is the reference line that
holds most of its points.

- A measured point: v1 adds a pair of points 1 px apart in u where a line's index changes (the
  step drawn between two bands); those pairs are not measurements and are left out.
- The variant's LOCAL OFFSET: a line found from one plane stands off the three-plane reference by
  that plane's own amount (up to about 2.3 px in tile columns 10 to 12 for cyan, T6), which is half
  the joint-to-line distance; so the variant's own offset near the line is taken off first.  It is
  the median of the per-line median offsets (score.offsets) of the variant's lines found at their
  index within LOCAL_CELLS of the line's index, the reach doubled until at least LOCAL_MIN_LINES
  lines lie within it (at most LOCAL_DOUBLINGS times; none found: 0).
- A point belongs to the nearest reference line (evaluated with v1's Lines.evaluate within its own
  u range widened by one band) if it lies within POINT_TOL_PX of it after the local offset.
- IDENTITY: the reference line that holds more than half of the line's measured points (and at
  least IDENTITY_MIN_POINTS); else none.  MIXED: a second reference line holds at least
  IDENTITY_MIN_POINTS points.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

from measure.e049_truth_lines import inputs

#: Half a 600-dpi dot at 2400 dpi; the joint stands about 4 px from its printer line (T5).
POINT_TOL_PX: float = 2.0
#: A reference line is evaluated within its own points' u range widened by about one band (a
#: tile is 64 cells of about 7.84 px).
REF_U_MARGIN_PX: float = 500.0
#: Reference lines further than this in cell index from a variant line are not looked at (one cell
#: is about 7.84 px, so 4 cells is about 31 px, far beyond POINT_TOL_PX).
REF_INDEX_REACH: int = 4
LOCAL_CELLS: int = 64
LOCAL_MIN_LINES: int = 2
LOCAL_DOUBLINGS: int = 4
IDENTITY_MIN_POINTS: int = 2
#: Two of a line's measured points closer than this in u are one of v1's step pairs.
STEP_PAIR_DU_PX: float = 1.5

Key = tuple[str, int]


def measured(points: list) -> np.ndarray:
    """[n, 2] the line's measured points (u, v), v1's step pairs left out."""
    p = np.array(points, float).reshape(-1, 2)
    if len(p) < 2:
        return p
    p = p[np.argsort(p[:, 0], kind='stable')]
    pair = np.zeros(len(p), bool)
    close = np.diff(p[:, 0]) <= STEP_PAIR_DU_PX
    pair[1:] |= close; pair[:-1] |= close
    return p[~pair]


def key_of(line: dict) -> Key:
    """('joint', index) for a reference line v1 reports wandering, else ('line', index)."""
    return ('joint' if line['wandering'] else 'line', int(line['index']))


class Reference:
    """The reference lines of one axis, ready to be evaluated at a variant's points."""

    def __init__(self, ref_lines: list[dict]) -> None:
        self.lines = list(ref_lines)
        self.keys = [key_of(l) for l in self.lines]
        self.pts = [np.array(l['points'], float) for l in self.lines]
        self.urange = [(float(p[:, 0].min()) - REF_U_MARGIN_PX, float(p[:, 0].max()) + REF_U_MARGIN_PX)
                       for p in self.pts]
        self.lo = np.array([l['index_range'][0] for l in self.lines]); self.hi = np.array([l['index_range'][1] for l in self.lines])

    def near(self, var_line: dict) -> list[int]:
        """The reference lines within REF_INDEX_REACH cells of the variant line's index range."""
        a, b = var_line['index_range']
        return np.where((self.hi >= a - REF_INDEX_REACH) & (self.lo <= b + REF_INDEX_REACH))[0].tolist()

    def assign(self, var_line: dict, local_px: float) -> list[Key | None]:
        """Each measured point of the variant line: the reference line it belongs to, or None."""
        P = measured(var_line['points'])
        if not len(P):
            return []
        cand = self.near(var_line)
        D = np.full((len(cand), len(P)), np.inf)
        for r, ci in enumerate(cand):
            lo, hi = self.urange[ci]
            inside = (P[:, 0] >= lo) & (P[:, 0] <= hi)
            if inside.any():
                D[r, inside] = np.abs(P[inside, 1] - local_px
                                      - inputs.v1().Lines.evaluate(self.pts[ci], P[inside, 0]))
        out: list[Key | None] = []
        for k in range(len(P)):
            if not len(cand):
                out.append(None); continue
            r = int(np.argmin(D[:, k]))
            out.append(self.keys[cand[r]] if D[r, k] <= POINT_TOL_PX else None)
        return out

    def assign_with_u(self, var_line: dict, local_px: float) -> list[tuple[float, Key | None]]:
        P = measured(var_line['points'])
        return list(zip(P[:, 0].tolist(), self.assign(var_line, local_px))) if len(P) else []


def identity(assigned: list[Key | None]) -> dict[str, object]:
    """The identity of a line from its points' reference lines (module doc)."""
    c = Counter(k for k in assigned if k is not None)
    top = c.most_common()
    ident: Key | None = None
    if top and top[0][1] >= IDENTITY_MIN_POINTS and 2 * top[0][1] > len(assigned):
        ident = top[0][0]
    mixed = sum(1 for _, n in top if n >= IDENTITY_MIN_POINTS) >= 2
    return dict(identity=ident, mixed=mixed, points=len(assigned), assigned=sum(c.values()),
                counts={f'{k[0]} {k[1]}': n for k, n in top})


class LocalOffset:
    """The variant's local offset at a cell index (module doc), from its lines found at index."""

    def __init__(self, per_line_px: dict[int, float]) -> None:
        self.q = np.array(sorted(per_line_px), float)
        self.v = np.array([per_line_px[int(q)] for q in self.q], float)

    def __call__(self, q: float) -> tuple[float, int, int]:
        """(offset px, lines used, reach in cells)."""
        reach = LOCAL_CELLS
        for _ in range(LOCAL_DOUBLINGS + 1):
            sel = np.abs(self.q - q) <= reach
            if sel.sum() >= LOCAL_MIN_LINES:
                return float(np.median(self.v[sel])), int(sel.sum()), reach
            reach *= 2
        return 0.0, 0, 0
