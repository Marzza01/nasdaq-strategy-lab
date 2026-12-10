import json,unittest
from datetime import datetime,timedelta,timezone
from fede_2026_htf_session_continuity import build,inspect,PUBLIC

class HTFContinuityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_report(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(self.r["records"]),32)
        self.assertEqual(self.r["unique_instrument_cutoffs"],24)
    def test_no_future(self):
        for r in self.r["records"]:
            for v in r["variants"].values():
                for k in ("latest_high_pair_available","latest_low_pair_available"):
                    self.assertTrue(all(datetime.fromisoformat(t)<=datetime.fromisoformat(r["observed_at"]) for t in v["across"][k]))
    def test_coverage_not_degraded(self):
        for r in self.r["records"]:
            self.assertEqual(len(r["variants"]),12)
            for v in r["variants"].values():
                if v["within_state"]!="insufficient":self.assertNotEqual(v["across"]["state"],"insufficient")
    def test_seam_and_confirmation(self):
        origin=datetime(2026,8,16,22,tzinfo=timezone.utc)
        parts=[[dict(timestamp=origin+timedelta(days=j,minutes=i),open=p,high=p,low=p,close=p) for i in range(15)] for j,p in enumerate((1,3,1))]
        cut=parts[-1][-1]["timestamp"]+timedelta(minutes=1)
        a=inspect(parts,15,1,"session18",cut,False)
        b=inspect(parts,15,1,"session18",cut,True)
        self.assertEqual(a["confirmed_highs"],0)
        self.assertEqual(b["confirmed_highs"],1)
        self.assertEqual(b["cross_session_pivots"],1)
        self.assertEqual(b["latest_high_pair_available"],[cut.isoformat()])
        with self.assertRaises(ValueError):inspect(parts,15,1,"session18",cut-timedelta(minutes=1),True)
    def test_no_source_inference(self):
        self.assertEqual(self.r["source_assertions_added"],0)
        for r in self.r["records"]:
            for k in ("source_anchor","source_pivot_width","source_session_neighbor_policy","source_htf_bias"):self.assertIsNone(r[k])
            self.assertFalse(r["execution_authorized"])
