"""measure/steps_sheets/tables.py: tables.md from the runs' read.py outputs (2026-11-23).

Two steps, both read only on the run dirs and the control records:
  read   TAG   every run dir scratch/steps-sheets/runs/<name>-TAG.<pid>/ and every control record of
               captures.py through read.py, each to scratch/steps-sheets/read/<label>.json (runs with
               --facts: the CaptureSteps facts beside the events; needs the export's src on PYTHONPATH)
  tables TAG   measure/steps_sheets/tables.md from those json files only: every number is read there
T0 the chain's decodes from logs/control.log (entry, rc, wall, status), the operator signals in each
run's decode log, chain.log's stop line, and when each control's read json was written;
T1 the row's findings per sheet and axis; T2 certificates against each control at equal placements
and at equal cpu (the 1200 dpi stepped pages against their own twin of this chain); T2a the end of each
run against its controls (unique certificates and certified outcomes, ratios); T3 cpu by plugin
and the steps job's share.

usage: PYTHONPATH=scratch/steps-sheets/trees/src-<c>/src:. python measure/steps_sheets/tables.py read TAG
       python measure/steps_sheets/tables.py tables TAG
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import captures  # noqa: E402
import read as rd  # noqa: E402

SCR = ROOT / "scratch" / "steps-sheets"
READ = SCR / "read"
STREAM_ORDER = ["C", "M", "Y", "hi", "lo", "main", "K"]
#: The 1200 dpi stepped pages read against their own twin of this chain.
TWIN_OF = {"e049-1200-p3": "e049-1200-p3-twin", "e049-1200-p7": "e049-1200-p7-twin"}


def run_dir(name: str, tag: str) -> pathlib.Path | None:
    found = sorted((SCR / "runs").glob(f"{name}-{tag}.*"))
    found = [p for p in found if p.is_dir()]
    return found[-1] if found else None


def control_label(path: str) -> str:
    p = pathlib.Path(path)
    return "ctl-" + "-".join(p.parts[-2:]).replace("/", "-")


def do_read(tag: str) -> int:
    READ.mkdir(parents=True, exist_ok=True)
    for s in captures.SHEETS:
        d = run_dir(s["name"], tag)
        if d is not None and (d / "events.jsonl").is_file():
            log = SCR / "logs" / f"run-{s['name']}-{tag}.log"
            rec = rd.read(d, log, facts=True)
            rec["entry"] = s["name"]
            rec["at_cpu"] = rd.at_cpu(d, [])
            (READ / f"{s['name']}-{tag}.json").write_text(json.dumps(rec, indent=1, default=str) + "\n")
            print(f"read {d}")
        for k in s["controls"]:
            out = READ / f"{control_label(k['path'])}.json"
            if out.is_file():
                continue
            kp = pathlib.Path(k["path"])
            if not kp.is_dir():
                print(f"skip control {kp}: not on disk and no {out.name} read before")
                continue
            if (kp / "events.jsonl").is_file():
                rec = rd.read(kp, None, facts=False)
            else:  # e042: report.json and flips.tsv only
                rec = dict(run_dir=str(kp), name=kp.name, events=False,
                           report_run_done=json.loads((kp / "report.json").read_text()).get("run_done"),
                           report_plane_certs=json.loads((kp / "report.json").read_text()).get("plane_certs"),
                           flips=rd.at_cpu_flips(kp, [1e12]))
            rec.update(control=k)
            out.write_text(json.dumps(rec, indent=1, default=str) + "\n")
            print(f"read control {kp}")
    return 0


def load(label: str) -> dict | None:
    p = READ / f"{label}.json"
    return json.loads(p.read_text()) if p.is_file() else None


#: The streams of the sheet being tabled (set per sheet from its format by `keys_for`).
KEYS: list[str] = []


def keys_for(fmt: str) -> list[str]:
    f = fmt.lower()
    if "-cmy8-" in f:
        return ["C", "M", "Y"]
    if "-cmy-" in f:
        return ["hi", "lo"]
    return ["main"]


def streams(c: dict | None) -> str:
    c = dict(c or {})
    keys = list(KEYS) + sorted(k for k in c if k not in KEYS)
    if not keys:
        return "0"
    if len(keys) == 1:
        return f"{c.get(keys[0], 0):,}"
    return " / ".join(f"{c.get(k, 0):,}" for k in keys) + f" ({sum(c.values()):,})"


def at_cpu_from(rec: dict, mark: float) -> str:
    """Certificates at cumulative cpu `mark` from a read json: recomputed from its run dir's events
    (the json keeps the run dir) or, for a flips-only record, from its flips."""
    if rec.get("events") is False:
        rows = rd.at_cpu_flips(rec["run_dir"], [mark])
        hit = [r for r in rows if not r.get("end")]
        return f"{hit[0]['total']:,} (flip at {hit[0]['at_flip_cpu_s']:,.0f})" if hit else "before the first flip"
    rows = rd.at_cpu(rec["run_dir"], [mark])
    if rows[0].get("end"):
        return f"{streams(rows[0]['certs'])} (its end, {rows[0]['cpu_s']:,.0f})"
    return f"{streams(rows[0]['certs'])} at {rows[0]['placements']} placed"


def fmt_ks(d: dict) -> str:
    return ", ".join(f"{k} {v}" for k, v in d.items()) or "none"


def t0(tag: str) -> list[str]:
    """T0 from logs/control.log's end lines, each run's decode log and chain.log; the controls' read
    json files' modification times (UTC), so the record says when a control was read off its disk."""
    import datetime
    import re
    out = ["## T0. The chain's decodes (logs/control.log) and the controls' reads", "",
           "Each `end` line of `scratch/steps-sheets/logs/control.log`; operator signals are the lines "
           "`operator: signal N` in the run's decode log `logs/run-<entry>-<tag>.log`.", "",
           "| entry | end (UTC) | rc | wall s | status line | operator signals in its log |", "|---|---|---|---|---|---|"]
    cl = SCR / "logs" / "control.log"
    end = re.compile(r"^(\S+) end (\S+)-" + re.escape(tag) + r" rc=(\d+) wall (\d+) s status: (.*)$")
    for line in (cl.read_text().splitlines() if cl.is_file() else []):
        m = end.match(line)
        if not m:
            continue
        ts, name, rc, wall, status = m.groups()
        log = SCR / "logs" / f"run-{name}-{tag}.log"
        sig = [x.split(",")[0] for x in (log.read_text(errors="replace").splitlines() if log.is_file() else [])
               if x.startswith("operator: signal")]
        out.append(f"| {name} | {ts} | {rc} | {wall} | {status.replace('|', '/')} | {'; '.join(sig) or 'none'} |")
    ch = SCR / "logs" / "chain.log"
    # this tag's chain only: from its chain-start line to the next chain's (the gated chain of
    # 2026-11-23, tag 42f04866, appends its own lines after the first chain's stop)
    seg, inside = [], False
    for x in (ch.read_text().splitlines() if ch.is_file() else []):
        if " chain-start " in x:
            inside = f" tag {tag} " in x
        if inside:
            seg.append(x)
    stops = [x for x in seg if " chain stopped " in x or "chain-done" in x]
    out += ["", "chain.log's last line: " + (f"`{stops[-1]}`" if stops else "none"), "",
            "| control (read json) | its record's worktree | read json written (UTC) |", "|---|---|---|"]
    for s in captures.SHEETS:
        for k in s["controls"]:
            j = READ / f"{control_label(k['path'])}.json"
            wt = k["path"].split("/.claude/worktrees/")[1].split("/")[0] if "/.claude/worktrees/" in k["path"] else "the main checkout"
            when = (datetime.datetime.fromtimestamp(j.stat().st_mtime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                    if j.is_file() else "not read")
            out.append(f"| {j.name} | {wt} | {when} |")
    return out + [""]


def do_tables(tag: str) -> int:
    out = [f"<!-- python measure/steps_sheets/tables.py tables {tag} -->", "",
           f"# steps_sheets tables, tag {tag}", ""]
    runs = {s["name"]: load(f"{s['name']}-{tag}") for s in captures.SHEETS}
    out += t0(tag)

    out += ["## T1. The steps row's findings per sheet and axis (StepsMeasured; the fact's counts beside it)", "",
            "| sheet | capture | axis | measured | reason | device pitch px by region | lines | lines by kind/sign | joints | joints by kind/sign | fact agrees | steps job cpu s |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, r in runs.items():
        if r is None:
            out.append(f"| {name} | not decoded (dry run only, D1) | | | | | | | | | | |")
            continue
        cpu_by = {j["subject"]: j["cpu_s"] for j in r.get("steps_jobs", []) if isinstance(j.get("subject"), str)}
        facts = {f["capture"]: f for f in r.get("facts_steps") or [] if isinstance(f, dict)}
        if not r["steps"]:
            out.append(f"| {name} | - | - | no StepsMeasured event | | | | | | | | {r.get('steps_cpu_s')} |")
        for s in r["steps"]:
            f = facts.get(s["capture"])
            for ax in ("rows", "cols"):
                a = s[ax]
                agree = "-" if f is None else ("yes" if (f[ax]["lines"], f[ax]["lines_by_kind_sign"], f[ax]["joints"], f[ax]["joints_by_kind_sign"]) ==
                                               (a["lines"], a["lines_by_kind_sign"], a["joints"], a["joints_by_kind_sign"]) else "NO")
                pitch = ", ".join(f"{rg}: {px:.3f}" for rg, px in a["pitch_px"]) or "-"
                reason = (a["reason"] or "").replace("|", "/")
                reason = reason if len(reason) <= 90 else reason[:87] + "..."
                out.append(f"| {name} | {str(s['capture'])[:12]} (#{s.get('ordinal')}) | {ax} | {a['measured']} | {reason or '-'} | {pitch} | "
                           f"{a['lines']} | {fmt_ks(a['lines_by_kind_sign'])} | {a['joints']} | {fmt_ks(a['joints_by_kind_sign'])} | {agree} | "
                           f"{cpu_by.get(s['capture'], '-') if ax == 'rows' else ''} |")
    out.append("")

    out += ["## T2. Certificates against each control, at equal placements and at equal cpu", "",
            "Certificates by stream (C / M / Y, hi / lo, or the one K stream), every certified TileOutcome as the precedent counts them; "
            "cpu is the cumulative JobDone cpu in event order. At equal cpu each control is read at this run's end cpu.", ""]
    for s in captures.SHEETS:
        name = s["name"]; r = runs[name]
        if r is None:
            continue
        KEYS[:] = keys_for(s["format"])
        ctls = [(f"{k['what'].split(':')[0]} ({k['tree']}, {k['workers']} w, {k['machine']})", load(control_label(k["path"])))
                for k in s["controls"]]
        if name in TWIN_OF:
            ctls.append((f"its twin {TWIN_OF[name]} (this chain)", runs.get(TWIN_OF[name])))
        out += [f"### {name}", "",
                f"This run: {r.get('status_line') or r.get('run_done')}; {r['placements']} placements; cpu {r['cpu_s']:,} s; "
                f"workers {r.get('workers')}; unique certificates {r.get('unique_certs')}, repeats {r.get('repeat_certs')}.", ""]
        head = "| placements | this run |" + "".join(f" {c[0]} |" for c in ctls)
        out += [head, "|" + "---|" * (2 + len(ctls))]
        for m in rd.MARKS:
            if str(m) not in r["at_placements"] and not any(c[1] and str(m) in (c[1].get("at_placements") or {}) for c in ctls):
                continue
            cells = []
            for rec in [r] + [c[1] for c in ctls]:
                ap = (rec or {}).get("at_placements") or {}
                cells.append(f"{streams(ap[str(m)]['certs'])}, {ap[str(m)]['cpu_s']:,.0f} s" if str(m) in ap else "-")
            out.append(f"| {m} | " + " | ".join(cells) + " |")
        cells = [f"{streams(r['certs'])}, {r['cpu_s']:,.0f} s ({r['placements']})"]
        for _lab, rec in ctls:
            if rec is None:
                cells.append("-")
            elif rec.get("events") is False:
                cells.append(f"{streams(dict(rec.get('report_plane_certs') or []))} (report.json)")
            else:
                cells.append(f"{streams(rec['certs'])}, {rec['cpu_s']:,.0f} s ({rec['placements']})")
        out.append("| the end (placements) | " + " | ".join(cells) + " |")
        row = f"| at this run's end cpu, {r['cpu_s']:,.0f} s | {streams(r['certs'])} |"
        if ctls:
            row += " " + " | ".join(at_cpu_from(rec, r["cpu_s"]) if rec else "-" for _l, rec in ctls) + " |"
        out.append(row)
        out.append("")

    recs = [x for x in runs.values() if x] + [load(control_label(k["path"])) for s in captures.SHEETS for k in s["controls"]]
    recs = [x for x in recs if x and x.get("events") is not False]
    eq = sum(1 for x in recs if (x.get("run_done") or {}).get("certified") == x.get("unique_certs"))
    out += ["## T2a. The end of each decoded run against its controls", "",
            "Unique certificates are the distinct certified (page, tile, stream) keys, equal to RunDone's `certified` "
            f"on {eq} of the {len(recs)} records here with events; "
            "certified outcomes count every certified TileOutcome, repeats included (T2's count). The ratios are this run over the control.", "",
            "| sheet | control | status: this run / control | unique certificates: this run / control (ratio) | certified outcomes: this run / control (ratio) | placements: this run / control | cpu s: this run / control |",
            "|---|---|---|---|---|---|---|"]
    for s in captures.SHEETS:
        name = s["name"]; r = runs[name]
        if r is None:
            continue
        ctls = [(k["path"].split("/")[-2] + "/" + k["path"].split("/")[-1], load(control_label(k["path"]))) for k in s["controls"]]
        if name in TWIN_OF:
            ctls.append((f"its twin {TWIN_OF[name]}", runs.get(TWIN_OF[name])))
        if not ctls:
            out.append(f"| {name} | none | {(r.get('run_done') or {}).get('status')} | {r.get('unique_certs')} | {sum((r.get('certs') or {}).values())} | {r['placements']} | {r['cpu_s']:,.0f} |")
        for lab, c in ctls:
            if c is None or c.get("events") is False:
                out.append(f"| {name} | {lab} | {(r.get('run_done') or {}).get('status')} / - | {r.get('unique_certs')} / - | - | {r['placements']} / - | {r['cpu_s']:,.0f} / - |")
                continue
            u, uc = r.get("unique_certs") or 0, c.get("unique_certs") or 0
            a, ac = sum((r.get("certs") or {}).values()), sum((c.get("certs") or {}).values())
            out.append(f"| {name} | {lab} | {(r.get('run_done') or {}).get('status')} / {(c.get('run_done') or {}).get('status')} "
                       f"| {u:,} / {uc:,} ({u / uc if uc else float('nan'):.2f}) | {a:,} / {ac:,} ({a / ac if ac else float('nan'):.2f}) "
                       f"| {r['placements']} / {c['placements']} | {r['cpu_s']:,.0f} / {c['cpu_s']:,.0f} |")
    out.append("")

    out += ["## T3. Cpu by plugin and the steps job's share", "",
            "| sheet | cpu s | steps cpu s (share) | steps jobs | place | refine / refine.color | colour | tiles.* | other |",
            "|---|---|---|---|---|---|---|---|---|"]
    for name, r in runs.items():
        if r is None:
            out.append(f"| {name} | not decoded (dry run only, D4) | | | | | | | |")
            continue
        pl = r["plugins"]; tot = r["cpu_s"] or 1.0

        def c(keys):
            v = sum(pl[k]["cpu_s"] for k in pl if k in keys)
            return f"{v:,.0f} ({100 * v / tot:.1f} %)"
        tiles = [k for k in pl if k.startswith("tiles.")]
        named = set(tiles) | {"steps", "place", "refine", "refine.color", "color", "color.pooled_ctx"}
        other = [k for k in pl if k not in named]
        st = pl.get("steps", {"cpu_s": 0.0, "jobs": 0})
        out.append(f"| {name} | {r['cpu_s']:,.0f} | {st['cpu_s']:,.1f} ({100 * st['cpu_s'] / tot:.1f} %) | {st['jobs']} | "
                   f"{c({'place'})} | {c({'refine', 'refine.color'})} | {c({'color', 'color.pooled_ctx'})} | {c(set(tiles))} | {c(set(other))} |")
    out.append("")
    (HERE / "tables.md").write_text("\n".join(out) + "\n")
    print(f"wrote {HERE / 'tables.md'}")
    return 0


def main(argv) -> int:
    if len(argv) == 2 and argv[0] == "read":
        return do_read(argv[1])
    if len(argv) == 2 and argv[0] == "tables":
        return do_tables(argv[1])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
