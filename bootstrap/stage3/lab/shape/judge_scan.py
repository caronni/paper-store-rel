"""judge_scan.py -- the stacked texts read the e2e material end to end, as the
chain runs c.py: b.py[:S2] + text, main() with the three scans of the stage-4
pages (free_p1_600, free_p2_1200_top, free_p2_1200_bottom) then an empty line
fed to input(), in a work folder; the printed lines, the wall per text, and
d.py / d.ata against build/stage4/'s.  One process, sequential.  Writes
build/stage3-revamp/shape/judge/scan.json.

  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/judge_scan.py name=path ...
"""
import contextlib
import hashlib
import io
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from judge_lib import X, OUT  # noqa: E402

MAT = X.BOOT / "build" / "stage3" / "e2e" / "material"
SCANS = ["free_p1_600.pgm", "free_p2_1200_top.pgm", "free_p2_1200_bottom.pgm"]
S4 = X.BOOT / "build" / "stage4"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def run(tag, text):
    work = OUT / "work" / tag
    work.mkdir(parents=True, exist_ok=True)
    for f in ("d.py", "d.ata"):
        if (work / f).exists():
            (work / f).unlink()
    feed = iter([str(MAT / s) for s in SCANS] + [""])
    stamps = []

    def fake_input(prompt=""):
        stamps.append(time.time())
        return next(feed)
    ns = {"__name__": "c_" + tag, "input": fake_input}
    out = io.StringIO()
    cwd = os.getcwd()
    os.chdir(work)
    t0 = time.time()
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(X.PRE + text, "c.py", "exec"), ns)
            if "if __name__=='__main__':Ak()" in text:
                ns["Ak"]()
        err = None
    except Exception as e:  # noqa: BLE001
        err = repr(e)[:300]
    finally:
        os.chdir(cwd)
    wall = time.time() - t0
    per = [round(b - a, 1) for a, b in zip(stamps, stamps[1:])]
    r = dict(lines=out.getvalue().strip().split("\n"), error=err, wall_s=round(wall, 1), per_scan_s=per)
    for f, ref in (("d.py", S4 / "d.py"), ("d.ata", S4 / "d.ata")):
        p = work / f
        r[f + "_equal"] = p.exists() and p.read_bytes() == ref.read_bytes()
    print(tag, json.dumps(r, indent=1), flush=True)
    return r


def main():
    p = OUT / "scan.json"
    res = json.loads(p.read_text()) if p.exists() else {}
    for a in sys.argv[1:]:
        tag, path = a.split("=", 1)
        text = (X.SNAP / "c.py").read_text() if path == "snapshot" else Path(path).read_text()
        res[tag] = dict(path=path, sha256=sha(text.encode()), **run(tag, text))
        p.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
