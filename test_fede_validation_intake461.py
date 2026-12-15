import unittest,json
from fede_validation_intake461 import fixture,inspect_v1 as inspect,build,PUBLIC
from fede_validation_intake461 import inspect as inspect_daily,known_dates_from_report,DATE_REPORT
class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.q=fixture();self.i=dict(files=[dict(file="old",sha256="e"*64,start="2026-12-01T00:00:00+00:00",end="2027-01-04T12:00:00+00:00")])
    def test_boundary_and_no_certification(self):
        r=inspect(self.q,self.i);self.assertTrue(r["metadata_screen_clear"]);self.assertFalse(r["holdout_certified"])
    def test_overlap_different_file(self):
        self.q["data"]["start"]="2027-01-04T11:59:59+00:00"
        r=inspect(self.q,self.i);self.assertIn("previously_exposed_time_envelope",r["blockers"]);self.assertEqual(r["exact_file_matches"],[])
    def test_same_hash_disjoint(self):
        self.q["data"]["file_sha256"]="e"*64
        self.assertIn("previously_exposed_file_identity",inspect(self.q,self.i)["blockers"])
    def test_freeze_and_missing(self):
        self.q["protocol"]["frozen_at"]=self.q["data"]["first_access_at"];self.q["data"]["permission_ref"]=None
        r=inspect(self.q,self.i);self.assertIn("freeze_not_before_first_access",r["blockers"]);self.assertIn("missing_data_permission_ref",r["blockers"])
    def test_unknown_clock(self):
        self.q["data"]["clock_basis"]="unknown"
        self.assertIn("clock_basis_unresolved",inspect(self.q,self.i)["blockers"])
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")));self.assertEqual(r["inventory"]["untouched_holdout_windows"],0)

class DailyIntakeTests(unittest.TestCase):
    def setUp(self):
        self.q=fixture()
        self.i=dict(files=[dict(file="old",sha256="e"*64,
            start="2027-01-04T12:00:00+00:00",end="2027-01-04T13:00:00+00:00")],
            known_exposed_ny_dates=[])
        self.q["data"].update(start="2027-01-04T14:00:00+00:00",end="2027-01-04T16:00:00+00:00")
    def test_disjoint_same_day(self):
        self.assertTrue(inspect(self.q,self.i)["metadata_screen_clear"])
        r=inspect_daily(self.q,self.i)
        self.assertFalse(r["metadata_screen_clear"])
        self.assertEqual(r["overlapping_exposed_envelopes"],[])
        self.assertEqual(r["overlapping_exposed_envelope_dates"],["old"])
        self.assertIn("previously_exposed_ny_civil_date",r["blockers"])
    def test_explicit_date_other_provider_contract(self):
        self.i.update(files=[],known_exposed_ny_dates=["2027-01-04"])
        self.q["data"].update(provider="other",contract="NQH7",cadence_seconds=1)
        r=inspect_daily(self.q,self.i)
        self.assertEqual(r["overlapping_known_ny_dates"],["2027-01-04"])
        self.assertFalse(r["metadata_screen_clear"])
    def test_midnight_half_open_winter(self):
        self.q["data"].update(start="2027-01-05T05:00:00+00:00",end="2027-01-05T06:00:00+00:00")
        self.assertTrue(inspect_daily(self.q,self.i)["metadata_screen_clear"])
        self.q["data"]["start"]="2027-01-05T04:59:59+00:00"
        self.assertFalse(inspect_daily(self.q,self.i)["metadata_screen_clear"])
    def test_midnight_half_open_summer(self):
        self.i.update(files=[],known_exposed_ny_dates=["2026-08-20"])
        self.q["data"].update(start="2026-08-21T03:00:00+00:00",end="2026-08-21T04:00:00+00:00")
        self.assertFalse(inspect_daily(self.q,self.i)["metadata_screen_clear"])
        self.q["data"].update(start="2026-08-21T04:00:00+00:00",end="2026-08-21T05:00:00+00:00")
        self.assertTrue(inspect_daily(self.q,self.i)["metadata_screen_clear"])
    def test_missing_dates(self):
        self.i=dict(files=[])
        self.assertIn("missing_known_ny_date_inventory",inspect_daily(self.q,self.i)["blockers"])
    def test_invalid_dates(self):
        for dates in (["20270104"],["2027-02-30"],["2027-01-04","2027-01-04"],"2027-01-04"):
            with self.subTest(dates=dates), self.assertRaises(ValueError):
                inspect_daily(self.q,dict(files=[],known_exposed_ny_dates=dates))
    def test_clear_is_not_certified(self):
        r=inspect_daily(self.q,dict(files=[],known_exposed_ny_dates=[]))
        self.assertTrue(r["metadata_screen_clear"])
        self.assertFalse(r["inventory_exhaustive"])
        self.assertFalse(r["holdout_certified"])
        self.assertFalse(r["performance_validated"])
        self.assertFalse(r["execution_authorized"])
    def test_pinned_date_report(self):
        raw=DATE_REPORT.read_bytes()
        dates=known_dates_from_report(raw)
        self.assertEqual(dates,known_dates_from_report(raw.replace(b"\r\n",b"\n")))
        self.assertGreaterEqual(len(dates),132)
        self.assertIn("2026-08-20",dates)
        with self.assertRaises(ValueError):
            known_dates_from_report(raw+b" ")
