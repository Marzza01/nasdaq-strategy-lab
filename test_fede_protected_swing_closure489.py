import unittest,json,csv
from fede_protected_swing_closure489 import build,OUT,CSV,worklist,FIELDS
class ClosureTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_reproduction(self):
    self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
    with CSV.open(encoding='utf-8',newline='') as f:self.assertEqual(list(worklist(self.r)),list(csv.DictReader(f)))
 def test_no_promotion(self):
    self.assertEqual(self.r['summary']['original_fields'],66)
    self.assertEqual(self.r['summary']['source_adjudications'],0)
    for c in self.r['cases']:
     self.assertEqual(set(c['fields']),set(FIELDS))
     self.assertEqual(c['review_status'],'pending')
     self.assertTrue(all(x['source_decision'] is None and x['missing'] for x in c['fields'].values()))
 def test_variant_cutoff(self):
    c=next(c for c in self.r['cases'] if c['trading_date']=='2026-07-31')
    self.assertTrue(c['original_decision_et'].endswith('10:30:00-04:00'))
    self.assertTrue(c['historical_variant']['cutoff_et'].endswith('10:24:00-04:00'))
    self.assertTrue(c['historical_variant']['distinct_from_original'])
 def test_coverage_and_priority(self):
    self.assertEqual(self.r['summary']['priority_A'],3)
    self.assertEqual(self.r['summary']['priority_B'],3)
    c=next(c for c in self.r['cases'] if c['trading_date']=='2026-06-03')
    self.assertEqual(c['fields']['external_liquidity_swing']['status'],'coverage_gap')
if __name__=='__main__':unittest.main()
