"""The close's and the fountain's synthetic volumes, shared by the format tests.

Moved here on 2026-11-27 from `test_h3_format_close` and `test_h3_format_fountain`, verbatim but
for the names (the leading underscore dropped; the fountain's `_source` is `random_source`, so
that it does not read as the `source` arrays the tests bind; a local that would shadow one of
them renamed), so that `test_h3_close_state` and
`test_h3_format_column_groups` import no test module (the suite's rule since 2026-11-24: shared
definitions live in `_h3_*` helpers).  The two modules they came from read them from here, so
each has one spelling.  What is here:

* the frozen page geometry and symbol size of the close tests (`TILES_YX`, `TILES_PER_PAGE`,
  `SB`) and the row fact they hand the close (`Stream`, `Row`);
* the payload's envelope and its source rows (`envelope`, `source_rows`), the metadata word and
  its bit at an index (`word`, `bit`), a certificate at a counter (`cert`), the systematic ESIs
  under a horizon (`systematic_esis`);
* the three volumes, each its k, certificates and row fact: K (`k_volume`), three independent
  CMY streams of format version 0 (`cmy8_v0_volume`) and the pooled CMY fountain
  (`pooled_volume`);
* `test_h3_format_fountain`'s random source block (`random_source`) and its naive Gaussian
  elimination oracle over GF(2) (`naive_ge`).

Importing this module builds nothing.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

import numpy as np

from holo.receiver import data
from holo.receiver.format import close, fountain, keystream, metadata

TILES_YX = (8, 8)
TILES_PER_PAGE = 64
SB = 40


@dataclass(frozen=True)
class Stream:
    stream_id: str
    symbol_bits: int
    fountain_aux: int | None


@dataclass(frozen=True)
class Row:
    seed: bytes
    tiles_yx: tuple[int, int]
    streams: tuple[Stream, ...]
    pooled_fountain: bool


def envelope(payload: bytes) -> bytes:
    return (hashlib.sha256(payload).digest()
            + len(payload).to_bytes(4, "big") + payload)


def source_rows(payload: bytes, n_rows: int, s_bits: int) -> np.ndarray:
    total = n_rows * s_bits
    buffer = np.zeros(-(-total // 8), dtype=np.uint8)
    wire = np.frombuffer(envelope(payload), dtype=np.uint8)
    buffer[:wire.size] = wire
    return np.unpackbits(buffer)[:total].reshape(n_rows, s_bits)


def word(version: int, k: int) -> int:
    out = version & 1
    for i in range(metadata.K_BITS):
        out |= ((k >> (metadata.K_BITS - 1 - i)) & 1) << (1 + i)
    return out


def bit(word: int, index: int,
        max_index: int = metadata.MAX_COUNTER) -> int:
    mask = int(metadata.coefficient_table(max_index)[index])
    return (mask & word).bit_count() & 1


def cert(counter: int, stream_id: str, bit: int,
         symbol: np.ndarray) -> data.Certificate:
    page, local = divmod(int(counter), TILES_PER_PAGE)
    ty, tx = divmod(local, TILES_YX[1])
    return data.Certificate(
        page=page, ty=ty, tx=tx, stream_id=stream_id,
        user_bits=np.concatenate(([bit], symbol)).astype(np.uint8),
        source="test")


def systematic_esis(code: fountain.VolumeCode, horizon: int) -> list[int]:
    out: list[int] = []
    for esi in range(horizon):
        block, row = code.block_row_of(esi)
        if row < code.k_per_block[block]:
            out.append(esi)
    return out


def k_volume(payload: bytes, seed: bytes = b"h3/close/K",
             k_override: int | None = None,
             source: np.ndarray | None = None
             ) -> tuple[int, fountain.VolumeCode, np.ndarray,
                        list[data.Certificate], Row]:
    k = k_override or close.source_symbol_count(len(payload), SB)
    rows = source_rows(payload, k, SB) if source is None else source
    code = fountain.VolumeCode(k, SB, seed, TILES_PER_PAGE)
    metadata_word = word(0, k)
    certs = []
    for esi in systematic_esis(code, 4 * TILES_PER_PAGE):
        block, row = code.block_row_of(esi)
        certs.append(cert(esi, "main", bit(metadata_word, esi),
                          rows[code.block_offsets[block] + row]))
    row_fact = Row(seed, TILES_YX, (Stream("main", SB, None),), False)
    return k, code, rows, certs, row_fact


def cmy8_v0_volume(payload: bytes, seed: bytes = b"h3/close/cmy8-v0"
                   ) -> tuple[int, list[data.Certificate], Row]:
    k = close.source_symbol_count(len(payload), 3 * SB)
    all_rows = source_rows(payload, 3 * k, SB)
    per_stream = {"C": all_rows[:k], "M": all_rows[k:2 * k],
                  "Y": all_rows[2 * k:]}
    metadata_word = word(0, k)
    certs = []
    for stream_id, aux in (("C", 1), ("M", 2), ("Y", 3)):
        code = fountain.VolumeCode(k, SB, seed, TILES_PER_PAGE,
                                   stream_id=stream_id, fountain_aux=aux)
        for esi in systematic_esis(code, 4 * TILES_PER_PAGE):
            block, row = code.block_row_of(esi)
            certs.append(cert(
                esi, stream_id, bit(metadata_word, esi),
                per_stream[stream_id][code.block_offsets[block] + row]))
    row_fact = Row(seed, TILES_YX,
                   (Stream("C", SB, 1), Stream("M", SB, 2),
                    Stream("Y", SB, 3)), False)
    return k, certs, row_fact


def pooled_volume(payload: bytes, seed: bytes = b"h3/close/pooled",
                  n_streams: int = 3
                  ) -> tuple[int, int, list[data.Certificate], Row]:
    k_meta = close.source_symbol_count(len(payload), n_streams * SB)
    k_total = n_streams * k_meta
    rows = source_rows(payload, k_total, SB)
    code = fountain.VolumeCode(k_total, SB, seed, TILES_PER_PAGE,
                               n_streams=n_streams)
    metadata_word = word(0, k_meta)
    max_index = metadata.max_equation_index(n_streams)
    stream_of = {0: "C", 1: "M", 2: "Y"}
    certs = []
    for esi in systematic_esis(code, 4 * TILES_PER_PAGE * n_streams):
        block, row = code.block_row_of(esi)
        counter, index = divmod(esi, n_streams)
        certs.append(cert(counter, stream_of[index],
                          bit(metadata_word, esi, max_index),
                          rows[code.block_offsets[block] + row]))
    row_fact = Row(seed, TILES_YX,
                   (Stream("C", SB, 1), Stream("M", SB, 2),
                    Stream("Y", SB, 3)), True)
    return k_meta, k_total, certs, row_fact


def random_source(k: int, s_bits: int, seed: int) -> np.ndarray:
    return np.random.default_rng(seed).integers(
        0, 2, size=(k, s_bits)).astype(np.uint8)


def naive_ge(rows: list[np.ndarray], values: list[np.ndarray],
             k: int) -> tuple[int, np.ndarray | None]:
    masks = [int("".join(str(int(b)) for b in row[::-1]), 2) for row in rows]
    vals = [value.copy() for value in values]
    pivot_of: dict[int, int] = {}
    for index in range(len(masks)):
        row = masks[index]
        value = vals[index]
        while row:
            pivot = (row & -row).bit_length() - 1
            if pivot not in pivot_of:
                pivot_of[pivot] = index
                masks[index] = row
                vals[index] = value
                break
            other = pivot_of[pivot]
            row ^= masks[other]
            value = value ^ vals[other]
        else:
            masks[index] = 0
            vals[index] = value
    rank = len(pivot_of)
    if rank < k:
        return rank, None
    out = np.zeros((k, values[0].size), dtype=np.uint8)
    for column in range(k - 1, -1, -1):
        index = pivot_of[column]
        accumulated = vals[index].copy()
        mask = masks[index] & ~(1 << column)
        while mask:
            low = (mask & -mask).bit_length() - 1
            accumulated ^= out[low]
            mask &= mask - 1
        out[column] = accumulated
    return rank, out


#: The mixed-width ladder row (40, 40, 30) and its volume, read by
#: test_h3_format_column_groups and analyzer/tests/test_analyzer_close_groups
#: (moved here 2026-11-27 so that no test module imports another).
WIDTHS = (40, 40, 30)


def tile_bits(code: fountain.VolumeCode, source: np.ndarray,
               esi: int) -> np.ndarray:
    tile = code.tile_slots(esi)
    offset = code.block_offsets[tile.block]
    k_block = code.k_per_block[tile.block]
    if tile.repair_row is None:
        rows = {r: source[offset + r] for r in tile.source_rows}
    else:
        coefficients = keystream.fountain_rows_bits(
            code.seed, tile.block, [tile.repair_row], k_block)[0]
        picked = source[offset:offset + k_block][coefficients.astype(bool)]
        rows = {-1: (np.bitwise_xor.reduce(picked, axis=0)
                     if picked.size else np.zeros(code.s_bits, np.uint8))}
    out = np.zeros(code.groups.widths[esi % code.n_streams], np.uint8)
    for g, r, lo, hi in zip(tile.groups, tile.source_rows, tile.edges,
                            tile.edges[1:]):
        out[lo:hi] = rows[r][code.groups.bounds[g]:code.groups.bounds[g + 1]]
    return out


def mixed_volume(payload: bytes, seed: bytes = b"h3/close/groups",
                  n_pages: int = 3):
    k_meta = close.source_symbol_count(len(payload), 3 * 40)
    k_total = 3 * k_meta
    rows = source_rows(payload, k_total, 40)
    code = fountain.VolumeCode(k_total, 40, seed, TILES_PER_PAGE, n_streams=3,
                               groups=fountain.column_groups(WIDTHS))
    metadata_word = word(0, k_meta)
    max_index = metadata.max_equation_index(3)
    stream_of = {0: "C", 1: "M", 2: "Y"}
    certs = []
    for esi in range(n_pages * code.symbols_per_page):
        counter, index = divmod(esi, 3)
        certs.append(cert(counter, stream_of[index],
                                   bit(metadata_word, esi, max_index),
                                   tile_bits(code, rows, esi)))
    row_fact = Row(seed, TILES_YX,
                   (Stream("C", 40, 1), Stream("M", 40, 2),
                    Stream("Y", 30, 3)), True)
    return k_meta, k_total, code, certs, row_fact
