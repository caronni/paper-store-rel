"""The page-field tests' shared builders: the fixture page, its evidence, its diag bench.

Moved here on 2026-11-24 (the whole-lane review, R4 F3) out of the test modules that held
them: the placed colour window and its rendered planes out of `test_h3_plane_fields`, the
evidence-table builder `rows` out of `test_h3_field_evidence`, `prior` and `collect_fact`
out of `test_h3_field_lifecycle`, and the diag bench's run and capture out of
`test_h3_field_pane`.  Five field modules imported them from four of those modules; they
now import them from here, and no field module imports another field module.

What is here:

* the fixture page: one c3 cmy8 row, one capture, one window of two tiles a side placed at
  6 px a cell (`CAPTURE_ID` ... `TILES_YX`), its engine (`field_engine`), the window at any
  quarter turn (`placed_window`), the window's own printed truth with the Y plane displaced
  on the PAGE (`render_planes`, memoised and read-only, as production's `PlaneRaster.open`
  is a read-only memory map), one lane of it (`lane_windows`), one collection over it
  (`collected`), one tile's certificates (`tile_certificates`) and a store with the window
  placed and its rasters attached (`placed_store`);
* the evidence table a test speaks (`rows`), the design's prior at a pitch with the
  printer's scale (`prior`, built on production's `plugins.fields.DOTS_PER_MM`), and the
  store's own collection of the fixture page (`collect_fact`, on `SUBJECT`);
* the diag bench: a run and a capture opening (`diag_run`, `diag_capture`) for
  `DIAG_TILES_YX`.

Importing this module renders nothing; the first `render_planes` of a key does.
"""

from __future__ import annotations

import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy import ndimage

from holo.receiver import data, engine
from holo.receiver.format import identity
from holo.receiver.lib import evidence, geometry, plane_field
from holo.receiver.lib.geometry import TILE_CELLS
from holo.receiver.plugins import color_region, fields, fields_collect
from holo.receiver.tests import _h3_facts, _h3_fixture_geometry

# --------------------------------------------------------------------
# the fixture page
# --------------------------------------------------------------------

CAPTURE_ID = _h3_facts.CAPTURE_ID
OTHER_CAPTURE = "beadfeed" * 8
COLOR_FORMAT_REF = "c3-cmy8-r0550x0550x0547@10x10"
ROW = identity.resolve_format_ref(COLOR_FORMAT_REF)
GEOMETRY = _h3_fixture_geometry.memoised_site_geometry(ROW)
PAGE = 0
CELL_DOTS = 3
PITCH_PX = 6.0
PX_PER_DOT = PITCH_PX / CELL_DOTS
BLUR_PX = 1.5
SPAN_CELLS = 2 * TILE_CELLS
WID = (CAPTURE_ID, 0, 0, (0, 0, SPAN_CELLS, SPAN_CELLS))
#: A second window over the same cells: two windows one certificate
#: apart both stand at pose generation 0, so only the id tells them
#: apart (`fields_collect.standing_tile`).
WID_B = (CAPTURE_ID, 0, 1, (0, 0, SPAN_CELLS, SPAN_CELLS))
INJECTED_DOTS_XY = (1.0, 0.0)
TILES_YX = ROW.tiles_yx


def field_engine(format_ref: str = COLOR_FORMAT_REF) -> engine._Engine:
    request = data.DecodeRequest(
        scans=(Path("scan.tiff"),), dpis=(1200.0,), format_ref=format_ref,
        max_pages=1, workers=1, complete=False, no_close=False,
        diag_port=None,
        run_dir=Path(tempfile.mkdtemp(prefix="h3-fields-")))
    return engine._Engine(request, [])


class Raster:
    """A `PlaneRaster` stand-in: the job opens, the fixture holds."""

    def __init__(self, image: np.ndarray) -> None:
        self._image = image

    def open(self) -> np.ndarray:
        return self._image


def placed_window(rot_k: int = 0) -> color_region.RegionWindow:
    local = _h3_facts.tile_cells(SPAN_CELLS)
    placement = _h3_fixture_geometry.window_placement(
        WID, _h3_fixture_geometry.page_native_affine(PITCH_PX, 0.0), local,
        page=PAGE, rot_k=rot_k)
    return _h3_fixture_geometry.window_pose(ROW, placement)


_RENDERS: dict[tuple, tuple] = {}


def _page_to_pixels() -> np.ndarray:
    """The page cell -> pixel 2x2 of the fixture's own page map.

    Independent of the window pose the collector inverts: the injection
    is placed through the PAGE map and read back through the WINDOW's,
    so a rotation that cancelled itself in both would not pass.
    """
    terms = np.asarray(geometry.compose_from_native(
        _h3_fixture_geometry.page_native_affine(PITCH_PX, 0.0),
        Fraction(1)), np.float64).reshape(2, 3)
    return terms[:, :2]


def render_planes(window: color_region.RegionWindow, rot_k: int,
                  page_delta_dots_xy: tuple[float, float],
                  certificates: dict | None = None) -> tuple:
    """The window's own printed truth, one plane displaced on the PAGE.

    Painted at the window pose's OWN sample points, so a rotated
    placement paints the page it is standing on rather than a rotated
    picture of some other one.  The displacement is a page-axis vector
    carried into pixels through the page map, which is the geometry the
    printer acts in.

    Ink reads DARK, and the page is blurred by a dot: a hard-edged
    raster has a FLAT optimum a cell wide, and a channel with no MTF is
    not a channel (`test_h3_plugins_swim`'s own reasoning, and the same
    0.13 s stimulus).

    The planes are READ-ONLY (2026-11-24, R4 F8): the memo hands one
    array to every collection and store of four modules, and
    production's `PlaneRaster.open` is a read-only memory map
    (`data.py`), so a reader that wrote its plane would raise in a
    decode and must raise here too.
    """
    key = (rot_k, tuple(float(v) for v in page_delta_dots_xy),
           tuple(sorted(certificates or ())))
    if key in _RENDERS:
        return _RENDERS[key]
    window_rows = color_region.build_window_rows(ROW, GEOMETRY, window,
                                                 certificates or {}, {})
    known = np.asarray(window_rows.known_component_mask, bool)
    bits = np.asarray(window_rows.known_component_bits, np.uint8).copy()
    cells = np.asarray(window_rows.page_cells_yx, np.int64)
    pattern = ((cells[:, 0] * 131 + cells[:, 1] * 17) % 8).astype(np.uint8)
    for plane in range(3):
        blank = ~known[:, plane]
        bits[blank, plane] = (pattern[blank] >> plane) & 1
    points = np.asarray(window.scan_points_yx, np.float64)
    pixel_delta = _page_to_pixels() @ (
        np.asarray(page_delta_dots_xy, np.float64)[::-1] / CELL_DOTS)
    size = int(SPAN_CELLS * PITCH_PX)
    # a block of P pixels CENTRED on the point: pixel i spans i - 1/2 to
    # i + 1/2, so the block's first pixel is the point less (P - 1)/2.
    # RE-DERIVED 2026-11-14 with the aperture's centre: the block started
    # at the point less P/2, centring each cell half a pixel early, which
    # an even-width read hid because its filter's samples lie half a pixel
    # early too (`lib/aperture`).
    lead = (int(PITCH_PX) - 1) / 2.0
    planes = []
    for plane in range(3):
        image = np.ones((size, size), np.float32)
        moved = points + (pixel_delta if plane == 2 else 0.0)
        for (py, px), value in zip(moved, bits[:, plane]):
            y0 = int(round(py - lead))
            x0 = int(round(px - lead))
            image[max(0, y0):y0 + int(PITCH_PX),
                  max(0, x0):x0 + int(PITCH_PX)] = 1.0 - float(value)
        blurred = ndimage.gaussian_filter(image, BLUR_PX)
        blurred.setflags(write=False)
        planes.append(blurred)
    _RENDERS[key] = tuple(Raster(plane) for plane in planes)
    return _RENDERS[key]


def lane_windows(window: color_region.RegionWindow, planes: tuple,
                 ppc: float = 4.0, level_index: int = 0, generation: int = 1,
                 wid: tuple = WID) -> fields_collect.LaneWindows:
    return fields_collect.LaneWindows(
        level_index=level_index, ppc=ppc, windows=(window,),
        window_ids=(wid,), pose_generation=(generation,), planes=planes)


def collected(rot_k: int = 0,
              page_delta_dots_xy: tuple[float, float] = INJECTED_DOTS_XY,
              certificates: dict | None = None,
              standing: data.FieldObservations | None = None,
              lanes: tuple[fields_collect.LaneWindows, ...] | None = None,
              revision: int = 4) -> data.FieldObservations:
    """One `collect_job` over the fixture window: its one fact."""
    window = placed_window(rot_k)
    if lanes is None:
        lanes = (lane_windows(window,
                              render_planes(window, rot_k, page_delta_dots_xy,
                                            certificates)),)
    result = fields_collect.collect_job(
        ROW, GEOMETRY, CAPTURE_ID, PAGE, lanes,
        {} if certificates is None else certificates, standing, revision)
    fact, = result.facts
    return fact


def tile_certificates(ty: int, tx: int) -> dict:
    """Every stream of one tile certified.

    The bits are arbitrary; what matters is that the RASTER is painted
    from the same certified projection the collector correlates
    against, which is the physical situation — the certificate says what
    was printed there.
    """
    return {(PAGE, ty, tx, stream.stream_id): data.Certificate(
        page=PAGE, ty=ty, tx=tx, stream_id=stream.stream_id,
        user_bits=np.full(stream.user_bits, index % 2, np.uint8),
        source="tiles/scan")
        for index, stream in enumerate(ROW.streams)}


def placed_store(certificates: dict) -> engine._Engine:
    """A colour store with everything `prepare_collect` reads.

    The window is PLACED through the store's own fold, not poked into
    the lane index, so the level, the pose generation and the page
    cells are production's; the rasters are the fixture's, painted from
    the same certificates the collection will read.
    """
    store = field_engine()
    capture = _h3_facts.capture()
    store._captures[CAPTURE_ID] = capture
    store._levels[(CAPTURE_ID, 0)] = capture.levels[0]
    store._fold(_h3_fixture_geometry.window_placement(
        WID, _h3_fixture_geometry.page_native_affine(PITCH_PX, 0.0),
        _h3_facts.tile_cells(SPAN_CELLS), page=PAGE, rot_k=0))
    store._planes_by_lane[(CAPTURE_ID, 0)] = dict(zip(
        ("r", "g", "b"),
        render_planes(placed_window(0), 0, INJECTED_DOTS_XY, certificates)))
    for certificate in certificates.values():
        store._fold(certificate)
    return store


# --------------------------------------------------------------------
# the evidence, the prior, the store's own collection
# --------------------------------------------------------------------

def rows(delta_dots_xy: object, plane: object, *,
         measured_xy: object = None, weight: object = None,
         tile_code: object = 0, window: object = 0, capture: object = 0,
         page: int = 0, source: int = plane_field.SOURCE_ANCHOR,
         pose_generation: int = 1) -> evidence.Rows:
    """An evidence table from the columns a test cares about.

    Everything unstated is the ordinary case: both axes measured, unit
    weight, one window of one capture on page 0.  The columns that do
    vary are spelled at every call site, because they are what the test
    is about.
    """
    delta = np.atleast_2d(np.asarray(delta_dots_xy, np.float64))
    n = delta.shape[0]

    def column(value: object, dtype: object) -> np.ndarray:
        return np.broadcast_to(np.asarray(value, dtype), (n,)).copy()

    return evidence.Rows(
        capture=column(capture, np.int64), page=column(page, np.int64),
        tile_code=column(tile_code, np.int64),
        plane=column(plane, np.int64), delta_dots_xy=delta,
        measured_xy=(np.ones((n, 2), bool) if measured_xy is None
                     else np.atleast_2d(np.asarray(measured_xy, bool))),
        weight=column(1.0 if weight is None else weight, np.float64),
        source=column(source, np.int64), window=column(window, np.int64),
        pose_generation=column(pose_generation, np.int64))


def prior(cell_dots: int) -> plane_field.Prior:
    """The design's own prior at this pitch, with the printer's scale.

    Built on production's `plugins.fields.DOTS_PER_MM`, the scale the
    solve row itself passes (`fields.solve_job`), so a change there
    reaches the tests' prior too.
    """
    return plane_field.default_prior(cell_dots,
                                     dots_per_mm=fields.DOTS_PER_MM)


SUBJECT = (CAPTURE_ID, PAGE)


def collect_fact(store: engine._Engine) -> data.FieldObservations:
    """The store's own `fields.collect` of the fixture page: its one fact."""
    job = fields_collect.prepare_collect(store, SUBJECT,
                                         fields_collect.STAGE_COLLECT)
    assert job is not None, "the page has a placement and no collection"
    fact, = job().facts
    return fact


# --------------------------------------------------------------------
# the diag bench
# --------------------------------------------------------------------

CAP_A = "a1b2c3d4e5f60718293a4b5c6d7e8f90"
DIAG_FORMAT_ID = "src/holo/receiver/v2/c2-cmy8-r0700@6x10"
DIAG_TILES_YX = (10, 6)


def diag_run(streams: tuple[str, ...] = ("C", "M", "Y"),
             tiles_yx: tuple[int, int] = DIAG_TILES_YX,
             pages: int = 1) -> data.RunOpen:
    return data.RunOpen(format_id=DIAG_FORMAT_ID, pages=pages,
                        tiles_yx=tiles_yx, stream_ids=streams, n_captures=1,
                        workers=1, family="cmy8", pitch_in=1 / 300)


def diag_capture(capture: str = CAP_A, ordinal: int = 0) -> data.CaptureOpen:
    return data.CaptureOpen(capture=capture, dpi=2400.0, shape_yx=(600, 400),
                            channels=3, duplicate=False, ordinal=ordinal)
