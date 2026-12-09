import json
import unittest
from fede_2026_asia_pm_delivery_origin import build,PUBLIC,opposite_run,leg_origins,close_observations,LEVELS,FREEZES

def bar(o,c):
    return {"open":o,"close":c}

class DeliveryOriginTests(unittest.TestCase):
    def test_opposite_run_cutoff_and_doji(self):
        bars=[bar(100,103),bar(103,105),bar(105,105),bar(105,106),bar(106,104)]
        a=opposite_run(bars,1,2,-1)
        self.assertEqual((a["start"],a["last"],a["available"],a["length"]),(0,1,2,2))
        self.assertFalse(a["ended_by_freeze"])
        self.assertIsNone(a["levels"]["next_completed_candle_open"])
        self.assertEqual(a,opposite_run(bars[:2],1,2,-1))
        b=opposite_run(bars,1,5,-1)
        self.assertEqual((b["start"],b["last"],b["available"],b["length"]),(3,3,4,1))
        self.assertTrue(b["ended_by_freeze"])
        self.assertEqual(b["next_open_available"],5)
        self.assertEqual(leg_origins(b,1,5)["one_preceding_bar"],{"start":2,"available":5})
        self.assertIsNone(leg_origins(a,1,2)["one_preceding_bar"])
        self.assertIsNone(opposite_run(bars,1,0,-1))
        self.assertEqual(opposite_run(bars,1,5,1)["start"],4)

    def test_close_strict_and_tf_cutoff(self):
        bars=[bar(100,104),bar(105,106),bar(107,105),bar(105,100),bar(100,99)]
        run=opposite_run(bars,5,10,-1)
        self.assertIsNone(run["levels"]["next_completed_candle_open"])
        result=close_observations(bars,5,10,20,-1,run)
        self.assertEqual(result["first_opposite_open"]["state"],"not_observed")
        self.assertEqual(result["last_opposite_open"],{"state":"same_decision","first_postfreeze_close":20})
        self.assertEqual(result["last_opposite_close"],{"state":"strictly_before_decision","first_postfreeze_close":15})
        self.assertEqual(result["next_completed_candle_open"]["state"],"unavailable")
        self.assertEqual(close_observations(bars,5,10,20,-1,run),close_observations(bars[:4],5,10,20,-1,run))
        # For a nonaligned freeze, the straddling completed bar must not count.
        self.assertEqual(close_observations(bars,5,11,15,-1,run)["last_opposite_close"]["state"],"not_observed")

    def test_reproducible_full_cohort(self):
        r,days=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts"],{"inversions":2573})
        self.assertEqual(r["dates"],132)
        for freeze,expected in zip(FREEZES,((1227,1758,574,2491),(309,442,1499,1469))):
            values=r["by_freeze_and_tf"][freeze].values()
            self.assertEqual(tuple(sum(v[k] for v in values) for k in (
                "run_start_geometric_inversions","one_preceding_bar_geometric_inversions",
                "next_open_differs_from_last_close","different_level_states")),expected)
        ex=r["bounded_MNQ_source_example_diagnostic"]
        self.assertEqual([v["retained_triplets"] for v in ex["M1"]["origins"].values()],[0,1])
        self.assertEqual([v["retained_triplets"] for v in ex["M2"]["origins"].values()],[1,1])
        for day in days:
            for row in day["records"]:
                self.assertFalse(row["execution_authorized"])
                self.assertIsNone(row["selected_origin"])
                self.assertIsNone(row["selected_cisd_level"])
                for phase,cut in (("formation",row["created"]),("inversion_bar_start",row["decision"]-row["tf"])):
                    v=row["views"][phase]
                    self.assertEqual(set(v["close_observations"]),set(LEVELS))
                    if v["run"]:
                        self.assertLessEqual(v["run"]["available"],cut)
                        if v["run"]["next_open_available"] is not None:
                            self.assertLessEqual(v["run"]["next_open_available"],cut)
                    for q in v["close_observations"].values():
                        if q["first_postfreeze_close"] is not None:
                            self.assertLess(cut,q["first_postfreeze_close"])
                            self.assertLessEqual(q["first_postfreeze_close"],row["decision"])
                    for o in v["origins"].values():
                        if o["anchor"] is not None:
                            self.assertLessEqual(o["anchor"]["available"],cut)
        self.assertFalse(r["definitive_cisd_rule_confirmed"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
