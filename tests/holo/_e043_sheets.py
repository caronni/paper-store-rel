"""The e043 probe sheets' shared test plumbing (2026-11-24): the loader of
an experiment's sheet script and the lean-job clauses every sheet's job
meets.  Each sheet passes its own word lists, since they differ: sheet 1
still carries the HP `where` probes and was never checked for LZW or DCT,
sheet 3 has no HP name at all and also refuses the bare PJL word."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

EXPERIMENT_043 = Path(__file__).resolve().parents[2] / "experiments" / "043-m281-cmy-probe"


def load_experiment_script(path: Path, name: str) -> ModuleType:
    """Import `path` once per session as the module `name`."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def assert_lean_job(text: str, *, title: str, absent: tuple[str, ...]) -> None:
    """One PostScript page: the title, no escape, one showpage, %%EOF last,
    and none of the sheet's `absent` words."""
    assert text.startswith(f"%!PS-Adobe-3.0\n%%Title: {title}")
    assert "\x1b" not in text
    assert text.count("showpage") == 1 and text.rstrip().endswith("%%EOF")
    for word in absent:
        assert word not in text, word
