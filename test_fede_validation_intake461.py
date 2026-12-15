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

class OperationalIntakeTests(unittest.TestCase):
    def test_real_known_date_cannot_be_erased(self):
        from fede_validation_intake461 import screen_candidate
        q=fixture()
        q["data"].update(start="2026-08-20T12:00:00+00:00",
            end="2026-08-20T15:00:00+00:00",provider="hypothetical",
            contract="NQU26")
        self.assertTrue(inspect_daily(q,dict(files=[],known_exposed_ny_dates=[]))["metadata_screen_clear"])
        r=screen_candidate(q)
        self.assertIn("2026-08-20",r["overlapping_known_ny_dates"])
        self.assertFalse(r["metadata_screen_clear"])
        self.assertTrue(r["inventory_loaded_from_project"])
        self.assertFalse(r["independent_admission_granted"])
    def test_caller_inventory_not_accepted(self):
        from fede_validation_intake461 import screen_candidate
        from unittest.mock import patch
        q=fixture();q["inventory"]={"files":[],"known_exposed_ny_dates":[]}
        with patch("fede_validation_intake461.exposed_inventory_daily",return_value={"files":[],"known_exposed_ny_dates":[]}):
            with self.assertRaises(ValueError):
                screen_candidate(q)
    def test_inventory_failure_not_swallowed(self):
        from fede_validation_intake461 import screen_candidate
        from unittest.mock import patch
        with patch("fede_validation_intake461.exposed_inventory_daily",side_effect=ValueError("archive mismatch")):
            with self.assertRaisesRegex(ValueError,"archive mismatch"):
                screen_candidate(fixture())
    def test_file_exclusive_and_hash(self):
        from fede_validation_intake461 import screen_file
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from hashlib import sha256
        with TemporaryDirectory() as d:
            req,out=Path(d)/"request.json",Path(d)/"review.json"
            raw=json.dumps(fixture()).encode("utf-8")
            req.write_bytes(raw)
            with patch("fede_validation_intake461.exposed_inventory_daily",return_value={"files":[],"known_exposed_ny_dates":[]}):
                r=screen_file(req,out)
                self.assertEqual(r,json.loads(out.read_text(encoding="utf-8")))
                self.assertEqual(r["request_file_sha256"],sha256(raw).hexdigest())
                self.assertTrue(r["metadata_screen_clear"])
                self.assertFalse(r["independent_admission_granted"])
                self.assertFalse(r["holdout_certified"])
                self.assertFalse(r["execution_authorized"])
                prior=out.read_bytes()
                with self.assertRaises(FileExistsError):
                    screen_file(req,out)
                self.assertEqual(out.read_bytes(),prior)
    def test_invalid_requests_no_artifact(self):
        from fede_validation_intake461 import screen_file
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as d:
            req,out=Path(d)/"request.json",Path(d)/"review.json"
            for raw in (b'{"protocol":1,"protocol":2}',b'{"x":NaN}',b" "*(256*1024+1)):
                req.write_bytes(raw)
                with self.assertRaises(ValueError):
                    screen_file(req,out)
                self.assertFalse(out.exists())

class CoverageIdentityTests(unittest.TestCase):
    def test_pinned_manifest_and_newline_equivalence(self):
        from fede_validation_intake461 import COVERAGE,coverage_from_report
        raw=COVERAGE.read_bytes()
        r=coverage_from_report(raw)
        lf=raw.replace(b"\r\n",b"\n")
        self.assertEqual(r,coverage_from_report(lf))
        self.assertEqual(r,coverage_from_report(lf.replace(b"\n",b"\r\n")))
        self.assertEqual(len(r["sources"]),3)
        self.assertEqual(len(r["rows"]),127)
    def test_omitted_archive_rejected_before_data_access(self):
        from fede_validation_intake461 import COVERAGE,screen_candidate
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from unittest.mock import patch
        r=json.loads(COVERAGE.read_bytes())
        r["sources"].pop()
        with TemporaryDirectory() as d:
            p=Path(d)/"altered.json"
            p.write_text(json.dumps(r),encoding="utf-8")
            with patch("fede_validation_intake461.COVERAGE",p), patch("fede_validation_intake461.file_hash") as h:
                with self.assertRaisesRegex(ValueError,"Known coverage report identity changed"):
                    screen_candidate(fixture())
                h.assert_not_called()
    def test_rewritten_hash_and_other_edits_rejected(self):
        from fede_validation_intake461 import COVERAGE,coverage_from_report
        raw=COVERAGE.read_bytes()
        for change in ("hash","rows","spacing"):
            r=json.loads(raw)
            if change=="hash":r["sources"][0]["sha256"]="f"*64
            if change=="rows":r["rows"].pop()
            altered=raw+b" " if change=="spacing" else json.dumps(r).encode("utf-8")
            with self.subTest(change=change),self.assertRaisesRegex(ValueError,"Known coverage report identity changed"):
                coverage_from_report(altered)

class ArchivedM3IdentityTests(unittest.TestCase):
    def test_pinned_archived_manifest(self):
        from fede_validation_intake461 import M3_INVENTORY_REPORT,known_m3_archive_from_report
        raw=M3_INVENTORY_REPORT.read_bytes()
        files=known_m3_archive_from_report(raw)
        self.assertEqual(len(files),9)
        self.assertEqual(files,known_m3_archive_from_report(raw.replace(b"\r\n",b"\n")))
        for altered in (raw+b" ",json.dumps({"files":[]}).encode()):
            with self.assertRaisesRegex(ValueError,"Known M3 inventory report identity changed"):
                known_m3_archive_from_report(altered)
    def test_all_missing_archive_hashes_blocked_even_with_disjoint_dates(self):
        from fede_validation_intake461 import exposed_inventory,exposed_inventory_daily
        old=exposed_inventory()
        new=exposed_inventory_daily()
        old_hashes={x["sha256"] for x in old["files"]}
        added=[x for x in new["files"] if x["sha256"] not in old_hashes]
        self.assertEqual(len(old["files"]),5)
        self.assertEqual(len(new["files"]),10)
        self.assertEqual(len(added),5)
        for item in added:
            with self.subTest(file=item["file"]):
                q=fixture();q["data"]["file_sha256"]=item["sha256"]
                self.assertTrue(inspect(q,old)["metadata_screen_clear"])
                r=inspect_daily(q,new)
                self.assertIn("previously_exposed_file_identity",r["blockers"])
                self.assertEqual(r["exact_file_matches"],[item["file"]])
                self.assertFalse(r["metadata_screen_clear"])
                self.assertFalse(r["holdout_certified"])
    def test_archive_conflict_fails_closed(self):
        from fede_validation_intake461 import exposed_inventory,exposed_inventory_daily
        from unittest.mock import patch
        inv=exposed_inventory()
        inv["files"][0]["end"]="2026-09-29T00:00:00+00:00"
        with patch("fede_validation_intake461.exposed_inventory",return_value=inv):
            with self.assertRaisesRegex(ValueError,"Known archive metadata disagreement"):
                exposed_inventory_daily()
