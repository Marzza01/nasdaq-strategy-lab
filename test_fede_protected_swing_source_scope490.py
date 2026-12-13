import unittest,json
from fede_protected_swing_source_scope490 import build,OUT,anchor_rows,SPANS
class SourceScopeTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_reproduction(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_missing_terms(self):
    with self.assertRaises(ValueError):anchor_rows({k:[] for k, *_ in SPANS})
 def test_version_scope(self):
    r=self.r
    self.assertEqual(r['summary']['case_adjudications'],0)
    self.assertEqual(r['summary']['new_universal_rules'],0)
    later=next(x for x in r['passages'] if x['role']=='trailing_structure_requirement')
    self.assertEqual(later['source'],'october_2026')
    self.assertEqual(later['span_seconds'],[1560,1620])
    self.assertIsNone(r['source_trailing_selector'])
    self.assertTrue(all(not x['independent_audio_review'] and not x['exact_chart_reference_confirmed'] for x in r['passages']))
if __name__=='__main__':unittest.main()
