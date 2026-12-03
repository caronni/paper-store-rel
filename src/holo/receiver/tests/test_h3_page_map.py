"""The one mapping: page cells, printed dots, and the window's frames.

Everything here is synthetic and takes milliseconds.  What it pins is
that a displacement written in PAGE dots means the same page
displacement whatever rotation the window was placed at (I2), that the
two frame conversions are exact inverses, that one dot of field moves
the sampler by exactly one printed dot's worth of pixels, and that the
window carries the two matrices the mapping runs on rather than letting
a consumer re-compose one.  Cell to pixel in the model's form
(`to_pixels`, `cell_shift`) is pinned against the pose and against the
colour refinement's own shift, and, by source, as the one place that
names the pose's point function.

The rot 0-3 frame pins used to live in `test_h3_plane_field_lib`
against `plane_field.to_page_axes`; the algebra moved here whole with
the function, so there is ONE set of them.
"""

from __future__ import annotations

import ast
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from holo.receiver import data
from holo.receiver.format import identity
from holo.receiver.lib import geometry, page_map
from holo.receiver.plugins import color_refine, color_region
from holo.receiver.tests import _h3_fixture_geometry
from holo.receiver.tests import _h3_page_map_refs as refs

FORMAT_REF = "c3-cmy8-r0550x0550x0547@10x10"
ROW = identity.resolve_format_ref(FORMAT_REF)
WINDOW_CELLS = 8
WID = ("cap", 0, 0, (0, 0, WINDOW_CELLS, WINDOW_CELLS))
#: A page cell-index -> pixel map with rotation and shear in it, so
#: nothing here can pass by being axis-aligned.  Spelling a
#: `native_affine` is the convention that carries no half cell (the pose
#: is production's to compose, `_h3_fixture_geometry`).
SHEARED_NATIVE = (6.0, 0.35, 40.0, -0.2, 6.12, 25.0)
LEVEL_SCALE = Fraction(2)

RECEIVER_ROOT = Path(__file__).resolve().parents[1]


def _window(rot_k: int, native: tuple[float, ...] = SHEARED_NATIVE,
            scale: Fraction = LEVEL_SCALE):
    """A placed window and the page map its pose is composed from.

    The pose comes from the production composer through the fixtures'
    one door; `level_terms` is the same page cell -> pixel map that
    composer starts from, so the two are independent statements of the
    geometry rather than one restated.
    """
    placement = _h3_fixture_geometry.window_placement(
        WID, native,
        _h3_fixture_geometry.grid_cells((0, 0),
                                        (WINDOW_CELLS, WINDOW_CELLS)),
        rot_k=rot_k)
    window = _h3_fixture_geometry.window_pose(ROW, placement, scale=scale)
    level_terms = np.asarray(geometry.compose_from_native(native, scale),
                             np.float64).reshape(2, 3)
    rotation, _translation = geometry.rotation_affine(
        rot_k, window.shape_yx_cells)
    return window, level_terms[:, :2], rotation


# ------------------------------------------------- what the window carries

@pytest.mark.parametrize("rot_k", [0, 1, 2, 3])
def test_the_window_carries_the_page_map_its_pose_was_composed_from(rot_k):
    """The two matrices are the composer's own, not a consumer's guess.

    `color_region.region_window` builds the window's LOCAL cell->pixel
    2x2 as `level_terms[:, :2] @ rotation`, so `page_linear` is that
    pose with the rotation solved away and `rotation` is the placement's
    own quarter-turn.  A consumer that re-derived either would be
    re-deciding the frame.
    """
    window, page_to_pixels, rotation = _window(rot_k)
    assert np.allclose(window.page_linear, page_to_pixels)
    assert np.allclose(window.rotation, rotation)
    assert np.allclose(window.pose.matrix(),
                       window.page_linear @ window.rotation)


# --------------------------------------------------------- the frame

@pytest.mark.parametrize("rot_k", [0, 1, 2, 3])
def test_one_page_vector_is_the_same_vector_at_every_rotation(rot_k):
    """Invariant I2, the library half of bar B1.

    A displacement of the printer's is a fact about the PAGE.  Written
    along a placed window's local cell axes it wears that window's
    rotation; the two conversions are exact inverses, which is what lets
    a confetti page whose scraps mix all four rotations pool into one
    field.
    """
    page_dots_xy = np.asarray((0.7, -0.35))
    _window_at, _page_to_pixels, rotation = _window(rot_k)
    local_dots_xy = page_map.local_axes(page_dots_xy, rotation)
    if rot_k:
        assert not np.allclose(local_dots_xy, page_dots_xy), local_dots_xy
    recovered = page_map.page_axes(local_dots_xy, rotation)
    assert np.allclose(recovered, page_dots_xy), recovered


@pytest.mark.parametrize("rot_k", [0, 1, 2, 3])
def test_the_frame_conversions_are_the_declared_quarter_turns(rot_k):
    """The quarter-turn spelled out, so the sign convention is pinned.

    A page +x displacement at rot 1 is a local +y one, at rot 2 a local
    -x one and at rot 3 a local -y one: the placement rotates the cells,
    so it rotates the axes a delta is read along the other way.
    """
    _window_at, _page_to_pixels, rotation = _window(rot_k)
    want = {0: (1.0, 0.0), 1: (0.0, 1.0),
            2: (-1.0, 0.0), 3: (0.0, -1.0)}[rot_k]
    got = page_map.local_axes(np.asarray((1.0, 0.0)), rotation)
    assert np.allclose(got, want), got


def test_the_conversions_take_a_whole_table_at_once():
    """Row for row, and 1-D in gives 1-D out."""
    _window_at, _page_to_pixels, rotation = _window(1)
    table = np.asarray([[0.7, -0.35], [0.0, 0.0], [-1.25, 2.0]])
    down = page_map.local_axes(table, rotation)
    assert down.shape == table.shape
    for index in range(table.shape[0]):
        assert np.allclose(down[index],
                           page_map.local_axes(table[index], rotation))
    assert np.allclose(page_map.page_axes(down, rotation), table)


# ---------------------------------------------------- dots into pixels

@pytest.mark.parametrize("rot_k", [0, 1, 2, 3])
@pytest.mark.parametrize("cell_dots", [2, 3])
def test_a_page_delta_moves_a_point_the_same_way_at_every_rotation(
        rot_k, cell_dots):
    """One dot is one dot: the frame cannot drift out from under it.

    The SAME page-axis delta, applied to the same window placed at four
    rotations, moves each window's sample points by the same page
    displacement — measured as the local-frame vector the pose would
    have to be handed to land there.  This is the receiver half of bar
    B1 at the unit level, and it is what a consumer applying a page
    field through a LOCAL 2x2 gets wrong at rot 1, 2 and 3.
    """
    window, page_to_pixels, rotation = _window(rot_k)
    points = window.scan_points_yx
    page_dots_xy = np.asarray((0.7, -0.35))
    moved = page_map.raster_points(
        points, window.page_linear,
        np.tile(page_dots_xy, (points.shape[0], 1)), cell_dots)
    through_the_page = points + (page_dots_xy[::-1] / cell_dots
                                 @ page_to_pixels.T)
    assert np.allclose(moved, through_the_page), moved - through_the_page
    local_dots_xy = page_map.local_axes(page_dots_xy, rotation)
    through_the_pose = points + (
        np.tile(local_dots_xy[::-1] / cell_dots, (points.shape[0], 1))
        @ window.pose.matrix().T)
    assert np.allclose(moved, through_the_pose)


def test_the_grid_form_is_the_per_cell_form_broadcast():
    """`(S, 2)` uniform offsets, `(S, N, 2)` out, same arithmetic."""
    window, _page_to_pixels, _rotation = _window(2)
    points = window.scan_points_yx
    offsets = np.asarray([[0.0, 0.0], [0.75, -0.25], [-1.5, 2.0]])
    grid = page_map.raster_point_grid(points, window.page_linear, offsets, 3)
    assert grid.shape == (3, points.shape[0], 2)
    for index, offset in enumerate(offsets):
        one = page_map.raster_points(
            points, window.page_linear,
            np.tile(offset, (points.shape[0], 1)), 3)
        assert np.allclose(grid[index], one)
    assert np.allclose(grid[0], points)


@pytest.mark.parametrize("pitch_px,cell_dots", [(4.0, 2), (6.0, 3),
                                                (12.0, 4)])
def test_one_dot_is_one_dot_at_every_pitch(pitch_px, cell_dots):
    """The units doctrine, measured rather than read off the names.

    On an axis-aligned pose a one-dot page delta moves the sample point
    by exactly the pixels one dot occupies — `pitch_px / cell_dots` —
    whatever the cell size and whatever the sampling rate.
    """
    native = _h3_fixture_geometry.page_native_affine(pitch_px, 12.0)
    window, page_to_pixels, _rotation = _window(
        0, native=native, scale=Fraction(1))
    points = window.scan_points_yx
    moved = page_map.raster_points(
        points, window.page_linear,
        np.tile((1.0, 0.0), (points.shape[0], 1)), cell_dots)
    step = moved - points
    assert np.allclose(step[:, 1], pitch_px / cell_dots)
    assert np.allclose(step[:, 0], 0.0)
    assert np.allclose(page_to_pixels, np.eye(2) * pitch_px)


def test_a_field_is_evaluated_per_cell_on_the_tile_grid():
    """I11 through the mapping's own door, and I6's zero.

    A field solved on the tile grid is read at each cell's centre, so
    two cells a tile apart in a ramp read different numbers; a cell
    whose read touches only tiles the solve never saw reads exactly
    zero, which is the pose.
    """
    tiles_yx = (3, 4)
    delta = np.zeros(tiles_yx + (2,), np.float64)
    delta[1, :, 0] = np.asarray([0.0, 0.5, 1.0, 1.5])
    #: THE REAL FACT, not a stand-in (2026-09-08).  `plane_delta_dots`
    #: reads `.delta_dots_xy` and nothing else, and `lib/` may not import
    #: `data` to say so in a type; a test that only ever fed it a
    #: duck-type would never have checked that claim against the bird.
    field = data.PlaneField(
        page=0, plane=2, delta_dots_xy=delta,
        support=np.ones(tiles_yx, np.float64),
        uncertainty_dots=np.zeros(tiles_yx, np.float64), n_observations=8,
        n_captures=1, ordinal=1)
    cells = np.asarray([[geometry.TILE_CELLS + geometry.TILE_CELLS // 2,
                         geometry.TILE_CELLS // 2],
                        [geometry.TILE_CELLS + geometry.TILE_CELLS // 2,
                         geometry.TILE_CELLS + geometry.TILE_CELLS // 2],
                        [geometry.TILE_CELLS // 2,
                         geometry.TILE_CELLS // 2]], np.int64)
    read = page_map.plane_delta_dots(field, cells)
    assert read.shape == (3, 2)
    # Each cell is read at its centre, grid coordinate (n + 1/2)/64 - 1/2:
    # cell 64t+32 sits half a cell, 1/128 of a tile, past node t on each
    # axis.  Rows 0 and 2 of the grid are zero; row 1 is the ramp.
    past = 1.0 / (2 * geometry.TILE_CELLS)
    ramp = 0.5
    assert read[0, 0] == pytest.approx((1.0 - past) * ramp * past,
                                       rel=1e-12)
    assert read[1, 0] == pytest.approx((1.0 - past) * ramp * (1.0 + past),
                                       rel=1e-12)
    assert read[2, 0] == pytest.approx(past * ramp * past, rel=1e-12)
    assert read[0, 0] != read[1, 0]
    # A cell whose read touches only nodes the solve never saw: cells 0
    # to 31 read node 0, which is zero, exactly.
    unseen = page_map.plane_delta_dots(
        field, np.asarray([[geometry.TILE_CELLS // 2 - 1,
                            geometry.TILE_CELLS // 2 - 1]], np.int64))
    assert np.array_equal(unseen, np.zeros((1, 2)))
    assert np.allclose(read[:, 1], 0.0)


# ------------------------------------ cell to pixel in the model's form
# MAPPING-PLAN step 3: displace the cell, apply the pose, displace
# the pixel.  Every comparison here is exact: the readers that moved onto
# `to_pixels` and `cell_shift` were proven identical to the bit.

FIELD_SEED = 20261114
#: Not square, and across the tile line at page row 64, so the field
#: differs per cell and per axis inside the window.
FIELD_WINDOW_EXTENT = (40, 100, 64 + 24, 100 + 36)


def _turned_pose() -> page_map.Pose:
    """A pose turned by a fraction of a degree, with unequal pitches."""
    jacobian = page_map.rotation(0.7) @ np.diag((6.02, 5.97))
    return page_map.Pose(
        (25.3, 31.7), tuple(tuple(float(v) for v in row) for row in jacobian),
        (0.5, 0.5), 0.7, terms=page_map.NO_TERMS)


def _cells(shape_yx: tuple[int, int] = (23, 31)) -> np.ndarray:
    return _h3_fixture_geometry.grid_cells((0, 0), shape_yx).astype(
        np.float64)


def test_to_pixels_with_nothing_is_the_pose():
    pose, cells = _turned_pose(), _cells()
    got = page_map.to_pixels(pose, cells)
    want = pose.points(cells)
    assert got.dtype == want.dtype and got.flags.c_contiguous
    assert np.array_equal(got, want)


def test_a_cell_shift_is_the_pose_on_the_shifted_cells():
    pose, cells = _turned_pose(), _cells()
    shift = np.random.default_rng(FIELD_SEED).normal(0.0, 0.3, cells.shape)
    got = page_map.to_pixels(pose, cells, shift_cells=shift)
    assert np.array_equal(got, pose.points(cells + shift))
    assert not np.array_equal(got, pose.points(cells))


def test_a_pixel_shift_is_purely_additive():
    pose, cells = _turned_pose(), _cells()
    shift_px = np.random.default_rng(FIELD_SEED).normal(0.0, 1.5,
                                                        cells.shape)
    got = page_map.to_pixels(pose, cells, shift_px=shift_px)
    assert np.array_equal(got, pose.points(cells) + shift_px)
    # the pixel shift is not a cell shift: on a pitch of ~6 px the two
    # differ by about five times the shift
    assert not np.allclose(got, pose.points(cells + shift_px), atol=1.0)


def _field_window(rot_k: int):
    """A placed, non-square window and real fields that differ per cell."""
    extent = FIELD_WINDOW_EXTENT
    shape = (extent[2] - extent[0], extent[3] - extent[1])
    placement = _h3_fixture_geometry.window_placement(
        ("cap", 0, 0, extent), SHEARED_NATIVE,
        _h3_fixture_geometry.grid_cells((0, 0), shape), rot_k=rot_k)
    window = _h3_fixture_geometry.window_pose(ROW, placement,
                                              scale=LEVEL_SCALE)
    rng = np.random.default_rng(FIELD_SEED)
    tiles_yx = ROW.tiles_yx

    def field(plane: int) -> data.PlaneField:
        return data.PlaneField(
            page=0, plane=plane,
            delta_dots_xy=rng.uniform(-1.5, 1.5, size=(*tiles_yx, 2)),
            support=np.ones(tiles_yx, np.float64),
            uncertainty_dots=np.zeros(tiles_yx, np.float64),
            n_observations=8, n_captures=1, ordinal=1)

    return window, (field(0), None, field(2))


@pytest.mark.parametrize("rot_k", [0, 1, 2, 3])
def test_cell_shift_is_what_the_colour_refinement_shifts_its_cells_by(
        rot_k):
    window, fields = _field_window(rot_k)
    shifts = color_refine.local_field_offsets(ROW, fields, window,
                                              window.page_cells_yx)
    assert shifts is not None and shifts[1] is None
    cell_dots = color_region.cell_dots_of(ROW)
    for plane in (0, 2):
        delta = page_map.plane_delta_dots(fields[plane],
                                          window.page_cells_yx)
        assert np.ptp(delta, axis=0).min() > 0.01
        got = page_map.cell_shift(delta, window.rotation, cell_dots)
        assert np.array_equal(got, shifts[plane])
        # the turn is applied: without it, turns 1, 2 and 3 read the
        # field along the wrong axes or with the wrong sign
        unturned = page_map.cell_shift(delta, None, cell_dots)
        assert np.array_equal(unturned, got) == (rot_k == 0)


def test_cell_shift_on_page_cells_is_the_delta_s_y_x_over_cell_dots():
    window, fields = _field_window(0)
    delta = page_map.plane_delta_dots(fields[0], window.page_cells_yx)
    got = page_map.cell_shift(delta, None, 3)
    assert np.array_equal(got, delta[:, ::-1] / 3.0)
    assert not np.allclose(got, delta / 3.0)


# MAPPING-PLAN step 4: pixel to page cell, with no page field.

#: Exact arithmetic gives the centres back; floats give them to 4.3e-14
#: cell on this window (measured 2026-11-14, all four turns).
ROUND_TRIP_TOL_CELLS = 1e-9


@pytest.mark.parametrize("rot_k", [0, 1, 2, 3])
def test_to_page_cells_returns_the_centres_page_cell_to_pixel_produced(
        rot_k):
    """A window's cells through page cell to pixel (`from_native`,
    `to_pixels`) at native scale, and back through `to_page_cells`: each
    page cell's index plus a half, at every turn."""
    extent = FIELD_WINDOW_EXTENT
    shape = (extent[2] - extent[0], extent[3] - extent[1])
    frame = page_map.CellFrame.window_cells(rot_k, shape, extent[:2])
    local = _h3_fixture_geometry.grid_cells((0, 0), shape)
    pose = page_map.from_native(SHEARED_NATIVE, Fraction(1), frame)
    native = page_map.to_pixels(pose, local.astype(np.float64))
    page_y, page_x = page_map.to_page_cells(SHEARED_NATIVE, native[:, 0],
                                            native[:, 1])
    want = frame.page_cells_of(local).astype(np.float64) + 0.5
    got = np.stack((page_y, page_x), axis=1)
    assert np.abs(got - want).max() <= ROUND_TRIP_TOL_CELLS
    # the negative: points made half a cell off come back half a cell off
    slipped = page_map.to_pixels(pose, local.astype(np.float64) - 0.5)
    back = np.stack(page_map.to_page_cells(
        SHEARED_NATIVE, slipped[:, 0], slipped[:, 1]), axis=1)
    assert np.abs(back - want).max() > 0.4


def test_to_page_cells_takes_scalars_to_floats():
    page_y, page_x = page_map.to_page_cells(SHEARED_NATIVE, 100.0, 50.0)
    assert type(page_y) is float and type(page_x) is float
    arrays = page_map.to_page_cells(SHEARED_NATIVE, np.asarray([100.0]),
                                    np.asarray([50.0]))
    assert (page_y, page_x) == (float(arrays[0][0]), float(arrays[1][0]))


def test_to_page_cells_keeps_the_shape_of_its_arrays():
    rng = np.random.default_rng(FIELD_SEED)
    native_y = rng.uniform(0.0, 900.0, (3, 4))
    native_x = rng.uniform(0.0, 900.0, (3, 4))
    page_y, page_x = page_map.to_page_cells(SHEARED_NATIVE, native_y,
                                            native_x)
    for got in (page_y, page_x):
        assert got.shape == (3, 4) and got.dtype == np.float64
    flat_y, flat_x = page_map.to_page_cells(
        SHEARED_NATIVE, native_y.ravel(), native_x.ravel())
    assert np.array_equal(page_y.ravel(), flat_y)
    assert np.array_equal(page_x.ravel(), flat_x)


# -------------------------------------------------- I7, by source

#: Every production module that may turn a standing field into per-cell
#: dots.  `lib/page_map` is the mapping; `plugins/fields` is the SOLVE
#: row, which writes the grid and hands it to the diag event; nothing
#: else may read a `PlaneField`'s array — a consumer that did would be
#: choosing its own frame, which is exactly what I7 forbids.
EVALUATE_MODULES: tuple[str, ...] = ("lib/page_map.py",)
FIELD_GRID_MODULES: tuple[str, ...] = ("lib/page_map.py",
                                       "plugins/fields.py")


def _production_files() -> tuple[Path, ...]:
    return tuple(sorted(
        path for path in RECEIVER_ROOT.rglob("*.py")
        if "tests" not in path.parts and "docs" not in path.parts))


def _relative(path: Path) -> str:
    return str(path.relative_to(RECEIVER_ROOT))


#: `refs.swept()` keys its modules by path from the repository root.
SWEPT_RECEIVER_PREFIX = "src/holo/receiver/"


def _swept_production() -> dict[str, refs.Source]:
    """The receiver's production modules, by path from the receiver, off
    the one cached parse a process of `_h3_page_map_refs.swept()` (since
    2026-11-24; each source pin below parsed every module itself before)."""
    found = {name[len(SWEPT_RECEIVER_PREFIX):]: source
             for name, source in refs.swept().items()
             if name.startswith(SWEPT_RECEIVER_PREFIX)}
    assert found
    return found


def _modules_importing(module_tail: str, name: str) -> tuple[str, ...]:
    """Modules that bind `name` off `...module_tail` as a BARE name.

    The hole this closes, found 2026-09-08: `_modules_calling` matches
    `x.evaluate(...)` only, so a `from ..lib.plane_field import evaluate`
    followed by a plain `evaluate(...)` passed the pin untouched — the
    pin said "nobody writes `x.evaluate(`" where the invariant says
    "nobody evaluates a field".  Widening the CALL sweep to bare names
    was tried first and is wrong: it matches any local function of the
    same name (`plugins/pose.py` has its own `evaluate` closure).  The
    binding is the thing to forbid, and it is unambiguous.
    """
    found: list[str] = []
    for relative, source in _swept_production().items():
        if name not in source.names:
            continue
        for node in ast.walk(source.tree):
            if (isinstance(node, ast.ImportFrom)
                    and (node.module or "").split(".")[-1] == module_tail
                    and any(alias.name == name for alias in node.names)):
                found.append(relative)
                break
    return tuple(sorted(set(found)))


def _modules_calling(attribute: str) -> tuple[str, ...]:
    """Modules that call `x.<attribute>(...)`.  Walked off the tree, not
    read off `Source.calls`, which counts bare names too: the local
    `evaluate` closure of `plugins/pose.py` would then count (see
    `_modules_importing`)."""
    found: list[str] = []
    for relative, source in _swept_production().items():
        if attribute not in source.attributes:
            continue
        for node in ast.walk(source.tree):
            if (isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == attribute):
                found.append(relative)
                break
    return tuple(sorted(set(found)))


def test_only_the_mapping_turns_a_standing_field_into_dots():
    """Invariant I7, read off the source.

    `plane_field.evaluate` is the one function that turns a solved grid
    into per-cell dots, and `lib/page_map` is the one module that calls
    it.  A consumer that evaluated a field itself would then have to
    choose a frame to apply it in, and choosing wrong is silent — it is
    the frame regression the whole phase exists to close.
    """
    assert _modules_calling("evaluate") == EVALUATE_MODULES
    assert _modules_importing("plane_field", "evaluate") == (), (
        "a module that binds plane_field.evaluate to a bare name "
        "evaluates a field without the attribute call this pin reads")


def test_only_the_mapping_and_the_solve_row_name_a_fields_own_grid():
    grid: list[str] = []
    for path in _production_files():
        if "delta_dots_xy" not in path.read_text():
            continue
        grid.append(_relative(path))
    named = tuple(sorted(set(grid)))
    # the observation table and the estimator carry a column of the same
    # name; the pin is over the modules that read a SOLVED field
    excused = {
        "data.py": "the fact types' own column",
        "lib/evidence.py": "the evidence table's own column (W8)",
        "lib/plane_field.py": "the estimator, which produces the grid",
        "plugins/field_tiers.py": "the measurement tiers' column",
        "plugins/fields_collect.py": "the observation table's column",
        # NAMED SEPARATELY 2026-09-08: plane_k used to read a solved
        # field's array directly and no longer does — every one of its
        # six hits is a PARAMETER name on the delta the mapping already
        # produced (`field_delta_dots` calls `page_map`, and the sweep
        # is handed the result).  The exclusion is the one place the pin
        # is blind at a module that once did the thing it forbids.
        "plugins/plane_k.py": "parameter names on an already-mapped delta",
    }
    field_readers = tuple(name for name in named if name not in excused)
    assert field_readers == FIELD_GRID_MODULES


#: The one module that may name the pose's point function: `lib/page_map`
#: defines it and holds the mapping (MAPPING-PLAN step 3).
POINT_MODULES: tuple[str, ...] = ("lib/page_map.py",)
#: Excused by name, each with its reason; a reason that stops being true
#: fails the pin, so an excuse cannot outlive what it excused.
POINT_EXCUSED: dict[str, str] = {}


def _modules_naming_attribute(attribute: str) -> tuple[str, ...]:
    """Modules that read `x.<attribute>` at all, called or not.

    Wider than `_modules_calling` on purpose: `points = pose.points`
    followed by a plain `points(cells)` is a call of the point function
    that names no attribute in the call.  Nothing in production names an
    attribute `points` or `cell_points` that is not the pose's point
    function (read 2026-11-13); a record that grows a field of that name
    is answered here by name, not by narrowing the sweep.
    """
    return tuple(sorted(relative
                        for relative, source in _swept_production().items()
                        if attribute in source.attributes))


def test_only_the_mapping_applies_a_pose_to_cells():
    """Cell to pixel is one function, read off the source.

    `page_map.to_pixels` displaces the cell, applies the pose and
    displaces the pixel; a reader that called `Pose.points` or
    `page_map.cell_points` itself would hold a private copy of the
    mapping, and the next term of the model (the print's plane-common
    part, a scanner term) would reach every reader but that one.

    The pin reads names, not arithmetic.  A reader that spells the
    product itself is outside its reach, and one does: placement's phase
    fit (`pose._fit_phase`).  The batched candidate scan reads
    `page_map.candidate_points` since 2026-11-21 (STEP-TERMS-PLAN F0), and
    `test_h3_page_map_moves` pins by source that its call site holds no
    matrix product.
    """
    naming = (set(_modules_naming_attribute("points"))
              | set(_modules_naming_attribute("cell_points"))
              | set(_modules_importing("page_map", "cell_points")))
    assert "lib/page_map.py" in naming, (
        "the sweep must see the mapping's own call, or it sees nothing")
    outside = tuple(sorted(name for name in naming
                           if name not in POINT_MODULES))
    assert outside == tuple(sorted(POINT_EXCUSED)), (
        "a module outside the mapping names the pose's point function; "
        "read through page_map.to_pixels, or excuse it by name with "
        "its reason")


#: The one module that may call `geometry.invert_affine`: pixel to page
#: cell is `page_map.to_page_cells` (MAPPING-PLAN step 4).
INVERT_MODULES: tuple[str, ...] = ("lib/page_map.py",)


def test_only_the_mapping_inverts_the_native_affine():
    """Pixel to page cell is one function, read off the source.

    The regional seed, the done gate and the contradiction alarm each
    inverted a native affine themselves; a module that did so again would
    hold a private copy of the mapping's forward direction, and a page
    field or a scanner term would reach every reader of it but that one.
    Read as in the pin above: an attribute read (a call or an alias) or an
    import of the name, aliased or not.  The chain prediction's own solve
    on a level's 2 x 2 (`place.predict_from_page_affine`) names no
    `invert_affine` and is kept on purpose.

    The pin reads names, not arithmetic: a hand-written inverse of an
    affine's 2 x 2 is outside its reach.
    """
    naming = (set(_modules_naming_attribute("invert_affine"))
              | set(_modules_importing("geometry", "invert_affine")))
    assert "lib/page_map.py" in naming, (
        "the sweep must see the mapping's own import, or it sees nothing")
    assert tuple(sorted(naming)) == INVERT_MODULES, (
        "a module outside the mapping inverts an affine itself; read "
        "through page_map.to_page_cells")
