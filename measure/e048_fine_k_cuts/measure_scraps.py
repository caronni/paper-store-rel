"""Measure every scrap on the fine-k-cuts capture (600 dpi decimated level) and class it by DIN 66399 (paper).

e048: PYTHONPATH=src env/bin/python -I measure/e048_fine_k_cuts/measure_scraps.py <run_dir> <out.tsv>
"""
import json, sys
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull

RUN = sys.argv[1]; OUT = sys.argv[2]
MM_PER_PX = 25.4 / 600.0            # l00-g.npy is 2 px per c2 cell = 600 dpi
PX_AREA = MM_PER_PX ** 2
img = np.load(f"{RUN}/1e5423893788/l00-g.npy", mmap_mode="r")
ink = np.asarray(img) < 200                                  # black cells on white paper / white platen
ink = ndi.binary_closing(ink, structure=np.ones((7, 7)))     # fuse the 2-px cell texture (gap <= 0.25 mm)
ink = ndi.binary_fill_holes(ink)
ink = ndi.binary_opening(ink, structure=np.ones((3, 3)))     # drop dust
lab, n = ndi.label(ink)
sizes = ndi.sum(np.ones_like(lab, dtype=np.uint8), lab, index=np.arange(1, n + 1))
keep = [i + 1 for i, s in enumerate(sizes) if s * PX_AREA >= 2.0]   # >= 2 mm^2
objs = ndi.find_objects(lab)

def min_rect(mask_yx):
    pts = np.column_stack(np.nonzero(mask_yx)).astype(float)
    if len(pts) < 3: return 0.0, 0.0
    try: hull = pts[ConvexHull(pts).vertices]
    except Exception: return 0.0, 0.0
    best = (np.inf, 0, 0)
    for i in range(len(hull)):
        e = hull[(i + 1) % len(hull)] - hull[i]
        nrm = np.hypot(*e)
        if nrm == 0: continue
        u = e / nrm; v = np.array([-u[1], u[0]])
        pu = hull @ u; pv = hull @ v
        a, b = pu.max() - pu.min(), pv.max() - pv.min()
        if a * b < best[0]: best = (a * b, min(a, b), max(a, b))
    return (best[1] + 1) * MM_PER_PX, (best[2] + 1) * MM_PER_PX

# receiver regions (bbox in 2400-dpi px -> 600 dpi)
rep = json.load(open(f"{RUN}/report.json")); cf = rep["capture_facts"][0]
regions = cf["regions"]; placements = cf["placements"]
rb = []
for r in regions:
    y, x = r["origin_yx"]; h, w = r["shape_cells"]; p = r["pitch_px"]
    rb.append((r["region_index"], y / 4, x / 4, (y + h * p) / 4, (x + w * p) / 4, r["support_cells"]))

def iou(a, b):
    y0, x0, y1, x1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, y1 - y0) * max(0, x1 - x0)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0

def din_class(w, a):
    if w <= 1 and a <= 5: return "P-7"
    if w <= 1 and a <= 10: return "P-6"
    if w <= 2 and a <= 30: return "P-5"
    if w <= 6 and a <= 160: return "P-4"
    if w <= 2 or a <= 320: return "P-3"
    if w <= 6 or a <= 800: return "P-2"
    if w <= 12 or a <= 2000: return "P-1"
    return "none"

rows = []
for i in keep:
    sl = objs[i - 1]; m = lab[sl] == i
    area = m.sum() * PX_AREA
    wmm, lmm = min_rect(m)
    cb = (sl[0].start, sl[1].start, sl[0].stop, sl[1].stop)
    best = max(rb, key=lambda r: iou(cb, r[1:5]))
    score = iou(cb, best[1:5])
    rows.append(dict(comp=i, region=best[0] if score > 0.2 else None, iou=round(score, 2), area_mm2=round(area, 1),
                     width_mm=round(wmm, 2), length_mm=round(lmm, 1), cls=din_class(wmm, area),
                     poses=placements.get(str(best[0]), 0) if score > 0.2 else None,
                     y_mm=round(sl[0].start * MM_PER_PX, 1), x_mm=round(sl[1].start * MM_PER_PX, 1)))
rows.sort(key=lambda r: -r["area_mm2"])
with open(OUT, "w") as f:
    f.write("region\tcomp\tarea_mm2\twidth_mm\tlength_mm\tclass\tposes\tplaten_y_mm\tplaten_x_mm\tbbox_iou\n")
    for r in rows:
        f.write(f"{r['region']}\t{r['comp']}\t{r['area_mm2']}\t{r['width_mm']}\t{r['length_mm']}\t{r['cls']}\t{r['poses']}\t{r['y_mm']}\t{r['x_mm']}\t{r['iou']}\n")
print(f"components >= 2 mm^2: {len(rows)} (receiver regions: {len(regions)}); total inked area {sum(r['area_mm2'] for r in rows):.0f} mm^2")
matched = [r for r in rows if r["region"] is not None]
dup = {}
for r in matched: dup.setdefault(r["region"], []).append(r["comp"])
print("unmatched components:", [(r['comp'], r['area_mm2'], r['width_mm'], r['length_mm']) for r in rows if r['region'] is None])
print("regions matched by >1 component:", {k: v for k, v in dup.items() if len(v) > 1})
print("regions with no component:", sorted(set(r[0] for r in rb) - set(dup)))
from collections import Counter, defaultdict
byc = defaultdict(list)
scraps = [r for r in rows if r["region"] is not None]
for r in scraps: byc[r["cls"]].append(r)
for c in ["P-7", "P-6", "P-5", "P-4", "P-3", "P-2", "P-1", "none"]:
    if byc[c]:
        ids = sorted(r["region"] for r in byc[c])
        ws = [r["width_mm"] for r in byc[c]]; ar = [r["area_mm2"] for r in byc[c]]
        print(f"{c}: {len(byc[c])} pieces; width {min(ws):.1f}-{max(ws):.1f} mm; area {min(ar):.0f}-{max(ar):.0f} mm^2; regions {ids}")
print("\nextremes: largest", scraps[0], "\nsmallest", scraps[-1])
print("\nwidth histogram (mm, floor):", sorted(Counter(int(r["width_mm"]) for r in scraps).items()))
print("area histogram (mm^2 bands):", sorted(Counter(("<=30" if r["area_mm2"]<=30 else "<=160" if r["area_mm2"]<=160 else "<=320" if r["area_mm2"]<=320 else "<=800" if r["area_mm2"]<=800 else ">800") for r in scraps).items()))
print("\nunplaced regions:", [ (r["region"], r["area_mm2"], r["width_mm"], r["length_mm"], r["cls"]) for r in scraps if r["region"] in (78,79)])
print("\nper-class pose counts (placed poses per piece, min/median/max):")
import statistics
for c in ["P-5","P-4","P-3","P-2","P-1"]:
    ps=[r["poses"] for r in byc[c]]
    if ps: print(f"  {c}: n={len(ps)} poses min {min(ps)} median {statistics.median(ps)} max {max(ps)}; pieces with 0 poses: {sum(1 for x in ps if x==0)}")
