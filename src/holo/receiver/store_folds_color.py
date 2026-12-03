"""The store's write half for the colour LANE's cells.

Split out of ``store_folds`` at its 1000-line seam (2026-11-22, the growth
rule of the colour head), the way that module was split out of ``store``:
``_ColorLaneFolds`` is a base of ``_Folds``, never instantiated, with no
state of its own, and every cell it writes is created by
``_Store.__init__``.  It holds the folds of the two facts a colour fire
publishes beside its evidence rows:

- ``ColorLaneFit``: the lane-page's assembled set (whose complement among
  the placed windows is the lane's assembly debt), the re-fit ordinal
  (the count of settled and field-owed fits performed, which prices the
  next re-fit at 160 x), the standing ``LaneHead``, and the growth rule's
  FIT BASIS (``plugins/color_region.growth_owed``), a cell of its own that
  every fit sets to the windows it covered, accepted or refused, growth or
  settled, so no other growth fit is owed before the next doubling; a
  growth fit never raises the ordinal;
- ``ColorCtxPopulation``: the lane's own context-fit population, kept per
  lane-page for the pooled arm across captures.

The colour ROW (``ColorEvidenceRow``) stays in ``store_folds``: it is a
tile-cover evidence cell and folds with the cover bookkeeping the K
evidence shares.
"""
from __future__ import annotations

import numpy as np

from . import data
from .descriptor import FactKey, KEY_COLOR_POP
from .plugins import color_region_head


class _ColorLaneFolds:

    def _fold_color_pop(
            self,
            fact: data.ColorCtxPopulation) -> tuple[bool,
                                                    tuple[FactKey, ...], str]:
        key = (fact.capture_id, fact.level_index, fact.page)
        standing = self._color_pops.get(key)
        changed = (standing is None
                   or standing.rung != fact.rung
                   or not np.array_equal(standing.keys_pyx, fact.keys_pyx)
                   or not np.array_equal(standing.states, fact.states)
                   or not np.array_equal(standing.kinds, fact.kinds)
                   or not np.array_equal(standing.bins, fact.bins)
                   or not np.array_equal(standing.search, fact.search)
                   or not np.array_equal(standing.scores, fact.scores,
                                         equal_nan=True))
        if not changed:
            return False, (), "other"
        self._color_pops[key] = fact
        self._pop_lanes.setdefault((fact.page, fact.rung), set()).add(key)
        return True, ((KEY_COLOR_POP, fact.page, fact.rung),), "other"

    def _fold_color_lane_fit(
            self,
            fact: color_region_head.ColorLaneFit,
            ) -> tuple[bool, tuple[FactKey, ...], str]:
        key = (fact.capture_id, fact.level_index, fact.page)
        self._color_lane_assembled.setdefault(key, set()).update(
            fact.assembled)
        # Every fit sets the fit basis, the windows it covered, whatever
        # its outcome or kind (color_region.growth_owed); a growth fit
        # is first work and never raises the re-fit ordinal.
        if fact.head_fitted:
            self._color_lane_fit_windows[key] = len(fact.assembled)
        if fact.head_fitted and not fact.growth:
            self._color_lane_head_fits[key] = (
                self._color_lane_head_fits.get(key, 0) + 1)
        if fact.head is not None:
            self._color_lane_head[key] = fact.head
        return True, (), "other"
