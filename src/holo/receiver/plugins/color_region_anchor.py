from __future__ import annotations

import numpy as np
from scipy import ndimage

from ..data import WindowRows
from ..lib import aperture, page_map
from ..lib.aperture import APERTURE_CELLS
from ..lib.page_map import Pose

# The aperture's width in cells is `lib/aperture.APERTURE_CELLS`, the
# one declaration, imported above by name for the importers of
# `color_region_anchor.APERTURE_CELLS` (the analyzer among them).

Planes = tuple[np.ndarray, np.ndarray, np.ndarray]
#: Six terms of a native affine, as the analyzer and the instruments
#: under measure/ hold them; a colour window carries its `Pose`.
Affine = tuple[float, float, float, float, float, float]


#: The 2 x 2 of six affine terms.  No reader in the receiver calls it: a
#: window's 2 x 2 is `RegionWindow.pose.matrix()`.  It stays for the
#: analyzer (`analyzer/sample.py`) and instruments under measure/, which
#: hold the terms of a native affine, not a window's pose.
def pose_linear(affine: Affine) -> np.ndarray:
    a, b, _c, d, e, _f = affine
    return np.asarray(((a, b), (d, e)), np.float64)


def window_halo(pitch_px: float) -> int:
    return int(np.ceil(1.5 * pitch_px)) + 3


def points_halo(pitch_px: float) -> int:
    return int(np.ceil(APERTURE_CELLS * pitch_px)) + 2


def window_points(shape_yx_cells: tuple[int, int],
                  pose: Pose) -> np.ndarray:
    """The pixels of the four corners of the window's crop: its local
    cells two cells beyond each edge, cell to pixel through the mapping."""
    height, width = shape_yx_cells
    local = np.asarray(
        ((-2, -2), (-2, width + 2),
         (height + 2, -2), (height + 2, width + 2)),
        np.float64)
    return page_map.to_pixels(pose, local)


#: THE PRIMITIVES BELOW TAKE LOOKUP COORDINATES, not sample points:
#: `native_crop`, `crop_maximum`, `sample_rgb`, `sample_plane` and
#: `crop_features` are the filtered crop's own index arithmetic, and a
#: reader hands them `aperture.lookup_yx(points, width)` of its sample
#: points at the width it filters at (`lib/aperture`), and tests those
#: against the raster.  `features_at` makes its own from the scan points
#: it is given.
def native_crop(planes: Planes, points_yx: np.ndarray,
                halo: int) -> tuple[int, int, np.ndarray]:
    points = np.asarray(points_yx, np.float64)
    shape = planes[0].shape
    y0 = max(0, int(np.floor(points[:, 0].min())) - halo)
    x0 = max(0, int(np.floor(points[:, 1].min())) - halo)
    y1 = min(shape[0], int(np.ceil(points[:, 0].max())) + halo)
    x1 = min(shape[1], int(np.ceil(points[:, 1].max())) + halo)
    raw = np.stack(
        tuple(np.asarray(plane[y0:y1, x0:x1]) for plane in planes),
        axis=-1)
    return y0, x0, raw


def crop_maximum(planes: Planes, points_yx: np.ndarray,
                 halo: int) -> float:
    _y0, _x0, raw = native_crop(planes, points_yx, halo)
    return float(np.max(raw)) if raw.size else 0.0


def native_divisor(maxima: tuple[float, ...]) -> float:
    return 255.0 if max(maxima) > 1.5 else 1.0


def filtered_rgb(raw: np.ndarray, pitch_px: float,
                 divisor: float) -> np.ndarray:
    width = aperture.width_px(pitch_px)
    filtered = np.empty(raw.shape, np.float32)
    for channel in range(3):
        ndimage.uniform_filter(
            raw[..., channel], size=width,
            output=filtered[..., channel], mode="nearest")
    if divisor != 1.0:
        filtered /= np.float32(divisor)
    return filtered


def sample_rgb(filtered: np.ndarray, y0: int, x0: int,
               points_yx: np.ndarray) -> np.ndarray:
    local = np.asarray(points_yx, np.float64) - np.asarray(
        (y0, x0), np.float64)
    return np.stack(tuple(
        ndimage.map_coordinates(
            filtered[..., channel], local.T, order=1, mode="nearest",
            output=np.float64)
        for channel in range(3)), axis=1)


def sample_plane(filtered: np.ndarray, y0: int, x0: int,
                 points_yx: np.ndarray, plane: int) -> np.ndarray:
    """One channel of `sample_rgb`, for the price of one channel.

    Bit-identical to `sample_rgb(...)[:, plane]` -- the same crop-origin
    subtraction, the same order-1 nearest-edge interpolation, the same
    float64 output -- and 2.90x cheaper where the caller wants one plane
    (measured 2026-09-12 through the collection's own sampler, 961
    offsets x 4,096 sites: 0.341 s against 0.118 s, values equal).
    """
    local = np.asarray(points_yx, np.float64) - np.asarray(
        (y0, x0), np.float64)
    return ndimage.map_coordinates(filtered[..., plane], local.T, order=1,
                                   mode="nearest", output=np.float64)


def crop_features(crop: tuple[int, int, np.ndarray],
                  scan_points_yx: np.ndarray, pitch_px: float,
                  divisor: float) -> np.ndarray:
    y0, x0, raw = crop
    return sample_rgb(
        filtered_rgb(raw, pitch_px, divisor), y0, x0, scan_points_yx)


def features_at(
    planes: Planes,
    rows: WindowRows,
    page_linear: np.ndarray,
    offsets_dots_xy: tuple[np.ndarray | None, np.ndarray | None,
                           np.ndarray | None],
    cell_dots: int,
    pitch_px: float,
    divisor: float,
) -> np.ndarray | None:
    """One window's three planes, each read at its own page offset.

    `offsets_dots_xy` is per plane, `(N, 2)` in printed dots along the
    PAGE axes, row for row with `rows`; a plane with `None` is read at
    the pose.  Three point sets, ONE crop and ONE filter over their
    union, because the aperture is a property of the region and not of
    the plane.  Each plane is read through `sample_plane`, the base arm's
    own primitive, so its values are float64 interpolations of float32
    filtered nodes.  On the uint8 planes intake writes, a plane read at
    the pose equals the base arm's read at the same points bit for bit.
    On float planes it need not: the two arms filter crops that start at
    different origins, and scipy's running sum can then differ in a
    node's last float32 bit.

    Each plane's sample points become lookup coordinates at the read
    aperture of `pitch_px` (`lib/aperture`) first, and the test against
    the raster, the crop and the read are made on those: a lookup
    coordinate outside `[0, n - 1]` lies beyond the filtered raster's
    last sample.
    """
    shape = planes[0].shape
    width = aperture.width_px(pitch_px)
    points_by_plane: list[np.ndarray] = []
    for offset in offsets_dots_xy:
        points = aperture.lookup_yx(
            np.asarray(rows.scan_points_yx, np.float64) if offset is None
            else page_map.raster_points(rows.scan_points_yx, page_linear,
                                        offset, cell_dots), width)
        # ANY corrected point outside the raster makes the REGION's whole
        # corrected arm ineligible, not just this window's -- one None
        # collapses the tuple.  The shared pose stays usable and the base arm
        # still fits.  11-colour-planes-ctx.md:125-127.
        if points.size and (
            np.any(points[:, 0] < 0.0)
            or np.any(points[:, 1] < 0.0)
            or np.any(points[:, 0] > shape[0] - 1)
            or np.any(points[:, 1] > shape[1] - 1)
        ):
            return None
        points_by_plane.append(points)
    y0, x0, raw = native_crop(
        planes, np.concatenate(points_by_plane), points_halo(pitch_px))
    filtered = filtered_rgb(raw, pitch_px, divisor)
    result = np.empty((rows.page_cells_yx.shape[0], 3), np.float64)
    for plane, points in enumerate(points_by_plane):
        result[:, plane] = sample_plane(filtered, y0, x0, points, plane)
    return result
