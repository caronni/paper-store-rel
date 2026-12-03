from __future__ import annotations

import json

import numpy as np
import pytest

from holo.receiver import data, snapshot, store_folds_steps
from holo.receiver.format import identity, metadata, pilots, tile_codec
from holo.receiver.lib import sawtooth_file
from holo.receiver.tests import _h3_fixture_build, _h3_sims, _h3_steps_support
from holo.receiver.tests import _h3_support
from holo.receiver.tests._h3_e2e_audit import (
    COLOR_DUST_SITES, COLOR_PAYLOAD_CELLS, COLOR_PLANES, COLOR_SOURCE_SYMBOLS,
    COLOR_TILE_DOMAIN, COLOR_WORD_SITES, GT_INK_BELOW, K_METADATA_RANK,
    K_SERIAL_CERTIFICATES, TILE, audit_colour_certificates,
    audit_k_certificates, colour_page_bits, k_page_cells, row_and_geometry)

# PIN LEDGER -- the measured (`assert_measured`) pins of this module,
# measured since 2026-09-20 (6941033e); the dates their values were set.
# 2026-08-29 (the committed suite): K_SERIAL_CERTIFICATES 48,
# K_SOURCE_SYMBOLS 23, K_METADATA_RANK 24, K_METADATA_EQUATIONS 48,
# COLOR_SOURCE_SYMBOLS 78, COLOR_METADATA_RANK 24; unchanged since.
# 2026-09-03: COLOR_SERIAL_CERTIFICATES 80 -> 81, the oracle-sweeps half
# of the canonical-identity fork (78 -> 81 on 2026-08-29, 81 -> 80 on
# 2026-08-31 with the colour lane's assembly change).
# 2026-11-24 (the step-terms suite plan's step 7, at 69491f6f):
# K_STEPPED_SERIAL_CERTIFICATES 48, steps-k-reg31 decoded at one worker
# through the `steps` row's own profile, equal to its clean twin's
# K_SERIAL_CERTIFICATES.
# 2026-11-26 (SAWTOOTH-SPLIT step 1): the same page decoded from a
# `--sawtooth` file of its truth list is held to the same pin.
# 2026-11-26 (SAWTOOTH-SPLIT step 2a): the decode through the `steps` row
# left with the row; K_STEPPED_SERIAL_CERTIFICATES 48 is held by the
# decode from the truth file alone, the file's regions the survey's own
# (`_h3_steps_support.survey_regions`, no decode).
# 2026-11-27 (no test module imports another): K_SERIAL_CERTIFICATES,
# K_METADATA_RANK and COLOR_SOURCE_SYMBOLS, with the colour tile's cell
# budget, TILE and GT_INK_BELOW, live in `_h3_e2e_audit`, read from there
# by this module and five others; values and dates above unchanged.
K_TILE_DOMAIN = 49
K_METADATA_EQUATIONS = 48
K_SOURCE_SYMBOLS = 23
K_WORD_SITES_PER_PAGE = 4900
K_STEPPED_SERIAL_CERTIFICATES = 48

COLOR_SERIAL_CERTIFICATES = 81
COLOR_METADATA_RANK = 24

GT_BAND_LOW = 60.0
GT_BAND_HIGH = 220.0

RUN_DIR_PRODUCTS = ("argv", "events.jsonl", "pane-capture-0.png",
                    "pane-page-0.png", "pane-payload-0.png",
                    "pane-pose-0.png", "report.json", "tree")


def shifted_lookup(field: np.ndarray, ys: np.ndarray, xs: np.ndarray,
                   shift: int) -> tuple[np.ndarray, np.ndarray]:
    inside = ((ys + shift < field.shape[0]) & (xs + shift < field.shape[1]))
    return field[ys[inside] + shift, xs[inside] + shift], inside


def k_word_site_agreement(row, geometry, page_cells: np.ndarray,
                          shift: int) -> tuple[int, int]:
    total = 0
    agree = 0
    for ty in range(row.tiles_yx[0]):
        for tx in range(row.tiles_yx[1]):
            counter = row.tile_counter(0, ty, tx)
            word = pilots.word_values(row.seed, counter,
                                      row.streams[0].plane)[0]
            ys = geometry.word_cells_yx[:, 0] + ty * TILE
            xs = geometry.word_cells_yx[:, 1] + tx * TILE
            read, inside = shifted_lookup(page_cells, ys, xs, shift)
            total += int(read.size)
            agree += int(np.count_nonzero(read == word[inside]))
    return total, agree


def colour_furniture_agreement(row, geometry, page_bits: np.ndarray,
                               shift: int) -> tuple[int, int]:
    total = 0
    agree = 0
    for ty in range(row.tiles_yx[0]):
        for tx in range(row.tiles_yx[1]):
            counter = row.tile_counter(0, ty, tx)
            states = np.concatenate((
                pilots.color_word_states(row.seed, (counter,), row)[0],
                pilots.dust_state_values(row.seed, (counter,), row)[0]))
            cells = np.concatenate((geometry.word_cells_yx,
                                    geometry.extra_cells_yx))
            expected = tile_codec.states_to_planes(states)
            ys = cells[:, 0] + ty * TILE
            xs = cells[:, 1] + tx * TILE
            read, inside = shifted_lookup(page_bits, ys, xs, shift)
            total += int(read.shape[0])
            agree += int(np.count_nonzero(
                np.all(read == expected[inside], axis=-1)))
    return total, agree


def close_checks(record) -> tuple[data.CloseCheck, ...]:
    return tuple(event for event in record.events
                 if isinstance(event, data.CloseCheck))


# The two frozen-render checks this file opened with retired 2026-09-20.
# `_h3_fixture_build._materialise` verifies EXPECTED_K and EXPECTED_COLOR
# — the same tiff, payload and ground-truth digests — on the cache-hit
# path and again on the rebuild path, and raises the fixture failure the
# checks were phrased as; the payload lengths they also read are entailed
# by the payload shas.
# The K decode's own verified-and-byte-exact test retired 2026-11-24 (the
# whole-lane review): exit 0, verified, the payload, its golden sha and
# its length on decode_k_w8 are test_h3_e2e_rotations.py's rot-0 case and
# test_h3_e2e_modes.py's worker-invariance test; its two lines of its own,
# the published file and the stdout line, are the report test's below.


def test_k_sim_serial_close_pins_the_metadata_floor(decode_k_w1):
    final = close_checks(decode_k_w1)[-1]
    assert final.status == "verified"
    _h3_support.assert_measured("K serial certificates",
                                decode_k_w1.certified, K_SERIAL_CERTIFICATES)
    _h3_support.assert_measured("K serial close certificates",
                                final.certified, K_SERIAL_CERTIFICATES)
    _h3_support.assert_measured("K serial close symbols used",
                                final.symbols_used, K_SERIAL_CERTIFICATES)
    _h3_support.assert_measured("K serial close k_total", final.k_total,
                                K_SOURCE_SYMBOLS)
    _h3_support.assert_measured("K serial close metadata rank",
                                final.metadata_rank, K_METADATA_RANK)
    _h3_support.assert_measured("K serial close metadata equations",
                                final.metadata_n_unique, K_METADATA_EQUATIONS)
    assert K_METADATA_RANK == metadata.METADATA_BITS
    assert K_METADATA_EQUATIONS == metadata.MIN_METADATA_EQUATIONS
    assert K_SERIAL_CERTIFICATES < K_TILE_DOMAIN


def test_k_sim_serial_certificate_addresses_lie_in_the_page_domain(
        decode_k_w1, sim_k):
    row = identity.resolve_format_ref(sim_k.format_ref)
    assert row.tiles_yx == (7, 7)
    for page, ty, tx, stream_id in decode_k_w1.certificates:
        assert page == 0
        assert 0 <= ty < row.tiles_yx[0]
        assert 0 <= tx < row.tiles_yx[1]
        assert stream_id == "main"


@pytest.mark.parametrize("shift, agrees", [(0, True), (1, False)])
def test_k_page_cells_are_anchored_to_the_printed_word_sites(
        sim_k, shift, agrees):
    row, geometry = row_and_geometry(sim_k)
    centre = k_page_cells(sim_k)
    assert not np.any((centre > GT_BAND_LOW) & (centre < GT_BAND_HIGH))
    page_cells = (centre < GT_INK_BELOW).astype(np.uint8)
    total, agree = k_word_site_agreement(row, geometry, page_cells, shift)
    assert total > 0
    if agrees:
        assert total == K_WORD_SITES_PER_PAGE
        assert agree == total
    else:
        assert agree < total


def test_k_sim_mints_zero_wrong_certificates(decode_k_w1, sim_k):
    page_cells = (k_page_cells(sim_k) < GT_INK_BELOW).astype(np.uint8)
    checks = audit_k_certificates(decode_k_w1, sim_k, page_cells)
    assert checks.n_total == decode_k_w1.certified
    checks.assert_clean()


def test_a_stepped_k_page_decodes_from_its_truth_file(
        sim_k_steps_reg31, sim_k, decode_root, tmp_path):
    """The stepped simulation end to end: steps-k-reg31 (`_h3_sims_steps`,
    one dot of every 31st cell dropped on both page axes, k = 3), whose
    empty schedule renders `sim_k` bit for bit, decoded at one worker with
    `--sawtooth`, the file written from its planted truth list on the
    survey's own regions (`_h3_steps_support.survey_regions`, the decode's
    intake and survey with no decode).  The file's fact stands in the
    snapshot and the run emits one `StepsMeasured`, carrying the file's
    lines; it verifies to the K sim's payload, every placement carries a
    print slice with k and a line on each axis, every certificate is the
    printed page's (D thins a cell's dots, never its bit), and it
    certifies `K_STEPPED_SERIAL_CERTIFICATES`.  The file is named by its
    content (`_h3_steps_support.content_named_truth_file`) and the decode is
    `_h3_steps_support.truth_file_decode`'s, cached: the sawtooth tool's
    decodes of the K page under its truth file (`test_seen_e2e`'s) read
    the same entry
    (since 2026-11-27; until then each ran its own uncached decode).

    A stepped EXCERPT (`make_steps(..., excerpt=True)`, 4 x 4 of the 49
    tiles) cannot be this case: its 16 tiles are fewer than the volume's
    K_SOURCE_SYMBOLS, so its close cannot verify (measured 2026-11-24: 16
    of 16 tiles certified, not verified, 9.4 s under --max-pages 1; without
    the bound the ladder ran past ten minutes and was stopped)."""
    path = _h3_steps_support.content_named_truth_file(sim_k_steps_reg31,
                                                      tmp_path)
    record = _h3_steps_support.truth_file_decode(sim_k_steps_reg31, path,
                                                 decode_root)
    assert record.exit_code == 0, record.stderr
    assert record.status == "verified"
    assert record.payload == sim_k.payload_data
    facts = snapshot.read(record.run_dir / snapshot.NAME)
    (profile,) = [fact for fact in facts
                  if isinstance(fact, data.CaptureSteps)]
    assert store_folds_steps.profiles_equal(
        profile, sawtooth_file.to_fact(sawtooth_file.read(path)))
    (event,) = [event for event in record.events
                if isinstance(event, data.StepsMeasured)]
    assert event.capture == sim_k_steps_reg31.tiff_sha256
    for axis in sawtooth_file.AXES:
        drawn, stored = getattr(event, axis), getattr(profile, axis)
        assert len(drawn.lines_yx) == len(stored.polylines) > 0
        assert drawn.line_sign == tuple(int(sign) for sign in stored.sign)
    placements = [fact for fact in facts if isinstance(fact, data.Placement)]
    assert placements
    for placement in placements:
        assert placement.print_steps and placement.print_steps[2] == 3
        assert all(axis[0].size for axis in placement.print_steps[:2])
    page_cells = (k_page_cells(sim_k) < GT_INK_BELOW).astype(np.uint8)
    checks = audit_k_certificates(record, sim_k, page_cells)
    assert checks.n_total == record.certified
    checks.assert_clean()
    print(f"steps-k-reg31 from its truth file: {record.certified} "
          f"certificates, {len(placements)} placements, the file "
          f"{len(profile.rows.polylines)} / {len(profile.cols.polylines)} "
          f"lines, {record.wall_s:.1f} s")
    _h3_support.assert_measured("stepped K serial certificates from a file",
                                record.certified,
                                K_STEPPED_SERIAL_CERTIFICATES)


def test_colour_sim_decode_is_verified_and_byte_exact(decode_color_w8,
                                                      sim_color):
    assert decode_color_w8.exit_code == 0
    assert decode_color_w8.status == "verified"
    assert decode_color_w8.out_exists
    assert decode_color_w8.payload == sim_color.payload_data
    _h3_support.assert_golden("recovered colour payload sha256",
                              decode_color_w8.payload_sha256,
                              _h3_sims.COLOR_PAYLOAD_SHA256)
    assert len(decode_color_w8.payload) == 20000
    assert "VERIFIED 20000 bytes" in decode_color_w8.stdout


def test_colour_sim_close_pins_the_exact_source_symbol_count(
        decode_color_w8):
    final = close_checks(decode_color_w8)[-1]
    assert final.status == "verified"
    _h3_support.assert_measured("colour close k_total", final.k_total,
                                COLOR_SOURCE_SYMBOLS)
    _h3_support.assert_measured("colour close metadata rank",
                                final.metadata_rank, COLOR_METADATA_RANK)
    assert COLOR_METADATA_RANK == metadata.METADATA_BITS
    assert final.certified == decode_color_w8.certified
    assert final.symbols_used == decode_color_w8.certified
    assert decode_color_w8.certified >= COLOR_SOURCE_SYMBOLS
    assert decode_color_w8.certified <= COLOR_TILE_DOMAIN * 3


def test_a_reused_decode_label_is_a_loud_harness_error(tmp_path):
    """The colour-lane 'regression' of 2026-08-31 was a silent label
    reuse: two decodes sharing one label hit the CLI overwrite guard
    100 seconds in.  The registry refuses the second claim before any
    decode starts."""
    _h3_fixture_build._claim_decode_label("claimed-once", tmp_path)
    with pytest.raises(RuntimeError, match="duplicate decode label"):
        _h3_fixture_build._claim_decode_label("claimed-once", tmp_path)
    _h3_fixture_build._claim_decode_label("claimed-once", tmp_path / "elsewhere")


def test_colour_sim_serial_close_solves_at_the_source_symbol_rank(
        sim_color, decode_root):
    _h3_support.skip_unless_oracle_sweeps(
        "the colour serial decode (~33 s, the only order-free source of "
        "an exact colour certificate count)")
    # Its own label: the conftest fixture decodes the same sim under
    # "color-w1" WITH --complete in the same session decode_root, and
    # the CLI's overwrite guard refuses the second run of a shared name.
    record = _h3_fixture_build._decode_once("color-w1-close", sim_color,
                                      decode_root, workers=1)
    assert record.exit_code == 0
    assert record.payload_sha256 == _h3_sims.COLOR_PAYLOAD_SHA256
    _h3_support.assert_measured("colour serial certificates",
                                record.certified, COLOR_SERIAL_CERTIFICATES)
    final = close_checks(record)[-1]
    _h3_support.assert_measured("colour serial close k_total", final.k_total,
                                COLOR_SOURCE_SYMBOLS)
    assert final.symbols_used == record.certified
    _h3_support.assert_measured("colour serial block rank",
                                final.blocks[0].rank, COLOR_SOURCE_SYMBOLS)


# Both serial job tables — this close's and the K serial run's — retired
# 2026-09-20 with the widened-matrix diet.  Each had been re-pinned for
# changes that were intended and left the payload byte-exact (the K one
# for the b8471fc re-key, this one four times over, and it stood
# known-red for a month behind the sweeps gate), which is what a churn
# tripwire nobody acts on looks like.  What the runs still pin is the
# yield and the close: certificates, source-symbol rank and payload sha.


# How far into PLACEMENT a run is when half its certificates have
# landed. Measured on this harness at workers 1 under --complete: the K
# sim reaches its median at 27.4% of its place jobs, climbing steadily
# (25% of certificates at 16.1%, everything by 53.2%). The colour sim
# reached its own at 95.2% before the 2026-08-30 assembly repricing,
# and the hard colour sim at 100.0% — every colour certificate waited
# for placement to be all but exhausted, because a newly placed
# window's FIRST colour evidence was priced as a head re-fit and queued
# behind cold placement. The bar is the K figure with headroom, not a
# threshold picked to pass: a colour lane in the same regime as the K
# lane clears it by a wide margin (10.6% measured after the fix), and a
# lane that starves again lands near 100.
CERTIFICATE_MEDIAN_PLACEMENT_BAR_PCT = 50.0


def certificate_median_placement_pct(events: tuple) -> float:
    jobs = [event for event in events if isinstance(event, data.JobDone)]
    n_place = sum(1 for job in jobs if job.plugin == "place")
    total = sum(job.n_certificates for job in jobs)
    assert total > 0 and n_place > 0
    seen_place = 0
    seen_certs = 0
    for job in jobs:
        if job.plugin == "place":
            seen_place += 1
        seen_certs += job.n_certificates
        if seen_certs * 2 >= total:
            return 100.0 * seen_place / n_place
    return 100.0


def test_colour_payload_work_does_not_wait_for_placement_to_be_exhausted(
        decode_color_w1):
    _h3_support.skip_unless_oracle_sweeps(
        "the colour serial full-domain decode (~2 min, the only "
        "order-free measurement of when colour certificates land)")
    record = decode_color_w1
    assert record.exit_code == 0
    assert record.payload_sha256 == _h3_sims.COLOR_PAYLOAD_SHA256
    median = certificate_median_placement_pct(record.events)
    assert median <= CERTIFICATE_MEDIAN_PLACEMENT_BAR_PCT, (
        f"half the colour certificates landed only after {median:.1f}% of "
        f"this run's placement: colour payload work is queued behind cold "
        f"placement again. A never-assembled window's first colour "
        f"evidence must price as assembly, not as a head re-fit")


@pytest.mark.parametrize("shift, agrees", [(0, True), (1, False)])
def test_colour_page_bits_are_anchored_to_the_printed_furniture(
        sim_color, shift, agrees):
    row, geometry = row_and_geometry(sim_color)
    page_bits = colour_page_bits(sim_color)
    assert page_bits.shape == (row.tiles_yx[0] * TILE,
                               row.tiles_yx[1] * TILE, COLOR_PLANES)
    total, agree = colour_furniture_agreement(row, geometry, page_bits, shift)
    assert total > 0
    if agrees:
        assert total == COLOR_TILE_DOMAIN * (COLOR_WORD_SITES
                                             + COLOR_DUST_SITES)
        assert agree == total
    else:
        assert agree < total


def test_colour_sim_mints_zero_wrong_certificates(decode_color_w8,
                                                  sim_color):
    page_bits = colour_page_bits(sim_color)
    checks, known_total, n_addresses = audit_colour_certificates(
        decode_color_w8, sim_color, page_bits)
    checks.assert_clean()
    assert n_addresses > 0
    assert n_addresses * COLOR_PLANES >= decode_color_w8.certified
    assert known_total == (
        n_addresses * COLOR_PLANES * (COLOR_WORD_SITES + COLOR_DUST_SITES)
        + decode_color_w8.certified * COLOR_PAYLOAD_CELLS)


def test_colour_tile_cell_budget_partitions_the_tile(sim_color):
    row, geometry = row_and_geometry(sim_color)
    assert row.n_sites == COLOR_WORD_SITES + COLOR_DUST_SITES
    assert row.n_dust == COLOR_DUST_SITES
    assert geometry.word_cells_yx.shape == (COLOR_WORD_SITES, 2)
    assert geometry.extra_cells_yx.shape == (COLOR_DUST_SITES, 2)
    assert row.payload_cells == COLOR_PAYLOAD_CELLS
    assert (COLOR_WORD_SITES + COLOR_DUST_SITES + COLOR_PAYLOAD_CELLS
            == TILE * TILE)
    occupied = np.concatenate((
        geometry.word_cells_yx[:, 0] * TILE + geometry.word_cells_yx[:, 1],
        geometry.extra_cells_yx[:, 0] * TILE + geometry.extra_cells_yx[:, 1],
        np.asarray(geometry.payload_flat, np.int64)))
    assert np.array_equal(np.sort(occupied), np.arange(TILE * TILE))


def test_run_dir_carries_the_declared_products(decode_k_w8, sim_k):
    for name in RUN_DIR_PRODUCTS:
        assert (decode_k_w8.run_dir / name).is_file(), name
    argv = (decode_k_w8.run_dir / "argv").read_text()
    assert argv.endswith("\n")
    jsonl = (decode_k_w8.run_dir / "events.jsonl").read_text()
    lines = [json.loads(line) for line in jsonl.splitlines()]
    assert lines[0]["type"] == "RunOpen"
    assert lines[-1]["type"] == "RunDone"
    assert len(lines) == len(decode_k_w8.events)
    assert (decode_k_w8.run_dir / "pane-page-0.png").read_bytes()[:8] == (
        b"\x89PNG\r\n\x1a\n")


def test_report_json_is_the_structured_witness_of_the_cli_line(decode_k_w8,
                                                               sim_k):
    assert decode_k_w8.out_exists
    assert "VERIFIED 6000 bytes" in decode_k_w8.stdout
    report = decode_k_w8.report
    assert report["run_done"]["status"] == "verified"
    assert report["run_done"]["n_bytes"] == 6000
    assert report["run_done"]["payload_sha256"] == _h3_sims.K_PAYLOAD_SHA256
    assert report["run_done"]["payload_sha256"] in decode_k_w8.stdout
    assert report["fold_errors"] == 0
    assert [capture["capture"] for capture in report["capture_facts"]] == [
        _h3_sims.K_TIFF_SHA256]
    assert report["capture_facts"][0]["dpi"] == 1200.0
    assert report["capture_facts"][0]["shape_yx"] == [3072, 3072]
    assert report["close"]["status"] == "verified"
    _h3_support.assert_measured("report close k_total",
                                report["close"]["k_total"],
                                K_SOURCE_SYMBOLS)


def test_diag_failure_cannot_change_the_run_outcome(decode_k_diag_broken,
                                                    decode_k_w8):
    record = decode_k_diag_broken
    assert record.report == {}
    assert not (record.run_dir / "report.json").is_file()
    assert not (record.run_dir / "events.jsonl").is_file()
    assert (record.run_dir / "argv").is_file()
    assert record.exit_code == decode_k_w8.exit_code == 0
    assert record.status == decode_k_w8.status == "verified"
    assert record.payload == decode_k_w8.payload
    assert record.payload_sha256 == _h3_sims.K_PAYLOAD_SHA256
    assert record.certified >= K_SERIAL_CERTIFICATES
