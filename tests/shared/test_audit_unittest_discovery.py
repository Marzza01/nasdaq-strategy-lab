import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location('audit', Path(__file__).resolve().parents[2] / 'scripts/audit_unittest_discovery.py')
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class DiscoveryAuditTests(unittest.TestCase):
    def snapshot(self, **changes):
        result = dict(ids=['test_example.C.test_a'], duplicates={}, loader_errors=[], loader_placeholders=[], interpreter='same', pattern='test*.py', scope='repository_root')
        result.update(changes)
        return result

    def test_normalizes_migrated_names(self):
        expected = 'test_example.C.test_a'
        for stem in ('suite_', 'test_'):
            self.assertEqual(AUDIT.normalized('tests.fede.' + stem + 'example.C.test_a'), expected)
        self.assertEqual(AUDIT.normalized(expected), expected)
        self.assertEqual(AUDIT.normalized('Fede.archive.test_example.C.test_a'), 'Fede.archive.test_example.C.test_a')

    def test_equivalence_is_not_migration_approval(self):
        r = AUDIT.compare(self.snapshot(), self.snapshot())
        self.assertTrue(r['equivalent'])
        self.assertFalse(r['migration_authorized'])
        self.assertEqual(r['tests_executed'], 0)

    def test_missing_and_added(self):
        r = AUDIT.compare(self.snapshot(), self.snapshot(ids=['test_new.C.test_b']))
        self.assertFalse(r['equivalent'])
        self.assertEqual(r['missing'], ['test_example.C.test_a'])
        self.assertEqual(r['added'], ['test_new.C.test_b'])

    def test_duplicates_and_loader_failures_block(self):
        for key, value in [('duplicates', {'x': 2}), ('loader_errors', ['bad']), ('loader_placeholders', ['skip'])]:
            with self.subTest(key=key):
                self.assertFalse(AUDIT.compare(self.snapshot(**{key:value}), self.snapshot())['equivalent'])
                self.assertFalse(AUDIT.compare(self.snapshot(), self.snapshot(**{key:value}))['equivalent'])

    def test_empty_and_different_settings_block(self):
        self.assertFalse(AUDIT.compare(self.snapshot(ids=[]), self.snapshot(ids=[]))['equivalent'])
        for key in ('interpreter', 'pattern', 'scope'):
            self.assertFalse(AUDIT.compare(self.snapshot(), self.snapshot(**{key:'other'}))['equivalent'])


if __name__ == '__main__':
    unittest.main()
