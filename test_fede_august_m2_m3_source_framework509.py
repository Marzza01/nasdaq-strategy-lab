import json,unittest
from fede_august_m2_m3_source_framework509 import build,OUT
from fede_2026_model_review_contract import SHARED,SPECIFIC
class SourceFrameworkTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_replay(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_complete_fields(self):
    for m in ('M2','M3'):
     self.assertEqual({f['field'] for f in self.r['fields'] if f['model']==m},set(SHARED+SPECIFIC[m]))
    self.assertTrue(all(f['case_state'] is None and not f['source_selector_certified'] for f in self.r['fields']))
 def test_scope(self):
    r=self.r;self.assertFalse(any(r['source_boundaries'].values()))
    fields={(f['model'],f['field']):f for f in r['fields']}
    self.assertEqual(fields['M3','path_clarity']['source_role'],'engineering_field_source_scope_open')
    self.assertIn('m3_context',fields['M3','htf_context_reviewed']['anchor_ids'])
    self.assertIn('m2_opening',fields['M2','liquidity_selection']['anchor_ids'])
    self.assertFalse(r['execution_authorized'])
if __name__=='__main__':unittest.main()
