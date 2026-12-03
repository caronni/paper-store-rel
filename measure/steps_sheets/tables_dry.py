"""measure/steps_sheets/tables_dry.py: the 'Dry run' section of tables.md from the dry runs' json (2026-11-23).

Reads only scratch/steps-sheets/dry/<entry>/<capture12>/findings.json (dryrun.py one) and
scratch/steps-sheets/dry/<entry>/check.json (dryrun.py check); every number below is read there.
DRY_ROOT names another root beside dry/ (the gated run of 2026-11-23: dry-42f04866).

The overwritten before capture (2026-11-23): the orchestrator re-ran one capture of the before
root, ab-k-e048-strips-2400's c1fd98a63edd, through the gated row as a check before DRY_ROOT
existed, so that folder of dry/ holds the gated row's output. A folder of dry/ whose event.json
carries the gate's schedule verdicts is read instead from the before decode of the same tree
(runs/<entry>-5bab6779.<pid>/events.jsonl: its StepsMeasured, SurveyDone and CaptureOpen for that
capture, equal to the dry run's as D0's check.json shows), and the cells that event does not carry
(the areas, the joints' readings by region, the dry process's cpu) are read from this file as
committed at 15746db3, marked with a dagger; the dry process's wall and peak RSS from the before
dry run's own end line in dry/logs/dry.log (the last for that capture written before the folder
was overwritten); the section names both under its heading.
Replaces the section from its '## Dry run' heading to the end of tables.md (tables.py writes the
sections before it; run this after tables.py), or writes tables.md with it alone.

D0 the dry event against the decode's, for the decoded entries.
D1 per capture: regions (count, areas), axes measured and refusal reasons, lines by kind and by
   signed / unsigned, joints, the device pitch range over regions, regions the declared check
   refused, the dry run's wall and peak RSS.
D2 the joints across regions, captures with more than one region: the merged joints (one device
   cell, the row's own merge, `steps.capture_joints`) by how many regions read them.
D3 the e049 pages, the twin against the stepped page: lines signed / unsigned and joints per axis.
D4 the cost per capture: the native size, the ingest's, the survey's and the steps job's cpu, the
   dry process's wall, cpu and peak RSS; then by dpi the median and range of the steps job's cpu.

usage: python measure/steps_sheets/tables_dry.py
"""
from __future__ import annotations

import collections
import datetime
import json
import os
import pathlib
import re
import statistics
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import captures  # noqa: E402

DRY_NAME = os.environ.get("DRY_ROOT", "dry")  #: the dry run read (the gated run of 2026-11-23: dry-42f04866)
DRY = ROOT / "scratch" / "steps-sheets" / DRY_NAME
HEAD = "## Dry run"
#: the before tree and the commit that holds the before tables (the overwritten capture's fallback)
TAG_BEFORE = "5bab6779"
COMMITTED = "15746db3"
DAG = "†"
PAIRS = (("e049-1200-p3-twin", "e049-1200-p3"), ("e049-1200-p7-twin", "e049-1200-p7"),
         ("e049-2400-p7-twin", "e049-2400-p7"))
AXES = ("rows", "cols")


def category(reason: str) -> str:
    """A short name for a region axis's refusal (the full reasons stay in findings.json)."""
    r = reason.lower()
    if "departs from the declared cell pitch" in r:
        return "off the declared pitch"
    if "does not hold the lattice's phase" in r:
        return "k-th power phase not held"
    if "pass-1 band" in r and ("smaller" in r or "fewer" in r or "no band" in r):
        return "smaller than a pass-1 band"
    if "outside" in r and "pitch" in r:
        return "device pitch out of range"
    return reason.split(":")[0].split("(")[0].strip()[:48] or "?"


def load():
    rows = []
    for s in captures.SHEETS:
        for i, c in enumerate(s["captures"]):
            found = None
            d = DRY / s["name"]
            if d.is_dir():
                for sub in sorted(d.iterdir()):
                    f = sub / "findings.json"
                    if sub.is_dir() and f.is_file():
                        j = json.loads(f.read_text())
                        if j["path"] == c["path"]:
                            found = j
                            if DRY_NAME == "dry" and gated(json.loads((sub / "event.json").read_text())):
                                found = dict(found, _fallback=fallback(s["name"], i, sub, j))
            rows.append((s["name"], i, c, found))
    return rows


def gated(event: dict) -> bool:
    """The event was written by the gated row (42f04866 on): its axes carry the schedule verdicts."""
    return any(isinstance(event.get(ax), dict) and "schedule" in event[ax] for ax in AXES)


def decode_record(entry: str, capture: str):
    """The before decode's (runs/<entry>-TAG_BEFORE.<pid>) StepsMeasured, SurveyDone and CaptureOpen."""
    runs = sorted(p for p in (ROOT / "scratch" / "steps-sheets" / "runs").glob(f"{entry}-{TAG_BEFORE}.*") if p.is_dir())
    for run in reversed(runs):
        got = {}
        for line in open(run / "events.jsonl"):
            if capture not in line[:300]:
                continue
            e = json.loads(line)
            if e.get("capture") == capture and e.get("type") in ("StepsMeasured", "SurveyDone", "CaptureOpen"):
                got[e["type"]] = e
        if "StepsMeasured" in got:
            return run, got
    return None, {}


def refusals(reason: str) -> dict:
    """{region: reason} from an axis's reason, 'region N: ...; region M: ...' (the row's own form)."""
    segs = [x for x in re.split(r"(?:^|; )(?=region \d+: )", reason or "") if x]
    return {int(m.group(1)): x[m.end():] for x in segs for m in [re.match(r"region (\d+): ", x)] if m}


_COMMITTED_TEXT = None


def committed_rows(table: str, entry: str, cap12: str, n: int) -> list[list[str]]:
    """The n rows of `table` (a '### Dn' heading) for entry / capture in tables.md as committed."""
    global _COMMITTED_TEXT
    if _COMMITTED_TEXT is None:
        _COMMITTED_TEXT = subprocess.run(["git", "-C", str(ROOT), "show", f"{COMMITTED}:measure/steps_sheets/tables.md"],
                                         capture_output=True, text=True, check=True).stdout
    lines = _COMMITTED_TEXT.splitlines()
    start = next(i for i, x in enumerate(lines) if x.startswith(f"### {table} "))
    for i in range(start, len(lines)):
        if lines[i].startswith(f"| {entry} | {cap12} |"):
            return [[c.strip() for c in lines[i + k].strip().strip("|").split("|")] for k in range(n)]
    raise KeyError(f"{table} {entry} {cap12} not in tables.md at {COMMITTED}")


def before_log(entry: str, index: int, cap12: str, before: str) -> dict:
    """The before dry run's end line for a capture in dry/logs/dry.log, the last written before `before`
    (an ISO time): {'line': its time, 'wall_s', 'rss_gib'}."""
    pat = re.compile(r"^(\S+) end " + re.escape(f"{entry} {index}") + r" rc=0 .*\b" + re.escape(cap12)
                     + r"\b.* wall ([0-9.]+) s rss ([0-9.]+) GiB")
    got = None
    for line in (DRY / "logs" / "dry.log").read_text().splitlines():
        m = pat.match(line)
        if m and m.group(1) < before:
            got = dict(line=m.group(1), wall_s=float(m.group(2)), rss_gib=float(m.group(3)))
    if got is None:
        raise SystemExit(f"{entry} {index} {cap12}: no before end line in {DRY / 'logs' / 'dry.log'}")
    return got


def fallback(entry: str, index: int, folder: pathlib.Path, gated_findings: dict) -> dict:
    """The before of an overwritten capture: the decode's events, and the committed rows for the rest."""
    cap = gated_findings["capture"]
    run, got = decode_record(entry, cap)
    if run is None:
        raise SystemExit(f"{folder}: gated, and no before decode of {entry} carries its StepsMeasured")
    ev, sv, op = got["StepsMeasured"], got.get("SurveyDone") or {}, got.get("CaptureOpen") or {}
    axes = {}
    for ax in AXES:
        a = ev[ax]
        axes[ax] = dict(measured=bool(a["measured"]), kind=list(a.get("line_kind") or []),
                        sign=[int(x) for x in a.get("line_sign") or []], joints=len(a.get("joints") or []),
                        pitch={int(r): float(p) for r, p in a.get("pitch_px") or []}, refused=refusals(a.get("reason")))
    # upstream of the gate (the survey, pass 1's device pitches): the folder's against the decode's
    fsurvey = json.loads((folder / "survey.json").read_text())
    survey_equal = [r for r in fsurvey.get("regions", [])] == [r for r in sv.get("regions", [])]
    pitch_equal = all({r["region"]: r["device_pitch_px"] for r in gated_findings[ax]["regions"] if r["device_pitch_px"]}
                      == axes[ax]["pitch"] for ax in AXES)
    when = datetime.datetime.fromtimestamp((folder / "event.json").stat().st_mtime, datetime.timezone.utc)
    return dict(run=run, capture=cap, dpi=float(op.get("dpi")), shape=op.get("shape_yx"), k=ev.get("k"),
                n_regions=int(sv.get("n_regions")), axes=axes, survey_equal=survey_equal, pitch_equal=pitch_equal,
                written=when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                log=before_log(entry, index, cap[:12], when.strftime("%Y-%m-%dT%H:%M:%SZ")),
                d1=committed_rows("D1", entry, cap[:12], 2), d2=committed_rows("D2", entry, cap[:12], 2),
                d4=committed_rows("D4", entry, cap[:12], 1))


def fallback_note(rows) -> list[str]:
    out = []
    for name, i, c, j in rows:
        fb = (j or {}).get("_fallback")
        if fb:
            out.append(f"Capture {fb['capture'][:12]} of {name}: its folder here holds the gated row's output "
                       f"(event.json carries the gate's schedule verdicts; written {fb['written']}), so its rows "
                       f"below are read from the before decode's events (`{fb['run'].relative_to(ROOT)}/events.jsonl`: "
                       f"StepsMeasured, SurveyDone, CaptureOpen), and the cells marked {DAG} from this table as "
                       f"committed at {COMMITTED} (`git show {COMMITTED}:measure/steps_sheets/tables.md`); its dry process's "
                       f"wall and peak RSS (D1, D4) from the before dry run's end line in "
                       f"`scratch/steps-sheets/{DRY_NAME}/logs/dry.log` ({fb['log']['line']}). Upstream of "
                       f"the gate the folder agrees with the decode: the survey's regions "
                       f"{'equal' if fb['survey_equal'] else 'DIFFER'}, the regions' device pitches "
                       f"{'equal' if fb['pitch_equal'] else 'DIFFER'} on both axes.")
    return out + [""] if out else []


def lines_split(ax):
    kinds = collections.Counter(l["kind"] for l in ax["lines"])
    signed = sum(1 for l in ax["lines"] if l["sign"] != 0)
    loss = sum(1 for l in ax["lines"] if l["sign"] == 1)
    gain = sum(1 for l in ax["lines"] if l["sign"] == -1)
    return kinds, signed, loss, gain, len(ax["lines"]) - signed


def pitch_range(ax):
    p = [r["device_pitch_px"] for r in ax["regions"] if r["device_pitch_px"]]
    return (f"{min(p):.3f}–{max(p):.3f}" if p else "–"), len(p)


def d0():
    out = ["### D0 the dry event against the decode's (same tree, same captures)", "",
           "| entry | capture | journal form | fact polylines, joints | rows lines / joints (dry = decode) | cols lines / joints |",
           "|---|---|---|---|---|---|"]
    for s in captures.SHEETS:
        f = DRY / s["name"] / "check.json"
        if not f.is_file():
            continue
        j = json.loads(f.read_text())
        for c in j["captures"]:
            cells = []
            for ax in AXES:
                n = c["counts"].get(ax, {})
                cells.append(f"{n.get('dry_lines')} / {n.get('dry_joints')} "
                             f"({n.get('decode_lines')} / {n.get('decode_joints')})")
            out.append(f"| {s['name']} | {c['capture'][:12]} | {'equal' if c['journal_equal'] else 'DIFFERS ' + ', '.join(c['differs'])} "
                       f"| {'equal' if c['fact_equal'] else 'DIFFER'} | {cells[0]} | {cells[1]} |")
    return out


def d1(rows):
    out = ["### D1 per capture", "",
           "Lines: total (line / line_with_joint), then signed (loss + gain) / unsigned. Joints: the "
           "capture's merged list. Pitch: the detector's device pitch over the regions that read one, "
           "px; held: regions whose measured axis the declared-pitch check refused (of regions). "
           "Measured: regions measured after the check / regions.", "",
           "| entry | capture | dpi | k | declared px | regions | area mm² (max / median / min) | axis | measured | lines (l / lj) | signed (+ / −) / unsigned | joints | pitch range px | held | refusals by reason | wall s | RSS GiB |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, i, c, j in rows:
        if j is None:
            out.append(f"| {name} | (capture {i}) | {c['dpi']} | | | not run | | | | | | | | | | | |")
            continue
        if j.get("_fallback"):
            out += d1_fallback(name, j["_fallback"])
            continue
        areas = [r["area_mm2"] for r in j["region_sizes"]]
        area = (f"{max(areas):.0f} / {statistics.median(areas):.0f} / {min(areas):.1f}" if areas else "–")
        for n, axn in enumerate(AXES):
            ax = j[axn]
            kinds, signed, loss, gain, unsigned = lines_split(ax)
            pr, npitch = pitch_range(ax)
            held = sum(1 for r in ax["regions"] if r["held_by_declared"])
            meas = sum(1 for r in ax["regions"] if r["measured"])
            reasons = collections.Counter(category(r["reason"]) for r in ax["regions"] if not r["measured"])
            rs = "; ".join(f"{k} {v}" for k, v in reasons.most_common()) or "–"
            head = (f"| {name} | {j['capture'][:12]} | {j['dpi']:.0f} | {j['k']} | {j['declared_pitch_px']:.3f} "
                    f"| {j['n_regions']} | {area} ") if n == 0 else "| | | | | | | "
            tail = (f"| {j['cost']['wall_s']:.0f} | {j['cost']['peak_rss_gib']:.2f} |" if n == 0 else "| | |")
            out.append(f"{head}| {axn} | {'yes' if ax['measured'] else 'no'} {meas}/{j['n_regions']} "
                       f"| {len(ax['lines'])} ({kinds.get('line', 0)} / {kinds.get('line_with_joint', 0)}) "
                       f"| {signed} ({loss} / {gain}) / {unsigned} | {len(ax['joints'])} | {pr} | {held} | {rs} {tail}")
    return out


def d1_fallback(name, fb):
    out = []
    for n, axn in enumerate(AXES):
        a = fb["axes"][axn]
        kinds = collections.Counter(a["kind"])
        signed = sum(1 for x in a["sign"] if x != 0)
        loss, gain = sum(1 for x in a["sign"] if x == 1), sum(1 for x in a["sign"] if x == -1)
        p = list(a["pitch"].values())
        pr = f"{min(p):.3f}–{max(p):.3f}" if p else "–"
        held = sum(1 for r in a["refused"].values() if category(r) == "off the declared pitch")
        meas = fb["n_regions"] - len(a["refused"])
        reasons = collections.Counter(category(r) for r in a["refused"].values())
        rs = "; ".join(f"{k} {v}" for k, v in reasons.most_common()) or "–"
        c = fb["d1"][n]
        head = (f"| {name} | {fb['capture'][:12]} | {fb['dpi']:.0f} | {fb['k']} | {c[4]}{DAG} | {fb['n_regions']} | {c[6]}{DAG} "
                if n == 0 else "| | | | | | | ")
        tail = f"| {fb['log']['wall_s']:.0f} | {fb['log']['rss_gib']:.2f} |" if n == 0 else "| | |"
        out.append(f"{head}| {axn} | {'yes' if a['measured'] else 'no'} {meas}/{fb['n_regions']} "
                   f"| {len(a['kind'])} ({kinds.get('line', 0)} / {kinds.get('line_with_joint', 0)}) "
                   f"| {signed} ({loss} / {gain}) / {len(a['kind']) - signed} | {a['joints']} | {pr} | {held} | {rs} {tail}")
    return out


def d2(rows):
    out = ["### D2 the joints across regions (captures with more than one region)", "",
           "A merged joint is the readings within one device cell of each other (the row's own merge); "
           "columns: how many distinct regions read it. Regions measured: on that axis after the check.", "",
           "| entry | capture | regions | axis | regions measured | joints | read by 1 region | by 2 | by 3 or more | most regions on one joint |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for name, i, c, j in rows:
        if j is None or j["n_regions"] < 2:
            continue
        fb = j.get("_fallback")
        if fb:
            for n, axn in enumerate(AXES):
                a, c = fb["axes"][axn], fb["d2"][n]
                head = f"| {name} | {fb['capture'][:12]} | {fb['n_regions']} " if n == 0 else "| | | "
                out.append(f"{head}| {axn} | {fb['n_regions'] - len(a['refused'])} | {a['joints']} | {c[6]}{DAG} "
                           f"| {c[7]}{DAG} | {c[8]}{DAG} | {c[9]}{DAG} |")
            continue
        for n, axn in enumerate(AXES):
            ax = j[axn]
            counts = [len(g["regions"]) for g in ax["joints"]]
            meas = sum(1 for r in ax["regions"] if r["measured"])
            head = f"| {name} | {j['capture'][:12]} | {j['n_regions']} " if n == 0 else "| | | "
            out.append(f"{head}| {axn} | {meas} | {len(counts)} | {sum(1 for x in counts if x == 1)} "
                       f"| {sum(1 for x in counts if x == 2)} | {sum(1 for x in counts if x >= 3)} "
                       f"| {max(counts) if counts else '–'} |")
    return out


def d3(rows):
    by = {name: j for name, i, c, j in rows if j is not None and i == 0}
    out = ["### D3 the e049 pages: the healthy twin against the stepped page", "",
           "Per axis: lines, signed (loss / gain) and unsigned, joints. Every line and joint on a twin is "
           "false by construction of the material.", "",
           "| page | axis | twin lines | twin signed (+ / −) / unsigned | twin joints | stepped lines | stepped signed (+ / −) / unsigned | stepped joints |",
           "|---|---|---|---|---|---|---|---|"]
    for twin, stepped in PAIRS:
        a, b = by.get(twin), by.get(stepped)
        for n, axn in enumerate(AXES):
            cells = []
            for j in (a, b):
                if j is None:
                    cells += ["not run", "", ""]
                    continue
                ax = j[axn]
                _k, signed, loss, gain, unsigned = lines_split(ax)
                cells += [str(len(ax["lines"])), f"{signed} ({loss} / {gain}) / {unsigned}", str(len(ax["joints"]))]
            out.append(f"| {stepped if n == 0 else ''} | {axn} | " + " | ".join(cells) + " |")
    return out


def d4(rows):
    out = ["### D4 the cost per capture (the dry process, three captures at a time)", "",
           "Cpu is the process's own per stage (`findings.json` cost); wall and peak RSS the process's. "
           "The steps job's cpu is the row's whole cost inside a decode (T3 has it beside the decode's total).", "",
           "| entry | capture | dpi | native Mpx | regions | ingest cpu s | survey cpu s | steps job cpu s | wall s | cpu s | peak RSS GiB |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    by_dpi = collections.defaultdict(list)
    for name, i, c, j in rows:
        if j is None:
            continue
        fb = j.get("_fallback")
        if fb:
            c = fb["d4"][0]
            by_dpi[int(fb["dpi"])].append(float(c[7]))
            mpx = fb["shape"][0] * fb["shape"][1] / 1e6
            out.append(f"| {name} | {fb['capture'][:12]} | {fb['dpi']:.0f} | {mpx:.0f} | {fb['n_regions']} | "
                       + " | ".join(f"{x}{DAG}" for x in c[5:8]) + f" | {fb['log']['wall_s']:.0f} | {c[9]}{DAG} "
                       f"| {fb['log']['rss_gib']:.2f} |")
            continue
        k = j["cost"]
        mpx = j["shape_px"][0] * j["shape_px"][1] / 1e6
        by_dpi[int(j["dpi"])].append(k["steps_job_cpu_s"])
        out.append(f"| {name} | {j['capture'][:12]} | {j['dpi']:.0f} | {mpx:.0f} | {j['n_regions']} | {k['ingest_cpu_s']:.1f} "
                   f"| {k['survey_cpu_s']:.1f} | {k['steps_job_cpu_s']:.1f} | {k['wall_s']:.0f} | {k['cpu_s']:.0f} | {k['peak_rss_gib']:.2f} |")
    out += ["", "| dpi | captures | steps job cpu s: median (min – max) |", "|---|---|---|"]
    for d in sorted(by_dpi):
        v = by_dpi[d]
        out.append(f"| {d} | {len(v)} | {statistics.median(v):.0f} ({min(v):.0f} – {max(v):.0f}) |")
    return out


def main() -> int:
    rows = load()
    section = [HEAD, "", f"From `dryrun.py` over `scratch/steps-sheets/{DRY_NAME}/` (`tables_dry.py`); no decode.", ""]
    section += fallback_note(rows)
    section += d0() + [""] + d1(rows) + [""] + d2(rows) + [""] + d3(rows) + [""] + d4(rows)
    path = HERE / "tables.md"
    old = path.read_text() if path.is_file() else ""
    if HEAD in old:
        old = old[:old.index(HEAD)]
    old = old.rstrip() + "\n\n" if old.strip() else ""
    path.write_text(old + "\n".join(section) + "\n")
    print(f"wrote {path} ({sum(1 for r in rows if r[3] is not None)} of {len(rows)} captures)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
