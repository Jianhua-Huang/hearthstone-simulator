"""Synchronous native query scope; never caches live rules or game outcomes."""
from contextlib import contextmanager
from contextvars import ContextVar

_current = ContextVar('native_rule_queries', default=None)


@contextmanager
def query_materials(game):
    from .registry import Registry
    from .assembly_materials import candidate_materials
    registry = game.registry
    native = (type(registry) is Registry and registry._frozen and
              registry._identity_guard is not None)
    previous = _current.get()
    audit = getattr(game, 'runtime_audits', True) or not native
    mechanics = getattr(game, 'mechanics', None)
    if previous is not None and previous[0] is registry:
        audit = audit or previous[1]
        # A nested query for another match with different mechanics must not
        # inherit the outer scope's permission to share immutable records.
        if audit == previous[1] and (audit or not previous[3] or previous[4] is mechanics):
            yield
            return
    token = _current.set((registry, audit, {}, not audit and _share_immutable(game, registry), mechanics))
    try:
        with candidate_materials(registry, audit=audit):
            yield
    finally:
        _current.reset(token)


def _share_immutable(game, registry):
    """Release may share proven deeply immutable native records in every copy
    made inside this scope only when no extension code can receive them: all
    mechanics handlers and every callable in the frozen registry inventory
    are native engine/card functions. Otherwise the explicit native-only
    capture paths keep their original behaviour."""
    from .continuations import native_work_ownership
    mechanics = getattr(game, 'mechanics', None)
    if mechanics is None or not native_work_ownership(mechanics):
        return False
    guard = registry._identity_guard
    cached = getattr(guard, '_native_callbacks', None)
    if cached is None:
        cached = guard._native_callbacks = _native_inventory_callbacks(guard)
    return cached


def _native_inventory_callbacks(guard):
    from types import BuiltinFunctionType, FunctionType, MethodType
    from .runtime_copy import native_callback
    callables = (FunctionType, BuiltinFunctionType, MethodType)
    values = [v for _, v in guard.roots]
    values.extend(v for _, items in guard.dicts for pair in items for v in pair)
    values.extend(v for _, items in guard.lists for v in items)
    values.extend(v for _, items in guard.sets for v in items)
    values.extend(v for _, _, items in guard.records for v in items)
    return all(native_callback(v) for v in values if type(v) in callables)


def share_immutable_records():
    """True inside a release native scope that may share immutable records."""
    active = _current.get()
    return active is not None and not active[1] and active[3]


def audit_query_inputs(registry):
    """Standalone callers and explicit validators retain full input audits."""
    active = _current.get()
    return active is None or active[0] is not registry or active[1]


def decode_immutable_payload(value, decode):
    """Reuse a strict pure decoder during one native release operation only.

    Keys retain the actual input, never equality/hash aliases (True versus 1).
    Only ordinary immutable wire tuples qualify. No live state, failed decode,
    external object or mutable container is memoized; debug decodes normally.
    The decoder's returned native frozen record is private and read only.
    """
    active = _current.get()
    if active is None or active[1]:
        return decode(value)
    cache = active[2]
    key = (decode, id(value))
    entry = cache.get(key)
    if entry is not None:
        return entry[1]
    result = decode(value)
    if len(cache) < 1024 and _immutable_wire(value):
        cache[key] = (value, result)
    return result


def _immutable_wire(value):
    kind = type(value)
    return kind in (str, int, bool, type(None)) or (
        kind is tuple and all(_immutable_wire(child) for child in value))
