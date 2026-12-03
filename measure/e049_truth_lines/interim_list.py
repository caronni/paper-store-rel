"""Interim, for page 7 only: the new reading's called lines and joints (from_windows' result.json
and readings.npz) written as a lab version-2 line list, which the existing door
`./confetti.py sawtooth SCAN --list LIST --list-sign loss` turns into a sawtooth file.

A lab version-2 list can say only: lines of one dot dropped at two dots a cell, and joints on one
scan axis, each a loss.  Anything else in the result stops this script with what it found.

A line's points: per band (a tile across the line) the END of its cell in scan order, by pixel
centre, `[cross, along]`: the mean, over the planes read in that band, of (the cell's measured
centre plus half the dots it keeps) and (the next cell's measured centre minus half a cell), the
dot being that tile's own median gap over k.  A point further than half a cell from the median of
its neighbouring bands' points (two on each side) is put on that median; one point at each end of
the capture's cross span is added on the straight line through the nearest five points, so nothing
is carried on from two noisy end points.
"""
import json
import sys

import numpy as np

TILE = 64


def band_points(z, axis, index, k, dots, sign):
    """Per band the END edge of page cell `index` on page axis `axis` (0 rows, 1 cols)."""
    name = "rows" if axis == 0 else "cols"
    centre, across, usable = z[f"{name}_centre_px"], z[f"{name}_across_px"], z[f"{name}_usable"]
    tile = z["tile_yx"]
    t, r = divmod(int(index), TILE)
    keeps = k - sign * dots
    by_band = {}
    for n in np.flatnonzero(tile[:, axis] == t):
        ok = usable[n]
        if not ok[r]:
            continue
        c = centre[n]
        both = ok[:-1] & ok[1:]
        if both.sum() < 8:
            continue
        gaps = np.diff(c)[both]
        direction = 1.0 if np.median(gaps) >= 0 else -1.0
        cell = float(abs(np.median(gaps)))
        dot = cell / k
        estimates = [c[r] + 0.5 * keeps * dot]           # END in scan order: the larger scan coordinate
        nxt = r + int(direction)
        if 0 <= nxt < TILE and ok[nxt]:
            estimates.append(c[nxt] - 0.5 * k * dot)
        by_band.setdefault(int(tile[n, 1 - axis]), []).append((float(across[n, r]), float(np.mean(estimates))))
    points = np.array([[np.mean([p[0] for p in v]), np.mean([p[1] for p in v])] for _b, v in sorted(by_band.items())],
                      np.float64).reshape(-1, 2)
    return points[np.argsort(points[:, 0])] if len(points) else points


def straightened(points, span, half_cell):
    """The points with outliers put on the median of their neighbours, and one point at each end of
    `span` on the straight line through the nearest five.  A printed column line is not straight
    down the page (it bows by up to 13 px on page 7, the lab's bow_px), so a point is held to its
    neighbouring bands (the two on each side), not to one line through all of them."""
    x, y = points[:, 0], points[:, 1].copy()
    n = len(points)
    local = np.array([np.median(points[max(0, i - 2): i + 3, 1]) for i in range(n)])
    moved = np.abs(y - local) > half_cell
    y = np.where(moved, local, y)

    def carried(at, sel):
        if len(sel) >= 2:
            slope, offset = np.polyfit(x[sel], y[sel], 1)
            return float(slope * at + offset)
        return float(y[sel[0]])

    first = carried(span[0], np.arange(min(5, n)))
    last = carried(span[1], np.arange(max(0, n - 5), n))
    inner = (x > span[0]) & (x < span[1])
    out = np.vstack([[span[0], first], np.column_stack([x[inner], y[inner]]), [span[1], last]])
    slope, offset = (np.polyfit(x, y, 1) if n >= 2 else (0.0, float(y[0])))
    bow = y - (slope * x + offset)
    rough = float(np.sqrt(np.mean((points[:, 1] - local) ** 2)))
    return out, int(moved.sum()), float(slope), rough, (float(bow.min()), float(bow.max()))


def main(result_path, readings_path, shape_yx, out_path):
    result = json.load(open(result_path))
    z = np.load(readings_path, allow_pickle=True)
    k = int(result["k"])
    if k != 2:
        raise SystemExit(f"a lab list models two dots a cell; the format has {k}")
    listed = {"version": 2, "scan_sha256": result["capture_id"],
              "source": {"result": str(result_path), "facts": result["facts"], "made_by": "interim_list.py"},
              "rows": {"lines": []}, "cols": {"lines": []}, "joints": {"axis": "cols", "lines": []}}
    report = {}
    for axis_call in result["call"]["axes"]:
        name = axis_call["axis"]
        axis = 0 if name == "rows" else 1
        span = (0.0, float(shape_yx[1 - axis] - 1))      # the capture's whole span across the axis
        noisy = []
        for line in axis_call["lines"]:
            if int(line["dots"]) != 1 or int(line["sign"]) != 1:
                raise SystemExit(f"{name} line at {line['index']}: {line['dots']} dots, sign {line['sign']}: "
                                 f"not expressible in a lab list")
            points = band_points(z, axis, line["index"], k, 1, 1)
            if len(points) == 0:
                raise SystemExit(f"{name} line at {line['index']}: no band holds a usable centre")
            cell = float(result["declared_cell_px"])
            polyline, moved, slope, rms, bow = straightened(points, span, 0.5 * cell)
            listed[name]["lines"].append({"index": int(line["index"]), "points": polyline.tolist(),
                                          "bands": int(len(points)), "points_put_on_the_line": moved,
                                          "rms_from_neighbours_px": round(rms, 3), "bow_px": [round(v, 2) for v in bow],
                                          "mean_dots": line.get("mean_dots"),
                                          "se_dots": line.get("se_dots")})
            noisy.append((rms, moved, len(points), line["index"], max(abs(bow[0]), abs(bow[1]))))
        report[name] = {"lines": len(listed[name]["lines"]),
                        "bands_min": min((n[2] for n in noisy), default=0),
                        "rms_from_neighbours_px_max": max((n[0] for n in noisy), default=0.0),
                        "bow_px_max": max((n[4] for n in noisy), default=0.0),
                        "points_moved": sum(n[1] for n in noisy),
                        "told": axis_call["told"], "counts": axis_call["counts"]}
    for scan_call in result["call"]["scan_axes"]:
        for joint in scan_call["joints"]:
            if joint.get("ambiguous"):
                raise SystemExit(f"an ambiguous joint at {joint['position_px']} on scan axis {scan_call['scan_axis']}")
            if int(scan_call["scan_axis"]) != 1:
                raise SystemExit(f"a joint on the scan rows at {joint['position_px']}: a lab list holds one axis")
            if float(joint["size_px"]) <= 0:
                raise SystemExit(f"a doubling joint at {joint['position_px']}: a lab list holds losses")
            listed["joints"]["lines"].append({"x_px": float(joint["position_px"]), "loss_px": float(joint["size_px"]),
                                              "bands": int(joint["bands"]), "se_px": joint.get("se_px")})
    report["joints_cols"] = len(listed["joints"]["lines"])
    json.dump(listed, open(out_path, "w"), allow_nan=False)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], (int(sys.argv[3]), int(sys.argv[4])), sys.argv[5])
