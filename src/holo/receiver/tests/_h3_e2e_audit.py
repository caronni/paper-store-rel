"""The clean K and colour sims' shared pins and the auditors of a decode's certificates.

Moved here from `test_h3_e2e_sims` on 2026-11-27, where five other modules
(`test_h3_e2e_field_frame`, `test_h3_e2e_modes`, `test_h3_e2e_rotations`,
`test_h3_degraded_sim`, `test_h3_survey_pitch_fallback`) imported that test
module for them; since 2026-11-24 no test module imports another.  Values
and bodies are unchanged.

THE PINS.  K_SERIAL_CERTIFICATES, K_METADATA_RANK and COLOR_SOURCE_SYMBOLS
are measured pins: their values are dated in `test_h3_e2e_sims`'s PIN
LEDGER, where `assert_measured` reads them, and K_METADATA_RANK is also
read by `assert_measured` in `test_h3_e2e_modes` (its ledger names this
module).  The colour tile's cell budget (COLOR_WORD_SITES,
COLOR_DUST_SITES, COLOR_PAYLOAD_CELLS, COLOR_PLANES, COLOR_TILE_DOMAIN),
the tile side TILE and the K truth threshold GT_INK_BELOW are constants of
the sims' format rows and render.

THE AUDITORS re-project every certificate of a decode onto the printed
page's truth: `k_page_cells` reads the K sim's tiff at cell centres,
`colour_page_bits` the colour sim's emitted ground truth, and
`audit_k_certificates` / `audit_colour_certificates` return the
`_h3_support.Checks` of each certified tile against them.

Importing this module registers nothing: it holds no fixture and no test.
"""
from __future__ import annotations

import numpy as np

from holo.receiver.format import identity
from holo.receiver.plugins import color_region, tiles
from holo.receiver.tests import _h3_fixture_build, _h3_sims, _h3_support

TILE = 64

K_SERIAL_CERTIFICATES = 48
K_METADATA_RANK = 24

COLOR_SOURCE_SYMBOLS = 78
COLOR_WORD_SITES = 100
COLOR_DUST_SITES = 20
COLOR_PAYLOAD_CELLS = 3976
COLOR_PLANES = 3
COLOR_TILE_DOMAIN = 100

GT_INK_BELOW = 140.0


def row_and_geometry(capture: _h3_sims.SimCapture
                     ) -> tuple[identity.FormatRow, identity.SiteGeometry]:
    row = identity.resolve_format_ref(capture.format_ref)
    return row, identity.build_site_geometry(row)


def k_page_cells(capture: _h3_sims.SimCapture) -> np.ndarray:
    import tifffile

    row = identity.resolve_format_ref(capture.format_ref)
    image = np.asarray(tifffile.imread(capture.tiff), dtype=np.float32)
    cell_px = int(row.pitch_in * capture.dpi)
    border_px = _h3_sims.K_BORDER_DOTS * _h3_sims.UPSAMPLE
    cells_y = row.tiles_yx[0] * TILE
    cells_x = row.tiles_yx[1] * TILE
    crop = image[border_px:border_px + cells_y * cell_px,
                 border_px:border_px + cells_x * cell_px]
    blocks = crop.reshape(cells_y, cell_px, cells_x, cell_px)
    half = cell_px // 2
    centre = blocks[:, half - 1:half + 1, :, half - 1:half + 1]
    return centre.mean(axis=(1, 3))


def colour_page_bits(capture: _h3_sims.SimCapture) -> np.ndarray:
    row = identity.resolve_format_ref(capture.format_ref)
    planes = np.unpackbits(_h3_sims.load_emit_gt(capture), axis=-1)
    cells_y = row.tiles_yx[0] * TILE
    cells_x = row.tiles_yx[1] * TILE
    step = planes.shape[1] // cells_y
    off = step // 2
    cells = planes[:, off::step, off::step][:, :cells_y, :cells_x]
    return np.ascontiguousarray(np.moveaxis(cells, 0, -1))


def audit_k_certificates(record: _h3_fixture_build.DecodeRecord,
                         capture: _h3_sims.SimCapture,
                         page_cells: np.ndarray) -> _h3_support.Checks:
    row, geometry = row_and_geometry(capture)
    checks = _h3_support.Checks(
        f"{record.label}: certified K tiles re-projected onto the page")
    for key in sorted(record.certificates):
        page, ty, tx, _stream_id = key
        field = tiles.printed_cells_for(
            row, geometry, page, ty, tx, record.certificates[key].user_bits)
        printed = page_cells[ty * TILE:(ty + 1) * TILE,
                             tx * TILE:(tx + 1) * TILE]
        checks.check(f"tile {key}", bool(np.array_equal(field, printed)),
                     f"{int(np.count_nonzero(field != printed))} of "
                     f"{field.size} cells differ from the printed page")
    return checks


def audit_colour_certificates(record: _h3_fixture_build.DecodeRecord,
                              capture: _h3_sims.SimCapture,
                              page_bits: np.ndarray
                              ) -> tuple[_h3_support.Checks, int, int]:
    row, geometry = row_and_geometry(capture)
    checks = _h3_support.Checks(
        f"{record.label}: certified colour tiles re-projected onto the page")
    addresses = sorted({key[:3] for key in record.certificates})
    known_total = 0
    for page, ty, tx in addresses:
        projection = color_region.certified_projection(
            row, geometry, page, ty, tx, record.certificates)
        assert projection is not None
        bits, known = projection
        printed = page_bits[ty * TILE:(ty + 1) * TILE,
                            tx * TILE:(tx + 1) * TILE]
        wrong = int(np.count_nonzero((bits != printed) & known))
        n_streams = sum(
            1 for stream in row.streams
            if (page, ty, tx, stream.stream_id) in record.certificates)
        expected_known = (
            COLOR_PLANES * (COLOR_WORD_SITES + COLOR_DUST_SITES)
            + row.payload_cells * n_streams)
        checks.check(f"tile ({page},{ty},{tx}) zero wrong", wrong == 0,
                     f"{wrong} known component bits disagree with the page")
        checks.equal(f"tile ({page},{ty},{tx}) known component bits",
                     int(np.count_nonzero(known)), expected_known)
        known_total += int(np.count_nonzero(known))
    return checks, known_total, len(addresses)
