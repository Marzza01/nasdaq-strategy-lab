import json
import unittest
from datetime import datetime,timedelta,timezone
from fede_2026_asia_pm_local_leg_path import build,PUBLIC,pivot_anchor,reclaim_anchors,evaluate,CONFIGS,ANCHORS

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)

class LocalLegTests(unittest.TestCase):
    def test_reproducible(self):
        r,days=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts"],{"inversions":2573,"formation_any_all_geometric":1697,
                                     "inversion_bar_start_any_all_geometric":732})
        for anchor,expected in zip(ANCHORS,([1255,1239,349,291,151,77,198,225],[341,423,230,193,143,90,103,115])):
            configs=r["configurations"][anchor]
            self.assertEqual(list(configs),list(CONFIGS))
            self.assertEqual([v["all_geometric_inversions"] for v in configs.values()],expected)
            for v in configs.values():
                self.assertEqual(sum(v.get(k,0) for k in ("unavailable","trigger_in_leg","trigger_outside_leg")),2573)
                self.assertLessEqual(v["all_geometric_inversions"],v["opposing_only_geometric_inversions"])
                self.assertLessEqual(v["all_geometric_inversions"],v["trigger_in_leg"])
        for day in days:
            for row in day["records"]:
                self.assertIsNone(row["selected_leg"])
                self.assertIsNone(row["selected_model"])
                self.assertFalse(row["execution_authorized"])
                for phase,cut in (("formation",row["created"]),("inversion_bar_start",row["decision"]-row["tf"])):
                    for v in row["anchors"][phase].values():
                        a=v["anchor"]
                        if a is None:
                            self.assertEqual(v["state"],"unavailable")
                            continue
                        self.assertLessEqual(a["start"],a["available"])
                        self.assertLessEqual(a["available"],cut)
                        for t in v["targets"]:
                            for mode in t["modes"].values():
                                for d in mode.values():
                                    if d["unique_trigger"]:
                                        self.assertEqual(d["count"],1)
                                        self.assertEqual(v["state"],"trigger_in_leg")
        self.assertFalse(r["source_leg_adjudicated"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
        ex=r["bounded_MNQ_source_example_diagnostic"]
        self.assertEqual(ex["M1"]["configs"]["1m_w1"]["same_close_inversions_in_leg"],0)
        self.assertIsNone(ex["M1"]["configs"]["1m_w2"]["same_close_inversions_in_leg"])
        self.assertTrue(all(v["same_close_inversions_in_leg"]==1 for v in ex["M2"]["configs"].values()))

    def test_confirmed_pivot_and_opposing_side(self):
        refs=[{"pivot":2,"available":4,"side":-1},{"pivot":3,"available":5,"side":1},
              {"pivot":6,"available":8,"side":-1}]
        self.assertIsNone(pivot_anchor(refs,3,-1))
        self.assertEqual(pivot_anchor(refs,7,-1),{"start":2,"available":4})
        self.assertEqual(pivot_anchor(refs,7,1),{"start":3,"available":5})
        self.assertEqual(pivot_anchor(refs,8,-1),{"start":6,"available":8})

    def test_reclaim_tie_and_future(self):
        rows=[{"penetration":2,"reclaim":4},{"penetration":6,"reclaim":9},
              {"penetration":7,"reclaim":9}]
        self.assertEqual(reclaim_anchors(rows,3),(None,None))
        self.assertEqual(reclaim_anchors(rows,8),({"start":1,"available":4},{"start":4,"available":4}))
        self.assertEqual(reclaim_anchors(rows,9),(None,{"start":9,"available":9}))

    def test_whole_triplet_and_no_future_zone(self):
        trigger=(ORIGIN+timedelta(minutes=5),-1,100,102)
        z={"formed":trigger[0],"direction":-1,"lower":100,"upper":102,
           "first_touch":None,"first_edge":None}
        future=dict(z,formed=ORIGIN+timedelta(minutes=9),lower=103,upper=104)
        args=(ORIGIN,{"start":2,"available":4},6,1,1,trigger,99,[{"price":105}])
        a=evaluate([z],*args)
        self.assertEqual(a,evaluate([z,future],*args))
        self.assertEqual(a["state"],"trigger_in_leg")
        self.assertTrue(a["targets"][0]["modes"]["all"]["geometric"]["unique_trigger"])
        b=evaluate([z],ORIGIN,{"start":3,"available":4},6,1,1,trigger,99,[{"price":105}])
        self.assertEqual(b["state"],"trigger_outside_leg")
        with self.assertRaisesRegex(ValueError,"Noncausal"):
            evaluate([z],ORIGIN,{"start":2,"available":7},6,1,1,trigger,99,[])
