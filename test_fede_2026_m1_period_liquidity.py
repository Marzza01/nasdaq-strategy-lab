import unittest
from datetime import datetime,timedelta
from copy import deepcopy
from fede_2026_m1_period_liquidity import inventory,from_observer
from fede_2026_model_review_contract import htf_history_plan
from fede_2026_source_schedule import NY
from fede_2026_bound_context_review import digest

MIN=timedelta(minutes=1)
def fixture(day,days):
    origin=datetime.fromisoformat(day+"T07:30:00").replace(tzinfo=NY)
    cut=origin+121*MIN
    ranges=htf_history_plan(origin,days)["ranges"]
    ranges=ranges[:-1]+[(ranges[-1][0],cut)]
    parts=[]
    for j,(start,end) in enumerate(ranges):
        px=100+10*j
        parts.append([dict(timestamp=start+i*MIN,open=px,high=px+1,low=px-1,close=px)
            for i in range((end-start)//MIN)])
    return dict(parts=parts,origin=origin,cut=cut,days=days)

class PeriodLiquidityTests(unittest.TestCase):
    def test_complete_week_and_daily_geometry(self):
        args=fixture("2026-08-20",10);r=inventory(**args)
        by={x["kind"]:x for x in r["references"] if x["kind"]!="daily_fvg"}
        self.assertEqual(set(by),{"PDH","PDL","PDCC","PWH","PWL"})
        self.assertEqual(by["PDH"]["lower_ticks"],764)
        self.assertEqual(by["PWH"]["period_dates"],["2026-08-10","2026-08-11","2026-08-12","2026-08-13","2026-08-14"])
        self.assertEqual(by["PWH"]["lower_ticks"],644)
        self.assertEqual(by["PDH"]["historical_2025_classification"],"ERL")
        self.assertIsNone(by["PWH"]["historical_2025_classification"])
        self.assertEqual(r["eligible_daily_triplets"],8)
        self.assertEqual(sum(x["kind"]=="daily_fvg" for x in r["references"]),8)
        self.assertTrue(all(x["definitive_2026_classification"] is None for x in r["references"]))
        self.assertFalse(r["execution_authorized"])
        short=inventory(**fixture("2026-08-20",5))
        self.assertIn("previous_full_week_incomplete_or_roll_inside",short["exclusions"])
        self.assertNotIn("PWH",[x["kind"] for x in short["references"]])
        args["parts"][-1].pop()
        with self.assertRaises(ValueError):inventory(**args)
    def test_holiday_and_roll(self):
        r=inventory(**fixture("2026-09-16",10))
        self.assertIn("previous_full_week_incomplete_or_roll_inside",r["exclusions"])
        self.assertEqual(r["completed_daily_sessions"],8)
        self.assertEqual(r["eligible_daily_triplets"],2)
        self.assertTrue(any(x["policy_roll_between_reference_and_decision"] for x in r["references"]))
        for x in r["references"]:
            if x["kind"]=="daily_fvg":
                self.assertFalse(x["period_dates"][0]<"2026-09-14"<=x["period_dates"][-1])
                self.assertNotIn("2026-09-07",x["period_dates"])
                self.assertNotIn("2026-09-08",x["period_dates"])
    def test_bound_actual_case(self):
        from test_fede_2026_m1_session_opening_context import ExpandedOpeningTests
        ExpandedOpeningTests.setUpClass();x=ExpandedOpeningTests
        args=dict(output=x.output,prefix_rows=x.rows,record_id=x.rid,htf_history=x.history)
        r=from_observer(**args)
        self.assertEqual(r["record_id"],x.rid)
        self.assertEqual(r["history_sha256"],x.history["payload_sha256"])
        self.assertEqual(r["completed_daily_sessions"],5)
        self.assertEqual(r["eligible_daily_triplets"],3)
        self.assertEqual(len({z["reference_id"] for z in r["references"]}),len(r["references"]))
        self.assertFalse(r["same_contract_authenticated"])
        late=deepcopy(args);late["htf_history"]["payload"]["available_at"]=x.output["payload"]["cut"]
        late["htf_history"]["payload_sha256"]=digest(late["htf_history"]["payload"])
        b=from_observer(**late)
        self.assertTrue(all(z["available_at"]==b["cut"] for z in b["references"]))
        self.assertTrue(set(z["reference_id"] for z in r["references"]).isdisjoint(z["reference_id"] for z in b["references"]))
        bad=deepcopy(args);bad["htf_history"]["payload"]["minutes"].pop()
        with self.assertRaises(ValueError):from_observer(**bad)
