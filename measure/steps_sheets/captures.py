"""measure/steps_sheets/captures.py: the sheets of the steps-sheets measurement (2026-11-23), as data.

The owner's go of 2026-11-23: "then go, and measure our current state out on all manner of
sheets."  One entry per decode: its captures (absolute, read-only, the owner's scratch), the
format, the dpi flags (one per capture, in capture order), --max-pages, any extra flag the
record's argv carries (--complete), the control record(s) with their tree and worker count, and
what kind of sheet it is.  Every path and argv here was checked against the record each entry
names (README.md, section 'The material'); `bytes` is the capture's size on disk, `sha256` the
recorded hash where a record carries one (`sha12` where only a capture id does), and run.sh
refuses a capture whose size or hash disagrees.

usage (run.sh and chain.sh call it; standard library only):
    captures.py names              the entries in the chain's order, one a line
    captures.py shell NAME         bash assignments for run.sh (FORMAT, MAXP, CAPS, DPI, EXTRA, ...)
    captures.py check [NAME ...]   size of every capture and existence of every control; exit 1 if any fails
    captures.py json               the whole list
"""
from __future__ import annotations

import json
import os
import shlex
import sys
from pathlib import Path

_ROOT: Path = Path(__file__).resolve().parents[2]
P: str = str(next((d for d in (_ROOT, *_ROOT.parents) if (d / "env/bin/python").exists()), _ROOT))  # the main checkout, bootstrap/env.py's rule
WT = P + "/.claude/worktrees"
SAW = WT + "/placement-sawtooth-ea6003"
CH = WT + "/colour-head-d6cc3e"
T11 = P + "/scratch/typed-11-11"

E049_FORMAT = "1i300-cmy8-r0775x0850x0700-p120-v1@52x36"


def cap(path, dpi, bytes_, sha256=None, sha12=None):
    return dict(path=path, dpi=str(dpi), bytes=bytes_, sha256=sha256, sha12=sha12)


def ctl(path, tree, workers, what, machine="machine 1"):
    return dict(path=path, tree=tree, workers=workers, what=what, machine=machine)


SHEETS = [
    # (a) the ab lane's five cases (measure/mapping_ab/README.md 'Cases', cases.json)
    dict(name="ab-k-stage4-540", kind="K page, bootstrap stage 4, 90 % print scanned at 600 dpi and declared at 540 (other scale)",
         format="c3-k-r0547@35x24", dpi_flag="--dpi", max_pages=2, extra=[],
         captures=[cap(P + "/scratch/typed-11-08/stage3p1-600dpi-vec.pgm", 540, 35809701,
                       "af4f6cd90016de6eaa8c5b84b349542660aa48f3706d3f9d949f73d00b742391")],
         controls=[ctl(P + "/scratch/typed-11-08/release/release/run.16973", "release-1-69-g0ebccb4c", 8,
                       "VERIFIED at 770, 77.9 cpu-s (the stage-4 driver's run; --snapshot-every 5)")]),
    dict(name="ab-k-stage4-600", kind="K page, bootstrap stage 4, 100 % print scanned at 600 dpi",
         format="c3-k-r0547@35x24", dpi_flag="--dpi", max_pages=2, extra=[],
         captures=[cap(P + "/scratch/typed-11-08/stage3p1-600dpi.pgm", 600, 35809701,
                       "ad4b736be95dfe86add86c97779b6c48d5f2ff7f56d63575c6984caaa161d62a")],
         controls=[ctl(WT + "/composite-pose/scratch/mapping/ab/scale-fix-f9c87511/k-stage4-100pct-600/run.8712",
                       "f9c87511", 8, "VERIFIED at 768, 129.6 cpu-s (the ab lane's scale fix, exact level scale)")]),
    dict(name="ab-k-e048-strips-2400", kind="confetti cuts: e048 sheet A, K strips moved on the glass, two Canon 2400 captures",
         format="c2-k-r0547-p300@20x20", dpi_flag="--dpi", max_pages=1, extra=["--complete"],
         captures=[cap(P + "/scratch/e048/captures/fine-k-cuts-2400-1.tiff", 2400, 572954846,
                       "1e5423893788a97d104f8dbf08265bd087f8200cb7f262907cefe833fdb3ccd9"),
                   cap(P + "/scratch/e048/captures/fine-k-cuts-2400-2.tiff", 2400, 572954846,
                       "c1fd98a63edd5fd68e1f779b0904df5b06ef438dc27c567b862e97d6625b8b78")],
         controls=[ctl(P + "/scratch/e048/runs/M4/rundir.34839", "b3077a34 (tree file 'release-1')", 8,
                       "M4: VERIFIED at 219, 847.0 cpu-s")]),
    dict(name="ab-cmy-e048-cuts-600", kind="confetti cuts: e048 sheet D, cmy cuts, one 600 dpi capture",
         format="c2-cmy-r0547-p200@20x20", dpi_flag="--dpi", max_pages=1, extra=["--complete"],
         captures=[cap(P + "/scratch/e048/captures/fine-cmy-cuts-600-whole.tiff", 600, 107429232,
                       "ec43bc939aac53ad19a8a978558c020d16ef112c23ec0924af6a125922d0faf6")],
         controls=[ctl(P + "/scratch/e048/runs/D0/rundir.38437", "release-1-2-gdf9e3f60", 8,
                       "D0: VERIFIED at 796, 1,104.2 cpu-s")]),
    dict(name="ab-cmy-e048-cuts-2400", kind="confetti cuts: e048 sheet D, cmy cuts, one Canon 2400 capture",
         format="c2-cmy-r0547-p200@20x20", dpi_flag="--dpi", max_pages=1, extra=["--complete"],
         captures=[cap(P + "/scratch/e048/captures/fine-cmy-cuts-2400-1.tiff", 2400, 1718864112,
                       "b70d3227f58ff7983300833732632e793cefbccb9f8c92b34f4496598920d56f")],
         controls=[ctl(P + "/scratch/e048/runs/D3/rundir.41048", "release-1-2-gdf9e3f60", 8,
                       "D3: open at 352, 1,303.7 cpu-s")]),
    # (b) e049: the AltaLink's stage-5 print, short by dot lines; the lab-repaired twins are healthy
    dict(name="e049-1200-p3-twin", kind="healthy twin: e049 page 3 at 1200 dpi, the lab's reinserted lines (AltaLink, Canon 1200)",
         format=E049_FORMAT, dpi_flag="--dpi-force", max_pages=7, extra=[],
         captures=[cap(T11 + "/stage5-cmy8-1200-p3-reinserted.tiff", 1200, 447745146)],
         controls=[]),
    dict(name="e049-1200-p7-twin", kind="healthy twin: e049 page 7 at 1200 dpi, the lab's reinserted lines (AltaLink, Canon 1200)",
         format=E049_FORMAT, dpi_flag="--dpi-force", max_pages=7, extra=[],
         captures=[cap(T11 + "/stage5-cmy8-1200-p7-reinserted.tiff", 1200, 447745146)],
         controls=[]),
    dict(name="e049-1200-p3", kind="stepped: e049 page 3 untouched at 1200 dpi (AltaLink, Canon 1200); against its twin e049-1200-p3-twin",
         format=E049_FORMAT, dpi_flag="--dpi-force", max_pages=7, extra=[],
         captures=[cap(T11 + "/stage5-cmy8-1200-p3.tiff", 1200, 429716208)],
         controls=[]),
    dict(name="e049-1200-p7", kind="stepped: e049 page 7 untouched at 1200 dpi (AltaLink, Canon 1200); against its twin e049-1200-p7-twin",
         format=E049_FORMAT, dpi_flag="--dpi-force", max_pages=7, extra=[],
         captures=[cap(T11 + "/stage5-cmy8-1200-p7.tiff", 1200, 429716208)],
         controls=[]),
    dict(name="e049-2400-p7-twin", kind="healthy twin: e049 page 7 at 2400 dpi, the lab's reinserted lines (AltaLink, Canon 2400)",
         format=E049_FORMAT, dpi_flag="--dpi-force", max_pages=7, extra=[],
         captures=[cap(T11 + "/stage5-cmy8-2400-p7-reinserted.tiff", 2400, 1791002139, sha12="9033edaa9156")],
         controls=[ctl(CH + "/scratch/e049-qual/run-p7-reinserted-2400-ctxfit-head.47499", "release-1-186-gdd907e6c", 8,
                       "Q5: main's colour head with the growth rule and the two-pass context fit, no steps row; open at 3,191, cap 40 min, 12,645 cpu-s"),
                   ctl(CH + "/scratch/e049-qual/run-p7-reinserted-2400-growth-8369e379.14685", "release-1-181-g8369e379-dirty", 8,
                       "Q3: the growth rule alone; open at 2,679, cap 40 min, 12,629 cpu-s")]),
    dict(name="e049-2400-p7", kind="stepped: e049 page 7 untouched at 2400 dpi (AltaLink, Canon 2400)",
         format=E049_FORMAT, dpi_flag="--dpi-force", max_pages=7, extra=[],
         captures=[cap(T11 + "/stage5-cmy8-2400-p7.tiff", 2400, 1718864112, sha12="4c0d2a128a15")],
         controls=[ctl(CH + "/scratch/e049-qual/run-p7-unrepaired-2400-ctxfit-1ad387ee.45887", "release-1-185-ge79105dc-dirty (src-1ad387ee + growth + two-pass fit)", 8,
                       "Q4: run A's tree with both colour-head changes; open at 2,180, cap 40 min, 9,606 cpu-s (slow lane beside it 5 min)"),
                   ctl(SAW + "/scratch/e049-placement/run-p7-unrepaired-2400-steps-1ad387ee.76787", "release-1-197-g1ad387ee-dirty", 8,
                       "run A: this branch's older tree, the receiver's own step profile; open at 3,398, 2 h 16 min, 50,266 cpu-s")]),
    # (c) e042 sheet I: the AltaLink, four Canon 2400 captures
    dict(name="e042-sheet-i", kind="other printer era: e042 sheet I, AltaLink cmy8 of October, four Canon 2400 captures",
         format="c2-cmy8-r0850@53x37", dpi_flag="--dpi", max_pages=1, extra=[],
         captures=[cap(P + "/scratch/e042-canon-i-6.10-2400-a.tiff", 2400, 1718864112,
                       "1c09caf9b3b4aa7c53c0ba4892ba56e3097432c9eefcb3b577f347bb8ef75028"),
                   cap(P + "/scratch/e042-canon-i-6.10-2400-b.tiff", 2400, 1718864112,
                       "cebf7b50ed93fd31089a99bd33d2df1efba2879bc1c7f40fbacf7348e40f304a"),
                   cap(P + "/scratch/e042-canon-i-6.10-2400-c.tiff", 2400, 1718864112,
                       "41e1515ec46e5b1e9bd46734a9d0719f402812f583d8ada55657e40197194991"),
                   cap(P + "/scratch/e042-canon-i-6.10-2400-d.tiff", 2400, 1718864112,
                       "d8df72ba7b754952bda5fea28cd3e4cdefc8bceb17ce8e0f8c8ebcd0d25cb23e")],
         controls=[ctl(SAW + "/measure/e042_sheet_i_steered", "release-1-177-g0cb35093", 18,
                       "the owner's steered run: VERIFIED at 4,690, 25,843 cpu-s, 33 min, nine operator switches; "
                       "no events.jsonl here, so equal cpu only at the flips (flips.tsv)", machine="machine 5")]),
    # (d) e046: the AltaLink three-width sheet, two Canon 2400 captures, turned 180 degrees between them
    dict(name="e046-three-width", kind="other printer era: e046 AltaLink cmy8 three widths, two Canon 2400 captures (turned 180 deg)",
         format="c2-cmy8-r0775x0850x0700@53x37", dpi_flag="--dpi", max_pages=1, extra=["--complete"],
         captures=[cap(P + "/scratch/e046/e046-c2-cmy8-r0775x0850x0700-scan-2.tiff", 2400, 1718864112,
                       "62d7dd052cbe64180636bfd4619e286bffe52e45a4d4fc904e9282d4783c4bfc"),
                   cap(P + "/scratch/e046/e046-c2-cmy8-r0775x0850x0700-scan.tiff", 2400, 1718864112,
                       "da9d42c24f331dc52735a599768d8c6592bb3bd114ae325526a1d800b43e4f1f")],
         controls=[ctl(P + "/scratch/e046/runs/M1/rundir.40735", "pre-v1-v2-deletion-491-g2fa8fd5c", 14,
                       "M1: VERIFIED at 5,165 after about 3 h, 135,058 cpu-s, stopped by hand", machine="machine 4")]),
    # (e) e044: the HP M281's first cmy sheets, decoded on main 8efe4c74 by the colour-head session
    dict(name="e044-sheet-a", kind="other printer: e044 sheet A, HP M281 cmy, one Canon 2400 capture (healthy)",
         format="c2-cmy-r0775x0700@53x37", dpi_flag="--dpi", max_pages=1, extra=[],
         captures=[cap(P + "/scratch/e044/captures/E044-A-c2-cmy-r0775x0700-hp-scan.tiff", 2400, 1718864112,
                       "2fd8430b3798866214857c0001a2b33bd0e9b71034b2b4d8428bce0c7c3a711e")],
         controls=[ctl(CH + "/scratch/e044-cmy/ctxfit-A", "release-1-190-g8efe4c74", 18,
                       "ctxfit-A: main, VERIFIED at 3,141, 5,116 cpu-s, 13 min 52 s", machine="machine 5")]),
    dict(name="e044-sheet-b", kind="other printer: e044 sheet B, HP M281 cmy c3, two Canon 2400 captures (healthy)",
         format="c3-cmy-r0850@35x24", dpi_flag="--dpi", max_pages=1, extra=["--complete"],
         captures=[cap(P + "/scratch/e044/captures/E044-B-c3-cmy-r0850-hp-scan.tiff", 2400, 1718864112,
                       "aeeca25cfab0d9d55ac2abe77e354deee7f7222464472b6fb3d62b7c8300309b"),
                   cap(P + "/scratch/e044/captures/E044-B-c3-cmy-r0850-hp-scan-2.tiff", 2400, 1718864112,
                       "5dd6ff30b2bf2beded281e3bb23abf1675944144fa6ce01ab3e4be8809f00a3e")],
         controls=[ctl(CH + "/scratch/e044-cmy/ctxfit-B", "release-1-190-g8efe4c74", 18,
                       "ctxfit-B: main, VERIFIED at 1,680, 8,869 cpu-s, 13 min 54 s, nine operator switches", machine="machine 5")]),
]

#: Entries dropped because a capture or a control is missing (README.md, 'The material').
DROPPED: list[tuple[str, str]] = []

BY_NAME = {s["name"]: s for s in SHEETS}


def shell(name: str) -> str:
    s = BY_NAME[name]
    q = shlex.quote
    dpi = []
    for c in s["captures"]:
        dpi += [s["dpi_flag"], c["dpi"]]
    lines = [
        f"FORMAT={q(s['format'])}",
        f"MAXP={q(str(s['max_pages']))}",
        "CAPS=(" + " ".join(q(c["path"]) for c in s["captures"]) + ")",
        "CAP_BYTES=(" + " ".join(str(c["bytes"]) for c in s["captures"]) + ")",
        "CAP_SHA=(" + " ".join(q(c["sha256"] or c["sha12"] or "-") for c in s["captures"]) + ")",
        "DPI=(" + " ".join(q(x) for x in dpi) + ")",
        "EXTRA=(" + " ".join(q(x) for x in s["extra"]) + ")",
    ]
    return "\n".join(lines)


def check(names) -> int:
    bad = 0
    for n in names:
        s = BY_NAME[n]
        for c in s["captures"]:
            ok = os.path.isfile(c["path"]) and os.path.getsize(c["path"]) == c["bytes"]
            if not ok:
                bad += 1
            print(f"{n}\tcapture\t{'ok' if ok else 'MISSING/SIZE'}\t{c['path']}")
        for k in s["controls"]:
            need = ["argv", "report.json"] + ([] if "e042_sheet_i" in k["path"] else ["events.jsonl"])
            ok = all(os.path.isfile(os.path.join(k["path"], f)) for f in need)
            if not ok:
                bad += 1
            print(f"{n}\tcontrol\t{'ok' if ok else 'MISSING'}\t{k['path']}")
    return 1 if bad else 0


def main(argv) -> int:
    if not argv or argv[0] == "names":
        print("\n".join(s["name"] for s in SHEETS))
        return 0
    if argv[0] == "shell":
        print(shell(argv[1]))
        return 0
    if argv[0] == "check":
        return check(argv[1:] or [s["name"] for s in SHEETS])
    if argv[0] == "json":
        print(json.dumps(dict(sheets=SHEETS, dropped=DROPPED), indent=1))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
