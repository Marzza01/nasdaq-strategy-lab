import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

RUNNER = Path(__file__).resolve().parents[2] / 'scripts/run_m1_relocation_subset.py'
sys.path.insert(0, str(RUNNER.parent))
from run_m1_relocation_subset import git_blob


class SubsetGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'repo'
        self.root.mkdir()
        self.audit = self.base / 'audit.json'
        self.git('init', '-q')
        self.git('config', 'user.email', 'test@example.invalid')
        self.git('config', 'user.name', 'Test')
        self.git('config', 'core.autocrlf', 'false')
        self.rows, self.allowed, self.excluded = [], [], []
        for n in range(31):
            name = f'test_fede_m1_offline_fixture{n}.py'
            path = 'tests/fede/' + name
            methods = ['test_allowed'] + (['test_extra'] if n < 3 else [])
            source = 'import unittest\nclass Fixture(unittest.TestCase):\n'
            for method in methods:
                source += f'    def {method}(self):\n        self.assertTrue(True)\n'
                self.allowed.append(dict(path=path, test_method=method))
            if n < 29:
                source += '    def test_excluded(self):\n        self.fail("must not run")\n'
                self.excluded.append(dict(path=path, test_method='test_excluded'))
            data = source.encode()
            (self.root / name).write_bytes(data)
            self.rows.append(dict(path=path, git_blob_sha=git_blob(data)))
        self.write_audit()
        self.commit()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root)

    def commit(self):
        self.git('add', '.')
        self.git('commit', '-qm', 'fixture')

    def write_audit(self):
        self.audit.write_text(json.dumps(dict(groups=dict(test_suites=self.rows), runtime_dependency_partition=dict(other_methods=self.allowed, confirmed_csv_dependent_methods=self.excluded))))

    def invoke(self, layout='before', run=False):
        return subprocess.run([sys.executable, str(RUNNER), str(self.audit), '--layout', layout] + (['--run'] if run else []), cwd=self.root, capture_output=True, text=True)

    def test_plan_and_execute_before_after(self):
        p = self.invoke()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)['tests_executed'], 0)
        before = self.invoke(run=True)
        self.assertEqual(before.returncode, 0, before.stderr)
        dest = self.root / 'tests/fede'
        dest.mkdir(parents=True)
        (dest / '__init__.py').touch()
        (dest.parent / '__init__.py').touch()
        for row in self.rows:
            (self.root / Path(row['path']).name).rename(self.root / row['path'])
        self.commit()
        after = self.invoke('after', True)
        self.assertEqual(after.returncode, 0, after.stderr)
        a, b = json.loads(before.stdout), json.loads(after.stdout)
        self.assertEqual(a['tests_executed'], 34)
        self.assertEqual(b['tests_executed'], 34)
        self.assertEqual(a['selected_ids'], [x.removeprefix('tests.fede.') for x in b['selected_ids']])
        self.assertTrue(a['subset_passed'] and b['subset_passed'])

    def test_dirty_and_changed_blob_block(self):
        p = self.root / Path(self.rows[0]['path']).name
        p.write_bytes(p.read_bytes() + b'\n')
        self.assertNotEqual(self.invoke().returncode, 0)
        self.commit()
        result = self.invoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Source blob mismatch', result.stderr)

    def test_duplicate_partition_blocks(self):
        self.allowed[-1] = self.allowed[0]
        self.write_audit()
        self.assertNotEqual(self.invoke().returncode, 0)

    def test_both_layouts_block(self):
        path = self.root / self.rows[0]['path']
        path.parent.mkdir(parents=True)
        path.write_bytes((self.root / path.name).read_bytes())
        self.commit()
        self.assertIn('Both layouts exist', self.invoke().stderr)

    def test_skip_is_not_pass(self):
        p = self.root / Path(self.rows[0]['path']).name
        data = p.read_bytes().replace(b'self.assertTrue(True)', b'self.skipTest("fixture skip")', 1)
        p.write_bytes(data)
        self.rows[0]['git_blob_sha'] = git_blob(data)
        self.write_audit()
        self.commit()
        result = self.invoke(run=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(json.loads(result.stdout)['subset_passed'])


if __name__ == '__main__':
    unittest.main()
