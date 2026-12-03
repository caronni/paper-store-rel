"""Two synthetic colour pages, each read by more than one test module.

Moved out of `test_h3_plugins_color` and `test_h3_plugins_planek` on 2026-11-24 (the whole-lane
review) so that `test_h3_field_lifecycle` and `test_h3_field_consumers`, which drew on them,
import no test module:

* `test_h3_plugins_color`'s printed page: the `CMY8_TINY` row's states as RGB planes of
  `RASTER_PPC` px a cell inside a `RASTER_MARGIN_PX` margin, seeded noise, saved as plane
  rasters (`page_cells`, `printed_planes`);
* `test_h3_plugins_planek`'s sweep page: the `SWEEP_FORMAT_REF` row's reference states with
  seeded data cells (`sweep_page_states`), drawn with one plane's ink moved by a given number
  of dots (`displaced_page`), and a uniform plane field (`field_xy`).

Importing this module builds nothing.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from holo.receiver import data
from holo.receiver.format import tile_codec
from holo.receiver.plugins import color_model, color_region

# ------------------------------------------------ the printed CMY8 page
CMY8_TINY = "c3-cmy8-r0550@2x2"
RASTER_PPC = 6
RASTER_MARGIN_PX = 24
RASTER_PAPER = 240
RASTER_INK = 60
RASTER_NOISE_SEED = 9


def page_cells(row: object) -> np.ndarray:
    """Every cell of `row`'s page, (y, x) row-major, int."""
    height, width = row.cells_yx
    return np.stack(np.meshgrid(np.arange(height), np.arange(width),
                                indexing="ij"), axis=-1).reshape(-1, 2)


def printed_planes(row: object, full_states: np.ndarray,
                   tmp_path: Path) -> tuple[data.PlaneRaster, ...]:
    """The page's states printed as three planes (r, g, b), each saved under `tmp_path`."""
    height, width = row.cells_yx
    bits = tile_codec.states_to_planes(full_states).reshape(
        height, width, 3)
    side_y = height * RASTER_PPC + 2 * RASTER_MARGIN_PX
    side_x = width * RASTER_PPC + 2 * RASTER_MARGIN_PX
    image = np.full((side_y, side_x, 3), RASTER_PAPER, np.uint8)
    block = np.kron(
        np.where(bits, RASTER_INK, RASTER_PAPER).astype(
            np.uint8).transpose(2, 0, 1),
        np.ones((RASTER_PPC, RASTER_PPC), np.uint8)).transpose(1, 2, 0)
    image[RASTER_MARGIN_PX:RASTER_MARGIN_PX + height * RASTER_PPC,
          RASTER_MARGIN_PX:RASTER_MARGIN_PX + width * RASTER_PPC] = block
    rng = np.random.default_rng(RASTER_NOISE_SEED)
    image = np.clip(
        image.astype(np.int16) + rng.normal(0.0, 2.0, image.shape).astype(
            np.int16), 0, 255).astype(np.uint8)
    planes = []
    for index, name in enumerate("rgb"):
        path = tmp_path / f"{name}.npy"
        np.save(path, image[..., index])
        planes.append(data.PlaneRaster("cap", 0, name, path,
                                       image.shape[:2]))
    return tuple(planes)


# ------------------------------------------------------ the sweep page
SWEEP_FORMAT_REF = "c3-cmy8-r0550@2x2"
#: 12 px per cell against a 3-dot cell puts 4 pixels on a printed dot,
#: so the injected 1.75 dots is exactly 7 pixels and the stimulus needs
#: no interpolation to build.
SWEEP_PPC = 12
SWEEP_MARGIN_PX = 24
SWEEP_SHIFT_DOTS = 1.75
SWEEP_PLANE = 2
SWEEP_PAPER = 240
SWEEP_INK = 60
SWEEP_SEED = 20260907


def sweep_page_states(row: object, geometry: object
                      ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(cells, the reference states with -1 off the furniture, the full states with seeded
    data cells)."""
    height, width = row.cells_yx
    cells = np.stack(np.meshgrid(np.arange(height), np.arange(width),
                                 indexing="ij"), axis=-1).reshape(-1, 2)
    states, _kinds = color_model.reference_states(row, geometry, 0, cells)
    rng = np.random.default_rng(SWEEP_SEED)
    full = np.where(states >= 0, states,
                    rng.integers(0, 8, states.size)).astype(np.uint8)
    return cells, states, full


def displaced_page(row: object, full: np.ndarray, shift_dots: float,
                   plane: int) -> tuple[np.ndarray, ...]:
    """The page as pixels, with ONE plane's ink moved along page +x."""
    height, width = row.cells_yx
    bits = tile_codec.states_to_planes(full).reshape(height, width, 3)
    block = np.kron(bits.astype(np.uint8),
                    np.ones((SWEEP_PPC, SWEEP_PPC, 1), np.uint8))
    side_y = height * SWEEP_PPC + 2 * SWEEP_MARGIN_PX
    side_x = width * SWEEP_PPC + 2 * SWEEP_MARGIN_PX
    px_per_dot = SWEEP_PPC // color_region.cell_dots_of(row)
    planes = []
    for channel in range(3):
        raster = np.full((side_y, side_x), SWEEP_PAPER, np.uint8)
        raster[SWEEP_MARGIN_PX:SWEEP_MARGIN_PX + height * SWEEP_PPC,
               SWEEP_MARGIN_PX:SWEEP_MARGIN_PX + width * SWEEP_PPC] = (
            np.where(block[..., channel] > 0, SWEEP_INK, SWEEP_PAPER))
        if channel == plane:
            raster = np.roll(raster,
                             int(round(shift_dots * px_per_dot)), axis=1)
        planes.append(raster)
    return tuple(planes)


def field_xy(delta_x: float, delta_y: float,
             tiles_yx: tuple[int, int]) -> data.PlaneField:
    """A plane field of page 0, plane 2, uniform at (delta_x, delta_y) dots, fully supported."""
    delta = np.zeros((*tiles_yx, 2), np.float64)
    delta[..., 0], delta[..., 1] = delta_x, delta_y
    return data.PlaneField(page=0, plane=2, delta_dots_xy=delta,
                           support=np.ones(tiles_yx),
                           uncertainty_dots=np.zeros(tiles_yx, np.float64),
                           n_observations=1, n_captures=1, ordinal=1)
