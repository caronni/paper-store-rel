"""The done check's verdicts on a real snapshot, per window (2026-11-27).

WHAT IT IS. The instrument of measure/main_thread/README.md, "The done check on
two real snapshots": the same stored snapshot is folded once through the store
of the tree before the merge of 2026-11-27 (the done check answered off a map of
the whole region) and once through main's (the check asked per window), and the
two outputs are compared byte for byte (`tables.py parity`).

WHAT IT DOES. It folds a finished run's captures (rebuilt from its events, the
way measure/donegeo_realstate.py does, with that tree's own copy of that helper)
and then every fact of its snapshot into a fresh engine of the tree named first,
and asks that engine's done check about every window. It writes OUT, a json
file: the number of windows, placed windows and certificates; per page the
number of done tiles and a short hash of the page's grid of done tiles; per
window its capture, level, region, extent, whether it is placed, the verdict,
and for an unplaced window its supported cells, how many of them are marked and
a short hash of the marks. It prints one summary line (the counts, the fold's
and the asking's seconds) on stdout. On a tree of before the merge the marks
are the window's slice of the region's map (`done_cells`); on main they are the
window's own (`window_done_cells`); the "form" field of the summary says which.

HOW IT IS RUN, from the repository root (until branch main-thread is merged
this folder is in its worktree, <worktree>/measure/main_thread),
once a tree (TREE is a folder that holds that commit's src and measure, e.g.
made by `git archive COMMIT src measure | tar -x -C TREE`):

    env/bin/python measure/main_thread/done_parity.py \
        TREE SNAPSHOT EVENTS FORMAT_REF MAX_PAGES OUT

SNAPSHOT is a run's facts.npz, EVENTS that run's events.jsonl, FORMAT_REF and
MAX_PAGES the run's --format and --max-pages.

IT ONLY READS. No raster is opened, nothing is decoded, no job runs. It writes
OUT, and the engine it builds is given a fresh empty run folder made beside OUT
(`h3-done-parity-*`), which may be removed after.
"""
import hashlib, importlib.util, json, sys, tempfile, time
from pathlib import Path

tree, snap, events, fmt, pages, out = sys.argv[1:7]
sys.path[:0] = [f"{tree}/src", tree]
spec = importlib.util.spec_from_file_location("donegeo_realstate", f"{tree}/measure/donegeo_realstate.py")
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
import numpy as np
from holo.receiver import data, engine, snapshot
from holo.receiver.format import identity

seen = helper.observed(Path(events))
row = identity.resolve_format_ref(fmt)
request = data.DecodeRequest(
    scans=(), dpis=(), format_ref=fmt, max_pages=int(pages), workers=1,
    complete=True, no_close=True, diag_port=None,
    run_dir=Path(tempfile.mkdtemp(prefix="h3-done-parity-", dir=str(Path(out).parent))))
eng = engine._Engine(request, [])
for capture in helper.rebuilt_captures(seen["captures"], row.pitch_in):
    eng._ingest(capture)
t0 = time.perf_counter()
n_facts = 0
for fact in snapshot.read(Path(snap)):
    eng._ingest(fact)
    n_facts += 1
t_fold = time.perf_counter() - t0
placed = set(eng.placements())
windows = sorted(set(eng.windows()))
new_form = hasattr(eng, "window_done_cells")
rows = []
t0 = time.perf_counter()
for wid in windows:
    verdict = bool(eng.window_fully_done(wid))
    marks = None
    if wid not in placed:
        frame = eng.frame(wid[:3])
        cy0, cx0, cy1, cx1 = wid[3]
        if new_form:
            cells = eng.window_done_cells(wid)
        else:
            full = eng.done_cells(wid[:3])
            cells = None if full is None else full[cy0:cy1, cx0:cx1]
        if cells is not None and frame is not None:
            support = frame.support_cells[cy0:cy1, cx0:cx1]
            marked = np.ascontiguousarray(np.asarray(cells, bool) & support)
            marks = [int(support.sum()), int(marked.sum()),
                     hashlib.sha1(marked.tobytes()).hexdigest()[:16]]
    rows.append([wid[0][:12], int(wid[1]), int(wid[2]), list(map(int, wid[3])),
                 wid in placed, verdict, marks])
t_ask = time.perf_counter() - t0
grids = []
for page in range(int(pages)):
    grid = np.ascontiguousarray(np.asarray(eng.done_grid(page), bool))
    grids.append([page, int(grid.sum()), hashlib.sha1(grid.tobytes()).hexdigest()[:16]])
report = {"windows": len(windows), "placed": len(placed),
          "certificates": len(eng.certificates()), "grids": grids, "rows": rows}
Path(out).write_text(json.dumps(report, indent=0, sort_keys=True) + "\n")
unplaced = [r for r in rows if not r[4]]
print(json.dumps({
    "form": "per window" if new_form else "region map",
    "facts": n_facts, "fold_s": round(t_fold, 2), "ask_all_windows_s": round(t_ask, 3),
    "windows": len(windows), "placed": len(placed), "unplaced": len(unplaced),
    "unplaced_done": sum(1 for r in unplaced if r[5]),
    "placed_done": sum(1 for r in rows if r[4] and r[5]),
    "certificates": report["certificates"],
    "done_tiles_by_page": [g[1] for g in grids]}))
