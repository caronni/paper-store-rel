"""The tables of measure/e042_sheet_i_steered/README.md: e042's sheet I steered
by hand on the diag row switch (2026-11-22).  Reads report.json and flips.tsv
beside this file; prints T1-T4.  Standard library only, no arguments:

    env/bin/python measure/e042_sheet_i_steered/tables.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = json.loads((HERE / "report.json").read_text())
MINTING = ("tiles.scan", "tiles.union", "tiles.retry", "tiles.local",
           "tiles.planek", "tiles.swim", "tiles.uplift")


def table(title, head, rows):
    cols = [head] + [[("" if c is None else str(c)) for c in r] for r in rows]
    w = [max(len(r[i]) for r in cols) for i in range(len(head))]
    print(title)
    for n, r in enumerate(cols):
        print("  ".join(c.ljust(w[i]) if i == 0 else c.rjust(w[i])
                        for i, c in enumerate(r)).rstrip())
        if n == 0:
            print("  ".join("-" * x for x in w))
    print()


def per(cpu, certs):
    return f"{cpu / certs:.1f}" if certs else None


def read_flips():
    blocks = (HERE / "flips.tsv").read_text().strip().split("\n\n")
    flips = [l.split("\t") for l in blocks[0].splitlines()[1:]]
    segs = [l.split("\t") for l in blocks[1].splitlines()[1:]]
    return flips, segs


def t1():
    s = REPORT["scheduler"]
    total_cpu = sum(p["cpu_s"] for p in s["plugins"])
    rows, tot = [], [0, 0.0, 0, 0, 0, 0]
    for p in s["plugins"]:
        rows.append([p["plugin"], p["jobs"], f"{p['cpu_s']:.1f}",
                     f"{100 * p['cpu_s'] / total_cpu:.1f}", p["certificates"],
                     per(p["cpu_s"], p["certificates"]), p["poses"],
                     p["words"], p["queued"], p["inflight"]])
        for i, k in enumerate(("jobs", "cpu_s", "certificates", "poses",
                               "words", "queued")):
            tot[i] += p[k]
    rows.append(["total", tot[0], f"{tot[1]:.1f}", "100.0", tot[2],
                 per(tot[1], tot[2]), tot[3], tot[4], tot[5],
                 sum(p["inflight"] for p in s["plugins"])])
    table("T1  per-row totals at the close (report.json scheduler.plugins)",
          ["row", "jobs", "cpu_s", "cpu_%", "certs", "cpu_s/cert", "poses",
           "words", "queued", "inflight"], rows)
    mint = [p for p in s["plugins"] if p["plugin"] in MINTING]
    m_cpu = sum(p["cpu_s"] for p in mint)
    print(f"minting rows {m_cpu:.1f} cpu-s ({100 * m_cpu / total_cpu:.1f} %), "
          f"the others {total_cpu - m_cpu:.1f} cpu-s "
          f"({100 * (total_cpu - m_cpu) / total_cpu:.1f} %)")
    hist = " · ".join(f"{k}:{v}" for k, v in s["attempts_hist"])
    causes = " · ".join(f"{k}:{v}" for k, v in s["retire_causes"])
    print(f"wakes {s['wakes']} · retired {s['retired']} [{causes}] · "
          f"stale_skips {s['stale_skips']} · consult cpu "
          f"{s['consult_cpu_s']} s · attempts [{hist}]")
    print(f"churn {s['churn']}")
    pc = " · ".join(f"{k} {v}" for k, v in REPORT["plane_certs"])
    c = REPORT["close"]
    print(f"planes {pc} · close {c['status']} {c['certified']}/{c['k_total']}"
          f" · run_done {REPORT['run_done']['status']} "
          f"{REPORT['run_done']['payload_sha256']}")
    print()


def t2(flips):
    rows, prev = [], set()
    for i, (n, cause, jobs, cpu, certs, off) in enumerate(flips):
        if cause == "verified":
            rows.append([n, "RunDone " + cause, jobs, cpu, certs, "-", "-"])
            continue
        now = set(off.split(","))
        rows.append([n, cause, jobs, cpu, certs,
                     ",".join(sorted(now - prev)) or "-",
                     ",".join(sorted(prev - now)) or "-"])
        prev = now
    table("T2  the flips (flips.tsv, first table): folded BEFORE each event",
          ["flip", "cause", "jobs", "cpu_s", "certs", "added_off",
           "removed_off"], rows)


def t3(flips, segs):
    print("T3  per segment (flips.tsv, second table; segment i = the JobDone "
          "events between flip i-1 and flip i,\n    segment 9 = after flip 8 "
          "to the RunDone; a job counts where its JobDone falls)")
    print()
    for i in range(len(flips)):
        off = flips[i - 1][5] if i else "none"
        mine = [r for r in segs if r[0] == str(i)]
        jobs = sum(int(r[2]) for r in mine)
        cpu = sum(float(r[3]) for r in mine)
        certs = sum(int(r[4]) for r in mine)
        rows = [[r[1], r[2], r[3], r[4], per(float(r[3]), int(r[4]))]
                for r in mine]
        rows.append(["segment", jobs, f"{cpu:.1f}", certs, per(cpu, certs)])
        table(f"segment {i}  OFF: {off}",
              ["row", "jobs", "cpu_s", "certs", "cpu_s/cert"], rows)


def t4():
    p = {x["plugin"]: x for x in REPORT["scheduler"]["plugins"]}
    planes = dict(REPORT["plane_certs"])
    su_c = p["tiles.scan"]["certificates"] + p["tiles.union"]["certificates"]
    su_cpu = p["tiles.scan"]["cpu_s"] + p["tiles.union"]["cpu_s"]
    pk = p["tiles.planek"]
    rt = p["tiles.retry"]
    jobs = sum(x["jobs"] for x in p.values())
    cpu = sum(x["cpu_s"] for x in p.values())
    rows = [
        # this run: PROVENANCE.tsv header (file mtimes 00:09:46 to 00:43:15)
        # record: experiments/042-altalink-cell-encodings.md:375-376
        ["wall", "33 m 29 s", "4 h 25 m + 49 m"],
        # this run: argv --workers; record: 042:368
        ["workers", "18 (machine 5)", "14 (machine 4)"],
        # this run: tree; record: 042:368
        ["tree", "release-1-177-g0cb35093", "2fa8fd5c"],
        # record: YIELD-OVER-CPU-2026-10-18.md:29 (I-M1) and :31 (resume1)
        ["jobs", jobs, "286,140 + 71,291"],
        # record: 042:375-376
        ["cpu-s", f"{cpu:.1f}", "195,827 + 35,889"],
        # record: 042:375-376 (VERIFIED at K+3)
        ["certs at the close", REPORT["close"]["certified"],
         "4,633 + 59 = 4,692"],
        # record: 042:375-376, C/M/Y of the first run plus the resume's
        ["C / M / Y", f"{planes['C']} / {planes['M']} / {planes['Y']}",
         "1,690 / 1,949 / 1,053"],
        # record: 042:392 (scan 2,272 + union 1,247) and 042:394 (scan 17 + union 9)
        ["scan+union certs", su_c, "3,519 + 26"],
        # record: YIELD-OVER-CPU-2026-10-18.md:19 (first run only)
        ["scan+union cpu-s/cert", per(su_cpu, su_c), "1.8 (first run)"],
        # record: 042:393 (first run) and 042:394 (resume: local 3)
        ["local cpu-s / certs", f"{p['tiles.local']['cpu_s']:.1f} / "
         f"{p['tiles.local']['certificates']}", "159,585 / 642 + 3"],
        # record: 042:393-394 (6,359 for 368; resume planek 30)
        ["planek cpu-s / certs", f"{pk['cpu_s']:.1f} / {pk['certificates']}",
         "6,359 / 368 + 30"],
        # record: 6,359 / 368 from 042:393-394; fire 1 at 14 YIELD:24
        ["planek cpu-s/cert", per(pk["cpu_s"], pk["certificates"]),
         f"{6359 / 368:.1f} (first run; fire 1 at 14)"],
        # record: 042:392 (retry 104); by fire YIELD:26
        ["retry cpu-s / certs", f"{rt['cpu_s']:.1f} / {rt['certificates']}",
         "- / 104 (45 at 150, 22 at 216, 37 at 105)"],
        # record: 042:395 (at the resume's close) and YIELD:27
        ["swim", f"never fired ({p['tiles.swim']['queued']} queued)",
         "never fired (2,843 queued)"],
        # record: Y 1,020 + 33 from 042:375-376; 1,961 per plane 042:387
        ["Y of 1,961", f"{planes['Y']} ({100 * planes['Y'] / 1961:.1f} %)",
         f"1,053 ({100 * 1053 / 1961:.1f} %)"],
    ]
    table("T4  this run against the record's chain (I-M1 + resume1)",
          ["", "this run", "record (I-M1 + resume1)"], rows)


if __name__ == "__main__":
    flips, segs = read_flips()
    t1()
    t2(flips)
    t3(flips, segs)
    t4()
