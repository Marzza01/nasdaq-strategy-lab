import json,unittest
from fede_m1_offline_cohort_extension import select,aggregate,MANIFEST,SPEC
class ExtensionTests(unittest.TestCase):
    def test_frozen_nonoverlap(self):
        rows=json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"]
        a=[r for _,r in select(rows)]
        self.assertEqual(len(a),4)
        self.assertEqual(len({r["day"] for r in a}),2)
        self.assertTrue(all(r["day"]>SPEC["start_exclusive"] for r in a))
        self.assertEqual(a,[r for _,r in select(list(reversed(rows)))])
        with self.assertRaises(ValueError):select(rows+[rows[0]])
    def test_coverage_and_metrics(self):
        w=dict(status="complete",bars=420,common={"candidates":5},fixed_exclusions={"x":2},
            counts={k:{"offline_bracket_scenario":1} for k in SPEC["modes"]},
            fills={k:[{"net_usd":-10}] for k in SPEC["modes"]})
        x=aggregate([w,dict(status="missing_history")])
        self.assertEqual((x["complete_windows"],x["missing_windows"],x["processed_bars"]),(1,1,420))
        self.assertEqual(x["summaries"]["fixed"]["net_usd"],-10)
        self.assertEqual(x["common"]["candidates"],5)
        self.assertIsNone(aggregate([])["summaries"]["fixed"]["win_rate"])
