import unittest,json
from fede_october_management_reference_audit495 import build,OUT
class ReferenceAuditTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    cls.r=build();cls.c={x['name']:x['review'] for x in cls.r['scenarios']}
 def test_reproduction(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_alias(self):
    x=self.c['aliased_addition']['actions'][-1]
    self.assertIn('reference_reused_for_addition',x['diagnostic_flags'])
    self.assertEqual(x['earlier_reference_uses'][0]['confirmation_id'],'181')
 def test_stop_link(self):
    self.assertEqual(self.c['matching_stop']['flagged_actions'],0)
    x=self.c['unrelated_stop_confirmation']['actions'][-1]
    self.assertIn('confirmation_not_bound_to_same_structural_selection',x['diagnostic_flags'])
    self.assertIn('stop_reference_observed_after_confirmation',x['diagnostic_flags'])
 def test_crossed_reference(self):
    self.assertIn('geometry_not_reproduced_at_action',self.c['crossed_protected_reference']['actions'][-1]['diagnostic_flags'])
 def test_baseline_boundary(self):
    self.assertEqual(self.c['baseline']['flagged_actions'],0)
    self.assertEqual(self.c['baseline']['actions'][0]['reference_status'],'historical_confirmation_only')
    for r in self.c.values():
     self.assertFalse(r['execution_authorized'])
     self.assertFalse(r['source_selector_certified'])
if __name__=='__main__':unittest.main()
