"""The survey's synthetic lattice, shared by the intake and survey tests.

Moved here on 2026-11-27 from `test_h3_plugins_intake_survey`, verbatim but for the builder's name
(`_lattice_grey` there is `render_lattice_grey` here, since that module's pytest fixture is called
`lattice_grey`), so that `test_h3_survey_declared_line` imports no test module (the suite's rule
since 2026-11-24: shared definitions live in `_h3_*` helpers).  `test_h3_plugins_intake_survey`
reads it from here, so the lattice has one spelling.

The lattice: `LATTICE_CELLS` square cells of `LATTICE_PITCH_PX` px, each dark or light at even odds
from `LATTICE_SEED`, inside a light margin of `LATTICE_MARGIN_PX` px, with Gaussian noise of 2 grey
levels; at `LATTICE_DPI` that pitch is `LATTICE_PITCH_IN` (1/200 in at 1200 dpi).

Importing this module builds nothing.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np

LATTICE_PITCH_PX = 6
LATTICE_CELLS = 120
LATTICE_MARGIN_PX = 40
LATTICE_SEED = 5
LATTICE_DPI = 1200.0
LATTICE_PITCH_IN = Fraction(1, 200)


def render_lattice_grey() -> np.ndarray:
    rng = np.random.default_rng(LATTICE_SEED)
    bits = rng.random((LATTICE_CELLS, LATTICE_CELLS)) < 0.5
    span = LATTICE_CELLS * LATTICE_PITCH_PX
    side = span + 2 * LATTICE_MARGIN_PX
    image = np.full((side, side), 240, np.uint8)
    block = np.kron(
        np.where(bits, 70, 240).astype(np.uint8),
        np.ones((LATTICE_PITCH_PX, LATTICE_PITCH_PX), np.uint8))
    image[LATTICE_MARGIN_PX:LATTICE_MARGIN_PX + span,
          LATTICE_MARGIN_PX:LATTICE_MARGIN_PX + span] = block
    noise = rng.normal(0.0, 2.0, image.shape).astype(np.int16)
    return np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)
