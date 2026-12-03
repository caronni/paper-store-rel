"""judge_lib.py -- the shape pass's judge: the four readers' candidate edits
(read_tables.py, read_scan.py, read_volume.py, cross.py) loaded as functions on
the SNAPSHOT c.py, without running the readers (their module code is cut at its
run section, their logs not reopened).  Read-only on the tree; judge.py writes
build/stage3-revamp/shape/judge*.  One process."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cross_lib as X  # noqa: E402
import cross as CR  # noqa: E402
import cross_more as CM  # noqa: E402
import cross_order as CO  # noqa: E402

C0 = X.C


def load_prefix(fname, marker, subs=()):
    src = (HERE / fname).read_text()
    src = "import os\n" + src[:src.index(marker)]
    for a, b in subs:
        assert a in src, a
        src = src.replace(a, b)
    ns = {"__name__": "judge_" + fname[:-3], "__file__": str(HERE / fname)}
    exec(compile(src, str(HERE / fname), "exec"), ns)
    return ns


RS = load_prefix("read_scan.py", "rec = dict(snapshot_c_py_sha256",
                 [('LOG = open(OUT / "read_scan.log", "w")', 'LOG = open(os.devnull, "w")')])
RT = load_prefix("read_tables.py", "# ---- run ----")
RV = load_prefix("read_volume.py", "PREFIX_NAMES = None",
                 [('LOG = open(OUT / "read_volume.log", "w")', 'LOG = open(os.devnull, "w")')])
OUT = X.OUT / "judge"
OUT.mkdir(exist_ok=True)


def rs(*names):
    def f(t):
        for n in names:
            t = RS["F"][n][0](t)
        return t
    return f


def rt(*names):
    def f(t):
        for n in names:
            t = RT["V"][n](t)
        return t
    return f


def rv(name):
    return lambda t: RV["apply"](t, RV["R"][name])


def rep(t, old, new, n=1):
    k = t.count(old)
    assert k == n, (old[:70], k, n)
    return t.replace(old, new)
