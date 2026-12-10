import unittest,json
from datetime import datetime,date,timedelta,timezone
from fede_historical_journal_review import review_day,build,PUBLIC

T=datetime(2025,7,3,14,tzinfo=timezone.utc)
def fixture():
    def fill(minute,price,contracts,commission):
        at=T+timedelta(minutes=minute)
        return dict(at=at,known_at=at,evidence_ref="synthetic_fill",price=price,contracts=contracts,commission_usd=commission)
    tr=dict(trade_id="synthetic_1",side=1,order=dict(type="market",requested_at=T,limit_price=None,contracts=4,evidence_ref="synthetic_order"),
        entry_fill=fill(1,100,4,"2"),exit_fills=[fill(2,101,1,"0.5"),fill(3,102,3,"1.5")],planned_risk_usd="20",
        setup_rating="A",analysis_notes="manual notes",stop_reference="selected low",target_reference="selected high",management_notes=None)
    return dict(day=date(2025,7,3),session="NY_AM",as_of=T+timedelta(minutes=4),status="trades_reported",
      reason=None,context={"daily_bias":"bullish","confluences":["sweep","IFVG"],"emotional_state":"calm",
                           "mistake_tags":[],"ideal_trade_review":"separate counterfactual"},trades=[tr],evidence_ref="synthetic")
class JournalTests(unittest.TestCase):
    def test_closed_net_rr_and_provenance(self):
        r=review_day(**fixture());t=r["supplied_trade_reviews"][0]
        self.assertEqual((t["closed_gross_usd"],t["closed_allocated_cost_usd"],t["closed_net_usd"]),(14,4,10))
        self.assertEqual(t["closed_contract_weighted_points"],7)
        self.assertEqual(t["realized_net_R_on_supplied_initial_risk"],.5)
        self.assertEqual(t["final_exit_at"],(T+timedelta(minutes=3)).isoformat())
        self.assertEqual(t["entry_fill"]["evidence_ref"],"synthetic_fill")
        self.assertEqual(t["exit_fills"][0]["commission_usd"],"1/2")
        self.assertFalse(t["fills_authenticated"])
        self.assertFalse(r["execution_authorized"])
        self.assertFalse(r["tradepath_submission"])
        self.assertEqual(r["context"]["ideal_trade_review"],"separate counterfactual")
    def test_partial_and_unknown_risk(self):
        q=fixture();q["trades"][0]["exit_fills"].pop()
        t=review_day(**q)["supplied_trade_reviews"][0]
        self.assertEqual((t["remaining_contracts"],t["closed_net_usd"],t["unallocated_entry_fee_usd"]),(3,1,1.5))
        self.assertIsNone(t["realized_net_R_on_supplied_initial_risk"])
        self.assertIsNone(t["final_exit_at"])
        q=fixture();q["trades"][0]["planned_risk_usd"]=None
        self.assertIsNone(review_day(**q)["supplied_trade_reviews"][0]["realized_net_R_on_supplied_initial_risk"])
    def test_no_trade_is_not_missing_record(self):
        q=fixture();q.update(trades=[],status="no_trade_reported",reason="no clear setup")
        r=review_day(**q);self.assertEqual(r["supplied_trade_reviews"],[])
        self.assertFalse(r["no_trade_independently_verified"])
        self.assertFalse(r["complete_day_verified"])
        q["reason"]=None
        with self.assertRaisesRegex(ValueError,"reason"):review_day(**q)
        q["status"]="unresolved";self.assertEqual(review_day(**q)["reported_status"],"unresolved")
        q["status"]="trades_reported"
        with self.assertRaisesRegex(ValueError,"inconsistent"):review_day(**q)
    def test_unverified_rating_and_context(self):
        q=fixture();q["context"]={};q["trades"][0]["setup_rating"]=None
        r=review_day(**q);self.assertTrue(all(v is None for v in r["context"].values()))
        self.assertIsNone(r["supplied_trade_reviews"][0]["setup_rating"])
        q["context"]={"mistake_tags":["x","x"]}
        with self.assertRaisesRegex(ValueError,"Duplicate"):review_day(**q)
        q["context"]={"unknown":True}
        with self.assertRaisesRegex(ValueError,"Unknown"):review_day(**q)
    def test_dates_duplicates_risk(self):
        q=fixture();q["day"]=date(2025,7,2)
        with self.assertRaisesRegex(ValueError,"outside"):review_day(**q)
        q=fixture();q["day"]=date(2025,7,4)
        with self.assertRaisesRegex(ValueError,"Future"):review_day(**q)
        q=fixture();q["trades"].append(q["trades"][0])
        with self.assertRaisesRegex(ValueError,"duplicate"):review_day(**q)
        q=fixture();q["trades"][0]["planned_risk_usd"]="0"
        with self.assertRaisesRegex(ValueError,"Positive"):review_day(**q)
    def test_fill_validation_reused(self):
        q=fixture();q["trades"][0]["exit_fills"][1]["contracts"]=4
        with self.assertRaisesRegex(ValueError,"excess"):review_day(**q)
        q=fixture();q["trades"][0]["exit_fills"][0]["known_at"]=q["as_of"]+timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"fill evidence"):review_day(**q)
    def test_protocol_and_inventory(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        a=r["historical_protocol_addendum"]
        self.assertTrue(a["full_setup_separate"]);self.assertFalse(a["sweep_alone_sufficient_confirmed"])
        self.assertEqual(a["pending_worksheet_rows"],6);self.assertEqual(a["populated_manual_fields"],0)
        self.assertFalse(a["universal_five_step_rule_confirmed"]);self.assertFalse(a["symmetric_protection_confirmed"])
        self.assertEqual(len(r["coverage"]),8);self.assertFalse(r["external_integration"])
        self.assertFalse(r["execution_authorized"])
