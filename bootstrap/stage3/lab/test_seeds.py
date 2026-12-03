"""test_seeds.py -- lab/seeds.py's transfer of a past c.py onto the M1 form, fast (2026-11-06).

0. The tree's seed: stage3/seeds/<the first 16 hex of c.py's sha256>.py
   exists and is stage3/c.py byte for byte (make_c.remember writes it when
   it writes c.py).  Since 2026-11-09 derived from c.py, not pinned.
1. That seed transferred onto the form its make_c run's kept start ended
   its last-but-one pass with (the form the last pass started from, the
   last form before c.py's own names: build/stage3/forms/<kept
   start>.p<passes - 1>.m4.py, or <kept start>.start.py after one pass),
   found through build/stage3/make_c.json's record (kept_start and that
   start's passes), gives stage3/c.py back byte for byte; skipped when the
   record or the form is absent, or the record's output is another c.py.
   Since 2026-11-09 derived from the record: it was pinned to the seed
   721b184e2a8ec223 onto seed-fe019f32f7951661.p2.m4.py (the all-out run of
   2026-11-08; re-pinned that day from 6a3920200066bc1b onto r0547.m1.py),
   which every new c.py broke.
2. The seed 7173700249b61b66 (made under the stage-2 b.py, other alias inlines)
   transfers at least 90 % of the bindings, and the transfer's proof
   (make_c.rename_equivalent) passes.
3. The same seed onto M0 with M1 forced to its own inline set (make_c.m1_forced):
   at least 98 % of the bindings, the proofs, within 0.5 % of its own bits.
1 to 3 skip when the forms they read are absent (written by a make_c.py run).

Run: env/bin/python -m pytest -n 0 bootstrap/stage3/lab/test_seeds.py"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent
STAGE3 = LAB.parent
sys.path.insert(0, str(LAB))
import seeds as SD  # noqa: E402

BUILD3 = STAGE3.parent / "build" / "stage3"
SEEDS = STAGE3 / "seeds"
MAKE_C_JSON = BUILD3 / "make_c.json"   # make_c.py's record (paths.STAGE3)


def forms_dir() -> Path:
    """The forms folder of make_c.py's last run: make_c.json's "forms" (forms/<RUN>/, since 2026-11-09;
    repository-relative or absolute) when the record exists, else the flat build/stage3/forms/ as before."""
    try:
        f = json.loads(MAKE_C_JSON.read_text()).get("forms")
    except (OSError, ValueError):
        f = None
    if f:
        p = Path(f)
        return p if p.is_absolute() else STAGE3.parent.parent / p
    return BUILD3 / "forms"


FORMS = forms_dir()
M1 = FORMS / "r0547.m1.py"


def tree_seed() -> str:
    """The seed name of stage3/c.py: the first 16 hex of its sha256 (make_c.remember's name)."""
    return SD.sha((STAGE3 / "c.py").read_bytes())[:16]


def tree_form_or_skip() -> Path:
    """The form c.py's last pass started from, by make_c.json's record (its kept start and that start's
    passes); the test skips when the record or the form is absent, or the record is of another c.py."""
    if not MAKE_C_JSON.exists():
        pytest.skip(f"{MAKE_C_JSON} absent: it is written by a make_c.py run (the record of c.py's descent)")
    rec = json.loads(MAKE_C_JSON.read_text())
    c_sha = SD.sha((STAGE3 / "c.py").read_bytes())
    if rec.get("output", {}).get("sha256") != c_sha:
        pytest.skip(f"{MAKE_C_JSON} is the record of another c.py (output {rec.get('output', {}).get('sha256')}, "
                    f"stage3/c.py {c_sha}): a make_c.py run that ends with this c.py writes it")
    kept = rec["kept_start"]
    passes = len(next(r for r in rec["starts"] if r["start"] == kept)["passes"])
    form = M1.parent / (f"{kept}.p{passes - 1}.m4.py" if passes > 1 else f"{kept}.start.py")
    if not form.exists():
        pytest.skip(f"{form} absent: it is written by a make_c.py run (the kept start's descent)")
    return form


def m1_or_skip() -> str:
    if not M1.exists():
        pytest.skip(f"{M1} absent: it is written by a make_c.py run (its M1 form)")
    return M1.read_text()


def test_tree_seed_is_c_py() -> None:
    p = SEEDS / f"{tree_seed()}.py"
    assert p.exists(), f"{p} absent: stage3/c.py has no seed of its name (make_c.remember writes one)"
    assert p.read_bytes() == (STAGE3 / "c.py").read_bytes(), f"{p} is not stage3/c.py"


def test_tree_seed_reproduces_c_py() -> None:
    cur = tree_form_or_skip().read_text()
    mc = SD.make_c()
    seed = (SEEDS / f"{tree_seed()}.py").read_text()
    out, rep = SD.transfer(cur, seed, mc.POOL, mc.INHERITED)
    assert out == (STAGE3 / "c.py").read_text()
    assert rep["bindings"]["skipped"] == 0 and rep["bindings"]["kept"] == 0, rep["bindings"]


def test_stage2_seed_transfers_ninety_percent() -> None:
    cur = m1_or_skip()
    mc = SD.make_c()
    out, rep = SD.transfer(cur, (SEEDS / "7173700249b61b66.py").read_text(), mc.POOL, mc.INHERITED)
    b = rep["bindings"]
    assert b["transferred_or_same_fraction"] >= 0.9, b
    mc.rename_equivalent(cur, out, with_map=True)   # the proof, again from outside
    assert not mc.inherited_bindings(out)[0]


MING = FORMS / "r0547.minified-g.py"


def test_stage2_seed_on_its_forced_form() -> None:
    """71737002 onto M0 with M1 forced to its own inlines: at least 98 % of
    the bindings, the proofs (m1_equivalent, rename_equivalent), and within
    0.5 % of the seed's own bits under the current primer."""
    if not MING.exists():
        pytest.skip(f"{MING} absent: it is written by a make_c.py run")
    primer = BUILD3 / "stage1_chain" / "upper" / "b.py"
    if not primer.exists():
        pytest.skip(f"{primer} absent: the chain's primer, built by a make_c.py run")
    mc = SD.make_c()
    m0, _ = mc.m0_free(MING.read_text())
    seed = (SEEDS / "7173700249b61b66.py").read_text()
    f1, steps = mc.m1_forced(m0, seed)
    assert mc.m1_equivalent(m0, f1, steps)
    pb = primer.read_bytes()
    out, rep = SD.transfer(f1, seed, mc.POOL, mc.INHERITED, primer=pb, orders=mc.ORDERS, maxbytes=mc.MAXB)
    b = rep["bindings"]
    own = SD.ev.Handle(mc.MAXB, mc.ORDERS).bits(seed, pb)
    print(f"forced inlines {len(steps)}; bindings {b['transferred']} transferred, {b['same']} equal, "
          f"{b['kept']} kept, {b['skipped']} skipped, {b['displaced']} displaced "
          f"({b['transferred_or_same_fraction']:.2%}); bits {rep['out']['bits']:.1f} vs the seed's {own:.1f} "
          f"({rep['out']['bits'] / own - 1:+.3%})")
    assert b["transferred_or_same_fraction"] >= 0.98, b
    mc.rename_equivalent(f1, out, with_map=True)
    assert rep["out"]["bits"] <= own * 1.005, (rep["out"]["bits"], own)
