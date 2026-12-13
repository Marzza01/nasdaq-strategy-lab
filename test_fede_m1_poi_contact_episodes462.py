import unittest,json
from datetime import datetime,timezone,timedelta
from fede_m1_poi_contact_episodes462 import episodes,build,PUBLIC
class EpisodeTests(unittest.TestCase):
    def test_separate_episodes_and_prior_breach(self):
        a=datetime(2026,8,20,13,25,tzinfo=timezone.utc);m=timedelta(minutes=1)
        z=dict(available_at=a.isoformat(),lower=100,upper=105,side=-1)
        bars=[dict(low=l,high=h,close=c) for l,h,c in [(99,103,101),(101,106,106),(107,110,109),(98,99,98),(98,99,98),(99,103,101),(98,104,99),(97,99,98)]]
        r=episodes(bars,z,a,a+5*m,a+8*m)
        self.assertEqual(len(r),2)
        self.assertEqual(r[1]["opening_relation"],"new_at_or_after_open")
        self.assertEqual(r[1]["previous_strict_close"],(a+2*m).isoformat())
        self.assertEqual(r[1]["bars"],2)
        self.assertEqual(r[1]["first_directional_close_outside_at"],(a+7*m).isoformat())
    def test_carried_through_open(self):
        a=datetime(2026,8,20,13,29,tzinfo=timezone.utc);m=timedelta(minutes=1)
        z=dict(available_at=a.isoformat(),lower=100,upper=105,side=1)
        bars=[dict(low=99,high=103,close=101),dict(low=101,high=105,close=104)]
        r=episodes(bars,z,a,a+m,a+2*m)
        self.assertEqual(len(r),1);self.assertEqual(r[0]["opening_relation"],"carried_through_open")
        self.assertTrue(r[0]["open_at_cut"])
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for ds in r["results"].values():
            for v in ds.values():
                self.assertGreaterEqual(v["any_opening_contact_count"],v["old_first_contact_count"])
                self.assertIsNone(v["source_selected"])
