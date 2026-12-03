"""e2e_c.py -- stage 3's end to end: c.py reads the stage-4 pages of record and
takes their payload apart (bootstrap/STAGE3-REVAMP-2026-11-03.md cards 5.4 and
5.10; ruled 2026-11-03: the truth is the stage-4 sheets of record, the old
fifteen-page stand-in volume retires).  Harness only; c.py imports nothing.

The truth, all of it built by stage 4 and only read here:
  bootstrap/build/stage4/sheets/{arch,arch40}_p{0,1}.pgm  the two pages' simulated
      1200 dpi scans (stage4/sheets_d.py, stage 3's two channel variants);
  bootstrap/build/stage4/payload.bin, d.py, d.ata, tree/  the payload, its two parts
      and the tree d.py restores.
VARIANT is arch or arch40 (the two pages' simulated scans above), or free: the
free-form resolution (card 5.8; c.py asks no dpi and finds the pitch in the image),
scans at several resolutions and crops of a half and a quarter page, generated
deterministically into build/stage3/e2e/material/ (material.json: the recipe, each
file's size and SHA-256) from the stage-4 pages of record, the PDF
bootstrap/build/stage4/sheets/stage4-release-pages.pdf rendered by /opt/homebrew/bin/gs
(-sDEVICE=pgmraw -rDPI -dFirstPage=N -dLastPage=N, as stage3/lab/dpi/material.py
renders; since 2026-11-08 through bootstrap/gs.py's render, the same gs and the same
switches, without -dSAFER as before), the crops cut row by row from the render (8-bit P5) and the full renders
then removed:
  free_p1_600            page 1 at 600 dpi, whole (3 pixels a cell);
  free_p2_1200_top       page 2 at 1,200 dpi, rows [0, H/2) (6 pixels a cell);
  free_p2_1200_bottom    page 2 at 1,200 dpi, rows [H/2, H);
  free_p1_1200_quarter   page 1 at 1,200 dpi, a centred quarter: H/2 x W/2 from
                         ((H - H/2) / 2, (W - W/2) / 2);
  arch_p0                bootstrap/build/stage4/sheets/arch_p0.pgm as it is, the clean
                         simulated 1,200 dpi scan of page 1.
`e2e_c.py material` builds them (each step skipped when its file is already there)
and checks them against material.json once written; `run free` builds them first.
The run: c.py is written into a fresh folder as b.py writes it, the chain build's
slice b.py[:S2] in front of the receiver's text (build/sheets/stage1/CASE/,
bootstrap/paths.CHAIN, built by stage1/chain_v2.py build; since 2026-11-08 checked
first with paths.fresh, build.json's files_sha256 against the files; the slice provides d, the cm2 decoder, the one name c.py
takes from it since 2026-11-05, and b, the CRC-32, which c.py no longer uses),
and run there as `python3 -I -u c.py` on the variant's pages in a shuffled order
(random.Random(TAG)), each its path alone on a line (c.py asks for the file only,
card 5.8), then an empty line.  Asserted: exit 0, nothing on stderr; the close
line's size and SHA-256 are the payload's; d.py and d.ata written, byte-exact, and
nothing else; then (unless --no-d) `python3 -I d.py tree` in that folder restores
build/stage4/tree byte for byte, no file more or less.
  env/bin/python bootstrap/stage3/e2e_c.py run VARIANT [RECEIVER] [--case upper|lower] [--tag T] [--no-d]
  env/bin/python bootstrap/stage3/e2e_c.py material
RECEIVER defaults to bootstrap/stage3/c.py (c_readable.py runs the same way).
Writes build/stage3/e2e/result_TAG.json and stdout_TAG.txt.
"""
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = HERE.parent
ROOT = BOOT.parent
S4 = BOOT / "build" / "stage4"
SHEETS = S4 / "sheets"
OUT = BOOT / "build" / "stage3" / "e2e"
MAT = OUT / "material"
PDF = SHEETS / "stage4-release-pages.pdf"
# the free variant: (name, PDF page, dpi, cut); cut: None whole, else a function of (H, W) -> (y0, x0, y1, x1)
FREE = (("free_p1_600", 1, 600, None),
        ("free_p2_1200_top", 2, 1200, lambda H, W: (0, 0, H // 2, W)),
        ("free_p2_1200_bottom", 2, 1200, lambda H, W: (H // 2, 0, H, W)),
        ("free_p1_1200_quarter", 1, 1200,
         lambda H, W: ((H - H // 2) // 2, (W - W // 2) // 2, (H - H // 2) // 2 + H // 2, (W - W // 2) // 2 + W // 2)))
FREE_ASIS = (SHEETS / "arch_p0.pgm",)       # the clean simulated scan, fed as it is
FREE_CUTS = {"free_p1_600": "page 1 at 600 dpi, whole", "free_p2_1200_top": "page 2 at 1200 dpi, rows [0, H//2)",
             "free_p2_1200_bottom": "page 2 at 1200 dpi, rows [H//2, H)",
             "free_p1_1200_quarter": "page 1 at 1200 dpi, the centred quarter H//2 x W//2"}


sys.path.insert(0, str(BOOT))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import gs as GH  # noqa: E402  (bootstrap/gs.py, 2026-11-08: GS, render)
import paths as P  # noqa: E402  (bootstrap/paths.py, 2026-11-08: CHAIN, fresh)
CHAIN = Path(P.CHAIN)                       # the chain build, build/sheets/stage1/


def flags():
    p = cli.parser(__doc__)
    p.add_argument("cmd", choices=("run", "material"))
    p.add_argument("variant", nargs="?", help="run: the variant (VARIANT)")
    p.add_argument("receiver", nargs="?", help="run: the receiver, default bootstrap/stage3/c.py")
    p.add_argument("--case", default="upper", help="run: the chain build's case, default %(default)s")
    p.add_argument("--tag", help="run: default RECEIVER-stem_VARIANT_CASE")
    p.add_argument("--no-d", action="store_true", help="run: skip d.py's restore of the tree")
    return p


def prefix(case):
    """b.py[:S2] of the chain build of CASE: what b.py writes in front of c.py."""
    b = P.fresh(CHAIN / case)              # build.json, its files checked against it (2026-11-08)
    return (CHAIN / case / "b.py").read_bytes()[:b["s2"]]


def tree_files(top):
    top = Path(top)
    return {str(p.relative_to(top)): p.read_bytes() for p in sorted(top.rglob("*")) if p.is_file()}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 22), b""):
            h.update(blk)
    return h.hexdigest()


def pgm_header(path):
    """(W, H, offset of the pixels) of an 8-bit P5 file; comments allowed."""
    with open(path, "rb") as f:
        raw = f.read(512)
    assert raw[:2] == b"P5", path
    fields, at = [], 2
    while len(fields) < 3:
        while raw[at] in b" \t\r\n":
            at += 1
        if raw[at] == 35:                   # a comment line
            while raw[at] not in b"\r\n":
                at += 1
            continue
        s = at
        while raw[at] not in b" \t\r\n":
            at += 1
        fields.append(int(raw[s:at]))
    assert fields[2] == 255, (path, fields)
    return fields[0], fields[1], at + 1


def free_material():
    """The free variant's scans (the docstring): built where missing, then each
    file's size and SHA-256 written to material.json, or checked against it."""
    MAT.mkdir(parents=True, exist_ok=True)
    renders = {}
    for name, page, dpi, cut in FREE:
        out = MAT / (name + ".pgm")
        if out.exists():
            continue
        src = renders.get((page, dpi))
        if src is None:
            src = MAT / ("_render_p%d_%d.pgm" % (page, dpi))
            tmp = src.with_suffix(".tmp")
            GH.render(PDF, dpi, "pgmraw", str(tmp), first=page, last=page, safer=False)
            os.replace(tmp, src)
            renders[(page, dpi)] = src
        W, H, off = pgm_header(src)
        y0, x0, y1, x1 = cut(H, W) if cut else (0, 0, H, W)
        tmp = out.with_suffix(".tmp")
        with open(src, "rb") as f, open(tmp, "wb") as g:
            g.write(b"P5\n%d %d\n255\n" % (x1 - x0, y1 - y0))
            for y in range(y0, y1):
                f.seek(off + y * W + x0)
                g.write(f.read(x1 - x0))
        os.replace(tmp, out)
    for src in renders.values():            # the full renders are not kept
        src.unlink()
    files = []
    for name, page, dpi, cut in FREE:
        p = MAT / (name + ".pgm")
        W, H, _ = pgm_header(p)
        files.append(dict(name=name, path=str(p.relative_to(ROOT)), source="%s page %d" % (PDF.name, page),
                          dpi=dpi, pitch_px=3.0 * dpi / 600, cut=FREE_CUTS[name], width=W, height=H,
                          bytes=p.stat().st_size, sha256=sha_file(p)))
    for p in FREE_ASIS:
        W, H, _ = pgm_header(p)
        files.append(dict(name=p.stem, path=str(p.relative_to(ROOT)), source="as it is (stage 4's simulated scan)",
                          dpi=1200, cut="none", width=W, height=H, bytes=p.stat().st_size, sha256=sha_file(p)))
    rec = dict(pdf=dict(path=str(PDF.relative_to(ROOT)), bytes=PDF.stat().st_size, sha256=sha_file(PDF)),
               gs=GH.GS, gs_version=GH.version(),
               render="gs -q -dNOPAUSE -dBATCH -sDEVICE=pgmraw -rDPI -dFirstPage=N -dLastPage=N", files=files)
    mj = MAT / "material.json"
    if mj.exists():
        old = json.loads(mj.read_text())
        assert old["files"] == files and old["pdf"] == rec["pdf"], "the free material differs from material.json"
    else:
        mj.write_text(json.dumps(rec, indent=1) + "\n")
    return [ROOT / f["path"] for f in files]


def run(variant, receiver, tag, case="upper", with_d=True):
    rdir = OUT / ("run_" + tag)
    if rdir.exists():
        shutil.rmtree(rdir)
    rdir.mkdir(parents=True)
    if variant == "free":
        pages = free_material()
    else:
        pages = sorted(SHEETS.glob("%s_p*.pgm" % variant), key=lambda p: int(p.stem.rsplit("_p", 1)[1]))
    assert pages, "no %s pages under %s" % (variant, SHEETS)
    order = pages[:]
    random.Random(tag).shuffle(order)
    text = prefix(case) + Path(receiver).read_bytes()
    (rdir / "c.py").write_bytes(text)
    stdin = "".join("%s\n" % p for p in order) + "\n"
    env = dict(os.environ)          # -I ignores PYTHON* variables, so -u unbuffers (the timing split)
    env.pop("PYTHONPATH", None)
    t0 = time.time()
    proc = subprocess.Popen(["/usr/bin/time", "-l", sys.executable, "-I", "-u", "c.py"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            cwd=rdir, env=env, text=True, bufsize=1)
    proc.stdin.write(stdin)
    proc.stdin.close()
    lines = []
    for line in proc.stdout:
        lines.append((round(time.time() - t0, 2), line.rstrip("\n")))
    err = proc.stderr.read()
    proc.wait()
    wall = time.time() - t0
    payload = (S4 / "payload.bin").read_bytes()
    want = {"d.py": (S4 / "d.py").read_bytes(), "d.ata": (S4 / "d.ata").read_bytes()}
    close = [(t, l) for t, l in lines if "complete:" in l and "SHA-256" in l]
    m = re.search(r"(\d+) bytes, SHA-256 ([0-9a-f]{64})", close[0][1]) if close else None
    found = sorted(q.name for q in rdir.iterdir())
    rss = re.search(r"(\d+)\s+maximum resident set size", err)
    t_line = re.search(r"^\s*[\d.]+ real", err, re.M)          # /usr/bin/time -l's report begins here
    stderr = (err[:t_line.start()] if t_line else err).strip()
    res = {"variant": variant, "case": case, "tag": tag,
           "receiver": str(Path(receiver).resolve().relative_to(ROOT)),
           "receiver_sha256": sha(Path(receiver).read_bytes()), "prefix_bytes": len(prefix(case)),
           "c_py_run_sha256": sha(text), "pages": len(pages), "order": [p.stem for p in order],
           "returncode": proc.returncode, "stderr": stderr[-2000:],
           "close_line": close[0][1] if close else None,
           "close_size_ok": bool(m) and int(m.group(1)) == len(payload),
           "close_sha256_ok": bool(m) and m.group(2) == sha(payload),
           "d_py_byte_exact": (rdir / "d.py").exists() and (rdir / "d.py").read_bytes() == want["d.py"],
           "d_ata_byte_exact": (rdir / "d.ata").exists() and (rdir / "d.ata").read_bytes() == want["d.ata"],
           "files_written": [n for n in found if n != "c.py"],
           "scans_read": sum(1 for _, l in lines if "tiles placed" in l and ": page " in l),
           "wall_c_s": round(wall, 1), "close_s": close[0][0] if close else None,
           "max_rss_mb": round(int(rss.group(1)) / 2 ** 20, 1) if rss else None,
           "lines": [l for _, l in lines]}
    res["c_ok"] = (proc.returncode == 0 and not stderr and res["close_size_ok"] and res["close_sha256_ok"]
                   and res["d_py_byte_exact"] and res["d_ata_byte_exact"]
                   and res["files_written"] == ["d.ata", "d.py"])
    (OUT / ("stdout_%s.txt" % tag)).write_text(
        "".join("%9.2f  %s\n" % (t, l) for t, l in lines) + "--- stderr\n" + err)
    if with_d and res["c_ok"]:
        t = time.time()
        q = subprocess.run([sys.executable, "-I", "d.py", "tree"], cwd=rdir, capture_output=True, text=True,
                           env=env)
        res["d_returncode"], res["d_wall_s"] = q.returncode, round(time.time() - t, 1)
        res["d_stdout_tail"] = q.stdout.strip().split("\n")[-2:]
        res["d_stderr"] = q.stderr.strip()[-2000:]
        got, truth = tree_files(rdir / "tree"), tree_files(S4 / "tree")
        res["tree_files"] = len(truth)
        res["tree_missing"] = sorted(set(truth) - set(got))[:20]
        res["tree_extra"] = sorted(set(got) - set(truth))[:20]
        res["tree_differ"] = sorted(n for n in set(got) & set(truth) if got[n] != truth[n])[:20]
        res["tree_bytes"] = sum(map(len, truth.values()))
        res["tree_ok"] = (q.returncode == 0 and not res["tree_missing"] and not res["tree_extra"]
                          and not res["tree_differ"])
    res["ok"] = res["c_ok"] and (res.get("tree_ok", False) if with_d else True)
    (OUT / ("result_%s.json" % tag)).write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k not in ("lines", "order")}, indent=1))
    return res["ok"]


def main():
    p = flags()
    a = cli.parse(p)
    if a.cmd == "run" and a.variant is None:
        p.error("run needs a VARIANT")
    if a.cmd == "material" and (a.variant or a.receiver):
        p.error("material takes no positional")
    OUT.mkdir(parents=True, exist_ok=True)
    cmd = a.cmd
    if cmd == "run":
        variant = a.variant
        receiver = a.receiver or str(HERE / "c.py")
        case = a.case
        tag = a.tag or "%s_%s_%s" % (Path(receiver).stem, variant, case)
        sys.exit(0 if run(variant, receiver, tag, case, not a.no_d) else 1)
    if cmd == "material":
        for p in free_material():
            print(p.relative_to(ROOT))
        print((MAT / "material.json").read_text())
        return
    raise SystemExit("unknown command %s" % cmd)


if __name__ == "__main__":
    main()
