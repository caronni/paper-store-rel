"""inputs.py -- the stage-1 inputs as one object, passed explicitly (since
2026-11-08, card 16 of bootstrap/PIPELINE-REVIEW-2026-11-08.md, finding I2).

Until then stage1/chain_v2.py, stage1/search_v2.py (in the attic since
2026-11-09, bootstrap/ARCHIVE-INDEX-2026-11-09.md) and
r2reader/changeset/run_search_cv.py redirected make_typed's inputs by
patching its module globals (BUNDLE, the_reader's default, BUILD,
READER_COPY, READER_SRC; search.py's HERE), and a global one of them missed
fell back silently to the tree's file.  Now make_typed.py, chain_v2.py,
e2e.py, search.py and joint.py take an Inputs, made from their flags, and
make_typed.py and search.py refuse an assignment to the retired globals
(seal() below).

The fields, every path absolute (os.path.abspath of what was given):
  root      the bootstrap/ tree the records' paths are relative to
            (make_typed.ROOT of the make_typed that runs);
  template  that tree's stage1/template.py.  make_typed imports it, so it
            is checked against the imported module (check_template), never
            redirected: another template is another --tree (chain_v2.py);
  reader    the reader's source, r2reader/reader_lite_v1.py or a candidate;
  bundle    the R2 content, stage3/c.py or a candidate;
  frozen    the spelling read, per case: stage1/frozen_<case>.json or
            another file (an absent one: make_typed refuses without
            --allow-base, search.py prices the base);
  seeds     the seed maps search.py reads, stage1/seeds/;
  build     the build directory: <build>/<case>/ and the reader copy
            <build>/reader_e2e.py (make_typed.py --build, chain_v2.py --out,
            search.py --build or --dry, e2e.py --build; joint.py: the chain
            build whose a.py and build.json it reads);
  freeze    where search.py --freeze writes frozen_<case>.json and its
            winner's seed (freeze/seeds/), and joint.py its proposal
            frozen_<case>.joint.json.
The sha256 of every file read (template, reader, bundle, the frozen files
present) is taken when the Inputs are made, as the run reads them, and
record() gives build.json's inputs key in card 6's form (the path relative
to root and the sha256 of template, reader, frozen and bundle; the frozen
entry None when the file is absent).
Inputs.tree(root, build=..., ...) names the tree's own file for every field
not given: the one way a tool says "the tree"; there is no other fallback.
"""
import hashlib
import os
import sys
import types
from dataclasses import dataclass, field

CASES = ('lower', 'upper')


def sha256(path: str) -> str:
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


@dataclass(frozen=True)
class Inputs:
    root: str
    template: str
    reader: str
    bundle: str
    frozen: dict
    seeds: str
    build: str
    freeze: str
    shas: dict = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        ab = os.path.abspath
        for k in ('root', 'template', 'reader', 'bundle', 'seeds', 'build', 'freeze'):
            object.__setattr__(self, k, ab(getattr(self, k)))
        assert set(self.frozen) == set(CASES), ('inputs: frozen names both cases', sorted(self.frozen))
        object.__setattr__(self, 'frozen', {c: ab(self.frozen[c]) for c in CASES})
        for k in ('template', 'reader', 'bundle'):
            if not os.path.isfile(getattr(self, k)):
                raise FileNotFoundError(f'inputs: the {k} {getattr(self, k)} is not a file')
        files = [self.template, self.reader, self.bundle] + [p for p in self.frozen.values() if os.path.isfile(p)]
        object.__setattr__(self, 'shas', {p: sha256(p) for p in files})

    @classmethod
    def tree(cls, root: str, *, build: str, reader: str = None, bundle: str = None, frozen: dict = None,
             seeds: str = None, freeze: str = None) -> 'Inputs':
        """The tree's own files (root/stage1/template.py,
        root/r2reader/reader_lite_v1.py, root/stage3/c.py,
        root/stage1/frozen_<case>.json, root/stage1/seeds/, root/stage1/ for
        freeze) for every field not given; frozen: {case: path} for the cases
        given.  build has no default: each tool names its own."""
        s1 = os.path.join(root, 'stage1')
        fz = {c: os.path.join(s1, f'frozen_{c}.json') for c in CASES}
        fz.update({c: p for c, p in (frozen or {}).items() if p is not None})
        return cls(root=root, template=os.path.join(s1, 'template.py'),
                   reader=reader or os.path.join(root, 'r2reader', 'reader_lite_v1.py'),
                   bundle=bundle or os.path.join(root, 'stage3', 'c.py'), frozen=fz,
                   seeds=seeds or os.path.join(s1, 'seeds'), build=build, freeze=freeze or s1)

    @property
    def reader_copy(self) -> str:
        """make_typed's e2e copy of the reader, in the build directory."""
        return os.path.join(self.build, 'reader_e2e.py')

    def frozen_of(self, case: str) -> str:
        assert case in CASES, case
        return self.frozen[case]

    def check_template(self, module: types.ModuleType) -> None:
        """The template make_typed imported is this one (it cannot be
        redirected without another import: give another --tree)."""
        if not os.path.samefile(self.template, module.__file__):
            raise SystemExit(f'inputs: the template {self.template} is not the imported '
                             f'{module.__file__}; run the tree that holds it (chain_v2.py --tree)')

    def entry(self, path: str) -> dict:
        """{path relative to root, sha256} of a file read, None when absent."""
        if path is None or path not in self.shas:
            return None
        return dict(path=os.path.relpath(path, self.root), sha256=self.shas[path])

    def record(self, case: str = None) -> dict:
        """build.json's inputs (card 6's form): template, reader, frozen (of
        case; left out when case is None, as a frozen file's own inputs
        are) and bundle."""
        out = dict(template=self.entry(self.template), reader=self.entry(self.reader))
        if case is not None:
            out['frozen'] = self.entry(self.frozen_of(case))
        out['bundle'] = self.entry(self.bundle)
        return out

    def make_typed_argv(self, case: str) -> list:
        """make_typed.py's flags for these inputs and case (chain_v2.py make
        records them as the argv of build.prov.json)."""
        return ['--case', case, '--frozen', self.frozen_of(case), '--build', self.build,
                '--bundle', self.bundle, '--reader', self.reader]

    def describe(self, case: str = None) -> str:
        r = lambda p: os.path.relpath(p, self.root)   # noqa: E731
        fz = f', frozen {r(self.frozen_of(case))}' if case else ''
        return (f'tree {self.root}: template {r(self.template)}, reader {r(self.reader)}, bundle '
                f'{r(self.bundle)}{fz}, build {r(self.build)}, freeze {r(self.freeze)}')


def seal(module_name: str, names: tuple, why: str) -> None:
    """Refuse an assignment to the module's names (and, for a name the
    module no longer defines, a read too): the inputs are an Inputs, passed;
    a patched global was ignored silently before 2026-11-08."""
    mod = sys.modules.get(module_name)
    if mod is None:
        # loaded by path (importlib.util.spec_from_file_location + exec_module)
        # without being put into sys.modules first, as stage3/make_c.py's
        # load() did until 2026-11-10: the module object is the one whose
        # namespace is the caller's globals
        import gc
        g = sys._getframe(1).f_globals
        mods = [m for m in gc.get_referrers(g) if isinstance(m, types.ModuleType) and vars(m) is g]
        if len(mods) != 1:
            raise RuntimeError(f'seal({module_name!r}): the module is not in sys.modules and not found by its namespace')
        mod = mods[0]
    gone = frozenset(n for n in names if n not in vars(mod))

    class Sealed(types.ModuleType):
        def __setattr__(self, name, value):
            if name in names:
                raise AttributeError(f'{mod.__name__}.{name} is not patched since 2026-11-08: {why}')
            super().__setattr__(name, value)

        def __getattr__(self, name):
            if name in gone:
                raise AttributeError(f'{mod.__name__}.{name} is gone since 2026-11-08: {why}')
            raise AttributeError(f'module {mod.__name__!r} has no attribute {name!r}')

    mod.__class__ = Sealed
