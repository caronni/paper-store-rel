"""measure/steps_sheets/tables_gate.py: the 'With the gate' section of tables.md (2026-11-23).

The schedule gate (42f04866; STEP-TERMS-PLAN section 1 "The schedule gate") measured on the same 21
captures: the gated dry run under scratch/steps-sheets/dry-42f04866/ (dryrun.py with DRY_ROOT, the
export of 42f04866) against the ungated one under scratch/steps-sheets/dry/ (5bab6779), and the three
gated decodes scratch/steps-sheets/runs/<entry>-42f04866.<pid>/ against the before decodes
(<entry>-5bab6779.<pid>) and the records. Reads only those json files, the runs' events.jsonl, the
controls' read json (scratch/steps-sheets/read/ctl-*.json) and logs/control.log; every number below
is read there.

The before of one capture is not in dry/: ab-k-e048-strips-2400's c1fd98a63edd was re-run there by
the gated row (tables_dry.py's `gated`), so its before is the StepsMeasured event of the before decode
runs/ab-k-e048-strips-2400-5bab6779.<pid>/events.jsonl (equal to the dry run's, D0), its before
steps-job cpu the committed D4 row (tables_dry.py's fallback, marked with a dagger) and its before
process wall the before dry run's end line in dry/logs/dry.log.

G1 per capture, before and after: lines and joints per axis; on the stepped pages the after event
   against the before field by field (measured, the regions' pitches, every line's polyline, kind,
   sign and region, every joint).
G2 the gate's verdicts (StepsAxisMark.schedule): per region and axis on the whole pages (ratio, shift,
   spread, verdict; a 'refused' split by the axis's reason into pass 1's refusal and the declared-pitch
   check); per axis on the cut sheets (counts by verdict, the refused split, the largest shift and
   spread among 'no schedule', every region whose numbers pass the schedule test, whatever its verdict).
G3 the row's cost per capture, before and after: the steps job's cpu and wall (findings.json cost) and
   the dry process's wall; medians by dpi, all captures and the healthy ones.
G4 the gated decodes against the before runs and the records: certificates at the placement marks they
   share, at the end or the cap, at the after run's end cpu, the status lines of control.log.

Appends to tables.md, replacing from its heading to the end; run it last (after pass1_table.py).

usage: python measure/steps_sheets/tables_gate.py
"""
from __future__ import annotations

import collections
import datetime
import json
import pathlib
import re
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import captures  # noqa: E402
import read as rd  # noqa: E402
import tables as tb  # noqa: E402
import tables_dry as td  # noqa: E402

SCR = ROOT / "scratch" / "steps-sheets"
BEFORE, AFTER = SCR / "dry", SCR / "dry-42f04866"
TAG_B, TAG_A = "5bab6779", "42f04866"
HEAD = "## With the gate"
AXES = ("rows", "cols")
DECODED = ("ab-k-e048-strips-2400", "ab-cmy-e048-cuts-2400", "e049-1200-p3-twin")
TREE_A = SCR / "trees" / f"src-{TAG_A}"
FIELDS = ("measured", "pitch_px", "lines_yx", "line_kind", "line_sign", "line_region", "joints")


def thresholds() -> tuple[float, float]:
    """SCHEDULE_MIN_DEPARTURE and SCHEDULE_MAX_MAD as the gated tree's source states them (step_terms/_params.py)."""
    src = (TREE_A / "src" / "holo" / "receiver" / "lib" / "step_terms" / "_params.py").read_text()
    get = lambda k: float(re.search(rf"^{k}(?:\s*:\s*float)?\s*=\s*([0-9.eE+-]+)", src, re.M).group(1))  # noqa: E731
    return get("SCHEDULE_MIN_DEPARTURE"), get("SCHEDULE_MAX_MAD")


MIN_SHIFT, MAX_SPREAD = thresholds()


def refused_by(ae: dict, ax: str, region: int) -> str:
    """Why a 'refused' region-axis is unmeasured, from the axis's reason: the declared-pitch check
    (after the verdict) or pass 1's own refusal."""
    why = td.refusals(ae[ax].get("reason")).get(region, "")
    return "declared check" if td.category(why) == "off the declared pitch" else "pass 1"


def passes(ae: dict, ax: str, x) -> bool:
    """The region-axis passed the gate: pass 1 read it (not its own refusal, which comes before the verdict)
    and its shift and spread pass the schedule test, whatever the later steps made of it."""
    if x[4] == "refused" and refused_by(ae, ax, x[0]) == "pass 1":
        return False
    return x[2] is not None and x[3] is not None and x[2] >= MIN_SHIFT and x[3] <= MAX_SPREAD


def stepped(name: str) -> bool:
    return next(s for s in captures.SHEETS if s["name"] == name)["kind"].startswith("stepped")


def folder(root: pathlib.Path, name: str, path: str) -> pathlib.Path | None:
    d = root / name
    for sub in sorted(d.iterdir()) if d.is_dir() else []:
        f = sub / "findings.json"
        if f.is_file() and json.loads(f.read_text())["path"] == path:
            return sub
    return None


def load():
    """(entry, capture path, before folder, before event, before source, after folder, after event)."""
    rows = []
    for s in captures.SHEETS:
        for c in s["captures"]:
            b, a = folder(BEFORE, s["name"], c["path"]), folder(AFTER, s["name"], c["path"])
            be = json.loads((b / "event.json").read_text()) if b else None
            src = "dry"
            if be is not None and td.gated(be):
                run, got = td.decode_record(s["name"], be["capture"])
                be, src = got["StepsMeasured"], f"decode {run.name}"
            ae = json.loads((a / "event.json").read_text()) if a else None
            rows.append((s["name"], c, b, be, src, a, ae))
    return rows


def n(ev, ax):
    return len(ev[ax].get("line_kind") or []), len(ev[ax].get("joints") or [])


def g1(rows):
    out = ["### G1 lines and joints per capture, before (5bab6779) and after (42f04866)", "",
           "Before: the ungated dry run's event (`dry/`), or where that folder was overwritten by the gated row the "
           "before decode's StepsMeasured event (source column); after: the gated dry run's (`dry-42f04866/`). "
           "Equal: on the stepped pages the after event against the before, field by field ("
           + ", ".join(FIELDS) + ") on both axes.", "",
           "| entry | capture | before source | rows lines: before → after | rows joints | cols lines | cols joints | equal |",
           "|---|---|---|---|---|---|---|---|"]
    healthy_zero = healthy = 0
    eq_all = []
    for name, c, b, be, src, a, ae in rows:
        if be is None or ae is None:
            out.append(f"| {name} | {c['path'].rsplit('/', 1)[-1]} | not run | | | | | |")
            continue
        cells = []
        for ax in AXES:
            (bl, bj), (al, aj) = n(be, ax), n(ae, ax)
            cells += [f"{bl} → {al}", f"{bj} → {aj}"]
        eq = "–"
        if stepped(name):
            diff = [f"{ax}.{f}" for ax in AXES for f in FIELDS if be[ax].get(f) != ae[ax].get(f)]
            eq = "equal" if not diff else "DIFFERS " + ", ".join(diff)
            eq_all.append((name, not diff))
        else:
            healthy += 1
            healthy_zero += all(n(ae, ax) == (0, 0) for ax in AXES)
        out.append(f"| {name} | {ae['capture'][:12]} | {src} | {cells[0]} | {cells[1]} | {cells[2]} | {cells[3]} | {eq} |")
    out += ["", f"Healthy captures (every entry but the three stepped pages) with 0 lines and 0 joints on both axes after "
            f"the gate: {healthy_zero} of {healthy}. Stepped pages equal before and after on every field: "
            f"{sum(1 for _n, e in eq_all if e)} of {len(eq_all)}."]
    return out


def fmt(x, p=4):
    return "–" if x is None else f"{x:.{p}f}"


def g2(rows):
    out = ["### G2 the gate's verdicts per capture, axis and region (StepsAxisMark.schedule, after)", "",
           "Per region: the ratio median of the bands' plain line over the device pitch, its shift from one and its "
           "spread (1.4826 x MAD), and the verdict: 'schedule' (shift at least 0.010 and spread at most 0.010), "
           "'no schedule', 'unconfirmed' (past the gate, under the barrier of three strong dropped tracks, written "
           "with no line) or 'refused': the region's axis unmeasured after the gate, by pass 1's own refusal or by the "
           "declared-pitch check that runs after the verdict (the row's `_region_schedule`; the split by the axis's "
           "reason below). The ratio is the bands' median as it stands; at "
           "k = 2 the shift and the spread are read on the bands folded about one (STEP-TERMS-PLAN section 1), so a "
           "ratio near one can carry a large shift. Whole pages (at most eight regions) per region, k from findings.json:", "",
           "| entry | capture | k | axis | region | ratio | shift | spread | verdict |", "|---|---|---|---|---|---|---|---|---|"]
    cuts = []
    for name, c, b, be, src, a, ae in rows:
        if ae is None:
            continue
        if len(ae["rows"]["schedule"]) > 8:
            cuts.append((name, ae))
            continue
        first = True
        kk = json.loads((a / "findings.json").read_text())["k"]
        for ax in AXES:
            for reg, ratio, shift, spread, verdict in ae[ax]["schedule"]:
                out.append(f"| {name if first else ''} | {ae['capture'][:12] if first else ''} | {kk if first else ''} | {ax} | {reg} | {fmt(ratio)} "
                           f"| {fmt(shift)} | {fmt(spread)} | {verdict + (' (' + refused_by(ae, ax, reg) + ')' if verdict == 'refused' else '')} |")
                first = False
    out += ["", f"The cut sheets per axis. Refused: by the declared-pitch check / by pass 1. Past the gate: every region "
            f"pass 1 read (its own refusals come before the verdict) whose numbers pass the schedule test (shift at least {MIN_SHIFT:.3f}, spread at most {MAX_SPREAD:.3f}), "
            "listed as region (its recorded verdict, and for 'refused' by what): ratio, shift, spread:", "",
            "| entry | capture | axis | regions | schedule | no schedule | unconfirmed | refused (declared check / pass 1) | no schedule: largest shift / spread | past the gate |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for name, ae in cuts:
        for k, ax in enumerate(AXES):
            s = ae[ax]["schedule"]
            v = collections.Counter(x[4] for x in s)
            ns = [x for x in s if x[4] == "no schedule"]
            mx = f"{max(x[2] for x in ns):.4f} / {max(x[3] for x in ns):.4f}" if ns else "–"
            past = "; ".join(f"{x[0]} ({x[4]}{', ' + refused_by(ae, ax, x[0]) if x[4] == 'refused' else ''}): "
                             f"{x[1]:.4f}, {x[2]:.4f}, {x[3]:.4f}" for x in s
                             if passes(ae, ax, x)) or "none"
            rb = collections.Counter(refused_by(ae, ax, x[0]) for x in s if x[4] == "refused")
            out.append(f"| {name if k == 0 else ''} | {ae['capture'][:12] if k == 0 else ''} | {ax} | {len(s)} | {v['schedule']} "
                       f"| {v['no schedule']} | {v['unconfirmed']} | {v['refused']} ({rb['declared check']} / {rb['pass 1']}) "
                       f"| {mx} | {past} |")
    allx = [(name, ae, ax, x) for name, _c, _b, _be, _s, _a, ae in rows if ae for ax in AXES for x in ae[ax]["schedule"]]
    tot = collections.Counter(x[4] for _n, _ae, _ax, x in allx)
    rby = collections.Counter(refused_by(ae, ax, x[0]) for _n, ae, ax, x in allx if x[4] == "refused")
    cutx = [(name, ae, ax, x) for name, ae, ax, x in allx if any(name == c[0] for c in cuts)]
    cpass = collections.Counter({"refused": "held by the declared-pitch check", "unconfirmed": "held by the barrier (unconfirmed)"}.get(x[4], x[4])
                                for _n, ae, ax, x in cutx if passes(ae, ax, x))
    out += ["", "Over all 21 captures, region-axes by verdict: " + ", ".join(f"{k} {v}" for k, v in tot.most_common())
            + f"; the refused by the declared-pitch check {rby['declared check']}, by pass 1 {rby['pass 1']}. "
            f"On the cut sheets, region-axes past the gate (pass 1 read them and their numbers pass the schedule test): "
            f"{sum(cpass.values())} ("
            + ", ".join(f"{k} {v}" for k, v in cpass.most_common()) + ").", "",
            "By kind of sheet (captures.py's kind: the stepped pages, the confetti cuts, the other healthy pages), over the "
            "region-axes not refused:", "",
            "| sheets | region-axes | verdicts | shift min – max | spread min – max |", "|---|---|---|---|---|"]
    groups = collections.defaultdict(list)
    for name, _c, _b, _be, _s, _a, ae in rows:
        if ae is None:
            continue
        kind = next(x for x in captures.SHEETS if x["name"] == name)["kind"]
        g = "stepped pages" if stepped(name) else "cut sheets" if kind.startswith("confetti cuts") else "healthy whole pages"
        groups[g] += [x for ax in AXES for x in ae[ax]["schedule"] if x[4] != "refused"]
    for g in ("stepped pages", "healthy whole pages", "cut sheets"):
        v = groups[g]
        vc = ", ".join(f"{k} {n}" for k, n in collections.Counter(x[4] for x in v).most_common())
        out.append(f"| {g} | {len(v)} | {vc} | {min(x[2] for x in v):.4f} – {max(x[2] for x in v):.4f} "
                   f"| {min(x[3] for x in v):.4f} – {max(x[3] for x in v):.4f} |")
    return out


def g3(rows):
    out = ["### G3 the row's cost per capture, before and after", "",
           "The steps job's cpu and wall and the dry process's wall, from each run's findings.json cost (the dry run, "
           "three captures at a time, so a wall carries its neighbours). † the committed D4 row (tables_dry.py's "
           "fallback for the overwritten folder; D4 carries no steps-job wall); that capture's before process wall "
           "from the before dry run's end line in `dry/logs/dry.log`.", "",
           "| entry | capture | dpi | steps job cpu s: before → after | change | steps job wall s: before → after | dry process wall s: before → after |",
           "|---|---|---|---|---|---|---|"]
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for name, c, b, be, src, a, ae in rows:
        if b is None or a is None:
            continue
        A = json.loads((a / "findings.json").read_text())
        if src == "dry":
            B = json.loads((b / "findings.json").read_text())["cost"]
            bc, bw, bp, mark = B["steps_job_cpu_s"], B["steps_wall_s"], B["wall_s"], ""
        else:
            row = td.committed_rows("D4", name, A["capture"][:12], 1)[0]
            when = datetime.datetime.fromtimestamp((b / "event.json").stat().st_mtime, datetime.timezone.utc)
            idx = next(x for x in captures.SHEETS if x["name"] == name)["captures"].index(c)
            log = td.before_log(name, idx, A["capture"][:12], when.strftime("%Y-%m-%dT%H:%M:%SZ"))
            bc, bw, bp, mark = float(row[7]), None, log["wall_s"], td.DAG
        k = A["cost"]
        dpi = int(A["dpi"])
        for grp in (["all"] + ([] if stepped(name) else ["healthy"])):
            by[(dpi, grp)]["bc"].append(bc)
            by[(dpi, grp)]["ac"].append(k["steps_job_cpu_s"])
            if bw is not None:
                by[(dpi, grp)]["bw"].append(bw)
            by[(dpi, grp)]["aw"].append(k["steps_wall_s"])
            by[(dpi, grp)]["bp"].append(bp)
            by[(dpi, grp)]["ap"].append(k["wall_s"])
        out.append(f"| {name} | {A['capture'][:12]} | {dpi} | {bc:.1f}{mark} → {k['steps_job_cpu_s']:.1f} "
                   f"| {100 * (k['steps_job_cpu_s'] - bc) / bc:+.1f} % | {fmt(bw, 1)} → {k['steps_wall_s']:.1f} | {bp:.0f} → {k['wall_s']:.0f} |")

    def med(v):
        return f"{statistics.median(v):.0f} ({min(v):.0f} – {max(v):.0f})" if v else "–"
    out += ["", "Medians (min – max) by dpi, all captures and the healthy ones (every entry but the stepped pages):", "",
            "| dpi | captures | steps job cpu s: before | after | steps job wall s: before (captures) | after | dry process wall s: before | after |",
            "|---|---|---|---|---|---|---|---|"]
    for (dpi, grp) in sorted(by, key=lambda x: (x[0], x[1] != "all")):
        v = by[(dpi, grp)]
        out.append(f"| {dpi} ({grp}) | {len(v['ac'])} | {med(v['bc'])} | {med(v['ac'])} | {med(v['bw'])} ({len(v['bw'])}) "
                   f"| {med(v['aw'])} | {med(v['bp'])} | {med(v['ap'])} |")
    return out


def trace(run: pathlib.Path, marks) -> dict:
    """At the m-th PoseCommitted for each mark m: certified outcomes by stream, unique certificates, cum cpu."""
    placed = 0; certs = collections.Counter(); first = set(); cum = 0.0; want = set(marks); at = {}
    for line in open(run / "events.jsonl"):
        e = json.loads(line); t = e.get("type")
        if t == "PoseCommitted":
            placed += 1
            if placed in want:
                at[placed] = dict(certs=dict(certs), unique=len(first), cpu_s=cum)
        elif t == "TileOutcome" and e.get("result") == "certified":
            certs[e["stream_id"]] += 1
            first.add((e["page"], e["ty"], e["tx"], e["stream_id"]))
        elif t == "JobDone":
            cum += float(e["cpu_s"])
    return at


def end_lines(tag: str) -> dict:
    out = {}
    cl = SCR / "logs" / "control.log"
    end = re.compile(r"^(\S+) end (\S+)-" + re.escape(tag) + r" rc=(\d+) wall (\d+) s status: (.*)$")
    cap = re.compile(r"^(\S+) cap (\S+)-" + re.escape(tag) + r": (.*)$")
    for line in cl.read_text().splitlines():
        m = end.match(line)
        if m:
            out.setdefault(m.group(2), {}).update(end=m.group(1), rc=m.group(3), wall=int(m.group(4)), status=m.group(5))
        m = cap.match(line)
        if m:
            out.setdefault(m.group(2), {}).update(cap=m.group(3))
    return out


def g4():
    out = ["### G4 the gated decodes against the before runs and the records", "",
           "Each decode from its run dir's events.jsonl (8 workers, `--diag 8023`; the before at a 40-minute cap, the after "
           "at 12 minutes), the record from its read json (`scratch/steps-sheets/read/ctl-*.json`). Certificates as T2 "
           "counts them, every certified TileOutcome, by stream with the total in brackets where there are several; "
           "unique: the distinct certified (page, tile, stream) keys. "
           "At a placement mark: the counts and the cumulative JobDone cpu at the mark-th PoseCommitted. The marks: "
           "read.py's that both decodes reached, and the before run's last placement. At the after run's end cpu: the "
           "before and the record read at that cumulative cpu (tables.py's `at_cpu_from`, T2's equal-cpu reading).", ""]
    ends_b, ends_a = end_lines(TAG_B), end_lines(TAG_A)
    for name in DECODED:
        s = next(x for x in captures.SHEETS if x["name"] == name)
        tb.KEYS[:] = tb.keys_for(s["format"])
        rb, ra = tb.run_dir(name, TAG_B), tb.run_dir(name, TAG_A)
        B, A = rd.read(rb), rd.read(ra)
        ctl = [(k, tb.load(tb.control_label(k["path"]))) for k in s["controls"]]
        top = min(B["placements"], A["placements"])
        marks = sorted({m for m in rd.MARKS if m <= top} | {B["placements"]})
        tbm, tam = trace(rb, marks), trace(ra, marks)
        lab = [f"{k['path'].split('/')[-2]}/{k['path'].split('/')[-1]} ({k['tree']}, {k['workers']} w)" for k, _c in ctl]
        out += [f"#### {name}", "",
                f"Before: `{rb.relative_to(ROOT)}`; after: `{ra.relative_to(ROOT)}`.", "",
                "| placements | " + " | ".join(["before", "after"] + [f"record {x}" for x in lab]) + " |",
                "|---|---|---|" + "---|" * len(ctl)]
        for m in marks:
            cells = []
            for at in (tbm, tam):
                cells.append(f"{tb.streams(at[m]['certs'])}; {at[m]['unique']:,} unique; {at[m]['cpu_s']:,.0f} s" if m in at else "–")
            for _k, c in ctl:
                ap = (c or {}).get("at_placements") or {}
                cells.append(f"{tb.streams(ap[str(m)]['certs'])}; {ap[str(m)]['cpu_s']:,.0f} s" if str(m) in ap else "–")
            out.append(f"| {m} | " + " | ".join(cells) + " |")
        cells = [f"{tb.streams(r['certs'])}; {r['unique_certs']:,} unique; {r['cpu_s']:,.0f} s; {r['placements']} placed" for r in (B, A)]
        for _k, c in ctl:
            cells.append(f"{tb.streams(c['certs'])}; {c['unique_certs']:,} unique; {c['cpu_s']:,.0f} s; {c['placements']} placed" if c else "–")
        out.append("| the end | " + " | ".join(cells) + " |")
        cells = ["at its end cpu" if r is A else tb.at_cpu_from(r, A["cpu_s"]) for r in (B, A)]
        cells += [tb.at_cpu_from(c, A["cpu_s"]) if c else "–" for _k, c in ctl]
        out.append(f"| at the after run's end cpu, {A['cpu_s']:,.0f} s | " + " | ".join(cells) + " |")
        st = [f"{e.get('status', '–').replace('|', '/')}; rc {e.get('rc')}, wall {e.get('wall')} s"
              + (f", {e['cap']}" if e.get("cap") else "") for e in (ends_b.get(name, {}), ends_a.get(name, {}))]
        for _k, c in ctl:
            st.append(f"{((c or {}).get('run_done') or {}).get('status')} (RunDone)")
        out.append("| status (control.log's end line; the record's RunDone) | " + " | ".join(st) + " |")
        out.append("")
    return out


def main() -> int:
    rows = load()
    section = [HEAD, "", "The schedule gate (42f04866) on the same captures (`tables_gate.py`): the gated dry run under "
               "`scratch/steps-sheets/dry-42f04866/`, three gated decodes under `scratch/steps-sheets/runs/*-42f04866.*`.", ""]
    section += g1(rows) + [""] + g2(rows) + [""] + g3(rows) + [""] + g4()
    path = HERE / "tables.md"
    old = path.read_text() if path.is_file() else ""
    if HEAD in old:
        old = old[:old.index(HEAD)]
    old = old.rstrip() + "\n\n" if old.strip() else ""
    path.write_text(old + "\n".join(section).rstrip() + "\n")
    print(f"wrote {path} ({sum(1 for r in rows if r[6] is not None)} of {len(rows)} captures gated)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
