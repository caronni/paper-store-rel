"""pgm_reuse.py -- c.py reusing stage 2's PGM reader cb (inherited from b.py's
text in front) instead of carrying its own parse, priced and proven.

Primers: the record's lower b.py (build/sheets/stage1/lower/b.py) with its cb
(reader_lite_v1.py's) replaced by V8's or V16's text (build/stage3-revamp/
shape/pgm/variants/variants.json), nothing else moved: the chain would also
re-bake a few length constants, so the substitution is an approximation of
the chain-built b.py.  S2 of each = the offset of the reader's first top-level
statement e,n,s,t=b'',0,{},'?'.

Reuse text: c.py (bootstrap/stage3/c.py, untouched) with class Ae's __init__
replaced by C.W,C.H,C.F=cb(n) (buf = cb's raster, offset 0, one byte a
pixel), and the samplers' bpp / off / row (attributes C, G, Q) replaced by 1,
0 and W.  The same text serves V8 and V16 (cb hides the difference).

Proof: for every image of the estimate build (estimate/runs/scan.jsonl), the
chain's R2 pages (build/sheets/stage1/{lower,upper}/r2/*.pgm) and the stage-3
e2e material (build/stage3/e2e/material/*.pgm): the original Ae (c.py behind
the record b.py[:3944]) and the reuse Ae (behind each variant primer[:S2'])
give the same W, H and raster (original: buf[off:off+W*H*bpp:bpp]), the same
pitch estimate and the same box sums at 200 seeded points; a 16-bit image must
be refused by V8 and match under V16.  An extra group, the header cases of
shape/pgm/bpy and shape/pgm/cases, compares outcomes (raster or refusal).

Prices: exact bytes, typed/cm2_enc.encode(text, whole primer, (0,1,2,3,4,6)).

Full read (--read): the reuse text behind the V16 primer[:S2'] reads the
three e2e scans the way shape/judge_scan.py does (fake input(), Ak()), with
the original behind the record b.py as the control; the printed SHA-256 and
d.py / d.ata against build/stage4/.

Writes build/stage3-revamp/shape/pgm/reuse/ (b_v8.py, b_v16.py, c_reuse.py,
reuse.json, work/).  Prices in a pool of 4 processes, the rest sequential.
  PYTHONPATH=src:. env/bin/python bootstrap/stage3/lab/shape/pgm_reuse.py [--read]"""
import contextlib
import glob
import hashlib
import io
import json
import multiprocessing as mp
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BOOT = ROOT / "bootstrap"
sys.path.insert(0, str(BOOT / "typed"))
import cm2_enc  # noqa: E402

PGM = BOOT / "build" / "stage3-revamp" / "shape" / "pgm"
OUT = PGM / "reuse"
OUT.mkdir(parents=True, exist_ok=True)
ORDERS = (0, 1, 2, 3, 4, 6)
LOWER = (BOOT / "build" / "sheets" / "stage1" / "lower" / "b.py").read_bytes()
UPPER = (BOOT / "build" / "sheets" / "stage1" / "upper" / "b.py").read_bytes()
C = (BOOT / "stage3" / "c.py").read_text()
CB = json.loads((PGM / "variants" / "variants.json").read_text())["cb"]
MARK = b"e,n,s,t=b'',0,{},'?'"
S4 = BOOT / "build" / "stage4"
MAT = BOOT / "build" / "stage3" / "e2e" / "material"
SCANS = ["free_p1_600.pgm", "free_p2_1200_top.pgm", "free_p2_1200_bottom.pgm"]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def s2(b):
    assert b.count(MARK) == 1
    return b.index(MARK)


def rep(t, old, new):
    assert t.count(old) == 1, old[:60]
    return t.replace(old, new)


# ---- primers ----------------------------------------------------------------
assert LOWER.count(CB["today"].encode()) == 1
P = {"rec": LOWER,
     "V8": LOWER.replace(CB["today"].encode(), CB["V8"].encode()),
     "V16": LOWER.replace(CB["today"].encode(), CB["V16"].encode())}
S2 = {k: s2(v) for k, v in P.items()}
assert S2["rec"] == 3944 and s2(UPPER) == 3944
(OUT / "b_v8.py").write_bytes(P["V8"])
(OUT / "b_v16.py").write_bytes(P["V16"])

# ---- the reuse text -----------------------------------------------------------
OLD_INIT = ("\tdef __init__(C,n):\n"
            "\t\tG=b' \\t\\r\\n';D=open(n,'rb').read();F,E=[],2\n"
            "\t\tif D[:2]!=b'P5':raise c('not a binary PGM (P5)')\n"
            "\t\twhile A(F)<3:\n"
            "\t\t\twhile D[E]in G:E+=1\n"
            "\t\t\tif D[E]==35:\n"
            "\t\t\t\twhile D[E]not in b'\\r\\n':E+=1\n"
            "\t\t\t\tcontinue\n"
            "\t\t\tO=E\n"
            "\t\t\twhile D[E]not in G:E+=1\n"
            "\t\t\tF.append(int(D[O:E]))\n"
            "\t\tC.W,C.H,I=F;C.C=2 if I>255 else 1;C.F,C.G,C.Q=D,E+1,C.W*C.C\n")
NEW_INIT = "\tdef __init__(C,n):C.W,C.H,C.F=cb(n)\n"
EDITS = [
    (OLD_INIT, NEW_INIT),
    ("\t\tL,E,H=A.F,A.O,A.C;r=A.G+F*A.Q+G*H;return D(D(L[A:A+C*H:E*H])for A in range(r,r+C*A.Q,E*A.Q))\n",
     "\t\tL,E=A.F,A.O;r=F*A.W+G;return D(D(L[A:A+C:E])for A in range(r,r+C*A.W,E*A.W))\n"),
    ("for(N,a,V,W)in((F.C,F.Q,F.W,F.H),(F.Q,F.C,F.H,F.W)):", "for(N,a,V,W)in((1,F.W,F.W,F.H),(F.W,1,F.H,F.W)):"),
    ("O=F.G+(V-r)//2*N+", "O=(V-r)//2*N+"),
]
R = C
for a, b in EDITS:
    R = rep(R, a, b)
CATCH_OLD = "except(OSError,c,IndexError)as s:"
CATCH_NEW = "except(OSError,c,IndexError,KeyError,AssertionError)as s:"
RC = rep(R, CATCH_OLD, CATCH_NEW)
(OUT / "c_reuse.py").write_text(R)
(OUT / "c_reuse_catch.py").write_text(RC)


def names_bound(text):
    """every identifier bound or used as a name in the text (tokenize)."""
    import tokenize
    return {t.string for t in tokenize.generate_tokens(io.StringIO(text).readline) if t.type == tokenize.NAME}


def load_class(prefix, text, tag):
    ns = {"__name__": "c_" + tag}
    exec(compile(prefix + text, "c_" + tag, "exec"), ns)
    return ns["Ae"]


# ---- the proof ------------------------------------------------------------------
def images():
    seen, out = set(), []
    for line in open(BOOT / "build" / "stage3-revamp" / "estimate" / "runs" / "scan.jsonl"):
        r = json.loads(line)
        if "path" in r and r["path"] not in seen:
            seen.add(r["path"])
            out.append(("estimate", r["path"]))
    for case in ("lower", "upper"):
        for p in sorted(glob.glob(str(BOOT / "build" / "sheets" / "stage1" / case / "r2" / "*.pgm"))):
            out.append(("chain_" + case, p))
    for p in sorted(glob.glob(str(BOOT / "build" / "stage3" / "**" / "*.pgm"), recursive=True)):
        out.append(("stage3_e2e", p))
    return out


def extras():
    return [("header_" + Path(p).parent.name, p)
            for d in ("bpy", "cases") for p in sorted(glob.glob(str(PGM / d / "*.pgm")))]


def outcome(cls, path):
    try:
        s = cls(path)
    except Exception as e:  # noqa: BLE001
        return dict(refused=type(e).__name__), None
    return dict(W=s.W, H=s.H), s


def raster_orig(s):
    bpp, off = s.C, s.G
    r = s.F[off:off + s.W * s.H * bpp:bpp]
    return r, bpp


def compare(group, path, O, V8, V16, deep):
    row = dict(group=group, path=path, bytes=os.path.getsize(path))
    o, so = outcome(O, path)
    row["orig"] = o
    ro = None
    if so is not None:
        ro, bpp = raster_orig(so)
        row["bpp"] = bpp
        row["orig_raster_full"] = len(ro) == so.W * so.H
    for tag, cls in (("V8", V8), ("V16", V16)):
        v, sv = outcome(cls, path)
        res = dict(v)
        if sv is not None and so is not None:
            rv = sv.F[:sv.W * sv.H]
            res["same_dims"] = (sv.W, sv.H) == (so.W, so.H)
            res["same_raster"] = res["same_dims"] and rv == ro
            if not res["same_raster"] and res["same_dims"]:
                res["differ"] = sum(a != b for a, b in zip(rv, ro))
            if deep and res["same_raster"]:
                eo, ev = so.i(), sv.i()
                res["same_estimate"] = eo == ev
                rnd = random.Random(1)
                ok = True
                for pitch in (3.0, 6.0):
                    so.r(pitch)
                    sv.r(pitch)
                    for _ in range(100):
                        y, x = rnd.uniform(-5, so.H + 5), rnd.uniform(-5, so.W + 5)
                        ok &= so.l(y, x) == sv.l(y, x)
                res["same_box_200"] = ok
            del sv
        elif sv is None and so is None:
            res["both_refused"] = True
        else:
            res["one_refused"] = True
        row[tag] = res
    del so, ro
    return row


def verdict(row):
    """True when the row is as required: equal under both, or a 16-bit image
    refused by V8 and equal under V16, or refused by all."""
    def eq(r):
        return r.get("same_raster") and r.get("same_estimate", True) and r.get("same_box_200", True)
    if "refused" in row["orig"]:
        return row["V8"].get("both_refused") and row["V16"].get("both_refused")
    if row.get("bpp") == 2:
        return "refused" in row["V8"] and eq(row["V16"])
    return eq(row["V8"]) and eq(row["V16"])


# ---- prices -----------------------------------------------------------------------
def price(job):
    tag, text, prim = job
    t0 = time.time()
    n = len(cm2_enc.encode(text.encode(), prim, ORDERS))
    return tag, n, round(time.time() - t0, 1)


# ---- the full read -----------------------------------------------------------------
def read(tag, prefix, text):
    work = OUT / "work" / tag
    work.mkdir(parents=True, exist_ok=True)
    for f in ("d.py", "d.ata"):
        if (work / f).exists():
            (work / f).unlink()
    feed = iter([str(MAT / s) for s in SCANS] + [""])
    ns = {"__name__": "c_" + tag, "input": lambda prompt="": next(feed)}
    out = io.StringIO()
    cwd = os.getcwd()
    os.chdir(work)
    t0 = time.time()
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(prefix + text, "c.py", "exec"), ns)
            ns["Ak"]()
        err = None
    except Exception as e:  # noqa: BLE001
        err = repr(e)[:300]
    finally:
        os.chdir(cwd)
    r = dict(lines=out.getvalue().strip().split("\n"), error=err, wall_s=round(time.time() - t0, 1))
    r["sha_line"] = [x for x in r["lines"] if "SHA-256" in x]
    for f in ("d.py", "d.ata"):
        p = work / f
        r[f + "_equal_stage4"] = p.exists() and p.read_bytes() == (S4 / f).read_bytes()
    print(tag, json.dumps(r, indent=1), flush=True)
    return r


def main():
    rec = dict(made=time.strftime("%Y-%m-%d %H:%M"), orders=list(ORDERS),
               c_py=dict(path="bootstrap/stage3/c.py", bytes=len(C.encode()), sha256=sha(C.encode())),
               primers={k: dict(bytes=len(v), sha256=sha(v), s2=S2[k]) for k, v in P.items()},
               upper_b_py=dict(sha256=sha(UPPER), s2=s2(UPPER)),
               approximation="primer = record lower b.py with cb's text replaced only; the chain-built "
                             "b.py would also re-bake its length constants",
               reuse=dict(path=str((OUT / "c_reuse.py").relative_to(ROOT)), bytes=len(R.encode()),
                          sha256=sha(R.encode()), same_text_for_V8_and_V16=True,
                          edits=[dict(old=a, new=b) for a, b in EDITS]),
               reuse_catch=dict(path=str((OUT / "c_reuse_catch.py").relative_to(ROOT)), edit=[CATCH_OLD, CATCH_NEW]))
    nm = names_bound(C)
    rec["cb_in_c_py"] = "cb" in nm
    print("S2", S2, "cb in c.py names:", "cb" in nm, flush=True)
    jobs = [("a_today_rec_lower", C, P["rec"]), ("b_today_V8", C, P["V8"]), ("c_today_V16", C, P["V16"]),
            ("d_reuse_V8", R, P["V8"]), ("e_reuse_V16", R, P["V16"]), ("f_today_rec_upper", C, UPPER),
            ("g_reuse_catch_V16", RC, P["V16"])]
    with mp.Pool(4) as pool:
        pr = {t: dict(bytes=n, wall_s=w) for t, n, w in pool.map(price, jobs)}
    base = pr["a_today_rec_lower"]["bytes"]
    for v in pr.values():
        v["delta_vs_a"] = v["bytes"] - base
    rec["prices"] = pr
    print(json.dumps(pr, indent=1), flush=True)
    (OUT / "reuse.json").write_text(json.dumps(rec, indent=1))

    O = load_class(P["rec"][:S2["rec"]].decode(), C, "orig")
    V8 = load_class(P["V8"][:S2["V8"]].decode(), R, "v8")
    V16 = load_class(P["V16"][:S2["V16"]].decode(), R, "v16")
    rows = []
    for group, path in images():
        t0 = time.time()
        row = compare(group, path, O, V8, V16, deep=True)
        row["ok"] = bool(verdict(row))
        row["wall_s"] = round(time.time() - t0, 1)
        rows.append(row)
        print(group, Path(path).name, row["ok"], row["orig"], row.get("bpp"), row["wall_s"], flush=True)
    xrows = []
    for group, path in extras():
        row = compare(group, path, O, V8, V16, deep=False)
        row["ok"] = bool(verdict(row))
        xrows.append(row)
        print(group, Path(path).name, row["ok"], row["orig"], row["V8"], row["V16"], flush=True)
    rec["equivalence"] = dict(images=len(rows), ok=sum(r["ok"] for r in rows),
                              mismatches=[r["path"] for r in rows if not r["ok"]],
                              sixteen_bit=[r["path"] for r in rows if r.get("bpp") == 2], rows=rows)
    rec["header_cases"] = dict(files=len(xrows), as_required=sum(r["ok"] for r in xrows),
                               not_as_required=[r["path"] for r in xrows if not r["ok"]], rows=xrows)
    (OUT / "reuse.json").write_text(json.dumps(rec, indent=1))
    if "--read" in sys.argv:
        rec["full_read"] = dict(
            reuse16_V16=read("reuse16_V16", P["V16"][:S2["V16"]].decode(), R),
            control_today_rec=read("today_rec", P["rec"][:S2["rec"]].decode(), C),
            record_payload_sha256=sha((S4 / "payload.bin").read_bytes()))
        (OUT / "reuse.json").write_text(json.dumps(rec, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
