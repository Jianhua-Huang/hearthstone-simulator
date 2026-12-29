"""Detached runtime copies without pickle reconstruction for native records.

The default memo belongs to one copy, exactly as with copy.deepcopy. Private
native captures may explicitly reuse deeply immutable records within one
resolution. Mutable state, extension objects, slots and custom copy/reduction
hooks retain detached copies; no game result or wire payload is cached here.
"""
from copy import deepcopy as _deepcopy
from copyreg import dispatch_table
from dataclasses import is_dataclass
from enum import Enum, EnumMeta
from types import ModuleType
import sys
import weakref


_ATOMIC = frozenset((str, int, float, bool, bytes, type(None)))
_MISSING = object()
_INSTANCE_PROTOCOLS = frozenset(('__deepcopy__', '__reduce__', '__reduce_ex__',
                               '__getstate__', '__setstate__', '__getnewargs__', '__getnewargs_ex__'))


def native_callback(handler):
    """A planner defined in a loaded engine/card module, not a claimed label."""
    from types import FunctionType
    if type(handler) is not FunctionType or type(handler.__module__) is not str:
        return False
    module = handler.__module__
    owner = sys.modules.get(module)
    return (module.startswith(('hs_sim.engine.', 'hs_sim.cards.')) and
            type(owner) is ModuleType and handler.__globals__ is vars(owner))


def _ordinary_record(kind):
    if type(kind) is not type or type(kind.__module__) is not str:
        return False
    owner = sys.modules.get(kind.__module__)
    return (type(owner) is ModuleType and kind.__module__.startswith('hs_sim.engine.')
            and vars(owner).get(kind.__name__) is kind and is_dataclass(kind)
            and kind.__new__ is object.__new__
            and kind.__getattribute__ is object.__getattribute__
            and kind.__reduce__ is object.__reduce__
            and kind.__reduce_ex__ is object.__reduce_ex__
            and getattr(kind, '__getstate__', None) is object.__getstate__
            and not any(hasattr(kind, name) for name in
                        ('__deepcopy__', '__setstate__', '__getnewargs__', '__getnewargs_ex__'))
            and not any('__slots__' in vars(base) for base in kind.__mro__)
            and kind not in dispatch_table)


def _copy_kind(kind):
    if (type(kind) is EnumMeta and kind.__getattribute__ is object.__getattribute__
            and getattr(kind, '__deepcopy__', None) is Enum.__deepcopy__):
        return 'enum'
    return 'record' if _ordinary_record(kind) else 'extension'


class ImmutableRecords:
    """One native resolution's bounded cache of deeply immutable records.

    Mutable containers and extension objects never qualify. Frozen native
    records qualify only when every actual attribute is immutable too; a
    frozen wrapper around a list or a state is still copied normally.
    """
    def __init__(self, limit=8192):
        self._entries = {}
        self._kinds = {}
        self.limit = limit

    def contains(self, value):
        kind = type(value)
        if kind in _ATOMIC:
            return True
        # Wire field pairs and scalar vectors need no retained entry. Otherwise
        # thousands of tiny tuples exhaust the bound before expensive history
        # records can be considered, making every later capture copy them again.
        if kind is tuple and all(type(child) in _ATOMIC for child in value):
            return True
        identity = id(value)
        cached = self._entries.get(identity)
        if cached is not None:
            return cached[1]
        if len(self._entries) >= self.limit:
            return False
        # Retain the object against ID reuse; False also breaks cycles.
        self._entries[identity] = (value, False)
        if kind is tuple:
            immutable = all(self.contains(child) for child in value)
        else:
            native = self._kinds.get(kind)
            if native is None:
                native = self._kinds[kind] = _copy_kind(kind)
            immutable = (native == 'enum' and '__deepcopy__' not in vars(value) or
                native == 'record' and kind.__dataclass_params__.frozen and
                not _INSTANCE_PROTOCOLS.intersection(vars(value)) and
                all(self.contains(child) for child in vars(value).values()))
        self._entries[identity] = (value, immutable)
        return immutable



class SharedImmutableRecords:
    """Release-only, process-wide verdicts for deeply immutable native records.

    Frozen engine records are only rewritten inside their own __post_init__,
    so a record once proven deeply immutable stays so for its lifetime. The
    verdict is keyed by identity and bound to a weak reference: the entry is
    removed when the record dies, so a reused ID can never inherit it. Only
    verdicts are retained, never copies, game results or mutable state.
    Containers are checked in a scope-local memo. Keeping a tuple alive
    globally could keep its entire captured match alive through one child.
    Debug and external callbacks never use this cache.
    """
    def __init__(self):
        self._records = {}
        self._kinds = {}

    def _drop(self, identity, reference):
        entry = self._records.get(identity)
        if entry is not None and entry[0] is reference:
            del self._records[identity]

    def scope(self):
        return _SharedScope(self)


class _SharedScope:
    __slots__ = ('_shared', '_records', '_kinds', '_containers')

    def __init__(self, shared):
        self._shared = shared
        self._records = shared._records
        self._kinds = shared._kinds
        self._containers = {}

    def contains(self, value):
        kind = type(value)
        if kind in _ATOMIC:
            return True
        identity = id(value)
        if kind is tuple or kind is frozenset:
            if kind is tuple and all(type(child) in _ATOMIC for child in value):
                return True
            cached = self._containers.get(identity)
            if cached is not None:
                return cached[1]
            self._containers[identity] = (value, False)
            immutable = all(self.contains(child) for child in value)
            self._containers[identity] = (value, immutable)
            return immutable
        entry = self._records.get(identity)
        if entry is not None:
            if entry[0]() is value:
                return entry[1]
            # Dead referent whose callback has not run yet: never reuse it.
            del self._records[identity]
        native = self._kinds.get(kind)
        if native is None:
            native = _copy_kind(kind)
            if native == 'record':
                self._kinds[kind] = native
        if native == 'enum':
            return '__deepcopy__' not in vars(value)
        if native != 'record' or not kind.__dataclass_params__.frozen:
            return False
        try:
            reference = weakref.ref(value, lambda ref, i=identity, s=self._shared: s._drop(i, ref))
        except TypeError:
            return False
        # False first also breaks any cycle built by __post_init__ rewrites.
        self._records[identity] = (reference, False)
        attributes = vars(value)
        immutable = (not _INSTANCE_PROTOCOLS.intersection(attributes) and
                     all(self.contains(child) for child in attributes.values()))
        self._records[identity] = (reference, immutable)
        return immutable


SHARED_IMMUTABLE_RECORDS = SharedImmutableRecords()


def release_copy(value):
    """Release transaction/proof copy: mutable state independent, proven
    deeply immutable native records shared by identity."""
    return deepcopy(value, _immutable=SHARED_IMMUTABLE_RECORDS.scope())

def deepcopy(value, *, _immutable=None):
    """Copy native runtime graphs; keep Python's fallback and alias semantics.

    Inside a release native query/resolution scope (audit off) whose
    mechanics and registry callbacks are all native, proven deeply immutable
    native records are shared instead of rebuilt; every mutable container and
    record is still independent. Debug, standalone calls and registries with
    extension callbacks copy everything.
    """
    if _immutable is None:
        from .runtime_queries import share_immutable_records
        if share_immutable_records():
            _immutable = SHARED_IMMUTABLE_RECORDS.scope()
    memo = {}
    ordinary = {}
    atomic_tuples = {}
    shared_records = getattr(_immutable, '_records', None) if type(_immutable) is _SharedScope else None

    def copy(item):
        kind = type(item)
        if kind in _ATOMIC:
            return item
        identity = id(item)
        previous = memo.get(identity, _MISSING)
        if previous is not _MISSING:
            return previous
        # Python deepcopy already keeps wholly atomic tuples by identity.
        # RNG states and immutable history fields need no temporary child list.
        if kind is tuple:
            if identity in atomic_tuples:
                return item
            if not item or all(type(child) in _ATOMIC for child in item):
                # Separate from the public deepcopy memo: extension hooks must
                # retain their original memo visibility/override semantics.
                atomic_tuples[identity] = item
                return item
        if kind is dict:
            result = {}
            memo[identity] = result
            for key, child in item.items():
                # deepcopy evaluates the value before the key; extension hooks
                # can observe this order and may refer back to this dictionary.
                copied = child if type(child) in _ATOMIC else copy(child)
                result[key if type(key) in _ATOMIC else copy(key)] = copied
        elif kind is set and kind not in dispatch_table:
            # Keyword sets are common on every captured entity. copy.deepcopy
            # rebuilds a set from a copied list of its elements in iteration
            # order; build it the same way without the reduce machinery. The
            # new set participates in the memo so aliases remain local.
            if not item:
                result = set()
                memo[identity] = result
            else:
                result = set([child if type(child) in _ATOMIC else copy(child) for child in item])
                if identity in memo:
                    return memo[identity]
        elif kind is list:
            result = []
            memo[identity] = result
            if shared_records is None:
                result.extend(child if type(child) in _ATOMIC else copy(child) for child in item)
            else:
                # Append-only history rows are already proven deeply immutable:
                # share them without a recursive call. Anything else (new rows,
                # mutable children, extensions) takes the ordinary copy path.
                append = result.append
                for child in item:
                    if type(child) in _ATOMIC:
                        append(child)
                        continue
                    entry = shared_records.get(id(child))
                    append(child if entry is not None and entry[1] and entry[0]() is child else copy(child))
        elif kind is frozenset and _immutable is not None and _immutable.contains(item):
            return item
        elif kind is tuple:
            if _immutable is not None and _immutable.contains(item):
                return item
            children = [child if type(child) in _ATOMIC else copy(child) for child in item]
            # A tuple may reach itself through a list. The recursive copy has
            # already supplied the canonical tuple in that case.
            if identity in memo:
                return memo[identity]
            result = item if all(a is b for a, b in zip(item, children)) else tuple(children)
        else:
            native = ordinary.get(kind)
            if native is None:
                native = ordinary[kind] = _copy_kind(kind)
            if native == 'enum' and '__deepcopy__' not in vars(item):
                return item
            if native == 'record' and _immutable is not None and _immutable.contains(item):
                return item
            if native == 'record' and not _INSTANCE_PROTOCOLS.intersection(vars(item)):
                result = object.__new__(kind)
                memo[identity] = result
                result.__dict__.update(copy(vars(item)))
            else:
                # An extension can change a later class's copy hooks. Never
                # retain a native-class decision across extension execution.
                ordinary.clear()
                result = _deepcopy(item, memo)
                ordinary.clear()
        if result is not item:
            memo[identity] = result
            # Match deepcopy's keep-alive convention for temporary objects
            # created by extension hooks sharing this memo.
            memo.setdefault(id(memo), []).append(item)
        return result

    try:
        return copy(value)
    finally:
        # The recursive closure otherwise keeps its whole memo and both state
        # graphs alive until cyclic GC. Release them at this copy's boundary.
        copy = None
