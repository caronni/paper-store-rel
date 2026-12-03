"""Arm 'dict': an encoder-side identifier dictionary in front of the unchanged
base decoder (r3/arch/dec_strong2.py); the decoder side gains only inv() below.

transform(data, n, kw):
  candidates = the whole identifiers of data, regex
  (?<![A-Za-z0-9_])[A-Za-z_][A-Za-z0-9_]* of length >= 3 (kw: only Python
  keywords); the n (<= 127) with the largest count * (len - 1) are the words;
  every byte >= 0x7F is escaped as 0x7F + byte; every whole-identifier
  occurrence of word k becomes the byte 0x80 + k.
  stream = b'\\n'.join(words) + b'\\0' + body.
inv(stream) undoes it exactly (the decoder's added cost: chars/lines of the
INVERSE block; rows carry chars/lines = base DECODER block + INVERSE block,
dchars/dlines = the INVERSE block).

  dict_arm.py quick                 64 KiB of py1M and md1M, every variant
  dict_arm.py measure [S ...]       full samples (default py1M md1M): encode the
                                    transformed stream with the derived base
                                    encoder, decode with the base unz, check
                                    inv(unz(z)) == data, append rows
Variants (arm names): dict (n = 127), dict-32, dict-64, dict-kw (keywords only).
"""
import hashlib
import json
import keyword
import os
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import arms  # noqa: E402

VARIANTS = {"dict": (127, False), "dict-32": (32, False), "dict-64": (64, False), "dict-kw": (127, True)}
IDENT = re.compile(rb"(?<![A-Za-z0-9_])[A-Za-z_][A-Za-z0-9_]*")

# BEGIN INVERSE
def inv(z):
    d, z = z.split(b'\0', 1)
    d, o, e = d.split(b'\n'), bytearray(), 0
    for c in z:
        o += bytes([c]) if e or c < 127 else d[c - 128] if c > 127 else b''
        e = c == 127 and not e
    return bytes(o)
# END INVERSE


def transform(data, n=127, kw=False):
    cnt = Counter(m for m in IDENT.findall(data) if len(m) >= 3)
    if kw:
        cnt = Counter({w: v for w, v in cnt.items() if w.decode() in keyword.kwlist})
    words = [w for w, _ in sorted(cnt.items(), key=lambda t: (-t[1] * (len(t[0]) - 1), t[0]))[:min(n, 127)]]
    code = {w: bytes([128 + k]) for k, w in enumerate(words)}
    esc = re.sub(rb"[\x7f-\xff]", lambda m: b"\x7f" + m[0], data)
    body = IDENT.sub(lambda m: code.get(m[0], m[0]), esc)
    return b"\n".join(words) + b"\0" + body


def inv_cost():
    t = Path(__file__).read_text().split("# BEGIN INVERSE\n", 1)[1].split("# END INVERSE", 1)[0]
    return len(t), t.count("\n")


def run(args):
    arm, sname, data, full = args
    n, kw = VARIANTS[arm]
    s = transform(data, n, kw)
    enc, unz = arms.derive.make_encoder(str(arms.BASE)), arms.decoder(arms.BASE)
    t = time.time()
    z = enc(s)
    te = round(time.time() - t, 1)
    t = time.time()
    ok = inv(unz(z)) == data
    td = round(time.time() - t, 1)
    return arm, sname, len(data), len(s), len(z), te, td, ok


def main():
    cmd = sys.argv[1]
    names = sys.argv[2:] or ["py1M", "md1M"]
    full = cmd == "measure"
    jobs = [(a, s, arms.sample(s) if full else arms.sample(s)[:65536], full) for a in VARIANTS for s in names]
    for a, s, d, _ in jobs:  # the transform alone, exactly inverted
        assert inv(transform(d, *VARIANTS[a])) == d, (a, s)
    sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]
    ic, il = inv_cost()
    b0 = arms.block(arms.BASE)
    c = {"chars": len(b0) + ic, "lines": b0.count("\n") + il, "dchars": ic, "dlines": il}
    print("inverse cost", ic, "chars", il, "lines", flush=True)
    bad = False
    with ProcessPoolExecutor(int(os.environ.get("DICT_JOBS", "4"))) as pool:
        for arm, sname, n, ns, z, te, td, ok in pool.map(run, jobs):
            print(f"{arm} {sname}{'' if full else '[:64K]'}: in {n} B, stream {ns} B, out {z} B, "
                  f"encode {te} s, decode {td} s, round trip {'OK' if ok else 'FAILED'}", flush=True)
            bad |= not ok
            if full and ok:
                row = {"arm": arm, "sample": sname, "in": n, "out": z, "enc_s": te, "dec_sha": sha, **c,
                       "time": time.strftime("%Y-%m-%dT%H:%M:%S")}
                with open(arms.RESULTS, "a") as f:
                    f.write(json.dumps(row) + "\n")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
