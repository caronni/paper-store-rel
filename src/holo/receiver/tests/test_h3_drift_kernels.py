"""Cross-tree drift, the coding kernels.

The receiver's BCH, LDPC, tile codec, frame codec and cmy demaps against
src/holo's (`holo.core`), bit for bit on seeded corpora, the failure paths
included, and the receiver's batch BCH against the frozen records of holo2's
independently written one.  Slow lane only; one of the three drift modules
(`_h3_drift_support` names the cut of 2026-11-24).  The frozen artefacts
both trees pin at every commit (the generator polynomial, the edge digests,
the shape constants and the rung set) are held in the fast lane by
test_h3_lib_bch and test_h3_lib_ldpc, and by the constant sweep of
test_h3_drift_declared, not here.
"""


from __future__ import annotations

import hashlib

import numpy as np
import pytest

from holo.receiver.format import tile_codec as h3_tc
from holo.receiver.lib import bch as h3_bch
from holo.receiver.lib import ldpc as h3_ldpc
from holo.receiver.tests import _h3_support
from holo.receiver.tests._h3_drift_support import (FORMAT_SEED, RATE_IDS,
                                                   SLOW_LANE_ONLY,
                                                   corpus_size, eq_arrays)


# The v1 receiver was retired 2026-09-05 (`src/holo/receive` deleted at
# 284ae3e), and with it this module's pava, owners and geometry legs: they
# compared holo3 against `holo.receive.{detect,_payload_context,
# _payload_sampling,color_calibration,payload_model}`, all of which are gone.
# Those seven test functions ran green one last time on the pre-deletion tree
# and are recorded there — PRESERVATION.md §2, "holo.receive legs".  Its three
# kernel targets survive (`holo.core.bch` and the LDPC pair): `holo.core` is
# format law and stays; the codec targets came with the tile and frame
# codecs from test_h3_drift_format on 2026-11-24.  The
# geometry test was deleted outright rather than trimmed to its self-contained
# legs, because every one of them is already asserted in holo3's own unit
# lanes: the 131/17 lattice, its parity bit and the head/reveal masks in
# test_h3_lib_geometry.py, `rotated_points` there too (corner map and
# round-trip), and `head_sub_split` as the second bit of the site hash in
# test_h3_plugins_color.py.


v1_bch = pytest.importorskip("holo.core.bch")
v1_channel = pytest.importorskip("holo.core.channel")
v1_color_tile = pytest.importorskip("holo.core.color_tile")
v1_ks = pytest.importorskip("holo.core.keystream")
v1_ldpc_construct = pytest.importorskip("holo.core.ldpc.construct")
v1_ldpc_decode = pytest.importorskip("holo.core.ldpc.decode")
v1_frame = pytest.importorskip("holo.core.ldpc.frame")
v1_ldpc_tile = pytest.importorskip("holo.core.ldpc.tile")
v1_pilots = pytest.importorskip("holo.format.pilots")

pytestmark = SLOW_LANE_ONLY


# frozen 2026-09-04 from holo2.format.bch_batch at 4e6ec3e (the tree
# Phase 3 deleted 2026-09-05 at a805888), via measure/h3_freeze_holo2_pins.py,
# which went with the deletion.  holo2's batch
# BCH decoder is a SECOND, independently written implementation of the
# address code; these are its outputs over the seeded corpora below,
# keyed by corpus size so the pin also holds under the oracle sweeps.
# The oracle moved into this file — the law did not.
# (digest of the decoded rows, n_rows, n_decoded)
HOLO2_DECODE_MANY = {
    (400, 1600): ("e7619e4650950c5324bde0a4a192973e"
                  "828576e07e457086616a000acd1fce43", 2_000, 1_408),
    (60_000, 140_000): ("ce85ff0e0bce19c6dab46bc60fc4c5c5"
                        "b652dae4a5587be472b67fcbbdd6019a",
                        200_000, 122_479),
}
# (Berlekamp-Massey digest, Chien-mask digest, n_dirty, n_kept)
HOLO2_BATCH_INTERNALS = {
    2048: ("01165d144287deb0595f8f98c1ebaa7d"
           "36a3c732f573df9839f856fad9a162bd",
           "38205fe7245b53247e912f1a2b4199fd"
           "f1627317b5dd1b22998d0d8968d49ac3", 2_048, 2_025),
    8192: ("21f8cf38407cb73e36bde57e50802096"
           "b866f24fbd20d76543adcd11227d7781",
           "717dbddaaf381c06972b770cef39b32c"
           "404e155b67efddeab5388e5fb246e06e", 8_192, 8_126),
}


BCH_SEED = 20260828
LDPC_SEED = 20260828

# (n_random, n_near) and n_words for the two batch corpora, fast lane
# first: the frozen holo2 records below are keyed by them, so the pin
# holds under HOLO3_RUN_ORACLE_SWEEPS too
BCH_CORPUS_SIZES = ((400, 1600), (60_000, 140_000))
BCH_INTERNALS_SIZES = (2048, 8192)


def bch_decode_corpus(n_random: int, n_near: int) -> np.ndarray:
    rng = np.random.default_rng(BCH_SEED + 4)
    batch = np.empty((n_random + n_near, h3_bch.N_WORD), dtype=np.uint8)
    batch[:n_random] = rng.integers(0, 2, size=(n_random, h3_bch.N_WORD))
    messages = rng.integers(0, 2, size=(n_near, h3_bch.K_MSG)).astype(np.uint8)
    errors = rng.integers(0, 16, size=n_near)
    for k in range(n_near):
        word = v1_bch.encode(messages[k])
        positions = rng.choice(h3_bch.N_WORD, size=int(errors[k]),
                               replace=False)
        word[positions] ^= 1
        batch[n_random + k] = word
    batch[n_random] = 0
    return batch[rng.permutation(batch.shape[0])]


def bch_dirty_syndromes(n_words: int) -> np.ndarray:
    rng = np.random.default_rng(BCH_SEED + 5)
    words = rng.integers(0, 2, size=(n_words, h3_bch.N_WORD)).astype(np.uint8)
    synd_rows = h3_bch._syndromes_many_words(words)
    return synd_rows[synd_rows.any(axis=1)]


def bch_kept_mask(terms: np.ndarray, length: np.ndarray) -> np.ndarray:
    return (length <= h3_bch.T) & (terms - 1 == length)


def array_digest(*arrays: np.ndarray) -> str:
    digest = hashlib.sha256()
    for array in arrays:
        digest.update(str(array.dtype).encode())
        digest.update(str(array.shape).encode())
        digest.update(np.ascontiguousarray(array).tobytes())
    return digest.hexdigest()


def decode_rows_digest(rows: list) -> str:
    digest = hashlib.sha256()
    for row in rows:
        if row is None:
            digest.update(b"-")
            continue
        word, n_errors = row
        digest.update(b"+")
        digest.update(np.ascontiguousarray(word).tobytes())
        digest.update(int(n_errors).to_bytes(2, "big"))
    return digest.hexdigest()


def same_decode(a: object, b: object) -> bool:
    if a is None or b is None:
        return a is None and b is None
    word_a, n_a = a
    word_b, n_b = b
    return (int(n_a) == int(n_b) and word_a.dtype == np.uint8
            and np.array_equal(word_a, word_b))


def test_bch_generator_polynomial_and_gf_tables_match_v1():
    poly = h3_bch.generator_poly()
    assert poly.dtype == np.uint8
    assert eq_arrays(poly, v1_bch.generator_poly())
    v1_exp, v1_log = v1_bch.gf_tables()
    assert eq_arrays(h3_bch._EXP, v1_exp)
    assert eq_arrays(h3_bch._LOG, v1_log)


def test_bch_encode_matches_v1_on_seeded_messages():
    rng = np.random.default_rng(BCH_SEED)
    for _ in range(corpus_size(60, 500)):
        message = rng.integers(0, 2, size=h3_bch.K_MSG).astype(np.uint8)
        mine = h3_bch.encode(message)
        theirs = v1_bch.encode(message)
        assert mine.dtype == np.uint8
        assert eq_arrays(mine, theirs)


def test_bch_counter_round_trip_matches_v1_over_the_pad_layout():
    rng = np.random.default_rng(BCH_SEED + 1)
    counters = [0, 1, 2**18 - 1, *(int(v) for v in
                                   rng.integers(0, 1 << 18, size=corpus_size(24, 400)))]
    for counter in counters:
        message = np.zeros(h3_bch.K_MSG, dtype=np.uint8)
        bits = [(counter >> (17 - i)) & 1 for i in range(18)]
        message[:18] = np.array(bits, dtype=np.uint8)
        word = h3_bch.encode(message)
        assert eq_arrays(word, v1_bch.encode(message))
        mine = h3_bch.decode(word)
        theirs = v1_bch.decode(word)
        assert same_decode(mine, theirs)
        assert eq_arrays(h3_bch.message_from_word(mine[0]), message)
        assert eq_arrays(v1_bch.message_from_word(theirs[0]), message)
        assert message[18:].sum() == 0


def test_bch_syndromes_match_v1_scalar_and_batch():
    rng = np.random.default_rng(BCH_SEED + 2)
    words = rng.integers(0, 2, size=(corpus_size(200, 2000), h3_bch.N_WORD)).astype(
        np.uint8)
    for row in range(min(40, words.shape[0])):
        assert eq_arrays(h3_bch.syndromes(words[row]),
                         v1_bch.syndromes(words[row]))
    assert eq_arrays(h3_bch.syndromes_many(words),
                     v1_bch.syndromes_many(words))
    zero = np.zeros(h3_bch.N_WORD, dtype=np.uint8)
    assert eq_arrays(h3_bch.syndromes(zero), np.zeros(26, dtype=np.uint8))


@pytest.mark.parametrize("n_errors", list(range(0, h3_bch.T + 3)))
def test_bch_decode_ladder_agrees_with_v1_at_every_error_count(n_errors):
    rng = np.random.default_rng(BCH_SEED + 100 + n_errors)
    n_trials = corpus_size(12, 120)
    refusals = 0
    for _ in range(n_trials):
        message = rng.integers(0, 2, size=h3_bch.K_MSG).astype(np.uint8)
        word = v1_bch.encode(message)
        corrupted = word.copy()
        positions = rng.choice(h3_bch.N_WORD, size=n_errors, replace=False)
        corrupted[positions] ^= 1
        mine = h3_bch.decode(corrupted)
        theirs = v1_bch.decode(corrupted)
        assert same_decode(mine, theirs), (n_errors, mine, theirs)
        if mine is None:
            refusals += 1
            continue
        if n_errors <= h3_bch.T:
            assert eq_arrays(mine[0], word)
            assert mine[1] == n_errors
    if n_errors <= h3_bch.T:
        assert refusals == 0
    else:
        assert refusals > 0, (
            f"e={n_errors} is beyond t=13 yet nothing refused — the "
            f"degraded ladder must bracket the cliff")


def test_bch_decode_erasures_matches_v1_including_the_budget_refusals():
    rng = np.random.default_rng(BCH_SEED + 3)
    accepted = 0
    refused = 0
    for _ in range(corpus_size(200, 3000)):
        message = rng.integers(0, 2, size=h3_bch.K_MSG).astype(np.uint8)
        word = v1_bch.encode(message)
        n_erasures = int(rng.integers(0, 31))
        n_errors = int(rng.integers(0, 16))
        erasures = rng.choice(h3_bch.N_WORD, size=n_erasures, replace=False)
        clean = np.setdiff1d(np.arange(h3_bch.N_WORD), erasures)
        positions = rng.choice(clean, size=min(n_errors, clean.size),
                               replace=False)
        corrupted = word.copy()
        corrupted[positions] ^= 1
        corrupted[erasures] = rng.integers(0, 2, size=n_erasures).astype(
            np.uint8)
        mine = h3_bch.decode_erasures(corrupted, erasures)
        theirs = v1_bch.decode_erasures(corrupted, erasures)
        assert same_decode(mine, theirs)
        if mine is None:
            refused += 1
            continue
        accepted += 1
        if 2 * len(positions) + n_erasures <= 26:
            assert eq_arrays(mine[0], word)
    assert accepted > 0 and refused > 0


def test_bch_erasure_budget_boundary_agrees_on_both_sides():
    zero = np.zeros(h3_bch.N_WORD, dtype=np.uint8)
    era27 = np.arange(27, dtype=np.int64)
    assert h3_bch.decode_erasures(zero, era27) is None
    assert v1_bch.decode_erasures(zero, era27) is None
    word = v1_bch.encode(np.ones(h3_bch.K_MSG, dtype=np.uint8))
    trial = word.copy()
    trial[:26] ^= 1
    era26 = np.arange(26, dtype=np.int64)
    mine = h3_bch.decode_erasures(trial, era26)
    theirs = v1_bch.decode_erasures(trial, era26)
    assert same_decode(mine, theirs)
    assert mine is not None and mine[1] == 0
    assert eq_arrays(mine[0], word)


def test_bch_decode_many_is_bit_identical_to_v1_scalar_and_the_batch_record():
    sizes = BCH_CORPUS_SIZES[1 if _h3_support.oracle_sweeps() else 0]
    digest, n_rows, n_decoded_expected = HOLO2_DECODE_MANY[sizes]
    batch = bch_decode_corpus(*sizes)

    mine = h3_bch.decode_many(batch)
    v1_rows = v1_bch.decode_many(batch)
    assert len(mine) == len(v1_rows) == n_rows
    n_decoded = 0
    for i in range(len(mine)):
        assert same_decode(mine[i], v1_rows[i]), i
        n_decoded += mine[i] is not None
    assert n_decoded == n_decoded_expected
    assert 0 < n_decoded < len(mine)
    _h3_support.assert_golden("holo2 batch decode_many",
                              decode_rows_digest(mine), digest)
    assert h3_bch.decode_many(
        np.zeros((0, h3_bch.N_WORD), dtype=np.uint8)) == []


def test_bch_batch_internals_match_the_frozen_holo2_batch_record():
    n_words = BCH_INTERNALS_SIZES[1 if _h3_support.oracle_sweeps() else 0]
    bm_digest, chien_digest, n_dirty, n_kept = HOLO2_BATCH_INTERNALS[n_words]
    synd_rows = bch_dirty_syndromes(n_words)
    assert synd_rows.shape[0] == n_dirty
    sigma, terms, length = h3_bch.berlekamp_massey_many(synd_rows)
    _h3_support.assert_golden("holo2 berlekamp_massey_many",
                              array_digest(sigma, terms, length), bm_digest)
    kept = bch_kept_mask(terms, length)
    assert int(kept.sum()) == n_kept
    mask = h3_bch.chien_root_mask(sigma[kept, :h3_bch._SIGMA_WIDTH])
    _h3_support.assert_golden("holo2 chien_root_mask",
                              array_digest(mask), chien_digest)


@pytest.mark.parametrize("rate_id", RATE_IDS)
def test_ldpc_edges_and_derived_arrays_match_v1(rate_id):
    mine = h3_ldpc.CODES[rate_id]
    theirs = v1_ldpc_construct.load_code(rate_id)
    assert mine.k_bits == theirs.spec.k_bits
    assert mine.n_bits == theirs.spec.n_bits
    for name in ("edge_chk", "edge_var", "chk_starts", "var_order",
                 "var_starts", "enc_info_col", "enc_rows", "enc_row_starts"):
        assert eq_arrays(getattr(mine, name), getattr(theirs, name)), name
    assert not mine.edge_chk.flags.writeable


@pytest.mark.parametrize("rate_id", RATE_IDS)
def test_ldpc_encode_matches_v1(rate_id):
    rng = np.random.default_rng(LDPC_SEED + RATE_IDS.index(rate_id))
    code = h3_ldpc.CODES[rate_id]
    for _ in range(corpus_size(6, 60)):
        info = rng.integers(0, 2, code.k_bits, dtype=np.uint8)
        assert eq_arrays(h3_ldpc.encode(info, code),
                         v1_ldpc_decode.encode(info, rate_id))


def _ldpc_cases(rate_id: str, rng: np.random.Generator) -> list:
    code = h3_ldpc.CODES[rate_id]
    n, k = code.n_bits, code.k_bits
    cases: list[tuple[np.ndarray, int, float]] = []
    for _ in range(corpus_size(2, 60)):
        info = rng.integers(0, 2, k, dtype=np.uint8)
        codeword = v1_ldpc_decode.encode(info, rate_id)
        cases.append(((2.0 * codeword - 1.0) * 8.0, 60, 0.8))
    for i in range(corpus_size(2, 80)):
        info = rng.integers(0, 2, k, dtype=np.uint8)
        codeword = v1_ldpc_decode.encode(info, rate_id).astype(np.float64)
        p_flip = (0.02, 0.035, 0.05, 0.08)[i % 4]
        received = np.where(rng.random(n) < p_flip, 1.0 - codeword, codeword)
        magnitude = (4.0, 8.0, 2.5)[i % 3]
        max_iters = 150 if i % 10 == 7 else (0 if i % 10 == 8 else 60)
        alpha = 0.75 if i % 20 == 13 else 0.8
        cases.append(((2.0 * received - 1.0) * magnitude, max_iters, alpha))
    for i in range(corpus_size(1, 40)):
        info = rng.integers(0, 2, k, dtype=np.uint8)
        codeword = v1_ldpc_decode.encode(info, rate_id).astype(np.float64)
        received = np.where(rng.random(n) < 0.02, 1.0 - codeword, codeword)
        llr = (2.0 * received - 1.0) * 6.0
        llr[rng.random(n) < 0.1 + 0.3 * rng.random()] = 0.0
        cases.append((llr, 150 if i % 8 == 5 else 60, 0.8))
    for i in range(corpus_size(1, 10)):
        info = rng.integers(0, 2, k, dtype=np.uint8)
        codeword = v1_ldpc_decode.encode(info, rate_id).astype(np.float64)
        received = np.where(rng.random(n) < 0.05, 1.0 - codeword, codeword)
        llr = (2.0 * received - 1.0) * 4.0
        known = rng.choice(n, size=200, replace=False)
        llr[known] = np.where(codeword[known] > 0.5, np.inf, -np.inf)
        if i % 2:
            wrong = rng.choice(known, size=3, replace=False)
            llr[wrong] = -llr[wrong]
        cases.append((llr, 60, 0.8))
    for i in range(corpus_size(1, 10)):
        cases.append((rng.normal(0.0, 3.0, n), 150 if i % 2 else 60, 0.8))
    return cases


@pytest.mark.parametrize("rate_id", RATE_IDS)
def test_ldpc_decode_is_bit_identical_to_v1_including_failures(rate_id):
    rng = np.random.default_rng(LDPC_SEED + 1000 + RATE_IDS.index(rate_id))
    code = h3_ldpc.CODES[rate_id]
    outcomes = {True: 0, False: 0}
    for llr, max_iters, alpha in _ldpc_cases(rate_id, rng):
        ok3, hard3, iters3, ext3 = h3_ldpc.decode(llr, code, max_iters, alpha)
        ok1, hard1, iters1, ext1 = v1_ldpc_decode.decode_soft(
            llr, rate_id, max_iters, alpha)
        assert ok3 == ok1
        assert eq_arrays(hard3, hard1)
        assert iters3 == iters1
        assert ext3.dtype == ext1.dtype == np.float64
        assert np.array_equal(ext3, ext1)
        outcomes[bool(ok3)] += 1
    assert outcomes[True] > 0 and outcomes[False] > 0


# ------------------------------------- the tile and frame codecs, the demaps


CMY7_BANK = (("r0550", 0), ("r0625", 677), ("r0625", 677))
CMY8_BANKS = {"C": ("r0550", 120), "M": ("r0550", 120), "Y": ("r0547", 120)}


def test_tile_codec_width_arithmetic_matches_v1_frame_and_tile():
    assert h3_tc.tile_capacity("r0550", 100) == v1_ldpc_tile.tile_capacity(
        "r0550", 100) == 2108
    assert h3_tc.tile_capacity("r0700", 100) == v1_ldpc_tile.tile_capacity(
        "r0700", 100) == 2748
    assert h3_tc.bank_transmitted_bits(CMY7_BANK) == 10934
    assert h3_tc.bank_active_bits(CMY7_BANK) == 2240 + 1883 + 1883
    assert h3_tc.bank_user_bits(CMY7_BANK) == 5974
    for stream_id in ("C", "M", "Y"):
        bank = (CMY8_BANKS[stream_id],)
        assert h3_tc.bank_transmitted_bits(bank) == 3976
        assert h3_tc.bank_user_bits(bank) == 2088
    assert h3_tc.bank_transmitted_bits((("r0700", 120),)) == 3976
    assert h3_tc.bank_active_bits((("r0700", 120),)) == 2760
    assert h3_tc.bank_user_bits((("r0700", 120),)) == 2728
    for code_id, tail in (("r0550", 0), ("r0625", 677), ("r0550", 120),
                          ("r0547", 120), ("r0700", 120), ("r0700", 100)):
        assert np.array_equal(
            h3_tc.transmitted_positions(code_id, tail),
            v1_frame.transmitted_positions(
                v1_frame.FecChildProfile(code_id, tail)))


def test_tile_codec_crc32_bits_match_v1():
    rng = np.random.default_rng(FORMAT_SEED + 2)
    for n in (1, 7, 8, 33, 2108, 5974):
        bits = rng.integers(0, 2, n, dtype=np.uint8)
        assert np.array_equal(h3_tc.crc32_bits(bits),
                              v1_ldpc_tile.crc32_bits(bits))


TC_SEED = b"holo3-verify-tile-codec-seed"
TC_FAMILY_SEED = b"holo3-verify-fam"


TC_RATE_IDS = ("r0550", "r0700")


@pytest.mark.parametrize("rate_id", TC_RATE_IDS)
def test_k_tile_encode_and_decode_match_v1_including_failures(rate_id):
    rng = np.random.default_rng(
        FORMAT_SEED + 3 + TC_RATE_IDS.index(rate_id))
    site_flat = v1_pilots.site_cell_indices(TC_FAMILY_SEED, 0)
    assert site_flat.size == 100
    n_slots = 4096 - site_flat.size
    capacity = h3_tc.tile_capacity(rate_id, 100)
    assert np.array_equal(h3_tc.cell_map(site_flat, 7, 11),
                          v1_ldpc_tile.cell_map(site_flat, 7, 11))
    outcomes = {True: 0, False: 0}
    for trial in range(corpus_size(2, 12)):
        counter = trial + (0 if rate_id == "r0550" else 500)
        a_arr, b_arr = v1_ks.slot_perm_params(TC_SEED, counter, n_slots)
        a, b = int(a_arr[0]), int(b_arr[0])
        user = rng.integers(0, 2, capacity, dtype=np.uint8)
        mine_cells = h3_tc.encode_tile(user, rate_id, site_flat, a, b)
        v1_cells = v1_ldpc_tile.encode_tile(user, rate_id, site_flat, a, b)
        assert mine_cells.dtype == np.uint8
        assert np.array_equal(mine_cells, v1_cells)
        p_flip = (0.0, 0.02, 0.05, 0.09)[trial % 4]
        llr = (2.0 * v1_cells.astype(np.float64) - 1.0) * rng.uniform(
            0.8, 6.0, 4096)
        llr[rng.random(4096) < p_flip] *= -1.0
        llr[rng.random(4096) < 0.03] = 0.0
        llr[site_flat] = 0.0
        for max_iters in (60, 150):
            mine = h3_tc.decode_tile(llr, rate_id, site_flat, a, b, max_iters,
                                     0.8)
            theirs = v1_ldpc_tile.decode_tile(llr, rate_id, site_flat, a, b,
                                              max_iters=max_iters, alpha=0.8)
            assert mine[0] == theirs.ok
            assert mine[2] == theirs.n_iters
            assert mine[3] == theirs.syndrome_ok
            assert mine[4] == theirs.crc_ok
            if theirs.ok:
                assert mine[1] is not None
                assert np.array_equal(mine[1], theirs.user_bits)
                assert np.array_equal(mine[1], user)
            else:
                assert mine[1] is None
            outcomes[bool(theirs.ok)] += 1
    assert outcomes[True] > 0


def _v1_cmy7_bank():
    return v1_frame.FecBankProfile(
        "cmy7-p120-v0",
        tuple(v1_frame.FecChildProfile(code_id, tail)
              for code_id, tail in CMY7_BANK))


def _v1_cmy8_banks():
    return {stream_id: v1_frame.FecBankProfile(
        f"cmy8-{stream_id}-p120-v0",
        (v1_frame.FecChildProfile(*CMY8_BANKS[stream_id]),))
        for stream_id in ("C", "M", "Y")}


def _same_frame_outcome(mine, theirs, check_extrinsic: bool) -> None:
    ok, children, invoked, crc_ok, user_bits, soft = mine
    assert (ok, children, invoked, crc_ok) == (
        bool(theirs.ok),
        tuple((child.n_iters, child.syndrome_ok) for child in theirs.children),
        bool(theirs.crc_invoked), theirs.crc_ok)
    if theirs.certified_user_bits is None:
        assert user_bits is None
    else:
        assert user_bits is not None
        assert np.array_equal(user_bits, theirs.certified_user_bits)
    if not check_extrinsic:
        return
    if theirs.extrinsic_llrs is None:
        assert soft is None
    else:
        assert soft is not None
        assert soft.dtype == theirs.extrinsic_llrs.dtype
        assert np.array_equal(soft, theirs.extrinsic_llrs)


@pytest.mark.parametrize("label", ("cmy7", "cmy8-C", "cmy8-M", "cmy8-Y"))
def test_frame_encode_and_decode_match_v1(label):
    rng = np.random.default_rng(FORMAT_SEED + 4 + len(label))
    if label == "cmy7":
        mine_bank, v1_bank = CMY7_BANK, _v1_cmy7_bank()
    else:
        stream_id = label.split("-")[1]
        mine_bank = (CMY8_BANKS[stream_id],)
        v1_bank = _v1_cmy8_banks()[stream_id]
    n_code = h3_tc.bank_transmitted_bits(mine_bank)
    assert n_code == v1_bank.transmitted_bits
    assert h3_tc.bank_user_bits(mine_bank) == v1_bank.user_bits
    for trial in range(corpus_size(2, 8)):
        user = rng.integers(0, 2, v1_bank.user_bits, dtype=np.uint8)
        code_bits = v1_frame.encode_frame(user, v1_bank)
        assert np.array_equal(h3_tc.encode_frame(user, mine_bank), code_bits)
        p_flip = (0.0, 0.03, 0.06, 0.10)[trial % 4]
        llr = (2.0 * code_bits.astype(np.float64) - 1.0) * rng.uniform(
            0.8, 6.0, n_code)
        llr[rng.random(n_code) < p_flip] *= -1.0
        llr[rng.random(n_code) < 0.02] = 0.0
        for want_extrinsic in (False, True):
            mine = h3_tc.decode_frame(llr, mine_bank, 60, 0.8,
                                      want_extrinsic=want_extrinsic)
            theirs = v1_frame.decode_frame(llr, v1_bank, max_iters=60,
                                           alpha=0.8,
                                           want_extrinsic=want_extrinsic)
            _same_frame_outcome(mine, theirs, check_extrinsic=True)


def test_cmy7_soft_demap_matches_v1_channel_including_the_log_fallback():
    rng = np.random.default_rng(FORMAT_SEED + 5)
    for trial in range(corpus_size(9, 30)):
        n_packs = int(rng.integers(1, 40))
        scale = (3.0, 40.0, 800.0)[trial % 3]
        relative = rng.uniform(-scale, scale, (n_packs, 4, 6))
        prior = (None if trial % 2 == 0
                 else rng.uniform(-20.0, 20.0, (n_packs, 11)))
        assert np.array_equal(h3_tc.cmy7_soft_demap(relative, prior),
                              v1_channel.cmy7_soft_demap(relative, prior))
    underflow = np.zeros((2, 4, 6))
    underflow[0, :, 0] = -750.0
    assert np.array_equal(h3_tc.cmy7_soft_demap(underflow),
                          v1_channel.cmy7_soft_demap(underflow))


def test_cmy_soft_demap_matches_v1_channel_marginal_and_conditional():
    rng = np.random.default_rng(FORMAT_SEED + 10)
    scores = rng.uniform(-40.0, 40.0, (257, 3))
    sibling = rng.integers(0, 2, 257, dtype=np.uint8)
    for stream in (0, 1):
        assert np.array_equal(h3_tc.cmy_soft_demap(scores, stream),
                              v1_channel.cmy_soft_demap(scores, stream))
        assert np.array_equal(
            h3_tc.cmy_soft_demap(scores, stream, sibling),
            v1_channel.cmy_soft_demap(scores, stream, sibling))


def test_cmy7_codebook_and_state_plane_maps_match_v1_channel():
    rng = np.random.default_rng(FORMAT_SEED + 6)
    assert np.array_equal(h3_tc.CMY7_CODEBOOK, v1_channel.CMY7_CODEBOOK)
    bits11 = rng.integers(0, 2, (17, 11), dtype=np.uint8)
    assert np.array_equal(h3_tc.cmy7_map(bits11), v1_channel.cmy7_map(bits11))
    states = rng.integers(0, 8, 23, dtype=np.uint8)
    assert np.array_equal(h3_tc.planes_to_states(h3_tc.states_to_planes(
        states)), states)
    assert np.array_equal(h3_tc.states_to_planes(states),
                          v1_channel.states_to_planes(states))


def test_cmy7_payload_demap_and_iterated_decode_match_v1_color_tile():
    rng = np.random.default_rng(FORMAT_SEED + 7)
    v1_bank = _v1_cmy7_bank()
    n_code = 10934
    n_cells = 3976
    outcomes = {"pass1": 0, "iterated": 0, "failed": 0}
    for counter in range(corpus_size(2, 104)):
        interleave = v1_ks.cmy7_interleave_permutation(TC_SEED, counter,
                                                       n_code)
        dither = v1_ks.cmy7_dither_bits(TC_SEED, counter, n_code)
        user = rng.integers(0, 2, 5974, dtype=np.uint8)
        states = v1_color_tile.cmy7_encode_payload(user, v1_bank, interleave,
                                                   dither)
        assert np.array_equal(
            h3_tc.cmy7_encode_payload(user, CMY7_BANK, interleave, dither),
            states)
        magnitude = 7.0
        sigma = (2.5, 2.75, 3.1)[counter % 3]
        scores = rng.normal(0.0, sigma, (n_cells, 6))
        inked = states > 0
        scores[np.flatnonzero(inked),
               states[inked].astype(np.int64) - 1] += magnitude
        scores[~inked] -= magnitude
        observed = np.ones(n_cells, dtype=bool)
        if counter % 4 == 1:
            observed[rng.integers(0, n_cells, 30)] = False
        mine_llr = h3_tc.cmy7_demap_payload(scores, observed, CMY7_BANK,
                                            interleave, dither)
        v1_llr = v1_color_tile.cmy7_demap_payload(scores, observed, v1_bank,
                                                  interleave, dither)
        assert np.array_equal(mine_llr, v1_llr)
        mine = h3_tc.cmy7_iterated_decode(mine_llr, scores, observed,
                                          CMY7_BANK, interleave, dither, 60,
                                          0.8, 3)
        theirs = v1_color_tile.cmy7_iterated_decode(
            v1_llr, scores, observed, v1_bank, interleave, dither,
            max_iters=60, alpha=0.8, demap_iterations=3)
        _same_frame_outcome(mine, theirs, check_extrinsic=False)
        assert mine[5] is None
        single = h3_tc.cmy7_iterated_decode(mine_llr, scores, observed,
                                            CMY7_BANK, interleave, dither, 60,
                                            0.8, 1)
        first = v1_frame.decode_frame(v1_llr, v1_bank, max_iters=60,
                                      alpha=0.8)
        _same_frame_outcome(single, first, check_extrinsic=False)
        if theirs.ok:
            assert np.array_equal(theirs.certified_user_bits, user)
            outcomes["pass1" if first.ok else "iterated"] += 1
        else:
            outcomes["failed"] += 1
    assert sum(outcomes.values()) == corpus_size(2, 104)
    assert outcomes["pass1"] + outcomes["iterated"] > 0


def test_cmy8_encode_and_per_stream_decode_match_v1_color_tile():
    rng = np.random.default_rng(FORMAT_SEED + 8)
    v1_banks = _v1_cmy8_banks()
    outcomes = {True: 0, False: 0}
    for counter in range(corpus_size(3, 35)):
        users = {stream_id: rng.integers(0, 2, 2088, dtype=np.uint8)
                 for stream_id in ("C", "M", "Y")}
        dithers = {stream_id: v1_ks.cmy8_dither_bits(TC_SEED, stream_id,
                                                     counter, 3976)
                   for stream_id in ("C", "M", "Y")}
        v1_states = v1_color_tile.cmy8_encode_payload(users, v1_banks, dithers)
        mine_states = h3_tc.cmy8_encode_payload(
            tuple(users[s] for s in ("C", "M", "Y")),
            tuple((CMY8_BANKS[s],) for s in ("C", "M", "Y")),
            tuple(dithers[s] for s in ("C", "M", "Y")))
        assert np.array_equal(mine_states, v1_states)
        for stream_id in ("C", "M", "Y"):
            wire = v1_frame.encode_frame(users[stream_id],
                                         v1_banks[stream_id]) \
                ^ dithers[stream_id]
            p_flip = (0.0, 0.04, 0.08)[counter % 3]
            llr = (2.0 * wire.astype(np.float64) - 1.0) * rng.uniform(
                0.8, 6.0, 3976)
            llr[rng.random(3976) < p_flip] *= -1.0
            llr[rng.random(3976) < 0.02] = 0.0
            mine = h3_tc.cmy8_decode_stream(llr, (CMY8_BANKS[stream_id],),
                                            dithers[stream_id], 60, 0.8)
            theirs = v1_color_tile.cmy8_decode_stream(
                llr, v1_banks[stream_id], dithers[stream_id], max_iters=60,
                alpha=0.8)
            _same_frame_outcome(mine, theirs, check_extrinsic=True)
            if theirs.ok:
                assert np.array_equal(theirs.certified_user_bits,
                                      users[stream_id])
            outcomes[bool(theirs.ok)] += 1
    assert outcomes[True] > 0
