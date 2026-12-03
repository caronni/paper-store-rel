"""e048 — regenerate the counting sheets of 2026-10-30 (A and D printed and hand-cut; B, C not printed), byte-identically.

Sheet A: c2-k-r0547-p300@20x20 — the first p300 row on paper — counting payload k = 3, 43,825 B (the row's
capacity at q 0.5 for one page: K = 184 source symbols of 400, 1,907 fountain bits per tile).  --printer hp-m281
(recorded in the manifest only; the K job's bytes do not depend on --printer).  Printed 2026-10-30, engine not
recorded; cut by hand into strips and decoded from two scans (experiments/048-fine-k-cuts-p300.md).
Sheets B and C, generated the same session and NOT printed (not part of the cut experiment):
B c2-cmy-r0547-p300@20x20, k = 4, 91,500 B, --printer hp-m281 (the rgb route);
C c2-cmy8-r0547-p300@20x20, k = 5, 138,698 B, --printer xerox-altalink-c8245 (the cmyk1 route; hp-m281 refuses
cmy8: "the rgb route prints single-toner cells only; CMY8 has overlap states", src/holo/gen/emit.py color_route).
Sheet D: c2-cmy-r0547-p200@20x20 — the cmy row at p200 — counting payload k = 6, 96,300 B (K = 384 source symbols
of 800 tile-streams, 2,007 fountain bits per tile-stream), --printer hp-m281 (the rgb route).  Generated 16:37 the
same day, printed on the M281 by lpr -o raw, scanned whole at 600 dpi (796/800), cut by hand into nine strips and
about 124 chips and decoded from four scans (the record, sheet D sections).
Counting rule (e039): byte[i] = (i + 0x39 + k) mod 256; k = 3, 4, 5, 6 follow e044 (0, 1) and e046 (2).
A4-6mm (the default paper, no --paper flag), --source-fraction 0.5.

    PYTHONPATH=src env/bin/python experiments/048-fine-k-cuts-p300/generate_set.py --out build/e048 [--verify]

--verify checks the payloads and the jobs against JOB-SHA256.txt beside this script.  Jobs and GT are derived
and not committed; the generated copies of A, B, C live in scratch/e048/jobs/, D's in the worktree's
build/shred-2026-10-30/CMY-p200/ (not yet moved to scratch/e048/).
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PAYLOAD_BASE = 0x39
# sheet, format, payload bytes, k, printer, printed
SHEETS = (
    ("A", "c2-k-r0547-p300@20x20", 43_825, 3, "hp-m281", True),
    ("B", "c2-cmy-r0547-p300@20x20", 91_500, 4, "hp-m281", False),
    ("C", "c2-cmy8-r0547-p300@20x20", 138_698, 5, "xerox-altalink-c8245", False),
    ("D", "c2-cmy-r0547-p200@20x20", 96_300, 6, "hp-m281", True),
)
Q = "0.5"


def counting_payload(n_bytes: int, k: int) -> bytes:
    return ((np.arange(n_bytes, dtype=np.int64) + PAYLOAD_BASE + k) % 256).astype(np.uint8).tobytes()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=Path("build/e048"))
    ap.add_argument("--verify", action="store_true", help="check the payloads and jobs against JOB-SHA256.txt")
    a = ap.parse_args()
    expected = {}
    if a.verify:
        for line in (HERE / "JOB-SHA256.txt").read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                digest, name = line.split()
                expected[name] = digest
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "payloads").mkdir(exist_ok=True)
    ok = True
    for sheet, fmt, n, k, printer, printed in SHEETS:
        pay = a.out / "payloads" / f"counting-{sheet}-{fmt.split('-')[0]}-{n}.bin"
        pay.write_bytes(counting_payload(n, k))
        out = a.out / sheet
        subprocess.run([sys.executable, str(ROOT / "confetti.py"), "generate", "--format", fmt,
                        "--printer", printer, "--source-fraction", Q, "-o", str(out), str(pay)], check=True)
        job = out / "page000.ps"
        tag = "printed" if printed else "NOT printed"
        print(f"{sheet} {fmt} ({tag}): payload {pay.name} {sha256(pay)[:16]}…  "
              f"job {job.stat().st_size} B {sha256(job)[:16]}…")
        if a.verify:
            for p, name in ((pay, pay.name), (job, f"E048-{sheet}-page000.ps")):
                good = sha256(p) == expected.get(name)
                ok &= good
                print(f"   {'ok ' if good else 'MISMATCH'} {name}")
    if a.verify and not ok:
        raise SystemExit("verify FAILED")


if __name__ == "__main__":
    main()
