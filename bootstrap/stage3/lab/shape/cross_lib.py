"""cross_lib.py -- shared harness of the cross-cutting shape reader (cross.py):
the snapshot, the ideal-bit scorer under the whole b.py, scope-correct renames
(lab/search2.occ_spans), and a behavioural fingerprint of a c.py text run with
b.py[:S2] in front (tables, crypto, LDPC, metadata, volume, and the Scan
methods on a synthetic lattice image).  Read-only on the tree; writes only
under build/stage3-revamp/shape/."""
import hashlib
import importlib.util
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = HERE.parents[2]
OUT = BOOT / "build" / "stage3-revamp" / "shape"
SNAP = OUT / "snapshot"
TMP = OUT / "tmp"
sys.path.insert(0, str(BOOT / "stage3" / "lab"))
sys.path.insert(0, str(BOOT / "r3"))
sys.path.insert(0, str(BOOT / "typed"))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sha(b):
    return hashlib.sha256(b).hexdigest()


man = json.loads((SNAP / "manifest.json").read_text())
for f, r in man["files"].items():
    assert sha((SNAP / f).read_bytes()) == r["sha256"], f
MC = load("make_c_snapshot", SNAP / "make_c.py")
import search2 as S  # noqa: E402
import mono_inline as MI  # noqa: E402
import cm2_enc  # noqa: E402

C = (SNAP / "c.py").read_text()
BPY = (SNAP / "b.py").read_bytes()
BJ = json.loads((SNAP / "build.json").read_text())
S2 = BJ["s2"]
ORDERS = (0, 1, 2, 3, 4, 6)
PRE = BPY[:S2].decode()
SC = MC.Scorer(BPY)


def ib(text):
    return SC(text) / 8


def exact(text):
    return len(cm2_enc.encode(text.encode() if isinstance(text, str) else text, BPY, ORDERS))


def rep(src, old, new, n=1):
    k = src.count(old)
    assert k == n, (old[:60], k, n)
    return src.replace(old, new)


def spans(src):
    return S.occ_spans(src)


def subst_binding(src, key, new):
    """replace every occurrence of binding key by new."""
    sp = spans(src)[key]
    return S.subst(src.encode(), sp, new.encode()).decode()


# ---- the synthetic lattice image -------------------------------------------------
def synth(path, comment=True, n=520, pitch=3.0, deg=2.0, seed=7):
    import math
    rnd = random.Random(seed)
    cells = {}
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    px = bytearray()
    for y in range(n):
        for x in range(n):
            u = (c * (y - n / 2) + s * (x - n / 2)) / pitch
            v = (-s * (y - n / 2) + c * (x - n / 2)) / pitch
            k = (math.floor(u), math.floor(v))
            if k not in cells:
                cells[k] = rnd.random() < 0.5
            px.append(max(0, min(255, (40 if cells[k] else 215) + rnd.randint(-12, 12))))
    head = b"P5\n" + (b"# synthetic\n" if comment else b"") + b"%d %d\n255\n" % (n, n)
    path.write_bytes(head + bytes(px))


TMP.mkdir(parents=True, exist_ok=True)
SYN = TMP / "syn3.pgm"
SYN_NC = TMP / "syn3_nocomment.pgm"
if not SYN.exists():
    synth(SYN, True)
if not SYN_NC.exists():
    synth(SYN_NC, False)


def run(text, name="cross"):
    ns = {"__name__": name}
    exec(compile(PRE + text, "c.py", "exec"), ns)
    return ns


def fingerprint(text, pgm=SYN, scan=True):
    """name -> hash of results; a missing name or an exception is recorded as such."""
    t0 = time.time()
    try:
        ns = run(text)
    except Exception as e:  # noqa: BLE001
        return {"exec": "ERROR %r" % e}, time.time() - t0
    fp = {}

    def item(k, f):
        try:
            v = f()
            fp[k] = hashlib.sha256(repr(v).encode()).hexdigest()[:16]
        except NameError as e:
            fp[k] = "missing %s" % e
        except Exception as e:  # noqa: BLE001
            fp[k] = "raise %s %s" % (type(e).__name__, e)

    g = ns.get
    item("sha", lambda: g("s")(b"abc" * 70))
    item("AT", lambda: g("AT")(1, 64, 128))
    item("ks", lambda: g("g")(g("h"), 6, 0, 0, 5, 1))
    item("tables", lambda: (g("K"), g("J"), g("X"), g("Y"), g("Z"), g("AN"), g("AO"), g("h"), g("AS")))
    item("AV", lambda: [g("AV")(c) for c in (0, 77, 1234, 99999)])
    item("sites", lambda: (g("i"), g("AX"), g("t"), g("AZ")))
    item("word", lambda: [g("u")(c) for c in (0, 1, 12345, 200000)])
    item("checks", lambda: g("v"))
    item("rot", lambda: [g("A9")[k] for k in range(4)])
    item("lfsr", lambda: [g("AD")(c) for c in (0, 5, 500, 3000)])
    item("metabit", lambda: [g("Ag")(0x2468A, c) for c in range(70)])
    item("k_of", lambda: [g("AE")(M) for M in (0, 1 << 17, 0x2468A)])
    M0 = (1 << 17) | (1 << 15) | (1 << 19 - 19)*0

    def meta():
        lf = [1]
        while len(lf) < 80:
            B = lf[-1]
            lf.append(B << 1 & 16777215 ^ (27 if B & 8388608 else 0))
        md = {c: bin(M0 & lf[c]).count("1") & 1 for c in range(3, 70)}
        r1 = g("Ah")(md)
        md2 = dict(md)
        md2[69] ^= 1
        try:
            r2 = g("Ah")(md2)
        except ValueError as e:
            r2 = str(e)
        r3 = g("Ah")({c: md[c] for c in range(3, 20)})
        return r1, r2, r3
    item("meta", meta)

    def ldpc():
        rnd = random.Random(3)
        L = [rnd.gauss(2.0, 1.4) for _ in range(4096)]
        return g("Ac")(L)
    item("ldpc", ldpc)

    def cert():
        e = 2240 - 32 - 100
        Uv = random.Random(5).getrandbits(e)
        crc = g("b")((Uv << 4).to_bytes(264, "big"))
        bits = format(Uv, "0%db" % e) + format(crc, "032b")
        L = [(-1.0 if ch == "1" else 1.0) for ch in bits] + [1.0] * (4096 - len(bits))
        L2 = L[:]
        L2[3] = -L2[3]
        return g("Ad")(L), g("Ad")(L2)
    item("certify", cert)

    def vol():
        V = g("Ai")(1 << 17)
        out = []
        V.V("x")
        for c, s in ((3, 12345), (3, 12345), (0, 777), (1, 778)):
            try:
                out.append(V.add(c, s))
            except Exception as e:  # noqa: BLE001
                out.append("%s %s" % (type(e).__name__, e))
        out.append(sorted((k, v) for k, v in V.__dict__.items() if k != "N"))
        return out
    item("volume", vol)
    item("cos", lambda: [g("Af")(x) for x in (-10, -3.5, 0, 0.5, 7.25)])
    item("fit", lambda: g("AB")([(0, 0, 1.0, 2.0), (3, 1, 13.1, 6.2), (1, 4, 5.3, 18.4), (5, 5, 21.0, 22.2)],
                                (0, 0, 1, 0, 0, 1)))
    if scan:
        def sc():
            Sc = g("Ae")(str(pgm))
            res = []
            Sc.r(3.1)
            res.append(Sc.l(100.3, 120.7))
            lat = (260.0, 260.0, 3.0 * 0.99939, 3.0 * 0.0349, -3.0 * 0.0349, 3.0 * 0.99939)
            res.append(Sc.at(lat, 1.5, 2.5) if hasattr(Sc, "at") else "noat")
            res.append(Sc.n(lat, 0, 0, 8, 1))
            res.append(Sc.n(lat, 3, -2, 8, 2))
            Sc.y = 3.0
            res.append(Sc.U(260.0, 260.0, 3.0))
            res.append((Sc.R, Sc.F))
            Sc.P, Sc.X, Sc.J = 0, (2, 3), (-32.0, -31.0)
            w = g("u")(777)
            res.append(Sc.i(lat, (2, 3), (0.25, -0.5)))
            res.append(Sc.g(lat, (2, 3), (0.25, -0.5)))
            res.append(Sc.j(lat, (2, 3), (0.25, -0.5), w))
            res.append(Sc.x(lat, (2, 3), (0.0, 0.0), w))
            res.append(Sc.u(lat, (2, 3), (0.0, 0.0), w))
            res.append(Sc.e(lat, -96, -96))
            return res
        item("scan", sc)
    return fp, time.time() - t0


def diff(fa, fb):
    return {k: (fa.get(k), fb.get(k)) for k in set(fa) | set(fb) if fa.get(k) != fb.get(k)}


def bench(text, reps=3, pgm=None):
    """seconds of a fixed sampling workload on the synthetic image (best of reps):
    tile_llrs x8, place x2, phase x20, track x1."""
    ns = run(text)
    g = ns.get
    best = None
    for _ in range(reps):
        Sc = g("Ae")(str(pgm or SYN))
        Sc.r(3.1)
        lat = (260.0, 260.0, 3.0 * 0.99939, 3.0 * 0.0349, -3.0 * 0.0349, 3.0 * 0.99939)
        Sc.P, Sc.X, Sc.J = 0, (2, 3), (-32.0, -31.0)
        w = g("u")(777)
        t0 = time.perf_counter()
        for _ in range(8):
            Sc.u(lat, (2, 3), (0.0, 0.0), w)
        for _ in range(2):
            Sc.x(lat, (2, 3), (0.0, 0.0), w)
        for k in range(20):
            Sc.n(lat, k, -k, 8, 1)
        Sc.y = 3.0
        Sc.U(260.0, 260.0, 3.0)
        dt = time.perf_counter() - t0
        best = dt if best is None else min(best, dt)
    return best
