"""pgm_writers.py -- which writer puts what header: the tools present on this
machine (ghostscript pgm and pgmraw, PIL, netpbm pngtopnm / pnmtopnm /
ppmtopgm, djpeg, sips), each on one small image; the header bytes and what
cb (reader_lite_v1.py) and c.py's parse (snapshot class Ae) make of the file.
Nothing installed.  Writes build/stage3-revamp/shape/pgm/writers/ and
writers.json.  One process at a time, small.
  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/pgm_writers.py"""
import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image
import PIL

ROOT = Path(__file__).resolve().parents[4]
BOOT = ROOT / "bootstrap"
SNAP = BOOT / "build" / "stage3-revamp" / "shape" / "snapshot"
OUT = BOOT / "build" / "stage3-revamp" / "shape" / "pgm"
WD = OUT / "writers"
WD.mkdir(parents=True, exist_ok=True)


def cut(text, start, end):
    return text[text.index(start):text.index(end)]


ns = {}
exec(cut((BOOT / "r2reader" / "reader_lite_v1.py").read_text(), "def cb(c):", "def fr(s,r):"), ns)
cb = ns["cb"]
ns2 = {"A": len, "D": sum, "I": .0, "C": None}
exec(cut((SNAP / "c.py").read_text(), "class Ae:", "def Af("), ns2)
Ae = ns2["Ae"]

# the source picture: 40 x 30 grey ramp, PIL's own pixels the truth
src = Image.new("L", (40, 30))
src.putdata([(7 * x + 3 * y) % 251 for y in range(30) for x in range(40)])
src.save(WD / "src.png")
src.save(WD / "src.jpg", quality=95)
(WD / "page.ps").write_text("%!PS\n/Helvetica findfont 20 scalefont setfont 10 10 moveto (PGM) show showpage\n")


def which(n):
    return shutil.which(n)


def sh(cmd, out=None):
    with open(out, "wb") if out else open("/dev/null", "wb") as fo:
        r = subprocess.run(cmd, cwd=WD, stdout=fo if out else subprocess.PIPE, stderr=subprocess.PIPE)
    return r.returncode, r.stderr.decode("latin1")[-200:]


runs = []
gs = "/opt/homebrew/bin/gs"
for dev in ("pgm", "pgmraw"):
    runs.append(("ghostscript -sDEVICE=%s" % dev, "gs_%s.pgm" % dev,
                 [gs, "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=" + dev, "-r20",
                  "-sOutputFile=gs_%s.pgm" % dev, "page.ps"], None))
runs.append(("PIL Image.save PGM", "pil.pgm", None, None))
runs.append(("PIL Image.save PGM 16-bit (mode I;16)", "pil16.pgm", None, None))
if which("pngtopnm"):
    runs.append(("netpbm pngtopnm", "pngtopnm.pgm", [which("pngtopnm"), "src.png"], "pngtopnm.pgm"))
if which("pnmtopnm"):
    runs.append(("netpbm pnmtopnm (from PIL's pil.pgm)", "pnmtopnm.pgm", [which("pnmtopnm"), "pil.pgm"], "pnmtopnm.pgm"))
if which("ppmtopgm") and which("pngtopnm"):
    runs.append(("netpbm ppmtopgm (from pngtopnm)", "ppmtopgm.pgm", [which("ppmtopgm"), "pngtopnm.pgm"], "ppmtopgm.pgm"))
if which("djpeg"):
    runs.append(("libjpeg-turbo djpeg -grayscale", "djpeg.pgm", [which("djpeg"), "-grayscale", "src.jpg"], "djpeg.pgm"))
if which("sips"):
    runs.append(("macOS sips -s format pbm (L PNG in)", "sips.pgm",
                 [which("sips"), "-s", "format", "pbm", "src.png", "--out", "sips.pgm"], None))

rows = []
for label, fname, cmd, out in runs:
    f = WD / fname
    if f.exists():
        f.unlink()
    rc, err = 0, ""
    if cmd is None and fname == "pil.pgm":
        src.save(f)
    elif cmd is None and fname == "pil16.pgm":
        Image.frombytes("I;16", (40, 30), b"".join((v * 257).to_bytes(2, "little") for v in src.getdata())).save(f)
    else:
        rc, err = sh(cmd, WD / out if out else None)
    row = dict(writer=label, file=fname, rc=rc, stderr=err)
    if f.exists() and f.stat().st_size:
        b = f.read_bytes()
        row["head"] = b[:80].decode("latin1").split("\n")[:4]
        row["size"] = len(b)
        try:
            m, r, z = cb(str(f))
            row["cb"] = "w %d h %d, %s" % (m, r, "pixels = the last w*h bytes")
            if fname in ("pil.pgm", "pngtopnm.pgm", "pnmtopnm.pgm", "ppmtopgm.pgm", "sips.pgm"):
                row["cb"] += ", match source %s" % (z[:m * r] == src.tobytes())
        except Exception as e:  # noqa: BLE001
            row["cb"] = "%s: %s" % (type(e).__name__, str(e)[:80])
        try:
            s = Ae(str(f))
            row["c_py"] = "w %d h %d bpp %d off %d" % (s.W, s.H, s.E, s.O)
        except Exception as e:  # noqa: BLE001
            row["c_py"] = "%s: %s" % (type(e).__name__, str(e)[:80])
    rows.append(row)
    print(json.dumps(row))
json.dump(dict(pil=PIL.__version__, rows=rows), open(OUT / "writers.json", "w"), indent=1)
