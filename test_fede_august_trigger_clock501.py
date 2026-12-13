import unittest,json
from datetime import timedelta
from fede_august_trigger_clock501 import timing,review,source_case_order,OUT
from fede_m2_sequence416 import case
class TriggerClockTests(unittest.TestCase):
 def test_clock_states(self):
    base=dict(cut='2026-08-19T13:47:00+00:00',chronology=dict(close=None),geometry_review=dict(comparison_ready=True))
    self.assertFalse(timing(base)['fresh_snapshot_comparison_ready'])
    base['chronology']['close']=base['cut'];self.assertTrue(timing(base)['fresh_snapshot_comparison_ready'])
    base['cut']='2026-08-19T13:48:00+00:00';self.assertEqual(timing(base)['age_seconds'],60)
    self.assertFalse(timing(base)['fresh_snapshot_comparison_ready'])
    base['cut']='2026-08-19T13:46:00+00:00'
    with self.assertRaises(ValueError):timing(base)
 def test_source_boundary(self):
    x=source_case_order();self.assertEqual(x['aug20_reported_models'],['M1','M3'])
    self.assertFalse(x['missed_fallback_rule_certified'])
 def test_unaligned_existing_guard(self):
    q=case('MNQ');q['selection']['trigger_bar']+=timedelta(seconds=30)
    with self.assertRaisesRegex(ValueError,'Minute boundary'):review(**q)
 def test_report(self):
    r=json.loads(OUT.read_text(encoding='utf-8'))
    self.assertEqual(r['summary'],dict(rows=10,legacy_ready=4,fresh_ready=2,historical_ready=2))
    for x in r['aug20_case_order']:
     self.assertEqual(x['elapsed_seconds'],840);self.assertIsNone(x['earlier_m1_absence'])
     self.assertFalse(x['m3_trigger_available'])
    self.assertFalse(r['execution_authorized'])
if __name__=='__main__':unittest.main()
