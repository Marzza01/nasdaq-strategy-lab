import unittest,json
from copy import deepcopy
from fede_legacy_session_index import normalize,build,PUBLIC,SPECS

TABLE="reports/fede_b2026_execution_template_423.csv"
CONTEXT="reports/fede_daily_bias_review_264.csv"
def row(**kw):
    r=dict(trading_date="2026-09-25",window="ny_am_0930_1100",candidate_timestamp="2026-09-25T09:30:00-04:00",event_id="fixture")
    r.update(kw);return r
def norm(r,table=TABLE,n=1):return normalize(r,table=table,ordinal=n,table_sha256="fixture")

class LegacySessionIndexTests(unittest.TestCase):
    def test_ny_only_clock_and_boundary(self):
        for stamp,state in (("2026-09-25T13:30:00Z","compatible_candidate_clock"),("2026-09-25T11:00:00-04:00","conflicting_clock"),("2026-09-25T09:29:59-04:00","conflicting_clock"),("2026-09-25T09:30:00","unresolved_clock"),("2026-09-26T13:30:00Z","conflicting_ny_date")):
            with self.subTest(stamp=stamp):
                r=norm(row(candidate_timestamp=stamp))
                self.assertEqual(r["state"],state)
                self.assertEqual(r["normalized_review_session"],"NY_AM" if state=="compatible_candidate_clock" else None)
                self.assertIsNone(r["actual_execution"]);self.assertFalse(r["execution_authorized"])
    def test_morning_never_relabelled(self):
        for stamp in ("2026-09-25T08:30:00-04:00","2026-09-26T00:15:00Z",""):
            r=norm(row(window="asia_0800_0930",candidate_timestamp=stamp))
            self.assertEqual(r["state"],"excluded_legacy_morning_asia")
            self.assertIsNone(r["normalized_review_session"])
    def test_context_not_opportunity(self):
        r=dict(trading_date="2026-12-01",window="ny_am_0930_1100",context_available_at="2026-12-01T14:30:00Z")
        a=norm(r,CONTEXT);self.assertEqual(a["state"],"compatible_context_at_open")
        self.assertIsNone(a["source_opportunity"])
        r["context_available_at"]="2026-12-01T14:31:00Z"
        self.assertEqual(norm(r,CONTEXT)["state"],"conflicting_clock")
    def test_identity_no_mutation(self):
        r=row();before=deepcopy(r);a=norm(r)
        self.assertEqual(before,r);self.assertNotEqual(a["archive_record_id"],norm(r,n=2)["archive_record_id"])
        r["event_id"]="other";self.assertNotEqual(a["archive_record_id"],norm(r)["archive_record_id"])
        with self.assertRaises(ValueError):norm(row(window="ASIA_PM"))
    def test_manifest_and_no_promotion(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual([t["rows"] for t in r["tables"]],[423,7,264])
        self.assertEqual([t["state_counts"]["excluded_legacy_morning_asia"] for t in r["tables"]],[167,1,132])
        self.assertTrue(all(x["budget_effect"] is None and x["source_opportunity"] is None for t in r["tables"] for x in t["records"]))
        self.assertFalse(r["operational_ledger_migrated"])
