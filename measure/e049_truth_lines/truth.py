"""truth.py: the certified tile-planes of the snapshot, the check that a certificate's cells are the
ground truth's, and the truth mask of every variant.

A certificate fixes every printed cell of its tile and plane.  The receiver's own reader
(`holo.receiver.snapshot.read`) gives the certificates; the receiver's own function
(`plugins.field_tiers.certified_template`) gives a certified tile-plane's printed cells; both are
compared cell for cell with the lab's ground-truth array as the lab's `gt_cells` lays it out
([plane, cell row, cell column], 1 = toner).  Only when they agree is "truth on the certified
tile-planes" the ground truth with every other tile-plane made unknown (NaN).
"""
from __future__ import annotations

import pathlib
import time
from collections import Counter

import numpy as np

from measure.e049_truth_lines import inputs

TILE_CELLS: int = 64
PLANES: str = 'CMY'

#: The variants (README, "The variants"): which planes carry truth, and where.
#:   full      every tile of the plane;  certified  the plane's certified tiles only.
VARIANTS: dict[str, dict[str, object]] = {
    'V0': {'planes': 'CMY', 'where': 'full'},
    'V1': {'planes': 'CMY', 'where': 'certified'},
    'V2c': {'planes': 'C', 'where': 'certified'},
    'V2m': {'planes': 'M', 'where': 'certified'},
    'V2y': {'planes': 'Y', 'where': 'certified'},
    'V3c': {'planes': 'C', 'where': 'full'},
    'V3m': {'planes': 'M', 'where': 'full'},
    'V3y': {'planes': 'Y', 'where': 'full'},
    # V1's truth through v1.lock_tile as it stands (no NaN-aware places): what the lab's code does
    # with NaN planes, page-wide (README, "The harness")
    'V1asis': {'planes': 'CMY', 'where': 'certified', 'lock': 'v1'},
}


def certificates(snapshot_path: pathlib.Path = inputs.SNAPSHOT) -> dict[tuple[int, int, int, str], object]:
    """The snapshot's certificates keyed (page, ty, tx, stream) as the receiver keys them."""
    from holo.receiver import data, snapshot
    facts = snapshot.read(pathlib.Path(snapshot_path))
    return {(int(f.page), int(f.ty), int(f.tx), str(f.stream_id)): f
            for f in facts if isinstance(f, data.Certificate)}


def certified_mask(certs: dict[tuple[int, int, int, str], object], tiles_yx: tuple[int, int],
                   page: int = inputs.PAGE_INDEX) -> np.ndarray:
    """[3, tile rows, tile columns] bool: True where the snapshot certifies that tile-plane.
    A cmy8 certificate's stream is its plane (C, M, Y)."""
    mask = np.zeros((3, *tiles_yx), bool)
    for (pg, ty, tx, stream), _ in certs.items():
        if pg == page:
            mask[PLANES.index(stream), ty, tx] = True
    return mask


def equivalence(gt: np.ndarray, certs: dict[tuple[int, int, int, str], object],
                page: int = inputs.PAGE_INDEX) -> dict[str, object]:
    """Every certified tile-plane's printed cells from the receiver's certified_template, compared
    with the ground truth at [plane, ty*64:(ty+1)*64, tx*64:(tx+1)*64] (no flip, planes C, M, Y in
    the array's order).  Also, for the record, the same tile against the two other planes and
    against the tile flipped, so that the check shows it can fail."""
    from holo.receiver.format import identity
    from holo.receiver.plugins import field_tiers
    row = identity.resolve_format_ref(inputs.FORMAT_REF)
    geometry = identity.build_site_geometry(row)
    stream_names = [fact.stream_id for fact in row.streams]
    memo: dict = {}
    t0 = time.time()
    per_plane: dict[str, Counter] = {p: Counter() for p in PLANES}
    mismatched: list[list[object]] = []
    other_plane_min_diff: dict[str, int] = {p: 10 ** 9 for p in PLANES}
    flipped_min_diff: dict[str, int] = {p: 10 ** 9 for p in PLANES}
    no_template: list[list[object]] = []
    for (pg, ty, tx, stream) in sorted(certs):
        if pg != page:
            continue
        plane = PLANES.index(stream)
        template = field_tiers.certified_template(row, geometry, pg, (ty, tx), plane, certs, memo)
        if template is None:
            no_template.append([ty, tx, stream]); continue
        cells = np.asarray(template.page_cells_yx)
        bits = np.asarray(template.bits, np.uint8)
        truth = gt[plane, cells[:, 0], cells[:, 1]]
        n_diff = int((bits != truth).sum())
        per_plane[stream]['tile_planes'] += 1
        per_plane[stream]['cells'] += int(bits.size)
        per_plane[stream]['cells_differing'] += n_diff
        per_plane[stream]['tile_planes_identical'] += int(n_diff == 0)
        if n_diff:
            mismatched.append([ty, tx, stream, n_diff])
        block = gt[:, ty * TILE_CELLS:(ty + 1) * TILE_CELLS, tx * TILE_CELLS:(tx + 1) * TILE_CELLS]
        b2 = bits.reshape(TILE_CELLS, TILE_CELLS)
        for other in range(3):
            if other != plane:
                other_plane_min_diff[stream] = min(other_plane_min_diff[stream], int((b2 != block[other]).sum()))
        flipped_min_diff[stream] = min(flipped_min_diff[stream], int((b2 != block[plane][::-1, ::-1]).sum()))
    return dict(
        format=inputs.FORMAT_REF, page_index=page, streams_in_row_order=stream_names,
        function='holo.receiver.plugins.field_tiers.certified_template',
        reader='holo.receiver.snapshot.read',
        layout='ground truth [plane C,M,Y, cell row, cell column] (lab gt_cells); tile (ty, tx) = '
               'rows ty*64..ty*64+63, columns tx*64..tx*64+63; no flip',
        per_plane={p: dict(per_plane[p]) for p in PLANES},
        tile_planes_checked=int(sum(per_plane[p]['tile_planes'] for p in PLANES)),
        tile_planes_identical=int(sum(per_plane[p]['tile_planes_identical'] for p in PLANES)),
        mismatched=mismatched, no_template=no_template,
        control_fewest_cells_differing_against_another_plane=other_plane_min_diff,
        control_fewest_cells_differing_against_the_tile_turned_180=flipped_min_diff,
        identical=bool(not mismatched and not no_template),
        runtime_s=round(time.time() - t0, 1))


def variant_mask(name: str, certified: np.ndarray) -> np.ndarray:
    """[3, tile rows, tile columns] bool: the tile-planes whose truth the variant is given."""
    spec = VARIANTS[name]
    keep = np.zeros_like(certified)
    for plane in str(spec['planes']):
        k = PLANES.index(plane)
        keep[k] = True if spec['where'] == 'full' else certified[k]
    return keep


def masked_truth(gt: np.ndarray, keep: np.ndarray) -> np.ndarray:
    """The ground truth as float32 with every tile-plane outside `keep` set to NaN (unknown)."""
    out = gt.astype(np.float32)
    full = np.repeat(np.repeat(keep, TILE_CELLS, axis=1), TILE_CELLS, axis=2)[:, :gt.shape[1], :gt.shape[2]]
    out[~full] = np.nan
    return out


def coverage(certified: np.ndarray, tile_cols: range = range(10, 13)) -> dict[str, object]:
    """Certified tiles per plane on the page and, per tile column in `tile_cols`, per plane."""
    return dict(
        per_plane={p: int(certified[k].sum()) for k, p in enumerate(PLANES)},
        total=int(certified.sum()),
        tile_rows=int(certified.shape[1]), tile_cols=int(certified.shape[2]),
        per_tile_column={str(c): {p: int(certified[k, :, c].sum()) for k, p in enumerate(PLANES)}
                         for c in tile_cols},
        tiles_with_no_certified_plane=int((~certified.any(0)).sum()),
        tiles_by_certified_plane_count={str(n): int(v) for n, v in
                                        zip(*np.unique(certified.sum(0), return_counts=True))})
