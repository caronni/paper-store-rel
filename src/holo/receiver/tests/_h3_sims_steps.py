"""The STEPPED stimuli (STEP-TERMS-PLAN section 8): the print's dropped and
repeated dot lines, D, and the scanner's lossy and doubling joints, S, laid
on the clean emits of four bases, with a version-2 line list beside every
render.

Split beside ``_h3_sims_field`` on its pattern: the base sims, the renderers
and the render constants stay in ``_h3_sims`` (and ``_h3_sims_cmy``,
``_h3_sims_p_axis``), which this module reads and which never read this one.
The terms as data and the line lists (`line_list`, `confetti_platen`) live
in ``_h3_sims_steps_lists``, split out at the 1000-line cap (2026-11-21):
it renders nothing, and this module lays its terms on the renders and
re-exports what the tests read here.  ``_h3_fixture_build._cache_key``
hashes both modules' sources with the other stimulus modules.

The model is the plan's section 1.  D, along each PAGE axis, a sorted list of
lines: the index t of the cell a line changed, its size d in dots and its sign
s (+1 a dropped line, the cell keeps k - d of its k dots; -1 a repeated one,
the cell holds k + d).  It is laid on ALL planes of the clean coverage, in
dot units, before the render (`step_coverage`); a cell is a solid k x k block
(`holo.gen.compose.cells_to_dots`), so which of its dot rows is deleted or
repeated does not change the dots.  S, along each SCAN axis of the capture, a
sorted list of joints: the first px after the band in the turned render
before any joint, X, and a signed size l in px (+ lost, - doubled); a lossy
joint deletes the px [X - l, X), a doubling one reads [X - |l|, X) twice as
a block (two sensor segments seeing one strip), so a px x >= X lands at
x - l and the plan's S(x) = - sum{l_j : X_j <= x} holds on the px that
survive.  S is laid on the rendered image AFTER the quarter turn
(`apply_joints`): `_h3_sims.rotated_capture` turns a rot0 TIFF, so joints
laid before the turn would turn with the page.  The sims move whole px only.

The ground truth is the clean page's: the payload and the emit's
``page000_gt.npy`` are the base's own frozen artefacts (K carries no emit, as
`_h3_sims.capture_k`).  The line list (`line_list`) is the lab's version-2
form (measure/e049_blind_steps/README.md, "The line list") in the captured
image's px, a line at the END of its changed cell in scan order, the joints
on the scan columns in `joints` as the lab's lists carry them and those on
the scan rows in `row_joints`; `_conventions` spells every key.

THE MATRIX.  Four bases: K (`c3-k-r0550@7x7`, k = 3, 1200 dpi, 2 px a dot,
the K sim's 7 x 7 tiles), colour (`c3-cmy8-r0550x0550x0547@10x10`, k = 3,
1200 dpi, 2 px), P (`c2-cmy8-r0550-p300@10x10`, k = 2, 1200 dpi, 2 px) and C2
(`c2-cmy-r0775x0700@10x10`, k = 2, 2400 dpi, 4 px, the c2 page's measured
mix, plane offsets and 3 px dot gain).  Joints are 2 px at 1200 dpi and 3 px
at 2400 (the plan: about 3.0 to 3.7 px measured at 2400, whole px only); on P
a 2 px joint IS half its 4 px cell, so P's joints are the k = 2 half-cell case
(the ambiguous sign); K carries one 3 px joint, half its 6 px cell, for
k = 3.  On the c3 bases at 1200 dpi a 2 px joint is exactly one dot.

| fixture | base | rot | D (page rows / page cols) | S (scan rows / scan cols) | exercises |
|---|---|---|---|---|---|
| steps-k-reg31 | K | 0 | period 31 from 17, loss 1 / period 31 from 9, loss 1 | - / - | regular D on both axes, D alone (k = 3) |
| steps-k-irr-d2 | K | 0 | gaps 16-34, loss, every third line d = 2 / - | - / - | irregular, one axis only, d = 2 |
| steps-k-gain-mixed | K | 0 | period 29 from 13, gain 1 / gaps 16-34, loss or gain by a draw | - / - | repeated lines, a loss and a gain on one axis |
| steps-k-joints | K | 0 | - / - | aperiodic 300-700 px, doubling 2 px, the fourth a 3 px loss (half a cell) / comb 500 px from 250, loss 2 px | S alone, comb and aperiodic, both signs, both axes, the half-cell joint (k = 3) |
| steps-color-ds-rot1 | colour | 1 | period 31 from 11, loss 1 / gaps 16-34, loss, the 5th and 12th d = 2 | comb 900 px from 400, doubling 2 px / aperiodic 400-900 px, loss 2 px | D and S, S after the turn, d = 2 (k = 3) |
| steps-color-confetti | colour | scraps | the same D as steps-color-ds-rot1 | - / - | scraps cut on the stepped tile boundaries, each turned (k = 3) |
| steps-p-reg31 | P | 0 | period 31 from 17, loss 1 / period 31 from 10, loss 1 | - / - | regular D, D alone, the dot line half a cell (k = 2) |
| steps-p-irr-gain | P | 0 | gaps 16-34, loss / period 37 from 21, gain 1 | - / - | irregular, repeated lines (k = 2) |
| steps-p-mixed-1axis | P | 0 | - / gaps 16-34, loss or gain by a draw | - / - | one axis only, a loss and a gain on one axis (k = 2) |
| steps-p-joints-half | P | 0 | - / - | aperiodic 300-700 px, doubling 2 px / comb 700 px from 333, loss 2 px | S alone, comb and aperiodic, both signs, both axes, every joint half a cell (k = 2) |
| steps-p-confetti | P | scraps | the same D as steps-p-reg31 | - / - | scraps cut on the stepped tile boundaries (k = 2) |
| steps-c2-ds-rot3 | C2 | 3 | gaps 16-34, loss / period 31 from 5, loss 1 | comb 1100 px from 600, doubling 3 px / aperiodic 700-1500 px, loss 3 px | D and S at 2400 dpi, S after the turn (k = 2) |
| steps-k-reg31-tilt | K | 0, tilted | as steps-k-reg31 | - / - | the sheet tilted: the planted lines diagonal in the scan frame, D alone (k = 3) |
| steps-p-reg31-tilt | P | 0, tilted | as steps-p-reg31 | - / - | the same at k = 2 |
| steps-color-ds-rot1-tilt | colour | 1, tilted | as steps-color-ds-rot1 | as steps-color-ds-rot1, laid after the tilt | D and S on a tilted sheet, d = 2 (k = 3) |

The period 31 is not this print's 23.5 cells (one dot in 47 with k = 2), is
prime and so coprime with the 64-cell tile (a line falls at another place
in every tile), and gives about 20 lines an axis on a 640-cell page and
14 on K's 448.  The combs' periods (500, 700, 900, 1100 px) are not 1728 px
nor a divisor of it.  Renders: ten (four on K, one colour, four on P, one C2);
the two S-only fixtures take the clean render, each confetti platen
cuts its sibling's D render before the turn and before any joint, and each
tilted fixture turns its twin's render.

THE EXCERPTS (the owner's answer of 2026-11-24, docs/reviews/step-terms-
tests-2026-11-24/PLAN.md section 8: the slow lane reads the smallest render
per fixture class that still holds a schedule under the gate):
`make_steps(..., excerpt=True)` cuts a base's clean page to its top-left
`EXCERPT_TILES` tiles before D and lays every fixture of the base on that
page as on the whole one, into its own group (`group_dirname`), frozen
apart (`EXCERPT_SHA256`); the whole groups and their artefacts are
untouched by it.

THE TILT (STEP-TERMS-PLAN section 8): at zero tilt a scan-frame line and a
lattice-frame line coincide, as in no real scan.  A tilted fixture takes its
twin's (`tilt_of`) D render and quarter turn, tilts it by `tilt_mrad`
(`tilt_image`) and lays the twin's S after the tilt.  Its lines are
polylines in the capture's px (`_tilted_points`), the END tilted with the
page and carried through S; the joints are listed as untilted; the
`page_affine_cells_to_px` is tilted.
"""
from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from ._h3_sims import (
    COLOR_BORDER_DOTS, COLOR_EMIT_DIRNAME, COLOR_FORMAT_REF, COLOR_GT_NAME,
    COLOR_GT_SHA256, COLOR_PAYLOAD_BYTES, COLOR_PAYLOAD_NAME,
    COLOR_PAYLOAD_SHA256, COLOR_PAYLOAD_TAG, COLOR_SOURCE_FRACTION,
    COLOR_TIFF_SHA256, DPI, K_BLUR_SIGMA_PX, K_BORDER_DOTS, K_FORMAT_REF,
    K_INK_LEVEL, K_PAPER_LEVEL, K_PAYLOAD_BYTES, K_PAYLOAD_NAME,
    K_PAYLOAD_SHA256, K_PAYLOAD_TAG, K_SOURCE_FRACTION, K_TIFF_SHA256,
    UPSAMPLE, SimCapture, _guard_outdir, _page_coverage, _render_coverage,
    det_bytes, sha256_file)
from ._h3_sims_cmy import (
    CMY_C2_DPI, CMY_C2_EMIT_DIRNAME, CMY_C2_FORMAT_REF, CMY_C2_GT_NAME,
    CMY_C2_GT_SHA256, CMY_C2_PAYLOAD_BYTES, CMY_C2_PAYLOAD_NAME,
    CMY_C2_PAYLOAD_SHA256, CMY_C2_PX_PER_DOT, CMY_C2_TIFF_SHA256,
    _emit_cmy_c2, _render_c2, cmy_c2_channel)
from ._h3_sims_p_axis import (
    P_AXIS_EMIT_DIRNAME, P_AXIS_FORMAT_REF, P_AXIS_GT_NAME, P_AXIS_GT_SHA256,
    P_AXIS_PAYLOAD_BYTES, P_AXIS_PAYLOAD_NAME, P_AXIS_PAYLOAD_SHA256,
    P_AXIS_PAYLOAD_TAG, P_AXIS_SOURCE_FRACTION, P_AXIS_TIFF_SHA256)
# The terms and the lists; TILE_CELLS, `_turn_axis` and `joint_counts` only
# re-exported, as the tests read them through this module.
from ._h3_sims_steps_lists import (
    TILE_CELLS, DotLine, Joint, PrintSteps, ScanJoints, _turn_axis,
    confetti_platen, dot_counts, joint_counts, joint_index, line_list)

SOURCE_DIGEST = hashlib.sha256(
    Path(__file__).resolve().read_bytes()).hexdigest()

LINES_SUFFIX = ".lines.json"


# -------------------------------------------- the terms laid on a render
def step_coverage(coverage: np.ndarray, steps: PrintSteps,
                  k: int) -> np.ndarray:
    """D laid on every plane of a dot array (..., H, W): the empty schedule
    returns `coverage` itself, so a stepped render of it IS today's."""
    if steps.empty:
        return coverage
    out = coverage
    for axis, lines in ((-2, steps.rows), (-1, steps.cols)):
        if lines:
            out = np.repeat(out, dot_counts(out.shape[axis], lines, k),
                            axis=axis)
    return out


def apply_joints(image: np.ndarray, joints: ScanJoints) -> np.ndarray:
    """S laid on a rendered capture (H, W[, C]): whole px rows and columns
    deleted or repeated; the empty set returns `image` itself."""
    if joints.empty:
        return image
    out = image
    for axis, row in ((0, joints.rows), (1, joints.cols)):
        if row:
            out = np.take(out, joint_index(out.shape[axis], row), axis=axis)
    return np.ascontiguousarray(out)


# -------------------------------------------------------------- the tilt
#: A tilted fixture's sheet tilt, mrad: the smaller of the two rotated real
#: pages the study names ("pages rotated 4.5 and 15 mrad": scratch/typed-
#: 11-11/dots-2400/panel-state/DIGEST.md, Problem 2).
TILT_MRAD = 4.5


def tilt_image(image: np.ndarray, tilt_mrad: float) -> np.ndarray:
    """`image` (H, W[, 3]) turned by `tilt_mrad` about its centre px c, its
    shape and dtype kept, by `holo.qualification.scrap_scan`'s rotation and
    bilinear sampling (`_coordinates`, `_sample_source`), the tree's routine
    that turns a scrap by any angle, on the image padded with its own edge
    px so that no px samples outside it.  A point q lands at c + R (q - c),
    R = [[cos, sin], [-sin, cos]] on (y, x): rows run down to the right."""
    from holo.qualification.scrap_scan import (ScrapPlan, _coordinates,
                                               _sample_source)

    height, width = int(image.shape[0]), int(image.shape[1])
    pad = int(np.ceil(abs(tilt_mrad) * 1e-3 * (height + width))) + 2
    padded = np.pad(image, ((pad, pad), (pad, pad))
                    + ((0, 0),) * (image.ndim - 2), mode="edge")
    plan = ScrapPlan((pad, pad, height, width),
                     ((height - 1) / 2, (width - 1) / 2),
                     math.degrees(tilt_mrad * 1e-3), (), (0.0, 0.0), 0.0,
                     None, None, None, False)
    return np.ascontiguousarray(_sample_source(
        padded, plan, *_coordinates(plan, 0, height, 0, width)))


# ------------------------------------------------------- schedules, drawn
def regular_lines(period: int, first: int, n_cells: int, dots: int = 1,
                  sign: int = 1) -> tuple[DotLine, ...]:
    return tuple(DotLine(int(c), dots, sign)
                 for c in range(first, n_cells - 1, period))


def irregular_lines(seed: int, first: int, n_cells: int,
                    gaps: tuple[int, int] = (16, 34),
                    dots: Callable[[int], int] = lambda i: 1,
                    signs: str = "loss") -> tuple[DotLine, ...]:
    """Lines at seeded gaps drawn from `gaps` (inclusive); `signs` "loss",
    "gain" or "mixed" (a seeded draw per line)."""
    rng = np.random.default_rng(seed)
    out, cell, index = [], first, 0
    while cell < n_cells - 1:
        sign = {"loss": 1, "gain": -1}.get(signs)
        if sign is None:
            sign = int(rng.choice((1, -1)))
        out.append(DotLine(cell, dots(index), sign))
        cell += int(rng.integers(gaps[0], gaps[1] + 1))
        index += 1
    return tuple(out)


@dataclass(frozen=True)
class Comb:
    """Joints every `period_px` from `first_px`, all of `size_px`."""
    period_px: int
    first_px: int
    size_px: int

    def joints(self, n_px: int) -> tuple[Joint, ...]:
        stop = n_px - abs(self.size_px) - 1
        return tuple(Joint(int(x), self.size_px)
                     for x in range(self.first_px, stop, self.period_px))


@dataclass(frozen=True)
class Aperiodic:
    """Joints at seeded gaps from `gaps_px` (inclusive) from `first_px`, of
    `size_px` but where `override` names (index, size)."""
    seed: int
    gaps_px: tuple[int, int]
    first_px: int
    size_px: int
    override: tuple[tuple[int, int], ...] = ()

    def joints(self, n_px: int) -> tuple[Joint, ...]:
        rng = np.random.default_rng(self.seed)
        sizes = dict(self.override)
        out, x, index = [], self.first_px, 0
        while x < n_px - 8:
            out.append(Joint(int(x), int(sizes.get(index, self.size_px))))
            x += int(rng.integers(self.gaps_px[0], self.gaps_px[1] + 1))
            index += 1
        return tuple(out)


JointSpec = Comb | Aperiodic | None


# ------------------------------------------------------------- the bases
@dataclass(frozen=True)
class StepBase:
    """One clean base: its format, scale, payload and frozen clean render."""
    name: str
    format_ref: str
    dpi: float
    k: int
    px_per_dot: int
    border_dots: int
    payload_name: str
    payload_sha256: str
    payload_bytes: int
    emit_dirname: str | None
    gt_name: str | None
    gt_sha256: str | None
    clean_tiff_sha256: str


BASE_K = StepBase("k", K_FORMAT_REF, DPI, 3, UPSAMPLE, K_BORDER_DOTS,
                  K_PAYLOAD_NAME, K_PAYLOAD_SHA256, K_PAYLOAD_BYTES,
                  None, None, None, K_TIFF_SHA256)
BASE_COLOR = StepBase("color", COLOR_FORMAT_REF, DPI, 3, UPSAMPLE,
                      COLOR_BORDER_DOTS, COLOR_PAYLOAD_NAME,
                      COLOR_PAYLOAD_SHA256, COLOR_PAYLOAD_BYTES,
                      COLOR_EMIT_DIRNAME, COLOR_GT_NAME, COLOR_GT_SHA256,
                      COLOR_TIFF_SHA256)
BASE_P = StepBase("p", P_AXIS_FORMAT_REF, DPI, 2, UPSAMPLE,
                  COLOR_BORDER_DOTS, P_AXIS_PAYLOAD_NAME,
                  P_AXIS_PAYLOAD_SHA256, P_AXIS_PAYLOAD_BYTES,
                  P_AXIS_EMIT_DIRNAME, P_AXIS_GT_NAME, P_AXIS_GT_SHA256,
                  P_AXIS_TIFF_SHA256)
BASE_C2 = StepBase("c2", CMY_C2_FORMAT_REF, CMY_C2_DPI, 2, CMY_C2_PX_PER_DOT,
                   COLOR_BORDER_DOTS, CMY_C2_PAYLOAD_NAME,
                   CMY_C2_PAYLOAD_SHA256, CMY_C2_PAYLOAD_BYTES,
                   CMY_C2_EMIT_DIRNAME, CMY_C2_GT_NAME, CMY_C2_GT_SHA256,
                   CMY_C2_TIFF_SHA256)
BASES: dict[str, StepBase] = {b.name: b for b in (BASE_K, BASE_COLOR, BASE_P,
                                                  BASE_C2)}


def k_page_dots(outdir: Path) -> np.ndarray:
    """The K sim's page as dots, composed as `_h3_sims.make_k` composes it
    (which keeps no emit), its payload written beside."""
    from holo.core import fountain
    from holo.format.resolve import resolve_format_ref
    from holo.gen.compose import cells_to_dots, compose_page_cells
    from holo.gen.emit import METADATA_VERSION, source_packed_for
    from holo.gen.plan import plan_volume

    spec = resolve_format_ref(K_FORMAT_REF)
    payload = det_bytes(K_PAYLOAD_TAG, K_PAYLOAD_BYTES)
    plan = plan_volume(spec, len(payload), K_SOURCE_FRACTION)
    source = source_packed_for(payload, plan)
    code = fountain.VolumeCode(plan.k_total, plan.symbol_bits, spec.seed,
                               tiles_per_page=spec.tiles_per_page)
    esis = np.arange(spec.tiles_per_page, dtype=np.int64)
    cells = compose_page_cells(spec, 0, code.encode_symbols(source, esis),
                               plan.k_total, version=METADATA_VERSION)
    (Path(outdir) / K_PAYLOAD_NAME).write_bytes(payload)
    return cells_to_dots(cells, spec.cell_dots)


def render_k_dots(dots: np.ndarray) -> np.ndarray:
    """`_h3_sims.make_k`'s render of a dot page: ink and paper levels, the
    border, the upsampling and the blur, step for step."""
    from scipy import ndimage

    border = K_BORDER_DOTS
    height, width = dots.shape
    canvas = np.full((height + 2 * border, width + 2 * border),
                     K_PAPER_LEVEL, np.uint8)
    canvas[border:border + height, border:border + width] = np.where(
        dots != 0, K_INK_LEVEL, K_PAPER_LEVEL)
    up = np.repeat(np.repeat(canvas, UPSAMPLE, axis=0), UPSAMPLE, axis=1)
    blurred = ndimage.gaussian_filter(up.astype(np.float32), K_BLUR_SIGMA_PX)
    return np.round(np.clip(blurred, 0, 255)).astype(np.uint8)


def _emit_page(outdir: Path, format_ref: str, tag: bytes, size: int,
               fraction: float, emit_dirname: str,
               payload_name: str) -> np.ndarray:
    import shutil

    from holo.format.resolve import resolve_format_ref
    from holo.gen.emit import emit_volume

    spec = resolve_format_ref(format_ref)
    payload = det_bytes(tag, size)
    emit_dir = Path(outdir) / emit_dirname
    if emit_dir.is_dir():
        shutil.rmtree(emit_dir)
    volume = emit_volume(spec, payload, fraction, emit_dir)
    if volume.plan.n_pages != 1:
        raise RuntimeError(f"{format_ref} planned {volume.plan.n_pages} "
                           f"pages, not 1")
    (Path(outdir) / payload_name).write_bytes(payload)
    return _page_coverage(emit_dir, spec)


def clean_coverage(base: StepBase, outdir: Path) -> np.ndarray:
    """The base's clean page in dots (K: (H, W); colour planes: (3, H, W)),
    its emit and payload written into `outdir` as the base sim writes them."""
    outdir = Path(outdir)
    if base is BASE_K:
        return k_page_dots(outdir)
    if base is BASE_COLOR:
        return _emit_page(outdir, COLOR_FORMAT_REF, COLOR_PAYLOAD_TAG,
                          COLOR_PAYLOAD_BYTES, COLOR_SOURCE_FRACTION,
                          COLOR_EMIT_DIRNAME, COLOR_PAYLOAD_NAME)
    if base is BASE_P:
        return _emit_page(outdir, P_AXIS_FORMAT_REF, P_AXIS_PAYLOAD_TAG,
                          P_AXIS_PAYLOAD_BYTES, P_AXIS_SOURCE_FRACTION,
                          P_AXIS_EMIT_DIRNAME, P_AXIS_PAYLOAD_NAME)
    if base is BASE_C2:
        return _emit_cmy_c2(outdir)[1]
    raise ValueError(f"unknown base {base.name!r}")


def render_base(base: StepBase, coverage: np.ndarray) -> np.ndarray:
    """The base sim's own render of a (stepped) page: the same call with the
    same arguments its builder makes, so an empty schedule is its bytes."""
    if base is BASE_K:
        return render_k_dots(coverage)
    if base is BASE_C2:
        return _render_c2(coverage, cmy_c2_channel())
    if base in (BASE_COLOR, BASE_P):
        return _render_coverage(coverage, COLOR_BORDER_DOTS)
    raise ValueError(f"unknown base {base.name!r}")


def render_stepped(base: StepBase, coverage: np.ndarray,
                   steps: PrintSteps) -> np.ndarray:
    """D on the clean page, then the base's render (rot0, before S)."""
    return render_base(base, step_coverage(coverage, steps, base.k))


def capture_image(rot0: np.ndarray, rot_k: int, joints: ScanJoints,
                  tilt_mrad: float = 0.0) -> np.ndarray:
    """The quarter turn, the sheet's tilt (`tilt_image`; none at 0), then
    S on the scan axes of the turned image."""
    turned = np.ascontiguousarray(np.rot90(rot0, rot_k, axes=(0, 1)))
    if tilt_mrad:
        turned = tilt_image(turned, tilt_mrad)
    return apply_joints(turned, joints)



# ------------------------------------------------------------ the matrix
@dataclass(frozen=True)
class StepFixture:
    name: str
    base: str
    steps: Callable[[int, int], PrintSteps]
    rot_k: int = 0
    joint_rows: JointSpec = None
    joint_cols: JointSpec = None
    confetti_of: str | None = None
    exercises: str = ""
    tilt_mrad: float = 0.0
    tilt_of: str | None = None

    @property
    def tiff_name(self) -> str:
        dpi = int(BASES[self.base].dpi)
        return f"sim-{self.name}-{dpi}dpi.tiff"

    @property
    def lines_name(self) -> str:
        return self.tiff_name[:-len(".tiff")] + LINES_SUFFIX

    def joints_for(self, shape_hw: tuple[int, int]) -> ScanJoints:
        return ScanJoints(
            rows=self.joint_rows.joints(shape_hw[0]) if self.joint_rows
            else (),
            cols=self.joint_cols.joints(shape_hw[1]) if self.joint_cols
            else ())


#: Seeds of the drawn schedules, chosen 2026-11-21 for this module: any
#: value, fixed so that every fixture is frozen.
(SEED_K_IRR, SEED_K_MIXED, SEED_K_JOINTS, SEED_COLOR_IRR, SEED_COLOR_JOINTS,
 SEED_P_IRR, SEED_P_MIXED, SEED_P_JOINTS, SEED_C2_IRR,
 SEED_C2_JOINTS) = range(2026112101, 2026112111)
#: The irregular gaps: page 7's eleven irregular row gaps run 16 to 34
#: cells (STEP-TERMS-PLAN section 1; the lab's spacing tables).
IRREGULAR_GAPS = (16, 34)
#: The regular period, 31 cells: see the module docstring.
PERIOD = 31


def _color_ds(h: int, w: int) -> PrintSteps:
    return PrintSteps(rows=regular_lines(PERIOD, 11, h),
                      cols=irregular_lines(
                          SEED_COLOR_IRR, 14, w, IRREGULAR_GAPS,
                          dots=lambda i: 2 if i in (4, 11) else 1))


def _p_reg31(h: int, w: int) -> PrintSteps:
    # cols from 10, not K's 9: 9 + 31 * 10 = 319 ends on the confetti cut
    return PrintSteps(rows=regular_lines(PERIOD, 17, h),
                      cols=regular_lines(PERIOD, 10, w))


FIXTURES: tuple[StepFixture, ...] = (
    StepFixture("steps-k-reg31", "k", lambda h, w: PrintSteps(
        rows=regular_lines(PERIOD, 17, h), cols=regular_lines(PERIOD, 9, w)),
                exercises="regular D on both axes, D alone (k = 3)"),
    StepFixture("steps-k-irr-d2", "k", lambda h, w: PrintSteps(
        rows=irregular_lines(SEED_K_IRR, 12, h, IRREGULAR_GAPS,
                             dots=lambda i: 2 if i % 3 == 2 else 1)),
                exercises="irregular, one axis only, d = 2"),
    StepFixture("steps-k-gain-mixed", "k", lambda h, w: PrintSteps(
        rows=regular_lines(29, 13, h, sign=-1),
        cols=irregular_lines(SEED_K_MIXED, 10, w, IRREGULAR_GAPS,
                             signs="mixed")),
                exercises="repeated lines; a loss and a gain on one axis"),
    StepFixture("steps-k-joints", "k", lambda h, w: PrintSteps(),
                joint_rows=Aperiodic(SEED_K_JOINTS, (300, 700), 200, -2,
                                     override=((3, 3),)),
                joint_cols=Comb(500, 250, 2),
                exercises="S alone; comb and aperiodic; both signs and axes;"
                          " the half-cell joint (k = 3)"),
    StepFixture("steps-color-ds-rot1", "color", _color_ds, rot_k=1,
                joint_rows=Comb(900, 400, -2),
                joint_cols=Aperiodic(SEED_COLOR_JOINTS, (400, 900), 300, 2),
                exercises="D and S, S after the turn, d = 2 (k = 3)"),
    StepFixture("steps-color-confetti", "color", _color_ds,
                confetti_of="steps-color-ds-rot1",
                exercises="scraps cut on the stepped tile boundaries"),
    StepFixture("steps-p-reg31", "p", _p_reg31,
                exercises="regular D, D alone, a dot line half a cell"),
    StepFixture("steps-p-irr-gain", "p", lambda h, w: PrintSteps(
        rows=irregular_lines(SEED_P_IRR, 15, h, IRREGULAR_GAPS),
        cols=regular_lines(37, 21, w, sign=-1)),
                exercises="irregular; repeated lines (k = 2)"),
    StepFixture("steps-p-mixed-1axis", "p", lambda h, w: PrintSteps(
        cols=irregular_lines(SEED_P_MIXED, 8, w, IRREGULAR_GAPS,
                             signs="mixed")),
                exercises="one axis only; a loss and a gain on one axis"),
    StepFixture("steps-p-joints-half", "p", lambda h, w: PrintSteps(),
                joint_rows=Aperiodic(SEED_P_JOINTS, (300, 700), 210, -2),
                joint_cols=Comb(700, 333, 2),
                exercises="S alone; comb and aperiodic; both signs and axes;"
                          " every joint half a cell (k = 2)"),
    StepFixture("steps-p-confetti", "p", _p_reg31,
                confetti_of="steps-p-reg31",
                exercises="scraps cut on the stepped tile boundaries"),
    StepFixture("steps-c2-ds-rot3", "c2", lambda h, w: PrintSteps(
        rows=irregular_lines(SEED_C2_IRR, 19, h, IRREGULAR_GAPS),
        cols=regular_lines(PERIOD, 5, w)), rot_k=3,
                joint_rows=Comb(1100, 600, -3),
                joint_cols=Aperiodic(SEED_C2_JOINTS, (700, 1500), 450, 3),
                exercises="D and S at 2400 dpi, S after the turn (k = 2)"),
)
#: The tilted variants (module docstring, THE TILT): each its twin's D
#: render, quarter turn and S, the sheet tilted TILT_MRAD before S.
TILTED = ("steps-k-reg31", "steps-p-reg31", "steps-color-ds-rot1")
FIXTURES += tuple(
    replace(f, name=f"{f.name}-tilt", tilt_mrad=TILT_MRAD, tilt_of=f.name,
            exercises=f"{f.exercises}; the sheet tilted {TILT_MRAD:g} mrad")
    for f in FIXTURES if f.name in TILTED)
FIXTURES_BY_NAME: dict[str, StepFixture] = {f.name: f for f in FIXTURES}


def fixtures_of(base: str) -> tuple[StepFixture, ...]:
    return tuple(f for f in FIXTURES if f.base == base)


#: The excerpt's page, in tiles a side (64 cells each, `TILE_CELLS`): four
#: (256 cells) carry fifteen pass-2 bands (32 cells, stepping 16) across
#: and eight lines an axis at the period 31; P six (384 cells), for its
#: confetti platen, whose scraps of three tiles carry eleven bands (cut
#: from four tiles, seven bands a scrap, every scrap read 'unconfirmed',
#: under SCHEDULE_MIN_STRONG_TRACKS; measured 2026-11-24).  C2 has none:
#: no slow test reads it but whole.
EXCERPT_TILES: dict[str, int] = {"k": 4, "color": 4, "p": 6}


def group_dirname(base: str, excerpt: bool = False) -> str:
    return f"steps-{base}" + ("-excerpt" if excerpt else "")


def _write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=1, sort_keys=False) + "\n")


def make_steps(base_name: str, outdir: Path,
               timings: dict[str, float] | None = None,
               excerpt: bool = False) -> Path:
    """Every stepped fixture of one base, from ONE emit of its clean page:
    the TIFFs and their line lists, the payload and the emit (the truth).
    `excerpt`: the page cut to its top-left `EXCERPT_TILES` tiles first."""
    import time

    import tifffile

    outdir = _guard_outdir(outdir)
    base = BASES[base_name]
    clean = clean_coverage(base, outdir)
    if excerpt:
        n_dots = EXCERPT_TILES[base_name] * TILE_CELLS * base.k
        clean = np.ascontiguousarray(clean[..., :n_dots, :n_dots])
    dots_hw = (int(clean.shape[-2]), int(clean.shape[-1]))
    cells_hw = (dots_hw[0] // base.k, dots_hw[1] // base.k)
    renders: dict[str, np.ndarray] = {}
    for fixture in fixtures_of(base_name):
        started = time.perf_counter()
        steps = fixture.steps(*cells_hw)
        if fixture.confetti_of is not None:
            source = FIXTURES_BY_NAME[fixture.confetti_of]
            if source.steps(*cells_hw) != steps:
                raise ValueError(f"{fixture.name}: not {source.name}'s D")
            rot0 = renders[source.name]
            platen, lst = confetti_platen(base, rot0, steps, dots_hw,
                                          fixture.name, fixture.tiff_name)
            tifffile.imwrite(outdir / fixture.tiff_name, platen)
            lst["scan_sha256"] = sha256_file(outdir / fixture.tiff_name)
        else:
            if fixture.tilt_of is not None:
                if FIXTURES_BY_NAME[fixture.tilt_of].steps(*cells_hw) != steps:
                    raise ValueError(f"{fixture.name}: not "
                                     f"{fixture.tilt_of}'s D")
                rot0 = renders[fixture.tilt_of]
            else:
                rot0 = render_stepped(base, clean, steps)
                renders[fixture.name] = rot0
            turned_hw = (rot0.shape[:2] if fixture.rot_k % 2 == 0
                         else rot0.shape[1::-1])
            joints = fixture.joints_for(turned_hw)
            image = capture_image(rot0, fixture.rot_k, joints,
                                  fixture.tilt_mrad)
            tifffile.imwrite(outdir / fixture.tiff_name, image)
            lst = line_list(base, steps, joints, fixture.rot_k, dots_hw,
                            rot0.shape[:2], image.shape[:2], fixture.name,
                            fixture.tiff_name,
                            sha256_file(outdir / fixture.tiff_name),
                            tilt_mrad=fixture.tilt_mrad)
        lst["exercises"] = fixture.exercises
        _write_json(outdir / fixture.lines_name, lst)
        if timings is not None:
            timings[fixture.name] = time.perf_counter() - started
    return outdir


def capture_steps(outdir: Path, name: str) -> SimCapture:
    """One stepped fixture as a capture: the base's payload and emit (its
    truth) and the raster's own turn (0 for a platen, whose turns are inside
    it, as `_h3_sims_field.capture_color_confetti`)."""
    fixture = FIXTURES_BY_NAME[name]
    base = BASES[fixture.base]
    outdir = Path(outdir)
    target = outdir / fixture.tiff_name
    return SimCapture(
        name=name, format_ref=base.format_ref, dpi=base.dpi,
        rot_k=fixture.rot_k, tiff=target, tiff_sha256=sha256_file(target),
        payload=outdir / base.payload_name,
        payload_sha256=base.payload_sha256,
        payload_bytes=base.payload_bytes,
        emit_dir=(outdir / base.emit_dirname if base.emit_dirname
                  else None))


def load_lines(outdir: Path, name: str) -> dict:
    return json.loads((Path(outdir) / FIXTURES_BY_NAME[name].lines_name)
                      .read_text())


def expected_truth(base_name: str) -> dict[str, str]:
    """The clean page's frozen payload and ground truth: a stepped group
    carries them unchanged, which is the check that only the render moved."""
    base = BASES[base_name]
    out = {base.payload_name: base.payload_sha256}
    if base.gt_name is not None:
        out[base.gt_name] = base.gt_sha256
    return out


#: Frozen 2026-11-21 from the first build of every group (a second build
#: gave the same bytes); the payload and ground truth are the bases' own.
#: The three tilted fixtures' (the last six) from two builds in separate
#: processes, identical, 2026-11-21 (scratch/e049-steps-tilt/build.py).
STEPS_SHA256: dict[str, str] = {
    "sim-steps-k-reg31-1200dpi.tiff":
        "47e15809a5882e4d6e75ee34490a8f8655b9874934d233c06a0b0d91fab2ff9f",
    "sim-steps-k-reg31-1200dpi.lines.json":
        "779a58a4b210365e08f3ca78b27a30b9e0221ba6e4a1ec8dfc562d760b0f4980",
    "sim-steps-k-irr-d2-1200dpi.tiff":
        "da8058bd41e035ef032855202002e999c6aebda990681adcd25c030f643ffddc",
    "sim-steps-k-irr-d2-1200dpi.lines.json":
        "0ca0142c279870f1747a22c630b8b0bbb2f50872374eb09fda905367c8fbd11b",
    "sim-steps-k-gain-mixed-1200dpi.tiff":
        "0ceb9f720b2709b2f150be0a16bceca5f463d9a91ee2233a8892a5db31624827",
    "sim-steps-k-gain-mixed-1200dpi.lines.json":
        "57848dfc96f3c619dc895ffed8cb7fc277d475dc65e968d78980de2aa8589b8b",
    "sim-steps-k-joints-1200dpi.tiff":
        "7d3308b0da62e2a6fa07e5037eab439b201ff9daa410044090bdea18488d0c09",
    "sim-steps-k-joints-1200dpi.lines.json":
        "54a4ae22d59b4d9667af592dce9a65a609f5419263545e15923827d264c28178",
    "sim-steps-color-ds-rot1-1200dpi.tiff":
        "330dc4bed1a332462fadfd01dc42dcb042b1f4ff83a990323b80c6aba87edcb6",
    "sim-steps-color-ds-rot1-1200dpi.lines.json":
        "9344db0acc50c34a66a442523f73ec654afc5314ebb70c22b4421fa9e2e36a9e",
    "sim-steps-color-confetti-1200dpi.tiff":
        "a68e81434d1f10fc89c0ef199c43d85aff0239fbe6c7f1be00f29d28291f638b",
    "sim-steps-color-confetti-1200dpi.lines.json":
        "4627167ba0c045d39c98ef0f1a0347d1982c144b1cf5c470b8fce0dde4b4e91e",
    "sim-steps-p-reg31-1200dpi.tiff":
        "0a195b85d59a796ee47ee8d0ab0ca62b4dddbe6b0bb4364f1cd06cdc5d612f22",
    "sim-steps-p-reg31-1200dpi.lines.json":
        "aa46e274badd6fec824be9ac7bd9e20f845d8dff8a8a93383163d4c037ac3483",
    "sim-steps-p-irr-gain-1200dpi.tiff":
        "c2cd5c0c1323cc2abb006720dd033dce70d9f337335a3a6f2730832ab18bbc1c",
    "sim-steps-p-irr-gain-1200dpi.lines.json":
        "e56ae6da05281b30e0dfc5e6680af55c06d6836ae51c2dd6108c7aaa13fe1a22",
    "sim-steps-p-mixed-1axis-1200dpi.tiff":
        "765afb5d02e80141589146d03aa3c6f212d366a36135e7be23d0433f5fbb538c",
    "sim-steps-p-mixed-1axis-1200dpi.lines.json":
        "5d64df26a9ef608d7ad5d87af684fbbe468933ea5bf8c20c0e211155cd7b09af",
    "sim-steps-p-joints-half-1200dpi.tiff":
        "ae588f96cd8f6b3d5bc0acdffafff9ba4d3fb16fb1f9cf1ddbb9150cc34e30c7",
    "sim-steps-p-joints-half-1200dpi.lines.json":
        "b7a49e1ed6f6acddab9c42827af9ddf3867c4147d6e5a0769b2eb8d9f8d6c53e",
    "sim-steps-p-confetti-1200dpi.tiff":
        "dd28be68095c4f3b9780c830c4dced92928058b901d9a0552bdd3a61cff38085",
    "sim-steps-p-confetti-1200dpi.lines.json":
        "9456e942d7b846d970d2d49206a774bd24ada004b7548d7316b8a5e4c0a78753",
    "sim-steps-c2-ds-rot3-2400dpi.tiff":
        "ba4f9ed3c78cd2d543c5733958b72a4d3e5bd6c4d745945e1750254c5c3abf9f",
    "sim-steps-c2-ds-rot3-2400dpi.lines.json":
        "1f669dec8014585469dea5fe7b5f334f2a28cb814a08de5486810d4c4ad29c41",
    "sim-steps-k-reg31-tilt-1200dpi.tiff":
        "4138e3f34030bfb66ac86ab8fadc2e328340ecfc5b7629304271e63d64cfab25",
    "sim-steps-k-reg31-tilt-1200dpi.lines.json":
        "062af7ff0700ae65942d020ed6e17a0db3ebeed936af4b959b5d19083172a7d8",
    "sim-steps-color-ds-rot1-tilt-1200dpi.tiff":
        "cda4cc2476905b9b41975ce83650588f0f1445c75ce18003f3f4c6ab1a737fd8",
    "sim-steps-color-ds-rot1-tilt-1200dpi.lines.json":
        "4c1e37d60b0240ce98da5e50473bac69dc34fe068521e4c7e5a6d25728224e52",
    "sim-steps-p-reg31-tilt-1200dpi.tiff":
        "36778e568e3f7cdff342094eeab0c102b7c87afa6095834d9d2aa9d0048bc782",
    "sim-steps-p-reg31-tilt-1200dpi.lines.json":
        "72b02957b09e7943fcc658579ba9011734233051454d70c82807d8631b63cb15",
}


#: The excerpts' (`make_steps(..., excerpt=True)`), frozen 2026-11-24 from
#: two builds in separate processes, identical.
EXCERPT_SHA256: dict[str, str] = {
    "sim-steps-k-reg31-1200dpi.tiff":
        "7aabc29937c433f0b948f50cf7d5aa7d6403e3a91ad36f1838590f34a5d90439",
    "sim-steps-k-reg31-1200dpi.lines.json":
        "86cbc219ff400bb9cc9a8494beae8ae83f3f4c60f663cfb7b55f8195245504ec",
    "sim-steps-k-irr-d2-1200dpi.tiff":
        "531d6b8c8cc326e367b1e8f27f1a1f9ae27038d20e2ce69edc2ba76b3054666e",
    "sim-steps-k-irr-d2-1200dpi.lines.json":
        "fafed35ce4ae51959241c29c83c902dc53b506fb24bd1d08fe5fc912e0287495",
    "sim-steps-k-gain-mixed-1200dpi.tiff":
        "d7caafe19b34fae3273580b54ae61b3f7e9fda7885af2eb028253a3435dd3ff5",
    "sim-steps-k-gain-mixed-1200dpi.lines.json":
        "558fab20e9d6ad4dba5aa964dde3d7d6d345a60d4f699c4021e4605523f291d7",
    "sim-steps-k-joints-1200dpi.tiff":
        "8545d2033391d0170f52ef759d55d72587c4046c8786426a6258248a56e7b287",
    "sim-steps-k-joints-1200dpi.lines.json":
        "3ad761bceda4e35f1c5063d383c85f1f28db9a3adbdc95ee6df3990f12f020fa",
    "sim-steps-k-reg31-tilt-1200dpi.tiff":
        "dfd8d640974fec77b7f51ff8851be5470a8c537b7d6214c90b0dd88c29694431",
    "sim-steps-k-reg31-tilt-1200dpi.lines.json":
        "3993173c32bb1eb8be000faf4d47332a17a27cee35b2de1648521df343521a0b",
    "sim-steps-color-ds-rot1-1200dpi.tiff":
        "226bcfbdd1d17f90683de00cc7e812fb3d68566e2e4b1dd7bff5c272be274304",
    "sim-steps-color-ds-rot1-1200dpi.lines.json":
        "654de07858dbd5aa17e419184406392863c9863ef515b6074c0f4af488d1843e",
    "sim-steps-color-confetti-1200dpi.tiff":
        "83aaa71af743a4ce2cccc1fc6b3d8410dc68e82d169936be30c4a16ab1ab4ff2",
    "sim-steps-color-confetti-1200dpi.lines.json":
        "f3b30fecfe439a26a8e1697117b358ef61c5ce27d36af9ecafa471cd78231db4",
    "sim-steps-color-ds-rot1-tilt-1200dpi.tiff":
        "8fc79974ad409d2c93d52dda7a872a22e6c9c572b5cc999d9d11fe7f54deca41",
    "sim-steps-color-ds-rot1-tilt-1200dpi.lines.json":
        "c9d7a621cad7c2e67347a86e0ff7a1213fe1b60380c1591fb252913216c7adce",
    "sim-steps-p-reg31-1200dpi.tiff":
        "b7e907c51286f288d17b70319d263c7afe77fbbec56d81a22d0e7fa8606949f4",
    "sim-steps-p-reg31-1200dpi.lines.json":
        "7a0858e62ad3aafc397df2c25b8e16aa900034370030c4fdfedaa5376f6c577c",
    "sim-steps-p-irr-gain-1200dpi.tiff":
        "a2e1b937fdb58a1305c4b0b4141453e4708ac6d823c8b3a9ba154b07dc7fc001",
    "sim-steps-p-irr-gain-1200dpi.lines.json":
        "0980536e56d2e1736b55f6f800c3c9bfa36b115e4ba768cd28980cde5c795c40",
    "sim-steps-p-mixed-1axis-1200dpi.tiff":
        "39eee3b6bbe7f05ec1848ce90a2fbb0b23436c75804d8feae167ab037f52b441",
    "sim-steps-p-mixed-1axis-1200dpi.lines.json":
        "c137d0c4b91e860cda73a545ee6a59791a9f2ceab4a3bd730aefe49a501bc801",
    "sim-steps-p-joints-half-1200dpi.tiff":
        "27f308bada8c140bb0eb5f8f057a6dbc29c2748e8d30c40ec973408e44f53aaf",
    "sim-steps-p-joints-half-1200dpi.lines.json":
        "24caad3566bbae20221e6858ea147d9c2d0aaf366e9c922d9878f7ec128d82ab",
    "sim-steps-p-confetti-1200dpi.tiff":
        "3fefe161ce4323bc79850ea3ebf7ab31403dc39861f2694003decb85d9434eb3",
    "sim-steps-p-confetti-1200dpi.lines.json":
        "db674102c05625fea925ee86edef1546b92a004bec098fe3bc8bd8b1ecd512ab",
    "sim-steps-p-reg31-tilt-1200dpi.tiff":
        "d51bd31b6f9140fef79932b498df3f25ec033a7692962c008c4680fc622fbc6a",
    "sim-steps-p-reg31-tilt-1200dpi.lines.json":
        "5a0e09e6650ec7f2d6a92a2086035472ada8d21cb33d9f0133bbf940ace16ce4",
}


def expected_steps(base_name: str, excerpt: bool = False) -> dict[str, str]:
    frozen = EXCERPT_SHA256 if excerpt else STEPS_SHA256
    out = expected_truth(base_name)
    for fixture in fixtures_of(base_name):
        for artefact in (fixture.tiff_name, fixture.lines_name):
            if artefact in frozen:
                out[artefact] = frozen[artefact]
    return out

