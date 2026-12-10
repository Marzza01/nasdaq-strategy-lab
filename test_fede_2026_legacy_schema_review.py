import unittest,json,sys
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from fede_2026_legacy_schema_review import review_adjudication,review_reservation,build,PUBLIC,DOCS,clock

sys.path.insert(0,str(DOCS))
try:
    from test_fede_2026_model_adjudication import valid_record
finally:
    sys.path.remove(str(DOCS))

CUT=datetime(2026,9,26,5,tzinfo=timezone.utc)

def shifted(model,session,entry):
    q=valid_record(model)
    old=clock(q["entry"]["timestamp"]);new=clock(entry)
    delta=new-old
    for section,key in (("entry","timestamp"),("chart_evidence","captured_at"),
                        ("liquidity_take","timestamp"),("poi_reaction","timestamp"),
                        ("ifvg","timestamp"),("model_specific","expansion_timestamp"),
                        ("model_specific","pullback_timestamp")):
        if key in q[section]:q[section][key]=(clock(q[section][key])+delta).isoformat()
    q["session"]=session
    return q

def row(**updates):
    r={"trading_date":"2026-09-25","session":"ASIA","trade_id":"synthetic-request",
       "risk_fraction":"0.006","outcome":"TP","entry_timestamp":"2026-09-26T00:15:00+00:00"}
    r.update(updates);return r

class CompatibilityTests(unittest.TestCase):
    def review(self,q,**kwargs):
        return review_adjudication(record=q,as_of=CUT,**kwargs)
    def test_confirmed_legacy_not_causal(self):
        for model in ("M1","M2","M3"):
            q=valid_record(model);before=deepcopy(q)
            r=self.review(q,record_known_at=q["entry"]["timestamp"])
            self.assertEqual(q,before)
            self.assertTrue(r["legacy_confirmed_shape"])
            self.assertEqual(r["clock_review"]["compatible_root_session"],"NY_AM")
            self.assertEqual(r["status"],"abstain_or_review")
            self.assertTrue(all(v is None for fields in r["root_conditions"].values() for v in fields.values()))
            self.assertTrue(all(v is None for v in r["root_opportunities"].values()))
            self.assertEqual(r["root_execution_reports"],[])
            self.assertIsNone(r["root_budget_plan"])
            self.assertFalse(r["negative_evidence_inferred"])
            self.assertEqual(r["source_assertions_promoted"],0)
    def test_legacy_morning_excluded_even_with_confirmed_shape(self):
        q=shifted("M1","ASIA","2026-09-25T08:30:00-04:00")
        r=self.review(q)
        self.assertTrue(r["legacy_confirmed_shape"])
        self.assertIn("legacy_morning_asia_excluded",r["blockers"])
        self.assertIsNone(r["clock_review"]["compatible_root_session"])
    def test_evening_only_clock_compatible(self):
        q=shifted("M2","ASIA","2026-09-26T00:15:00Z")
        r=self.review(q)
        self.assertEqual(r["clock_review"]["compatible_root_session"],"ASIA_PM")
        self.assertEqual(r["clock_review"]["ny_civil_date"],"2026-09-25")
        self.assertFalse(r["clock_review"]["session_identity_migrated"])
        self.assertFalse(r["execution_authorized"])
    def test_conflicting_label_and_exact_end(self):
        q=shifted("M1","NY_AM","2026-09-25T20:00:00-04:00")
        self.assertIn("declared_session_conflicts_with_clock",self.review(q)["blockers"])
        q=shifted("M1","ASIA","2026-09-25T21:30:00-04:00")
        self.assertIn("outside_source_operating_window",self.review(q)["blockers"])
        q=shifted("M1","ASIA","2026-09-25T19:45:00-04:00")
        self.assertIn("outside_source_operating_window",self.review(q)["blockers"])
    def test_missing_and_retrospective_evidence(self):
        q=valid_record()
        self.assertIn("record_availability_unresolved",self.review(q)["blockers"])
        q["chart_evidence"]["captured_at"]="2026-09-26T06:00:00Z"
        r=self.review(q,record_known_at="2026-09-26T07:00:00Z")
        for b in ("chart_captured_after_claimed_entry","chart_captured_after_review_cutoff",
                  "record_available_after_review_cutoff","record_available_after_claimed_entry"):
            self.assertIn(b,r["blockers"])
        r=self.review(q,record_known_at=q["entry"]["timestamp"])
        self.assertIn("record_availability_precedes_chart_capture",r["blockers"])
    def test_naive_entry_and_invalid_cutoff(self):
        q=valid_record();q["entry"]["timestamp"]="2026-09-25T09:31:10"
        r=self.review(q);self.assertIn("legacy_schema_invalid",r["blockers"])
        self.assertIn("entry_clock_unresolved",r["blockers"])
        with self.assertRaises(ValueError):review_adjudication(record=q,as_of=datetime(2026,9,25))
    def test_pending_and_rejected_not_negative_evidence(self):
        for decision in ("PENDING","REJECTED"):
            q=valid_record();q["decision"]=decision
            r=self.review(q)
            self.assertIn("legacy_not_confirmed",r["blockers"])
            self.assertTrue(all(v is None for v in r["root_opportunities"].values()))
    def test_reservation_not_execution_even_with_tp(self):
        r=review_reservation(row=row(),as_of=CUT)
        self.assertEqual(r["clock_review"]["compatible_root_session"],"ASIA_PM")
        self.assertEqual(r["legacy_reported_outcome"],"TP")
        self.assertIn("reservation_is_not_authenticated_execution",r["blockers"])
        self.assertEqual(r["root_execution_reports"],[])
        self.assertIsNone(r["root_budget_consumed"])
        self.assertIsNone(r["actual_trade_count"])
    def test_reservation_date_risk_and_clock(self):
        r=review_reservation(row=row(trading_date="2026-09-26",risk_fraction="NaN"),as_of=CUT)
        self.assertIn("legacy_date_conflicts_with_ny_civil_date",r["blockers"])
        self.assertIn("legacy_risk_fraction_invalid",r["blockers"])
        r=review_reservation(row=row(entry_timestamp=None,outcome=None),as_of=CUT)
        self.assertIn("entry_clock_unresolved",r["blockers"])
    def test_report_preserves_historical_tables(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual([x["morning_asia_excluded"] for x in r["historical_tables"]],[167,1,132])
        self.assertEqual([x["converted_rows"] for x in r["historical_tables"]],[0,0,0])
        self.assertFalse(r["actual_private_ledger_accessed"])
        self.assertEqual(r["source_assertions_promoted"],0)
