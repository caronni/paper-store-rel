"""sizes_c.py -- exact R2 sizes of c.py and of every intermediate form, by the
chain's own coder (bootstrap/typed/cm2_enc.py encode(data, primer, orders),
the function stage1/make_typed.py's r2_payload and stage1/e2e.py's pages()
call), R2 pages = ceil(bytes / 5,304).

Rows: the r0547 text (stage3/c_readable.py, the source of record), its
minified-g (pre-pipeline) and each form of make_c.py's pipeline (M1, M1+M2,
c.py; the forms folder of make_c.py's last run, the one build/stage3/
make_c.json names in its forms key (forms/<RUN>/ since 2026-11-09, else
build/stage3/forms/ itself, as before), and stage3/c.py),
under
  PIPELINE the b.py make_c.py's primer() builds (build/stage3/stage1_chain/
           upper/b.py, at the tuple its build chose: the primer the pipeline
           is scored under), when present;
  CHAIN    the chain builds' b.py (build/sheets/stage1/<case>/b.py, the
           current chain build, at the tuple each build chose), when present.
Retired 2026-11-04 with their inputs: the r0550 rows (the record's
receiver_arch.py, its minified-g and the pipeline run on it), the stand-in
stage-1 build's b.py (build/stage3/stage1_standin/), the OLD primer of the
first chain (build/loader/r.py) and the lab's mono_final.py row under it; the
archive layer and those builds are gone.  A form whose file is missing is
skipped and named.
  PYTHONPATH=src:. env/bin/python bootstrap/stage3/sizes_c.py [--workers N]
Writes build/stage3/sizes.json.
"""
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = HERE.parent
BUILD = BOOT / "build" / "stage3"


def forms_dir() -> Path:
    """The forms of make_c.py's last run: make_c.json's forms (forms/<RUN>/, since
    2026-11-09), else build/stage3/forms/ (a record from before)."""
    try:
        f = json.loads((BUILD / "make_c.json").read_text()).get("forms")
    except (OSError, ValueError):
        f = None
    if f:
        p = Path(f)
        return p if p.is_absolute() else BOOT.parent / p
    return BUILD / "forms"


FORMS = forms_dir()
sys.path.insert(0, str(BOOT / "typed"))
sys.path.insert(0, str(BOOT))
import cli  # noqa: E402  (bootstrap/cli.py: --help and unknown flags before any work)
import cm2_enc  # noqa: E402

PAGE = 5304


def enc(job):
    name, text_path, primer_name, primer_path, orders = job
    data, primer = Path(text_path).read_bytes(), Path(primer_path).read_bytes()
    t = time.time()
    n = len(cm2_enc.encode(data, primer, tuple(orders)))
    return dict(form=name, text=str(Path(text_path).relative_to(BOOT)), primer=primer_name,
                primer_path=str(Path(primer_path).relative_to(BOOT)), primer_bytes=len(primer),
                orders=list(orders), bytes=len(data), cm2=n, r2_pages=math.ceil(n / PAGE),
                headroom=math.ceil(n / PAGE) * PAGE - n, spare_on_2=2 * PAGE - n, encode_s=round(time.time() - t, 1))


def flags():
    p = cli.parser(__doc__)
    p.add_argument('--workers', default='6', metavar='N', help='default %(default)s')
    return p


def main():
    a = cli.parse(flags())
    texts = {"r0547 minified-g": FORMS / "r0547.minified-g.py", "r0547 M1": FORMS / "r0547.m1.py",
             "r0547 M1+M2": FORMS / "r0547.m2.py", "r0547 c.py": HERE / "c.py"}
    for n in [n for n, p in texts.items() if not p.exists()]:
        print(f"skipped {n}: {texts.pop(n).relative_to(BOOT)} missing", flush=True)
    primers = {}
    for name, b in [("PIPELINE stage1_chain upper b.py", BUILD / "stage1_chain" / "upper" / "build.json")] + [
            (f"CHAIN {case} b.py", BOOT / "build" / "sheets" / "stage1" / case / "build.json")
            for case in ("lower", "upper")]:
        if b.exists():
            primers[name] = (b.parent / "b.py", tuple(json.loads(b.read_text())["orders"]))
    if not texts or not primers:
        sys.exit(f"nothing to measure: forms {sorted(texts)}, primers {sorted(primers)}")
    jobs = [(n, str(p), pn, str(pp), o) for n, p in texts.items() for pn, (pp, o) in primers.items()]
    w = int(a.workers)
    with ProcessPoolExecutor(w) as ex:
        rows = list(ex.map(enc, jobs))
    for r in rows:
        print(f"{r['form']:20s} {r['bytes']:6d} B  {r['primer']:32s} {str(tuple(r['orders'])):20s} "
              f"cm2 {r['cm2']:6d}  pages {r['r2_pages']}  spare on 2 {r['spare_on_2']:5d}", flush=True)
    (BUILD / "sizes.json").write_text(json.dumps(dict(page_bytes=PAGE, rows=rows), indent=1) + "\n")


if __name__ == "__main__":
    main()
