"""Cross-tree drift, the printed format's functions.

The receiver's keystream, metadata, pilots, cmy furniture and fountain
assignment against src/holo's, bit for bit on seeded corpora and against
the keystream's stdlib spec reference and the cmy spec vectors; and the
receiver's close of volumes src/holo emitted (K, cmy7, cmy8, pooled), with
its refusals.  Slow lane only; one of the three drift modules
(`_h3_drift_support` names the cut of 2026-11-24).  The constants each pair
shares are swept by test_h3_drift_declared, not here.
"""


from __future__ import annotations

import hashlib
import importlib.util
import math
from dataclasses import dataclass
from types import ModuleType

import numpy as np
import pytest

from holo.receiver.format import close as h3_close
from holo.receiver.format import fountain as h3_fountain
from holo.receiver.format import identity as h3_identity
from holo.receiver.format import keystream as h3_ks
from holo.receiver.format import metadata as h3_md
from holo.receiver.format import pilots as h3_pilots
from holo.receiver.tests import _h3_support
from holo.receiver.tests._h3_drift_support import (FORMAT_SEED,
                                                   SLOW_LANE_ONLY,
                                                   corpus_size, eq_arrays)

v1_bch = pytest.importorskip("holo.core.bch")
v1_fountain = pytest.importorskip("holo.core.fountain")
v1_ks = pytest.importorskip("holo.core.keystream")
v1_ks_spec = pytest.importorskip("holo.core.keystream_spec")
v1_envelope = pytest.importorskip("holo.format.envelope")
v1_fossils = pytest.importorskip("holo.format.fossils")
v1_md = pytest.importorskip("holo.format.metadata")
v1_pilots = pytest.importorskip("holo.format.pilots")
v1_resolve = pytest.importorskip("holo.format.resolve")
v1_streamset = pytest.importorskip("holo.format.streamset")

pytestmark = SLOW_LANE_ONLY


SEEDS = (
    b"holo/v1/c2-r0550/3328x2304",
    b"holo/v1/c2-r0700/3392x2368",
    b"holo/v2/c2-cmy8-r0700@53x37",
    b"holo/v1/sites/p100",
    b"holo/v1/sites/p120",
)
GOLD_SEED = SEEDS[0]
COLOR_SEED = SEEDS[2]

AUX_BY_DOMAIN = {1: (0, 3), 2: (0, 3), 3: (1, 3), 4: (0,), 5: (0,), 6: (0,),
                 7: (0,), 8: (0,), 9: (0,), 10: (0,), 11: (0,), 12: (0,),
                 13: (1, 2, 3), 14: (0, 1, 2, 3), 15: (0, 1, 2, 3)}

P100 = v1_fossils.FAMILY_SEED_P100
P120 = v1_fossils.FAMILY_SEED_P120


@pytest.mark.parametrize("seed", SEEDS)
def test_keystream_kdf_matches_v1_production_and_the_stdlib_reference(seed):
    assert h3_ks.kdf(seed) == v1_ks.kdf(seed) == v1_ks_spec.kdf(seed)


def test_keystream_counters_match_v1_and_refuse_identically_out_of_range():
    rng = np.random.default_rng(FORMAT_SEED)
    major = rng.integers(0, 1 << 24, size=7)
    u = rng.integers(0, 1 << 32, size=7)
    v = rng.integers(0, 1 << 32, size=7)
    assert eq_arrays(h3_ks.counters(9, 2, major, u, v),
                     v1_ks.counters(9, 2, major, u, v))
    assert eq_arrays(h3_ks.counters(1, 3, 2, np.arange(5), 0),
                     v1_ks.counters(1, 3, 2, np.arange(5), 0))
    for bad in ((1, 0, 1 << 24, 0, 0), (1, 0, 0, -1, 0), (1, 0, 0, 0, 1 << 32),
                (300, 0, 0, 0, 0), (1, 256, 0, 0, 0), (-1, 0, 0, 0, 0)):
        with pytest.raises(ValueError):
            h3_ks.counters(*bad)
        with pytest.raises(ValueError):
            v1_ks.counters(*bad)


@pytest.mark.parametrize("domain", sorted(AUX_BY_DOMAIN))
def test_keystream_blocks_and_bits_match_v1_and_the_spec_reference(domain):
    rng = np.random.default_rng(FORMAT_SEED + domain)
    seeds = (GOLD_SEED, COLOR_SEED, SEEDS[4])
    for seed in (seeds if _h3_support.oracle_sweeps() else seeds[:2]):
        for aux in AUX_BY_DOMAIN[domain]:
            major = rng.integers(0, 1 << 24, size=4)
            u = rng.integers(0, 1 << 32, size=4)
            v = rng.integers(0, 1 << 32, size=4)
            mine = h3_ks.blocks(seed, domain, aux, major, u, v)
            assert eq_arrays(mine, v1_ks.blocks(seed, domain, aux, major, u, v))
            assert eq_arrays(h3_ks.bits(seed, domain, aux, major, u, v),
                             v1_ks.bits(seed, domain, aux, major, u, v))
            assert mine[0].tobytes() == v1_ks_spec.block(
                seed, domain, aux, int(major[0]), int(u[0]), int(v[0]))
            assert int(h3_ks.bits(seed, domain, aux, int(major[1]),
                                  int(u[1]), int(v[1]))[0]) == v1_ks_spec.bit(
                seed, domain, aux, int(major[1]), int(u[1]), int(v[1]))


def test_keystream_keys64_and_payload_bits_match_v1():
    tiles = np.array([0, 1, 17, 839, 1871], dtype=np.int64)
    for seed in (GOLD_SEED, SEEDS[1]):
        for page in (0, 139):
            mine = h3_ks.keys64(seed, h3_ks.DOMAIN_BLOCK_ASSIGN, 0, page,
                                tiles, 0)
            assert eq_arrays(mine, v1_ks.keys64(
                seed, v1_ks.DOMAIN_BLOCK_ASSIGN, 0, page, tiles, 0))
            expected = np.array(
                [v1_ks_spec.block_assign_key(seed, page, int(t))
                 for t in tiles], dtype=np.uint64)
            assert np.array_equal(mine, expected)
    for seed, plane, page, shape in ((GOLD_SEED, 3, 0, (64, 128)),
                                     (GOLD_SEED, 0, 1, (7, 1)),
                                     (SEEDS[1], 3, 139, (3, 333)),
                                     (COLOR_SEED, 2, 0, (33, 65))):
        assert eq_arrays(h3_ks.payload_bits(seed, plane, page, shape),
                         v1_ks.payload_bits(seed, plane, page, shape))


def test_keystream_fountain_row_bits_match_v1_and_the_spec_reference():
    rows = np.array([0, 3, 4095], dtype=np.int64)
    for n_cols in (1, 127, 128, 129, 4001):
        mine = h3_ks.fountain_rows_bits(GOLD_SEED, 63, rows, n_cols)
        assert eq_arrays(mine, v1_ks.fountain_rows_bits(
            GOLD_SEED, 63, rows, n_cols))
        for row_index, row in enumerate(rows):
            for col in {0, n_cols - 1, min(130, n_cols - 1)}:
                assert int(mine[row_index, col]) == \
                    v1_ks_spec.fountain_coeff_bit(GOLD_SEED, 63, int(row), col)


def test_keystream_colour_fountain_and_block_assign_match_v1():
    rows = np.array([0, 7], dtype=np.int64)
    aux_of = {"main": 0, "C": 1, "M": 2, "Y": 3}
    for stream in ("main", "C", "M", "Y", 0, 1, 2, 3):
        mine = h3_ks.color_fountain_rows_bits(COLOR_SEED, stream, 5, rows, 300)
        assert eq_arrays(mine, v1_ks.color_fountain_rows_bits(
            COLOR_SEED, stream, 5, rows, 300))
        aux = stream if isinstance(stream, int) else aux_of[stream]
        assert int(mine[1, 299]) == v1_ks_spec.color_fountain_coeff_bit(
            COLOR_SEED, aux, 5, 7, 299)
    tiles = np.array([0, 1, 17, 839, 1871], dtype=np.int64)
    for stream in ("main", "C", "M", "Y"):
        mine = h3_ks.color_block_assign_keys(COLOR_SEED, stream, 3, tiles)
        assert eq_arrays(mine, v1_ks.color_block_assign_keys(
            COLOR_SEED, stream, 3, tiles))
        expected = np.array(
            [v1_ks_spec.color_block_assign_key(COLOR_SEED, aux_of[stream], 3,
                                               int(t)) for t in tiles],
            dtype=np.uint64)
        assert np.array_equal(mine, expected)


def test_keystream_item_permutations_match_v1_and_are_bijections():
    rows = (("dust", h3_ks.color_dust_permutation, v1_ks.color_dust_permutation,
             v1_ks_spec.color_dust_order_key, (20, 5, 1, 0)),
            ("interleave", h3_ks.cmy7_interleave_permutation,
             v1_ks.cmy7_interleave_permutation, v1_ks_spec.cmy7_interleave_key,
             (10934, 33)),
            ("cells", h3_ks.color_cell_permutation,
             v1_ks.color_cell_permutation, v1_ks_spec.color_cell_order_key,
             (3976, 11)))
    for _name, mine_fn, v1_fn, key_fn, sizes in rows:
        for size in sizes:
            for tile_counter in (0, 261143):
                mine = mine_fn(COLOR_SEED, tile_counter, size)
                assert eq_arrays(mine, v1_fn(COLOR_SEED, tile_counter, size))
                assert np.array_equal(np.sort(mine), np.arange(size))
                if 0 < size <= 40:
                    keys = [key_fn(COLOR_SEED, tile_counter, i)
                            for i in range(size)]
                    expected = sorted(range(size), key=lambda i: (keys[i], i))
                    assert list(mine) == expected


def test_keystream_dither_bits_match_v1_and_the_spec_reference():
    for size in (10934, 17):
        for tile_counter in (0, 1871):
            mine = h3_ks.cmy7_dither_bits(COLOR_SEED, tile_counter, size)
            assert eq_arrays(mine, v1_ks.cmy7_dither_bits(
                COLOR_SEED, tile_counter, size))
            assert int(mine[size - 1]) == v1_ks_spec.cmy7_dither_bit(
                COLOR_SEED, tile_counter, size - 1)
    for stream in ("C", "M", "Y", 1, 2, 3):
        mine = h3_ks.cmy8_dither_bits(COLOR_SEED, stream, 7, 3976)
        assert eq_arrays(mine, v1_ks.cmy8_dither_bits(
            COLOR_SEED, stream, 7, 3976))
        aux = stream if isinstance(stream, int) else {"C": 1, "M": 2,
                                                      "Y": 3}[stream]
        assert int(mine[3975]) == v1_ks_spec.cmy8_dither_bit(
            COLOR_SEED, aux, 7, 3975)


def test_keystream_bounded_draws_ladder_matches_v1_and_the_spec_reference():
    us = np.array([0, 1, 42, 99, 100000], dtype=np.int64)
    for bound in (2, 6, 7, 49, 64, 100, 256):
        for domain in (h3_ks.DOMAIN_PILOT_SITES, h3_ks.DOMAIN_FILLER_SITES):
            mine = h3_ks.bounded_draws(GOLD_SEED, domain, us, bound)
            assert eq_arrays(mine, v1_ks.bounded_draws(
                GOLD_SEED, domain, us, bound))
            for i, u in enumerate(us):
                assert int(mine[i]) == v1_ks_spec.bounded_draw(
                    GOLD_SEED, domain, int(u), bound)


def test_keystream_slot_perm_params_match_v1_and_stay_coprime():
    tile_counters = np.array([0, 1, 7, 1871, 261143], dtype=np.int64)
    for n_slots in (3996, 3976, 10, 2):
        a3, b3 = h3_ks.slot_perm_params(GOLD_SEED, tile_counters, n_slots)
        a1, b1 = v1_ks.slot_perm_params(GOLD_SEED, tile_counters, n_slots)
        assert eq_arrays(a3, a1)
        assert eq_arrays(b3, b1)
        for i, tile_counter in enumerate(tile_counters):
            assert v1_ks_spec.slot_perm_param(
                GOLD_SEED, int(tile_counter), n_slots) == (int(a3[i]),
                                                           int(b3[i]))
            assert math.gcd(int(a3[i]), n_slots) == 1


def test_metadata_coefficient_tables_match_v1():
    single = h3_md.coefficient_table(h3_md.MAX_COUNTER)
    assert eq_arrays(single, v1_md._coefficient_table(v1_md.MAX_COUNTER))
    assert not single.flags.writeable
    pooled = h3_md.coefficient_table(3 * h3_md.MAX_COUNTER)
    assert eq_arrays(pooled, v1_md._coefficient_table(3 * v1_md.MAX_COUNTER))


def test_metadata_equation_indexing_matches_v1_including_the_refusal():
    for n_streams in (1, 2, 3, 63):
        assert (h3_md.max_equation_index(n_streams)
                == v1_md.max_equation_index(n_streams))
    with pytest.raises(ValueError):
        h3_md.max_equation_index(64)
    with pytest.raises(ValueError):
        v1_md.max_equation_index(64)
    for n_streams in (1, 2, 3):
        for counter in (0, 1, 7, 262143):
            for stream_index in range(n_streams):
                assert (h3_md.equation_index(counter, stream_index, n_streams)
                        == v1_md.equation_index(counter, stream_index,
                                                n_streams))


def _observations(word: np.ndarray, indices: list[int],
                  max_index: int) -> list[tuple[int, int]]:
    bits = v1_md.tile_bits(word, np.array(indices, dtype=np.int64),
                           max_index=max_index)
    return [(int(index), int(bit)) for index, bit in zip(indices, bits)]


def _metadata_scenarios() -> list[tuple]:
    max_counter = v1_md.MAX_COUNTER
    word_ok = v1_md.encode_metadata(0, 1961)
    word_zero = np.zeros(v1_md.METADATA_BITS, dtype=np.uint8)
    word_reserved = v1_md.encode_metadata(0, 1234).copy()
    word_reserved[20] = 1
    word_v1 = v1_md.encode_metadata(1, 5000)
    word_meta = v1_md.encode_metadata(0, 600)
    max_pooled = v1_md.max_equation_index(3)
    inconsistent = _observations(word_ok, list(range(60)), max_counter)
    inconsistent[-1] = (inconsistent[-1][0], inconsistent[-1][1] ^ 1)
    pooled_healthy = [v1_md.equation_index(c, s, 3)
                      for c in range(20) for s in range(3)]
    pooled_dead_y = [v1_md.equation_index(c, s, 3)
                     for c in range(40) for s in (0, 1)]
    max_pair = v1_md.max_equation_index(2)
    pair_healthy = [v1_md.equation_index(c, s, 2)
                    for c in range(30) for s in range(2)]
    pair_dead_lo = [v1_md.equation_index(c, 0, 2) for c in range(60)]
    return [
        ("full60", _observations(word_ok, list(range(60)), max_counter),
         max_counter, True, False, 24),
        ("scatter", _observations(word_ok, [7 * i + 3 for i in range(100)],
                                  max_counter), max_counter, True, False, 24),
        ("sub48", _observations(word_ok, list(range(30)), max_counter),
         max_counter, False, False, 24),
        ("rank20", _observations(word_ok, list(range(20)), max_counter),
         max_counter, False, False, 20),
        ("inconsistent", inconsistent, max_counter, False, True, None),
        ("k0", _observations(word_zero, list(range(60)), max_counter),
         max_counter, False, False, 24),
        ("reserved", _observations(word_reserved, list(range(60)),
                                   max_counter), max_counter, False, False,
         24),
        ("version1", _observations(word_v1, list(range(60)), max_counter),
         max_counter, False, False, 24),
        ("pooled_healthy", _observations(word_meta, pooled_healthy,
                                         max_pooled), max_pooled, True, False,
         24),
        ("pooled_dead_y", _observations(word_meta, pooled_dead_y, max_pooled),
         max_pooled, True, False, 24),
        ("pooled2_healthy", _observations(word_meta, pair_healthy, max_pair),
         max_pair, True, False, 24),
        ("pooled2_dead_lo", _observations(word_meta, pair_dead_lo, max_pair),
         max_pair, True, False, 24),
        ("replicated",
         _observations(word_ok, list(range(60)), max_counter) * 3,
         max_counter, True, False, 24),
        ("empty", [], max_counter, False, False, 0),
    ]


@pytest.mark.parametrize(
    "label,observations,max_index,expect_ok,expect_inconsistent,expect_rank",
    _metadata_scenarios(), ids=lambda v: v if isinstance(v, str) else "")
def test_metadata_decode_agrees_with_v1_under_the_declared_version_gate(
        label, observations, max_index, expect_ok, expect_inconsistent,
        expect_rank):
    theirs = v1_md.decode_metadata(observations, max_index=max_index)
    mine = h3_md.decode_metadata(dict(observations), max_index)
    assert mine.version == theirs.version
    assert mine.k == theirs.k
    assert mine.rank == theirs.rank
    assert mine.n_unique == theirs.n_unique_counters
    assert mine.inconsistent == theirs.inconsistent
    assert mine.ok == (theirs.ok
                       and theirs.version in h3_md.SUPPORTED_METADATA_VERSIONS)
    assert mine.ok is expect_ok
    assert mine.inconsistent is expect_inconsistent
    if expect_rank is not None:
        assert mine.rank == expect_rank


@pytest.mark.parametrize("family_seed", (P100, P120))
def test_pilot_site_constructions_match_v1(family_seed):
    assert eq_arrays(h3_pilots.word_site_cells_yx(family_seed),
                     v1_pilots.word_site_cells_yx(family_seed))
    assert eq_arrays(h3_pilots.site_cell_indices(family_seed, 0),
                     v1_pilots.site_cell_indices(family_seed, 0))


def test_pilot_colour_site_constructions_match_v1():
    word_mine = h3_pilots.word_site_cells_yx(P120)
    word_theirs = v1_pilots.word_site_cells_yx(P120)
    assert eq_arrays(h3_pilots.filler_site_cells_yx(P120, 20, word_mine),
                     v1_pilots.filler_site_cells_yx(P120, 20, word_theirs))
    assert eq_arrays(h3_pilots.site_cell_indices(P120, 20),
                     v1_pilots.site_cell_indices(P120, 20))
    assert eq_arrays(h3_pilots.dust_site_cells_yx(P120, 20),
                     v1_pilots.dust_site_cells_yx(P120, 20))
    mine = h3_pilots.color_site_cells_yx(P120)
    theirs = v1_pilots.color_site_cells_yx(P120)
    assert eq_arrays(mine[0], theirs[0])
    assert eq_arrays(mine[1], theirs[1])
    payload = h3_pilots.color_payload_cell_indices(P120)
    assert eq_arrays(payload, v1_pilots.color_payload_cell_indices(P120))
    assert payload.size == 3976


# The pin above compares the two trees at 20 dust and nowhere else, so
# until 2026-09-16 NO pin in either tree could see the copies diverge at
# any other furniture density — and both trees now reach those densities
# in production, `words._site_cells` (receiver) and `_color_geometry`
# (writer) taking the count from the row's own `n_dust` instead of the
# hardcoded 20 the p120-only helpers above carry.  n_dust 200 is the
# p300 row; n_dust 1 is the smallest draw the rejection sampler is ever
# asked for, and the one where an off-by-one in the retry loop would
# show.  The site seed stays P120 deliberately: the two copies must be
# bit-equal AS FUNCTIONS, for every argument, not just on the printed
# lineage.
@pytest.mark.parametrize("n_dust", (1, 20, 200))
def test_pilot_dust_constructions_match_v1_at_any_furniture_density(n_dust):
    assert eq_arrays(h3_pilots.dust_site_cells_yx(P120, n_dust),
                     v1_pilots.dust_site_cells_yx(P120, n_dust))
    assert eq_arrays(h3_pilots.site_cell_indices(P120, n_dust),
                     v1_pilots.site_cell_indices(P120, n_dust))
    assert h3_pilots.dust_site_cells_yx(P120, n_dust).shape == (n_dust, 2)
    # and the STATES those sites carry, which the fossil rows below
    # compare at 20 alone: the dust law repeats the base cycle
    # n_dust // len(cycle) times with r = n_dust % len(cycle)
    # address-keyed extras, so 1 and 200 exercise a full-cycle count and
    # an extras remainder the printed density never reaches.
    ref = f"c2-cmy8-r0550-p{100 + n_dust}@10x10"
    codec = v1_resolve.resolve_format_ref(ref).coding.codec
    assert codec.n_dust == n_dust
    counters = np.array([0, 1, 7, 99], dtype=np.int64)
    assert eq_arrays(
        h3_pilots.dust_state_values(P120, counters,
                                    h3_identity.resolve_format_ref(ref)),
        v1_pilots.dust_state_values(P120, counters, codec))


SEED_ROWS = (("c3-r0550@2240x1536", False),
             ("c2-r0700@3392x2368", False),
             ("c2-cmy7-p120-v0@3328x2304", True),
             ("c2-cmy8-p120-v0@3328x2304", True),
             ("c2-cmy8-r0700-p120-x1@3392x2368", True))


@pytest.mark.parametrize("spec_id,is_color", SEED_ROWS)
def test_pilot_word_values_and_decode_match_v1_including_refusals(spec_id,
                                                                  is_color):
    rng = np.random.default_rng(FORMAT_SEED)
    fossil = v1_fossils.FOSSILS[spec_id]
    seed = fossil.seed
    spec = v1_resolve.resolve_format_ref("L:" + spec_id)
    n_tiles = spec.layout.tiles_yx[0] * spec.layout.tiles_yx[1]
    counters = np.concatenate([
        np.array([0, 1, n_tiles - 1], dtype=np.int64),
        rng.integers(0, n_tiles, size=corpus_size(4, 13), dtype=np.int64)])
    for plane in (0, v1_ks.PLANE_K):
        assert eq_arrays(h3_pilots.value_scramble_bits(seed, plane),
                         v1_pilots.value_scramble_bits(seed, plane))
    values = v1_pilots.word_values(seed, counters)
    assert eq_arrays(h3_pilots.word_values(seed, counters), values)
    row = h3_identity.resolve_format_ref("L:" + spec_id)
    if is_color:
        codec = spec.coding.codec
        assert eq_arrays(h3_pilots.color_word_states(seed, counters, row),
                         v1_pilots.color_word_states(seed, counters, codec))
        assert eq_arrays(
            h3_pilots.dust_state_values(seed, counters, row),
            v1_pilots.dust_state_values(seed, counters, codec))
    for i, counter in enumerate(counters):
        noisy = values[i].copy()
        n_errors = int(rng.integers(0, 14))
        noisy[rng.choice(100, size=n_errors, replace=False)] ^= 1
        assert (h3_pilots.decode_word(noisy, seed)
                == v1_pilots.decode_word(noisy, seed))
        if n_errors <= 13:
            assert h3_pilots.decode_word(noisy, seed) == int(counter)
        erasures = np.unique(rng.choice(100, size=8, replace=False))
        erased = values[i].copy()
        erased[erasures] ^= rng.integers(0, 2, size=erasures.size).astype(
            np.uint8)
        assert (h3_pilots.decode_word(erased, seed, erasure_idx=erasures)
                == v1_pilots.decode_word(erased, seed, erasure_idx=erasures))
    message = np.zeros(23, dtype=np.uint8)
    message[0] = 1
    message[20] = 1
    forged = v1_bch.encode(message) ^ v1_pilots.value_scramble_bits(seed)
    assert h3_pilots.decode_word(forged, seed) is None
    assert v1_pilots.decode_word(forged, seed) is None
    if is_color:
        for i, counter in enumerate(counters):
            states = (values[i] * np.uint8(3)).astype(np.uint8)
            assert (h3_pilots.decode_color_word(states, seed, row)
                    == v1_pilots.decode_color_word(states, seed, codec)
                    == int(counter))
        bad_states = (values[0] * np.uint8(3)).astype(np.uint8)
        bad_states[7] = 1
        assert h3_pilots.decode_color_word(bad_states, seed, row) is None


# The cmy furniture (CMY-RECEIVER-PLAN A1, G11): the receiver's copies
# against the generator's, and both against the W0 spec vectors, which
# are READ from tests/holo/_cmy_vectors.py (the generator lane's helper
# since W2b, 2026-10-12; test_cmy_vectors.py imports them from there),
# never retyped here -- a mismatch is a defect in a copy or a format
# fork, never a re-pin.
def _cmy_spec_vectors() -> ModuleType:
    path = (_h3_support.WORKTREE_ROOT / "tests" / "holo"
            / "_cmy_vectors.py")
    spec = importlib.util.spec_from_file_location("_h3_cmy_vectors", path)
    assert spec is not None and spec.loader is not None, path
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CMY_VECTORS = _cmy_spec_vectors()


def _letters(text: str) -> str:
    return "".join(text.split())


@pytest.mark.parametrize("display,counter", sorted(CMY_VECTORS.TILES))
def test_cmy_furniture_matches_v1_and_the_spec_vectors(display, counter):
    tile = CMY_VECTORS.TILES[(display, counter)]
    letter = {state: name for name, state in CMY_VECTORS.STATE_ID.items()}
    row = h3_identity.resolve_format_ref(display)
    codec = v1_resolve.resolve_format_ref(display).coding.codec
    mask = h3_ks.color_word_zero_mask(row.seed, counter, row.n_dust)
    assert eq_arrays(mask, v1_ks.color_word_zero_mask(row.seed, counter,
                                                      codec.n_dust))
    assert "".join("1" if bit else "0" for bit in mask) == \
        _letters(tile["zero_mask"])
    words = h3_pilots.color_word_states(row.seed, [counter], row)
    assert eq_arrays(words, v1_pilots.color_word_states(row.seed, [counter],
                                                        codec))
    assert hashlib.sha256(words[0].tobytes()).hexdigest() == \
        tile["words_sha256"]
    dust = h3_pilots.dust_state_values(row.seed, [counter], row)
    assert eq_arrays(dust, v1_pilots.dust_state_values(row.seed, [counter],
                                                       codec))
    assert "".join(letter[state] for state in dust[0]) == \
        _letters(tile["dust"])
    assert h3_pilots.decode_color_word(words[0], row.seed, row) == counter
    magenta = words[0].copy()
    magenta[0] = CMY_VECTORS.STATE_ID["M"]
    assert h3_pilots.decode_color_word(magenta, row.seed, row) is None
    assert v1_pilots.decode_color_word(magenta, row.seed, codec) is None
    assert h3_pilots._BALANCE_ORDER == tuple(
        int(state) for state in v1_pilots._BALANCE_ORDER)


FOUNTAIN_SEED = b"holo3-verify/assignment"
FOUNTAIN_K = 40000
FOUNTAIN_S = 64
FOUNTAIN_T = 737

FOUNTAIN_VARIANTS = (
    ("K", {}),
    ("main-aux0", {"stream_id": "main", "fountain_aux": 0}),
    ("C", {"stream_id": "C", "fountain_aux": 1}),
    ("M", {"stream_id": "M", "fountain_aux": 2}),
    ("Y", {"stream_id": "Y", "fountain_aux": 3}),
    ("pooled-n3", {"n_streams": 3}),
)


@pytest.mark.parametrize("label,kwargs", FOUNTAIN_VARIANTS,
                         ids=[row[0] for row in FOUNTAIN_VARIANTS])
def test_volume_code_assignment_matches_v1_fountain(label, kwargs):
    mine = h3_fountain.VolumeCode(FOUNTAIN_K, FOUNTAIN_S, FOUNTAIN_SEED,
                                  FOUNTAIN_T, **kwargs)
    theirs = v1_fountain.VolumeCode(FOUNTAIN_K, FOUNTAIN_S, FOUNTAIN_SEED,
                                    FOUNTAIN_T, **kwargs)
    assert mine.k_per_block == theirs.k_per_block
    assert mine.block_offsets == theirs.block_offsets
    for page in range(4):
        for stream in range(mine.n_streams):
            assert eq_arrays(mine.quotas(page, stream),
                             theirs.quotas(page, stream))
        blocks_mine, rows_mine = mine.page_assignment(page)
        blocks_theirs, rows_theirs = theirs.page_assignment(page)
        assert eq_arrays(blocks_mine, blocks_theirs)
        assert eq_arrays(rows_mine, rows_theirs)
    for esi in range(0, 4 * mine.symbols_per_page, 7):
        assert mine.block_row_of(esi) == theirs.block_row_of(esi)


@pytest.mark.parametrize("label,kwargs", (
    ("K", {}),
    ("main-aux0", {"stream_id": "main", "fountain_aux": 0}),
    ("C", {"stream_id": "C", "fountain_aux": 1}),
    ("pooled-n3", {"n_streams": 3}),
), ids=("K", "main-aux0", "C", "pooled-n3"))
def test_packed_generator_rows_match_v1_generator_row(label, kwargs):
    k_small = 100
    mine = h3_fountain.VolumeCode(k_small, FOUNTAIN_S, FOUNTAIN_SEED,
                                  FOUNTAIN_T, **kwargs)
    theirs = v1_fountain.VolumeCode(k_small, FOUNTAIN_S, FOUNTAIN_SEED,
                                    FOUNTAIN_T, **kwargs)
    esis = list(range(0, 60)) + list(range(150, 190))
    items = sorted((mine.block_row_of(esi)[1], esi, 0, FOUNTAIN_S)
                   for esi in esis)
    decoder = h3_fountain.Decoder(mine)
    got = h3_fountain._unpack_bits_2d(
        decoder._packed_generator_rows(0, items), k_small)
    want = np.stack([theirs.generator_row(esi) for _row, esi, *_ in items])
    assert np.array_equal(got, want)
    assert sum(row >= k_small for row, *_ in items) >= 10


@dataclass(frozen=True)
class _Cert:
    page: int
    ty: int
    tx: int
    stream_id: str
    user_bits: np.ndarray
    source: str


@dataclass(frozen=True)
class _Stream:
    stream_id: str
    symbol_bits: int
    fountain_aux: int | None


@dataclass(frozen=True)
class _Row:
    seed: bytes
    tiles_yx: tuple[int, int]
    streams: tuple[_Stream, ...]
    pooled_fountain: bool


CLOSE_TILES_YX = (8, 8)
CLOSE_TT = 64
CLOSE_SB = 40


def _mk_cert(counter: int, stream_id: str, metadata_bit: int,
             symbol: np.ndarray) -> _Cert:
    page, local = divmod(int(counter), CLOSE_TT)
    ty, tx = divmod(local, CLOSE_TILES_YX[1])
    user_bits = np.concatenate(([metadata_bit], symbol)).astype(np.uint8)
    return _Cert(page, ty, tx, stream_id, user_bits, "test")


def _k_volume() -> tuple:
    rng = np.random.default_rng(7)
    payload = rng.integers(0, 256, 300, dtype=np.uint8).tobytes()
    seed = b"verify/K"
    envelope = v1_envelope.wrap(payload)
    k_total = v1_envelope.source_symbol_count(len(payload), CLOSE_SB)
    source = v1_fountain.pack_source(envelope, k_total, CLOSE_SB)
    code = v1_fountain.VolumeCode(k_total, CLOSE_SB, seed, CLOSE_TT)
    esis = np.arange(2 * CLOSE_TT, dtype=np.int64)
    symbols = code.encode_symbols(source, esis)
    bits = v1_md.tile_bits(v1_md.encode_metadata(0, k_total), esis)
    certs = [_mk_cert(int(c), "main", bits[i], symbols[i])
             for i, c in enumerate(esis)]
    row = _Row(seed, CLOSE_TILES_YX, (_Stream("main", CLOSE_SB, None),), False)
    return payload, seed, envelope, k_total, source, code, bits, certs, row


def test_close_of_a_v1_emitted_k_volume_verifies_byte_exact():
    payload, _seed, _env, k_total, _src, _code, _bits, certs, row = _k_volume()
    result = h3_close.close_volume(certs, row)
    assert result.status == "verified"
    assert result.payload == payload
    assert result.k_total == k_total
    assert h3_close.close_count_ready(certs, row)
    assert all(block.solved and block.stream_id is None
               for block in result.blocks)


def test_close_of_a_v1_emitted_colour_single_stream_volume_verifies():
    rng = np.random.default_rng(11)
    payload = rng.integers(0, 256, 280, dtype=np.uint8).tobytes()
    seed = b"verify/cmy7"
    envelope = v1_envelope.wrap(payload)
    k_total = v1_envelope.source_symbol_count(len(payload), CLOSE_SB)
    source = v1_fountain.pack_source(envelope, k_total, CLOSE_SB)
    code = v1_fountain.VolumeCode(k_total, CLOSE_SB, seed, CLOSE_TT,
                                  stream_id="main", fountain_aux=0)
    esis = np.arange(2 * CLOSE_TT, dtype=np.int64)
    symbols = code.encode_symbols(source, esis)
    bits = v1_md.tile_bits(v1_md.encode_metadata(0, k_total), esis)
    certs = [_mk_cert(int(c), "main", bits[i], symbols[i])
             for i, c in enumerate(esis)]
    row = _Row(seed, CLOSE_TILES_YX, (_Stream("main", CLOSE_SB, 0),), False)
    result = h3_close.close_volume(certs, row)
    assert result.status == "verified"
    assert result.payload == payload
    assert all(block.stream_id == "main" for block in result.blocks)


def test_close_of_a_v1_emitted_cmy8_v0_three_stream_volume_verifies():
    rng = np.random.default_rng(13)
    payload = rng.integers(0, 256, 310, dtype=np.uint8).tobytes()
    seed = b"verify/cmy8-v0"
    stream_set = v1_streamset.StreamSet((("C", CLOSE_SB), ("M", CLOSE_SB),
                                         ("Y", CLOSE_SB)))
    packed = v1_streamset.pack_payload(payload, stream_set)
    counters = np.arange(CLOSE_TT, dtype=np.int64)
    bits = v1_md.tile_bits(v1_md.encode_metadata(0, packed.k_total), counters)
    aux_of = {"C": 1, "M": 2, "Y": 3}
    certs = []
    for stream in packed.streams:
        code = v1_fountain.VolumeCode(packed.k_total, CLOSE_SB, seed, CLOSE_TT,
                                      stream_id=stream.stream_id,
                                      fountain_aux=aux_of[stream.stream_id])
        symbols = code.encode_symbols(stream.rows, counters)
        certs += [_mk_cert(int(c), stream.stream_id, bits[i], symbols[i])
                  for i, c in enumerate(counters)]
    row = _Row(seed, CLOSE_TILES_YX,
               (_Stream("C", CLOSE_SB, 1), _Stream("M", CLOSE_SB, 2),
                _Stream("Y", CLOSE_SB, 3)), False)
    result = h3_close.close_volume(certs, row)
    assert result.status == "verified"
    assert result.payload == payload
    assert result.k_total == packed.k_total
    assert sorted({block.stream_id for block in result.blocks}) == ["C", "M",
                                                                    "Y"]


def _pooled_volume() -> tuple:
    rng = np.random.default_rng(17)
    payload = rng.integers(0, 256, 320, dtype=np.uint8).tobytes()
    seed = b"verify/cmy8-pooled"
    stream_set = v1_streamset.StreamSet((("C", CLOSE_SB), ("M", CLOSE_SB),
                                         ("Y", CLOSE_SB)))
    k_meta, rows = v1_streamset.pooled_pack_payload(payload, stream_set)
    k_total = 3 * k_meta
    code = v1_fountain.VolumeCode(k_total, CLOSE_SB, seed, CLOSE_TT,
                                  n_streams=3)
    esis = np.arange(CLOSE_TT * 3, dtype=np.int64)
    symbols = code.encode_symbols(rows, esis)
    bits = v1_md.tile_bits(v1_md.encode_metadata(0, k_meta), esis,
                           max_index=v1_md.max_equation_index(3))
    stream_of = {0: "C", 1: "M", 2: "Y"}
    certs = []
    for i, esi in enumerate(esis):
        counter, index = divmod(int(esi), 3)
        certs.append(_mk_cert(counter, stream_of[index], bits[i], symbols[i]))
    row = _Row(seed, CLOSE_TILES_YX,
               (_Stream("C", CLOSE_SB, 1), _Stream("M", CLOSE_SB, 2),
                _Stream("Y", CLOSE_SB, 3)), True)
    return payload, k_total, certs, row


def test_close_of_a_v1_emitted_pooled_volume_verifies_healthy_and_dead_plane():
    payload, k_total, certs, row = _pooled_volume()
    result = h3_close.close_volume(certs, row)
    assert result.status == "verified"
    assert result.payload == payload
    assert result.k_total == k_total
    assert all(block.stream_id is None for block in result.blocks)
    dead_y = [cert for cert in certs if cert.stream_id != "Y"]
    dead_result = h3_close.close_volume(dead_y, row)
    assert dead_result.status == "verified"
    assert dead_result.payload == payload
    assert h3_close.close_count_ready(dead_y, row)


def test_close_refusals_on_v1_emitted_volumes_report_the_named_outcomes():
    payload, seed, envelope, k_total, source, code, bits, certs, row = \
        _k_volume()

    truncated = certs[:50]
    result = h3_close.close_volume(truncated, row)
    assert result.status == "open"
    assert result.blocks and not result.blocks[0].solved
    assert result.blocks[0].have == 50
    assert result.blocks[0].needed == k_total
    assert not h3_close.close_count_ready(truncated, row)

    starved = certs[:30]
    result = h3_close.close_volume(starved, row)
    assert result.status == "open"
    assert result.reason == "metadata incomplete"
    assert not h3_close.close_count_ready(starved, row)

    corrupted = list(certs[:k_total])
    user_bits = corrupted[5].user_bits.copy()
    user_bits[3] ^= 1
    corrupted[5] = _Cert(corrupted[5].page, corrupted[5].ty, corrupted[5].tx,
                         corrupted[5].stream_id, user_bits, "test")
    result = h3_close.close_volume(corrupted, row)
    assert result.status == "integrity_failure"
    assert "envelope verification failed" in (result.reason or "")

    conflicting = certs[0].user_bits.copy()
    conflicting[7] ^= 1
    duplicate = _Cert(certs[0].page, certs[0].ty, certs[0].tx, "main",
                      conflicting, "test")
    result = h3_close.close_volume(list(certs) + [duplicate], row)
    assert result.status == "integrity_failure"
    assert "certified-symbol integrity failure" in (result.reason or "")

    result = h3_close.close_volume(list(certs) + [certs[0]], row)
    assert result.status == "verified"
    assert result.payload == payload
    assert result.symbols_used == len(certs)

    k_noncanonical = k_total + 1
    source_nc = v1_fountain.pack_source(envelope, k_noncanonical, CLOSE_SB)
    code_nc = v1_fountain.VolumeCode(k_noncanonical, CLOSE_SB, seed, CLOSE_TT)
    esis_nc = np.arange(k_noncanonical, dtype=np.int64)
    symbols_nc = code_nc.encode_symbols(source_nc, esis_nc)
    bits_nc = v1_md.tile_bits(v1_md.encode_metadata(0, k_noncanonical),
                              esis_nc)
    certs_nc = [_mk_cert(int(c), "main", bits_nc[i], symbols_nc[i])
                for i, c in enumerate(esis_nc)]
    assert h3_close.close_volume(certs_nc, row).status == "integrity_failure"

    padded = source.copy()
    used_bits = (v1_envelope.OVERHEAD_BYTES + len(payload)) * 8
    row_index, local_bit = divmod(used_bits, CLOSE_SB)
    byte_index, bit_index = divmod(local_bit, 8)
    padded[row_index, byte_index] |= np.uint8(0x80 >> bit_index)
    symbols_pad = code.encode_symbols(padded,
                                      np.arange(k_total, dtype=np.int64))
    certs_pad = [_mk_cert(c, "main", bits[c], symbols_pad[i])
                 for i, c in enumerate(range(k_total))]
    assert h3_close.close_volume(certs_pad, row).status == "integrity_failure"

    symbols_clean = code.encode_symbols(source,
                                        np.arange(k_total, dtype=np.int64))
    certs_clean = [_mk_cert(c, "main", bits[c], symbols_clean[i])
                   for i, c in enumerate(range(k_total))]
    control = h3_close.close_volume(certs_clean, row)
    assert control.status == "verified"
    assert control.payload == payload


def test_close_of_a_v1_emitted_version_one_volume_reports_unsupported():
    payload, _seed, envelope, k_total, source, code, _bits, _certs, row = \
        _k_volume()
    esis = np.arange(2 * CLOSE_TT, dtype=np.int64)
    symbols = code.encode_symbols(source, esis)
    v1_bits = v1_md.tile_bits(v1_md.encode_metadata(1, k_total), esis)
    certs = [_mk_cert(int(c), "main", v1_bits[i], symbols[i])
             for i, c in enumerate(esis)]
    result = h3_close.close_volume(certs, row)
    assert result.status == "unsupported"
    assert result.reason == "unsupported metadata version 1"
    assert result.k_total is None
    assert result.payload is None
    theirs = v1_md.decode_metadata(
        [(int(index), int(bit)) for index, bit in zip(esis, v1_bits)])
    assert theirs.ok and theirs.version == 1
    assert payload and envelope


def test_envelope_source_symbol_count_and_unwrap_match_v1():
    for payload_len in (0, 1, 35, 36, 300, 4096):
        for symbol_bits in (40, 2087, 2747):
            assert (h3_close.source_symbol_count(payload_len, symbol_bits)
                    == v1_envelope.source_symbol_count(payload_len,
                                                       symbol_bits))
    for payload_len in (0, 1, 300):
        payload = bytes(range(256))[:payload_len] if payload_len <= 256 \
            else bytes(payload_len)
        wrapped = v1_envelope.wrap(payload)
        assert h3_close.try_unwrap(wrapped) == payload
        assert h3_close.try_unwrap(wrapped + b"\x00" * 64) == payload
