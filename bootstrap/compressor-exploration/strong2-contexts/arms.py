"""Runner for the strong2 context arms (the lab's one measuring instrument).

  arms.py quick DEC              64 KiB of py1M and of md1M: encode, decode with
                                 DEC's own unz, compare byte for byte; sizes, times
  arms.py measure DEC [S ...]    encode the samples (default py1M md1M json1M
                                 T1_1MB) in parallel; one JSON line per sample
                                 appended to results.jsonl
  arms.py verify DEC S           encode S, decode it with DEC's unz, compare byte
                                 for byte (the refuter's check; about twice the
                                 encode time)
  arms.py table [results.jsonl]  the results against the base arm, as markdown

DEC is a decoder file in this directory in r3/arch/derive.py's mould (BEGIN/END
DECODER, HEAD, BUF, RET and the CODER block unchanged), or 'base' for
r3/arch/dec_strong2.py.  The encoder is always derived from DEC's text, so an
arm's encoder cannot drift from its decoder; a decoder that reads ahead of b[i]
passes the encoder and fails the decode, which is why quick/verify decode.
Samples: samples.py.  Decoder cost: the DECODER block's characters and lines.
"""
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "bootstrap" / "r3" / "arch"))
import derive  # noqa: E402

SAMPLES = ROOT / "bootstrap" / "build" / "compressor-exploration" / "strong2-contexts" / "samples"
RESULTS = HERE / "results.jsonl"
BASE = ROOT / "bootstrap" / "r3" / "arch" / "dec_strong2.py"
DEFAULT = ["py1M", "md1M", "json1M", "T1_1MB"]


def dec_path(name):
    if name == "base":
        return BASE
    p = Path(name)
    return p if p.exists() else HERE / name


def block(path):
    text = Path(path).read_text()
    return text.split("# BEGIN DECODER", 1)[1].split("# END DECODER", 1)[0]


def decoder(path):
    ns = {}
    exec(compile(block(path), str(path) + ":dec", "exec"), ns)
    return ns["unz"]


def cost(path):
    b, b0 = block(path), block(BASE)
    return {"chars": len(b), "lines": b.count("\n"), "dchars": len(b) - len(b0), "dlines": b.count("\n") - b0.count("\n")}


def sample(name):
    return (SAMPLES / (name + ".tar")).read_bytes()


def encode(args):
    path, sname, data = args
    enc = derive.make_encoder(str(path))
    t = time.time()
    z = enc(data)
    return sname, len(data), len(z), round(time.time() - t, 1)


def roundtrip(path, data, label):
    enc, unz = derive.make_encoder(str(path)), decoder(path)
    t = time.time()
    z = enc(data)
    te = time.time() - t
    t = time.time()
    out = unz(z)
    td = time.time() - t
    ok = out == data
    print(f"{label}: in {len(data)} B, out {len(z)} B, encode {te:.1f} s, decode {td:.1f} s, round trip {'OK' if ok else 'FAILED'}", flush=True)
    if not ok:
        n = next((i for i, (x, y) in enumerate(zip(out, data)) if x != y), min(len(out), len(data)))
        print(f"  first difference at byte {n} (decoded {len(out)} B)", flush=True)
    return ok


def main():
    cmd = sys.argv[1]
    if cmd == "table":
        rows = [json.loads(l) for l in Path(sys.argv[2] if len(sys.argv) > 2 else RESULTS).read_text().splitlines() if l.strip()]
        last = {}
        for r in rows:
            last[r["arm"], r["sample"]] = r
        arms = sorted({a for a, s in last}, key=lambda a: (a != "base", a))
        names = sorted({s for a, s in last}, key=lambda s: (DEFAULT + ["py4M"]).index(s) if s in DEFAULT + ["py4M"] else 99)
        print("| arm | dchars / dlines | " + " | ".join(names) + " |")
        print("|---|---|" + "---|" * len(names))
        for a in arms:
            cells = []
            for s in names:
                r, b = last.get((a, s)), last.get(("base", s))
                if r is None:
                    cells.append("")
                elif b is None or a == "base":
                    cells.append(f"{r['out']:,} B ({r['enc_s']} s)")
                else:
                    d = r["out"] - b["out"]
                    cells.append(f"{r['out']:,} B, {d:+,} B ({100 * d / b['out']:+.2f} %), {r['enc_s']} s")
            c = next((r for (aa, s), r in last.items() if aa == a), None)
            print(f"| {a} | {c['dchars']:+d} / {c['dlines']:+d} | " + " | ".join(cells) + " |")
        return
    path = dec_path(sys.argv[2])
    arm = "base" if path == BASE else path.stem
    if cmd == "quick":
        ok = True
        for s in ("py1M", "md1M"):
            ok &= roundtrip(path, sample(s)[:65536], f"{arm} {s}[:64K]")
        print(arm, "cost", cost(path), flush=True)
        sys.exit(0 if ok else 1)
    if cmd == "verify":
        ok = roundtrip(path, sample(sys.argv[3]), f"{arm} {sys.argv[3]}")
        sys.exit(0 if ok else 1)
    if cmd == "measure":
        names = sys.argv[3:] or DEFAULT
        sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]
        c = cost(path)
        jobs = [(path, s, sample(s)) for s in names]
        with ProcessPoolExecutor(min(len(jobs), max(1, (os.cpu_count() or 2) - 2))) as pool:
            for sname, n, z, secs in pool.map(encode, jobs):
                row = {"arm": arm, "sample": sname, "in": n, "out": z, "enc_s": secs, "dec_sha": sha, **c,
                       "time": time.strftime("%Y-%m-%dT%H:%M:%S")}
                with open(RESULTS, "a") as f:
                    f.write(json.dumps(row) + "\n")
                print(f"{arm} {sname}: in {n} B, out {z} B, {secs} s", flush=True)
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
