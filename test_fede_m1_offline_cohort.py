import unittest
import json
from fede_m1_offline_cohort import select,summary,MANIFEST,MODES
class CohortTests(unittest.TestCase):
    def test_selection(self):
        rows=json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"]
        chosen=select(rows)
        self.assertEqual(len(chosen),4)
        self.assertEqual(len({r["day"] for _,r in chosen}),2)
        self.assertEqual([r["start"] for _,r in chosen],sorted(r["start"] for _,r in chosen))
        self.assertEqual([r for _,r in chosen],[r for _,r in select(list(reversed(rows)))])
    def test_metrics(self):
        self.assertEqual(summary([])["win_rate"],None)
        self.assertEqual(summary([10,-6,-5,3,0])["closed_position_drawdown_usd"],11)
        self.assertEqual(summary([10,-6,-5,3,0])["net_usd"],2)
        self.assertEqual(summary([10,-6,-5,3,0])["wins"],2)
        self.assertEqual(len(set(MODES.values())),3)
