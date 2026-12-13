import unittest,json
from fede_october_trailing_visual491 import build,OUT,ticks,geometry
class VisualTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=build()
 def test_reproduction(self):self.assertEqual(self.r,json.loads(OUT.read_text(encoding='utf-8')))
 def test_geometry(self):
    g=self.r['geometry']
    self.assertEqual(g['stop_move_ticks'],82)
    self.assertEqual(g['quantity_change'],10)
    self.assertEqual(g['risk_distance_ticks_from_rounded_labels'],[260,186])
    self.assertEqual(g['reward_distance_ticks_from_rounded_labels'],[342,334])
    self.assertEqual(g['displayed_reward_ticks'],[342,335])
    self.assertFalse(g['execution_reconciled'])
    with self.assertRaises(ValueError):ticks('1.10','1')
 def test_scope(self):
    self.assertEqual(self.r['summary']['frames_reviewed'],6)
    self.assertNotEqual(self.r['publication_date'],self.r['chart']['displayed_date'])
    self.assertTrue(all(x['marked_upper_horizontal_line_above_visible_latest_candle'] for x in self.r['snapshots']))
    for k in ('source_structure_point','source_protected_low','source_stop_buffer','source_trailing_selector'):self.assertIsNone(self.r[k])
if __name__=='__main__':unittest.main()
