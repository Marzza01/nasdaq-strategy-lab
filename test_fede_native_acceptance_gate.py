"""Test the gate itself, not the native Fede acceptance suite."""
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_native_acceptance_gate import git, verify_checkout, summarize, run_groups, publish, GateResult, GROUPS


class GateTests(unittest.TestCase):
    def test_required_cross_layer_coverage(self):
        required = {
            'blocks': {'test_fede_block_geometry_tool', 'test_fede_block_replay_cli',
                       'test_fede_m1_block_workflow', 'test_fede_m1_block_sqlite'},
            'take_profit': {'test_fede_m1_target_offset_cli', 'test_fede_m1_target_offset_store',
                            'test_fede_m1_target_offset_ui', 'test_fede_m23_target_offset_store',
                            'test_fede_m23_target_offset_panel', 'test_fede_m1_tp_sqlite',
                            'test_fede_m23_tp_sqlite'},
            'stop_loss': {'test_fede_2026_m1_stop_geometry', 'test_fede_m2_economic418',
                          'test_fede_m3_economic421', 'test_fede_m3_half_economic435',
                          'test_fede_stop_panel_routing', 'test_fede_m1_stop_sqlite',
                          'test_fede_m23_stop_sqlite'},
            'break_even': {'test_fede_partial_entry_review', 'test_fede_mnq_risk_arithmetic',
                           'test_fede_partial_be_panel', 'test_fede_saved_fifo_break_even'},
            'multi_order_risk': {'test_fede_2026_session_budget_review',
                                 'test_fede_2026_partial_budget_review',
                                 'test_fede_partial_journal_lifecycle',
                                 'test_fede_partial_multi_risk_panel'},
        }
        self.assertEqual(set(required), set(GROUPS))
        all_modules = [module for group in GROUPS.values() for module in group]
        self.assertEqual(len(all_modules), len(set(all_modules)))
        for group, modules in required.items():
            with self.subTest(group=group):
                self.assertTrue(modules <= set(GROUPS[group]), modules - set(GROUPS[group]))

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

    def test_process_isolation_and_crash(self):
        with TemporaryDirectory() as td:
            root=Path(td).resolve()
            subprocess.run(['git','init','-q',str(root)],check=True)
            script=Path(__file__).with_name('fede_native_acceptance_gate.py')
            (root/script.name).write_bytes(script.read_bytes())
            modules={
                'test_a':'import unittest, builtins\nclass T(unittest.TestCase):\n def test_a(self): builtins.fede_gate_marker=True\n',
                'test_b':'import unittest, builtins\nclass T(unittest.TestCase):\n def test_b(self): self.assertFalse(hasattr(builtins,"fede_gate_marker"))\n',
                'test_crash':'import os\nos._exit(7)\n',
                'test_skip':'import unittest\nclass T(unittest.TestCase):\n @unittest.skip("fixture")\n def test_skip(self): pass\n',
                'test_dirty':'import unittest\nfrom pathlib import Path\nclass T(unittest.TestCase):\n def test_dirty(self): Path("untracked.txt").touch()\n',
            }
            for name,body in modules.items():(root/(name+'.py')).write_text(body,encoding='utf-8')
            git(root,'add','.')
            git(root,'-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','fixture')
            head=git(root,'rev-parse','HEAD')
            r=run_groups(root,{'fixture':('test_a','test_b','test_crash','test_skip')},expected_head=head)['fixture']
            self.assertFalse(r['accepted'])
            self.assertTrue(r['modules']['test_a']['accepted']);self.assertTrue(r['modules']['test_b']['accepted'])
            self.assertEqual(r['modules']['test_crash']['worker_returncode'],7)
            self.assertTrue(r['modules']['test_crash']['worker_result_missing'])
            self.assertFalse(r['modules']['test_skip']['accepted'])
            partial={}
            with self.assertRaisesRegex(ValueError,'Clean checkout'):
                run_groups(root,{'fixture':('test_a','test_dirty','test_b')},expected_head=head,results=partial)
            self.assertEqual(set(partial['fixture']['modules']),{'test_a','test_dirty'})
            self.assertFalse(partial['fixture']['accepted'])

    def test_selected_group_is_not_full_acceptance(self):
        with TemporaryDirectory() as td:
            base=Path(td).resolve();root=base/'repo';root.mkdir()
            subprocess.run(['git','init','-q',str(root)],check=True)
            script=Path(__file__).with_name('fede_native_acceptance_gate.py')
            (root/script.name).write_bytes(script.read_bytes())
            for module in GROUPS['blocks']:
                (root/(module+'.py')).write_text('import unittest\nclass T(unittest.TestCase):\n def test_ok(self): pass\n',encoding='utf-8')
            git(root,'add','.')
            git(root,'-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','fixture')
            out=base/'report.json'
            r=subprocess.run([sys.executable,'-I','-B',str(root/script.name),'--expected-head',git(root,'rev-parse','HEAD'),'--group','blocks','--output',str(out)],cwd=root,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            report=json.loads(out.read_text(encoding='utf-8'))
            self.assertTrue(report['selected_groups_passed']);self.assertFalse(report['accepted'])
            self.assertTrue(report['checkout_clean_after']);self.assertEqual(set(report['groups']),{'blocks'})

    def test_worker_reports_ownership_without_suppressing_imported_tests(self):
        with TemporaryDirectory() as td:
            base=Path(td).resolve()
            root=base/'repo';root.mkdir()
            script=Path(__file__).with_name('fede_native_acceptance_gate.py')
            (root/script.name).write_bytes(script.read_bytes())
            (root/'foreign_fixture.py').write_text('import unittest\nclass Foreign(unittest.TestCase):\n def test_ok(self): pass\n',encoding='utf-8')
            (root/'foreign_fail_fixture.py').write_text('import unittest\nclass Foreign(unittest.TestCase):\n def test_fail(self): self.fail("fixture")\n',encoding='utf-8')
            local='import unittest\nclass Local(unittest.TestCase):\n def test_ok(self): pass\n'
            fixtures={
                'test_import_only':('from foreign_fixture import Foreign\n',1,0,1,False),
                'test_mixed':('from foreign_fixture import Foreign\n'+local,2,1,1,True),
                'test_import_fail':('from foreign_fail_fixture import Foreign\n'+local,2,1,1,False),
                'test_empty':('import unittest\n',0,0,0,False),
                'test_inherited':('import foreign_fixture\nclass Local(foreign_fixture.Foreign): pass\n',1,1,0,True),
            }
            for name,(body,count,owned,imported,accepted) in fixtures.items():
                with self.subTest(module=name):
                    (root/(name+'.py')).write_text(body,encoding='utf-8')
                    out=base/(name+'.json')
                    p=subprocess.run([sys.executable,'-I','-B',str(root/script.name),'--worker',name,'--output',str(out)],cwd=root,capture_output=True,text=True)
                    self.assertEqual(p.returncode,0 if accepted else 1,p.stderr)
                    report=json.loads(out.read_text(encoding='utf-8'))
                    self.assertEqual((report['tests'],len(report['owned_test_ids']),len(report['imported_test_ids']),report['accepted']),(count,owned,imported,accepted))
                    self.assertTrue(all(i.startswith(name+'.') for i in report['owned_test_ids']))
                    self.assertTrue(all(not i.startswith(name+'.') for i in report['imported_test_ids']))
                    if name=='test_import_fail':self.assertEqual(report['failures'],1)

    def test_exclusive_report(self):
        with TemporaryDirectory() as td:
            dest=Path(td)/'report.json';r={'accepted':False,'description':'ñ'}
            publish(dest,r);self.assertEqual(json.loads(dest.read_text(encoding='utf-8')),r)
            before=dest.read_bytes()
            with self.assertRaises(FileExistsError):publish(dest,{'accepted':True})
            self.assertEqual(dest.read_bytes(),before)


if __name__=='__main__':unittest.main()
