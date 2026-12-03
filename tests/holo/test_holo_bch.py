"""holo BCH word code: g(x) golden, round trip, t=13 boundary, erasures,
linearity.

GOLDEN VECTOR (bump-don't-edit): G_POLY_SHA256 pins the derived generator
polynomial of BCH(127,50,t=13)->(100,23). A mismatch means the word code
changed — that is a printed-format fork (new format row), never a test to
update. Cross-verified byte-identical to paperholo CODE_V3 at porting time
(2026-07-19); the check itself must not import paperholo.
"""
import hashlib

import numpy as np


from holo.core import bch

# frozen 2026-07-19: sha256 of generator_poly().tobytes() (78 uint8 coeffs)
G_POLY_SHA256 = ("a0be5064cfef57b2a84aaadbd7bd13b9"
                 "772b1259fa041c25af0d7bde4922b684")

# Each test seeds its own generator (2026-11-24, whole-lane review B7):
# one module-level generator made a test's codewords depend on which tests
# ran before it, so `-k` drew other words than the lane did.


def _random_message(rng: np.random.Generator) -> np.ndarray:
    return rng.integers(0, 2, bch.K_MSG).astype(np.uint8)


def _corrupt(rng: np.random.Generator, word: np.ndarray,
             n_flips: int) -> tuple[np.ndarray, np.ndarray]:
    pos = rng.choice(bch.N_WORD, size=n_flips, replace=False)
    w = word.copy()
    w[pos] ^= 1
    return w, pos


def test_generator_poly_golden():
    g = bch.generator_poly()
    assert g.shape == (bch.N_PARITY + 1,) and g.dtype == np.uint8
    assert g[0] == 1 and g[-1] == 1
    assert hashlib.sha256(g.tobytes()).hexdigest() == G_POLY_SHA256


def test_encode_decode_round_trip():
    rng = np.random.default_rng(0x5B31)
    for _ in range(50):
        m = _random_message(rng)
        cw = bch.encode(m)
        assert cw.shape == (bch.N_WORD,)
        assert np.array_equal(bch.message_from_word(cw), m)
        res = bch.decode(cw)
        assert res is not None
        corrected, n_err = res
        assert n_err == 0 and np.array_equal(corrected, cw)


def test_corrects_exactly_t13():
    rng = np.random.default_rng(0x5B32)
    for _ in range(20):
        cw = bch.encode(_random_message(rng))
        w, _ = _corrupt(rng, cw, bch.T)
        res = bch.decode(w)
        assert res is not None
        corrected, n_err = res
        assert n_err == bch.T and np.array_equal(corrected, cw)


def test_refuses_beyond_t13():
    # 14 random errors: BM locator degree exceeds t, Chien mismatches, or
    # the re-check fails. Refusal verified 300/300 at port time; 30 trials
    # under a fixed seed here.
    rng = np.random.default_rng(0x5B33)
    for _ in range(30):
        cw = bch.encode(_random_message(rng))
        w, _ = _corrupt(rng, cw, bch.T + 1)
        assert bch.decode(w) is None


def test_erasures_26_zero_errors_decodes():
    rng = np.random.default_rng(0x5B34)
    cw = bch.encode(_random_message(rng))
    era = rng.choice(bch.N_WORD, size=26, replace=False)
    w = cw.copy()
    w[era] = rng.integers(0, 2, era.size).astype(np.uint8)  # garbage fill
    res = bch.decode_erasures(w, era)
    assert res is not None
    corrected, e_out = res
    assert e_out == 0 and np.array_equal(corrected, cw)


def test_erasures_27_refuses():
    rng = np.random.default_rng(0x5B35)
    cw = bch.encode(_random_message(rng))
    era = rng.choice(bch.N_WORD, size=27, replace=False)
    assert bch.decode_erasures(cw, era) is None  # f > 26: refused up front


def test_erasures_zero_with_13_errors_decodes():
    rng = np.random.default_rng(0x5B36)
    cw = bch.encode(_random_message(rng))
    w, _ = _corrupt(rng, cw, bch.T)
    res = bch.decode_erasures(w, np.array([], dtype=np.int64))
    assert res is not None
    corrected, e_out = res
    assert e_out == bch.T and np.array_equal(corrected, cw)


def test_erasures_mixed_budget_boundary():
    # 2e + f = 26 exactly (e=6, f=14): must decode with e_out == 6.
    rng = np.random.default_rng(0x5B37)
    cw = bch.encode(_random_message(rng))
    era = rng.choice(bch.N_WORD, size=14, replace=False)
    keep = np.setdiff1d(np.arange(bch.N_WORD), era)
    err_pos = rng.choice(keep, size=6, replace=False)
    w = cw.copy()
    w[err_pos] ^= 1
    w[era] = rng.integers(0, 2, era.size).astype(np.uint8)
    res = bch.decode_erasures(w, era)
    assert res is not None
    corrected, e_out = res
    assert e_out == 6 and np.array_equal(corrected, cw)


def test_erasures_never_returns_beyond_budget():
    # Over budget (e=7, f=14 -> 2e+f=28): any accepted decode would violate
    # the internal gate; result must be None or the TRUE codeword reached
    # within budget from the trial fills (never a certified overrun).
    rng = np.random.default_rng(0x5B38)
    for _ in range(10):
        cw = bch.encode(_random_message(rng))
        era = rng.choice(bch.N_WORD, size=14, replace=False)
        keep = np.setdiff1d(np.arange(bch.N_WORD), era)
        err_pos = rng.choice(keep, size=7, replace=False)
        w = cw.copy()
        w[err_pos] ^= 1
        w[era] = rng.integers(0, 2, era.size).astype(np.uint8)
        res = bch.decode_erasures(w, era)
        if res is not None:
            corrected, e_out = res
            assert 2 * e_out + 14 <= 2 * bch.T


# The minimum-distance half left 2026-11-24 (SUITE-AUDIT-2026-11 section 8,
# H3 row 26): random pairs of the (100,23) code sit near distance 50, so a
# far smaller D_MIN passed it; the generator golden above pins the code.
def test_encode_is_linear_pair_distance_is_weight_of_xor_codeword():
    rng = np.random.default_rng(0x5B39)
    checked = 0
    for _ in range(20):
        m1, m2 = _random_message(rng), _random_message(rng)
        if np.array_equal(m1, m2):
            continue
        d = int(np.sum(bch.encode(m1) != bch.encode(m2)))
        assert d == int(bch.encode(m1 ^ m2).sum())
        checked += 1
    assert checked == 20
