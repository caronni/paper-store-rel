"""The aperture: the box a level raster is read through, in one home.

Every reader of a level raster averages a cell through a box of
`width_px(pitch)` level pixels, made with
`scipy.ndimage.uniform_filter(raw, size=width, mode="nearest")`, and then
reads the filtered raster with bilinear interpolation.  This module
declares the box's width in cells once, gives the width in pixels, and
states where the filtered raster's samples lie.

Where the samples lie.  For an odd width, filtered sample `i` is the
mean of raw pixels `i - (w - 1)/2` to `i + (w - 1)/2`, so it lies on
pixel `i`.  For an even width it is the mean of raw pixels `i - w/2` to
`i + w/2 - 1`, so it lies at pixel coordinate `i - 1/2`: half a pixel
before the pixel centre on both raster axes.  A cell whose sample point
is `p` (level pixels by centre, the mapping's `y`) is therefore looked up
at `lookup_yx(p, w)`, which is `p + 1/2` at an even width and `p` at an
odd one.  A pose is the mapping, page cell to the pixel where the cell
is; the aperture is a property of the read, so the half pixel belongs to
the read and to nothing else.

The rule for readers: a read turns its sample points into lookup
coordinates once, through `lookup_yx`, before any arithmetic of its own
(crop bounds, tests against the raster or the crop, lattice indices,
`map_coordinates`).  Everything after that call works in the filtered
raster's own index space.  No reader spells the half pixel, and nothing
outside `lookup_yx` branches on the width's parity
(src/holo/receiver/docs/MAPPING-PLAN.md, section 4, the aperture's
centre).
"""
from __future__ import annotations

import numpy as np

#: The box's width in cell pitches, about 1/sqrt(2): the rotation
#: compromise that keeps an axis-aligned box inside one printed cell
#: even at 45 deg (docs/RECEIVE-DESIGN-EVIDENCE.md:130, from e022),
#: carried from v1's payload sampler (09-detect-calibrate-k.md:52).
#: The only declaration: the pose aperture and every read aperture take
#: it from here.
APERTURE_CELLS: float = 0.7


def width_px(pitch_px: float,
             aperture_cells: float = APERTURE_CELLS) -> int:
    """The aperture's width in level pixels at a pitch in level pixels.

    `aperture_cells` is the analyzer's knob (`analyzer/sample.py`); the
    receiver always reads at `APERTURE_CELLS`.  Python's `round` on the
    float product, half to even, as every reader has rounded it.
    """
    return max(1, int(round(float(aperture_cells) * float(pitch_px))))


def lookup_yx(points_yx: np.ndarray, width: int) -> np.ndarray:
    """Sample points to the coordinates a box-filtered raster is read at.

    `points_yx` is `(..., 2)` in level pixels by centre; `width` is the
    width in pixels the raster was filtered at.  At an even width every
    coordinate grows by 1/2, since sample `i` of the filtered raster lies
    at `i - 1/2`; at an odd width the points come back as they are, to
    the bit.  The map is a translation, so `lookup_yx(0, width)` is its
    whole content.
    """
    points = np.asarray(points_yx, np.float64)
    if int(width) % 2:
        return points
    return points + 0.5
