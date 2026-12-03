"""What the three cross-tree drift modules share.

The drift corpus compares the receiver's copy of each printed-format
function with src/holo's, bit for bit on seeded inputs, once a merge in the
slow lane.  It is three modules cut along their seams (2026-11-24, the
whole-lane review, R3 B17), each under the receiver's 1,000-line rule:

- test_h3_drift_kernels: BCH, LDPC, the tile and frame codecs, the cmy
  demaps;
- test_h3_drift_format: keystream, metadata, pilots, the cmy furniture, the
  fountain's assignment, the close of v1-emitted volumes;
- test_h3_drift_declared: the declared divergences, the constant tables,
  the mother-code bytes, and identity, grammar, layout and page emission.

This module holds their gate, the rung set, the corpus seed, the corpus
size and the array equality, once.  It imports nothing of src/holo: each
drift module guards its own cross-tree imports with `pytest.importorskip`,
which test_h3_conventions counts per module.  Importing it builds nothing.
"""
from __future__ import annotations

import numpy as np
import pytest

from holo.receiver.tests import _h3_support

#: Every drift module's `pytestmark`: the corpus runs in the slow lane only.
SLOW_LANE_ONLY = pytest.mark.skipif(
    not _h3_support.slow_lane(),
    reason=f"cross-tree drift equivalence is a full-lane corpus: set "
           f"{_h3_support.SLOW_LANE_ENV}=1")

#: The six frozen LDPC rungs, the mother codes both trees carry.
RATE_IDS = ("r0547", "r0550", "r0625", "r0700", "r0775", "r0850")

#: The seed of the format corpora's generators.
FORMAT_SEED = 20260828


def corpus_size(slow_lane: int, oracle_sweeps: int) -> int:
    """A corpus's size: `slow_lane` in the slow lane, `oracle_sweeps` under
    HOLO3_RUN_ORACLE_SWEEPS."""
    return oracle_sweeps if _h3_support.oracle_sweeps() else slow_lane


def eq_arrays(a: np.ndarray, b: np.ndarray) -> bool:
    """Equal dtype, equal shape, equal values."""
    a = np.asarray(a)
    b = np.asarray(b)
    return (a.dtype == b.dtype and a.shape == b.shape
            and bool(np.array_equal(a, b)))
