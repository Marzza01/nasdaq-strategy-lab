import unittest,json
from fede_august_opportunity_geometry503 import build,review,fixtures,OUT
class BindingTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    cls.r=build();cls.c={c['name']:c['review'] for c in cls.r['scenarios']}
 def test_reproduce(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_declared_states(self):
    self.assertEqual(self.c['no_declarations']['opportunities'],[])
    for name in ('observed','rejected','missed','invalidated','taken'):
     r=self.c[name];self.assertEqual(r['opportunities'][0]['declared_latest_state'],name)
     self.assertEqual(r['reported_taken_ids'],['b'] if name=='taken' else [])
     self.assertFalse(r['execution_authorized'])
 def test_flags(self):
    a=self.c['available_before_close']['opportunities'][0]['transitions'][-1]
    self.assertIn('strict_inversion_not_observed_at_available_event',a['diagnostic_flags'])
    self.assertFalse(self.c['available_at_close']['opportunities'][0]['transitions'][-1]['diagnostic_flags'])
    self.assertIn('reverse_close_not_observed_at_invalidated_event',self.c['invalidated']['opportunities'][0]['transitions'][-1]['diagnostic_flags'])
    self.assertIn('binding_not_known_at_event',self.c['late_binding']['opportunities'][0]['transitions'][-1]['diagnostic_flags'])
 def test_coverage_and_m3(self):
    r=self.c['explicit_prior_coverage']['opportunities'][0]['transitions'][-1]
    self.assertEqual(r['earlier_states_at_event'],{'M1':'no_entry'})
    self.assertIsNone(self.c['unbound_m3']['opportunities'][0]['geometry_at_cut'])
    r=self.c['prior_missed_late']['opportunities'][1]['transitions'][-1]
    self.assertEqual(r['earlier_states_at_event'],{'M1':'unresolved'})
 def test_future_binding_invisible(self):
    q=dict(fixtures())['late_binding'];from datetime import timedelta
    q['bindings'][0]['known_at']=q['as_of']+timedelta(minutes=1)
    a=review(**q);q['bindings']=[];self.assertEqual(a,review(**q))
if __name__=='__main__':unittest.main()
