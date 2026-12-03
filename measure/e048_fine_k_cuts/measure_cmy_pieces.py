"""Measure every piece on every capture of a holo3 run (colour ink on the 600-dpi l00 planes), class each by
DIN 66399, join it with the receiver's regions, placements, routes, address coverage and certificates, and
match the physical pieces across captures by shape.

e048 sheet D (c2-cmy-r0547-p200@20x20, hand-cut, scanned at 1200/2400/4800 dpi), 2026-10-30:

    PYTHONPATH=src env/bin/python -I measure/e048_fine_k_cuts/measure_cmy_pieces.py <run_dir> <out_dir>

Ink = darkest of R, G, B below 200 on l00-{r,g,b}.npy (C lowers R, M lowers G, Y lowers B), 7x7 closing, holes
filled, 3x3 opening; components >= 2 mm^2; each joined to the receiver's region of best bounding-box IoU (> 0.2),
the region's box scaled from capture pixels to 600 dpi; width and length from the minimum-area rectangle over the
convex hull; DIN 66399 class at the finest level the piece satisfies.  Routes, first route, address coverage
(the AddressCoverage event after each PoseCommitted) and certificates (first certified TileOutcome per
tile-stream) come from events.jsonl; placements from report.json.

Outputs in <out_dir>: pieces-cap<o>-<dpi>dpi.tsv (one row per region with a piece), skipped-cap<o>-<dpi>dpi.tsv
(ink components the survey made no region of), piece-matches.tsv, summary.txt.

Known limits (the three readers of 2026-10-30, experiments/048-fine-k-cuts-p300.md §048.10):
- piece-matches.tsv pairs pieces across captures by shape alone (area, width, length, support; Hungarian
  assignment, tight = cost <= 2).  Among ~120 near-identical 4 x 7 mm chips about one twin in ten is wrong, and
  the per-piece "placed in k captures" tally counts loose twins too.  Piece identity by page position (locating
  each chip in the uncut scan) is the reliable route; that code is not in the tree.
- Its strip rows mean nothing when the strips lie touching in one capture and apart in another.
- "area" is inked area after closing and hole fill, not the survey's lattice-active 340-um cell area that
  MIN_AREA_MM2 (survey.py) thresholds; the "area < 9 mm2" tag on skipped components applies the survey constant to
  the measurer's quantity.  The 0.7 mm "width" tag is a proxy for the survey's 5-of-9 density rule, not a constant
  of the receiver.
- Min-area-rectangle width overstates tapered, tilted or fused pieces (fill = area / (width x length) tells);
  area / length is the better strip width.
- streams_certified counts every certified stream on any tile the piece's poses touched, from any source and
  capture; summing it over pieces double-counts.  scan_cert_tiles_here depends on the order in which the
  captures' scan jobs ran (tiles.scan never certifies a stream twice).
"""
import json, sys, os, collections, statistics
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
from scipy.optimize import linear_sum_assignment

RUN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
MM_PER_PX = 25.4 / 600.0           # l00 is 2 px per c2 cell = 600 dpi on every capture
PX_AREA = MM_PER_PX ** 2
INK_T = 200                        # darkest channel below this = toner (C: low R, M: low G, Y: low B)
TILE_MM = 64 * 2 * MM_PER_PX       # 5.42 mm

rep = json.load(open(f"{RUN}/report.json"))
caps = rep["capture_facts"]
ev = [json.loads(l) for l in open(f"{RUN}/events.jsonl")]
sha2ord = {c["capture"]: c["ordinal"] for c in caps}
log_lines = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); log_lines.append(s)

# ---- events: routes, first route, address coverage per (capture ordinal, region); certificates
routes = collections.defaultdict(collections.Counter)
first_route = {}
covered = collections.defaultdict(set)          # (ord, region) -> {(ty, tx)}
pose_rows = []                                    # per pose
for i, e in enumerate(ev):
    if e["type"] == "PoseCommitted" and e.get("accepted", True):
        key = (sha2ord[e["capture"]], e["region_index"])
        routes[key][e["route"]] += 1
        first_route.setdefault(key, e["route"])
        tiles = set()
        for j in range(i + 1, min(i + 6, len(ev))):
            if ev[j]["type"] == "AddressCoverage":
                tiles = {(t[0], t[1]) for t in ev[j]["tiles"]}; break
        covered[key] |= tiles
        pose_rows.append(dict(ord=key[0], region=key[1], route=e["route"], mismatch=e.get("mismatch"), tiles=len(tiles)))
cert = {}                                          # (ty, tx, stream) -> source of first certificate
for e in ev:
    if e["type"] == "TileOutcome" and e["result"] == "certified":
        cert.setdefault((e["ty"], e["tx"], e["stream_id"]), e["source"])
scan_cert_by_cap = collections.Counter()           # scan-pass certificates attributed to the capture they read
scan_cert_tiles = collections.defaultdict(set)
for e in ev:
    if e["type"] == "JobDone" and e["plugin"] == "tiles.scan" and e["n_certificates"] > 0:
        s = e["subject"]; o = sha2ord[s[3]]
        scan_cert_by_cap[o] += e["n_certificates"]; scan_cert_tiles[o].add((s[1], s[2]))
words = [e for e in ev if e["type"] == "WordOutcome"]
P(f"run {RUN}: {len(caps)} captures; certified tile-streams {len(cert)} by source {dict(collections.Counter(cert.values()))}")
P(f"scan-pass certificates by capture: { {caps[o]['dpi']: n for o, n in sorted(scan_cert_by_cap.items())} }")
P(f"WordOutcome events: {len(words)}; poses {len(pose_rows)}; routes overall {dict(collections.Counter(p['route'] for p in pose_rows))}")

# ---- geometry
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

def din_class(w, a):
    if w <= 1 and a <= 5: return "P-7"
    if w <= 1 and a <= 10: return "P-6"
    if w <= 2 and a <= 30: return "P-5"
    if w <= 6 and a <= 160: return "P-4"
    if w <= 2 or a <= 320: return "P-3"
    if w <= 6 or a <= 800: return "P-2"
    if w <= 12 or a <= 2000: return "P-1"
    return "none"
CLASS_ORDER = ["P-7", "P-6", "P-5", "P-4", "P-3", "P-2", "P-1", "none"]

# ---- per capture
pieces = {}        # ord -> {region: piece dict}  (largest component matched to the region)
skipped = {}       # ord -> list of components without a region
for c in caps:
    o = c["ordinal"]; sha12 = c["capture"][:12]; s = c["dpi"] / 600.0
    r = np.load(f"{RUN}/{sha12}/l00-r.npy", mmap_mode="r"); g = np.load(f"{RUN}/{sha12}/l00-g.npy", mmap_mode="r"); b = np.load(f"{RUN}/{sha12}/l00-b.npy", mmap_mode="r")
    mn = np.minimum(np.minimum(np.asarray(r), np.asarray(g)), np.asarray(b))
    ink = mn < INK_T
    ink = ndi.binary_closing(ink, structure=np.ones((7, 7)))
    ink = ndi.binary_fill_holes(ink)
    ink = ndi.binary_opening(ink, structure=np.ones((3, 3)))
    lab, n = ndi.label(ink); objs = ndi.find_objects(lab)
    sizes = ndi.sum(np.ones_like(lab, dtype=np.uint8), lab, index=np.arange(1, n + 1))
    rb = []
    for rg in c["regions"]:
        y, x = rg["origin_yx"]; h, w = rg["shape_cells"]; p = rg["pitch_px"]
        rb.append((rg["region_index"], y / s, x / s, (y + h * p) / s, (x + w * p) / s, rg["support_cells"]))
    comps = []
    for i in range(1, n + 1):
        if sizes[i - 1] * PX_AREA < 2.0: continue
        sl = objs[i - 1]; m = lab[sl] == i; area = float(m.sum() * PX_AREA)
        cb = (sl[0].start, sl[1].start, sl[0].stop, sl[1].stop)
        best = max(rb, key=lambda q: iou(cb, q[1:5])); sc = iou(cb, best[1:5])
        wmm, lmm = min_rect(m)
        cy, cx = ndi.center_of_mass(m); cy = (sl[0].start + cy) * MM_PER_PX; cx = (sl[1].start + cx) * MM_PER_PX
        comps.append(dict(comp=i, area=area, width=wmm, length=lmm, cls=din_class(wmm, area), cy=cy, cx=cx,
                          bbox_h=(sl[0].stop - sl[0].start) * MM_PER_PX, bbox_w=(sl[1].stop - sl[1].start) * MM_PER_PX,
                          region=best[0] if sc > 0.2 else None, iou=sc, support=best[5] if sc > 0.2 else None))
    byreg = collections.defaultdict(list)
    for q in comps:
        if q["region"] is not None: byreg[q["region"]].append(q)
    out = {}
    for rid, lst in byreg.items():
        q = max(lst, key=lambda z: z["area"])
        key = (o, rid)
        rts = routes.get(key, collections.Counter())
        cov = covered.get(key, set())
        cs = sum(1 for (ty, tx, st) in cert if (ty, tx) in cov)
        cs_scan_here = sum(1 for (ty, tx) in cov if (ty, tx) in scan_cert_tiles[o])
        out[rid] = dict(q, n_comps=len(lst), poses=c["placements"].get(str(rid), 0), first_route=first_route.get(key),
                        words=rts.get("word", 0), cold=rts.get("correlation", 0), chain=rts.get("chain", 0),
                        tiles_covered=len(cov), streams_certified=cs, scan_cert_tiles_here=cs_scan_here)
    pieces[o] = out
    skipped[o] = [q for q in comps if q["region"] is None]
    no_comp = sorted(set(q[0] for q in rb) - set(out))
    inked = sum(q["area"] for q in comps)
    P(f"\n=== capture {o}: {c['dpi']:.0f} dpi, {len(c['regions'])} regions, {len(comps)} ink components >= 2 mm2, inked area {inked:.0f} mm2 "
      f"({100 * inked / 11750:.0f}% of the 11,750 mm2 field); {len(out)} regions with a piece, {sum(1 for v in byreg.values() if len(v) > 1)} regions holding >1 component, "
      f"{len(no_comp)} regions with no component {no_comp}")
    P(f"  components the survey did not make a region of: {len(skipped[o])}")
    for q in sorted(skipped[o], key=lambda z: -z["area"]):
        why = []
        if q["area"] < 9: why.append("area < 9 mm2")
        if q["width"] < 0.7: why.append("width < 0.7 mm")
        P(f"    comp {q['comp']}: {q['width']:.2f} x {q['length']:.1f} mm, {q['area']:.1f} mm2, {q['cls']}, at platen ({q['cy']:.0f}, {q['cx']:.0f}) mm, best bbox IoU {q['iou']:.2f}; {' & '.join(why) or 'above both survey floors'}")
    cls = collections.Counter(v["cls"] for v in out.values())
    P(f"  DIN classes of the {len(out)} pieces: " + ", ".join(f"{k} {cls[k]}" for k in CLASS_ORDER if cls[k]))
    for k in CLASS_ORDER:
        lst = [v for v in out.values() if v["cls"] == k]
        if not lst: continue
        ws = [v["width"] for v in lst]; ar = [v["area"] for v in lst]; ls_ = [v["length"] for v in lst]
        P(f"    {k}: {len(lst)} pieces; width {min(ws):.1f}-{max(ws):.1f} mm (median {statistics.median(ws):.1f}); length median {statistics.median(ls_):.0f} mm; area {min(ar):.0f}-{max(ar):.0f} mm2 (median {statistics.median(ar):.0f}); "
          f"placed {sum(1 for v in lst if v['poses'])}/{len(lst)}; first route word {sum(1 for v in lst if v['first_route']=='word')}, cold {sum(1 for v in lst if v['first_route']=='correlation')}")
    big = max(out.values(), key=lambda v: v["area"]); small = min(out.values(), key=lambda v: v["area"])
    P(f"  largest piece: region {big['region']} {big['width']:.1f} x {big['length']:.0f} mm, {big['area']:.0f} mm2, {big['n_comps']} components, {big['poses']} poses; smallest: region {small['region']} {small['width']:.2f} x {small['length']:.1f} mm, {small['area']:.0f} mm2, {small['poses']} poses")
    P(f"  set classed by its largest particle: {big['cls']}")
    placed = [v for v in out.values() if v["poses"]]; unpl = [v for v in out.values() if not v["poses"]]
    P(f"  placed {len(placed)} pieces, unplaced {len(unpl)}; narrowest placed {min(v['width'] for v in placed):.2f} mm; widest unplaced {max((v['width'] for v in unpl), default=0):.2f} mm")
    P(f"  first route of the placed pieces: {dict(collections.Counter(v['first_route'] for v in placed))}; pieces with a word anywhere: {sum(1 for v in placed if v['words'])}, narrowest with a word {min((v['width'] for v in placed if v['words']), default=float('nan')):.2f} mm")
    P(f"  narrowest cold-first placements: " + "; ".join(f"r{v['region']} {v['width']:.2f} x {v['length']:.1f} mm" for v in sorted((v for v in placed if v['first_route']=='correlation'), key=lambda v: v['width'])[:4]))
    P(f"  unplaced pieces: " + "; ".join(f"r{v['region']} {v['width']:.2f} x {v['length']:.1f} mm {v['area']:.0f} mm2 {v['cls']}" for v in sorted(unpl, key=lambda v: -v["width"])))
    # yield
    tot_cov = sum(v["tiles_covered"] for v in out.values()); tot_cert = sum(v["streams_certified"] for v in out.values())
    P(f"  address coverage: {len(set().union(*(covered.get((o, rid), set()) for rid in out)))} distinct tiles addressed by this capture; tile-streams certified (any source) among them {sum(1 for (ty, tx, st) in cert if (ty, tx) in set().union(*(covered.get((o, rid), set()) for rid in out)))}; scan-pass certs read from this capture {scan_cert_by_cap[o]}")
    # width bands
    bands = [("< 2", 0, 2), ("2-3", 2, 3), ("3-3.5", 3, 3.5), ("3.5-4.5", 3.5, 4.5), ("4.5-6", 4.5, 6), ("> 6", 6, 1e9)]
    P("  placement by width (this capture alone): " + "; ".join(f"{nm} mm: {sum(1 for v in out.values() if lo <= v['width'] < hi and v['poses'])}/{sum(1 for v in out.values() if lo <= v['width'] < hi)}" for nm, lo, hi in bands))
    with open(f"{OUT}/pieces-cap{o}-{c['dpi']:.0f}dpi.tsv", "w") as f:
        cols = ["region", "comp", "n_comps", "area", "width", "length", "cls", "support", "cy", "cx", "poses", "first_route", "words", "cold", "chain", "tiles_covered", "streams_certified", "scan_cert_tiles_here", "iou"]
        f.write("\t".join(cols) + "\n")
        for v in sorted(out.values(), key=lambda v: -v["area"]):
            f.write("\t".join(f"{v[k]:.2f}" if isinstance(v[k], float) else str(v[k]) for k in cols) + "\n")
    with open(f"{OUT}/skipped-cap{o}-{c['dpi']:.0f}dpi.tsv", "w") as f:
        f.write("comp\tarea\twidth\tlength\tcls\tcy\tcx\tiou\n")
        for q in sorted(skipped[o], key=lambda z: -z["area"]):
            f.write(f"{q['comp']}\t{q['area']:.1f}\t{q['width']:.2f}\t{q['length']:.1f}\t{q['cls']}\t{q['cy']:.1f}\t{q['cx']:.1f}\t{q['iou']:.2f}\n")

# ---- cross-capture matching
def match(oa, ob, use_position):
    A = sorted(pieces[oa]); B = sorted(pieces[ob])
    def feat(v): return np.array([v["area"], v["width"], v["length"], v["support"] or 0, v["cy"], v["cx"]], float)
    FA = np.array([feat(pieces[oa][i]) for i in A]); FB = np.array([feat(pieces[ob][j]) for j in B])
    scale = np.array([15.0, 0.6, 2.5, 1500.0, 1.5 if use_position else 1e9, 1.5 if use_position else 1e9])
    cost = np.sqrt((((FA[:, None, :] - FB[None, :, :]) / scale) ** 2).sum(-1))
    ri, ci = linear_sum_assignment(cost)
    pairs = {A[i]: (B[j], float(cost[i, j])) for i, j in zip(ri, ci)}
    return pairs

ords = sorted(pieces)
dpi_of = {c["ordinal"]: c["dpi"] for c in caps}
# the reference layout: the capture with the most regions (pieces lying apart)
ref = max(ords, key=lambda o: len(pieces[o]))
P(f"\n=== cross-capture matching; reference capture {ref} ({dpi_of[ref]:.0f} dpi, {len(pieces[ref])} pieces)")
twins = {}
for o in ords:
    if o == ref: continue
    pr = match(ref, o, use_position=False)
    tight = sum(1 for _, (_, cst) in pr.items() if cst <= 2.0)
    P(f"  ref -> capture {o} ({dpi_of[o]:.0f} dpi): {len(pr)} assignments, {tight} tight (cost <= 2), {len(pr) - tight} loose; unmatched in ref {len(pieces[ref]) - len(pr)}, in capture {o} {len(pieces[o]) - len(pr)}")
    twins[o] = pr
# the two same-layout captures against each other by position
same = [o for o in ords if o != ref]
if len(same) == 2:
    pr = match(same[0], same[1], use_position=True)
    tight = sum(1 for _, (_, cst) in pr.items() if cst <= 2.0)
    P(f"  capture {same[0]} -> capture {same[1]} by position and shape: {len(pr)} assignments, {tight} tight; "
      f"unmatched {len(pieces[same[0]]) - len(pr)} / {len(pieces[same[1]]) - len(pr)}")
    loose = [(a, b, round(cst, 2)) for a, (b, cst) in pr.items() if cst > 2.0]
    P(f"    loose pairs: {loose[:12]}")

rows = []
for rid, v in pieces[ref].items():
    row = dict(ref_region=rid, width=v["width"], length=v["length"], area=v["area"], cls=v["cls"], placed={ref: bool(v["poses"])}, poses={ref: v["poses"]},
               first={ref: v["first_route"]}, twin={}, cost={}, widths=[v["width"]])
    for o in twins:
        if rid in twins[o]:
            b, cst = twins[o][rid]; w = pieces[o][b]
            row["twin"][o] = b; row["cost"][o] = cst; row["placed"][o] = bool(w["poses"]); row["poses"][o] = w["poses"]; row["first"][o] = w["first_route"]
            if cst <= 2.0: row["widths"].append(w["width"])
    row["min_width"] = min(row["widths"])
    rows.append(row)
with open(f"{OUT}/piece-matches.tsv", "w") as f:
    f.write("ref_region\tcls\tarea\twidth\tlength\tmin_width\t" + "\t".join(f"twin{o}\tcost{o}\tposes{o}\tfirst{o}" for o in sorted(twins)) + f"\tposes{ref}\tfirst{ref}\n")
    for r in sorted(rows, key=lambda r: -r["area"]):
        f.write(f"{r['ref_region']}\t{r['cls']}\t{r['area']:.1f}\t{r['width']:.2f}\t{r['length']:.1f}\t{r['min_width']:.2f}\t" +
                "\t".join(f"{r['twin'].get(o, '')}\t{r['cost'].get(o, float('nan')):.2f}\t{r['poses'].get(o, '')}\t{r['first'].get(o, '')}" for o in sorted(twins)) +
                f"\t{r['poses'][ref]}\t{r['first'][ref]}\n")
nplaced = collections.Counter(sum(1 for o in r["placed"] if r["placed"][o]) for r in rows)
P(f"  pieces (ref layout) by the number of captures that placed them: {dict(sorted(nplaced.items()))} (of {len(caps)} captures; a piece without a twin in a capture counts as not placed there)")
bands = [("< 2", 0, 2), ("2-3", 2, 3), ("3-3.5", 3, 3.5), ("3.5-4.5", 3.5, 4.5), ("4.5-6", 4.5, 6), ("> 6", 6, 1e9)]
P("  placement by width (min width over tight twins) | pieces | placed in all | in some | in none")
for nm, lo, hi in bands:
    sel = [r for r in rows if lo <= r["min_width"] < hi]
    allp = sum(1 for r in sel if all(r["placed"].values()) and len(r["placed"]) == len(caps))
    none = sum(1 for r in sel if not any(r["placed"].values()))
    P(f"    {nm} mm | {len(sel)} | {allp} | {len(sel) - allp - none} | {none}")
P(f"  never placed in any capture: " + "; ".join(f"ref r{r['ref_region']} {r['width']:.2f} x {r['length']:.1f} mm {r['area']:.0f} mm2 {r['cls']} twins {r['twin']}" for r in rows if not any(r["placed"].values())))
P(f"  placed in some captures only: " + "; ".join(f"ref r{r['ref_region']} {r['width']:.2f} x {r['length']:.1f} mm {r['cls']} placed {{{', '.join(f'{dpi_of[o]:.0f}:{int(p)}' for o, p in sorted(r['placed'].items()))}}}" for r in rows if any(r["placed"].values()) and not (all(r["placed"].values()) and len(r["placed"]) == len(caps))))
# yield per class in ref
P("\n=== tile yield per piece, reference capture: class | pieces | tiles addressed | tile-streams certified (any source) | per piece median")
for k in CLASS_ORDER:
    lst = [v for v in pieces[ref].values() if v["cls"] == k]
    if not lst: continue
    P(f"    {k} | {len(lst)} | {sum(v['tiles_covered'] for v in lst)} | {sum(v['streams_certified'] for v in lst)} | {statistics.median(v['streams_certified'] for v in lst)}")
# word statistics
P(f"\n=== words: {len(words)} WordOutcome events; errors {[w['errors'] for w in words]}; sites {[w['sites'] for w in words]}")
P(f"first-route of placed (capture, piece) pairs over all captures: {dict(collections.Counter(v['first_route'] for o in pieces for v in pieces[o].values() if v['poses']))}")
P(f"pose mismatch, cold poses: median {statistics.median(p['mismatch'] for p in pose_rows if p['route']=='correlation'):.3f}, max {max(p['mismatch'] for p in pose_rows if p['route']=='correlation'):.3f}")
with open(f"{OUT}/summary.txt", "w") as f: f.write("\n".join(log_lines) + "\n")
