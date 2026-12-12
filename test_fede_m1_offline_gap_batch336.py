import json,unittest
from copy import deepcopy
from fede_m1_offline_gap_batch336 import SPEC,PRIOR_REGISTRY,check_gap_selection,matched_summary
class Gap336Tests(unittest.TestCase):
    def test_frozen_next_gaps(self):
        c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        self.assertEqual(check_gap_selection(c,SPEC),SPEC["window_keys"])
        with self.assertRaises(ValueError):
            check_gap_selection(c,dict(SPEC,window_keys=list(reversed(SPEC["window_keys"]))))
    def test_prior_matched_summary(self):
        c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        r=matched_summary(c)
        self.assertEqual(r["matched_windows"],16)
        for m in r["modes"].values():
            self.assertEqual(m["shared_positions"],4)
            self.assertEqual(m["shared_net_delta_usd"],0)
            self.assertEqual(m["five_day"]["net_usd"],-100)
        bad=deepcopy(c);bad["v2_matched_complete_windows"]+=1
        with self.assertRaises(ValueError):matched_summary(bad)
