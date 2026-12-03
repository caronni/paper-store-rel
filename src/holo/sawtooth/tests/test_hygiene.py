"""The sawtooth tool's production modules read no clock, draw nothing unseeded and stay under the
1000-line seam: the laws its detector kept under the receiver's time-free `lib/` sweep and
determinism sweep (`test_h3_hygiene`) until it left the receiver on 2026-11-26.  The reverse
import, the receiver reaching into this package, is the receiver's own firewall's to refuse."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLOCK_NAMES = ("thread_time", "process_time", "perf_counter", "monotonic", "time_ns",
               "perf_counter_ns", "monotonic_ns", "now", "utcnow")
LEGACY_RNG_NAMES = ("rand", "randn", "seed", "randint", "random_sample", "choice", "shuffle",
                    "permutation", "normal", "uniform", "random", "standard_normal", "bytes")
LINE_CAP = 1000


def _production() -> tuple[Path, ...]:
    return tuple(sorted(path for path in ROOT.rglob("*.py")
                        if "tests" not in path.relative_to(ROOT).parts))


def _sites(path: Path) -> list[str]:
    found = []
    for node in ast.walk(ast.parse(path.read_text(), filename=str(path))):
        if isinstance(node, ast.Attribute) and (
                node.attr in CLOCK_NAMES
                or (node.attr == "time" and isinstance(node.value, ast.Name)
                    and node.value.id == "time")):
            found.append(f"line {node.lineno}: a clock, .{node.attr}")
        if isinstance(node, ast.Call):
            callee = node.func
            name = (callee.attr if isinstance(callee, ast.Attribute)
                    else callee.id if isinstance(callee, ast.Name) else "")
            if name == "default_rng" and not node.args and not node.keywords:
                found.append(f"line {node.lineno}: default_rng()")
            if (isinstance(callee, ast.Attribute) and name in LEGACY_RNG_NAMES
                    and isinstance(callee.value, ast.Attribute)
                    and callee.value.attr == "random"):
                found.append(f"line {node.lineno}: np.random.{name}()")
    return found


def test_no_clock_no_unseeded_draw_and_no_module_over_the_seam():
    files = _production()
    assert len(files) >= 12, f"the sweep found {len(files)} modules"
    found = {str(path.relative_to(ROOT)): _sites(path) for path in files}
    assert {name: sites for name, sites in found.items() if sites} == {}
    long = {str(path.relative_to(ROOT)): n for path in files
            if (n := len(path.read_text().splitlines())) > LINE_CAP}
    assert long == {}


def test_the_sweep_still_catches_a_planted_clock_and_draw(tmp_path):
    planted = tmp_path / "planted.py"
    planted.write_text("import time\nimport numpy as np\na = time.thread_time()\n"
                       "b = time.time()\nc = np.random.default_rng()\nd = np.random.rand(3)\n"
                       "e = np.random.default_rng(20261126)\n")
    assert len(_sites(planted)) == 4
