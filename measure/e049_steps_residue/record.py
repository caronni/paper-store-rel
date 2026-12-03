"""record.py: one receiver run record and the lab's line list, read for the residue instrument.

A run record is a run folder (`facts.npz`, `events.jsonl`, `argv`, `tree`, `report.json`): the
facts are read with the receiver's own `holo.receiver.snapshot.read` (whichever `holo` is first on
`sys.path`: for a record written by an exported tree, that tree, so that the layout is the one the
run wrote; README "Run"), the journal is streamed line by line as
`measure/e049_placement_control/tables.py` streams it.  The lab's list is read as the lab wrote it
(v1: `rows` and `cols` printer lines with their thinned-cell `index`, the `wandering` column lines
being the scanner's joints, as `measure/e049_blind_steps/compare.py` reads them).

Nothing here computes a result: it gathers, per planned window, its key, its native box, its page
box, whether it placed and by which commit, and its settled states.
"""
from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from holo.receiver import data, snapshot
from holo.receiver.lib import page_map

#: The lab's cell is two dots (the lab list's `conventions.pitch_px`: "the full cell pitch between
#: lines (2 w)"; `measure/e049_placement_control/inject.py` LAB_K).
LAB_K_DOTS = 2
#: The page's tile side in cells (`holo.receiver.lib.geometry.TILE_CELLS`, the format's 64).
TILE_CELLS = 64

WindowKey = tuple[int, int, tuple[int, int, int, int]]


def stream(path: Path):
    """The journal's events, one dict per line, as tables.py reads them."""
    with open(path, 'rb') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except ValueError:
                continue


@dataclass
class LabTruth:
    """The lab's v1 list of one page: printer lines with their thinned-cell index per page axis,
    the joints (the wandering column lines), the page's mean-lattice affine (page cells by edge to
    native px by centre, the list's `conventions.affine`)."""
    path: str
    raw: dict
    rows_index: np.ndarray                     # thinned page rows, sorted
    cols_index: np.ndarray                     # thinned page cols (printer lines only), sorted
    rows_points: list[np.ndarray]              # [x, y] per row line, native px by centre
    cols_points: list[np.ndarray]              # [y, x] per printer col line
    joints_x_px: np.ndarray                    # median x of each wandering line
    joints_loss_px: np.ndarray                 # its step_px, NaN where the list has none
    joints_index: np.ndarray                   # the wandering line's first index (the lab's name)
    page_affine: tuple[float, ...]             # (a, b, c, d, e, f): y = a r + b c + c0, x = d r + e c + f
    field_cells_yx: tuple[int, int]
    scan_shape_hw: tuple[int, int]
    cell_px: dict[str, float]                  # 2 w per axis, the lab's device pitch

    def native_of_page(self, rows: np.ndarray, cols: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Page cells by edge to native px by the lab's mean-lattice affine."""
        a, b, c, d, e, f = self.page_affine
        rows, cols = np.asarray(rows, np.float64), np.asarray(cols, np.float64)
        return a * rows + b * cols + c, d * rows + e * cols + f

    def page_of_native(self, y_px: np.ndarray, x_px: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Native px to page cells by edge through the lab's affine (`page_map.to_page_cells`)."""
        return page_map.to_page_cells(self.page_affine, np.asarray(y_px, np.float64),
                                      np.asarray(x_px, np.float64))


def read_lab(path: Path) -> LabTruth:
    L = json.loads(Path(path).read_text())
    if 'joints' in L:
        raise ValueError(f'{path}: a version-2 lab list; this instrument reads the v1 form of page 7 '
                         '(the wandering column lines are its joints)')
    rows = sorted(L['rows']['lines'], key=lambda rec: rec['index'])
    printer = sorted((rec for rec in L['cols']['lines'] if not rec.get('wandering')),
                     key=lambda rec: rec['index'])
    wandering = sorted((rec for rec in L['cols']['lines'] if rec.get('wandering')),
                       key=lambda rec: rec['index'])
    A = np.asarray(L['page_affine_cells_to_px'], np.float64)
    return LabTruth(
        path=str(path), raw=L,
        rows_index=np.array([rec['index'] for rec in rows], np.int64),
        cols_index=np.array([rec['index'] for rec in printer], np.int64),
        rows_points=[np.asarray(rec['points'], np.float64) for rec in rows],
        cols_points=[np.asarray(rec['points'], np.float64) for rec in printer],
        joints_x_px=np.array([float(np.median(np.asarray(rec['points'], np.float64)[:, 1]))
                              for rec in wandering]),
        joints_loss_px=np.array([np.nan if rec.get('step_px') is None else float(rec['step_px'])
                                 for rec in wandering]),
        joints_index=np.array([rec['index'] for rec in wandering], np.int64),
        page_affine=(A[0, 0], A[0, 1], A[0, 2], A[1, 0], A[1, 1], A[1, 2]),
        field_cells_yx=(int(L['field_cells_yx'][0]), int(L['field_cells_yx'][1])),
        scan_shape_hw=(int(L['scan_shape_hw'][0]), int(L['scan_shape_hw'][1])),
        cell_px={ax: LAB_K_DOTS * float(L[ax]['w_px_per_dot']) for ax in ('rows', 'cols')})


@dataclass
class PlannedWindow:
    key: WindowKey
    shape_yx: tuple[int, int]
    native_box: tuple[float, float, float, float]      # y0, x0, y1, x1 native px (region edges)
    page_box_lab: tuple[float, float, float, float]    # the same box in page cells by the lab's affine
    parent: WindowKey | None = None
    placed: bool = False
    route: str | None = None
    commit: dict | None = None
    settled: list[str] = field(default_factory=list)


@dataclass
class RunRecord:
    run_dir: str
    argv: str
    tree: str
    capture_id: str
    capture_shape_yx: tuple[int, int]
    levels_ppc: list[str]
    facts: tuple
    steps: data.CaptureSteps
    placements: list[data.Placement]
    certificates: list[data.Certificate]
    windows: dict[WindowKey, PlannedWindow]
    region_frames: dict[int, tuple[tuple[int, int], int]]   # region -> (origin_yx native px, step px)
    report: dict | None

    def placement_of(self, key: WindowKey) -> data.Placement | None:
        return self._by_key.get(key)

    def __post_init__(self) -> None:
        self._by_key = {(int(p.level_index), int(p.region_index), tuple(int(v) for v in p.window_id[3])): p
                        for p in self.placements}


def window_key(level: int, region: int, extent: list | tuple) -> WindowKey:
    return int(level), int(region), tuple(int(v) for v in extent)


def read_run(run_dir: Path, lab: LabTruth) -> RunRecord:
    run_dir = Path(run_dir)
    facts = snapshot.read(run_dir / 'facts.npz')
    steps = [f for f in facts if isinstance(f, data.CaptureSteps)]
    if len(steps) != 1:
        raise ValueError(f'{run_dir}: {len(steps)} CaptureSteps facts; this instrument reads a '
                         'one-capture record with its profile')
    surveys = [f for f in facts if isinstance(f, data.CaptureSurvey)]
    if len(surveys) != 1:
        raise ValueError(f'{run_dir}: {len(surveys)} CaptureSurvey facts')
    frames = {int(r.region_index): ((int(r.origin_yx[0]), int(r.origin_yx[1])), int(r.step_px))
              for r in surveys[0].regions}
    placements = [f for f in facts if isinstance(f, data.Placement)]
    certificates = [f for f in facts if isinstance(f, data.Certificate)]
    parents = {window_key(w.level_index, w.region_index, w.window_id[3]):
               (None if w.parent is None else window_key(w.parent[1], w.parent[2], w.parent[3]))
               for w in facts if isinstance(w, data.Window)}
    capture_id, shape, levels = None, None, None
    planned: dict[WindowKey, PlannedWindow] = {}
    settled: dict[WindowKey, list[str]] = defaultdict(list)
    commits: dict[WindowKey, dict] = {}

    def box(key: WindowKey) -> PlannedWindow:
        level, region, ext = key
        origin, step = frames[region]
        y0, x0 = page_map.region_to_native(origin, step, ext[0], ext[1])
        y1, x1 = page_map.region_to_native(origin, step, ext[2], ext[3])
        corners_y = np.array([y0, y0, y1, y1]); corners_x = np.array([x0, x1, x0, x1])
        pr, pc = lab.page_of_native(corners_y, corners_x)
        return PlannedWindow(key=key, shape_yx=(ext[2] - ext[0], ext[3] - ext[1]),
                             native_box=(float(y0), float(x0), float(y1), float(x1)),
                             page_box_lab=(float(pr.min()), float(pc.min()), float(pr.max()), float(pc.max())),
                             parent=parents.get(key))

    for ev in stream(run_dir / 'events.jsonl'):
        kind = ev.get('type')
        if kind == 'CaptureOpen':
            capture_id = ev['capture']; shape = tuple(ev['shape_yx']); levels = list(ev['levels_ppc'])
        elif kind == 'WorkerSeated' and ev.get('plugin') == 'place':
            sub = ev.get('subject')
            if isinstance(sub, list) and len(sub) >= 4:
                key = window_key(sub[1], sub[2], sub[3])
                if key not in planned:
                    planned[key] = box(key)
        elif kind == 'PoseCommitted' and ev.get('accepted', False):
            key = window_key(ev['level_index'], ev['region_index'], ev['extent_cells'])
            commits.setdefault(key, ev)
        elif kind == 'WindowSettled':
            settled[window_key(ev['level_index'], ev['region_index'], ev['extent_cells'])].append(ev['state'])
    for key, ev in commits.items():
        if key not in planned:
            planned[key] = box(key)
        planned[key].placed = True
        planned[key].route = ev.get('route')
        planned[key].commit = ev
    for key, states in settled.items():
        if key in planned:
            planned[key].settled = states
    if capture_id is None:
        raise ValueError(f'{run_dir}: no CaptureOpen in the journal (the capture\'s shape and levels are read there)')
    if capture_id != steps[0].capture_id:
        raise ValueError(f'{run_dir}: the journal opens capture {capture_id}, the profile is of {steps[0].capture_id}')
    report_path = run_dir / 'report.json'
    record = RunRecord(
        run_dir=str(run_dir), argv=(run_dir / 'argv').read_text().strip() if (run_dir / 'argv').exists() else '',
        tree=(run_dir / 'tree').read_text().split('\n')[0].strip() if (run_dir / 'tree').exists() else '',
        capture_id=capture_id, capture_shape_yx=shape, levels_ppc=levels,
        facts=facts, steps=steps[0], placements=placements, certificates=certificates, windows=planned,
        region_frames=frames,
        report=json.loads(report_path.read_text()) if report_path.exists() else None)
    missing = [k for k in record._by_key if k not in planned]
    if missing:
        raise ValueError(f'{len(missing)} placements with no planned window in the journal: {missing[:3]}')
    return record
