"""Capture and compare unittest discovery, without executing test methods.

Discovery imports test modules and may trigger their import-time side effects.
Use trusted checkouts and the same interpreter, pattern and discovery scope.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest


MIGRATED = re.compile(r'^tests\.(?:fede|fabio|hybrid|shared|smoke)\.(?:suite_|test_)([^.]+)\.(.+)$')


def normalized(test_id):
    match = MIGRATED.fullmatch(test_id)
    return 'test_' + match[1] + '.' + match[2] if match else test_id


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


def clean_head():
    if subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=all']):
        raise ValueError('Discovery requires a clean checkout, including untracked files')
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()


def capture(root, pattern='test*.py'):
    root = Path(root).resolve()
    if Path.cwd().resolve() != root:
        raise ValueError('Run capture from the checkout root')
    head = clean_head()
    sys.dont_write_bytecode = True
    loader = unittest.TestLoader()
    suite = loader.discover(str(root), pattern=pattern, top_level_dir=str(root))
    ids, problems = [], []
    for test in flatten(suite):
        test_id = test.id()
        if type(test).__module__ == 'unittest.loader':
            problems.append(test_id)
        else:
            ids.append(test_id)
    counts = Counter(map(normalized, ids))
    if clean_head() != head:
        raise ValueError('Checkout changed during discovery')
    return dict(head=head,
                interpreter=sys.version, pattern=pattern, scope='repository_root',
                executions_discovered=len(ids), unique_methods=len(counts),
                raw_ids=sorted(ids), ids=sorted(counts), duplicates={k:v for k,v in sorted(counts.items()) if v > 1},
                loader_errors=loader.errors, loader_placeholders=sorted(problems), tests_executed=0)


def compare(before, after):
    missing = sorted(set(before['ids']) - set(after['ids']))
    added = sorted(set(after['ids']) - set(before['ids']))
    settings_match = all(before[k] == after[k] for k in ('interpreter', 'pattern', 'scope'))
    clean = all(not s[k] for s in (before, after) for k in ('duplicates', 'loader_errors', 'loader_placeholders'))
    nonempty = bool(before['ids']) and bool(after['ids'])
    return dict(equivalent=bool(settings_match and clean and nonempty and not missing and not added),
                settings_match=settings_match, clean_discovery=clean, nonempty=nonempty,
                missing=missing, added=added, before_count=len(before['ids']), after_count=len(after['ids']),
                tests_executed=0, migration_authorized=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    scan = commands.add_parser('capture')
    scan.add_argument('--pattern', default='test*.py')
    diff = commands.add_parser('compare')
    diff.add_argument('before', type=Path)
    diff.add_argument('after', type=Path)
    args = parser.parse_args()
    if args.command == 'capture':
        result = capture(Path.cwd(), args.pattern)
        ok = bool(result['ids']) and not any(result[k] for k in ('duplicates', 'loader_errors', 'loader_placeholders'))
    else:
        result = compare(*(json.loads(p.read_text(encoding='utf-8')) for p in (args.before, args.after)))
        ok = result['equivalent']
    print(json.dumps(result, indent=2))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
