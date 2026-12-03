"""env.py -- the interpreter and the folders of the bootstrap's builders
(2026-11-08, card 2 of bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding D6;
bootstrap/gs.py is its other half, for ghostscript).

Until 2026-11-08 each builder spelled the venv's interpreter itself
(stage3/make_c.py and rebuild_v2.py as the literal
env/bin/python, stage4/sheets_d.py as
sys.executable).  They take it from here.  Not every script does: the
records and retired scripts, which are not builders, keep their own literal
env/bin/python (as of 2026-11-09: the retired
build.py, format-round/measure/fr_common.py, the format round's measurer of
2026-10-22, r2reader/changeset/edge.py, r2reader/axes/measure.py,
r2reader/diet/w4_harness.py and w4_lastpage.py, loader/e2e_pipe.py).  The
names:

  PY    the venv interpreter: env/bin/python in the first of ROOT and its
        parents that holds one (a worktree under .claude/worktrees/ has no
        env/ of its own, so it finds the main checkout's: on this machine
        env/bin/python, the value the builders
        spelled); the link is not resolved, so the child runs in the venv.
        Without one, sys.executable.
  BOOT  this folder, bootstrap/ of the tree the builder runs from.
  ROOT  BOOT's parent, the repository root.
  SRC   ROOT/src, holo's package folder.

The cwd rules, as the builders keep them:
  - a builder takes its paths absolute (or makes them so) and runs from any
    cwd; the run lines give PYTHONPATH=src:. from ROOT;
  - a child that imports holo either runs with cwd=ROOT and child_env()
    (PYTHONPATH 'src:.', relative, as rebuild_v2.py starts holo generate and
    sheets_e.py), or from any cwd with src_env() (PYTHONPATH ROOT/src,
    absolute, as make_c.py and sheets_d.py start holo);
  - stage1/chain_v2.py is started with cwd stage1 by make_c.py and with cwd
    BOOT by rebuild_v2.py; it resolves its paths first and then changes into
    the stage1/ of its --tree (default its own tree) itself.

A builder imports this module after putting BOOT on sys.path (as it does
for cli.py); BOOT's env.py comes before the venv folder env/ at ROOT, which
has no __init__.py and so is never imported in its place.
"""
import os
import sys

BOOT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BOOT)
SRC = os.path.join(ROOT, 'src')
PYTHONPATH = 'src:.'                       # the run lines' value, relative to ROOT


def venv_python(start: str = ROOT) -> str:
    """env/bin/python in start or the nearest parent that has one, the link
    kept as it is; else sys.executable."""
    d = start
    while True:
        p = os.path.join(d, 'env', 'bin', 'python')
        if os.path.exists(p):
            return p
        up = os.path.dirname(d)
        if up == d:
            return sys.executable
        d = up


PY = venv_python()


def child_env(**extra) -> dict:
    """os.environ with PYTHONPATH 'src:.', for a child started with cwd=ROOT."""
    return dict(os.environ, PYTHONPATH=PYTHONPATH, **extra)


def src_env(**extra) -> dict:
    """os.environ with PYTHONPATH ROOT/src, for a child that imports holo from any cwd."""
    return dict(os.environ, PYTHONPATH=SRC, **extra)
