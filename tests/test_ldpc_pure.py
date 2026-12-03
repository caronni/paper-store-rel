"""ldpc_pure vs ldpc.py: the stdlib-free regeneration of the six frozen rungs.

src/paperholo/ldpc_pure.py re-derives the six e-IRA mother codes from
public standards and its own text (RFC 7693 BLAKE2b, Philox-4x64-10,
Lemire's bounded draw as numpy spells it, the construction rules of
ldpc.py). These tests pin that re-derivation against the live stack:

  1. the from-scratch primitives against hashlib and numpy;
  2. the restated constants against ldpc.py and tests/test_ldpc.py;
  3. every rung built by the pure module against ldpc.build_code field by
     field, against the golden H digests, and byte for byte against the
     committed JSON files (both copies);
  4. the module's own check() end to end.

A failure in 1 means hashlib or numpy changed its behaviour — the exact
liability ldpc_pure.py exists to survive: the committed files and the pure
module stand, the live stack drifted. A failure in 2–4 means ldpc.py, a
constant, or a committed file moved — that is a format fork, never a
reason to edit the pure module.

Paperholo lane (not in pyproject's testpaths; run only when wanted):
  env/bin/python -m pytest tests/test_ldpc_pure.py -q
or standalone, no pytest needed:
  env/bin/python tests/test_ldpc_pure.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

from paperholo import ldpc  # noqa: E402
from paperholo import ldpc_pure as pure  # noqa: E402
from paperholo.modulation import rng  # noqa: E402
import test_ldpc as anchors  # noqa: E402  (the golden H_SHA of the live stack)

RUNGS = tuple(pure.LADDER)
DATA_DIRS = (os.path.join(ROOT, "src", "holo", "core", "ldpc", "data"),
             os.path.join(ROOT, "src", "holo", "receiver", "lib", "ldpc_data"))

_BUILT: dict[str, dict] = {}


def _built(rate_id: str) -> dict:
    """One pure build per rung per process (a few seconds each)."""
    if rate_id not in _BUILT:
        _BUILT[rate_id] = pure.build(rate_id)
    return _BUILT[rate_id]


# ---------------------------------------------------------------------------
# 1. primitives
# ---------------------------------------------------------------------------

def test_blake2b_rfc_vector_and_hashlib():
    assert pure.blake2b(b"abc").hex() == pure.BLAKE2B_512_ABC
    pattern = bytes(range(256)) * 2
    battery = [b"", b"\x00", b"abc"] + [pattern[:n] for n in
                                        (63, 64, 65, 127, 128, 129, 200, 255,
                                         256, 257, 384, 400)]
    battery += [pure.SEED_PREFIX + r.encode() + pure.LABEL_PREFIX + b"0"
                for r in RUNGS]
    for data in battery:
        for digest_size in (1, 16, 32, 64):
            assert pure.blake2b(data, digest_size) == hashlib.blake2b(
                data, digest_size=digest_size).digest(), (len(data),
                                                          digest_size)


def test_pinned_philox_keys():
    for rate_id in RUNGS:
        seed = pure.SEED_PREFIX + rate_id.encode()
        label = pure.LABEL_PREFIX + b"0"
        key = pure.philox_key(seed, label)
        assert key.to_bytes(16, "little").hex() == pure.PHILOX_KEY_HEX[rate_id]
        assert key == int.from_bytes(
            hashlib.blake2b(seed + label, digest_size=16).digest(), "little")


def test_philox_words_match_numpy():
    for rate_id in RUNGS:
        key = int(pure.PHILOX_KEY_HEX[rate_id] and int.from_bytes(
            bytes.fromhex(pure.PHILOX_KEY_HEX[rate_id]), "little"))
        want = [int(x) for x in np.random.Philox(key=key).random_raw(64)]
        ours = pure.Philox(key)
        assert [ours.next64() for _ in range(64)] == want, rate_id


def test_integers_match_numpy_generator():
    key = pure.philox_key(b"test_ldpc_pure", b"integers")
    g_np = np.random.Generator(np.random.Philox(key=key))
    g_us = pure.Philox(key)
    for high in (2, 3, 7, 29, 64, 1855, 1856, 1 << 20, (1 << 31) + 7,
                 (1 << 32) - 1, 1 << 32):
        for low in ((0, 1) if high > 2 else (0,)):
            assert g_us.integers(low, high, 13) == \
                [int(x) for x in g_np.integers(low, high, size=13)], (low, high)
            assert g_us.integers(low, high) == int(g_np.integers(low, high))
    # rng == 0 draws nothing on either side
    assert g_us.integers(5, 6, 3) == [5, 5, 5]
    assert list(g_np.integers(5, 6, size=3)) == [5, 5, 5]
    assert g_us.integers(0, 29) == int(g_np.integers(0, 29))
    # outside the covered region the reference refuses rather than guesses
    with pytest.raises(ValueError):
        g_us.integers(0, (1 << 32) + 1)
    with pytest.raises(ValueError):
        g_us.integers(3, 3)


def test_construction_stream_matches_modulation_rng():
    for rate_id in RUNGS:
        spec = ldpc.LDPC_LADDER[rate_id]
        g_live = rng(spec.seed_label, b"eira-H/restart0")
        g_ours = pure.construction_rng(rate_id, 0)
        assert pure.fisher_yates(g_ours, spec.m_bits) == \
            ldpc._fisher_yates(g_live, spec.m_bits).tolist()
        mb = spec.m_bits // pure.Z
        for _ in range(4):
            assert g_ours.integers(0, mb, spec.heavy_deg) == \
                [int(x) for x in g_live.integers(0, mb, size=spec.heavy_deg)]
            assert g_ours.integers(0, pure.Z, spec.heavy_deg) == \
                [int(x) for x in g_live.integers(0, pure.Z,
                                                 size=spec.heavy_deg)]


# ---------------------------------------------------------------------------
# 2. the restated constants
# ---------------------------------------------------------------------------

def test_restated_constants_match_ldpc_and_anchors():
    assert set(pure.LADDER) == set(ldpc.LDPC_LADDER)
    for rate_id, spec in ldpc.LDPC_LADDER.items():
        k_bits, heavy_deg = pure.LADDER[rate_id]
        assert (spec.k_bits, spec.heavy_deg) == (k_bits, heavy_deg)
        assert (spec.n_bits, spec.z, spec.gap_min) == (pure.N_BITS, pure.Z,
                                                       pure.GAP_MIN)
        assert spec.seed_label == pure.SEED_PREFIX + rate_id.encode()
        assert ldpc._n_heavy(spec) == pure.N_HEAVY[rate_id] \
            == pure.n_heavy(k_bits // pure.Z)
    assert pure.HEAVY_FRAC == ldpc.HEAVY_FRAC
    assert pure.MAX_COL_ATTEMPTS == ldpc._MAX_COL_ATTEMPTS
    assert pure.MAX_RESTARTS == ldpc._MAX_RESTARTS
    assert pure.H_SHA == anchors.H_SHA
    for rate_id in RUNGS:
        with open(os.path.join(DATA_DIRS[0], rate_id + ".json")) as f:
            assert json.load(f)["comment"] == pure.JSON_COMMENT


# ---------------------------------------------------------------------------
# 3. the six rungs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("rate_id", RUNGS)
def test_rung_matches_build_code(rate_id):
    ours = _built(rate_id)
    live = ldpc.build_code(ldpc.LDPC_LADDER[rate_id])
    assert ours["restart"] == live.restart
    assert ours["pi"] == live.pi.tolist()
    assert ours["heavy_rows"] == live.heavy_rows.tolist()
    assert ours["heavy_shifts"] == live.heavy_shifts.tolist()
    assert ours["light_rows"] == live.light_rows.tolist()
    assert ours["light_shifts"] == live.light_shifts.tolist()
    assert ours["edges"] == list(zip(live.edge_chk.tolist(),
                                     live.edge_var.tolist()))


@pytest.mark.parametrize("rate_id", RUNGS)
def test_rung_matches_golden_digest(rate_id):
    ours = _built(rate_id)
    assert hashlib.sha256(pure.edge_bytes(ours["edges"])).hexdigest() \
        == anchors.H_SHA[rate_id], f"{rate_id}: format fork"


@pytest.mark.parametrize("rate_id", RUNGS)
def test_rung_json_byte_identical(rate_id):
    text = pure.document_text(_built(rate_id)).encode("utf-8")
    for data_dir in DATA_DIRS:
        with open(os.path.join(data_dir, rate_id + ".json"), "rb") as f:
            assert f.read() == text, os.path.relpath(data_dir, ROOT)


def test_write_all_reproduces_the_files(tmp_path):
    written = pure.write_all(str(tmp_path))
    assert sorted(os.path.basename(p) for p in written) == \
        sorted(r + ".json" for r in RUNGS)
    for path in written:
        with open(path, "rb") as f, open(
                os.path.join(DATA_DIRS[0], os.path.basename(path)), "rb") as g:
            assert f.read() == g.read(), path


# ---------------------------------------------------------------------------
# 4. the module's own check, end to end
# ---------------------------------------------------------------------------

def test_check_passes():
    assert pure.check(verbose=False)


if __name__ == "__main__":
    import tempfile
    fns = [(n, f) for n, f in sorted(globals().items())
           if n.startswith("test_") and callable(f)]
    for n, f in fns:
        if n == "test_write_all_reproduces_the_files":
            with tempfile.TemporaryDirectory() as d:
                f(d)
        elif n.startswith("test_rung_"):
            for r in RUNGS:
                f(r)
        else:
            f()
        print(f"ok {n}")
    print(f"{len(fns)} checks passed (numpy {np.__version__})")
