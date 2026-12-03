"""THE ONLY DOOR to a window pose in fixtures, tests and instruments.

WHY THIS MODULE EXISTS.  A window's geometry is held in TWO conventions
that differ by half a cell, and until 2026-11-14 both were one bare
``tuple[float, ...]`` alias, ``anchor.Affine``:

* ``Placement.native_affine`` maps the PAGE's cell INDEX to pixels and
  must NOT carry the half cell, because every consumer adds it
  (``color_region.region_window`` and ``calibrate.scan_points_yx`` both
  read at ``M @ (page_cell + 0.5) + t``, through ``page_map.from_native``,
  which puts the half cell into the pose's origin);
* the pose a ``RegionWindow`` carries (``RegionWindow.pose``; a tuple of
  six until 2026-11-14) maps a WINDOW-LOCAL cell index straight to the
  pixel it samples, so its origin MUST already carry the half cell —
  ``Pose.points`` is a plain ``M @ local + t`` and adds nothing.

Until then nothing in the name or the type separated them.  An author
copying either one had even odds of being wrong, and the wrong half is
SILENT: a plane-common offset hides from every plane-relative
comparison, and the sampler's box aperture turns it into a clean loss of
contrast rather than into anything that looks like a bug.  THREE
fixtures were carrying the corner form on 2026-08-31 —
``measure/uplift_fixture.py``,
``measure/planek_fixture.py`` and
``src/holo/receiver/tests/test_h3_plugins_color.py`` — and each read every plane at
a QUARTER of its true contrast (measured: 31.5% cell error and fitted
contrast 0.073, against 0.002% and 0.292 on centres).

THE FIX IS UNREPRESENTABILITY, not a fourth guard.  No fixture composes
a window pose by hand any more.  A fixture states its geometry as a
``Placement`` — the same object the receiver's placement rows carry —
and ``window_pose`` runs the PRODUCTION composer over it.  The half cell
is then not a thing a fixture can get wrong, because a fixture never
spells it.

``src/holo/receiver/tests/test_h3_hygiene.py`` fails the build on any new
hand-rolled pose in ``measure/`` or ``src/holo/receiver/tests``, naming this module
and ``color_region.region_window`` as the two sanctioned doors.

This module lives under ``src/holo/receiver/tests`` rather than ``measure/`` for two
reasons: the ``_h3_`` prefix is what keeps the basename globally unique
under pytest's prepend import mode (``test_h3_conventions``), and
``measure`` already imports ``holo.receiver.tests`` freely (``_h3_sims``,
``_h3_facts``) while nothing in ``src/holo/receiver/tests`` may depend on the
instrument tree.
"""
from __future__ import annotations

import dataclasses
from fractions import Fraction
from types import SimpleNamespace

import numpy as np

from holo.receiver import data
from holo.receiver.format import identity
from holo.receiver.plugins import color_region

Extent = tuple[int, int, int, int]
WindowId = tuple[str, int, int, Extent]
#: The four quarter turns (``rot_k``) a pose test places at; moved here
#: from ``test_h3_aperture_centre`` on 2026-11-27 so that
#: ``test_h3_probe_centre`` imports no test module.
TURNS = (0, 1, 2, 3)


def page_native_affine(pitch_px: float,
                       margin_px: float) -> tuple[float, ...]:
    """The PAGE's cell-index -> pixel map, for ``native_affine``.

    NO HALF CELL, and no per-window origin: both belong to the composer.
    A page laid down as blocks whose cell (0, 0) block STARTS at pixel
    index ``margin_px``, cell ``c`` at ``margin_px + c * pitch_px``, and
    ``window_pose`` is what aims at the centre of it.  A native affine
    maps page cells by edge to pixels by centre, and pixel ``m`` spans
    ``m - 1/2`` to ``m + 1/2``, so the block's edge, the affine's offset,
    is ``margin_px - 1/2``.  RE-DERIVED 2026-11-14 with the aperture's
    centre (src/holo/receiver/docs/MAPPING-PLAN.md, section 4): the
    offset was ``margin_px``, half a pixel late, which an even-width read
    hid because its filter's samples lie half a pixel early
    (`lib/aperture`).
    """
    edge = float(margin_px) - 0.5
    return (float(pitch_px), 0.0, edge, 0.0, float(pitch_px), edge)


def affine_alone(native_affine: tuple[float, ...]) -> SimpleNamespace:
    """A native affine that stands for no placement, as
    ``page_map.pose_for`` reads one (it is duck-typed to a placement's
    ``native_affine``, ``print_steps`` and ``scan_joints``): the affine with
    empty slices, so the pose it gives carries no term."""
    return SimpleNamespace(native_affine=tuple(float(v) for v in native_affine),
                           print_steps=(), scan_joints=())


def window_placement(window_id: WindowId, native_affine: tuple[float, ...],
                     local_cells_yx: np.ndarray, *,
                     page_origin_yx: tuple[int, int] | None = None,
                     patch_ordinal: int = 0, page: int = 0,
                     region_index: int = 0, rot_k: int = 0,
                     pitch_px: float | None = None,
                     route: str = "fixture") -> data.Placement:
    """One window's geometry, stated the way the receiver states it.

    ``page_origin_yx`` defaults to the window id's own extent origin,
    which is the production invariant: a window's local cell (0, 0) is
    the page cell its extent starts at.  ``pitch_px`` defaults to the
    native affine's own y scale.
    """
    capture_id, level_index, _ordinal, extent = window_id
    origin = (int(extent[0]), int(extent[1])) if page_origin_yx is None \
        else (int(page_origin_yx[0]), int(page_origin_yx[1]))
    return data.Placement(
        window_id=window_id, capture_id=str(capture_id),
        level_index=int(level_index), region_index=int(region_index),
        patch_ordinal=int(patch_ordinal), page=int(page), rot_k=int(rot_k),
        page_origin_yx=origin,
        native_affine=tuple(float(term) for term in native_affine),
        pitch_px=(float(native_affine[0]) if pitch_px is None
                  else float(pitch_px)),
        route=route,
        local_cells_yx=np.asarray(local_cells_yx, np.int64))


def window_pose(row: object, placement: data.Placement, *,
                scale: Fraction = Fraction(1),
                declared_window_id: WindowId | None = None,
                ) -> color_region.RegionWindow:
    """Compose one window's pose THROUGH THE PRODUCTION COMPOSER.

    ``color_region.region_window`` reads a store; the store it reads is
    exactly three things — the format row, the placement, and the
    level's scale — so a fixture can hand it the real function rather
    than a re-implementation of it.  Everything the fixture would
    otherwise have spelled by hand (the half cell, the per-window
    origin, the rotation, the level rescale, the page clip) is
    production's answer, byte for byte.

    ``declared_window_id`` replaces ONLY the returned window's identity,
    never its geometry, for a fixture whose windows deliberately carry
    an id that is not their own extent.  The pose is composed from the
    placement's extent either way, so this cannot reintroduce a
    half-cell error; it is an identity hatch, not a geometry one.
    """
    store = SimpleNamespace(
        row=row,
        placement=lambda wid: placement,
        level=lambda capture_id, level_index: SimpleNamespace(scale=scale))
    window = color_region.region_window(store, placement.window_id)
    if declared_window_id is None:
        return window
    return dataclasses.replace(window, window_id=declared_window_id)


def grid_cells(start_yx: tuple[int, int],
               shape_yx: tuple[int, int]) -> np.ndarray:
    """The page cells of a rectangular window, row-major."""
    ys = np.arange(start_yx[0], start_yx[0] + shape_yx[0], dtype=np.int64)
    xs = np.arange(start_yx[1], start_yx[1] + shape_yx[1], dtype=np.int64)
    grid = np.stack(np.meshgrid(ys, xs, indexing="ij"), axis=-1)
    return grid.reshape(-1, 2)


# -- the site geometry every fixture engine shares --------------------
#
# ``identity.build_site_geometry`` is a PURE FUNCTION OF THE ROW, and it
# costs the same for a 7x7 toy as for a printed sheet: it draws the slot
# parameters over the whole counter space the row can address
# (``max_pages * tiles_per_page`` ~= 262,000 by construction), measured
# 0.11 s per call.  ``store.__init__`` calls it, so every per-test engine
# pays it again: measured 2026-09-05, 258 calls costing 27.2 s of a
# 49.8 s receiver fast lane.
#
# conftest.py's autouse session fixture installs ``memoised_site_geometry``
# over the production attribute for the whole lane (``store.__init__``
# reads it through the module, which is what lets one patch reach every
# engine); a module-level constant runs at collection, before any
# fixture, so it calls the memo by name.  The memo belongs here and NOT
# in ``identity``: that module's own comment refuses a shared mutable
# cache under free threading, and this one is legitimate only because a
# test session builds the same handful of rows over and over.
#
# SHARING IS SAFE.  ``build_site_geometry`` freezes all six arrays
# read-only before it returns, and ``_scramble`` is a pure lazy memo of a
# read-only plane, so a shared instance is bit-identical to a fresh one
# and cannot be mutated.  A racing rebuild under free threading yields an
# identical geometry, exactly as it does in production.
#
# THE ONE CONSTRAINT: a test that inspects a geometry's FRESH
# ``_scramble`` must build through ``build_site_geometry_uncached``, or
# its laziness pin silently becomes order-dependent on whatever else in
# the lane scrambled that row (test_h3_format_identity).

build_site_geometry_uncached = identity.build_site_geometry

_SITE_GEOMETRY: dict[identity.FormatRow, identity.SiteGeometry] = {}


def memoised_site_geometry(row: identity.FormatRow) -> identity.SiteGeometry:
    """``build_site_geometry`` keyed on the row itself, once per session."""
    geometry = _SITE_GEOMETRY.get(row)
    if geometry is None:
        geometry = build_site_geometry_uncached(row)
        _SITE_GEOMETRY[row] = geometry
    return geometry

