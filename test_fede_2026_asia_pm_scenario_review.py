import copy
import json
import unittest
from datetime import datetime, timedelta, timezone
from fede_2026_asia_pm_scenario_review import build, PUBLIC, JOIN, index_join, inversion_key, scan_day, OPEN, END

class AsiaScenarioReviewTests(unittest.TestCase):
    def test_real_cohort_reproducible(self):
        r,days=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts"],{
            "dates":132,"dates_with_inversions":132,"dates_with_linked_inversions":112,
            "dates_with_unlinked_inversions":127,"decision_batches":2135,
            "multi_candidate_batches":353,"mixed_direction_batches":7,
            "batches_with_only_unlinked_inversions":1253,"inversions":2573,
            "linked_inversions":1065,"unlinked_inversions":1508,"linked_associations":1174,
            "unlinked_before_any_opening_range_breach":887})
        self.assertEqual(r["by_tf"],{"1":{"linked":865,"unlinked":1259},
            "5":{"linked":161,"unlinked":196},"15":{"linked":39,"unlinked":53}})
        self.assertEqual(r["by_opening_range_breach"]["neither"],{"linked":13,"unlinked":887})
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
        self.assertFalse(r["ny_model_cutoffs_transferred_to_asia"])
        self.assertTrue(r["all_model_states_unresolved"])
        self.assertFalse(r["raw_prices_published"])
        for day in days:
            self.assertFalse(day["session_review_complete"])
            batches=day["decision_batches"]
            self.assertEqual([b["decision"] for b in batches],sorted({b["decision"] for b in batches}))
            for b in batches:
                self.assertEqual((b["m1"],b["m2"],b["m3"]),("unresolved",)*3)
                self.assertIsNone(b["trade_already_taken"])
                self.assertIsNone(b["day_conditions_good"])
                self.assertFalse(b["review"]["execution_authorized"])
                self.assertIsNone(b["review"]["selected_scenario_for_manual_review"])
                for x in b["candidates"]:
                    inversion_key(day["research_date"],x["tf"],x["created"],b["decision"],x["direction"])
                    self.assertIsNone(x["model"])
                    self.assertTrue(x["geometry_only"])
                    self.assertIsNone(x["manual_evidence"])
                    for l in x["linked_levels"]:
                        self.assertLessEqual(l["penetration"],l["reclaim"])
                        self.assertLessEqual(l["reclaim"],b["decision"])

    def test_reject_duplicate_or_promoted_inputs(self):
        r=json.loads(JOIN.read_text(encoding="utf-8"))[0]
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            index_join([r,r])
        for field,value in (("m2","available"),("trade_already_taken",False),
                            ("execution_authorized",True),("selected_target",100)):
            x=dict(r,**{field:value})
            with self.assertRaises(ValueError):
                index_join([x])

    def test_cutoff_and_clock_validation(self):
        for tf,created,cut,side in ((5,121,125,1),(1,119,119,1),(1,120,END,1),
                                    (1,120,121,0),(2,120,122,1)):
            with self.assertRaises(ValueError):
                inversion_key("fixture",tf,created,cut,side)

    def test_future_bars_do_not_change_prior_batches(self):
        start=datetime(2026,8,2,22,tzinfo=timezone.utc)
        def bar(i,p):
            return {"timestamp":start+timedelta(minutes=i),"open":p,"high":p+1,"low":p-1,"close":p}
        bars=[bar(i,100) for i in range(END)]
        # Bullish gap created at 20:02, inverted by a later completed bar.
        bars[OPEN+1]=bar(OPEN+1,104)
        bars[OPEN+2]=bar(OPEN+2,106)
        bars[OPEN+3]=bar(OPEN+3,98)
        first,_=scan_day("fixture",bars,{})
        cutoff=OPEN+5
        prefix=[b for b in first if b["decision"]<=cutoff]
        self.assertTrue(prefix)
        modified=copy.deepcopy(bars)
        for i in range(cutoff,END):
            modified[i]=bar(i,120 if i%2 else 80)
        second,_=scan_day("fixture",modified,{})
        self.assertEqual(prefix,[b for b in second if b["decision"]<=cutoff])
        self.assertTrue(all(x["model"] is None for b in prefix for x in b["candidates"]))
