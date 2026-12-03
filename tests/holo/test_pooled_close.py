"""P4 pins for the pooled -v1 close (CMY8-POOLING-PLAN).

Gate E re-home: the vehicle is `holo.receiver.format.close` — the production
close — fed certificates minted by `holo.format.streamset` and
`holo.core.fountain` (through `_receive_free.generator_certificates`,
the backbone net's minter), so the generator and the close are
cross-checked without a receiver anywhere.

One stream-mixed decoder at esi = counter*n + stream, per-stream
metadata equations at close, pooled block space (stream_id=None rows;
counts keyed ("pooled", block)), the canonical unwrap, conflict
fatality — and the close-level dead-plane companion on the REAL row,
with the -v0 per-stream negative control staying OPEN on stream Y.
The compose-level end-to-end dead-plane GATE is
test_pooled_dead_plane_gate, on the slow lane since 2026-09-20 — so
the companion below is what every commit gets.
"""
from __future__ import annotations

import numpy as np

from holo.receiver.format import close

from _receive_free import certificate, generator_certificates, holo3_row

V1_REF = "L:c3-cmy8-p120-v1@2240x1536"
V0_REF = "L:c3-cmy8-p120-v0@2240x1536"
PAYLOAD = bytes((7 * i + 3) % 251 for i in range(22_000))
# The dial only sizes the plan's repair; K is the payload's at any q.
# Certificates are minted by _receive_free.generator_certificates
# (2026-11-24: the copies of its two branches here went), stream-major.
Q = 0.5


def test_pooled_close_verified_byte_exact() -> None:
    row = holo3_row(V1_REF)
    plan, certs = generator_certificates(V1_REF, PAYLOAD, Q,
                                         counters=range(40))
    assert plan.k_meta == 29                  # 3*29 = 87 source symbols
    result = close.close_volume(certs, row)
    assert result.status == "verified"
    assert result.payload == PAYLOAD
    assert result.k_total == 3 * plan.k_meta
    assert result.metadata_version == 0
    assert result.symbols_used == 120
    assert all(block.stream_id is None for block in result.blocks)


def test_pooled_dead_plane_closes_and_v0_control_stays_open() -> None:
    """The close-level dead-plane companion (design §1): Y erased
    everywhere. Pooled at ~q0.5 fill closes byte-exact; the -v0
    per-stream construction over the SAME payload and tiles stays OPEN
    with stream Y named."""
    tiles = range(60)                          # 120 C/M symbols vs K=87
    plan, certs = generator_certificates(V1_REF, PAYLOAD, Q, counters=tiles,
                                         stream_ids=("C", "M"))
    assert all(cert.stream_id in ("C", "M") for cert in certs)
    result = close.close_volume(certs, holo3_row(V1_REF))
    assert result.status == "verified"
    assert result.payload == PAYLOAD

    v0_plan, control = generator_certificates(V0_REF, PAYLOAD, Q,
                                              counters=tiles,
                                              stream_ids=("C", "M"))
    assert v0_plan.k_total == plan.k_meta      # identical canonical K
    open_result = close.close_volume(control, holo3_row(V0_REF))
    assert open_result.status == "open"
    assert "('Y',)" in (open_result.reason or "")


def test_pooled_count_status_and_metadata_progress() -> None:
    row = holo3_row(V1_REF)
    plan, certs = generator_certificates(V1_REF, PAYLOAD, Q,
                                         counters=range(40))
    ready, counts = close.close_count_status(certs, row)
    assert ready and counts == {("pooled", 0): 120}
    short_ready, short_counts = close.close_count_status(certs[:80], row)
    assert not short_ready                     # 80 < K_b = 87
    assert short_counts == {("pooled", 0): 80}
    _ready, k_total, blocks = close.close_count_progress(certs, row)
    assert k_total == 3 * plan.k_meta
    assert len(blocks) == 1
    block = blocks[0]
    assert (block.stream_id, block.needed, block.have) == (None, 87, 120)


def test_pooled_count_gate_skips_the_decoder_build() -> None:
    """D8 on a pooled row: an unchanged-count re-consult provably
    cannot gain rank, so the close must know it has nothing new to try.
    The snapshot therefore has to key the ONE pooled block space the
    counts themselves use — a per-stream key never intersects, and the
    skip is dead."""
    row = holo3_row(V1_REF)
    # 20 tiles: 60 pooled symbols < K_b 87, but 60 equations >= 48
    _plan, certs = generator_certificates(V1_REF, PAYLOAD, Q,
                                          counters=range(20))
    progress = close.CloseProgress(row)
    progress.absorb(dict(enumerate(certs)))
    assert progress.close_is_new()
    first = progress.close()
    assert first.status == "open"
    assert not progress.close_is_new()         # unchanged counts: skipped
    progress.absorb(dict(enumerate(certs)))    # the same certificates again
    assert not progress.close_is_new()


def test_pooled_conflicting_symbol_is_integrity_fatal() -> None:
    row = holo3_row(V1_REF)
    _plan, certs = generator_certificates(V1_REF, PAYLOAD, Q,
                                          counters=range(40))
    twin = certs[5]
    flipped = np.asarray(twin.user_bits).copy()
    flipped[1] ^= 1
    certs.append(certificate(
        row, twin.page * row.tiles_per_page
        + twin.ty * row.tiles_yx[1] + twin.tx,
        twin.stream_id, int(flipped[0]), flipped[1:]))
    result = close.close_volume(certs, row)
    assert result.status == "integrity_failure"
    assert "conflicting certified values" in (result.reason or "")


def test_pooled_metadata_short_of_trust_floor_stays_open() -> None:
    row = holo3_row(V1_REF)
    _plan, certs = generator_certificates(V1_REF, PAYLOAD, Q,
                                          counters=range(15))  # 45 < 48
    result = close.close_volume(certs, row)
    assert result.status == "open"
    assert result.k_total is None
    assert "metadata incomplete" in (result.reason or "")


# The crop law is tile-count free, so it runs on a 10x10 pooled row at
# the 2240x1536 stimulus's fill (500,000 B over 3 x 840 tiles, K 1,917),
# about a fifteenth of its cost (the test diet of 2026-11-24).
CROP_REF = "c3-cmy8-r0550@10x10"


def test_pooled_fragment_crop_at_the_promise_boundary() -> None:
    """Probabilistic-tier sanity (plan P5): one seeded contiguous
    counter-band crop of a three-page pooled volume closes above the
    boundary (about +25 %) and stays open below it."""
    row = holo3_row(CROP_REF)
    payload = bytes((11 * i + 5) % 251 for i in range(60_000))
    tiles_per_page = row.tiles_per_page
    n_tiles = 3 * tiles_per_page
    plan, certs = generator_certificates(CROP_REF, payload, Q,
                                         counters=range(n_tiles))
    assert 3 * plan.k_meta == 231               # multi-symbol, one block

    def band(width: int) -> list:
        start = 71                              # seeded, crosses page 0 to 1
        keep = {counter % n_tiles
                for counter in range(start, start + width)}
        return [cert for cert in certs
                if (cert.page * tiles_per_page + cert.ty * row.tiles_yx[1]
                    + cert.tx) in keep]

    # contiguous band keeping fraction f of the volume's tiles
    result = close.close_volume(band(int(0.32 * n_tiles)), row)
    assert result.status == "verified"          # f*3N = 288 > K + r
    assert result.payload == payload
    starved = close.close_volume(band(int(0.20 * n_tiles)), row)
    assert starved.status == "open"             # f*3N = 180 < K
