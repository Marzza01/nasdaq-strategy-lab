import unittest,json
from datetime import datetime,timedelta,timezone
from fede_2026_expanded_htf_context import build,PUBLIC,buckets,segments,sessions_before,summarize
from fede_2026_source_schedule import NY

class ExpandedHTFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_report(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(self.r["records"]),32)
    def test_prior_sessions(self):
        for r in self.r["records"]:
            self.assertEqual(r["prior_complete_sessions"],5)
            self.assertEqual(len(r["variants"]),12)
            self.assertGreater(r["observed_minutes"],6900)
    def test_no_future(self):
        for r in self.r["records"]:
            cut=datetime.fromisoformat(r["observed_at"])
            for v in r["variants"].values():
                for key in ("latest_high_pair_available","latest_low_pair_available"):
                    self.assertTrue(all(datetime.fromisoformat(t)<=cut for t in v[key]))
    def test_anchor_and_partial(self):
        origin=datetime(2026,8,16,18,tzinfo=NY).astimezone(timezone.utc)
        rows=[dict(timestamp=origin+timedelta(minutes=i),open=1,high=2,low=1,close=2) for i in range(420)]
        self.assertEqual(len(buckets(rows,240,"session18")),1)
        self.assertEqual(len(buckets(rows,240,"civil00")),1)
        self.assertEqual(buckets(rows,240,"civil00")[0]["timestamp"],origin+timedelta(minutes=120))
        with self.assertRaises(ValueError):buckets(rows[:5]+rows[6:],15,"civil00")
    def test_no_pivot_across_seam(self):
        origin=datetime(2026,8,16,18,tzinfo=NY).astimezone(timezone.utc)
        parts=[]
        for j,price in enumerate((1,3,1)):
            parts.append([dict(timestamp=origin+timedelta(days=j,minutes=i),open=price,high=price,low=price,close=price) for i in range(15)])
        r=summarize(parts,15,1,"session18",parts[-1][-1]["timestamp"]+timedelta(minutes=1))
        self.assertEqual(r["confirmed_highs"],0)
    def test_missing_session(self):
        with self.assertRaises(ValueError):segments({},datetime(2026,8,17,9,33,tzinfo=NY))
    def test_no_source_promotion(self):
        self.assertEqual(self.r["source_assertions_added"],0)
        for r in self.r["records"]:
            self.assertIsNone(r["source_htf_bias"])
            self.assertIsNone(r["source_alignment"])
            self.assertFalse(r["execution_authorized"])
    def test_extended_sensitivity_separate(self):
        rows=self.r["fixed_clock_20_session_sensitivity"]
        self.assertEqual(len(rows),6)
        for r in rows:
            self.assertEqual(r["prior_complete_sessions"],20)
            self.assertTrue(r["fixed_clock_sensitivity_not_case_decision"])
            self.assertTrue(all(r["variants"][k]["state"]=="insufficient" for k in ("w2_session18","w2_civil00")))
