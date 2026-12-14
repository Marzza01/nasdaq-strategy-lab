#!/usr/bin/env python3
"""Read-only shortlist of root unittest suites; never authorizes relocation."""
import argparse
import ast
import csv
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

MAP = 'docs/architecture/PYTHON_MIGRATION_MAP_2026-12-13.csv'
DOMAINS = {'fede', 'fabio', 'hybrid', 'shared', 'smoke'}
SENSITIVE = {'__file__', '__import__', 'import_module', 'run_path', 'run_module', 'exec', 'eval', 'open', 'Path', 'PurePath', 'sys', 'os', 'chdir', 'getcwd', 'read_text', 'read_bytes', 'write_text', 'write_bytes', 'load_tests', 'setUpModule', 'tearDownModule', 'patch', 'patch.object'}
TEXT = {'.py', '.md', '.txt', '.cmd', '.bat', '.ps1', '.sh', '.toml', '.ini', '.cfg', '.yaml', '.yml', '.json', '.html', '.js'}


def git(root, *args, data=None):
    return subprocess.check_output(['git', '-C', str(root), *args], input=data, stderr=subprocess.PIPE)


def snapshot(root):
    if git(root, 'status', '--porcelain', '-z', '--untracked-files=no'):
        raise ValueError('Tracked checkout must be clean')
    return git(root, 'rev-parse', 'HEAD').decode().strip()


def blobs(root, paths):
    """Read committed bytes, not checkout bytes altered by Windows CRLF filters."""
    ids = sorted(set(paths.values()))
    raw = git(root, 'cat-file', '--batch', data=('\n'.join(ids)+'\n').encode())
    out, pos = {}, 0
    for oid in ids:
        end = raw.index(b'\n', pos)
        actual, kind, size = raw[pos:end].decode().split()
        if actual != oid or kind != 'blob':
            raise ValueError('Unexpected Git blob response')
        start, stop = end+1, end+1+int(size)
        if raw[stop:stop+1] != b'\n':
            raise ValueError('Invalid Git blob boundary')
        out[oid], pos = raw[start:stop], stop+1
    if pos != len(raw):
        raise ValueError('Unexpected trailing Git output')
    return {p: out[oid] for p, oid in paths.items()}


def plan(root, limit=20):
    root = Path(root).resolve()
    if limit < 1:
        raise ValueError('limit must be positive')
    head = snapshot(root)
    tracked, unsafe = {}, []
    for item in git(root, 'ls-tree', '-rz', head).split(b'\0'):
        if not item:
            continue
        meta, path = item.split(b'\t', 1)
        mode, kind, oid = meta.decode().split()
        path = path.decode('utf-8')
        if mode not in {'100644', '100755'} or kind != 'blob':
            unsafe.append(path)
        else:
            tracked[path] = oid
    if MAP not in tracked:
        raise ValueError('Migration map is missing')
    sources = {p for p in tracked if '/' not in p and p.startswith('test_') and p.endswith('.py')}
    selected = {p: oid for p, oid in tracked.items() if p == MAP or PurePosixPath(p).suffix.lower() in TEXT}
    data = blobs(root, selected)
    rows = [r for r in csv.DictReader(data[MAP].decode('utf-8-sig').splitlines()) if r['current_path'].startswith('test_')]
    if len(rows) != len(sources) or {r['current_path'] for r in rows} != sources:
        raise ValueError('Migration map does not cover root tests exactly')
    stems = {PurePosixPath(p).stem: p for p in sources}
    pattern = re.compile(r'(?<!\w)(?:'+ '|'.join(re.escape(s) for s in sorted(stems, key=lambda s: (-len(s), s))) +r')(?!\w)') if stems else None
    refs = {p: set() for p in sources}
    imports = {p: set() for p in sources}
    parsed, unreadable = {}, []
    for p, content in data.items():
        if p == MAP:
            continue
        try:
            text = content.decode('utf-8-sig')
        except UnicodeError:
            unreadable.append(p)
            continue
        if pattern:
            for m in pattern.finditer(text):
                target = stems[m.group()]
                if p != target:
                    refs[target].add(p)
        if p.endswith('.py'):
            try:
                parsed[p] = ast.parse(text)
            except SyntaxError:
                unreadable.append(p)
                continue
            for node in ast.walk(parsed[p]):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else ([node.module or ''] if isinstance(node, ast.ImportFrom) else [])
                if isinstance(node, ast.ImportFrom):
                    names.extend(a.name for a in node.names)
                for name in names:
                    for part in name.split('.'):
                        if part in stems and stems[part] != p:
                            imports[stems[part]].add(p)
    occupied = {p.casefold() for p in list(tracked)+unsafe}
    results = []
    for row in rows:
        p, dest = row['current_path'], row['proposed_destination']
        domain = row['domain']
        if domain not in DOMAINS or dest != f'tests/{domain}/{p}':
            raise ValueError(f'Unexpected test destination: {dest}')
        temporary = f'tests/{domain}/suite_{p[5:]}'
        blockers = set()
        if tracked[p] != row['blob_sha']:
            blockers.add('source_blob_mismatch')
        for target in (dest, temporary):
            if target.casefold() in occupied or (root/target).exists() or (root/target).is_symlink():
                blockers.add('destination_collision')
        for marker in ('tests/__init__.py', f'tests/{domain}/__init__.py'):
            if marker not in tracked:
                blockers.add('missing_package_marker')
        if p not in parsed:
            blockers.add('unparseable_test')
        else:
            for node in ast.walk(parsed[p]):
                if (isinstance(node, ast.Name) and node.id in SENSITIVE) or (isinstance(node, ast.Attribute) and node.attr in SENSITIVE) or (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in SENSITIVE):
                    blockers.add('sensitive_path_or_discovery')
                if isinstance(node, ast.ImportFrom) and node.level:
                    blockers.add('relative_import')
        outgoing = sorted(q for q in sources if p in imports[q])
        if outgoing or imports[p]:
            blockers.add('cross_test_import')
        if unreadable or unsafe:
            blockers.add('incomplete_scan')
        results.append(dict(source=p, destination=dest, transitional_destination=temporary, domain=domain, blockers=sorted(blockers), incoming_imports=sorted(imports[p]), outgoing_test_imports=outgoing, literal_references=sorted(refs[p])))
    if snapshot(root) != head:
        raise ValueError('Checkout changed during scan')
    eligible = sorted((r for r in results if not r['blockers']), key=lambda r: (len(r['literal_references']), r['source']))
    return dict(head=head, root_tests=len(sources), scanned_text_files=len(data)-1, unreadable=sorted(unreadable), nonregular_paths=sorted(unsafe), review_candidates=len(eligible), shortlist=eligible[:limit], all_candidates=results, migration_authorized=False, limitations='Static literal/AST scan only. Fixtures, runtime imports, external callers, test IDs and canonical regression require review; never run both legacy and canonical discovery entries together.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--limit', type=int, default=20)
    args = parser.parse_args()
    print(json.dumps(plan(args.root, args.limit), indent=2))
