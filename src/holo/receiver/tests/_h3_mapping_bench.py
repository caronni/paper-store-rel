"""The in-memory engine the colour-side rows are driven on from their own
prepares (MAIN-THREAD-2026-11-27 4.5): a cmy8 page with one placed window,
its colour row and three plane rasters, and the tile rows' gates answered
by stubs.

Moved here from test_h3_window_mapping_jobs on 2026-11-27 unchanged, so
that test_h3_job_reach drives the same rows on the same planting: a test
module imports no other test module.
"""
from __future__ import annotations

import dataclasses
import types
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from holo.receiver import data, engine
from holo.receiver.plugins import local_ctx
from holo.receiver.tests import _h3_facts

CAPTURE_ID = _h3_facts.CAPTURE_ID
PPC = Fraction(4)
COLOR_FORMAT_REF = "c3-cmy8-r0550x0550x0547@10x10"
#: a cmy row: its streams are LABEL streams, each summing two toners
LABEL_FORMAT_REF = "c3-cmy-r0850@10x10"
WID = (CAPTURE_ID, 0, 0, _h3_facts.EXTENT)
LANE_PAGE = (CAPTURE_ID, 0, 0)

#: three planes that open to zeros, for a job that opens its planes before
#: the first consumer of its windows
ZEROS = tuple(SimpleNamespace(open=lambda: np.zeros((400, 400), np.float32))
              for _plane in range(3))


def mapping_engine(format_ref: str = COLOR_FORMAT_REF) -> engine._Engine:
    instance = _h3_facts.new_engine()
    instance = engine._Engine(dataclasses.replace(
        instance._request, format_ref=format_ref), [])
    instance._push_worker = lambda worker: None
    instance._ingest(_h3_facts.capture())
    instance._ingest(_h3_facts.window(wid=WID, ordinal=0))
    instance._ingest(_h3_facts.placement(WID, quality=1.0))
    instance._ingest(_h3_facts.color_row())
    for plane in "rgb":
        raster = data.PlaneRaster(
            capture_id=CAPTURE_ID, level_index=0, plane=plane,
            path=Path(f"planes/l0-{plane}.npy"), shape_px=(4096, 4096))
        instance._rasters = tuple(instance._rasters) + (raster,)
        instance._planes_by_lane.setdefault((CAPTURE_ID, 0), {})[
            plane] = raster
    return instance


#: a certified neighbour, for the gates of the tile rows' prepares
DONORS = ((0, 1),)


def tile_gates(monkeypatch: pytest.MonkeyPatch, instance: engine._Engine,
               armed: tuple[str, ...] = ()) -> None:
    """The tile rows' gates answered: a certified neighbour, the armed
    streams, and the lane's planes opening to zeros (a job opens them
    before its first consumer of the windows)."""
    monkeypatch.setattr(local_ctx, "certified_neighbours",
                        lambda *args, **kwargs: DONORS)
    monkeypatch.setattr(local_ctx, "armed_streams",
                        lambda *args, **kwargs: armed)
    stub_method(monkeypatch, instance, "rgb_planes",
                lambda _self, lane: ZEROS)


def stub_method(monkeypatch: pytest.MonkeyPatch, instance: engine._Engine,
                name: str, body: Callable[..., object]) -> None:
    """Answer `instance.name` by `body`, bound to the instance as the
    method it stands for, so that a job which captured the store's method
    holds the store (`__self__`) as it would without the stub, and a
    closure walk finds it."""
    monkeypatch.setattr(instance, name, types.MethodType(body, instance))
