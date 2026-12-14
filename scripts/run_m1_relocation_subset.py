"""Run the audited M1 subset from a trusted checkout without modifying test sources."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


def git_blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def select_ids(root, audit, layout):
    partition = audit['runtime_dependency_partition']
    allowed = partition['other_methods']
    excluded = partition['confirmed_csv_dependent_methods']
    sources = {row['path']: row['git_blob_sha'] for row in audit['groups']['test_suites']}
    keys = [(row['path'], row['test_method']) for row in allowed + excluded]
    if len(allowed) != 34 or len(excluded) != 29 or len(set(keys)) != 63 or len(sources) != 31:
        raise ValueError('Unexpected audit partition')
    ids = []
    for path, method in keys:
        rel = Path(path)
        if rel.parent.as_posix() != 'tests/fede' or not rel.name.startswith('test_fede_m1_offline_') or rel.suffix != '.py':
            raise ValueError('Unexpected suite path: ' + path)
        candidate = root / (rel.name if layout == 'before' else rel)
        alternate = root / (rel if layout == 'before' else rel.name)
        if alternate.exists():
            raise ValueError('Both layouts exist: ' + path)
        data = candidate.read_bytes()
        if git_blob(data) != sources[path]:
            raise ValueError('Source blob mismatch: ' + path)
        classes = [node.name for node in ast.parse(data).body if isinstance(node, ast.ClassDef)
                   and any(isinstance(item, ast.FunctionDef) and item.name == method for item in node.body)]
        if len(classes) != 1:
            raise ValueError('Method is not unique: ' + path + ':' + method)
        if (path, method) in keys[:len(allowed)]:
            module = '.'.join(candidate.relative_to(root).with_suffix('').parts)
            ids.append('.'.join((module, classes[0], method)))
    return ids


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('audit', type=Path)
    parser.add_argument('--layout', choices=('before', 'after'), required=True)
    parser.add_argument('--run', action='store_true', help='Explicitly import and run trusted test code')
    args = parser.parse_args()
    root = Path.cwd().resolve()
    if subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=all']):
        raise ValueError('Run from a clean checkout')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    if Path(subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip()).resolve() != root:
        raise ValueError('Run from the repository root')
    ids = select_ids(root, json.loads(args.audit.read_text(encoding='utf-8')), args.layout)
    if not args.run:
        print(json.dumps(dict(head=head, layout=args.layout, selected_ids=ids, tests_executed=0), indent=2))
        return 0
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root))
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromNames(ids)
    actual = [item.id() for item in flatten(suite)]
    if loader.errors or sorted(actual) != sorted(ids):
        raise ValueError('Loader errors or unexpected test IDs: ' + repr(loader.errors + actual))
    result = unittest.TextTestRunner(verbosity=2, stream=sys.stderr).run(suite)
    unchanged = not subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=all']) and subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip() == head
    ok = result.wasSuccessful() and result.testsRun == len(ids) and not result.skipped and not result.expectedFailures and unchanged
    print(json.dumps(dict(head=head, layout=args.layout, selected_ids=ids, tests_executed=result.testsRun,
                          failures=len(result.failures), errors=len(result.errors), skipped=len(result.skipped),
                          expected_failures=len(result.expectedFailures), unexpected_successes=len(result.unexpectedSuccesses),
                          checkout_unchanged=unchanged, subset_passed=ok, integration_authorized=False), indent=2))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
