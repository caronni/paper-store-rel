"""test_search_objective.py -- the searches' objective (card 17 of
bootstrap/PIPELINE-REVIEW-2026-11-08.md, 2026-11-09; the owner's ruling of
2026-11-08 evening: "what matters is the total amount of typed characters.
that needs to be minimized. if there is a tie, making a.py smaller has
preference"; upper is the print's case, lower priced beside it as a report).

1. stage1/joint.decide on fake priced candidates: the print's typed total
   first, a tie to the smaller a.py, an equal key taken only with strictly
   lower exact bits (stage1/objective.search_better, SEARCH_RULE, since
   2026-11-09), the lower case never read, no fixed point never taken.
2. rw/run_search.search on fake candidates (a fake Searcher, fake rewrites,
   a fake mirror and a fake Pricer; the real loop, step log and records):
   a rewrite phase that lowers the bits but raises the upper typed total is
   refused and taken back (text, bits, step log); one that ties the typed
   total with a smaller a.py is kept although the lower case gets worse; a
   rename phase that raises the bits but lowers the typed total is kept;
   a rewrite phase at an equal key with lower exact bits is kept, one at an
   equal key without lower exact bits taken back; the records carry both
   cases.
3. The pricing as built on the current tree equals the chain build's
   build.json for both cases (2,692 upper and 2,693 lower on 2026-11-09;
   skipped on a checkout without the chain build).

Run: PYTHONPATH=src:. env/bin/python -m pytest bootstrap/r2reader/changeset/rw/test_search_objective.py -q
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import types
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
BOOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BOOT / 'stage1'))
import joint as J  # noqa: E402

CHAIN = Path(J.P.CHAIN)
HAVE_CHAIN = all((CHAIN / c / 'build.json').is_file() for c in J.LAND_CASES)


def pr(upper: tuple[int, int] | None, lower: tuple[int, int] | None = (2693, 743), bits: int = 9125) -> dict:
    """A fake priced candidate: {case: typed_total, apy_chars, exact_bits}."""
    one = lambda t: None if t is None else dict(typed_total=t[0], apy_chars=t[1], glyphs=0, data_lines=0,  # noqa: E731
                                                 exact_bits=bits)
    return {'upper': one(upper), 'lower': one(lower)}


def test_decide_on_fake_candidates() -> None:
    cur = pr((2692, 743))
    assert J.decide(pr((2691, 760)), cur)                 # the typed total first, a larger a.py no matter
    assert J.decide(pr((2692, 742)), cur)                 # a tie: the smaller a.py
    assert not J.decide(pr((2692, 744)), cur)             # a tie with a larger a.py: never
    assert not J.decide(pr((2693, 700)), cur)             # a higher typed total: never
    assert not J.decide(pr((2692, 743)), cur)             # equal key, equal exact bits: refused
    assert J.decide(pr((2692, 743), bits=9120), cur)      # equal key, lower exact bits: the proxy, taken
    assert not J.decide(pr((2692, 743), bits=9130), cur)  # equal key, higher exact bits: refused
    assert not J.decide(pr((2693, 743), bits=1), cur)     # a worse key: never, whatever the bits
    assert J.decide(pr((2691, 743), bits=99999), cur)     # a better key: whatever the bits
    assert J.decide(pr((2691, 743), lower=(2800, 800)), cur)          # the lower case is a report
    assert not J.decide(pr((2693, 743), lower=(2600, 700)), cur)
    assert not J.decide(pr(None), cur)                    # no fixed point for the print


# ---- the reader search's loop on fakes ------------------------------------------
T0 = 'a = S2\nb = a + 1\n'
T_REN = 'c = S2\nb = c + 1\n'          # a pure rename of a
T1 = 'a = S2\nb = 1 + a\n'             # a rewrite of T0
T2 = 'c = S2\nb = 1 + c\n'             # the same rewrite of T_REN


@pytest.fixture
def RS(tmp_path, monkeypatch):
    """rw/run_search.py loaded fresh, its outputs in tmp_path (its flags read from argv at import)."""
    if not HAVE_CHAIN:
        pytest.skip(f'{CHAIN}: no chain build (chain_v2.py build makes it); run_search reads its S2 and orders')
    for k in ('PRIMER', 'OUT'):                            # common's globals, which the import sets: put back
        monkeypatch.setattr(J.C, k, getattr(J.C, k))
    monkeypatch.setattr(sys, 'argv', ['run_search.py', '--out', str(tmp_path), '--workers', '1', '--case', 'upper',
                                      '--phases', '4'])
    spec = importlib.util.spec_from_file_location('run_search_card17', HERE / 'run_search.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.C is J.C and mod.C.OUT == str(tmp_path)
    monkeypatch.setattr(mod, 'STEPS', str(tmp_path / 'steps.json'))
    yield mod
    mod.logf.close()


def fake(RS, monkeypatch, bits: dict[str, float], renames: dict[str, tuple[str, float]],
         rewrites: dict[str, list[str]], prices: dict[str, dict]) -> list[str]:
    """The search's collaborators replaced: the mirror bits of a text, the Searcher's result on a text,
    the rewrite candidates of a text, the as-built pricing of a text.  -> the texts priced, in order."""
    baked = {RS.BAKE(t): b for t, b in bits.items()}

    class Handle:
        def __init__(self, *a) -> None:
            pass

        def bits(self, b: bytes, primer: bytes) -> float:
            return baked[b]

    class Searcher:
        def __init__(self, *a, **k) -> None:
            pass

        def run(self, cur: str, *a, **k) -> tuple[str, float]:
            return renames.get(cur, (cur, bits[cur]))

    seen: list[str] = []

    class Pricer:
        def price(self, text: str) -> dict:
            seen.append(text)
            return prices[text]

        def orders(self) -> dict:
            return {}

    monkeypatch.setattr(RS, 'ev', types.SimpleNamespace(Handle=Handle))
    monkeypatch.setattr(RS, 'Searcher', Searcher)
    monkeypatch.setattr(RS.R, 'gen', lambda cur, kinds, imp: [(f'rw->{i}', t) for i, t in
                                                             enumerate(rewrites.get(cur, []))])
    monkeypatch.setattr(RS.R, 'top_moves', lambda cur: [])
    RS._fake_pricer = Pricer()
    return seen


def run(RS) -> tuple:
    return RS.search(T0, b'', lambda s: f'START {s}', (), lambda n: f'names {n}', pricer=RS._fake_pricer)


def test_fewer_bits_more_typed_is_refused(RS, monkeypatch, tmp_path) -> None:
    """The rewrite lowers the bits (100 -> 90) and raises the print's typed total: taken back, the search stops."""
    fake(RS, monkeypatch, bits={T0: 100.0, T1: 90.0}, renames={}, rewrites={T0: [T1]},
         prices={T0: pr((2692, 743)), T1: pr((2693, 743), lower=(2690, 743))})
    text, best, start, phases, names = run(RS)
    assert (text, best, start) == (T0, 100.0, 100.0)
    rw = [p for p in phases if p['kind'] == 'rewrite']
    assert len(rw) == 1 and rw[0]['accepted'] is False and rw[0]['bits'] == 90.0 and rw[0]['taken_back_to_bits'] == 100.0
    assert rw[0]['typed']['upper']['typed_total'] == 2693 and rw[0]['typed']['lower']['typed_total'] == 2690
    steps = json.load(open(tmp_path / 'steps.json'))
    assert steps['moves'] == [] and steps['final_sha256'] == RS.SL.sha(T0)
    sj = json.load(open(tmp_path / 'search.json'))
    assert sj['bits'] == 100.0 and sj['typed'] == sj['typed_start'] == pr((2692, 743)) and 'card 17' in sj['objective']
    assert RS.PRICE == RS.PRICE_START == pr((2692, 743))


def test_tie_to_the_smaller_apy_is_kept(RS, monkeypatch, tmp_path) -> None:
    """The rewrite ties the print's typed total with a smaller a.py, the lower case worse: kept."""
    fake(RS, monkeypatch, bits={T0: 100.0, T1: 99.0}, renames={}, rewrites={T0: [T1]},
         prices={T0: pr((2692, 743)), T1: pr((2692, 742), lower=(2700, 742))})
    text, best, _, phases, _ = run(RS)
    assert (text, best) == (T1, 99.0)
    assert [p['accepted'] for p in phases] == [False, True, False, False]  # no rename; phase 1 keeps nothing, stops
    steps = json.load(open(tmp_path / 'steps.json'))
    assert [m['kind'] for m in steps['moves']] == ['rewrite'] and RS.SL.replay(T0, steps) == T1
    sj = json.load(open(tmp_path / 'search.json'))
    assert sj['typed']['upper'] == pr((2692, 742))['upper'] and sj['typed']['lower']['typed_total'] == 2700


def test_more_bits_fewer_typed_is_kept(RS, monkeypatch, tmp_path) -> None:
    """The renames raise the bits (100 -> 101) and lower the print's typed total: kept, the names follow;
    the rewrite after them lowers the bits at an equal key with lower exact bits: kept (SEARCH_RULE, the
    bits the proxy toward the next glyph)."""
    seen = fake(RS, monkeypatch, bits={T0: 100.0, T_REN: 101.0, T2: 95.0}, renames={T0: (T_REN, 101.0)},
                rewrites={T_REN: [T2]},
                prices={T0: pr((2692, 743)), T_REN: pr((2691, 743)), T2: pr((2691, 743), bits=9120)})
    text, best, _, phases, names = run(RS)
    assert (text, best) == (T2, 95.0) and names == {'a': 'c', 'b': 'b'}
    assert phases[0]['kind'] == 'rename' and phases[0]['accepted'] and phases[0]['delta'] == 1.0
    assert phases[1]['accepted'] and phases[1]['typed'] == pr((2691, 743), bits=9120)
    assert seen[:3] == [T0, T_REN, T2]
    steps = json.load(open(tmp_path / 'steps.json'))
    assert [m['kind'] for m in steps['moves']] == ['rename', 'rewrite'] and RS.SL.replay(T0, steps) == T2


def test_equal_key_without_lower_exact_bits_is_taken_back(RS, monkeypatch, tmp_path) -> None:
    """The rewrite lowers the mirror bits at an equal key and equal exact bits: refused, taken back."""
    fake(RS, monkeypatch, bits={T0: 100.0, T1: 99.0}, renames={}, rewrites={T0: [T1]},
         prices={T0: pr((2692, 743)), T1: pr((2692, 743))})
    text, best, _, phases, _ = run(RS)
    assert (text, best) == (T0, 100.0)
    rw = [p for p in phases if p['kind'] == 'rewrite']
    assert len(rw) == 1 and rw[0]['accepted'] is False and rw[0]['taken_back_to_bits'] == 100.0
    assert json.load(open(tmp_path / 'steps.json'))['moves'] == []


# ---- the pricing as built on the current tree -----------------------------------
@pytest.mark.skipif(not HAVE_CHAIN, reason='no chain build: chain_v2.py build makes build/sheets/stage1/')
def test_pricing_equals_the_chain_build() -> None:
    inp = J.I.Inputs.tree(J.ROOT, build=J.P.CHAIN)
    got = J.Pricer(inp).price(J.C.typed_of(inp.reader))
    for c in J.LAND_CASES:
        b = json.load(open(CHAIN / c / 'build.json'))
        assert (got[c]['typed_total'], got[c]['apy_chars'], got[c]['glyphs'], got[c]['data_lines'],
                got[c]['exact_bits']) == (b['typed_total'], b['apy_chars'], b['G'], b['C'], b['x_bits']), c
    print(f"priced as built: {J.report(got)}")
