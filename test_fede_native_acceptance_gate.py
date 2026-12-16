"""Test the gate itself, not the native Fede acceptance suite."""
import io
import json
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_native_acceptance_gate import git, verify_checkout, summarize, run_groups, publish, GateResult


class GateTests(unittest.TestCase):
    def test_strict_result_accounting(self):
        class Cases(unittest.TestCase):
            def test_ok(self): pass
            @unittest.skip('display unavailable')
            def test_skip(self): pass
            @unittest.expectedFailure
            def test_expected_failure(self): self.fail('expected')
            @unittest.expectedFailure
            def test_unexpected_success(self): pass
            def test_fail(self): self.fail('failure')
            def test_error(self): raise RuntimeError('error')
        r=unittest.TextTestRunner(stream=io.StringIO(),resultclass=GateResult).run(unittest.defaultTestLoader.loadTestsFromTestCase(Cases))
        c=summarize(r)
        self.assertEqual((c['tests'],c['passed'],c['skipped'],c['expected_failures'],c['unexpected_successes'],c['failures'],c['errors']),(6,1,1,1,1,1,1))
        self.assertFalse(c['accepted'])
        empty=GateResult(io.StringIO(),False,0)
        self.assertFalse(summarize(empty)['accepted'])
        good=unittest.TextTestRunner(stream=io.StringIO(),resultclass=GateResult).run(unittest.TestSuite([Cases('test_ok')]))
        self.assertTrue(summarize(good)['accepted'])
        class Subtests(unittest.TestCase):
            def test_many(self):
                for i in (1,2):
                    with self.subTest(i=i): self.fail('failure')
        sub=unittest.TextTestRunner(stream=io.StringIO(),resultclass=GateResult).run(unittest.defaultTestLoader.loadTestsFromTestCase(Subtests))
        self.assertEqual((summarize(sub)['tests'],summarize(sub)['passed'],summarize(sub)['failures']),(1,0,2))
        self.assertFalse(summarize(sub)['accepted'])

    def test_clean_pinned_checkout_and_missing_module(self):
        with TemporaryDirectory() as td:
            root=Path(td).resolve()
            subprocess.run(['git','init','-q',str(root)],check=True)
            (root/'test_fixture.py').write_text('import unittest\n',encoding='utf-8')
            git(root,'add','test_fixture.py')
            git(root,'-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','fixture')
            head=git(root,'rev-parse','HEAD')
            verify_checkout(root,head)
            with self.assertRaisesRegex(ValueError,'HEAD differs'):verify_checkout(root,'0'*40)
            with self.assertRaisesRegex(ValueError,'full lowercase'):verify_checkout(root,head[:8])
            with self.assertRaisesRegex(ValueError,'module missing'):run_groups(root,{'missing':('test_missing',)})
            (root/'untracked.txt').touch()
            with self.assertRaisesRegex(ValueError,'Clean checkout'):verify_checkout(root,head)
            (root/'untracked.txt').unlink()
            (root/'test_fixture.py').write_text('changed',encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'Clean checkout'):verify_checkout(root,head)

    def test_exclusive_report(self):
        with TemporaryDirectory() as td:
            dest=Path(td)/'report.json';r={'accepted':False,'description':'ñ'}
            publish(dest,r);self.assertEqual(json.loads(dest.read_text(encoding='utf-8')),r)
            before=dest.read_bytes()
            with self.assertRaises(FileExistsError):publish(dest,{'accepted':True})
            self.assertEqual(dest.read_bytes(),before)


if __name__=='__main__':unittest.main()
