"""Match the physical pieces across the two captures of a run by shape, and compare placement per piece per capture.

e048: PYTHONPATH=src env/bin/python -I measure/e048_fine_k_cuts/compare_captures.py <run_dir> <out.tsv>
"""
import json, sys, collections
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
from scipy.optimize import linear_sum_assignment

RUN = sys.argv[1]; OUT = sys.argv[2]
MM_PER_PX = 25.4 / 600.0; PX_AREA = MM_PER_PX ** 2
rep = json.load(open(f"{RUN}/report.json"))
caps = rep["capture_facts"]
print("captures:", [(c["ordinal"], c["capture"][:12], len(c["regions"]), len(c["placements"])) for c in caps])

def min_rect(mask):
    pts = np.column_stack(np.nonzero(mask)).astype(float)
    if len(pts) < 3: return 0.0, 0.0
    try: hull = pts[ConvexHull(pts).vertices]
    except Exception: return 0.0, 0.0
    best = (np.inf, 0, 0)
    for i in range(len(hull)):
        e = hull[(i + 1) % len(hull)] - hull[i]; n = np.hypot(*e)
        if n == 0: continue
        u = e / n; v = np.array([-u[1], u[0]]); pu = hull @ u; pv = hull @ v
        a, b = pu.max() - pu.min(), pv.max() - pv.min()
        if a * b < best[0]: best = (a * b, min(a, b), max(a, b))
    return (best[1] + 1) * MM_PER_PX, (best[2] + 1) * MM_PER_PX

def iou(a, b):
    y0, x0, y1, x1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, y1 - y0) * max(0, x1 - x0)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0

def measure(cap):
    sha12 = cap["capture"][:12]
    img = np.load(f"{RUN}/{sha12}/l00-g.npy", mmap_mode="r")
    ink = np.asarray(img) < 200
    ink = ndi.binary_fill_holes(ndi.binary_closing(ink, structure=np.ones((7, 7))))
    ink = ndi.binary_opening(ink, structure=np.ones((3, 3)))
    lab, n = ndi.label(ink); objs = ndi.find_objects(lab)
    rb = []
    for r in cap["regions"]:
        y, x = r["origin_yx"]; h, w = r["shape_cells"]; p = r["pitch_px"]
        rb.append((r["region_index"], y / 4, x / 4, (y + h * p) / 4, (x + w * p) / 4))
    out = {}
    for i in range(1, n + 1):
        sl = objs[i - 1]; m = lab[sl] == i; area = m.sum() * PX_AREA
        if area < 2.0: continue
        cb = (sl[0].start, sl[1].start, sl[0].stop, sl[1].stop)
        best = max(rb, key=lambda r: iou(cb, r[1:5])); sc = iou(cb, best[1:5])
        if sc <= 0.2: continue
        wmm, lmm = min_rect(m)
        if best[0] in out and out[best[0]]["area"] >= area: continue
        out[best[0]] = dict(area=area, width=wmm, length=lmm, support=next(r["support_cells"] for r in cap["regions"] if r["region_index"] == best[0]),
                            poses=cap["placements"].get(str(best[0]), 0))
    return out

M = [measure(c) for c in caps]
print("measured regions per capture:", [len(m) for m in M], "of", [len(c["regions"]) for c in caps])

# pose routes per (capture ordinal, region) from events
sha2ord = {c["capture"]: c["ordinal"] for c in caps}
routes = collections.defaultdict(collections.Counter)
for line in open(f"{RUN}/events.jsonl"):
    e = json.loads(line)
    if e.get("type") == "PoseCommitted" and e.get("accepted", True):
        routes[(sha2ord[e["capture"]], e["region_index"])][e["route"]] += 1

# shape matching capture 0 <-> capture 1
A = sorted(M[0]); B = sorted(M[1])
def feat(m): return np.array([m["area"], m["width"], m["length"], m["support"]], float)
FA = np.array([feat(M[0][i]) for i in A]); FB = np.array([feat(M[1][j]) for j in B])
scale = np.array([15.0, 0.6, 2.5, 1500.0])   # tolerances: mm^2, mm, mm, cells
cost = np.sqrt((((FA[:, None, :] - FB[None, :, :]) / scale) ** 2).sum(-1))
ri, ci = linear_sum_assignment(cost)
pairs = [(A[i], B[j], cost[i, j]) for i, j in zip(ri, ci)]
good = [(a, b, c) for a, b, c in pairs if c <= 2.0]
amb = [(a, b, c) for a, b, c in pairs if c > 2.0]
unA = sorted(set(A) - {a for a, _, _ in pairs}); unB = sorted(set(B) - {b for _, b, _ in pairs})
print(f"shape matches: {len(good)} confident (cost<=2), {len(amb)} doubtful; unmatched in capture 0: {unA}, in capture 1: {unB}")

rows = []
for a, b, c in sorted(pairs, key=lambda t: t[2]):
    ma, mb = M[0][a], M[1][b]
    rows.append(dict(r0=a, r1=b, cost=round(c, 2), area0=round(ma["area"], 1), area1=round(mb["area"], 1), w0=round(ma["width"], 2), w1=round(mb["width"], 2),
                     l0=round(ma["length"], 1), l1=round(mb["length"], 1), poses0=ma["poses"], poses1=mb["poses"],
                     routes0=dict(routes[(0, a)]), routes1=dict(routes[(1, b)])))
with open(OUT, "w") as f:
    f.write("r0\tr1\tcost\tarea0\tarea1\tw0\tw1\tl0\tl1\tposes0\tposes1\troutes0\troutes1\n")
    for r in rows: f.write("\t".join(str(r[k]) for k in ["r0","r1","cost","area0","area1","w0","w1","l0","l1","poses0","poses1","routes0","routes1"]) + "\n")

cont = collections.Counter()
for r in rows:
    cont[("placed" if r["poses0"] else "UNPLACED", "placed" if r["poses1"] else "UNPLACED")] += 1
print("\ncontingency (capture 0 state, capture 1 state):", dict(cont))
print("\nunplaced in capture 0 -> the same piece in capture 1:")
for r in rows:
    if r["poses0"] == 0: print(f"  r0 {r['r0']:3d} ({r['w0']}x{r['l0']} mm, {r['area0']} mm2) -> r1 {r['r1']:3d} ({r['w1']}x{r['l1']} mm, {r['area1']} mm2) match cost {r['cost']}: poses1 {r['poses1']} {r['routes1']}")
print("unplaced in capture 1 -> the same piece in capture 0:")
for r in rows:
    if r["poses1"] == 0: print(f"  r1 {r['r1']:3d} ({r['w1']}x{r['l1']} mm, {r['area1']} mm2) -> r0 {r['r0']:3d} ({r['w0']}x{r['l0']} mm, {r['area0']} mm2) match cost {r['cost']}: poses0 {r['poses0']} {r['routes0']}")
print("\nunmatched regions (no shape twin):")
for i in unA: m = M[0][i]; print(f"  capture 0 r{i}: {m['width']:.2f}x{m['length']:.1f} mm, {m['area']:.1f} mm2, poses {m['poses']}")
for j in unB: m = M[1][j]; print(f"  capture 1 r{j}: {m['width']:.2f}x{m['length']:.1f} mm, {m['area']:.1f} mm2, poses {m['poses']}")
print("\ndoubtful matches (cost>2):", [(a, b, round(c, 2)) for a, b, c in amb])
