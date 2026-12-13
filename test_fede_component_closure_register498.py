import unittest,json
from fede_component_closure_register498 import build,OUT,matrix_rows
class RegisterTests(unittest.TestCase):
 def test_reproduce(self):self.assertEqual(build(),json.loads(OUT.read_text(encoding='utf-8')))
 def test_no_promotion(self):
    r=build()
    self.assertEqual(len(r['components']),28)
    self.assertEqual(sum(r['counts']['status'].values()),28)
    self.assertEqual(sum(r['counts']['next_gate'].values()),28)
    self.assertTrue(all(not x['source_certified'] for x in r['components']))
    self.assertFalse(r['execution_authorized'])
 def test_local_task(self):
    r=build()
    self.assertEqual(r['latest_local_evidence']['expected_flags'],4)
    self.assertEqual(r['next_local_task']['id'],'F19/F27')
    self.assertEqual(r['latest_local_evidence']['october_panel_views'],9)
if __name__=='__main__':unittest.main()
