"""measure/steps_sheets/pass1_table.py: the 'Pass-1 probe' section of tables.md (2026-11-23).

The orchestrator's pass-1 probe of 2026-11-23: `scratch/steps-sheets/pass1/pass1_regions.py`, run by
`pass1_all.sh` on every dry-run capture over the survey's regions (`dry/<entry>/<capture>/survey.json`),
gives per region and axis pass 1 alone as `_axis.run_bands` computes it before pass 2: the plain
line's median pitch f0, the median device pitch, their ratio f0 / device, the contrast, the
departure, and the probe's verdict against pass 1's bounds. Its outputs were copied from the
session's scratchpad into `scratch/steps-sheets/pass1/probe/` (the first probe on the strips'
capture 2 beside them as `first-probe-*.json`, equal byte for byte to the second).

Reads only scratch/steps-sheets/pass1/probe/*.json, the dry runs' findings.json (the declared pitch,
the dpi, the job's region extents and device pitches) and yesterday's port lists
(scratch/e049-steps-detector/lists/*.port.lines.json, `port_verdict.axes`: line_pitch_px, pass 1's
median plain line, over device_pitch_px, the final device pitch). Every number below is read there.

P1  per capture: region-axes, the probe's verdicts, the probe's crops equal to the job's regions,
    region-axes measured with the device pitch within 1/8 of the declared pitch ("near"; 1 px at
    8 px), the ratio over those (min / median / max), and region 0's ratio per axis beside the
    job's device pitch there.
P1b pooled by the kind of sheet (captures.py `kind`): the ratio over the near region-axes, and
    over region 0 alone.
P1c yesterday's 28 e049 scans, whole captures: the same ratio per axis, untouched against twin.

Replaces the section from its heading to the end of tables.md; run it after tables_dry.py, which
replaces from '## Dry run' to the end.

usage: python measure/steps_sheets/pass1_table.py
"""
from __future__ import annotations

import collections
import json
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import captures  # noqa: E402

SCR = ROOT / "scratch" / "steps-sheets"
PROBE = SCR / "pass1" / "probe"
DRY = SCR / "dry"
LISTS = ROOT / "scratch" / "e049-steps-detector" / "lists"
HEAD = "## Pass-1 probe"
NEAR = 1 / 8


def group(kind: str) -> str:
    k = kind.split(":")[0]
    return {"stepped": "e049 stepped, untouched", "healthy twin": "e049 healthy twins",
            "confetti cuts": "confetti cuts"}.get(k, "other healthy whole pages" if k.startswith("other printer") else k)


def mmm(v):
    return f"{min(v):.4f} / {statistics.median(v):.4f} / {max(v):.4f}" if v else "–"


def main() -> int:
    kinds = {s["name"]: s["kind"] for s in captures.SHEETS}
    rows = []
    for s in captures.SHEETS:
        d = DRY / s["name"]
        for f in sorted(d.glob("*/findings.json")) if d.is_dir() else []:
            F = json.loads(f.read_text())
            p = PROBE / f"{s['name']}-{F['capture'][:12]}.json"
            rows.append((s["name"], F, json.loads(p.read_text()) if p.is_file() else None))

    out = [HEAD, "", "The orchestrator's probe of pass 1 alone per survey region (`scratch/steps-sheets/pass1/`, "
           "`pass1_table.py`); no decode, no detector run. Ratio = the plain line's pitch f0 over the device pitch, "
           "both pass 1's medians over its bands. Near: measured by the probe with the device pitch within 1/8 of the "
           "declared pitch. Crops equal: the probe cuts each region as shape_cells x step_px, the job as its extent; "
           "where they differ the probe's crop is not the job's region (the small regions, step_px 32, at four times "
           "the job's extent). Region 0 is the survey's first region, the whole page on the whole sheets.", "",
           "### P1 per capture", "",
           "| entry | capture | dpi | declared px | region-axes | probe verdicts | crops equal (of regions) | near | ratio near (min / median / max) | region 0 rows: ratio, device px probe (job) | region 0 cols |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    pool = collections.defaultdict(lambda: dict(near=[], r0=[]))
    r0_same, r0_diff = 0, []
    for name, F, P in rows:
        cap = F["capture"][:12]
        if P is None:
            log = PROBE / f"{name}-{cap}.log"
            why = "not probed (" + ("the probe reads TIFF only; this capture is a PGM" if log.is_file() and "not a TIFF" in log.read_text() else "no output") + ")"
            out.append(f"| {name} | {cap} | {F['dpi']:.0f} | {F['declared_pitch_px']:.3f} | {why} | | | | | | |")
            continue
        decl = F["declared_pitch_px"]
        ext = {r["region"]: tuple(r["extent_px"]) for r in F["region_sizes"]}
        regs = sorted({r["region"] for r in P})
        same = sum(1 for g in regs if any((r["h"], r["w"]) == ext.get(g) for r in P if r["region"] == g))
        p0 = [r for r in P if r["region"] == 0]
        if p0 and (p0[0]["h"], p0[0]["w"]) == ext.get(0):
            r0_same += 1
        elif p0:
            dd = []
            for axn in ("rows", "cols"):
                pr = [r for r in p0 if r["axis"] == axn]
                jp = {r["region"]: r["device_pitch_px"] for r in F[axn]["regions"]}.get(0)
                dd.append(f"{axn} {pr[0]['device'] - jp:+.4f} px" if pr and jp else f"{axn} – (the job has no device pitch)")
            r0_diff.append(f"{name} {F['capture'][:12]} (probe {p0[0]['h']} x {p0[0]['w']}, job "
                           f"{' x '.join(str(v) for v in ext.get(0, ('–', '–')))}; device pitch probe minus job: {', '.join(dd)})")
        verdicts = collections.Counter(r.get("verdict") for r in P)
        near = [r["ratio"] for r in P if r.get("verdict") == "measured" and abs(r["device"] / decl - 1) < NEAR]
        g = group(kinds[name])
        pool[g]["near"] += near
        cells = []
        for axn in ("rows", "cols"):
            r0 = [r for r in P if r["region"] == 0 and r["axis"] == axn]
            job = {r["region"]: r["device_pitch_px"] for r in F[axn]["regions"]}
            if r0 and "ratio" in r0[0]:
                jp = job.get(0)
                cells.append(f"{r0[0]['ratio']:.4f} ({r0[0]['verdict']}), {r0[0]['device']:.3f} ({jp:.3f})" if jp else
                             f"{r0[0]['ratio']:.4f} ({r0[0]['verdict']}), {r0[0]['device']:.3f} (–)")
                if r0[0].get("verdict") == "measured":
                    pool[g]["r0"].append(r0[0]["ratio"])
            else:
                cells.append(r0[0].get("verdict", "–") if r0 else "–")
        vs = ", ".join(f"{k} {v}" for k, v in sorted(verdicts.items()))
        out.append(f"| {name} | {cap} | {F['dpi']:.0f} | {decl:.3f} | {len(P)} | {vs} | {same} of {len(regs)} | {len(near)} "
                   f"| {mmm(near)} | {cells[0]} | {cells[1]} |")

    n_probed = sum(1 for r in rows if r[2] is not None)
    out += ["", f"Region 0: the probe's crop equals the job's region 0 extent on {r0_same} of the {n_probed} probed captures; "
            f"it differs on {len(r0_diff)}: " + "; ".join(r0_diff) + "." if r0_diff else
            f"Region 0: the probe's crop equals the job's region 0 extent on {r0_same} of the {n_probed} probed captures."]
    out += ["", "### P1b pooled by the kind of sheet", "",
            "| kind | near region-axes | ratio near (min / median / max) | region 0 axes measured | ratio at region 0 (min / median / max) |",
            "|---|---|---|---|---|"]
    for g in ("e049 stepped, untouched", "e049 healthy twins", "other healthy whole pages", "confetti cuts"):
        v = pool.get(g)
        if v:
            out.append(f"| {g} | {len(v['near'])} | {mmm(v['near'])} | {len(v['r0'])} | {mmm(v['r0'])} |")

    out += ["", "### P1c yesterday's e049 scans, whole captures (measure/e049_steps_detector's port lists)", "",
            "`port_verdict.axes.AX`: line_pitch_px (pass 1's median plain line) over device_pitch_px (the final device pitch).", "",
            "| scans | axes | ratio (min / median / max) |", "|---|---|---|"]
    lst = collections.defaultdict(list)
    for f in sorted(LISTS.glob("stage5-cmy8-*.port.lines.json")):
        d = json.loads(f.read_text())
        a = d.get("port_verdict", {}).get("axes", {})
        key = ("twins (reinserted)" if "reinserted" in f.name else "untouched") + (" 2400" if "-2400-" in f.name else " 1200")
        for axn in ("rows", "cols"):
            x = a.get(axn) or {}
            if x.get("device_pitch_px") and x.get("line_pitch_px") and x["device_pitch_px"] == x["device_pitch_px"]:
                lst[key].append(x["line_pitch_px"] / x["device_pitch_px"])
    for key in ("untouched 2400", "untouched 1200", "twins (reinserted) 2400", "twins (reinserted) 1200"):
        if lst.get(key):
            out.append(f"| {key} | {len(lst[key])} | {mmm(lst[key])} |")

    path = HERE / "tables.md"
    old = path.read_text() if path.is_file() else ""
    if HEAD in old:
        old = old[:old.index(HEAD)]
    old = old.rstrip() + "\n\n" if old.strip() else ""
    path.write_text(old + "\n".join(out) + "\n")
    print(f"wrote {path} ({sum(1 for r in rows if r[2] is not None)} of {len(rows)} captures probed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
