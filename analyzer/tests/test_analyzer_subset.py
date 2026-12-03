"""`analyzer.subset.closure`: the files a set of commands needs.

The resolver on small synthetic trees first, then on this tree: the full
closure is every module (so a module nothing imports is noticed), the
stage 4 light leaves out a pinned set, and the light, copied alone into a
fresh directory, offers its five commands and nothing of truth.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from analyzer import cli
from analyzer.subset import closure

ROOT = Path(__file__).resolve().parents[2]
LIGHT = ("ladder", "export-facts", "union-base", "close", "merge-facts")
NOT_SHIPPED = ("analyzer/tests/", "analyzer/sweeps/")

#: What the light leaves out, besides tests/, sweeps/ and subset.py.
LEFT_OUT = frozenset({
    "analyzer/commands/census.py", "analyzer/commands/read.py",
    "analyzer/commands/controls.py", "analyzer/commands/mirror.py",
    "analyzer/commands/emit_plane.py", "analyzer/commands/plane_view_decode.py",
    "analyzer/commands/report.py", "analyzer/commands/score.py",
    "analyzer/controls.py", "analyzer/mirror.py", "analyzer/oracle.py",
    "analyzer/score.py", "analyzer/truth.py",
    "analyzer/planeview/__init__.py", "analyzer/planeview/drive.py",
    "analyzer/planeview/emit.py", "analyzer/planeview/patches.py",
    "analyzer/planeview/row.py",
})


def _tree(**modules: str) -> dict[str, str]:
    """A synthetic analyzer: `__main__`, its package, one command `go`."""
    tree = {"analyzer/__init__.py": "", "analyzer/__main__.py": "",
            "analyzer/commands/__init__.py": "",
            "analyzer/commands/go.py": ""}
    tree.update({path: textwrap.dedent(source)
                 for path, source in modules.items()})
    return tree


def _extra(tree: dict[str, str]) -> set[str]:
    return set(closure(tree, ["go"])) - set(closure(_tree(), ["go"]))


@pytest.fixture(scope="module")
def sources() -> dict[str, bytes]:
    return {path.relative_to(ROOT).as_posix(): path.read_bytes()
            for path in (ROOT / "analyzer").rglob("*.py")}


@pytest.fixture(scope="module")
def shipped(sources: dict[str, bytes]) -> set[str]:
    return {path for path in sources if not path.startswith(NOT_SHIPPED)
            and path != "analyzer/subset.py"}


# --- the resolver ---------------------------------------------------------

def test_roots_are_main_the_command_and_their_packages():
    assert closure(_tree(), ["go"]) == [
        "analyzer/__init__.py", "analyzer/__main__.py",
        "analyzer/commands/__init__.py", "analyzer/commands/go.py"]


def test_import_dotted_resolves_the_module_and_its_packages():
    tree = _tree(**{"analyzer/commands/go.py": "import analyzer.lib.deep\n",
                    "analyzer/lib/__init__.py": "",
                    "analyzer/lib/deep.py": "", "analyzer/lib/other.py": ""})
    assert _extra(tree) == {"analyzer/lib/__init__.py",
                            "analyzer/lib/deep.py"}


def test_from_absolute_resolves_a_submodule_or_the_package():
    tree = _tree(**{"analyzer/commands/go.py":
                    "from analyzer.lib import deep, NAME\n",
                    "analyzer/lib/__init__.py": "",
                    "analyzer/lib/deep.py": "", "analyzer/lib/other.py": ""})
    assert _extra(tree) == {"analyzer/lib/__init__.py",
                            "analyzer/lib/deep.py"}


def test_relative_imports_of_each_level():
    tree = _tree(**{"analyzer/commands/go.py": """\
                        from . import _shared
                        from .. import one as one_mod
                        from ..two import thing
                        """,
                    "analyzer/commands/_shared.py": "",
                    "analyzer/one.py": "", "analyzer/two.py": "",
                    "analyzer/three.py": ""})
    assert _extra(tree) == {"analyzer/commands/_shared.py",
                            "analyzer/one.py", "analyzer/two.py"}


def test_relative_import_from_a_package_init():
    tree = _tree(**{"analyzer/commands/go.py": "from ..pkg import x\n",
                    "analyzer/pkg/__init__.py": "from .inner import y\n",
                    "analyzer/pkg/inner.py": ""})
    assert _extra(tree) == {"analyzer/pkg/__init__.py",
                            "analyzer/pkg/inner.py"}


def test_function_local_import_is_followed_transitively():
    tree = _tree(**{"analyzer/commands/go.py": """\
                        def run(args):
                            if args:
                                from .. import lib
                            return 0
                        """,
                    "analyzer/lib.py": "class A:\n    import analyzer.deep\n",
                    "analyzer/deep.py": ""})
    assert _extra(tree) == {"analyzer/lib.py", "analyzer/deep.py"}


def test_foreign_imports_and_foreign_files_are_ignored():
    tree = _tree(**{"analyzer/commands/go.py": """\
                        import os, numpy as np
                        from holo.receiver import api
                        """,
                    "holo/receiver/api.py": "", "holo/__init__.py": "",
                    "analyzer/README.md": "not python"})
    assert _extra(tree) == set()


def test_bytes_sources_and_dashed_command_names():
    tree = {path: source.encode() for path, source in _tree(**{
        "analyzer/commands/two_words.py": "from .. import lib\n",
        "analyzer/lib.py": ""}).items()}
    assert "analyzer/lib.py" in closure(tree, ["two-words"])


def test_an_unknown_command_is_refused():
    with pytest.raises(ValueError, match="nope"):
        closure(_tree(), ["go", "nope"])


def test_a_syntax_error_propagates():
    with pytest.raises(SyntaxError):
        closure(_tree(**{"analyzer/commands/go.py": "def (\n"}), ["go"])


# --- this tree ------------------------------------------------------------

def test_all_commands_need_every_shipped_module(sources, shipped):
    assert set(closure(sources, cli.COMMAND_NAMES)) == shipped


def test_the_light_leaves_out_the_pinned_set(sources, shipped):
    assert shipped - set(closure(sources, LIGHT)) == LEFT_OUT


def test_the_light_runs_alone(sources, tmp_path):
    for path in closure(sources, LIGHT):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, tmp_path / path)
    offered = tuple(name for name in cli.COMMAND_NAMES if name in LIGHT)
    script = textwrap.dedent(f"""\
        import contextlib, io, sys
        from pathlib import Path
        from analyzer import cli
        import analyzer
        assert Path(analyzer.__file__).is_relative_to({str(tmp_path)!r})
        assert tuple(cli.commands()) == {offered!r}, tuple(cli.commands())
        for argv in ([], *([name] for name in {LIGHT!r})):
            text = io.StringIO()
            with contextlib.redirect_stdout(text):
                try:
                    cli.build_parser().parse_args([*argv, "--help"])
                except SystemExit as stop:
                    assert stop.code == 0, (argv, stop.code)
            assert text.getvalue().startswith("usage: analyzer"), argv
        loaded = [name for name in ("analyzer.truth", "analyzer.oracle",
                  "analyzer.score", "analyzer.controls", "analyzer.mirror",
                  "analyzer.planeview") if name in sys.modules]
        assert not loaded, loaded
        """)
    env = dict(os.environ,
               PYTHONPATH=os.pathsep.join((str(tmp_path), str(ROOT / "src"))))
    done = subprocess.run([sys.executable, "-c", script], cwd=tmp_path,
                          env=env, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
