import json
import unittest
from datetime import date,datetime,timedelta,timezone
from copy import deepcopy
from fede_day33_opportunity_review import review_opportunity,review_batch,build,PUBLIC,GROUPS

T=datetime(2025,3,10,16,tzinfo=timezone.utc)
def ev(v,at=T):
    return {"value":v,"available_at":at,"evidence_ref":"synthetic review"}
def fixture():
    return dict(day=date(2025,3,10),session="NY_AM",opportunity_id="synthetic-1",
      as_of=T,origin=ev("simulation"),disposition=ev("not_taken_reported"),
      fields={"grade":ev("A+"),"reported_rrr":ev("1:3"),"rrr_interpretation":ev("unknown"),
       "reported_risk_percent":ev("0"),"reported_outcome":ev("none"),
       "reported_clock":ev("09:45"),"bias":ev("bearish"),"abstention_reason":ev("unclear gap"),
       "after_chart_refs":ev({"1m_3m":["local-chart-a","local-chart-b"],"5m":[]}),
       "ideal_chart_refs":ev(["ideal-chart"]),"confluences":ev(["IFVG","SMT"])})

class OpportunityTests(unittest.TestCase):
    def test_no_trade_grade_rrr_and_charts(self):
        r=review_opportunity(**fixture());f=r["fields"]
        self.assertEqual((f["grade"],f["reported_rrr"],f["reported_risk_percent"]),("A+","1:3","0"))
        self.assertEqual(f["after_chart_refs"]["5m"],[])
        self.assertIsNone(f["after_chart_refs"]["15m"])
        self.assertEqual(set(f["after_chart_refs"]),set(GROUPS))
        self.assertEqual(len(f["after_chart_refs"]["1m_3m"]),2)
        self.assertIsNone(f["event_at"]);self.assertIsNone(r["realized_net_R"])
        self.assertIsNone(r["actual_fill"]);self.assertIsNone(r["pnl_usd"])
        self.assertFalse(r["execution_authorized"])
    def test_reported_loss_not_actual_execution(self):
        q=fixture();q["disposition"]=ev("taken_reported")
        q["fields"].update(reported_outcome=ev("loss"),reported_rrr=ev("1:2.5"),
                           planned_rrr=ev({"risk":"2","reward":"5"}))
        r=review_opportunity(**q)
        self.assertEqual(r["fields"]["grade"],"A+")
        self.assertEqual(r["fields"]["planned_rrr"]["reward_per_risk"],"5/2")
        self.assertIsNone(r["actual_trade_id"]);self.assertIsNone(r["realized_net_R"])
    def test_unknown_fields_and_reason(self):
        q=fixture();q["fields"]={}
        r=review_opportunity(**q)
        self.assertTrue(all(v is None for v in r["fields"].values()))
        self.assertTrue(r["abstention_reason_pending"])
        self.assertEqual(r["field_evidence"],{})
    def test_trigger_contradiction_and_availability(self):
        q=fixture();q["fields"]["trigger_review"]=ev({"state":"contradictory","notes":"tag and correction differ"})
        r=review_opportunity(**q)
        self.assertEqual(r["fields"]["trigger_review"]["state"],"contradictory")
        self.assertFalse(r["source_trigger_confirmed"])
        self.assertEqual(r["field_evidence"]["trigger_review"]["available_at"],T.isoformat())
        q["fields"]["trigger_review"]["available_at"]=T+timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"Future"):review_opportunity(**q)
    def test_aware_time_and_raw_label(self):
        q=fixture();local=datetime(2025,3,10,9,45,tzinfo=timezone(timedelta(hours=-4)))
        q["fields"]["event_at"]=ev(local)
        r=review_opportunity(**q)
        self.assertEqual(r["fields"]["event_at"],local.astimezone(timezone.utc).isoformat())
        q["fields"]["reported_clock"]=ev("10:00")
        with self.assertRaisesRegex(ValueError,"differs"):review_opportunity(**q)
        q["fields"]["reported_clock"]=ev("25:00")
        with self.assertRaises(ValueError):review_opportunity(**q)
    def test_no_trade_rejects_realized_outcome(self):
        q=fixture();q["fields"]["reported_outcome"]=ev("win")
        with self.assertRaisesRegex(ValueError,"Unexecuted"):review_opportunity(**q)
        q=fixture();q["fields"]["rrr_interpretation"]=ev("realized_reported")
        with self.assertRaisesRegex(ValueError,"Unexecuted"):review_opportunity(**q)
        q=fixture();q["disposition"]=ev("ideal_counterfactual")
        q["fields"]["reported_outcome"]=ev("loss")
        with self.assertRaisesRegex(ValueError,"Unexecuted"):review_opportunity(**q)
    def test_validation_boundaries(self):
        q=fixture();q["fields"]["reported_risk_percent"]=ev("-1")
        with self.assertRaisesRegex(ValueError,"Negative"):review_opportunity(**q)
        q=fixture();q["fields"]["planned_rrr"]=ev({"risk":0,"reward":3})
        with self.assertRaisesRegex(ValueError,"Positive"):review_opportunity(**q)
        q=fixture();q["fields"]["after_chart_refs"]=ev({"2m":["x"]})
        with self.assertRaisesRegex(ValueError,"Unknown chart"):review_opportunity(**q)
        q=fixture();q["fields"]["grade"]=ev(None)
        with self.assertRaisesRegex(ValueError,"Omit"):review_opportunity(**q)
        q=fixture();q["origin"]=ev("simulation",T+timedelta(seconds=1))
        with self.assertRaisesRegex(ValueError,"Future"):review_opportunity(**q)
    def test_batch_no_aggregation_and_ids(self):
        q=fixture();b=deepcopy(q);b["opportunity_id"]="synthetic-2"
        b["disposition"]=ev("ideal_counterfactual")
        r=review_batch([q,b]);self.assertEqual(r["opportunity_count"],2)
        self.assertIsNone(r["actual_trade_count_inferred"]);self.assertIsNone(r["pnl_aggregation"])
        with self.assertRaisesRegex(ValueError,"Duplicate"):review_batch([q,q])
    def test_manifest_no_backdating(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(r["source_case_documentary_summaries"]),4)
        self.assertEqual(r["source_case_documentary_summaries"][-1]["trigger_review"],"contradictory")
        self.assertTrue(all(x["actual_fill"] is None and x["decision_time_fields"] is None for x in r["source_case_documentary_summaries"]))
        self.assertFalse(r["source_case_adjudicated"]);self.assertFalse(r["persistence_integrated"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
