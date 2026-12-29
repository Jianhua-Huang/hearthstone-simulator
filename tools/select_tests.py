"""Select the test modules affected by a change, from a recorded impact map.

Record a map once per baseline with a full (or broad) run:
  python -B -X utf8 tools/run_tests.py --workers 8 --impact --output outputs/NEW
Then select and run the affected modules for the working tree (or a range):
  python -B -X utf8 tools/select_tests.py --map outputs/NEW/impact-map.json
  python -B -X utf8 tools/select_tests.py --map ... --base master --run --output outputs/NEW2

A changed line inside a function selects modules that executed that function
(or code nested in it). Changes outside functions, functions the map has not
seen, and unknown files fall back conservatively to every module that executed
any code of that file. Changed data files select modules that opened them;
changed test modules select themselves. A stale map can miss renamed or new
call paths: refresh it after large changes and keep stage-wide full runs.
"""
from pathlib import Path
import argparse
import ast
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True,
                          encoding='utf-8', errors='replace', check=True).stdout


def spans(source):
    """(start, end, qualname) of every def/class, innermost last."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None
    rows = []

    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = prefix + child.name
                start = min([child.lineno, *(d.lineno for d in child.decorator_list)])
                rows.append((start, child.end_lineno, name))
                inner = name + ('.<locals>.' if not isinstance(child, ast.ClassDef) else '.')
                visit(child, inner)
            else:
                visit(child, prefix)
    visit(tree, '')
    return rows


def owner(rows, line):
    best = None
    for start, end, name in rows:
        if start <= line <= end and (best is None or start >= best[0]):
            best = (start, end, name)
    return None if best is None else best[2]


def changed(base):
    """{path: (old_lines, new_lines)} for the diff of base against the working tree."""
    diff = git('diff', '--unified=0', '--no-color', base, '--')
    untracked = git('ls-files', '--others', '--exclude-standard').splitlines()
    result, path = {}, None
    for line in diff.splitlines():
        if line.startswith('+++ '):
            target = line[4:]
            path = None if target == '/dev/null' else target[2:]
            if path is not None:
                result.setdefault(path, (set(), set()))
        elif line.startswith('--- ') and line[4:] != '/dev/null':
            source = line[6:]
            result.setdefault(source, (set(), set()))
            path = source
        elif line.startswith('@@') and path is not None:
            m = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', line)
            a, b, c, d = int(m[1]), int(m[2] or 1), int(m[3]), int(m[4] or 1)
            old, new = result[path]
            old.update(range(a, a + max(b, 1)))
            new.update(range(c, c + max(d, 1)))
    for path in untracked:
        result.setdefault(path, (set(), {0}))
    return result


def select(impact, changes, base):
    modules = impact['modules']
    by_file, by_function, by_data = {}, {}, {}
    for module, row in modules.items():
        for path, qualname in row['functions']:
            by_file.setdefault(path, set()).add(module)
            by_function.setdefault((path, qualname), set()).add(module)
        for path in row['data']:
            by_data.setdefault(path, set()).add(module)
    chosen, reasons = set(), []

    def take(found, why):
        chosen.update(found)
        reasons.append((why, len(found)))

    for path, (old_lines, new_lines) in sorted(changes.items()):
        name = Path(path).name
        test_module = path.startswith('tests/') and name.startswith('test_') and name.endswith('.py')
        if test_module:
            take({name[:-3]}, f'{path}: changed test module')
        if path.startswith('data/'):
            take(by_data.get(path, set()), f'{path}: data read')
            continue
        if not path.endswith('.py'):
            continue
        if path not in by_file:
            # Unrecorded file: new, or never executed by any recorded module.
            if not test_module:
                take(set(), f'{path}: not in impact map (new or unexecuted)')
            continue
        try:
            old_source = git('show', f'{base}:{path}')
        except subprocess.CalledProcessError:
            old_source = ''
        new_file = ROOT / path
        new_source = new_file.read_text(encoding='utf-8') if new_file.exists() else ''
        names, broad = set(), False
        for source, lines in ((old_source, old_lines), (new_source, new_lines)):
            rows = spans(source) if source else []
            if rows is None:
                broad = True
                continue
            for line in lines:
                qualname = owner(rows, line) if line else None
                if qualname is None:
                    broad = broad or bool(line)
                else:
                    names.add(qualname)
        if broad:
            take(by_file[path], f'{path}: module-level change')
            continue
        for qualname in sorted(names):
            found = set()
            for (file, recorded), users in by_function.items():
                if file == path and (recorded == qualname or recorded.startswith(qualname + '.')):
                    found |= users
            if found:
                take(found, f'{path}:{qualname}')
            else:
                take(by_file[path], f'{path}:{qualname} unseen; whole file')
    return sorted(chosen), reasons


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--map', type=Path, required=True)
    parser.add_argument('--base', default='HEAD', help='Git revision to diff against (default: HEAD)')
    parser.add_argument('--run', action='store_true', help='Run the selected modules with tools/run_tests.py')
    parser.add_argument('--output', type=Path, help='New output directory for --run')
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()
    impact = json.loads(args.map.read_text(encoding='utf-8'))
    chosen, reasons = select(impact, changed(args.base), args.base)
    for why, count in reasons:
        print(f'{count:5d}  {why}', file=sys.stderr)
    print(f'selected {len(chosen)} of {len(impact["modules"])} recorded modules', file=sys.stderr)
    print(' '.join(chosen))
    if args.run:
        if not chosen:
            return 0
        if args.output is None:
            parser.error('--run requires --output')
        command = [sys.executable, '-B', '-X', 'utf8', str(ROOT / 'tools/run_tests.py'),
                   '--workers', str(min(args.workers, max(1, len(chosen)))), '--keep-going',
                   '--output', str(args.output), *chosen]
        return subprocess.call(command, cwd=ROOT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
