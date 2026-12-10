import unittest,json,tempfile
from pathlib import Path
from datetime import date
from copy import deepcopy
from fede_local_opportunity_calendar import month_view,build,PUBLIC
from fede_local_opportunity_store import OpportunityStore
from test_fede_day33_opportunity_review import fixture,ev

class CalendarTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.db=OpportunityStore(Path(tmp.name)/"calendar.sqlite3");self.addCleanup(self.db.close)
    def view(self,origin="simulation",year=2025,month=3):
        return month_view(store=self.db,origin=origin,year=year,month=month)
    def test_empty_days_not_no_trade(self):
        r=self.view()
        self.assertEqual(len(r["days"]),31);self.assertEqual(r["record_count"],0)
        for d in r["days"]:
            self.assertEqual(d["record_status"],"no_records")
            self.assertFalse(d["no_trade_day_confirmed"])
            self.assertFalse(d["session_coverage_verified"])
            self.assertIsNone(d["actual_trade_count"])
    def test_multiple_entries_latest_only(self):
        q=fixture();self.db.save(record=q,expected_revision=0)
        q["fields"]["grade"]=ev("B");self.db.save(record=q,expected_revision=1,revision_reason="correction")
        b=deepcopy(q);b["opportunity_id"]="another";b["disposition"]=ev("ideal_counterfactual")
        self.db.save(record=b,expected_revision=0)
        r=self.view();d=r["days"][9]
        self.assertEqual(r["record_count"],2);self.assertEqual(d["entry_count"],2)
        self.assertEqual(d["reported_dispositions"]["not_taken_reported"],1)
        self.assertEqual(d["reported_dispositions"]["ideal_counterfactual"],1)
        self.assertEqual([x["revision"] for x in d["entries"] if x["opportunity_id"]==q["opportunity_id"]],[2])
        self.assertFalse(d["no_trade_day_confirmed"]);self.assertIsNone(r["pnl"])
    def test_origins_and_month_filter(self):
        q=fixture()
        for scope in ("simulation","source_example","personal_report"):
            q["origin"]=ev(scope);self.db.save(record=q,expected_revision=0)
        q["origin"]=ev("simulation");q["opportunity_id"]="feb";q["day"]=date(2025,2,28)
        self.db.save(record=q,expected_revision=0)
        self.assertEqual(self.view()["record_count"],1)
        self.assertEqual(self.view(origin="personal_report")["record_count"],1)
        self.assertEqual(self.view(month=2)["days"][-1]["entry_count"],1)
    def test_leap_year_and_alignment(self):
        r=self.view(year=2024,month=2)
        self.assertEqual(len(r["days"]),29)
        self.assertEqual(r["calendar_weeks"][0],[0,0,0,1,2,3,4])
        self.assertEqual(len(self.view(year=2025,month=2)["days"]),28)
    def test_validation(self):
        for kwargs in ({"origin":""},{"year":0},{"year":True},{"month":13},{"month":0}):
            with self.assertRaises(ValueError):self.view(**kwargs)
    def test_manifest(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertFalse(build()["execution_authorized"])
