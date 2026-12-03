"""Placement's stimuli under the terms, shared by the step-terms tests (split out of
`test_h3_place_terms` on 2026-11-24).  The helpers and constants those tests took from other
test modules were copied in here on 2026-11-24, so that `test_h3_place_terms`,
`test_h3_place_terms_identity` and this module import no test module (SUITE-AUDIT-2026-11
section 10.6, item 8); the same day the modules they came from (`test_h3_place_exact_scale`,
`test_h3_plugins_pose`) gave up their own copies and read them from here, so each stimulus has
one spelling (the whole-lane review, 2026-11-24).  What is here:

* the K page and its window pass as a job (`k_page`, `k_job`), which `test_h3_place_exact_scale`
  places at a level of scale 3/2;
* the planted lattice of `test_h3_plugins_pose` (`LATTICE_*`, `lattice_jacobian`), its one
  rasteriser (`render_states`, a lattice of cell states at their levels, and `render_lattice`,
  its two-level case) on one noise seed (`LATTICE_NOISE_SEED`), the lattice inked with the
  reference page's bits that `test_h3_page_map_moves` and `test_h3_place_terms_identity` read
  (`planted_lattice`), and the K row both stimuli are drawn for (`K_ROW_REF`);
* a `data.CaptureSteps` of given lines, joints and cell sizes (`profile_steps`);
* the planted truth of a raster drawn with `_h3_step_raster`'s geometry: a cell's centre before
  the joints (`source_of`) and through them (`scanned`), the cells a joint's band holds
  (`in_a_band`), and the planted schedule as the profile writes it (`truth_lines`);
* the synthetic lattices' turn (`SYNTH_THETA`), F3 (b)'s bar (`CENTRE_TOL_CELLS`) and the
  terms' bar (`TERMS_TOL_CELLS`).

Importing this module builds nothing; every stimulus is a plain builder, no pytest fixture.
"""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np

from holo.receiver import data
from holo.receiver.format.identity import resolve_format_ref
from holo.receiver.lib import page_steps
from holo.receiver.lib.decimate import AreaPixelTransform, area_decimate, as_fraction
from holo.receiver.plugins import intake, place, place_pass, words
from holo.receiver.tests import _h3_facts
from holo.receiver.tests import _h3_step_raster as raster

DOT_PX = raster.DOT_PX
#: The synthetic lattices' turn, rad: the retry arm's zoom clips the angle at the
#: generator's 0.012 (`test_h3_place_terms`' module doc).
SYNTH_THETA = 0.003
#: The bar of F3 (b): every sampled centre within this of the planted truth.
CENTRE_TOL_CELLS = 0.05
#: THE TERMS' BAR: the sampled centres less their best affine over the window,
#: outside the joints' bands.  What is left of a term the mapping got wrong is
#: non-affine (a step of a dot is 1/k cell).
TERMS_TOL_CELLS = 0.005
#: A cell whose centre lies within this of a joint's band (device px) is the
#: band's: the scan shows its centre in no px or in two.
BAND_MARGIN_PX = 1.0

#: The K row both stimuli below are drawn for (`test_h3_plugins_pose.TINY_ROW` reads it).
K_ROW_REF = "c3-k-r0550@2x2"

# --- the K page: `c3` cells of 3 printed dots, 3 native px at 600 dpi (spelled in
# `test_h3_place_exact_scale` until 2026-11-24, R3 B18; this is its one spelling now).
K_DPI = 600.0
K_SURVEY_STEP_PX = 16
K_INK, K_PAPER = 35, 245
K_NOISE_SD = 3.0
K_MARGIN_PX = 61
K_SEED = 20261114

# --- the planted lattice (`test_h3_plugins_pose` reads these names from here).
LATTICE_PITCH_PX = 7.83
LATTICE_ANGLE_DEG = 0.4
LATTICE_ORIGIN_YX = (12.3, 9.7)
LATTICE_SHAPE_PX = (900, 900)
LATTICE_BITS_SEED = 20260829
LATTICE_NOISE_SEED = 7
WINDOW_ORIGIN_YX = (40, 52)
WINDOW_CELLS_YX = (80, 80)


def k_page() -> tuple[np.ndarray, tuple[float, ...], words.ReferenceField]:
    """The K page at native, each cell a block of 3 x 3 px,
    ink where the reference has a word or filler bit and seeded data cells elsewhere; its true
    native affine (page cell edges to pixel centres, so the block of cell 0 starts half a
    pixel before `K_MARGIN_PX`'s centre) and its reference field."""
    row = resolve_format_ref(K_ROW_REF)
    field = words.ReferenceField(row)
    page = field.page(0)
    rng = np.random.default_rng(K_SEED)
    data_bits = rng.random(row.cells_yx) < 0.5
    bits = np.where(page.sites, page.values.astype(bool), data_bits)
    ppc = int(as_fraction(K_DPI) * row.pitch_in)
    block = np.kron(np.where(bits, K_INK, K_PAPER).astype(np.float64),
                    np.ones((ppc, ppc)))
    image = np.full((block.shape[0] + 2 * K_MARGIN_PX,
                     block.shape[1] + 2 * K_MARGIN_PX), float(K_PAPER))
    image[K_MARGIN_PX:K_MARGIN_PX + block.shape[0],
          K_MARGIN_PX:K_MARGIN_PX + block.shape[1]] = block
    image += rng.normal(0.0, K_NOISE_SD, image.shape)
    native = np.clip(np.rint(image), 0, 255).astype(np.uint8)
    edge = K_MARGIN_PX - 0.5
    return native, (float(ppc), 0.0, edge, 0.0, float(ppc), edge), field


def k_job(native: np.ndarray, field: words.ReferenceField,
          steps: object | None = None) -> place_pass.WindowPass:
    """The K page's one window pass as its job, at level 0 of the ladder (scale 3/2), its
    region the page less a margin, every survey cell supported and read-only (the window pass
    must not write them; `test_h3_place_exact_scale` set the flag on the job until
    2026-11-24)."""
    levels = intake.build_levels(K_DPI, field.row.pitch_in, native.shape)
    level = levels[0]
    plane = area_decimate(native, AreaPixelTransform(level.scale))
    extent = (native.shape[0] - 2 * (K_MARGIN_PX - 9),
              native.shape[1] - 2 * (K_MARGIN_PX - 8))
    cells = np.ones((-(-extent[0] // K_SURVEY_STEP_PX),
                     -(-extent[1] // K_SURVEY_STEP_PX)), bool)
    cells.setflags(write=False)
    region = data.Region(
        capture_id="cap", region_index=0,
        origin_yx=(K_MARGIN_PX - 9, K_MARGIN_PX - 8),
        step_px=K_SURVEY_STEP_PX, cells=cells, extent_px=extent,
        area_mm2=100.0, median_tensor_score=1.0)
    frame = place.region_frame(region, level, field.row.pitch_in, K_DPI,
                               float(K_PAPER))
    (window,) = place.window_plan(frame, level.index)
    return place_pass.WindowPass(
        window=window, frame=frame, planes=(plane,), row=field.row,
        reference=field, page_domain=(0,), stage=place.STAGE_WORD_CENTRE,
        wide=False, cold_flavour=None, cold_pages=(), seeds=(),
        tried_count=0, lattice_seed=None, patch_ordinal=0, steps=steps)


def lattice_jacobian(pitch_px: float, angle_deg: float) -> np.ndarray:
    """A square lattice of `pitch_px` turned by `angle_deg`, cells to px."""
    angle = np.deg2rad(angle_deg)
    return pitch_px * np.asarray(
        [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])


def render_states(states: np.ndarray, levels: np.ndarray,
                  jacobian: np.ndarray, origin_yx: tuple[float, float],
                  shape_px: tuple[int, int], paper: float,
                  noise: float = 3.0) -> np.ndarray:
    """Each cell of the lattice `jacobian` from `origin_yx` at its state's level
    (`levels[state]`), paper elsewhere, seeded noise (`LATTICE_NOISE_SEED`), uint8: the one
    rasteriser of the planted lattices (2026-11-24: `_h3_page_map_refs` held a second body of
    it, and `test_h3_plugins_pose` a third)."""
    inverse = np.linalg.inv(jacobian)
    ys, xs = np.meshgrid(np.arange(shape_px[0], dtype=np.float64),
                         np.arange(shape_px[1], dtype=np.float64),
                         indexing="ij")
    py = ys - origin_yx[0]
    px = xs - origin_yx[1]
    cell_y = np.floor(inverse[0, 0] * py + inverse[0, 1] * px).astype(
        np.int64)
    cell_x = np.floor(inverse[1, 0] * py + inverse[1, 1] * px).astype(
        np.int64)
    inside = ((cell_y >= 0) & (cell_y < states.shape[0])
              & (cell_x >= 0) & (cell_x < states.shape[1]))
    image = np.full(shape_px, paper, np.float64)
    image[inside] = levels[states[cell_y[inside], cell_x[inside]]]
    rng = np.random.default_rng(LATTICE_NOISE_SEED)
    image = image + rng.normal(0.0, noise, shape_px)
    return np.clip(np.rint(image), 0, 255).astype(np.uint8)


def render_lattice(bits: np.ndarray, jacobian: np.ndarray,
                   origin_yx: tuple[float, float], shape_px: tuple[int, int],
                   paper: float = 235.0, ink: float = 80.0,
                   noise: float = 3.0) -> np.ndarray:
    """`bits` (1 ink) as flat cells of the lattice `jacobian` from `origin_yx`: the two-level
    case of `render_states`."""
    return render_states(bits, np.asarray((paper, ink)), jacobian, origin_yx,
                         shape_px, paper, noise)


def planted_lattice() -> tuple[np.ndarray, np.ndarray, np.ndarray,
                               words.ReferenceField]:
    """The planted lattice inked with the reference page's own bits where it has sites (seeded
    data bits elsewhere), so a refinement has sites to read, with its support cut at x = 860:
    (luma as float32, support, jacobian, the K row's reference field).  The one builder of
    `test_h3_page_map_moves`' and `test_h3_place_terms_identity`'s fixtures (R9 B8,
    2026-11-24)."""
    field = words.ReferenceField(resolve_format_ref(K_ROW_REF))
    page = field.page(0)
    rng = np.random.default_rng(LATTICE_BITS_SEED)
    bits = np.where(page.sites, page.values,
                    (rng.random(page.values.shape) < 0.5).astype(np.uint8))
    jacobian = lattice_jacobian(LATTICE_PITCH_PX, LATTICE_ANGLE_DEG)
    image = render_lattice(bits, jacobian, LATTICE_ORIGIN_YX, LATTICE_SHAPE_PX)
    support = np.ones(image.shape, bool)
    support[:, 860:] = False
    return np.asarray(image, np.float32), support, jacobian, field


def profile_steps(lines_y=(), lines_x=(), joints_y=(), joints_x=(),
                  cell_px=(None, None), region=0):
    """A `data.CaptureSteps` of `(polyline, region, dots, sign)` lines and
    `(position, size)` joints per scan axis, k = 2, over one survey region
    `region` (its box unread here) whose cell sizes per scan axis are
    `cell_px` (None: none)."""
    def axis(lines, joints):
        return _h3_facts.step_axis(
            polylines=[p for p, _r, _d, _s in lines],
            region=[r for _p, r, _d, _s in lines],
            dots=[d for _p, _r, d, _s in lines],
            sign=[s for _p, _r, _d, s in lines],
            joint_position_px=[p for p, _l in joints],
            joint_size_px=[l for _p, l in joints])
    box = SimpleNamespace(region_index=region, origin_yx=(0, 0), extent_px=(1, 1))
    return _h3_facts.steps_fact(
        "cap", 2, (box,), axis(lines_y, joints_y), axis(lines_x, joints_x),
        cell_px={(region, name): cell for name, cell in zip(("rows", "cols"), cell_px)
                 if cell is not None})


def source_of(truth, cells_yx):
    """The planted centres of page cells `(n_y, n_x)` in the render's
    coordinates before the joints, px by edge (`raster.render`'s geometry:
    the cell's dots, the turn about the raster's centre)."""
    H, W, m = truth['H'], truth['W'], truth['m']
    c, s = np.cos(truth['theta']), np.sin(truth['theta'])
    n = np.asarray(cells_yx, np.int64)
    centre = []
    for axis, name in enumerate(('rows', 'cols')):
        cum = np.concatenate(([0], np.cumsum(truth['widths'][name])))
        centre.append(DOT_PX * 0.5 * (cum[n[:, axis]] + cum[n[:, axis] + 1]))
    a, b = centre[0] + m - H / 2, centre[1] + m - W / 2
    return np.stack((H / 2 + c * a + s * b, W / 2 - s * a + c * b), axis=1)


def scanned(truth, source):
    """The source px (by edge) through the joints, into the receiver's px
    by centre: an output px i reads source i + the sizes of the joints at
    or before it (`raster.joint_map`), solved by iteration as
    `raster.true_end` does."""
    out = np.array(source, np.float64)
    for axis, name in enumerate(('rows', 'cols')):
        joints = truth['joints'][name]
        o = out[:, axis].copy()
        for _ in range(8):
            o = out[:, axis] - sum(size * (at <= o) for at, size in joints)
        out[:, axis] = o
    return out - 0.5


def in_a_band(truth, source):
    """The cells whose planted centre a joint's band holds: a lossy joint's
    source px [X + L, X + L + l), which no output px reads, and a doubling
    one's [X + L - |l|, X + L), which two do, L the sizes of the joints
    before it on the axis (`raster.joint_map` shifts every output px from X
    on by the sum of the sizes up to X), with `BAND_MARGIN_PX`.  (Until
    2026-11-21 L was left out, which put a second joint's band L px early;
    a loss print with two lossy column joints showed two cells at the
    true band's edge, 3 px off.)"""
    held = np.zeros(source.shape[0], bool)
    for axis, name in enumerate(('rows', 'cols')):
        before = 0
        for at, size in sorted(truth['joints'][name]):
            at = at + before
            low, high = (at, at + size) if size > 0 else (at + size, at)
            held |= ((source[:, axis] >= low - BAND_MARGIN_PX)
                     & (source[:, axis] < high + BAND_MARGIN_PX))
            before += size
    return held


def truth_lines(truth):
    """The planted schedule as the profile writes it: each line at the END
    of its changed cell (`raster.true_end`, px by edge, stored by centre),
    across the raster; each joint at the edge after its band in the scan,
    by centre (a doubling joint after its second copy)."""
    axes = []
    for name, cross_len in (('rows', truth['W']), ('cols', truth['H'])):
        polylines, dots, signs = [], [], []
        for t, sign, d in truth['lines'][name]:
            cross = np.linspace(40.0, cross_len - 40.0, 9)
            along = np.array([raster.true_end(truth, name, t, x + 0.5)
                              for x in cross]) - 0.5
            polylines.append(np.stack((cross, along), axis=1))
            dots.append(d)
            signs.append(sign)
        joints = truth['joints'][name]
        axes.append(page_steps.AxisLines(
            tuple(polylines), np.asarray(dots, np.int8),
            np.asarray(signs, np.int8),
            np.asarray([(at if size > 0 else at - size) - 0.5
                        for at, size in joints], np.float64),
            np.asarray([size for _at, size in joints], np.float64)))
    return page_steps.NearLines(*axes)
