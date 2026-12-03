"""Cross-tree drift, what is declared and what is identity.

The divergences between the receiver's format copies and src/holo's that
are ruled and must still hold; every shared upper-case constant of nine
module pairs, equal, with exact floors; the frozen mother-code bytes; and
the receiver's identity, grammar, layout and page emission against
src/holo's resolution and composers: the fossil rows, the v2 grammar, the
field derivation, tile addressing, the site geometry's precompute against
the pilot and keystream kernels, and a K and every ruled cmy page
re-encoded from the receiver's copies.  Slow lane only; one of the three
drift modules (`_h3_drift_support` names the cut of 2026-11-24).
"""


from __future__ import annotations

import hashlib
import importlib
import inspect
from pathlib import Path

import numpy as np
import pytest

from holo.receiver.format import close as h3_close
from holo.receiver.format import fountain as h3_fountain
from holo.receiver.format import identity as h3_identity
from holo.receiver.format import keystream as h3_ks
from holo.receiver.format import metadata as h3_md
from holo.receiver.format import pilots as h3_pilots
from holo.receiver.format import tile_codec as h3_tc
from holo.receiver.lib import ldpc as h3_ldpc
from holo.receiver.plugins import tiles as h3_tiles
from holo.receiver.tests._h3_drift_support import (FORMAT_SEED, RATE_IDS,
                                                   SLOW_LANE_ONLY,
                                                   corpus_size, eq_arrays)

v1_ks = pytest.importorskip("holo.core.keystream")
v1_ldpc_construct = pytest.importorskip("holo.core.ldpc.construct")
v1_ldpc_tile = pytest.importorskip("holo.core.ldpc.tile")
v1_fossils = pytest.importorskip("holo.format.fossils")
v1_layout = pytest.importorskip("holo.format.layout")
v1_md = pytest.importorskip("holo.format.metadata")
v1_pilots = pytest.importorskip("holo.format.pilots")
v1_resolve = pytest.importorskip("holo.format.resolve")
v1_compose = pytest.importorskip("holo.gen.compose")
v1_color_compose = pytest.importorskip("holo.gen.color_compose")

pytestmark = SLOW_LANE_ONLY

P100 = v1_fossils.FAMILY_SEED_P100
P120 = v1_fossils.FAMILY_SEED_P120


H3_LDPC_DATA = Path(h3_ldpc.__file__).resolve().parent / "ldpc_data"
V1_LDPC_DATA = Path(v1_ldpc_construct.__file__).resolve().parent / "data"


# frozen 2026-09-04 from the holo2 tree at 4e6ec3e (the tree Phase 3
# deleted 2026-09-05 at a805888), via measure/h3_freeze_holo2_pins.py,
# which went with the deletion: holo2's third copy of the frozen mother
# codes, the twelve fossil seed byte strings it kept and its two site seeds.
# The oracle moved into this file; the values are holo2's own, read while
# its tree still stood.  Since 2026-11-24 (the whole-lane review, R3
# B14-B16) only the twelve ids holo2 kept are read here, by the two
# divergence checks below: the mother-code digests are the fast lane's
# (test_h3_lib_ldpc DATA_SHA256, the same six), the twelve seeds are frozen
# for all fifteen fossils by test_h3_format_identity, and the two site
# seeds by tests/holo/test_fossil_seeds.py and test_h3_format_identity.
HOLO2_FOSSIL_IDS = frozenset({
    "c2-cmy7-p120-v0@3328x2304", "c2-cmy8-p120-v1@3328x2304",
    "c2-cmy8-p120-v1@3392x2368", "c2-cmy8-r0700-p120-x1@3392x2368",
    "c2-cmy8-r0850-p120-x1@3392x2368", "c2-r0550@3328x2304",
    "c2-r0700@3328x2304", "c2-r0700@3392x2368", "c3-cmy7-p120-v0@2240x1536",
    "c3-cmy8-p120-v1@2240x1536", "c3-r0550@2240x1536", "c4-r0550@1664x1152",
})


def _still_diverges_metadata_version_gate() -> bool:
    if hasattr(v1_md, "SUPPORTED_METADATA_VERSIONS"):
        return False
    if h3_md.SUPPORTED_METADATA_VERSIONS != frozenset({0}):
        return False
    if 1 not in v1_md.VALID_VERSIONS:
        return False
    observations = [(index, int(bit)) for index, bit in enumerate(
        v1_md.tile_bits(v1_md.encode_metadata(1, 5000),
                        np.arange(60, dtype=np.int64)))]
    theirs = v1_md.decode_metadata(observations)
    mine = h3_md.decode_metadata(dict(observations), v1_md.MAX_COUNTER)
    return bool(theirs.ok and theirs.version == 1
                and not mine.ok and mine.version == 1)


def _still_diverges_decode_tile_defaults() -> bool:
    mine = inspect.signature(h3_tc.decode_tile).parameters
    theirs = inspect.signature(v1_ldpc_tile.decode_tile).parameters
    mine_open = all(mine[name].default is inspect.Parameter.empty
                    for name in ("max_iters", "alpha"))
    theirs_defaulted = (theirs["max_iters"].default == 60
                        and theirs["alpha"].default == 0.8)
    return mine_open and theirs_defaulted


def _still_diverges_cmy8_v0_fossils() -> bool:
    dropped = {"c2-cmy8-p120-v0@3328x2304", "c3-cmy8-p120-v0@2240x1536"}
    return (dropped <= set(h3_identity._FOSSILS)
            and dropped <= set(v1_fossils.FOSSILS)
            and not (dropped & HOLO2_FOSSIL_IDS)
            and len(h3_identity._FOSSILS) == 15
            and len(v1_fossils.FOSSILS) == 14
            and len(HOLO2_FOSSIL_IDS) == 12)


def _still_diverges_sheet_j_v2_fossil() -> bool:
    sheet_j = "c2-cmy8-r0547@53x37"
    entry = h3_identity._FOSSILS.get(sheet_j)
    return (entry is not None
            and entry[0] == b"holo/v2/" + sheet_j.encode()
            and sheet_j not in v1_fossils.FOSSILS
            and sheet_j not in HOLO2_FOSSIL_IDS
            and set(h3_identity._FOSSILS) - {sheet_j}
            == set(v1_fossils.FOSSILS))


def _still_diverges_envelope_folded_into_close() -> bool:
    if (Path(h3_close.__file__).resolve().parent / "envelope.py").exists():
        return False
    if h3_close.OVERHEAD_BYTES != 36:
        return False
    return importlib.util.find_spec("holo.format.envelope") is not None


def _still_diverges_decode_metadata_takes_a_dict() -> bool:
    mine = inspect.signature(h3_md.decode_metadata).parameters
    theirs = inspect.signature(v1_md.decode_metadata).parameters
    return (list(mine)[0] == "equations" and list(theirs)[0] == "observations"
            and mine["max_index"].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
            and theirs["max_index"].kind is inspect.Parameter.KEYWORD_ONLY)


DECLARED_DIVERGENCES = (
    ("metadata-version-gate",
     "holo3 refuses metadata version 1 inside decode_metadata "
     "(SUPPORTED_METADATA_VERSIONS == {0}); v1 returns ok with version 1 and "
     "refuses later at the close adapter",
     _still_diverges_metadata_version_gate),
    ("decode-tile-no-defaults",
     "holo.receiver.format.tile_codec.decode_tile takes max_iters/alpha with no "
     "defaults (the executed BP budget is always named at the call site); "
     "v1's holo.core.ldpc.tile.decode_tile defaults them to 60/0.8",
     _still_diverges_decode_tile_defaults),
    ("cmy8-v0-fossils-kept",
     "holo3 keeps the two cmy8-v0 fossil rows (src/holo's fourteen, plus "
     "the sheet-J row below, so fifteen); holo2 dropped them by the G8 "
     "sunset ruling and carries 12",
     _still_diverges_cmy8_v0_fossils),
    ("sheet-j-v2-fossil",
     "holo3 carries one holo/v2-namespace fossil src/holo cannot mirror "
     "(its recipe law cannot produce holo/v2 bytes): e035 sheet J, "
     "printed inside the window FORMAT-SPACE §16 closed — see §8 row 15",
     _still_diverges_sheet_j_v2_fossil),
    ("envelope-folded-into-close",
     "holo3 has no format/envelope module: the wire layout and its 36-byte "
     "overhead live in format/close.py, where holo.format.envelope is a "
     "module of its own (so was holo2.format.envelope, at 4e6ec3e)",
     _still_diverges_envelope_folded_into_close),
    ("decode-metadata-takes-a-dict",
     "holo.receiver.format.metadata.decode_metadata takes an already-deduplicated "
     "dict and a positional max_index; v1 takes an iterable of observations "
     "with a keyword-only max_index, so only v1 ever sees duplicates",
     _still_diverges_decode_metadata_takes_a_dict),
)


@pytest.mark.parametrize("row_id,description,still_diverges",
                         DECLARED_DIVERGENCES,
                         ids=[row[0] for row in DECLARED_DIVERGENCES])
def test_declared_divergence_still_diverges(row_id, description,
                                            still_diverges):
    assert still_diverges(), (
        f"declared divergence {row_id!r} no longer holds — DELETE THE ROW "
        f"from DECLARED_DIVERGENCES rather than repairing the check. "
        f"The row said: {description}")


# Seven rows were dropped 2026-09-05 with the v1 receiver
# (`src/holo/receive` deleted at 284ae3e): holo3's pava, calibrate,
# color_model (twice), color_refine, refine and tiles constants had their
# only second copy in `holo.receive.*`.  They passed one last time on the
# pre-deletion tree and are recorded there (PRESERVATION.md §2).  What is
# left is the format law, which `holo.core` and `holo.format` still hold.
CONSTANT_PAIRS = (
    ("holo.receiver.format.metadata", "holo.format.metadata"),
    ("holo.receiver.format.keystream", "holo.core.keystream"),
    ("holo.receiver.format.close", "holo.format.envelope"),
    ("holo.receiver.format.fountain", "holo.core.fountain"),
    ("holo.receiver.format.fountain", "holo.core.column_groups"),
    ("holo.receiver.format.pilots", "holo.format.pilots"),
    ("holo.receiver.format.tile_codec", "holo.core.channel"),
    ("holo.receiver.format.identity", "holo.format.layout"),
    ("holo.receiver.lib.bch", "holo.core.bch"),
)

COMPARABLE = (int, float, str, bytes, bool, tuple, frozenset)

ALLOWED_CONSTANT_DIVERGENCES: frozenset[tuple[str, str, str]] = frozenset()

MIN_SHARED_CONSTANTS = {
    ("holo.receiver.format.metadata", "holo.format.metadata"): 12,
    ("holo.receiver.format.keystream", "holo.core.keystream"): 20,
    ("holo.receiver.format.close", "holo.format.envelope"): 3,
    ("holo.receiver.format.fountain", "holo.core.fountain"): 5,
    ("holo.receiver.format.fountain", "holo.core.column_groups"): 1,
    ("holo.receiver.format.pilots", "holo.format.pilots"): 7,
    # 4 -> 7 at cmy A1: CMY_STATE_IDS, CMY_LABEL_STREAMS, CMY_LABEL_TO_STATE
    ("holo.receiver.format.tile_codec", "holo.core.channel"): 7,
    ("holo.receiver.format.identity", "holo.format.layout"): 5,
    ("holo.receiver.lib.bch", "holo.core.bch"): 9,
}


@pytest.mark.parametrize("mine_name,theirs_name", CONSTANT_PAIRS,
                         ids=[row[0].rsplit(".", 1)[-1] + "-vs-"
                              + row[1].rsplit(".", 1)[-1]
                              for row in CONSTANT_PAIRS])
def test_no_undeclared_constant_divergence(mine_name, theirs_name):
    # the 2026-09 audit's lock (SUITE-AUDIT-2026-09.md:81), carried here when
    # the table's own meta-test retired on 2026-11-24: a CONSTANT_PAIRS row
    # cannot be dropped on its own, nor a floor left behind
    assert set(CONSTANT_PAIRS) == set(MIN_SHARED_CONSTANTS)
    mine = importlib.import_module(mine_name)
    theirs = importlib.import_module(theirs_name)
    n_shared = 0
    undeclared = []
    for name in sorted(vars(mine)):
        if name.startswith("_") or not name.isupper():
            continue
        if not hasattr(theirs, name):
            continue
        mine_value = getattr(mine, name)
        theirs_value = getattr(theirs, name)
        if not isinstance(mine_value, COMPARABLE):
            continue
        if not isinstance(theirs_value, COMPARABLE):
            continue
        n_shared += 1
        if mine_value == theirs_value:
            continue
        if (mine_name, theirs_name, name) in ALLOWED_CONSTANT_DIVERGENCES:
            continue
        undeclared.append(f"{name}: {mine_value!r} != {theirs_value!r}")
    assert n_shared >= MIN_SHARED_CONSTANTS[(mine_name, theirs_name)], (
        f"{mine_name} now shares only {n_shared} constants with "
        f"{theirs_name} — a shrinking surface silently weakens this gate")
    assert not undeclared, (
        f"UNDECLARED DRIFT between {mine_name} and {theirs_name}: "
        + "; ".join(undeclared)
        + " — add a row to DECLARED_DIVERGENCES only after the divergence is "
          "understood and ruled on; a format constant mismatch is a "
          "printed-format fork")


@pytest.mark.parametrize("rate_id", RATE_IDS)
def test_ldpc_mother_code_json_matches_v1(rate_id):
    mine = (H3_LDPC_DATA / f"{rate_id}.json").read_bytes()
    v1_bytes = (V1_LDPC_DATA / f"{rate_id}.json").read_bytes()
    assert hashlib.sha256(mine).hexdigest() == \
        hashlib.sha256(v1_bytes).hexdigest(), (
        f"{rate_id}.json differs from src/holo — the frozen mother codes ARE "
        f"the format, so a copy that is not a copy is a format fork")


# ------------------------------------- identity, grammar, layout, emission


@pytest.mark.parametrize("spec_id", sorted(v1_fossils.FOSSILS))
def test_fossil_row_fields_match_v1_resolution(spec_id):
    fossil = v1_fossils.FOSSILS[spec_id]
    spec = v1_resolve.resolve_format_ref("L:" + spec_id)
    row = h3_identity.resolve_format_ref("L:" + spec_id)
    codec = spec.coding.codec
    assert row.seed == fossil.seed
    assert row.row_id == "L:" + spec_id
    assert row.tiles_yx == spec.layout.tiles_yx
    assert row.cells_yx == fossil.cells_yx
    assert row.pooled_fountain == spec.pooled_fountain
    assert row.family.value == codec.family.value
    assert row.n_sites == codec.n_sites
    assert row.n_dust == codec.n_dust
    assert row.dust_base_cycle == tuple(codec.dust_base_cycle)
    assert row.word_states == tuple(codec.word_states)
    assert row.bits_per_mapper_unit == codec.bits_per_mapper_unit
    assert row.cells_per_mapper_unit == codec.cells_per_mapper_unit
    assert row.sites_seed == spec.coding.family_seed
    assert len(row.streams) == len(codec.streams)
    for mine, theirs in zip(row.streams, codec.streams):
        assert mine.stream_id == theirs.stream_id
        assert mine.fountain_aux == theirs.fountain_aux
        # gen/color_compose's per-stream dither aux: the ordinal + 1
        assert mine.dither_aux == (
            codec.stream_ids.index(theirs.stream_id) + 1
            if codec.family.value == "cmy8" else None)
        assert mine.user_bits == theirs.user_bits
        assert mine.symbol_bits == theirs.symbol_bits
        assert mine.rung_children == tuple(
            (child.code_id, child.shortened_info_tail)
            for child in theirs.fec.children)


V2_IDS = ("c3-k-r0550@7x7", "c3-cmy8-r0550x0550x0547@10x10",
          "c3-k-r0550-p100-v1@7x7", "c3-cmy8-r0550@10x10", "c2-cmy7@52x36",
          "1i200-k-r0550@7x7", "c2-cmy-r0775x0700@53x37",
          "1i200-cmy-r0850-p120-v1@35x24", "c2-cmy-r0700-p300@10x10")
# The generator's ruled cmy rows (tests/holo/test_cmy_round_trip.RULED_ROWS,
# whose G1 closes the generator's certificates over the receiver's row):
# the grammar test below is where the two trees' rows agree on what the
# close reads -- seed, tile matrix, per-stream widths, the column groups
# (generator W3) -- and the re-encode test further down reads them too.
CMY_RULED_ROWS = ("c3-cmy-r0850@10x10", "c2-cmy-r0700@10x10",
                  "c2-cmy-r0700x0625@10x10", "c2-cmy-r0775x0700@10x10",
                  "c2-cmy-r0850x0700@10x10", "c2-cmy-r0700-p300@10x10")


@pytest.mark.parametrize("format_ref", V2_IDS + tuple(
    ref for ref in CMY_RULED_ROWS if ref not in V2_IDS))
def test_v2_grammar_resolution_matches_v1(format_ref):
    spec = v1_resolve.resolve_format_ref(format_ref)
    row = h3_identity.resolve_format_ref(format_ref)
    assert row.row_id == spec.spec_id
    assert row.display_id == spec.display_id
    assert row.seed == spec.seed
    assert row.tiles_yx == spec.layout.tiles_yx
    assert row.tiles_per_page == spec.tiles_per_page
    assert row.n_sites == spec.coding.codec.n_sites
    assert row.pooled_fountain == spec.pooled_fountain
    assert row.sites_seed == spec.coding.family_seed
    codec = spec.coding.codec
    assert row.family.value == codec.family.value
    assert row.state_ids == codec.state_ids
    assert (row.word_states, row.n_dust, row.dust_base_cycle) == (
        tuple(codec.word_states), codec.n_dust, tuple(codec.dust_base_cycle))
    assert len(row.streams) == len(codec.streams)
    for index, (mine, theirs) in enumerate(zip(row.streams, codec.streams)):
        assert mine.stream_id == theirs.stream_id
        assert mine.fountain_aux == theirs.fountain_aux
        # gen/color_compose's per-stream dither aux: the ordinal + 1
        assert mine.dither_aux == (
            index + 1 if row.family.value in ("cmy8", "cmy") else None)
        assert mine.user_bits == theirs.user_bits
        assert mine.symbol_bits == theirs.symbol_bits
        assert mine.rung_children == tuple(
            (child.code_id, child.shortened_info_tail)
            for child in theirs.fec.children)
    if row.pooled_fountain:
        ours = h3_fountain.column_groups(
            tuple(stream.symbol_bits for stream in row.streams))
        assert (ours.widths, ours.bounds, ours.carried) == (
            spec.column_groups.widths, spec.column_groups.bounds,
            spec.column_groups.carried)


# The fields themselves are frozen in the fast lane, test_h3_format_identity
# FIELD_TABLE (2026-11-24, the whole-lane review, R8 B5: the `expected`
# column left this table).
@pytest.mark.parametrize("media,margin_mm,cell_dots", (
    ((210.0, 297.0), 6.0, 2),
    ((210.0, 297.0), 6.0, 3),
    ((210.0, 297.0), 6.0, 4),
    ((210.0, 297.0), 4.0, 2),
    ((210.0, 297.0), 4.0, 3),
    ((210.0, 297.0), 4.5, 2),
    ((297.0, 420.0), 4.0, 2),
))
def test_derive_field_matches_v1_layout(media, margin_mm, cell_dots):
    mine = h3_identity.derive_field(media, margin_mm, cell_dots)
    theirs = v1_layout.derive_field(media, margin_mm, cell_dots).cells_yx
    assert mine == theirs


def test_tile_addressing_matches_v1_layout_on_the_e029_row():
    rng = np.random.default_rng(FORMAT_SEED + 1)
    row = h3_identity.resolve_format_ref("L:c2-r0700@3392x2368")
    for _ in range(corpus_size(24, 200)):
        page = int(rng.integers(0, row.max_pages))
        ty = int(rng.integers(0, 53))
        tx = int(rng.integers(0, 37))
        counter = row.tile_counter(page, ty, tx)
        assert counter == v1_layout.tile_counter(page, ty, tx, (53, 37))
        assert row.tile_address(counter) == v1_layout.tile_address(counter,
                                                                   (53, 37))


def test_site_geometry_precompute_matches_the_v1_pilot_and_keystream_kernels():
    row = h3_identity.resolve_format_ref("L:c2-r0700@3392x2368")
    geometry = h3_identity.build_site_geometry(row)
    assert eq_arrays(geometry.word_cells_yx, v1_pilots.word_site_cells_yx(P100))
    assert geometry.extra_cells_yx.shape == (0, 2)
    assert eq_arrays(geometry.shorten_flat,
                     v1_pilots.site_cell_indices(P100, 0))
    assert geometry.payload_flat.size == 3996
    n_counters = row.max_pages * row.tiles_per_page
    a1, b1 = v1_ks.slot_perm_params(
        row.seed, np.arange(n_counters, dtype=np.int64), 3996)
    assert eq_arrays(geometry.slot_a, a1)
    assert eq_arrays(geometry.slot_b, b1)
    assert eq_arrays(h3_identity.scramble_plane(row, geometry, 0),
                     v1_ks.payload_bits(row.seed, v1_ks.PLANE_K, 0,
                                        (3392, 2368)))

    sheet_i = h3_identity.resolve_format_ref(
        "L:c2-cmy8-r0700-p120-x1@3392x2368")
    colour = h3_identity.build_site_geometry(sheet_i)
    assert eq_arrays(colour.word_cells_yx, v1_pilots.word_site_cells_yx(P120))
    assert eq_arrays(colour.extra_cells_yx,
                     v1_pilots.dust_site_cells_yx(P120, 20))
    assert eq_arrays(colour.shorten_flat,
                     v1_pilots.site_cell_indices(P120, 20))
    assert eq_arrays(colour.payload_flat,
                     v1_pilots.color_payload_cell_indices(P120))


# Folded in from test_h3_drift_receiver.py when the v1 receiver was retired
# 2026-09-05 (`src/holo/receive` deleted at 284ae3e).  That module compared
# holo3 against fifteen `holo.receive.*` modules and four surviving
# format/gen ones; with the receiver gone two tests still had an oracle and
# moved into test_h3_drift_format.py.  The first,
# test_e029_row_identity_agrees_with_v1_resolution (there
# test_calibrate_row_identity_agrees_with_v1_resolution), retired 2026-11-24
# (the whole-lane review, R3 B12): every receiver field it read is compared
# by test_fossil_row_fields_match_v1_resolution above.  The second is the
# test below, here since 2026-11-24.  Its third sibling, the printed-cells
# re-encoder pair's second half, is a one-time record (PRESERVATION.md §2):
# its oracle was `holo.receive.tiles._reencode_printed_cells`, and its
# self-contained fork refusal is asserted in test_h3_plugins_tiles.py.


SIM_K_REF = "c3-k-r0550@7x7"


def test_printed_cells_for_reproduces_the_v1_emitted_page_slice():
    rng = np.random.default_rng(FORMAT_SEED + 9)
    row = h3_identity.resolve_format_ref(SIM_K_REF)
    geometry = h3_identity.build_site_geometry(row)
    spec = v1_resolve.resolve_format_ref(SIM_K_REF)
    assert row.seed == spec.seed
    assert row.streams[0].user_bits == spec.tile_user_bits
    n_tiles = row.tiles_per_page
    k_total = 137
    symbols = rng.integers(0, 2, (n_tiles, row.streams[0].symbol_bits),
                           dtype=np.uint8)
    page_cells = v1_compose.compose_page_cells(spec, 0, symbols, k_total)
    counters = np.asarray([row.tile_counter(0, ty, tx)
                           for ty in range(row.tiles_yx[0])
                           for tx in range(row.tiles_yx[1])], np.int64)
    meta_bits = v1_md.tile_bits(v1_md.encode_metadata(0, k_total), counters)
    for index in range(counters.size):
        ty, tx = divmod(index, row.tiles_yx[1])
        user = np.concatenate(
            (np.asarray([meta_bits[index]], np.uint8), symbols[index]))
        field = h3_tiles.printed_cells_for(row, geometry, 0, ty, tx, user)
        assert np.array_equal(
            field, page_cells[ty * 64:(ty + 1) * 64, tx * 64:(tx + 1) * 64])


# A1's exit (CMY-RECEIVER-PLAN §2): every ruled cmy row (CMY_RULED_ROWS,
# above) re-encodes from the receiver's own copies -- identity, the
# furniture, the frame codec, the dither on the stream's aux, the label
# table derived from the row -- exactly as the generator composes the page
# its GT renders.
@pytest.mark.parametrize("ref", CMY_RULED_ROWS)
def test_a_cmy_page_re_encodes_from_the_receivers_copies_like_v1(ref):
    rng = np.random.default_rng(FORMAT_SEED + 11)
    edge = h3_pilots.TILE_CELLS
    spec = v1_resolve.resolve_format_ref(ref)
    row = h3_identity.resolve_format_ref(ref)
    geometry = h3_identity.build_site_geometry(row)
    assert row.seed == spec.seed
    k_total = 2 * 61
    symbols = {fact.stream_id: rng.integers(
        0, 2, (row.tiles_per_page, fact.symbol_bits), dtype=np.uint8)
        for fact in row.streams}
    page_cells = v1_color_compose.compose_color_page_cells(
        spec, 0, symbols, k_total)
    word = v1_md.encode_metadata(0, k_total)
    n_streams = len(row.streams)
    bound = v1_md.max_equation_index(n_streams)
    table = h3_tc.stream_bits(row)
    state_of = np.zeros((2,) * n_streams, np.uint8)
    state_of[tuple(table.T)] = row.state_ids
    word_flat = (geometry.word_cells_yx[:, 0] * edge
                 + geometry.word_cells_yx[:, 1])
    dust_flat = (geometry.extra_cells_yx[:, 0] * edge
                 + geometry.extra_cells_yx[:, 1])
    for counter in range(row.tiles_per_page):
        _page, ty, tx = row.tile_address(counter)
        labels = []
        for index, fact in enumerate(row.streams):
            metadata_bit = v1_md.tile_bit(
                word, v1_md.equation_index(counter, index, n_streams),
                max_index=bound)
            user = np.concatenate(([metadata_bit],
                                   symbols[fact.stream_id][counter]))
            labels.append(
                h3_tc.encode_frame(user.astype(np.uint8), fact.rung_children)
                ^ h3_ks.cmy8_dither_bits(row.seed, fact.dither_aux, counter,
                                         row.payload_cells))
        sequential = state_of[tuple(labels)]
        tile = np.zeros(edge * edge, np.uint8)
        tile[geometry.payload_flat] = sequential[
            h3_ks.color_cell_permutation(row.seed, counter,
                                         row.payload_cells)]
        tile[word_flat] = h3_pilots.color_word_states(
            row.seed, [counter], row)[0]
        tile[dust_flat] = h3_pilots.dust_state_values(
            row.seed, [counter], row)[0]
        assert np.array_equal(
            tile.reshape(edge, edge),
            page_cells[ty * edge:(ty + 1) * edge,
                       tx * edge:(tx + 1) * edge]), (ref, counter)
