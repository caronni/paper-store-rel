"""inputs.py: the four inputs of the measurement, its output root and the lab's two scripts.

The inputs are read in the main checkout and never written; every output goes under OUT.
The lab's scripts are imported by path from this tree's experiments/ folder, never copied
or edited (README, "The finder").
"""
from __future__ import annotations

import hashlib
import importlib.util
import pathlib
import sys
from types import ModuleType

_ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[2]
MAIN: pathlib.Path = next((d for d in (_ROOT, *_ROOT.parents) if (d / 'env/bin/python').exists()), _ROOT)  # the main checkout, bootstrap/env.py's rule
SCAN: pathlib.Path = MAIN / 'scratch/typed-11-11/stage5-cmy8-2400-p7.tiff'
REFERENCE: pathlib.Path = MAIN / 'scratch/typed-11-11/stage5-cmy8-2400-p7-reinserted.lines.json'
GT: pathlib.Path = MAIN / 'bootstrap/build/print/2026-11-09-360db5eb/stage5/cmy8-r0775x0850x0700-q07-vol/page006_gt.npy'
SNAPSHOT: pathlib.Path = MAIN / 'scratch/e049-sawtooth/machine-5-run-p7-2400-lab.48677/facts-30min.npz'
OUT: pathlib.Path = MAIN / 'scratch/e049-truth-lines'

#: The format of page 7 and its page index (page 7 is the format's page 6, the truth file page006).
FORMAT_REF: str = '1i300-cmy8-r0775x0850x0700-p120-v1@52x36'
PAGE_INDEX: int = 6

TREE: pathlib.Path = pathlib.Path(__file__).resolve().parents[2]
LAB: pathlib.Path = TREE / 'experiments/049-stage5-cmy8-dropped-lines/reinsert'
V1_PATH: pathlib.Path = LAB / 'reinsert_lines.py'
V2_PATH: pathlib.Path = LAB / 'reinsert_lines_v2.py'
#: The lab's module names when imported by path; fixed names so that worker processes started
#: with 'spawn' find the same module objects through sys.modules after importing this file.
V1_NAME: str = 'e049_lab_reinsert_lines_v1'
V2_NAME: str = 'e049_lab_reinsert_lines_v2'


def load_by_path(name: str, path: pathlib.Path) -> ModuleType:
    """The module at `path`, imported under `name` once per process (importlib, no copy)."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None, path
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def v1() -> ModuleType:
    """The lab's version 1 (reinsert_lines.py), whose detect step made the reference list."""
    return load_by_path(V1_NAME, V1_PATH)


def v2() -> ModuleType:
    """The lab's version 2 (reinsert_lines_v2.py), which separates the scanner's joints."""
    return load_by_path(V2_NAME, V2_PATH)


def sha256_of(path: pathlib.Path) -> str:
    """The file's sha256, read in 16 MiB blocks (the scan is 1.7 GB)."""
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 24), b''):
            digest.update(block)
    return digest.hexdigest()
