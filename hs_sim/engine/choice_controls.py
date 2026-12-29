"""Scan choice payloads for private work without rewalking shared captures."""
from dataclasses import fields, is_dataclass
from enum import Enum, EnumMeta

from .model import GameState
from .registry_identity import _engine_kind


def check_tree(root, check, *, depth_error=None, skip_states=False, include_maps=True):
    """Remember completed native subtrees only within this synchronous read.

    A path reaching a shared node at greater depth still has to pass the depth
    limit. A foreign class or container may run hooks, so stop reusing visits
    for the rest of that scan. No input, event or game decision is cached.
    """
    visited = {}
    names = {}
    reusable = True

    def visit(value, depth):
        nonlocal reusable
        if depth_error is not None and depth > 64:
            raise ValueError(depth_error)
        kind = type(value)
        if value is None or kind is str or kind is int or kind is bool or kind is float or kind is bytes:
            return
        # Exact keyword sets were leaves in all three original traversals.
        if kind is set or kind is frozenset:
            return
        if skip_states and kind is GameState:
            return
        if type(kind) is EnumMeta and isinstance(value, Enum) and not is_dataclass(value):
            if not _engine_kind(kind):
                reusable = False
            return
        if reusable:
            prior = visited.get(id(value))
            if prior is not None and (depth_error is None or prior >= depth):
                return
        check(value)
        if kind is tuple or kind is list:
            children = value
        elif kind is dict:
            if not include_maps:
                return
            children = value.values()
        elif include_maps and isinstance(value, (tuple, list, dict)):
            reusable = False
            children = value.values() if isinstance(value, dict) else value
        else:
            keys = names.get(kind) if reusable and type(kind) is type else None
            if keys is None:
                if type(kind) is not type or not _engine_kind(kind) or isinstance(value, type):
                    reusable = False
                if not is_dataclass(value) or (include_maps and isinstance(value, type)):
                    return
                keys = tuple(f.name for f in fields(value))
                if reusable:
                    names[kind] = keys
            children = (getattr(value, name) for name in keys)
        for child in children:
            visit(child, depth + 1)
        if reusable:
            visited[id(value)] = depth

    try:
        visit(root, 0)
    finally:
        visit = None
