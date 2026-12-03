"""Everything a job closure can reach without being called, and what of
the store's state it must not reach.

The contract of API.md ("jobs are pure functions over frozen
snapshots"): a job reads no store and no scheduler trace, and holds no
cell the engine thread writes after the pop.  `reach` walks a job the
way the reference graph runs, without calling anything: a function's
closure cells, defaults, keyword defaults and its own `__dict__` (where
`functools.wraps` puts `__wrapped__`); a bound method's function and
its `__self__` (a builtin one's and a method-wrapper's too:
`some_dict.get` and `some_dict.__len__` hold the dict); a
`functools.partial`'s function, arguments and keywords; the items of
tuples, lists, sets and frozensets, the keys and values of dicts and of
read-only mapping views (and the mapping a view wraps, which is what a
write would reach); the fields of dataclass instances and the
attributes of the receiver's own objects and of namespaces; the target
of a weak reference; the locals of a suspended generator's frame; an
array's `.base` (a read-only view of an array the engine writes is that
array) and the items of an object array.  Any other object is walked by
what the garbage collector says it refers to (`gc.get_referents`):
dict views, iterators, deques, `lru_cache` wrappers, memoryviews,
callable objects of other libraries.  A function's globals are NOT
walked, nor a frame's: they are the module, which reaches everything,
and a job reads a module-level name at call time, not at the pop
(`sched_trace.TRACE` is the one such name the contract names, and it is
held to by the job not carrying the trace object itself).

Every object met is one `Reached`, with the path it was first met by.
`truncated` names the paths cut by the depth bound: a walk that stopped
short proves nothing about what lies past it, so the test asks for
none.

`store_state` partitions what a store holds, by identity, for the test
to hold a job's walk against: the MUTABLE objects the store keeps
outside any fact (its containers at every depth, the writable arrays it
keeps bare, its non-frozen records), and the arrays its frozen facts and
records hold, at any depth.
"""
from __future__ import annotations

import dataclasses
import enum
import functools
import gc
import types
import weakref
from collections.abc import Iterator
from fractions import Fraction
from pathlib import PurePath

import numpy as np

#: Deep enough for the plans the rows carry (a job, its plan, the
#: records, their fields, the arrays): the deepest path the rows of
#: test_h3_job_reach reach is far inside it, and `truncated` says so.
MAX_DEPTH = 40

_LEAVES = (type(None), bool, int, float, complex, str, bytes, Fraction,
           PurePath, np.generic, np.dtype, range, slice, type,
           types.ModuleType, types.CodeType, enum.Enum,
           type(Ellipsis), type(NotImplemented))

#: What `store_state` never counts as the store's own mutable state:
#: callables (a module function in a dispatch table is shared with every
#: job that calls it), cells, and the immutable containers it walks
#: through.
_NOT_STATE = (types.FunctionType, types.MethodType,
              types.BuiltinFunctionType, types.MethodWrapperType,
              functools.partial, types.CellType, tuple, frozenset)


@dataclasses.dataclass(frozen=True)
class Reached:
    """One object a job can reach, and the path it was first met by."""
    path: str
    value: object


@dataclasses.dataclass
class Walk:
    reached: list[Reached]
    truncated: list[str]


def frozen_record(value: object) -> bool:
    """A frozen dataclass of the receiver: a fact a fold handed out, or a
    record made of facts, or the format's tables."""
    params = getattr(type(value), "__dataclass_params__", None)
    return (params is not None and params.frozen
            and type(value).__module__.startswith("holo."))


def _receiver_object(value: object) -> bool:
    return type(value).__module__.startswith("holo.")


def _children(value: object) -> Iterator[tuple[str, object]]:
    """The edges out of `value`, each with the step it adds to a path."""
    if isinstance(value, np.ndarray):
        if value.base is not None:
            yield ".base", value.base
        if value.dtype == object:
            for index, item in enumerate(value.ravel().tolist()):
                yield f"[{index}]", item
        return
    if isinstance(value, functools.partial):
        yield ".func", value.func
        for index, item in enumerate(value.args):
            yield f".args[{index}]", item
        for name, item in (value.keywords or {}).items():
            yield f".keywords[{name!r}]", item
        return
    if isinstance(value, types.FunctionType):
        code = value.__code__
        for name, cell in zip(code.co_freevars, value.__closure__ or ()):
            try:
                content = cell.cell_contents
            except ValueError:  # a cell not yet filled
                continue
            yield f"<{value.__qualname__}>.{name}", content
        for index, item in enumerate(value.__defaults__ or ()):
            yield f"<{value.__qualname__}>.defaults[{index}]", item
        for name, item in (value.__kwdefaults__ or {}).items():
            yield f"<{value.__qualname__}>.kwdefaults[{name!r}]", item
        for name, item in sorted(vars(value).items()):
            yield f"<{value.__qualname__}>.__dict__[{name!r}]", item
        return
    if isinstance(value, types.MethodType):
        yield ".__func__", value.__func__
        yield ".__self__", value.__self__
        return
    if isinstance(value, (types.BuiltinMethodType,
                          types.MethodWrapperType)):
        owner = value.__self__
        if owner is not None and not isinstance(owner, types.ModuleType):
            yield ".__self__", owner
        return
    if isinstance(value, types.CellType):
        try:
            yield ".cell_contents", value.cell_contents
        except ValueError:
            pass
        return
    if isinstance(value, weakref.ReferenceType):
        target = value()
        if target is not None:
            yield "()", target
        return
    if isinstance(value, (types.GeneratorType, types.CoroutineType,
                          types.AsyncGeneratorType)):
        frame = getattr(value, "gi_frame", None) or getattr(
            value, "cr_frame", None) or getattr(value, "ag_frame", None)
        if frame is not None:
            yield ".<frame>", frame
        return
    if isinstance(value, types.FrameType):
        for name, item in sorted(value.f_locals.items()):
            yield f".<local {name}>", item
        return
    if isinstance(value, (tuple, list)):
        for index, item in enumerate(value):
            yield f"[{index}]", item
        return
    if isinstance(value, (set, frozenset)):
        for index, item in enumerate(value):
            yield f"{{{index}}}", item
        return
    if isinstance(value, types.MappingProxyType):
        for wrapped in gc.get_referents(value):
            yield ".<wrapped>", wrapped
        return
    if isinstance(value, dict):
        for index, (key, item) in enumerate(value.items()):
            yield f".<key {index}>", key
            yield f"[{key!r}]", item
        return
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        named = {field.name for field in dataclasses.fields(value)}
        for name in sorted(named):
            yield f".{name}", getattr(value, name)
        for name, item in sorted(getattr(value, "__dict__", {}).items()):
            if name not in named:
                yield f".{name}", item
        return
    if isinstance(value, types.SimpleNamespace) or _receiver_object(value):
        for name, item in sorted(getattr(value, "__dict__", {}).items()):
            yield f".{name}", item
        for name in getattr(type(value), "__slots__", ()):
            if hasattr(value, name):
                yield f".{name}", getattr(value, name)
        return
    # anything else (dict views, iterators, deques, lru_cache wrappers,
    # memoryviews, other libraries' callables): what it refers to
    for index, item in enumerate(gc.get_referents(value)):
        if not isinstance(item, type):
            yield f".<referent {index}>", item


def reach(root: object, max_depth: int = MAX_DEPTH) -> Walk:
    """Every object `root` reaches (itself included), each once."""
    walk = Walk([], [])
    seen: set[int] = set()
    # (path, value, depth); depth first, so a path reads as the chain of
    # references it is
    stack: list[tuple[str, object, int]] = [("job", root, 0)]
    while stack:
        path, value, depth = stack.pop()
        if id(value) in seen:
            continue
        seen.add(id(value))
        walk.reached.append(Reached(path, value))
        if isinstance(value, _LEAVES):
            continue
        items = list(_children(value))
        if not items:
            continue
        if depth >= max_depth:
            walk.truncated.append(path)
            continue
        for step, item in reversed(items):
            stack.append((path + step, item, depth + 1))
    return walk


def _mutable(value: object) -> bool:
    """Can the engine thread write this object in place?"""
    if isinstance(value, _LEAVES) or isinstance(value, _NOT_STATE):
        return False
    if isinstance(value, np.ndarray):
        return bool(value.flags.writeable)
    if isinstance(value, types.MappingProxyType):
        return False
    return not frozen_record(value)


@dataclasses.dataclass
class StoreState:
    """By identity: `owned` the store's mutable state outside its facts
    (each with the path it was found by), `fact_arrays` every array its
    frozen facts and records hold."""
    owned: dict[int, str]
    fact_arrays: set[int]


def store_state(store: object) -> StoreState:
    """Walk everything the store holds (`vars(store)`), the store itself
    excluded.  A frozen record of the receiver is not entered for
    `owned`: it is a fact a fold handed out or a table built once, and
    what it holds is never written; nor is a read-only mapping view (the
    certificate table the store hands out wraps a copy of its own).  The
    arrays below those make `fact_arrays`.  Everything else the walk
    meets that can be written in place is `owned`: dicts, lists and sets
    at every depth, the writable arrays kept bare, the non-frozen records
    (bookmarks, place stages, boards)."""
    owned: dict[int, str] = {}
    fact_roots: list[object] = []
    seen: set[int] = {id(store)}
    stack: list[tuple[str, object]] = [
        (f"store.{name}", value)
        for name, value in sorted(vars(store).items(), reverse=True)]
    while stack:
        path, value = stack.pop()
        if id(value) in seen:
            continue
        seen.add(id(value))
        if isinstance(value, _LEAVES):
            continue
        if frozen_record(value) or isinstance(value,
                                              types.MappingProxyType):
            fact_roots.append(value)
            continue
        if _mutable(value):
            owned[id(value)] = path
        for step, item in reversed(list(_children(value))):
            stack.append((path + step, item))
    fact_arrays: set[int] = set()
    for root in fact_roots:
        for reached in reach(root).reached:
            if isinstance(reached.value, np.ndarray):
                fact_arrays.add(id(reached.value))
    return StoreState(owned, fact_arrays)
