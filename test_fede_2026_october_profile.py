import unittest
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from fede_2026_october_profile import review,verify,profile

START=datetime(2026,10,9,13,30,tzinfo=timezone.utc)
def request(values,sec=15):
    # Bearish gap: first low=110, third high=100; reversal direction bullish.
    data=[(112,115,110,111),(111,112,99,100),(99,100,95,96)]+values
    step=timedelta(seconds=sec)
    return dict(instrument="synthetic MNQ",feed_id="fixture",provenance="synthetic_test",cadence_seconds=sec,
        start=START.isoformat(),cut=(START+len(data)*step).isoformat(),formation_bar=(START+2*step).isoformat(),
        bars=[dict(timestamp=(START+i*step).isoformat(),open_ticks=o,high_ticks=h,low_ticks=l,close_ticks=c) for i,(o,h,l,c) in enumerate(data)])
class ProfileTests(unittest.TestCase):
    def test_exact_midpoint_and_far(self):
        q=request([(96,111,95,105),(107,112,104,106),(106,111,105,110),(110,113,109,111)])
        r=review(q);f=r["first_observations"]
        self.assertEqual(f["midpoint_equal"],(START+timedelta(seconds=60)).isoformat())
        self.assertEqual(f["wick_far"],f["midpoint_equal"])
        self.assertEqual(f["midpoint_close"],(START+timedelta(seconds=75)).isoformat())
        self.assertEqual(f["midpoint_directional_body"],(START+timedelta(seconds=90)).isoformat())
        self.assertEqual(f["far_equal"],f["midpoint_directional_body"])
        self.assertEqual(f["far_close"],(START+timedelta(seconds=105)).isoformat())
        self.assertTrue(verify(q,r));self.assertFalse(r["execution_authorized"])
        self.assertEqual(r["midpoint_scope"],"bullish_15s_example_comparison")
    def test_causal_prefix(self):
        q=request([(96,111,95,106),(106,112,105,111)])
        short=deepcopy(q);short["bars"].pop();short["cut"]=(START+timedelta(seconds=60)).isoformat()
        a=review(short);b=review(q)
        self.assertEqual(a["first_observations"]["midpoint_close"],b["first_observations"]["midpoint_close"])
        self.assertIsNone(a["first_observations"]["far_close"])
        self.assertIsNotNone(b["first_observations"]["far_close"])
    def test_symmetry_only_engineering(self):
        q=request([(96,111,95,106)])
        for b in q["bars"]:
            o,h,l,c=(b[k] for k in ("open_ticks","high_ticks","low_ticks","close_ticks"))
            b.update(open_ticks=300-o,high_ticks=300-l,low_ticks=300-h,close_ticks=300-c)
        r=review(q);self.assertEqual(r["midpoint_scope"],"engineering_extrapolation_only")
        self.assertFalse(r["profile"]["bearish_midpoint_symmetry_confirmed"])
        self.assertIsNotNone(r["first_observations"]["midpoint_close"])
    def test_guards(self):
        q=request([(96,111,95,106)])
        for patch in ({"cadence_seconds":30},{"provenance":"synthetic_subdivision"},{"cut":START.isoformat()},{"formation_bar":START.isoformat()}):
            with self.assertRaises(ValueError):review(dict(q,**patch))
        bad=deepcopy(q);bad["bars"][1]["timestamp"]=bad["bars"][0]["timestamp"]
        with self.assertRaises(ValueError):review(bad)
        bad=deepcopy(q);bad["bars"][1]["close_ticks"]=100.5
        with self.assertRaises(ValueError):review(bad)
        self.assertIsNone(profile()["exact_invalidation_rule"])
    def test_window_and_version(self):
        r=review(request([(96,111,95,106)],30))
        self.assertEqual(r["midpoint_scope"],"engineering_extrapolation_only")
        self.assertTrue(r["window_observations"]["midpoint_close"]["inside_october_window"])
        self.assertEqual(r["profile"]["ny_clock"]["literal_minutes"],45)
        self.assertTrue(r["profile"]["august_v2_unchanged"])

    def test_window_boundary(self):
        q=request([(96,111,95,106)])
        for shift,expected in ((timedelta(minutes=44),False),(timedelta(minutes=43,seconds=45),True)):
            x=deepcopy(q)
            for k in ("start","cut","formation_bar"):x[k]=(datetime.fromisoformat(x[k])+shift).isoformat()
            for row in x["bars"]:row["timestamp"]=(datetime.fromisoformat(row["timestamp"])+shift).isoformat()
            self.assertEqual(review(x)["window_observations"]["midpoint_close"]["inside_october_window"],expected)
    def test_cli_exclusive_export(self):
        import json,subprocess,sys
        from tempfile import TemporaryDirectory
        from pathlib import Path
        q=request([(96,111,95,106)])
        with TemporaryDirectory() as d:
            src=Path(d)/"request.json";dest=Path(d)/"review.json"
            src.write_text(json.dumps(q),encoding="utf-8")
            cmd=[sys.executable,"fede_2026_october_profile.py","--request",str(src),"--output",str(dest)]
            subprocess.run(cmd,check=True,capture_output=True)
            original=dest.read_bytes()
            self.assertTrue(verify(q,json.loads(original)))
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(dest.read_bytes(),original)
