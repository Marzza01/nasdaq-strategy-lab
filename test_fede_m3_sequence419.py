import unittest,json
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from fede_m3_sequence419 import case,review,half_review,build,PUBLIC
class M3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.q=case("MNQ");cls.r=review(**cls.q)
    def test_source_context(self):
        r=self.r
        self.assertEqual(r["liquidity"]["1"]["first_close_state"],"outside_close")
        self.assertEqual(r["liquidity"]["1"]["later_recovery"],"2026-08-20T13:54:00+00:00")
        self.assertIn(r["liquidity"]["5"]["first_close_state"],("strict_inside_close","equal_close"))
        self.assertTrue(r["destination"]["unreached_ahead"])
        self.assertIsNone(r["trigger"])
        self.assertIn("native_30s_prefix_unavailable",r["geometry_review"]["blockers"])
    def test_precedence_cannot_override_missing_tape(self):
        q=deepcopy(self.q)
        from fede_2026_model_review_contract import SHARED,SPECIFIC
        def a(v):return dict(value=v,available_at=q["cut"],evidence_ref="synthetic reviewer")
        q["context"].update(opportunities=dict(M1=a("no_entry"),M2=a("no_entry"),M3=a("available")),trade_taken=a(False),day_suitable=a(True),coverage=a("complete_reconciled"),conditions={"M3":{k:a("confirmed") for k in SHARED+SPECIFIC["M3"]}})
        r=review(**q);self.assertEqual(r["manual_review"]["candidate_for_review"],"M3");self.assertFalse(r["geometry_review"]["comparison_ready"])
        self.assertFalse(r["execution_authorized"])
    def test_native_comparator_fixture(self):
        start=datetime(2026,8,20,13,30,tzinfo=timezone.utc)
        values=[(112,115,110,111),(111,112,99,100),(99,100,95,96),(96,111,95,106),(106,112,105,111),(111,113,110,112)]
        rows=[dict(timestamp=start+timedelta(seconds=30*i),open=o,high=h,low=l,close=c) for i,(o,h,l,c) in enumerate(values)]
        minute=[]
        for a,b in zip(rows[::2],rows[1::2]):minute.append(dict(timestamp=a["timestamp"],open=a["open"],high=max(a["high"],b["high"]),low=min(a["low"],b["low"]),close=b["close"]))
        tape=dict(feed_id="fixture",provenance="synthetic_test",bars=rows)
        r=half_review(minute,start+timedelta(minutes=3),1,tape,rows[2]["timestamp"])
        self.assertEqual(r["wick"],(start+timedelta(minutes=2)).isoformat())
        self.assertEqual(r["close"],(start+timedelta(seconds=150)).isoformat())
        self.assertFalse(r["volume_reconciled"])
        tape["bars"][0]["high"]=116
        with self.assertRaisesRegex(ValueError,"reconcile"):half_review(minute,start+timedelta(minutes=3),1,tape,rows[2]["timestamp"])
    def test_missing_or_same_zone(self):
        q=deepcopy(self.q);q["selection"]["trigger_formation"]=q["cut"]
        with self.assertRaises(ValueError):review(**q)
        q=deepcopy(self.q);q["selection"]["destination_id"]=q["selection"]["reaction_id"]
        with self.assertRaises(ValueError):review(**q)
    def test_report(self):self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))

    def test_cli_export(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        import sys,subprocess
        with TemporaryDirectory() as d:
            p=Path(d)/"req.json";out=Path(d)/"result.json"
            p.write_text(json.dumps(self.q,default=lambda x:x.isoformat()),encoding="utf-8")
            cmd=[sys.executable,"fede_m3_sequence419.py","--request",str(p),"--output",str(out)]
            subprocess.run(cmd,check=True,capture_output=True)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")),self.r)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
