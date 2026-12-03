"""The sawtooth tool's session fixtures: the receiver's sim captures its end-to-end case reads,
built by the receiver's own test support (in package form) from the shared render cache, under
the slow switch (`_h3_fixture_build._sim_gate`).  The receiver's conftest is not this tree's, so
the few fixtures read here are bound here, by the same calls."""
from __future__ import annotations

from pathlib import Path

import pytest

from holo.receiver.tests import _h3_sims, _h3_sims_steps, _h3_steps_support
from holo.receiver.tests._h3_fixture_build import _WORK_LOCK, _materialise, _sim_gate


@pytest.fixture(scope="session")
def sim_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("sawtooth-sims")


@pytest.fixture(scope="session")
def decode_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("sawtooth-decodes")


@pytest.fixture(scope="session")
def sim_k(sim_root: Path) -> _h3_sims.SimCapture:
    """The K sim capture (the receiver's `sim_k`)."""
    _sim_gate("the K sim capture")
    with _WORK_LOCK:
        outdir = _materialise("k", _h3_sims.make_k, _h3_sims.EXPECTED_K, sim_root)
    return _h3_sims.capture_k(outdir)


@pytest.fixture(scope="session")
def sim_k_steps_reg31(sim_root: Path) -> _h3_sims.SimCapture:
    """steps-k-reg31 (the receiver's `sim_k_steps_reg31`): the K sim's page with one dot of
    every 31st cell dropped on both page axes, from the stepped K group in the render cache."""
    _sim_gate("the stepped K page")
    outdir = _h3_steps_support.steps_group("k", sim_root)
    return _h3_sims_steps.capture_steps(outdir, "steps-k-reg31")
