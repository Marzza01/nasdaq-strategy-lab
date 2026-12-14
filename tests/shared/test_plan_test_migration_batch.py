import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location('planner', Path(__file__).resolve().parents[2] / 'scripts/plan_test_migration_batch.py')
P = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(P)


class PlannerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git('init', '-q')
        for p, content in {'test_a.py': 'import unittest\nclass A(unittest.TestCase):\n    def test_a(self): pass\n', 'test_b.py': 'from test_a import A\n', 'test_c.py': 'import unittest\nclass C(unittest.TestCase):\n    def test_c(self): pass\n', 'tests/__init__.py': '', 'tests/fede/__init__.py': '', 'docs/guide.md': 'python -m unittest test_c\n'}.items():
            self.write(p, content)
        self.git('add', '.')
        self.rows = [dict(current_path=p, blob_sha=self.git('hash-object', p).decode().strip(), domain='fede', proposed_destination='tests/fede/'+p) for p in ('test_a.py', 'test_b.py', 'test_c.py')]
        self.save()

    def git(self, *args):
        return P.git(self.root, *args)

    def write(self, p, content):
        path = self.root/p
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')

    def commit(self):
        self.git('add', '.')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture')

    def save(self):
        path = self.root/P.MAP
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('w', newline='', encoding='utf-8') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(self.rows[0]))
            writer.writeheader()
            writer.writerows(self.rows)
        self.commit()

    def test_cross_import_and_literal(self):
        r = P.plan(self.root)
        self.assertEqual(r['root_tests'], 3)
        self.assertEqual([x['source'] for x in r['shortlist']], ['test_c.py'])
        self.assertEqual(r['shortlist'][0]['literal_references'], ['docs/guide.md'])
        self.assertEqual(r['all_candidates'][0]['incoming_imports'], ['test_b.py'])
        self.assertEqual(r['all_candidates'][1]['outgoing_test_imports'], ['test_a.py'])
        self.assertFalse(r['migration_authorized'])

    def test_dirty(self):
        self.write('test_c.py', 'changed')
        with self.assertRaisesRegex(ValueError, 'clean'):
            P.plan(self.root)

    def test_incomplete_map(self):
        self.rows.pop()
        self.save()
        with self.assertRaisesRegex(ValueError, 'cover'):
            P.plan(self.root)

    def test_collision_and_missing_marker(self):
        self.write('tests/fede/SUITE_C.PY', '')
        (self.root/'tests/fede/__init__.py').unlink()
        self.commit()
        r = P.plan(self.root)['all_candidates'][2]
        self.assertIn('destination_collision', r['blockers'])
        self.assertIn('missing_package_marker', r['blockers'])

    def test_sensitive_and_stale(self):
        self.write('test_c.py', 'def load_tests(*args): return __file__\n')
        self.commit()
        r = P.plan(self.root)['all_candidates'][2]
        self.assertIn('sensitive_path_or_discovery', r['blockers'])
        self.assertIn('source_blob_mismatch', r['blockers'])

    def test_unreadable_blocks(self):
        (self.root/'bad.md').write_bytes(b'\xff')
        self.commit()
        r = P.plan(self.root)
        self.assertEqual(r['unreadable'], ['bad.md'])
        self.assertEqual(r['shortlist'], [])

    def test_unsafe_destination(self):
        self.rows[2]['proposed_destination'] = 'tests/fede/../test_c.py'
        self.save()
        with self.assertRaisesRegex(ValueError, 'destination'):
            P.plan(self.root)


if __name__ == '__main__':
    unittest.main()
