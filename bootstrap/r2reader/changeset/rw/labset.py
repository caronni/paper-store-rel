"""labset.py -- the search module set's one source (card 15 of
PIPELINE-REVIEW-2026-11-08.md, 2026-11-08): bootstrap/stage3/lab/'s ev.py,
names2.py, search2.py and cm2h.c.  rw/ev.py, rw/names2.py and rw/search2.py
are one-line shims that call use(__name__): the lab file of that name is
loaded into sys.modules under that name, so `import ev` with rw/ first on
sys.path and `import ev` with stage3/lab/ first give the one module object
(one ev, one cm2h.so in build/stage3/lab/, one Searcher class)."""
import importlib.util
import os
import sys

LAB = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
                   'stage3', 'lab')


def use(name: str):
    """sys.modules[name] = stage3/lab/<name>.py, executed under that name; the module."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(LAB, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m          # the import of the shim returns this module, not the shim
    spec.loader.exec_module(m)
    return m
