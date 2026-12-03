from __future__ import annotations

import ast
import functools
import importlib.util
import sys
from pathlib import Path

from holo.receiver.tests import _h3_support

# PIN LEDGER -- the measured (`assert_measured`) pins of this module.
# 2026-10-03 S10: reclassified from assert_golden -- receiver-axis
# vocabulary, not printed format; values unchanged.  Pins in:
# `test_a_foreign_interpreter_import_is_excused_only_in_its_own_subtree`,
# `test_the_firewall_allowlist_is_exactly_the_declared_table`,
# `test_the_pose_gate_allowlist_is_exactly_the_declared_table`.
# 2026-10-12 (CMY-RECEIVER-PLAN A2): the firewall allowlist gains
# `_h3_sims_cmy.py`, the cmy stimuli, built with the same generator.
# 2026-11-21 (STEP-TERMS-PLAN, the stepped pages): the firewall allowlist
# gains `_h3_sims_steps.py`, built with the same generator.
# 2026-11-24 (the whole-lane review B6): the firewall allowlist gains
# `test_h3_format_column_groups.py`, whose holo.core reach became a plain
# top-level import in place of five importorskip calls.

WORKTREE_ROOT = _h3_support.WORKTREE_ROOT
HOLO3_ROOT = _h3_support.HOLO3_ROOT
TESTS_DIR = _h3_support.TESTS_DIR
MEASURE_ROOT = WORKTREE_ROOT / "measure"

#: The import firewall, restated for the receiver living INSIDE src/holo since
#: the 2026-09-05 move: production imports nothing from its sibling
#: subpackages (holo.core/format/gen/qualification/devices/characterize/cli —
#: the format authority the receiver keeps bit-exact copies of), nor from the
#: retired trees.  The dedupe line will relax exactly the law modules.
FOREIGN_TREES = ("holo", "holo2", "paperholo", "experiments", "_distill")
OWN_TREE = "holo.receiver"


def is_foreign(module: str) -> bool:
    if module == OWN_TREE or module.startswith(OWN_TREE + "."):
        return False
    return module.split(".")[0] in FOREIGN_TREES

PRODUCTION_EXCLUDED_DIRS = ("__pycache__", "conversion_docs", "docs", "tests")

# test_h3_drift_receiver.py left this table 2026-09-05 with the v1 receiver
# (`src/holo/receive` deleted at 284ae3e): its oracle was the receiver
# numerics, and the two legs that outlived it moved into
# test_h3_drift_format.py; of those, one retired 2026-11-24 and the other
# is in test_h3_drift_declared.py since the drift re-cut of that day.
# Every other entry still reaches across, so nothing else shrinks.
FIREWALL_ALLOWLIST: dict[str, str] = {
    "_h3_sims.py": "builds the sim captures with the src/holo generator",
    "_h3_sims_cmy.py": "the cmy stimuli (CMY-RECEIVER-PLAN A2), built with "
                       "the same generator and a measured channel mix",
    "_h3_sims_field.py": "the page-field stimuli, split out of _h3_sims at "
                         "W6 and built with the same generator",
    "_h3_sims_steps.py": "the stepped pages of STEP-TERMS-PLAN "
                         "(2026-11-21), built with the same generator",
    "_h3_sims_p_axis.py": "the two p300 furniture-density stimuli, split "
                          "out of _h3_sims 2026-09-16 and built with the "
                          "same generator",
    "conftest.py": "wires the sim fixtures that _h3_sims produces",
    "test_h3_conventions.py": "pins where the src/holo format authority "
                              "imports from",
    "test_h3_drift_kernels.py": "cross-tree kernel equivalence",
    "test_h3_drift_format.py": "cross-tree printed-format equivalence",
    "test_h3_drift_declared.py": "the declared-divergence and constant "
                                 "tables, and identity, grammar, layout "
                                 "and page emission (the drift re-cut of "
                                 "2026-11-24)",
    "test_h3_format_column_groups.py": "the column-group law, slot map and "
                                       "encoder against holo.core (fast; "
                                       "whole-lane review B6, 2026-11-24)",
}

WALL_CLOCK_NAMES = ("perf_counter", "monotonic", "time_ns",
                    "perf_counter_ns", "monotonic_ns", "now", "utcnow")
METER_NAMES = ("thread_time", "process_time")
CLOCK_NAMES = METER_NAMES + WALL_CLOCK_NAMES

TIME_FREE_ROOTS = ("lib", "format")
TIME_FREE_MODULES = ("data.py", "descriptor.py", "schedule.py",
                     "store.py", "store_folds.py", "store_folds_color.py",
                     "store_folds_steps.py",  # STEP-TERMS-PLAN F1, 2026-11-21
                     "data_steps.py",  # split from data.py, 2026-11-21
                     "cli.py")

# meter-vs-clock law (user ruling 2026-08-30): measuring a thread's own
# CPU consumption is a METER, not a clock — it cannot order or gate
# behaviour and flows only into accounting fields (JobResult.cpu_s,
# EngineStat.consult_cpu_s). Wall/ordering sources are CLOCKS and are
# banned in production, save the one licensed lifecycle site below.
# process_time is a banned meter (the per-thread unification ruling).
METER_SITES = {
    "engine.py": 2, "plugins/place_sched.py": 4, "plugins/survey.py": 2,
    "plugins/tiles.py": 2, "plugins/refine.py": 2,
    "plugins/calibrate.py": 4, "plugins/color_refine.py": 2,
    "plugins/color_region.py": 7, "plugins/color_pooled.py": 2,
    "plugins/fields.py": 2, "plugins/fields_collect.py": 2,
    "plugins/local_ctx.py": 2,
    "plugins/plane_k.py": 2, "plugins/plane_label.py": 2,
    "plugins/swim.py": 2, "plugins/uplift.py": 4, "sched_trace_clock.py": 2}
# plugins/steps.py held two (STEP-TERMS-PLAN F5, 2026-11-21) until
# 2026-11-26 (SAWTOOTH-SPLIT step 2b): the detector's measuring half left
# the receiver for holo.sawtooth.measure, which reads no meter.
# place_sched keeps FOUR since 2026-09-21: the ring pass's job starts
# the meter and reads it once at the end, and the `subdivide` rung's job
# -- the quartering, which used to happen inside a fold -- does the same.
# local_ctx keeps two meter sites across BOTH arms: the one job body
# they share starts the meter, and _attempt reads it once at the end.
# plane_k keeps two the same way: `planek_job` starts the meter and reads
# it on both exits (no cut, and the attempt); plane_label's `label_job`,
# its cmy translation (2026-10-12), has the same two.  swim keeps two for
# the same shape: `swim_job` starts the meter and reads it once at the
# end, whether or not the search produced a component to attempt.
# operator.py's one wall site is the safety-snapshot cadence
# (`OperatorDoors.service`, 2026-09-03): a lifecycle timer, never an
# ordering or a gate — the ruling's meter-vs-clock line holds.  It was
# engine.py's until 2026-09-17, when the operator doors left the engine
# at the 1000-line seam and took the cadence with them; engine.py is now
# wall-free and keeps only the consult METER below.
# sched_trace.py is the SCHEDULER INSTRUMENT (2026-09-17): wall-clock
# measurement, DEFAULT OFF, armed only by HOLO3_SCHED_TRACE.  Its wall
# sites are the measurement itself: two here (the start, `wall_s`) and
# six in sched_trace_clock.py, split off 2026-11-27 at the 1000-line seam
# (the exclusive category clock, and `mark`/`since`, the inclusive
# meters' reading less the tracer's own work); that module's two
# thread_time reads are the engine thread's CPU.  The meter-vs-clock
# ruling stands: no scheduling decision reads the trace back (the
# redundancy digest is recorded and never acted on), and with the env
# unset the module is one null object holding no clock at all.
WALL_LICENSED = {"diag/server.py": 2, "operator.py": 1, "sched_trace.py": 2,
                 "sched_trace_clock.py": 6}

LEGACY_RNG_NAMES = (
    "rand", "randn", "seed", "randint", "random_sample", "choice",
    "shuffle", "permutation", "normal", "uniform", "random",
    "standard_normal", "bytes")

LINE_CAP = 1000

# The undefined-name sweep (pyflakes over this tree and measure/) left this
# module 2026-11-24 with the whole-lane review: its one holder is
# tests/holo/test_trust_boundaries.py, which sweeps all of src/holo at
# every commit and measure/ in the default slow lane.


def _production_files() -> tuple[Path, ...]:
    """The receiver's production files, its tests excluded: since
    2026-11-24 the import firewall holds production here and the suite in
    the allowlist sweep, each once."""
    return _h3_support.source_files(HOLO3_ROOT,
                                    exclude_dirs=PRODUCTION_EXCLUDED_DIRS)


def _measure_files() -> tuple[Path, ...]:
    return _h3_support.source_files(MEASURE_ROOT)


def _imported_modules(path: Path) -> tuple[tuple[str, int, int], ...]:
    tree = ast.parse(path.read_text(), filename=str(path))
    found: list[tuple[str, int, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found.append((alias.name, 0, node.lineno))
        elif isinstance(node, ast.ImportFrom):
            found.append((node.module or "", node.level, node.lineno))
    return tuple(found)


def test_the_conversion_docs_archive_is_not_an_importable_package():
    archive = HOLO3_ROOT / "docs" / "conversion_docs"
    assert archive.is_dir()
    assert not list(archive.rglob("__init__.py")), (
        "conversion_docs is excluded from the firewall only because "
        "nothing can import it")


def test_the_firewall_allowlist_is_exactly_the_declared_table():
    _h3_support.assert_measured(
        "firewall allowlist", tuple(sorted(FIREWALL_ALLOWLIST)),
        ("_h3_sims.py", "_h3_sims_cmy.py", "_h3_sims_field.py",
         "_h3_sims_p_axis.py", "_h3_sims_steps.py", "conftest.py",
         "test_h3_conventions.py", "test_h3_drift_declared.py",
         "test_h3_drift_format.py", "test_h3_drift_kernels.py",
         "test_h3_format_column_groups.py"))
    for name, reason in sorted(FIREWALL_ALLOWLIST.items()):
        assert reason, name


def test_no_holo3_module_imports_v1_v2_or_the_session_scratch():
    _h3_support.skip_unless_slow_lane("the whole-tree import firewall sweep")
    checks = _h3_support.Checks("import firewall")
    files = _production_files()
    assert len(files) > 30, (
        f"the import firewall swept {len(files)} production files: a sweep "
        "that found nothing reads GREEN, so the sweep is part of the law")
    for path in files:
        foreign = sorted(
            f"line {lineno}: {module}"
            for module, _level, lineno in _imported_modules(path)
            if is_foreign(module))
        checks.equal(
            f"{path.relative_to(WORKTREE_ROOT)} imports no foreign tree",
            tuple(foreign), ())
    checks.assert_clean()


def test_the_firewall_gate_still_catches_a_planted_foreign_import(tmp_path):
    planted = tmp_path / "planted.py"
    planted.write_text("import holo2.solve\nfrom holo.core import bch\n")
    foreign = [module for module, _level, _lineno
               in _imported_modules(planted)
               if is_foreign(module)]
    assert sorted(foreign) == ["holo.core", "holo2.solve"]


def test_only_the_allowlisted_test_modules_reach_across_trees():
    _h3_support.skip_unless_slow_lane("the whole-tree allowlist sweep")
    reaching = set()
    for path in _h3_support.source_files(TESTS_DIR):
        if any(is_foreign(module)
               for module, _level, _lineno in _imported_modules(path)):
            reaching.add(path.name)
    assert reaching <= set(FIREWALL_ALLOWLIST), sorted(
        reaching - set(FIREWALL_ALLOWLIST))


def _unseeded_rng_sites(path: Path) -> tuple[str, ...]:
    tree = ast.parse(path.read_text(), filename=str(path))
    found: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        callee = node.func
        name = (callee.attr if isinstance(callee, ast.Attribute)
                else callee.id if isinstance(callee, ast.Name) else "")
        if name == "default_rng" and not node.args and not node.keywords:
            found.append(f"line {node.lineno}: default_rng()")
        if (isinstance(callee, ast.Attribute)
                and name in LEGACY_RNG_NAMES
                and isinstance(callee.value, ast.Attribute)
                and callee.value.attr == "random"):
            found.append(f"line {node.lineno}: np.random.{name}()")
    return tuple(found)


def test_every_draw_in_the_tree_flows_from_an_explicit_seed():
    _h3_support.skip_unless_slow_lane("the whole-tree determinism sweep")
    checks = _h3_support.Checks("determinism")
    # and the sawtooth tool's tests, in the lane since 2026-11-27
    for path in sorted({*_h3_support.source_files(HOLO3_ROOT),
                        *_h3_support.lane_test_files()}):
        checks.equal(
            f"{path.relative_to(WORKTREE_ROOT)} seeds every draw",
            _unseeded_rng_sites(path), ())
    checks.assert_clean()


def test_the_determinism_gate_still_catches_a_planted_unseeded_draw(
        tmp_path):
    planted = tmp_path / "planted.py"
    planted.write_text(
        "import numpy as np\n"
        "a = np.random.default_rng()\n"
        "b = np.random.rand(4)\n"
        "good = np.random.default_rng(20260829)\n")
    found = _unseeded_rng_sites(planted)
    assert len(found) == 2, found
    assert "default_rng()" in found[0] and "np.random.rand()" in found[1]


def _clock_sites(path: Path) -> tuple[str, ...]:
    tree = ast.parse(path.read_text(), filename=str(path))
    found: list[str] = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Attribute)
                and node.attr in CLOCK_NAMES):
            found.append(f"line {node.lineno}: .{node.attr}")
        if (isinstance(node, ast.Attribute) and node.attr == "time"
                and isinstance(node.value, ast.Name)
                and node.value.id == "time"):
            found.append(f"line {node.lineno}: time.time")
    return tuple(found)



def _time_free_files() -> tuple[Path, ...]:
    found: list[Path] = []
    for name in TIME_FREE_ROOTS:
        found.extend(_h3_support.source_files(HOLO3_ROOT / name))
    for name in TIME_FREE_MODULES:
        found.append(HOLO3_ROOT / name)
    return tuple(found)


def _split_sites(path: Path) -> tuple[tuple[str, ...], tuple[str, ...]]:
    walls: list[str] = []
    meters: list[str] = []
    for site in _clock_sites(path):
        name = site.split(": ")[1].lstrip(".")
        (meters if name in METER_NAMES else walls).append(name)
    return tuple(walls), tuple(meters)


def test_the_kernels_and_the_format_law_touch_no_time_source():
    checks = _h3_support.Checks("time-free codec and format paths")
    for path in _time_free_files():
        checks.equal(f"{path.relative_to(WORKTREE_ROOT)} touches no time",
                     _clock_sites(path), ())
    checks.assert_clean()


def _time_law_files() -> tuple[Path, ...]:
    return _h3_support.source_files(
        HOLO3_ROOT, exclude_dirs=PRODUCTION_EXCLUDED_DIRS)


def _time_law_rels() -> tuple[str, ...]:
    files = _time_law_files()
    assert len(files) > 30, (
        f"the time law swept {len(files)} production files: a table keyed "
        "off files-found reads GREEN over an empty sweep, so the sweep "
        "itself is part of the law")
    return tuple(str(path.relative_to(HOLO3_ROOT)) for path in files)


def test_wall_clocks_are_banned_in_production_save_the_licensed_site():
    checks = _h3_support.Checks("wall-clock ban")
    rels = _time_law_rels()
    checks.equal("every licensed wall site still names a live file",
                 tuple(sorted(set(WALL_LICENSED) - set(rels))), ())
    for rel, path in zip(rels, _time_law_files()):
        walls, _meters = _split_sites(path)
        checks.equal(f"{rel} wall clocks", len(walls),
                     WALL_LICENSED.get(rel, 0))
    checks.assert_clean()


def test_meters_are_thread_time_only_and_enumerated():
    checks = _h3_support.Checks("meter table")
    rels = _time_law_rels()
    checks.equal("every metered file in the table still exists",
                 tuple(sorted(set(METER_SITES) - set(rels))), ())
    for rel, path in zip(rels, _time_law_files()):
        _walls, meters = _split_sites(path)
        checks.equal(f"{rel} process_time is banned",
                     meters.count("process_time"), 0)
        checks.equal(f"{rel} meter sites", len(meters),
                     METER_SITES.get(rel, 0))
    checks.assert_clean()


def test_the_engine_meter_is_the_consult_gauge():
    source = (HOLO3_ROOT / "engine.py").read_text()
    consult = source.split("def _close_consult")[1].split("\n    def ")[0]
    assert consult.count("thread_time") == 2, (
        "the engine's two meter reads are the consult gauge and must both "
        "live in _close_consult (EngineStat.consult_cpu_s)")


def test_the_clock_gate_still_catches_a_planted_clock(tmp_path):
    planted = tmp_path / "planted.py"
    planted.write_text(
        "import time\n"
        "a = time.thread_time()\n"
        "b = time.time()\n")
    assert len(_clock_sites(planted)) == 2


# Instrument dependencies that deliberately do NOT live in the working
# venv, keyed by the measure/ subtree that may import them.  An entry is
# a declaration that the driver runs under a second interpreter, and the
# reason it has to.  Adding one is a decision, not a workaround: it costs
# this gate's protection for that name, so it names the subtree too.
FOREIGN_INTERPRETER_IMPORTS: dict[str, tuple[str, str]] = {
    "mlx": ("accel",
            "Apple's array framework has no free-threaded 3.14 wheel; the "
            "measure/accel GPU drivers run under their own scratch venv"),
}


def _foreign_interpreter(head: str, path: Path) -> bool:
    entry = FOREIGN_INTERPRETER_IMPORTS.get(head)
    if entry is None:
        return False
    subtree, _reason = entry
    return subtree in path.relative_to(MEASURE_ROOT).parts[:-1]


# Drivers that put a directory OUTSIDE measure/ on sys.path themselves and
# import from it by bare name, keyed by the driver's path under measure/.
# Their sys.path lines are computed Path expressions this gate cannot read,
# so the table declares them: the directories (relative to the worktree
# root) and the reason.  A row is a decision, not a workaround: the gate
# then trusts that directory for that one driver, as it trusts a study's
# own tree, and nothing more.  The self-test below retires a row whose
# driver, directory or need is gone.  2026-11-24 (the owner: "do it"), after
# the row's one driver had kept this gate red since 2026-10-22
# (docs/SUITE-AUDIT-2026-11.md, section 0).
DRIVER_EXTRA_ROOTS: dict[str, tuple[tuple[str, ...], str]] = {
    "evidence_regen/clean_decode_e018b.py": (
        ("experiments/018b-payload-sheet",),
        "re-emits the published e018b job through the experiment's own "
        "generator (gen_e018b), which the driver puts on sys.path itself"),
}


def _driver_extra_roots(path: Path) -> tuple[Path, ...]:
    try:
        key = path.relative_to(MEASURE_ROOT).as_posix()
    except ValueError:
        return ()
    entry = DRIVER_EXTRA_ROOTS.get(key)
    if entry is None:
        return ()
    directories, _reason = entry
    return tuple(WORKTREE_ROOT / directory for directory in directories)


def _root_holds(root: Path, head: str) -> bool:
    return ((root / f"{head}.py").is_file()
            or (root / head / "__init__.py").is_file())


@functools.cache
def _study_tree(study: Path) -> tuple[Path, ...]:
    # one walk per study per run (2026-11-24): the import sweep asks for
    # every bare import of every driver, and rung-ladder alone is 36 dirs
    return tuple(sorted(
        d for d in study.rglob("*")
        if d.is_dir() and "__pycache__" not in d.parts))


def _study_dirs(path: Path) -> tuple[Path, ...]:
    # A retired study harness under measure/<study>/ puts its own
    # directories (and util/) on sys.path at run time instead of being a
    # package — measure/rung-ladder since 2026-10-09 — so a bare import there
    # resolves anywhere inside that study tree or in util/. A module that left
    # the tree still fails.
    try:
        study = MEASURE_ROOT / path.relative_to(MEASURE_ROOT).parts[0]
    except ValueError:
        return ()
    if not study.is_dir():
        return ()
    return (study, *_study_tree(study), WORKTREE_ROOT / "util")


def _resolves(module: str, level: int, path: Path) -> bool:
    if level:
        base = path.parent
        for _ in range(level - 1):
            base = base.parent
        if not module:
            return (base / "__init__.py").is_file()
        head = module.split(".")[0]
        return ((base / f"{head}.py").is_file()
                or (base / head / "__init__.py").is_file())
    head = module.split(".")[0]
    if head in sys.builtin_module_names:
        return True
    if _foreign_interpreter(head, path):
        return True
    for root in (MEASURE_ROOT, path.parent, *_study_dirs(path),
                 *_driver_extra_roots(path)):
        if _root_holds(root, head):
            return True
    try:
        return importlib.util.find_spec(head) is not None
    except (ImportError, ValueError):
        return False


def test_every_import_in_the_by_path_instrument_drivers_still_resolves():
    _h3_support.skip_unless_slow_lane(
        "the measure/ import sweep (slow lane since the 2026-11-24 "
        "test diet, beside the production sweeps)")
    checks = _h3_support.Checks("instrument rot")
    files = _measure_files()
    assert files, "no instrument drivers found under measure/"
    for path in files:
        missing = sorted(
            f"line {lineno}: {'.' * level}{module}"
            for module, level, lineno in _imported_modules(path)
            if not _resolves(module, level, path))
        checks.equal(
            f"{path.relative_to(WORKTREE_ROOT)} imports all resolve",
            tuple(missing), ())
    checks.assert_clean()


def test_the_instrument_rot_gate_still_catches_a_planted_dead_import(
        tmp_path):
    planted = tmp_path / "planted.py"
    planted.write_text("import numpy\nimport h3_module_that_never_existed\n")
    missing = [module for module, level, _lineno
               in _imported_modules(planted)
               if not _resolves(module, level, planted)]
    assert missing == ["h3_module_that_never_existed"]


def test_a_drivers_declared_extra_root_is_excused_only_for_that_driver():
    assert tuple(sorted(DRIVER_EXTRA_ROOTS)) == (
        "evidence_regen/clean_decode_e018b.py",)
    for key, (directories, reason) in DRIVER_EXTRA_ROOTS.items():
        assert reason, key
        assert directories, key
        driver = MEASURE_ROOT / key
        assert driver.is_file(), f"{key} is excused but is gone: drop its row"
        for directory in directories:
            assert (WORKTREE_ROOT / directory).is_dir(), (
                f"{key} is excused for {directory}, which does not exist")
        # Self-retiring: the row must be what makes at least one of the
        # driver's bare imports resolve -- held by a declared directory and
        # by none of the gate's ordinary roots, nor importable here.
        ordinary = (MEASURE_ROOT, driver.parent, *_study_dirs(driver))
        needed = []
        for module, level, _lineno in _imported_modules(driver):
            head = module.split(".")[0]
            if level or head in sys.builtin_module_names:
                continue
            if any(_root_holds(root, head) for root in ordinary):
                continue
            try:
                if importlib.util.find_spec(head) is not None:
                    continue
            except (ImportError, ValueError):
                pass
            if any(_root_holds(WORKTREE_ROOT / directory, head)
                   for directory in directories):
                needed.append(module)
        assert needed, (
            f"{key} imports nothing only its declared roots hold: drop its row")
        for module in needed:
            assert _resolves(module, 0, driver)
            # the declaration excuses no other driver
            assert not _resolves(module, 0,
                                 MEASURE_ROOT / "somewhere_else" / "driver.py")
            assert not _resolves(module, 0, driver.parent / "sibling.py")


@functools.cache
def _parsed(path: Path) -> ast.Module:
    # one parse per file per run (2026-11-24): a driver is read by its
    # import map and its attribute walk, a target by every driver it serves
    return ast.parse(path.read_text(), filename=str(path))


# An import that still resolves is not the same as a NAME that still
# resolves: `from holo.receiver.tests import conftest` survived the W6
# split of `conftest`, and `conftest._cache_key` did not.  The rot the
# gate above was written for arrives as an attribute, so the attribute
# is swept too.
@functools.cache
def _bound_module_targets(path: Path) -> dict[str, Path]:
    """Local name -> file, for each in-tree module a driver imports.
    Cached: the floor and the sweep both ask; neither mutates it."""
    targets: dict[str, Path] = {}
    for node in ast.walk(_parsed(path)):
        if isinstance(node, ast.ImportFrom) and node.level == 0:
            package = (node.module or "").split(".")
            for alias in node.names:
                candidate = WORKTREE_ROOT.joinpath(
                    "src", *package, f"{alias.name}.py")
                if candidate.is_file():
                    targets[alias.asname or alias.name] = candidate
        elif isinstance(node, ast.Import):
            for alias in node.names:
                candidate = WORKTREE_ROOT.joinpath(
                    "src", *alias.name.split(".")).with_suffix(".py")
                if candidate.is_file() and alias.asname:
                    targets[alias.asname] = candidate
    return targets


@functools.cache
def _module_level_names(path: Path) -> frozenset[str]:
    names: set[str] = set()
    for node in _parsed(path).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                             ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names.update(target.id for target in node.targets
                         if isinstance(target, ast.Name))
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name):
                names.add(node.target.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names.update(alias.asname or alias.name.split(".")[0]
                         for alias in node.names)
    return frozenset(names)


def _dead_attributes(path: Path) -> tuple[str, ...]:
    targets = _bound_module_targets(path)
    if not targets:
        return ()
    published = {name: _module_level_names(target)
                 for name, target in targets.items()}
    dead: set[str] = set()
    for node in ast.walk(_parsed(path)):
        if (isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id in published
                and node.attr not in published[node.value.id]):
            dead.add(f"line {node.lineno}: {node.value.id}.{node.attr}")
    return tuple(sorted(dead))


def test_every_name_the_instrument_drivers_read_off_an_in_tree_module_lives():
    _h3_support.skip_unless_slow_lane(
        "the measure/ attribute sweep (slow lane since the 2026-11-24 "
        "test diet, beside the production sweeps)")
    checks = _h3_support.Checks("instrument attribute rot")
    files = _measure_files()
    reached = {path: _bound_module_targets(path) for path in files}
    assert any(reached.values()), (
        "no measure/ driver imports an in-tree module by name: this sweep "
        "reads GREEN over nothing")
    for path in files:
        checks.equal(
            f"{path.relative_to(WORKTREE_ROOT)} attributes all resolve",
            _dead_attributes(path), ())
    checks.assert_clean()


def test_the_attribute_rot_gate_still_catches_a_planted_dead_attribute(
        tmp_path):
    planted = tmp_path / "planted.py"
    planted.write_text(
        "from holo.receiver.tests import conftest as c\n"
        "c._materialise\n"
        "c._name_that_conftest_never_published\n")
    assert _dead_attributes(planted) == (
        "line 3: c._name_that_conftest_never_published",)


def test_a_foreign_interpreter_import_is_excused_only_in_its_own_subtree():
    _h3_support.assert_measured(
        "foreign-interpreter imports",
        tuple(sorted(FOREIGN_INTERPRETER_IMPORTS)), ("mlx",))
    for name, (subtree, reason) in FOREIGN_INTERPRETER_IMPORTS.items():
        assert reason, name
        assert (MEASURE_ROOT / subtree).is_dir(), (
            f"{name} is excused for measure/{subtree}, which does not exist")
        assert _foreign_interpreter(
            name, MEASURE_ROOT / subtree / "driver.py")
        assert not _foreign_interpreter(
            name, MEASURE_ROOT / "somewhere_else" / "driver.py")
        assert not _foreign_interpreter(name, MEASURE_ROOT / "driver.py")
# --- the hand-built-pose gate ---------------------------------------
#
# Until 2026-11-14 `anchor.Affine`, one bare `tuple[float, ...]` alias,
# served TWO conventions half a cell apart: a `Placement.native_affine`
# must NOT carry the half cell (every consumer adds it), while the affine
# a `RegionWindow` carried and `anchor.pose_points` was handed MUST,
# because `pose_points` was a plain `M @ local + t`.  Nothing in the
# name or the type separated them, so copying either had even odds of
# being wrong — and THREE fixtures were found carrying the corner form
# on one day (2026-08-31), each reading every plane at a quarter of its
# contrast.  Today the window carries a `Pose` (`RegionWindow.pose`),
# whose origin carries the half cell for the same reason.
#
# The fix is unrepresentability, not a fourth guard: no fixture composes
# a pose by hand any more.  This gate keeps the deleted form deleted.
#
# SCOPE.  The `native_affine` convention is deliberately NOT covered:
# there the half cell is the consumer's to add, so a fixture that spells
# one is correct by construction (`measure/calibrate_stage_profile.py`
# and `measure/pava_benchmark.py` are the two, and their `-0.5` is the
# area-vs-index pixel convention, not a half cell).  What this gate bans
# is the POSE convention — the one that samples a raster.
#
# `lib/page_map`'s movers (`raster_points`, `raster_point_grid`,
# `page_axes`, `local_axes`) are NOT sinks and are deliberately absent
# from the table below: they take a 2x2 LINEAR part and a delta, never a
# six-term affine, so the half cell is not a thing they can carry.  The
# matrices they run on ride the `RegionWindow` the production composer
# built (`page_linear`, `rotation`), which POSE_CARRIERS already covers.
# `page_map.to_pixels` is different: it takes a `Pose`, whose origin
# does carry the half cell, and the table does not hold it (see the note
# on the table).
POSE_DOORS = (
    "`color_region.region_window(store, wid)` (production, from a store)",
    "`src/holo/receiver/tests/_h3_fixture_geometry.window_pose(row, placement)` "
    "(the same composer, from a Placement a fixture can build)")

#: callee name -> which argument is the pose affine.  Since 2026-11-14
#: the colour window carries a `Pose`, not a tuple of six:
#: `anchor.pose_points` is gone, so its entry guards only code that
#: brings it back, and `window_points` takes the `Pose`.  A hand-built
#: `Pose` with a computed origin is not caught by this table; the rule
#: for it is owed (src/holo/receiver/docs/MAPPING-PLAN.md, step 3b's record).
POSE_AFFINE_SINKS: dict[str, int] = {"pose_points": 0, "window_points": 1}

#: python's own name scopes, for resolving a pose affine's binding
SCOPE_NODES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda,
               ast.ClassDef, ast.Module)

#: hand-building one of these IS the defect: it is the object that
#: carries a pose into the sampler
POSE_CARRIERS = ("RegionWindow",)

#: every name either rule can fire on — the sweep's pre-filter
POSE_TRIGGERS = POSE_CARRIERS + tuple(POSE_AFFINE_SINKS)

#: FIREWALL_ALLOWLIST-style: file basename -> why it may still do this.
#: The claim this table makes is that a hand-built pose is a DEFECT
#: unless the geometry it carries is itself a recorded measurement.
POSE_GATE_ALLOWLIST: dict[str, str] = {
    "gt_bias.py":
        "replays e033's own recorded sheet-I page affine "
        "(`_sheet_i.tile_affine`) and displaces its translation by the "
        "MEASURED plane-common lock — recorded instrument truth, not "
        "composed geometry, so there is no production Placement to "
        "route through. Its corner handling was itself found and fixed "
        "by measurement (6e80ed8), which is the evidence this exemption "
        "rests on rather than an argument.",
}

PLANTED_CORNER_POSE = (
    "from holo.receiver.plugins import color_region, color_region_anchor as anchor\n"
    "PPC = 6\n"
    "MARGIN_PX = 24\n"
    "def region_windows(row, span, index, wy, wx, local, page_cells):\n"
    "    affine = (float(PPC), 0.0, float(MARGIN_PX + wy * span * PPC),\n"
    "              0.0, float(PPC), float(MARGIN_PX + wx * span * PPC))\n"
    "    return color_region.RegionWindow(\n"
    "        patch_ordinal=index, window_id=('cap', 0, index, (0, 0, 1, 1)),\n"
    "        page=0, local_cells_yx=local, page_cells_yx=page_cells,\n"
    "        scan_points_yx=anchor.pose_points(affine, local),\n"
    "        shape_yx_cells=(span, span), affine=affine,\n"
    "        pitch_px=float(PPC))\n")

PLANTED_COMPOSED_POSE = (
    "from holo.receiver.tests import _h3_fixture_geometry as geo\n"
    "def region_windows(row, placements):\n"
    "    return tuple(geo.window_pose(row, place) for place in placements)\n")

PLANTED_ALGEBRA_UNIT_TEST = (
    "import numpy as np\n"
    "from holo.receiver.plugins import color_region_anchor as anchor\n"
    "def test_pose_points_is_the_affine_applied():\n"
    "    affine = (6.0, 0.1, 30.0, -0.2, 6.05, 40.0)\n"
    "    cells = np.asarray([[0, 0], [7, 9]], np.int64)\n"
    "    assert anchor.pose_points(affine, cells).shape == (2, 2)\n"
    "    assert anchor.window_points((10, 12), affine).shape == (4, 2)\n")


def _callee_name(func: ast.expr) -> str:
    if isinstance(func, ast.Attribute):
        return func.attr
    return func.id if isinstance(func, ast.Name) else ""


def _scope_of(tree: ast.AST) -> dict[int, ast.AST]:
    """Each node's enclosing scope: a def, or the module itself.

    Name resolution has to be per-scope or the gate over-fires: one
    module holding both a fixture's computed affine and `pose_points`'
    own algebra tests would otherwise see the name `affine` bound to the
    fixture's tuple and flag the algebra.  Measured on the pre-fix
    `test_h3_plugins_color.py`: file-scoped resolution reported five
    sites where two are real.
    """
    owner: dict[int, ast.AST] = {id(tree): tree}

    def descend(node: ast.AST, scope: ast.AST) -> None:
        for child in ast.iter_child_nodes(node):
            owner[id(child)] = scope
            descend(child, child if isinstance(child, SCOPE_NODES)
                    else scope)

    descend(tree, tree)
    return owner


def _six_tuple_literals(tree: ast.AST, owner: dict[int, ast.AST],
                        ) -> dict[int, dict[str, list[ast.Tuple]]]:
    """Per scope, the names bound there to a 6-element tuple display."""
    bound: dict[int, dict[str, list[ast.Tuple]]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        value = node.value
        if not isinstance(value, ast.Tuple) or len(value.elts) != 6:
            continue
        scope = bound.setdefault(id(owner.get(id(node), tree)), {})
        for target in node.targets:
            if isinstance(target, ast.Name):
                scope.setdefault(target.id, []).append(value)
    return bound


def _affine_argument(call: ast.Call, index: int) -> ast.expr | None:
    for keyword in call.keywords:
        if keyword.arg == "affine":
            return keyword.value
    if len(call.args) > index:
        return call.args[index]
    return None


def _is_constant(node: ast.expr) -> bool:
    """A literal number, possibly negated or wrapped in `float(...)`."""
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.UnaryOp):
        return _is_constant(node.operand)
    if (isinstance(node, ast.Call) and _callee_name(node.func) == "float"
            and len(node.args) == 1 and not node.keywords):
        return _is_constant(node.args[0])
    return False


def _computed_translation(term: ast.Tuple) -> tuple[int, ...]:
    """Which of the affine's translation slots are page geometry.

    A pose affine's slots 2 and 5 are its pixel origin.  A LITERAL there
    is a unit test's datum — algebra over an arbitrary matrix, which is
    what `pose_points`' own tests do and must keep doing.  A COMPUTED
    one is a real page's geometry, and composing that is production's
    job, never a fixture's.
    """
    return tuple(slot for slot in (2, 5)
                 if not _is_constant(term.elts[slot]))


def _hand_built_pose_sites(path: Path) -> tuple[str, ...]:
    source = path.read_text()
    # Both rules fire only on a CALL to one of these, so a file whose
    # text does not contain the identifier cannot trip either — a strict
    # superset test, and it keeps the sweep a fast-lane cost: reading
    # ~200 files is cheap, parsing them all is not (measured 2.6 s
    # against 0.1 s).
    if not any(name in source for name in POSE_TRIGGERS):
        return ()
    return _hand_built_pose_sites_in(source, str(path))


def _hand_built_pose_sites_in(source: str, filename: str) -> tuple[str, ...]:
    tree = ast.parse(source, filename=filename)
    owner = _scope_of(tree)
    bound = _six_tuple_literals(tree, owner)
    module = bound.get(id(tree), {})
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _callee_name(node.func)
        if name in POSE_CARRIERS:
            found.append(
                (node.lineno,
                 f"line {node.lineno}: {name}(...) built by hand"))
            continue
        index = POSE_AFFINE_SINKS.get(name)
        if index is None:
            continue
        argument = _affine_argument(node, index)
        terms: list[ast.Tuple] = []
        if isinstance(argument, ast.Tuple) and len(argument.elts) == 6:
            terms.append(argument)
        elif isinstance(argument, ast.Name):
            local = bound.get(id(owner.get(id(node), tree)), {})
            terms.extend(local.get(argument.id, module.get(argument.id, ())))
        slots = sorted({slot for term in terms
                        for slot in _computed_translation(term)})
        if slots:
            found.append(
                (node.lineno,
                 f"line {node.lineno}: {name}(...) on a hand-built affine "
                 f"whose translation slots {slots} are computed"))
    return tuple(message for _lineno, message in sorted(found))


def _pose_gate_files() -> tuple[Path, ...]:
    # both of the receiver lane's test trees since 2026-11-27
    covered = tuple(sorted(_measure_files()
                           + _h3_support.lane_test_files()))
    assert len(covered) > 40, (
        f"the pose gate swept {len(covered)} files: a sweep that found "
        "nothing reads GREEN, so the sweep is part of the law")
    # the receiver lives under src/holo/receiver since the 2026-09-05 move
    assert {path.relative_to(WORKTREE_ROOT).parts[0]
            for path in covered} == {"src", "measure"}, (
        "the gate must see both the instruments and the suite")
    return covered


def test_the_pose_gate_allowlist_is_exactly_the_declared_table():
    _h3_support.assert_measured("hand-built-pose allowlist",
                               tuple(sorted(POSE_GATE_ALLOWLIST)),
                               ("gt_bias.py",))
    for name, reason in sorted(POSE_GATE_ALLOWLIST.items()):
        assert reason, name


def test_no_fixture_composes_a_window_pose_by_hand():
    """THE UNREPRESENTABILITY GATE for the corner half-cell family.

    `test_h3_plugins_sampling_geometry` proves the two PRODUCTION
    composers agree, and `test_h3_uplift_existence` pins one fixture's
    pose against its own raster.  Neither stops a NEW fixture from
    hand-rolling the wrong half, which is how the same defect reached
    three files in a day.  This one does: the form is banned outright,
    and the message names the doors that replace it.
    """
    checks = _h3_support.Checks("hand-built window poses")
    files = _pose_gate_files()
    assert files, "the pose gate found no fixture files to sweep"
    doors = " OR ".join(POSE_DOORS)
    for path in files:
        if path.name in POSE_GATE_ALLOWLIST:
            continue
        found = _hand_built_pose_sites(path)
        checks.check(
            f"{path.relative_to(WORKTREE_ROOT)} composes no pose by hand",
            not found,
            f"{list(found)} — a window pose comes from {doors}, never "
            f"from a tuple written here: `Affine` serves two conventions "
            f"half a cell apart and nothing in the type tells them apart")
    checks.assert_clean()


def test_the_pose_gate_pre_filter_names_every_rule_it_short_circuits():
    """The pre-filter is what keeps this in the fast lane, and it is
    also the one way to disarm the gate by accident: a third rule keyed
    on a name no trigger mentions would never be reached."""
    assert set(POSE_TRIGGERS) == set(POSE_CARRIERS) | set(POSE_AFFINE_SINKS)


def test_the_pose_gate_still_catches_a_planted_corner_affine():
    """The mutation test: the deleted form, planted verbatim.

    `PLANTED_CORNER_POSE` is the pre-2026-08-31 `region_windows` body —
    the exact code that shipped the defect in three files — so a gate
    that stopped seeing it would be worth nothing.
    """
    found = _hand_built_pose_sites_in(PLANTED_CORNER_POSE, "planted.py")
    assert len(found) == 2, found
    joined = "\n".join(found)
    assert "RegionWindow(...) built by hand" in joined, found
    assert "pose_points(...) on a hand-built affine" in joined, found
    assert "[2, 5] are computed" in joined, found


def test_the_pose_gate_passes_the_composed_form_and_the_algebra_tests():
    assert _hand_built_pose_sites_in(
        PLANTED_COMPOSED_POSE, "composed.py") == ()
    assert _hand_built_pose_sites_in(
        PLANTED_ALGEBRA_UNIT_TEST, "algebra.py") == (), (
        "an arbitrary CONSTANT affine is a unit test's datum, not a "
        "page's geometry: banning it would only push the algebra tests "
        "into a helper and buy nothing")


def test_the_pose_gate_resolves_affine_names_per_scope():
    """One module, both idioms: only the fixture's sites are reported.

    `test_h3_plugins_color.py` was exactly this module before the
    reroute — a computed fixture pose beside `pose_points`' own algebra
    tests, both binding the name `affine`.  File-scoped resolution
    reported five sites where two are real.
    """
    corner_lines = len(PLANTED_CORNER_POSE.splitlines())
    found = _hand_built_pose_sites_in(
        PLANTED_CORNER_POSE + "\n" + PLANTED_ALGEBRA_UNIT_TEST.replace(
            "import numpy as np\n", "").replace(
            "from holo.receiver.plugins import color_region_anchor as anchor\n", ""),
        "mixed.py")
    # file-scoped resolution reports four here: the algebra's own
    # `pose_points` and `window_points` inherit the fixture's binding
    assert len(found) == 2, found
    reported = tuple(int(message.split()[1].rstrip(":")) for message in found)
    assert max(reported) <= corner_lines, (found, corner_lines)


def _line_counts() -> tuple[tuple[Path, int], ...]:
    rows = []
    for path in _h3_support.source_files(
            HOLO3_ROOT, exclude_dirs=PRODUCTION_EXCLUDED_DIRS):
        rows.append((path, len(path.read_text().splitlines())))
    return tuple(sorted(rows, key=lambda row: -row[1]))


def test_no_production_module_has_grown_past_the_seam_signal():
    rows = _line_counts()
    assert len(rows) > 30, "the line-cap gate found almost no files"
    longest = ", ".join(
        f"{path.relative_to(WORKTREE_ROOT)}:{lines}"
        for path, lines in rows[:3])
    over = [(str(path.relative_to(WORKTREE_ROOT)), lines)
            for path, lines in rows if lines > LINE_CAP]
    assert over == [], (
        f"{over} exceed {LINE_CAP} lines: a line cap is a split-here "
        f"signal, never a budget to game (longest: {longest})")
