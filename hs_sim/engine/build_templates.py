"""In-process templates for deterministic content builders.

Building the complete local registry takes seconds, and test modules, hosts
and workers rebuild it many times in one process. A decorated builder runs
normally the first time; a private template copy is then retained and later
calls return independent clones of it:

* every mutable container and ordinary object is copied (aliases preserved);
* frozen records, tuples and functions whose whole subtree is immutable are
  shared, exactly as a fresh build shares no mutable material;
* functions whose closures reach copied objects (most card behaviours close
  over their registry) are rebuilt with cells bound to the copy.

The template is reused only while the build inputs are unchanged: identities
of every global of every loaded hs_sim module and of the standard-library
modules a builder reads through (pathlib, io, json, ...), the attributes of
classes defined there, the shallow contents of public hs_sim module-level
containers, and the size/modification time of every file the build opened.
Patching a register function, a data path or a class attribute (as many tests
do) therefore forces an ordinary fresh build. Re-applying the same patch
(a function re-created from one definition with the same defaults and closure
contents) counts as unchanged, so such a patched build is reused too. Unsupported objects disable the
template for that builder key. Set HS_SIM_BUILD_TEMPLATES=0 to disable it.
"""
from dataclasses import is_dataclass
from enum import Enum
from pathlib import PurePath
import functools
import gc
import os
import sys
import threading
import types

_ATOMIC = frozenset((str, int, float, bool, bytes, complex, type(None), range, slice))
_SHARED_KINDS = (type, types.ModuleType, types.BuiltinFunctionType, types.BuiltinMethodType,
                 types.MethodDescriptorType, types.WrapperDescriptorType, types.CodeType,
                 property, staticmethod, classmethod, PurePath, Enum)
_PROTOCOLS = ('__deepcopy__', '__copy__', '__setstate__', '__getnewargs__', '__getnewargs_ex__')
_LOCK = threading.RLock()
_TEMPLATES = {}
_LIMIT = 3
_EMPTY = object()
# Standard-library namespaces a builder reads through (tests patch e.g.
# Path.read_text to corrupt an input); their identities pin a template too.
_STDLIB = ('builtins', 'io', 'os', 'ntpath', 'posixpath', 'json', 'json.decoder', 'pathlib',
           'hashlib', 'copy', 'dataclasses', 'functools')
_READS = threading.local()
_HOOKED = False


def _audit(event, args):
    stack = getattr(_READS, 'stack', None)
    if stack and event == 'open' and args and isinstance(args[0], (str, os.PathLike)):
        try:
            path = os.path.abspath(os.fspath(args[0]))
        except (TypeError, ValueError):
            return
        # Imported source is pinned by module identity; only data matters here.
        if path.endswith(('.py', '.pyc')):
            return
        for files in stack:
            files.add(path)


def _record_reads():
    global _HOOKED
    if not _HOOKED:
        sys.addaudithook(_audit)
        _HOOKED = True
    files = set()
    stack = getattr(_READS, 'stack', None)
    if stack is None:
        stack = _READS.stack = []
    stack.append(files)
    return files


def _stop_reads(files):
    stack = _READS.stack
    if stack and stack[-1] is files:
        stack.pop()
    elif files in stack:
        stack.remove(files)


def _stat(path):
    try:
        info = os.stat(path)
    except OSError:
        return None
    return (info.st_mtime_ns, info.st_size)


# copyreg caches a class's slot names on first copy/pickle. The value is
# derived from the class's own __slots__ declarations, so it never changes
# what a builder computes.
_SLOTNAMES = '__slotnames__'


def _class_items(kind):
    return tuple(item for item in vars(kind).items() if item[0] != _SLOTNAMES)


def _equivalent_function(a, b):
    """Two function objects made by evaluating the same definition again.

    Tests re-create the same patch (e.g. ``patch(..., lambda r: None)``) on
    every call. Such functions share one code object, namespace, defaults and
    closure contents, so a builder calling either computes the same result.
    """
    if type(a) is not types.FunctionType or type(b) is not types.FunctionType:
        return False
    if (a.__code__ is not b.__code__ or a.__globals__ is not b.__globals__
            or a.__dict__ or b.__dict__):
        return False
    for x, y in ((a.__defaults__, b.__defaults__), (a.__kwdefaults__, b.__kwdefaults__)):
        if x is y:
            continue
        if type(x) is not type(y) or len(x) != len(y):
            return False
        pairs = zip(x, y) if type(x) is tuple else ((x[k], y.get(k, _EMPTY)) for k in x)
        if any(u is not v for u, v in pairs):
            return False
    cells_a, cells_b = a.__closure__ or (), b.__closure__ or ()
    return len(cells_a) == len(cells_b) and all(
        _cell(u) is _cell(v) for u, v in zip(cells_a, cells_b))


def _same(current, recorded):
    return current is recorded or _equivalent_function(current, recorded)


class _Unsupported(Exception):
    pass


def enabled():
    return os.environ.get('HS_SIM_BUILD_TEMPLATES', '1') != '0'


def _plain_class(kind):
    return (kind.__reduce_ex__ is object.__reduce_ex__ and kind.__reduce__ is object.__reduce__
            and getattr(kind, '__getstate__', object.__getstate__) is object.__getstate__
            and not any(hasattr(kind, name) for name in _PROTOCOLS)
            and not any('__slots__' in vars(base) for base in kind.__mro__ if base is not object))


def _frozen_record(kind):
    params = getattr(kind, '__dataclass_params__', None)
    return params is not None and params.frozen and is_dataclass(kind)


def _proxied(proxy):
    referents = [item for item in gc.get_referents(proxy) if type(item) is dict]
    if len(referents) != 1:
        raise _Unsupported('mappingproxy without a plain dict')
    return referents[0]


def _cell(cell):
    try:
        return cell.cell_contents
    except ValueError:
        return _EMPTY


class _Classifier:
    """Which template objects every clone may share (deeply immutable)."""
    def __init__(self):
        self.clean = {}
        self.mutable = set()

    def __call__(self, value):
        kind = type(value)
        if kind in _ATOMIC or value is _EMPTY or isinstance(value, _SHARED_KINDS):
            return True
        identity = id(value)
        known = self.clean.get(identity)
        if known is not None:
            return known[1]
        self.clean[identity] = (value, False)   # cycles are conservatively mutable
        if kind is tuple or kind is frozenset:
            result = all([self(child) for child in value])
        elif kind is types.FunctionType:
            # Visit every child even after a mutable closure has been found.
            # Otherwise defaults or attributes could leak into another build.
            closure = all([self(_cell(cell)) for cell in value.__closure__ or ()])
            defaults = self(value.__defaults__)
            keywords = self(value.__kwdefaults__)
            if vars(value):
                self(vars(value))
            if value.__annotations__:
                self(value.__annotations__)
            result = closure and defaults and keywords and not vars(value) and not value.__annotations__
        elif kind is types.MethodType:
            result = all([self(value.__func__), self(value.__self__)])
        elif kind is functools.partial:
            self(value.func)
            self(value.args)
            self(value.keywords)
            self(vars(value))
            result = False
        elif kind is dict:
            # Visit keys and values directly. Temporary items() tuples are
            # neither part of the graph nor useful to future clones.
            for key, child in value.items():
                self(key)
                self(child)
            result = False
        elif kind in (list, set):
            for child in value:
                self(child)
            result = False
        elif kind is types.MappingProxyType:
            # A read-only live view; clones must view their own copied mapping.
            self(_proxied(value))
            result = False
        elif _frozen_record(kind) and _plain_class(kind):
            result = all([self(child) for child in vars(value).values()])
        elif hasattr(value, '__dict__') and _plain_class(kind) and not isinstance(value, BaseException):
            for child in vars(value).values():
                self(child)
            result = False
        else:
            raise _Unsupported(f'{kind.__module__}.{kind.__qualname__}')
        self.clean[identity] = (value, result)
        if not result:
            self.mutable.add(identity)
        return result


def _clone(value, mutable, *, template_ids=None):
    """Copy mutable nodes and optionally record their identities in the copy.

    Every copied node is owned by the template. Holding that template keeps
    these identities live, without retaining the caller's original graph.
    """
    memo = {}
    cells = {}

    def copy(item):
        kind = type(item)
        if kind in _ATOMIC:
            return item
        identity = id(item)
        if identity not in mutable:
            return item
        done = memo.get(identity)
        if done is not None:
            return done[0]
        if kind is dict:
            result = {}
            memo[identity] = (result,)
            for key, child in item.items():
                result[copy(key)] = copy(child)
        elif kind is list:
            result = []
            memo[identity] = (result,)
            result.extend([copy(child) for child in item])
        elif kind is set:
            result = set()
            memo[identity] = (result,)
            result.update([copy(child) for child in item])
        elif kind is tuple or kind is frozenset:
            result = kind([copy(child) for child in item])
        elif kind is types.FunctionType:
            closure = item.__closure__ or ()
            # Install the function before filling cells that may point back
            # to it or be shared with another closure.
            for cell in closure:
                if id(cell) not in cells:
                    cells[id(cell)] = types.CellType()
            result = types.FunctionType(item.__code__, item.__globals__, item.__name__, None,
                                        tuple(cells[id(cell)] for cell in closure) or None)
            memo[identity] = (result,)
            for cell in closure:
                contents = _cell(cell)
                if contents is not _EMPTY:
                    cells[id(cell)].cell_contents = copy(contents)
            result.__defaults__ = copy(item.__defaults__)
            result.__kwdefaults__ = copy(item.__kwdefaults__)
            result.__qualname__, result.__module__ = item.__qualname__, item.__module__
            result.__doc__ = item.__doc__
            if item.__annotations__:
                result.__annotations__ = copy(item.__annotations__)
            if vars(item):
                result.__dict__ = copy(vars(item))
        elif kind is types.MethodType:
            result = types.MethodType(copy(item.__func__), copy(item.__self__))
        elif kind is functools.partial:
            result = functools.partial(item.func)
            memo[identity] = (result,)
            result.__setstate__((copy(item.func), copy(item.args), copy(item.keywords), copy(vars(item))))
        elif kind is types.MappingProxyType:
            result = types.MappingProxyType(copy(_proxied(item)))
        else:
            result = object.__new__(kind)
            memo[identity] = (result,)
            result.__dict__.update({name: copy(child) for name, child in vars(item).items()})
        # A tuple, method or mapping view may have been reconstructed by
        # following a cycle through its mutable owner.
        if identity in memo and memo[identity][0] is not result:
            return memo[identity][0]
        memo[identity] = (result,)
        if template_ids is not None:
            template_ids.add(id(result))
        return result

    try:
        return copy(value)
    finally:
        copy = None


def _module_name(name):
    return type(name) is str and (name == 'hs_sim' or name.startswith('hs_sim.') or name in _STDLIB)


class _Environment:
    """Identities a builder may read: hs_sim module globals and their classes."""
    def __init__(self, files=()):
        # Every file the build opened, with its size and modification time.
        self.files = tuple((path, _stat(path)) for path in sorted(files))
        modules, classes, containers = [], [], []
        for name, module in list(sys.modules.items()):
            if not _module_name(name) or type(module) is not types.ModuleType or name == __name__:
                continue
            namespace = vars(module)
            items = tuple(namespace.items())
            modules.append((name, module, namespace, items))
            for key, value in items:
                if type(value) is type and value.__module__ == name:
                    classes.append((value, _class_items(value)))
                elif name in _STDLIB:
                    continue
                elif type(key) is str and key.startswith('_'):
                    # Private module containers are lazily filled caches, not
                    # declarations; their identity above still pins them.
                    continue
                elif type(value) in (dict, list) and len(value) <= 100000:
                    containers.append((value, tuple(value.items()) if type(value) is dict else tuple(value)))
                elif type(value) is set and len(value) <= 100000:
                    containers.append((value, frozenset(id(v) for v in value)))
        self.modules, self.classes, self.containers = modules, classes, containers

    def matches(self):
        for path, stat in self.files:
            if _stat(path) != stat:
                return False
        loaded = sys.modules
        for name, module, namespace, items in self.modules:
            if loaded.get(name) is not module:
                return False
            get = namespace.get
            for key, value in items:
                current = get(key, _EMPTY)
                if current is not value and not _equivalent_function(current, value):
                    return False
            if len(namespace) != len(items):
                # Importing a submodule later binds it on its package; any
                # other new global may be read by a builder and is a change.
                recorded = {key for key, _ in items}
                if any(type(value) is not types.ModuleType
                       for key, value in list(namespace.items()) if key not in recorded):
                    return False
        for kind, items in self.classes:
            namespace = vars(kind)
            if len(namespace) - (_SLOTNAMES in namespace) != len(items):
                return False
            for key, value in items:
                if not _same(namespace.get(key, _EMPTY), value):
                    return False
        for owner, items in self.containers:
            if type(owner) is set:
                if len(owner) != len(items) or any(id(v) not in items for v in owner):
                    return False
                continue
            if len(owner) != len(items):
                return False
            current = owner.items() if type(owner) is dict else owner
            for a, b in zip(current, items):
                if a is not b and not (type(a) is tuple and len(a) == 2 and a[0] is b[0] and a[1] is b[1]):
                    return False
        return True


def templated(build):
    """Decorate a deterministic, argument-keyed content builder."""
    @functools.wraps(build)
    def wrapper(*args, **kwargs):
        if not enabled():
            return build(*args, **kwargs)
        try:
            key = (build, args, tuple(sorted(kwargs.items())))
            hash(key)
        except TypeError:
            return build(*args, **kwargs)
        with _LOCK:
            rows = _TEMPLATES.get(key)
            if rows == 'unsupported':
                return build(*args, **kwargs)
            for index, (environment, template, mutable) in enumerate(rows or ()):
                if environment.matches():
                    # A cache hit does not reopen files. Enclosing builders
                    # still depend on every input of the reused template.
                    for files in getattr(_READS, 'stack', ()):
                        files.update(path for path, _ in environment.files)
                    rows.insert(0, rows.pop(index))
                    return _clone(template, mutable)
        files = _record_reads()
        try:
            result = build(*args, **kwargs)
        finally:
            _stop_reads(files)
        with _LOCK:
            try:
                environment = _Environment(files)
                source = _Classifier()
                source(result)
                mutable = set()
                template = _clone(result, source.mutable, template_ids=mutable)
            except _Unsupported:
                _TEMPLATES[key] = 'unsupported'
                return result
            rows = _TEMPLATES.get(key)
            if not isinstance(rows, list):
                rows = _TEMPLATES[key] = []
            rows.insert(0, (environment, template, mutable))
            del rows[_LIMIT:]
        return result

    wrapper.__wrapped_build__ = build
    return wrapper


def clear():
    with _LOCK:
        _TEMPLATES.clear()
