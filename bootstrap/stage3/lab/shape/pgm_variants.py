"""pgm_variants.py -- two netpbm-reading variants of cb, the PGM reader of
the typed stage-2 reader (r2reader/reader_lite_v1.py), checked.  The variants
are full reader texts under build/stage3-revamp/shape/pgm/variants/:
reader_v8.py (P5, maxval 1..255) and reader_v16.py (P5, maxval 1..65535, the
high byte of a 2-byte sample); each must differ from reader_lite_v1.py only
in cb's text (asserted).  Re-does, from those two files:
 1. every small file, cases/*.pgm and writers/*.pgm (from pgm_cases.py and
    pgm_writers.py), through cb today, V8 and V16, against c.py's parse (the
    snapshot's readable Scan, re-run; its outcome as cases.json and
    writers.json record it) and against netpbm itself (pnmtopnm's output,
    its first image, when the tool is present); plus a few spec files written to
    variants/spec/ (maxval 0, 256, 65536, a truncated raster, a comment right
    after the maxval's digits, a comment ended by a lone CR, junk before the
    width);
 2. the snapshot b.py with its cb text replaced by V8's and by V16's, one
    b.py process per header variant of the real R2 page (pgm_bpy.py's list),
    in variants/bpy_v8/ and variants/bpy_v16/; today's line from bpy.json;
 3. cb's typed size (count_reader.py's count: non-blank, non-comment lines,
    characters with the indent) and count_reader.py on the three readers.
Writes variants/variants.json and the files named above.  Sequential, one
process at a time; part 2 about 3 s per b.py run.
  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/pgm_variants.py [--no-bpy]"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BOOT = ROOT / "bootstrap"
SNAP = BOOT / "build" / "stage3-revamp" / "shape" / "snapshot"
OUT = BOOT / "build" / "stage3-revamp" / "shape" / "pgm"
VAR = OUT / "variants"
SPEC = VAR / "spec"
SPEC.mkdir(parents=True, exist_ok=True)
PNMTOPNM = shutil.which("pnmtopnm") or ("/opt/homebrew/bin/pnmtopnm" if Path("/opt/homebrew/bin/pnmtopnm").exists() else None)


def cut(text, start, end):
    return text[text.index(start):text.index(end)]


def size(text):
    lines = [x for x in text.splitlines() if x.strip() and not x.strip().startswith("#")]
    return dict(chars=sum(map(len, lines)), lines=len(lines), stripped=sum(len(x.strip()) for x in lines))


lite = (BOOT / "r2reader" / "reader_lite_v1.py").read_text()
CB = {"today": cut(lite, "def cb(c):", "def fr(s,r):")}
for name, f in (("V8", "reader_v8.py"), ("V16", "reader_v16.py")):
    t = (VAR / f).read_text()
    CB[name] = cut(t, "def cb(c):", "def fr(s,r):")
    assert lite.replace(CB["today"], CB[name]) == t, f + " differs from reader_lite_v1.py outside cb"
FN = {}
for name, src in CB.items():
    ns = {}
    exec(src, ns)
    FN[name] = ns["cb"]

ns3 = {}
exec(cut((SNAP / "c_readable.py").read_text(), "class Scan:", "\n    def aperture("), ns3)
Scan = ns3["Scan"]

# the intended picture of cases/ (pgm_cases.py's construction)
W, H = 8, 6
V = [5 * i + 3 for i in range(W * H)]
RAW8 = bytes(V)
RAW15 = bytes(v >> 4 for v in V)

# spec files: header traits the cases do not carry; netpbm is the judge
SPECS = [
    ("maxval_0", b"P5\n8 6\n0\n" + bytes(48)),
    ("maxval_256", b"P5\n8 6\n256\n" + b"".join(v.to_bytes(2, "big") for v in V)),
    ("maxval_65536", b"P5\n8 6\n65536\n" + b"".join((v * 257).to_bytes(2, "big") for v in V)),
    ("truncated_by_one", b"P5\n8 6\n255\n" + RAW8[:-1]),
    ("comment_right_after_maxval", b"P5\n8 6\n255# c\n" + RAW8),
    ("comment_ended_by_lone_cr", b"P5\n# c\r8 6\n255\n" + RAW8),
    ("junk_before_width", b"P5\nx8 6\n255\n" + RAW8),
]
for name, data in SPECS:
    (SPEC / (name + ".pgm")).write_bytes(data)


def scan(p):
    """c.py's parse (readable Scan): (w, h, raster of high bytes) or the exception."""
    try:
        s = Scan(str(p))
        return s.W, s.H, bytes(s.buf[s.off + k * s.bpp] for k in range(s.W * s.H)), s.bpp
    except Exception as e:  # noqa: BLE001
        return "%s: %s" % (type(e).__name__, str(e)[:60])


def netpbm(p):
    """netpbm's reading of the FIRST image: pnmtopnm's output, (magic, w, h, maxval,
    high-byte raster, note) or its error.  pnmtopnm reads every image in the
    stream; bytes left after the first raster make it fail on a 'second image'
    after it has written the first one, which is then taken as netpbm's reading
    (the note keeps the error)."""
    if not PNMTOPNM:
        return "no pnmtopnm"
    r = subprocess.run([PNMTOPNM, str(p)], capture_output=True)
    err = r.stderr.decode("latin1").strip().split("\n")[-1][:110]
    o = r.stdout
    if not o.startswith(b"P"):
        return "refused: " + err
    magic, w, h, mx = o[:2], *[int(t) for t in o[2:40].split()[:3]]
    at = 2
    for _ in range(3):                      # pnmtopnm writes no comments: 3 tokens, 1 delimiter each
        while o[at] in b" \t\r\n":
            at += 1
        while o[at] not in b" \t\r\n":
            at += 1
    at += 1
    bpp = 2 if mx > 255 else 1
    ch = 3 if magic == b"P6" else 1
    if len(o) < at + w * h * bpp * ch:
        return "refused: " + err
    return (magic.decode(), w, h, mx, bytes(o[at + k * bpp * ch] for k in range(w * h)),
            "then rc %d on the rest: %s" % (r.returncode, err) if r.returncode else "")


def run(fn, p):
    try:
        m, r, z = fn(str(p))
    except Exception as e:  # noqa: BLE001
        return dict(refused="%s: %s" % (type(e).__name__, str(e)[:60]))
    return dict(w=m, h=r, raster=z[:m * r], pad_ok=len(z) == 2 * m * r and set(z[m * r:]) <= {128})


def json_cpy(group):
    rec = json.load(open(OUT / (group + ".json")))
    out = {}
    for r in rec["rows"]:
        if group == "cases":
            c = r["c_py"]
            out[r["case"] + ".pgm"] = c["outcome"] + (" (%s)" % c.get("exc") if c["outcome"] == "exception" else "")
        else:
            out[r["file"]] = r.get("c_py", "-")
    return out


def judge(name, o, sc, nb, intended):
    """One variant's outcome in words, and whether it is what the variant must do."""
    if "refused" in o:
        txt = "refused (%s)" % o["refused"].split(":")[0]
        if name == "today":
            return txt, None
        must_refuse = isinstance(sc, str) or (sc[3] == 2 and name == "V8") or (isinstance(nb, str) and nb.startswith("refused"))
        return txt, must_refuse
    parts = ["%dx%d" % (o["w"], o["h"])]
    ok = None
    if not isinstance(sc, str):
        eq = (o["w"], o["h"], o["raster"]) == sc[:3]
        parts.append("== c.py" if eq else "!= c.py (%d differ)" % sum(a != b for a, b in zip(o["raster"], sc[2])))
        ok = eq and o["pad_ok"] and not (sc[3] == 2 and name == "V8")
    if not isinstance(nb, str) and nb[0] == "P5":
        eqn = (o["w"], o["h"], o["raster"]) == nb[1:3] + (nb[4],)
        parts.append("== netpbm" if eqn else "!= netpbm")
        if name != "today":
            ok = (ok is not False) and eqn
    elif isinstance(nb, str) and nb.startswith("refused") and name != "today":
        parts.append("netpbm refuses")
        ok = False
    if intended is not None:
        parts.append("picture right" if o["raster"] == intended and (o["w"], o["h"]) == (W, H)
                     else "picture wrong (%d differ)" % sum(a != b for a, b in zip(o["raster"], intended)))
    if not o["pad_ok"]:
        parts.append("PAD WRONG")
    if isinstance(sc, str) and name != "today" and ok is None:
        ok = False                          # c.py refuses, the variant reads: only P2/P6 here
    return ", ".join(parts), ok


cases_cpy, writers_cpy = json_cpy("cases"), json_cpy("writers")
files = ([("cases", p) for p in sorted((OUT / "cases").glob("*.pgm"))]
         + [("writers", p) for p in sorted((OUT / "writers").glob("*.pgm"))]
         + [("spec", SPEC / (n + ".pgm")) for n, _ in SPECS])
rows = []
for group, p in files:
    sc, nb = scan(p), netpbm(p)
    intended = (RAW15 if p.stem == "maxval_15" else RAW8) if group == "cases" else None
    row = dict(group=group, file=p.name,
               c_py=cases_cpy.get(p.name) if group == "cases" else writers_cpy.get(p.name) if group == "writers" else
               ("w %d h %d bpp %d" % (sc[0], sc[1], sc[3]) if not isinstance(sc, str) else sc),
               netpbm=nb if isinstance(nb, str) else "%s %dx%d maxval %d" % nb[:4] + (" (%s)" % nb[5] if nb[5] else ""))
    for name in ("today", "V8", "V16"):
        txt, ok = judge(name, run(FN[name], p), sc, nb, intended)
        row[name] = txt
        if name != "today":
            row[name + "_as_required"] = ok
    rows.append(row)
    print("%-8s %-36s | c.py: %-44s | netpbm: %-26s | today: %-40s | V8: %-40s %s | V16: %-40s %s" % (
        group, p.name, row["c_py"][:44], row["netpbm"][:26], row["today"], row["V8"], row["V8_as_required"],
        row["V16"], row["V16_as_required"]), flush=True)

# part 2: b.py on the real page's header variants
src = (BOOT / "build" / "sheets" / "stage1" / "upper" / "r2" / "page_p0.nominal-b030.pgm").read_bytes()
HDR = b"P5\n947 1290\n255\n"
assert src.startswith(HDR) and len(src) == len(HDR) + 947 * 1290
RAW = src[len(HDR):]
PAGE = [
    ("plain", HDR + RAW),
    ("gs_comment_before_dims", b"P5\n# Image generated by GPL Ghostscript (device=pgmraw)\n947 1290\n255\n" + RAW),
    ("gimp_comment_before_dims", b"P5\n# CREATOR: GIMP PNM Filter Version 1.1\n947 1290\n255\n" + RAW),
    ("comment_between_dims_and_maxval", b"P5\n947 1290\n# c\n255\n" + RAW),
    ("sixteen_bit_be", b"P5\n947 1290\n65535\n" + b"".join(bytes((v, v)) for v in RAW)),
    ("trailing_newline", HDR + RAW + b"\n"),
    ("crlf", b"P5\r\n947 1290\r\n255\r\n" + RAW),
    ("maxval_15", b"P5\n947 1290\n15\n" + bytes(v >> 4 for v in RAW)),
]
today = {r["variant"]: r["lines"] for r in json.load(open(OUT / "bpy.json"))["rows"]}
bpy = []
if "--no-bpy" not in sys.argv:
    snap_b = (SNAP / "b.py").read_text()
    assert snap_b.count(CB["today"]) == 1, "snapshot b.py's cb is not reader_lite_v1.py's"
    for name in ("V8", "V16"):
        wd = VAR / ("bpy_" + name.lower())
        wd.mkdir(exist_ok=True)
        (wd / "b.py").write_text(snap_b.replace(CB["today"], CB[name]))
    for vname, data in PAGE:
        row = dict(variant=vname, bytes=len(data), today=today.get(vname))
        for name in ("V8", "V16"):
            wd = VAR / ("bpy_" + name.lower())
            p = wd / (vname + ".pgm")
            p.write_bytes(data)
            if (wd / "c.py").exists():
                (wd / "c.py").unlink()
            t0 = time.time()
            r = subprocess.run([sys.executable, "b.py"], cwd=wd, input=p.name + "\n\n",
                               capture_output=True, text=True)
            row[name] = r.stdout.replace("file: ", "").strip().split("\n")
            row[name + "_rc"] = r.returncode
            row[name + "_stderr"] = r.stderr[-300:]
            row[name + "_wall_s"] = round(time.time() - t0, 1)
            p.unlink()                      # 1.2-2.4 MB each; the bytes are rebuilt from the page
        bpy.append(row)
        print("%-34s today %-16s V8 %-16s V16 %-16s" % (vname, today.get(vname), row["V8"], row["V16"]), flush=True)


def audit(path):
    r = subprocess.run([sys.executable, str(BOOT / "r2reader" / "count_reader.py"), str(path)],
                       capture_output=True, text=True, cwd=ROOT)
    return dict(rc=r.returncode, out=r.stdout.strip())


sizes = {n: size(t) for n, t in CB.items()}
audits = {"reader_lite_v1.py": audit(BOOT / "r2reader" / "reader_lite_v1.py"),
          "reader_v8.py": audit(VAR / "reader_v8.py"), "reader_v16.py": audit(VAR / "reader_v16.py")}
for k, v in sizes.items():
    print("cb %-5s %s" % (k, v))
for k, v in audits.items():
    print("count_reader %-18s rc %d %s" % (k, v["rc"], v["out"]))
prev = json.load(open(VAR / "variants.json")) if (VAR / "variants.json").exists() else {}
json.dump(dict(cb=CB, sizes=sizes, count_reader=audits, netpbm=PNMTOPNM,
               cases=rows, bpy=bpy or prev.get("bpy", []),
               bpy_source="build/sheets/stage1/upper/r2/page_p0.nominal-b030.pgm, the snapshot b.py with cb replaced"),
          open(VAR / "variants.json", "w"), indent=1)
