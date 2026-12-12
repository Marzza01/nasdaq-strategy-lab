import unittest,json
from copy import deepcopy
from fede_m1_offline_gap_batch334 import SPEC,PRIOR_REGISTRY,check_gap_selection,matched_summary
class Gap334Tests(unittest.TestCase):
    def setUp(self):
        self.c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
    def test_next_earliest_gaps(self):
        self.assertEqual(check_gap_selection(self.c,SPEC),SPEC["window_keys"])
    def test_only_shared_complete_windows(self):
        r=matched_summary(self.c)
        self.assertEqual(r["matched_windows"],12)
        for v in r["modes"].values():
            self.assertEqual(v["five_day"]["positions"],3)
            self.assertEqual(v["ten_day"]["positions"],3)
            self.assertEqual(v["five_day"]["net_usd"],-60)
            self.assertEqual(v["ten_day"]["net_usd"],-60)
            self.assertTrue(v["shared_fill_records_equal"])
        b=deepcopy(self.c)
        b["configurations"]["v2_5_fixed"]["fills"].append(b["configurations"]["v2_5_fixed"]["fills"][-1])
        with self.assertRaises(ValueError):matched_summary(b)
