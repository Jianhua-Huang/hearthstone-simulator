"""Process-wide memo for context-free work on immutable registry records.

Registry validation, fingerprints and identity guards repeat the same
per-record work for every registry a process builds or restores, although
template clones and test registries share the very same frozen definition
objects. A record qualifies when its subtree holds only atomic values, tuples,
frozensets, hs_sim.engine enums and frozen hs_sim.engine dataclasses (the
identity guard's own vocabulary, without mutable containers).

Each entry keeps the record (so its id is not reused) and the field values of
every record in its subtree. A lookup re-reads those fields and compares them
by identity, so a nested record changed in place (object.__setattr__) or an
equal value of another type (True for 1) is recomputed like a new record.

Every memo belongs to one module environment, the build templates' pin:
identities of all hs_sim module globals, the attributes of their classes and
the shallow contents of public module containers. Patching a validator, a
constant, __post_init__ or a class therefore selects a fresh memo. Set
HS_SIM_RECORD_MEMO=0 to disable.
"""
from dataclasses import fields, is_dataclass
from enum import Enum, EnumMeta
from operator import attrgetter, is_
import os
import threading

from . import build_templates as _templates
from .registry_identity import _ATOMIC, _engine_kind

_LOCK = threading.RLock()
_LIMIT = 3          # environments kept (e.g. inside and outside a patch)
_MAX_RECORDS = 300_000
_SCOPES = []        # newest first: (environment, scope)
_MISSING = object()
_UNSUPPORTED = object()


def enabled():
    return os.environ.get('HS_SIM_RECORD_MEMO', '1') != '0'


class Subtree:
    """Every record reachable from one root, with its field values."""
    __slots__ = ('records', 'enums')

    def __init__(self, records, enums):
        self.records = records      # tuple of (record, kind, items)
        self.enums = enums          # tuple of enum classes

    def unchanged(self, readers):
        for record, kind, items in self.records:
            if type(record) is not kind:
                return False
            current = readers[kind][1](record)
            if len(current) != len(items) or not all(map(is_, current, items)):
                return False
        return True


class Scope:
    """Results of context-free checks, valid for one module environment."""
    __slots__ = ('_entries', '_readers', '_kinds', '_atomic')

    def __init__(self):
        self._entries = {}      # id(record) -> [record, Subtree|_UNSUPPORTED, {table: value}]
        self._readers = {}      # kind -> (names, reader)
        self._kinds = {}        # kind -> memoizable record or enum kind
        self._atomic = frozenset(_ATOMIC)

    def _supported(self, kind):
        # Module bindings are pinned by the environment, so this is stable.
        known = self._kinds.get(kind)
        if known is None:
            if type(kind) is EnumMeta:
                known = issubclass(kind, Enum) and _engine_kind(kind)
            else:
                known = (type(kind) is type and _engine_kind(kind) and is_dataclass(kind)
                         and kind.__dataclass_params__.frozen)
            self._kinds[kind] = known
        return known

    def schema(self, kind):
        row = self._readers.get(kind)
        if row is None:
            declared = fields(kind)
            names = tuple(f.name for f in declared)
            get = attrgetter(*names) if names else None
            reader = ((lambda value: ()) if not names else get if len(names) > 1
                      else (lambda value, get=get: (get(value),)))
            row = self._readers[kind] = (names, reader, declared)
        return row

    def schemas_unchanged(self):
        # Field objects can be edited in place without rebinding anything the
        # environment pins (e.g. renaming a Field); readers would then be stale.
        for kind, (names, reader, declared) in self._readers.items():
            current = fields(kind)
            if (len(current) != len(declared) or not all(map(is_, current, declared))
                    or tuple(f.name for f in current) != names):
                return False
        return True

    def _walk(self, root):
        records, enums, seen, pending = [], {}, set(), [root]
        atomic = self._atomic
        while pending:
            value = pending.pop()
            kind = type(value)
            if kind in atomic:
                continue
            if kind is tuple or kind is frozenset:
                pending.extend(value)
                continue
            if not self._supported(kind):
                return _UNSUPPORTED
            if type(kind) is EnumMeta:
                enums[id(kind)] = kind
                continue
            if id(value) in seen:
                continue
            seen.add(id(value))
            items = self.schema(kind)[1](value)
            records.append((value, kind, items))
            pending.extend(items)
        return Subtree(tuple(records), tuple(enums.values()))

    def _entry(self, record):
        """The verified entry for record, recomputing a changed subtree."""
        entry = self._entries.get(id(record))
        if entry is not None and entry[0] is record:
            subtree = entry[1]
            if subtree is _UNSUPPORTED or subtree.unchanged(self._readers):
                return entry
        with _LOCK:
            if len(self._entries) > _MAX_RECORDS:
                self._entries.clear()
            entry = self._entries[id(record)] = [record, self._walk(record), {}]
        return entry

    def subtree(self, record):
        """Verified Subtree of record, or None when it is not memoizable."""
        subtree = self._entry(record)[1]
        return None if subtree is _UNSUPPORTED else subtree

    def get(self, table, record):
        entry = self._entry(record)
        if entry[1] is _UNSUPPORTED:
            return _MISSING
        return entry[2].get(table, _MISSING)

    def has(self, table, record):
        return self.get(table, record) is not _MISSING

    def put(self, table, record, value):
        entry = self._entry(record)
        if entry[1] is not _UNSUPPORTED:
            entry[2][table] = value
        return value


# Checking the environment costs a few milliseconds; below this many card
# definitions the plain per-record work is cheaper than the memo.
MIN_RECORDS = 256


def scope(size=None):
    """The memo for the current module environment, or None when disabled.

    size: number of records the caller will process; small inventories skip
    the memo entirely.
    """
    if not enabled() or not _templates.enabled() or (size is not None and size < MIN_RECORDS):
        return None
    with _LOCK:
        for index, (environment, memo) in enumerate(_SCOPES):
            if environment.matches():
                if not memo.schemas_unchanged():
                    memo = Scope()
                    _SCOPES[index] = (environment, memo)
                _SCOPES.insert(0, _SCOPES.pop(index))
                return memo
        memo = Scope()
        _SCOPES.insert(0, (_templates._Environment(()), memo))
        del _SCOPES[_LIMIT:]
        return memo


def missing(value):
    return value is _MISSING


def clear():
    with _LOCK:
        _SCOPES.clear()