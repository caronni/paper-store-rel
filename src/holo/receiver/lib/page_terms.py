"""The print's and the scanner's terms of one pose, and their arithmetic.

STEP-TERMS-PLAN section 1 (the model) and section 5 (the mapping).  A pose
(`page_map.Pose`) carries its window's terms in its own frame, as `Terms`;
this module is their arithmetic and nothing else, split beside
`lib/page_map` along its seam (the pose and its doors there, the terms'
sums here), so that one pair of modules names the mapping and no reader
names either term (pinned, `test_h3_page_map_terms`).

THE PRINT'S TERM, D.  Per local axis of the pose's cells, a sorted list of
stepped cells t, each with its size d in dots and its sign s (+1 a dropped
dot line: the cell keeps k - d of its k dots; -1 a repeated one: it holds
k + d), and the step in cells 1/k (`step_cells`, k the format's dots per
cell, `color_sites.cell_dots_of`).  With sigma = s d / k and u the position
along the axis in cells BY EDGE (a cell index's centre at u = index + 1/2):

    D(u) = - sum over lines with t + 1 <= u of sigma
           - sigma (u - t)          for the line with t <= u < t + 1

continuous and piecewise linear, its breakpoints at the stepped cells'
edges: the thinned cell's centre sits half its lost dot early, every cell
after it the whole dot.  The pose absorbs D's affine part over its window
(MAPPING-PLAN section 0: what is affine over a window belongs to the pose):
with `line_yx` per axis D's least-squares line over the window's PLANNED
cells' centres (slope a and offset b in the pose's own cell coordinates,
where a cell's centre is its integer index), c + D(c) = (1 + a) c + b +
(D - line)(c), the pose's 2 x 2 holds the device lattice times (1 + a) and
its origin the b, and the term it carries in its own cells is

    D_w = (D - line) / (1 + a)

so that J_pose (c + D_w(c)) + o_pose is the device lattice's
J (c + D(c)) + o exactly.  To first order in a it is D - line, the plan's
spelling (STEP-TERMS-PLAN section 1); the division is the exact form: on
the K stepped fixtures' 200-cell windows (`test_h3_page_map_terms`, a up
to 0.021) the plan's spelling puts the cells' centres up to 0.053 px
(0.009 cell) off the print and this one under 5e-13 px (measured
2026-11-21).  D_w sums to zero over the planned centres (`print_line`).
Cell to pixel displaces the cell, v = c + D_w(c) (`print_shift`),
strictly increasing while every thinned cell keeps a dot (d < k,
checked).  S needs no such division: it
is a px displacement added to px, so its gauge line in the pose's px is
S's own (`scan_line`).

THE SCANNER'S TERM, S.  Per raster axis of the pose's pixels, a sorted list
of joints X with a signed size l in px (+ lost, - doubled):
S(x) = - sum{l : X <= x}, x the pose's own pixel before the scanner (the
model's x; x' = x + S(x) is the scan).  X is the edge before the first
device px after the band: a lossy joint's band is the device px
[X - l, X), which no scan px shows; a doubling one's the px [X - |l|, X),
which the scan shows twice (`_h3_sims_steps`' convention, the plan's S on
the px that survive).  The pose absorbs S's affine part over its window:
S_w = S - line, `joint_line_yx` per axis being S's least-squares line over
the window's raster span on that axis, continuous, so S_w integrates to
zero over the span (`scan_line`; continuous rather than over the cells'
pixels so that a joint's device position, which the gauge enters, is a
smooth fixed point, `device_joints`).  Cell to pixel adds S_w to the
finished point, x' = x + S_w(x) (`scan_shift`); pixel to cell inverts it
(`scan_inverse`): a scan px at or past a joint's SEAM, the lower of the
joint's two images (the first scan px after a lossy band, the first of a
doubled band), is taken after the joint, so every scan px has its one
device px, a doubled band's px the device px it repeats.  A device px
inside a lossy band is in no scan px: its image is a px that shows another
device px, and the inverse returns that one.  It is the one place the
round trip cannot hold, by the physics; the plan's invariant 2 holds on
every px the scan shows.

Nothing here knows a Pose or the data model.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

#: The fixed point of a joint's device position (`device_joints`): it
#: stops when no position moves by more than this, in px; the gauge's
#: dependence on a position is about l / span (3 px over a 1600 px
#: window, 0.002, inf.), and six or seven steps reach it on the planted
#: windows of `test_h3_page_map_terms` (counted 2026-11-21, 72 solves).
#: An arithmetic tolerance, not a fit.
DEVICE_JOINT_TOLERANCE_PX: float = 1e-11
DEVICE_JOINT_MAX_STEPS: int = 60
#: The stepped cells' assignment (`assign_steps`) is iterated with its
#: gauge until no cell moves; a schedule that has not settled after this
#: many passes is refused, never taken.  One or two passes settled every
#: window of `test_h3_page_map_terms`, planted and the K fixtures'
#: (counted 2026-11-21, 92 assignments).
ASSIGN_MAX_PASSES: int = 20
#: How far outside the window's planned cells, in cells, a line's END may
#: lie and still be read: a cell of the window has its END at most one
#: cell past its own edge, and D_w is under half a cell where the
#: assignment holds (STEP-TERMS-PLAN section 5), so two cells hold every
#: line of the window and its neighbours, whose steps the gauge must see.
ASSIGN_REACH_CELLS: float = 2.0

Line = tuple[float, float]


class TermsRefused(ValueError):
    """A capture's lines or joints that cannot be applied to a window: the
    mapping's lawful refusals of what a file's content can make (two lines
    on one cell, an assignment or a joint's fixed point that does not
    settle, a dropped line of k dots or more, joints out of order, seams
    that do not increase).  Placement refuses the window's fit under its
    own reason (`plugins/pose._with_terms`, `place_pass.run_window_pass`);
    any other `ValueError` here is a programming error and stays one."""


def _frozen(values: object, dtype: type) -> np.ndarray:
    array = np.array(values, dtype=dtype).reshape(-1)
    array.setflags(write=False)
    return array


def _pair(values: object, name: str) -> tuple:
    pair = tuple(values)
    if len(pair) != 2:
        raise ValueError(f"Terms.{name} holds one entry per axis (y, x)")
    return pair


def _line(values: object, name: str) -> Line:
    slope, offset = (float(value) for value in values)
    if not (np.isfinite(slope) and np.isfinite(offset)):
        raise ValueError(f"Terms.{name}: a gauge line is finite")
    return slope, offset


@dataclass(frozen=True, eq=False)
class Terms:
    """One pose's D and S in the pose's own frame (module doc).

    `steps_yx`, `dots_yx`, `signs_yx`: per LOCAL axis of the pose's cells
    (y, x), the stepped cells (int16, strictly increasing), their dots
    (int8, at least 1) and signs (int8, +1 or -1: a line with no sign is
    never a term).  `step_cells`: 1/k, a cell
    per dot; 0.0 where no line stands.  `line_yx`: D's gauge per axis.
    `joints`: per RASTER axis of the pose's pixels (y, x), the joints'
    device positions (float64, strictly increasing, px) and signed sizes
    (float64, px, never zero).  `joint_line_yx`: S's gauge per axis.

    Equality and hash are by value (the arrays' bytes), so a Pose that
    carries terms compares and hashes as the frozen record it is.
    """

    steps_yx: tuple[np.ndarray, np.ndarray]
    dots_yx: tuple[np.ndarray, np.ndarray]
    signs_yx: tuple[np.ndarray, np.ndarray]
    step_cells: float
    line_yx: tuple[Line, Line]
    joints: tuple[tuple[np.ndarray, np.ndarray],
                  tuple[np.ndarray, np.ndarray]]
    joint_line_yx: tuple[Line, Line]
    #: No line and no joint on either axis: the identity, which
    #: `page_map.to_pixels` answers with today's arithmetic.
    empty: bool = field(init=False, repr=False)

    def __post_init__(self) -> None:
        steps = tuple(_frozen(v, np.int16)
                      for v in _pair(self.steps_yx, "steps_yx"))
        dots = tuple(_frozen(v, np.int8)
                     for v in _pair(self.dots_yx, "dots_yx"))
        signs = tuple(_frozen(v, np.int8)
                      for v in _pair(self.signs_yx, "signs_yx"))
        step = float(self.step_cells)
        for axis in (0, 1):
            cells, size, sign = steps[axis], dots[axis], signs[axis]
            if not cells.size == size.size == sign.size:
                raise ValueError("Terms: one dots and one sign per line")
            if cells.size and np.any(np.diff(cells.astype(np.int64)) <= 0):
                raise ValueError("Terms: the stepped cells of an axis are "
                                 "strictly increasing, one line a cell")
            if np.any((sign != 1) & (sign != -1)):
                raise ValueError("Terms: a sign is +1 (dropped) or -1 "
                                 "(repeated); a line with no sign is "
                                 "never a term")
            if np.any(size < 1):
                raise ValueError("Terms: a line is at least one dot")
            if cells.size and not (np.isfinite(step) and step > 0.0):
                raise ValueError("Terms: a line needs the step 1/k > 0")
            if np.any((sign == 1) & (size.astype(np.float64) * step >= 1.0)):
                raise TermsRefused("Terms: a dropped line keeps a dot of its "
                                   "cell (d < k)")
        joints = []
        for pair in _pair(self.joints, "joints"):
            positions, sizes = _pair(pair, "joints[axis]")
            positions = _frozen(positions, np.float64)
            sizes = _frozen(sizes, np.float64)
            if positions.size != sizes.size:
                raise ValueError("Terms: one size per joint")
            if not (np.all(np.isfinite(positions))
                    and np.all(np.isfinite(sizes))) or np.any(sizes == 0.0):
                raise TermsRefused("Terms: a joint is finite and not zero")
            if positions.size and np.any(np.diff(positions) <= 0.0):
                raise TermsRefused("Terms: the joints of an axis are "
                                   "strictly increasing")
            joints.append((positions, sizes))
        lines = tuple(_line(v, "line_yx")
                      for v in _pair(self.line_yx, "line_yx"))
        joint_lines = tuple(_line(v, "joint_line_yx")
                            for v in _pair(self.joint_line_yx,
                                           "joint_line_yx"))
        set_ = object.__setattr__
        set_(self, "steps_yx", steps)
        set_(self, "dots_yx", dots)
        set_(self, "signs_yx", signs)
        set_(self, "step_cells", step)
        set_(self, "line_yx", lines)
        set_(self, "joints", tuple(joints))
        set_(self, "joint_line_yx", joint_lines)
        set_(self, "empty", not any(cells.size for cells in steps)
             and not any(positions.size for positions, _ in joints))

    def _key(self) -> tuple:
        arrays = (*self.steps_yx, *self.dots_yx, *self.signs_yx,
                  *(array for pair in self.joints for array in pair))
        return (tuple(array.tobytes() for array in arrays),
                self.step_cells, self.line_yx, self.joint_line_yx)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Terms):
            return NotImplemented
        return self is other or self._key() == other._key()

    def __hash__(self) -> int:
        return hash(self._key())

    def sigma(self, axis: int) -> np.ndarray:
        """Per line of `axis`, s d / k: the cells it moves what follows."""
        return (self.signs_yx[axis].astype(np.float64)
                * self.dots_yx[axis].astype(np.float64) * self.step_cells)


#: The identity: no line, no joint.  The one value every pose carries
#: until a placement writes a slice (STEP-TERMS-PLAN F3).
NO_TERMS = Terms(((), ()), ((), ()), ((), ()), 0.0,
                 ((0.0, 0.0), (0.0, 0.0)), (((), ()), ((), ())),
                 ((0.0, 0.0), (0.0, 0.0)))


# ------------------------------------------------------------- the print

def print_d(cells_c: np.ndarray, steps: np.ndarray,
            sigma: np.ndarray) -> np.ndarray:
    """D at pose cell coordinates `cells_c` (a centre at the integer
    index), on one axis: the ramp through each stepped cell, summed."""
    u = np.asarray(cells_c, np.float64) + 0.5
    if not steps.size:
        return np.zeros(u.shape, np.float64)
    ramp = np.clip(u[..., None] - steps.astype(np.float64), 0.0, 1.0)
    return -(ramp @ sigma)


def least_squares_line(positions: np.ndarray,
                       values: np.ndarray) -> Line:
    """The least-squares line through (position, value) pairs, centred
    first; a single position (or none spread) gives slope 0 and the
    mean."""
    x = np.asarray(positions, np.float64)
    y = np.asarray(values, np.float64)
    if not x.size:
        return 0.0, 0.0
    x_mean, y_mean = float(x.mean()), float(y.mean())
    spread = float(np.sum((x - x_mean) ** 2))
    if spread == 0.0:
        return 0.0, y_mean
    slope = float(np.sum((x - x_mean) * (y - y_mean))) / spread
    return slope, y_mean - slope * x_mean


def print_line(steps: np.ndarray, sigma: np.ndarray, first_cell: int,
               count: int) -> Line:
    """D's gauge on one axis: its least-squares line over the planned
    cells' centres `first_cell` .. `first_cell + count - 1`."""
    if not np.asarray(steps).size:
        return 0.0, 0.0
    centres = np.arange(int(first_cell), int(first_cell) + int(count),
                        dtype=np.float64)
    return least_squares_line(centres, print_d(centres, steps, sigma))


def print_shift(terms: Terms, cells_yx: np.ndarray) -> np.ndarray:
    """D_w at the cells `(..., 2)`, per axis, in the pose's cells:
    (D - line) / (1 + slope) (module doc)."""
    cells = np.asarray(cells_yx, np.float64)
    out = np.zeros(cells.shape, np.float64)
    for axis in (0, 1):
        steps = terms.steps_yx[axis]
        if not steps.size:
            continue
        slope, offset = terms.line_yx[axis]
        c = cells[..., axis]
        out[..., axis] = (print_d(c, steps, terms.sigma(axis))
                          - (slope * c + offset)) / (1.0 + slope)
    return out


# ------------------------------------------------------------ the scanner

def scan_s(points: np.ndarray, positions: np.ndarray,
           sizes: np.ndarray) -> np.ndarray:
    """S on one raster axis: - the sizes of the joints at or before."""
    x = np.asarray(points, np.float64)
    if not positions.size:
        return np.zeros(x.shape, np.float64)
    cumulative = np.concatenate(([0.0], np.cumsum(sizes)))
    return -cumulative[np.searchsorted(positions, x, side="right")]


def scan_line(positions: np.ndarray, sizes: np.ndarray,
              span: tuple[float, float]) -> Line:
    """S's gauge on one axis: its least-squares line over the raster span
    [a, b], continuous and closed form.  For a step of -l at X (clipped
    into the span): the integral of S is -l (b - X), its first moment
    about the span's centre -l (b - X)(X - a) / 2, and the span's second
    moment (b - a)^3 / 12."""
    a, b = float(span[0]), float(span[1])
    positions = np.asarray(positions, np.float64)
    sizes = np.asarray(sizes, np.float64)
    if not positions.size:
        return 0.0, 0.0
    if not b > a:
        return 0.0, float(scan_s(np.asarray(a), positions, sizes))
    inside = np.clip(positions, a, b)
    width = b - a
    total = -float(np.sum(sizes * (b - inside)))
    moment = -float(np.sum(sizes * (b - inside) * (inside - a))) / 2.0
    slope = moment / (width ** 3 / 12.0)
    centre = 0.5 * (a + b)
    return slope, total / width - slope * centre


def scan_shift(terms: Terms, points_yx: np.ndarray) -> np.ndarray:
    """S_w at the finished points `(..., 2)`, per raster axis, in px."""
    points = np.asarray(points_yx, np.float64)
    out = np.zeros(points.shape, np.float64)
    for axis in (0, 1):
        positions, sizes = terms.joints[axis]
        if not positions.size:
            continue
        slope, offset = terms.joint_line_yx[axis]
        x = points[..., axis]
        out[..., axis] = scan_s(x, positions, sizes) - (slope * x + offset)
    return out


def scan_seams(positions: np.ndarray, sizes: np.ndarray,
               line: Line) -> np.ndarray:
    """Each joint's seam in the scan: the lower of its two images under
    x + S_w(x), the before-joint and the after-joint (module doc)."""
    slope, offset = line
    before_sum = np.concatenate(([0.0], np.cumsum(sizes)))[:-1]
    image_before = (1.0 - slope) * positions - offset - before_sum
    return np.minimum(image_before, image_before - sizes)


def _scan_inverse_axis(terms: Terms, axis: int,
                       scanned: np.ndarray) -> np.ndarray:
    positions, sizes = terms.joints[axis]
    slope, offset = terms.joint_line_yx[axis]
    outside = 1.0 - slope
    seams = scan_seams(positions, sizes, (slope, offset))
    if outside <= 0.0 or np.any(np.diff(seams) <= 0.0):
        raise TermsRefused("Terms: the joints' seams are not increasing on "
                           "this axis; the scanner's inverse is undefined")
    cumulative = np.concatenate(([0.0], np.cumsum(sizes)))
    piece = np.searchsorted(seams, scanned, side="right")
    return (scanned + offset + cumulative[piece]) / outside


def scan_inverse(terms: Terms, points_yx: np.ndarray) -> np.ndarray:
    """The device px x whose scan x + S_w(x) is `points_yx` `(..., 2)`."""
    points = np.asarray(points_yx, np.float64)
    out = points.copy()
    for axis in (0, 1):
        if terms.joints[axis][0].size:
            out[..., axis] = _scan_inverse_axis(terms, axis,
                                                points[..., axis])
    return out


def device_joints(scan_positions: np.ndarray, sizes: np.ndarray,
                  span: tuple[float, float],
                  ) -> tuple[np.ndarray, np.ndarray]:
    """The joints' device positions from where the scan shows them, and
    their sizes, both sorted by scan position.

    A profile measures a joint in the scan, at the edge before the first
    scan px after its band; under the pose's gauge that px is the image of
    the joint's device position X through the after-joint piece,
    (1 - slope) X - offset - (the sizes up to and including it), and the
    gauge depends on X: a fixed point.
    """
    order = np.argsort(np.asarray(scan_positions, np.float64), kind="stable")
    scanned = np.asarray(scan_positions, np.float64)[order]
    sizes = np.asarray(sizes, np.float64)[order]
    through = np.cumsum(sizes)
    positions = scanned + through
    for _step in range(DEVICE_JOINT_MAX_STEPS):
        slope, offset = scan_line(positions, sizes, span)
        moved = (scanned + offset + through) / (1.0 - slope)
        if np.all(np.abs(moved - positions) <= DEVICE_JOINT_TOLERANCE_PX):
            return moved, sizes
        positions = moved
    raise TermsRefused("device_joints: the joints' device positions did not "
                       f"settle in {DEVICE_JOINT_MAX_STEPS} steps")


# ---------------------------------------------- the stepped cells' assignment

@dataclass(frozen=True)
class Assigned:
    """`assign_steps`' answer on one axis, sorted by cell: the stepped
    cells, their dots and signs, and per line its END e in the bare pose's
    cells by edge, from which `device_cell` reads the lines' pitch."""
    cells: np.ndarray
    dots: np.ndarray
    signs: np.ndarray
    ends: np.ndarray


def assign_steps(ends: np.ndarray, dots: np.ndarray, signs: np.ndarray,
                 step_cells: float, reversed_axis: bool, first_cell: int,
                 count: int) -> Assigned:
    """The stepped cells of one local axis from the lines' measured ENDs.

    `ends` are the lines' END in the bare pose's cells BY EDGE (the edge
    after the changed cell in scan order).  On an axis the scan runs
    along, that edge is the cell's local end t + 1 and D there holds every
    line up to and including this one; on an axis the pose's cells run
    against the scan (`reversed_axis`) it is the cell's local start t and
    D there holds the lines strictly before.  Through the bare pose an END
    sits at its edge plus D_w, so the cell is round(e - D_w) less one
    (aligned) or round(e - D_w) (reversed), with D_w from the lines before
    it in local order, one pass; written exactly (at the END's knot, where
    D is the lines' cumulative step), the edge is e plus the lines'
    cumulative step up to it plus the gauge line at e.

    The lines whose END lies within `ASSIGN_REACH_CELLS` of the window's
    planned cells `first_cell` .. `first_cell + count - 1` are the ones
    read, and every one of them enters both the cumulative and the gauge
    (D's least-squares line over the planned centres), so that D and its
    line are one function of one set of lines: a line just before the
    window moves every planned centre by its step, a constant the line
    takes up and the cumulative carries, and a line just after moves none.
    The pass repeats with the gauge of its own answer until no cell moves
    (refused past `ASSIGN_MAX_PASSES`).  A line whose cell lands outside
    the planned cells is not the window's and is dropped; two lines on
    one cell are refused.
    """
    first, last = int(first_cell), int(first_cell) + int(count)
    ends = np.asarray(ends, np.float64)
    near = (ends >= first - ASSIGN_REACH_CELLS) & (
        ends <= last + ASSIGN_REACH_CELLS)
    order = np.argsort(ends[near], kind="stable")
    ends = ends[near][order]
    dots = np.asarray(dots, np.int64)[near][order]
    signs = np.asarray(signs, np.int64)[near][order]
    sigma = signs * dots * float(step_cells)
    shift = 0.0 if reversed_axis else 1.0
    through = np.cumsum(sigma) - (sigma if reversed_axis else 0.0)
    cells = np.rint(ends - shift).astype(np.int64)
    for _pass in range(ASSIGN_MAX_PASSES):
        slope, offset = print_line(cells, sigma, first, count)
        d_w = -through - (slope * (ends - 0.5) + offset)
        corrected = ends - d_w
        moved = np.rint(corrected - shift).astype(np.int64)
        if np.array_equal(moved, cells):
            break
        cells = moved
    else:
        raise TermsRefused("assign_steps: the stepped cells did not settle "
                           f"in {ASSIGN_MAX_PASSES} passes")
    keep = (cells >= first) & (cells < last)
    if np.any(np.diff(cells[keep]) <= 0):
        raise TermsRefused("assign_steps: two lines assigned to one cell")
    return Assigned(cells[keep].astype(np.int16), dots[keep].astype(np.int8),
                    signs[keep].astype(np.int8), ends[keep])


# ------------------------------------------- the device pitch from the lines

def device_cell(assigned: Assigned, step_cells: float,
                reversed_axis: bool) -> float | None:
    """One device cell's length in the bare pose's cells on one local axis,
    from the window's lines (`assign_steps`' answer); None with fewer than
    two lines.

    STEP-TERMS-PLAN section 1's "two estimators of one slope": the fitted
    pitch is the spectrum's, the lines' density another, and they differ
    by about 0.1 % where a joint or an irregular schedule stands in the
    window.  A line's END is the edge after its changed cell in scan
    order, u = t + 1 on an axis the scan runs along and u = t on one the
    pose's cells run against it (`assign_steps`), and the device lattice
    puts that edge at v = u + D(u): its own step whole at an aligned END,
    not begun at a reversed one.  Between two ENDs the device lattice
    spans v_j - v_i device cells, the cells between them less the dots
    lost (plus the dots gained) in dots of a cell, where the bare pose
    measured e_j - e_i; each pair's ratio is a device cell in the pose's
    cells, and the median over every pair is the axis's.  A pose whose
    pitch is the mean lattice's exactly measures 1 / (1 + a), a the gauge
    line's slope: with D_w = (D - line) / (1 + a) (the module doc),
    e_j - e_i = (v_j - v_i) / (1 + a)."""
    cells = np.asarray(assigned.cells, np.int64)
    if cells.size < 2:
        return None
    sigma = (np.asarray(assigned.signs, np.float64)
             * np.asarray(assigned.dots, np.float64) * float(step_cells))
    edges = cells.astype(np.float64) + (0.0 if reversed_axis else 1.0)
    device = edges + print_d(edges - 0.5, cells, sigma)
    ends = np.asarray(assigned.ends, np.float64)
    low, high = np.triu_indices(cells.size, 1)
    return float(np.median((ends[high] - ends[low])
                           / (device[high] - device[low])))
