"""unit_c.py -- the scan-free checks on stage3/c_readable.py (the source of
record) and c.py, each run as b.py writes it: the chain build's slice
b.py[:S2] in front (build/sheets/stage1/CASE/, bootstrap/paths.CHAIN,
stage1/chain_v2.py build; since 2026-11-08 checked first with paths.fresh,
build.json's files_sha256 against the files), which provides d, the cm2 decoder, the one name c.py takes from it
(bootstrap/STAGE3-REVAMP-2026-11-03.md cards 5.3 to 5.6; c.py carries its
own CRC-32 since 2026-11-05).  main()'s own glue is driven with a stand-in
Receiver whose one volume closes with a given payload (the record's harness of
bootstrap/r3/arch/test_arch.py, as compressor-exploration/encoder-side/
mono_test.py adapted it to a renamed form).
  prefix     per case: the slice compiles and ends where b.py's top-level code
             begins; it defines d and no function b (since 2026-11-05 c.py carries its
             own crc32(), checked here against zlib on the standard check value, the
             empty string, 300 random strings and 264-byte tile buffers); its d()
             decodes cm2_enc's output cold and primed, at the default orders
             and at others passed, and stops at the text's last byte;
  unbound    neither c_readable.py nor c.py binds d anywhere (no
             assignment, argument, def, class, import, loop, comprehension or
             except target), and each uses it as a free name;
  synthetic  a payload made here: a small d.py compressed cold by
             typed/cm2_enc.py at the orders (0, 2, 3, 7), the header (the
             count, the orders, the 2-byte length), a few bytes of d.ata; main()
             writes d.py and d.ata byte-exact and nothing else, prints the close
             line (size and SHA-256) and the instruction line, and stops: the
             scan after the close is never read;
  stage4     bootstrap/build/stage4/payload.bin closed the same way: d.py and
             d.ata equal bootstrap/build/stage4/d.py and d.ata byte for byte.
Both forms end in a bare call of main (no `if __name__` guard: c.py runs
main whenever it is executed), so a form is loaded with that last statement
left out.  In c.py the names are found, not assumed: main = the function the
last top-level statement calls, the Receiver = the class whose methods
include read_scan's spelling, the stand-in objects' attribute names through
make_c.json's M3 map.
  m3_map     (since 2026-11-08) that map is used only when make_c.json's
             m3.of_sha256, the c.py make_c recorded it of, equals the sha256
             of stage3/c.py; both shas go into results.json, and a
             mismatch (or a record without a map) stops the run with exit 1
             before any close.  Without build/stage3/make_c.json at all
             (a fresh checkout, a cold round before make_c) the run stops
             at its start with exit 1 and "no make_c.json: the m3 map check
             needs a make_c run" (since 2026-11-09; a FileNotFoundError
             before): c.py's closes cannot run without the map, so a pass
             of the rest would not be ALL OK; --readable needs no record.
  env/bin/python bootstrap/stage3/unit_c.py
Writes build/stage3/unit/results.json.
  ... unit_c.py --readable PATH [--out DIR]
runs the same checks on the readable form at PATH alone (the prefix, its
unbound check of d, the synthetic and stage-4 closes; no c.py, no make_c.json),
for a readable source not yet generated into c.py; writes DIR/results.json
(default build/stage3/unit/readable/).
"""
import ast
import contextlib
import hashlib
import io
import json
import os
import random
import shutil
import sys
import time
import types
import zlib
from pathlib import Path

# bootstrap/: the first folder above this file that holds stage3/c_readable.py
# (this file's own parent's parent in the tree; a working copy elsewhere
# under bootstrap/ finds the same folder)
BOOT = next(p for p in Path(__file__).resolve().parents
            if p.name == "bootstrap" and (p / "stage3" / "c_readable.py").exists())
HERE = BOOT / "stage3"
OUT = BOOT / "build" / "stage3" / "unit"
S4 = BOOT / "build" / "stage4"
MAKE_C_JSON = BOOT / "build" / "stage3" / "make_c.json"   # make_c.py's record, its M3 map (m3_map)
NO_RECORD = "no make_c.json: the m3 map check needs a make_c run"
sys.path.insert(0, str(BOOT / "typed"))
sys.path.insert(0, str(BOOT))
import cli  # noqa: E402  (bootstrap/cli.py, 2026-11-08: unknown flags refused, --help writes nothing)
import paths as P  # noqa: E402  (bootstrap/paths.py, 2026-11-08: CHAIN, fresh)
CHAIN = Path(P.CHAIN)                       # the chain build, build/sheets/stage1/
import cm2_enc  # noqa: E402

CASES = ("upper", "lower")
SYN_ORDERS = (0, 2, 3, 7)
SYN_D_PY = (b"import os\nimport sys\n# a stand-in d.py: any text that ends in a byte other than zero\n"
            + b"".join(b"print(%d, 'line %d of the stand-in')\n" % (i, i) for i in range(40)))
SYN_D_ATA = bytes(range(256)) + b"\x00\x00the rest of the payload is d.ata\x00"


def prefix(case):
    b = P.fresh(CHAIN / case)              # build.json, its files checked against it (2026-11-08)
    bpy = (CHAIN / case / "b.py").read_bytes()
    return bpy[:b["s2"]], bpy, b


def main_call(tree):
    """The name of the function the module's last statement calls bare."""
    last = tree.body[-1]
    assert (isinstance(last, ast.Expr) and isinstance(last.value, ast.Call)
            and isinstance(last.value.func, ast.Name) and not last.value.args
            and not last.value.keywords), "the form does not end in a bare call of main"
    return last.value.func.id


def load(path, case):
    """The form as b.py writes it, run as a module: the slice, then the text,
    without its last statement, the bare call of main."""
    pre, _, _ = prefix(case)
    m = types.ModuleType("form_%s_%s" % (Path(path).stem, case))
    m.__file__ = str(path)
    tree = ast.parse(pre + Path(path).read_bytes())
    main_call(tree)
    tree.body.pop()
    exec(compile(tree, str(path), "exec"), m.__dict__)
    return m


def own_crc32():
    """c.py's own CRC-32, c_readable.py's crc32(), as a function (the source of
    record parsed, that one def compiled alone)."""
    src = (HERE / "c_readable.py").read_text()
    tree = ast.parse(src)
    fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "crc32"]
    assert len(fn) == 1, "c_readable.py defines crc32 once"
    ns = {}
    exec(compile(ast.Module(body=fn, type_ignores=[]), "c_readable.crc32", "exec"), ns)
    return ns["crc32"]


def check_prefix(case):
    """The slice defines d (b.py has not carried a function b since 2026-11-05:
    c.py has its own crc32(), checked here against zlib while the slice is
    at hand; a function b in the slice would be a regression)."""
    pre, bpy, b = prefix(case)
    assert pre.endswith(b"\n") and not bpy[b["s2"]:b["s2"] + 1].isspace(), "the slice does not end at a line"
    top = ast.parse(bpy).body
    last_def = max(i for i, n in enumerate(top) if isinstance(n, ast.FunctionDef))
    lines = bpy.split(b"\n")
    at = sum(len(x) + 1 for x in lines[:top[last_def + 1].lineno - 1])
    assert at == b["s2"], ("S2 is not where the top-level code begins", at, b["s2"])
    ns = {}
    exec(compile(pre, "b.py[:S2]", "exec"), ns)
    dec = ns["d"]
    assert not callable(ns.get("b")), "the slice defines a function b again; c.py carries its own CRC-32 since 2026-11-05"
    crc = own_crc32()
    rng = random.Random(20261103)
    samples = [b"", b"123456789"] + [bytes(rng.randrange(256) for _ in range(rng.randrange(1, 400)))
                                     for _ in range(300)] + [rng.randbytes(264) for _ in range(20)]
    assert crc(b"123456789") == 0xCBF43926
    assert all(crc(s) == zlib.crc32(s) for s in samples), "c.py's crc32() is not zlib's CRC-32"
    texts = [b"x", b"hello, finder\n", SYN_D_PY, bytes(rng.randrange(1, 256) for _ in range(700))]
    n = 0
    for t in texts:
        for primer in (b"", bpy[:500]):
            for o in (None, SYN_ORDERS, (0, 1, 2, 3, 5, 8, 13, 16)):
                x = cm2_enc.encode_int(t, primer, o or tuple(b["orders"]))
                got = dec(x, primer) if o is None else dec(x, primer, o)
                assert got == t, ("d() does not give the text back", len(t), o)
                n += 1
    assert dec(0, bpy[:100]) == b"", "an empty text"
    t = b"ends in zeros\n\x00\x00"
    assert dec(cm2_enc.encode_int(t, b"", SYN_ORDERS), b"", SYN_ORDERS) == t.rstrip(b"\x00")
    return dict(case=case, s2=b["s2"], prefix_bytes=len(pre), crc_samples=len(samples), decodes=n,
                ok=True)


BINDERS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def bound_and_free(src, names=("d",)):
    """(where the names are bound, how often each is loaded)."""
    bound, loads = [], {n: 0 for n in names}
    for x in ast.walk(ast.parse(src)):
        if isinstance(x, ast.Name):
            if isinstance(x.ctx, ast.Load):
                if x.id in names:
                    loads[x.id] += 1
            elif x.id in names:
                bound.append((x.id, x.lineno, type(x.ctx).__name__))
        elif isinstance(x, ast.arg) and x.arg in names:
            bound.append((x.arg, x.lineno, "arg"))
        elif isinstance(x, BINDERS) and x.name in names:
            bound.append((x.name, x.lineno, "def"))
        elif isinstance(x, ast.ExceptHandler) and x.name in names:
            bound.append((x.name, x.lineno, "except"))
        elif isinstance(x, (ast.Import, ast.ImportFrom)):
            bound += [(a.asname or a.name, x.lineno, "import") for a in x.names if (a.asname or a.name) in names]
        elif isinstance(x, (ast.Global, ast.Nonlocal)):
            bound += [(n, x.lineno, "global") for n in x.names if n in names]
    return bound, loads


def check_unbound(path):
    bound, loads = bound_and_free(Path(path).read_text())
    assert not bound, (str(path), bound[:10])
    assert all(loads.values()), (str(path), loads)
    return dict(form=rel(path), loads=loads, ok=True)


def rel(path):
    p = Path(path).resolve()
    return str(p.relative_to(BOOT)) if p.is_relative_to(BOOT) else str(p)


def names_of(path, amap):
    t = ast.parse(Path(path).read_text())
    main = main_call(t)
    rs = amap.get("read_scan", "read_scan")
    rx = [n.name for n in t.body if isinstance(n, ast.ClassDef)
          and any(isinstance(s, ast.FunctionDef) and s.name == rs for s in n.body)]
    assert len(rx) == 1, rx
    return rx[0], main


def drive(mod, rx, mainname, payload, work, A):
    """main() with a stand-in Receiver: the first scan closes the volume with
    PAYLOAD; a second scan line follows, which main() must never read."""
    g = lambda n: A.get(n, n)  # noqa: E731
    v = type("V", (), {})()
    setattr(v, g("payload"), payload)
    calls = []

    def init(self):
        setattr(self, g("vol"), None)
        setattr(self, g("loose"), [])

    def read_scan(self, name):
        calls.append(name)
        setattr(self, g("vol"), v)
        return "fake scan read"
    fake = type("FakeRx", (), {"__init__": init, g("read_scan"): read_scan})
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    old_rx, old_in, cwd = getattr(mod, rx), sys.stdin, os.getcwd()
    setattr(mod, rx, fake)
    sys.stdin = io.StringIO("fake\nsecond\n\n")
    out = io.StringIO()
    try:
        os.chdir(work)
        t = time.time()
        with contextlib.redirect_stdout(out):
            getattr(mod, mainname)()
        dt = time.time() - t
    finally:
        os.chdir(cwd)
        setattr(mod, rx, old_rx)
        sys.stdin = old_in
    return out.getvalue(), dt, calls


def synthetic_payload():
    block = cm2_enc.encode(SYN_D_PY, b"", SYN_ORDERS)
    return bytes([len(SYN_ORDERS)]) + bytes(SYN_ORDERS) + len(block).to_bytes(2, "big") + block + SYN_D_ATA


def close_case(mod, rx, mn, amap, payload, want_py, want_ata, work):
    text, dt, calls = drive(mod, rx, mn, payload, work, amap)
    lines = text.splitlines()
    got = {n: (work / n).read_bytes() if (work / n).exists() else None for n in ("d.py", "d.ata")}
    files = sorted(q.name for q in work.iterdir())
    sha = hashlib.sha256(payload).hexdigest()
    row = dict(d_py_ok=got["d.py"] == want_py, d_ata_ok=got["d.ata"] == want_ata, files=files,
               close_line=any(("%d bytes" % len(payload)) in ln and sha in ln for ln in lines),
               instruction=any("python3 d.py" in ln for ln in lines), scans_read=calls,
               seconds=round(dt, 1), messages=lines[:6])
    row["ok"] = (row["d_py_ok"] and row["d_ata_ok"] and files == ["d.ata", "d.py"] and row["close_line"]
                 and row["instruction"] and calls == ["fake"])
    shutil.rmtree(work)
    return row


def m3_map(mj: Path | None = None) -> dict | None:
    """make_c.json's M3 map, used only when it was made for the tree's c.py (2026-11-08):
    m3.of_sha256, the c.py make_c recorded the map of, equals the sha256 of stage3/c.py.
    None when MJ (default MAKE_C_JSON) does not exist (2026-11-09); a record without
    m3 gives ok False, as one without a map does."""
    mj = MAKE_C_JSON if mj is None else mj
    if not mj.is_file():
        return None
    m3 = json.loads(mj.read_text()).get("m3") or {}
    have = hashlib.sha256((HERE / "c.py").read_bytes()).hexdigest()
    want = m3.get("of_sha256")
    return dict(make_c_json=rel(mj), map=m3.get("map"), map_of_sha256=want, c_py_sha256=have,
                ok=want == have and isinstance(m3.get("map"), dict))


def flags():
    p = cli.parser(__doc__)
    p.add_argument("--readable", metavar="PATH", help="the checks on the readable form at PATH alone")
    p.add_argument("--out", metavar="DIR", help="with --readable: where results.json goes, default "
                                                "build/stage3/unit/readable/")
    return p


def main():
    global OUT
    a = cli.parse(flags())
    readable = a.readable
    if not readable and not MAKE_C_JSON.is_file():   # 2026-11-09: a FileNotFoundError at the m3_map row before
        print(f"unit_c: {NO_RECORD} ({rel(MAKE_C_JSON)} is missing; stage3/make_c.py writes it; "
              "unit_c.py --readable PATH checks a readable source without it)", file=sys.stderr)
        sys.exit(1)
    if readable:
        OUT = Path(a.out) if a.out is not None else OUT / "readable"
    OUT.mkdir(parents=True, exist_ok=True)
    results = []

    def rec(row):
        results.append(row)
        print(json.dumps(row), flush=True)

    for case in CASES:
        rec(dict(test="prefix", **check_prefix(case)))
    if readable:
        forms = [(Path(readable).resolve(), {})]
    else:
        row = m3_map()
        rec(dict(test="m3_map", **{k: v for k, v in row.items() if k != "map"}))
        if not row["ok"]:                   # a map of another c.py names the wrong attributes
            print("FAILURES")
            (OUT / "results.json").write_text(json.dumps(results, indent=1) + "\n")
            sys.exit(1)
        forms = [(HERE / "c_readable.py", {}), (HERE / "c.py", row["map"])]
    for path, _ in forms:
        rec(dict(test="unbound", **check_unbound(path)))
    syn = synthetic_payload()
    s4 = (S4 / "payload.bin").read_bytes(), (S4 / "d.py").read_bytes(), (S4 / "d.ata").read_bytes()
    for path, amap in forms:
        rx, mn = names_of(path, amap)
        for case in CASES:
            mod = load(path, case)
            for name, (pay, want_py, want_ata) in (("synthetic", (syn, SYN_D_PY, SYN_D_ATA)), ("stage4", s4)):
                work = OUT / ("%s_%s_%s" % (path.stem, case, name))
                rec(dict(test=name, form=rel(path), case=case, receiver_class=rx, main=mn,
                         payload_bytes=len(pay),
                         **close_case(mod, rx, mn, amap, pay, want_py, want_ata, work)))
    ok = all(r["ok"] for r in results)
    print("ALL OK" if ok else "FAILURES")
    (OUT / "results.json").write_text(json.dumps(results, indent=1) + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
