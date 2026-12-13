import unittest,json
from datetime import datetime,date,timedelta,timezone,time
from fede_2026_source_schedule import NY
from fede_killzone_context426 import compare,illustrative_windows,build,PUBLIC,documentary
def fixture(d):
    w=illustrative_windows(d);a=w["Asia"][0].astimezone(timezone.utc)
    cut=datetime.combine(d,time(10,15),NY).astimezone(timezone.utc)
    bars=[dict(timestamp=a+timedelta(minutes=i),open=100,high=101,low=99,close=100) for i in range((cut-a)//timedelta(minutes=1))]
    return dict(bars=bars,cut=cut,day=d,windows=w)
class ContextTests(unittest.TestCase):
    def test_dst_and_midnight(self):
        for d,h in [(date(2026,1,9),5),(date(2026,7,9),4),(date(2026,3,8),5),(date(2026,11,1),4)]:
            r=compare(**fixture(d))
            self.assertEqual(datetime.fromisoformat(r["midnight"]["timestamp"]).hour,h)
            self.assertEqual(r["midnight"]["relation"],"equal")
            self.assertIsNone(r["midnight"]["daily_direction"])
    def test_missing_midnight_and_session(self):
        q=fixture(date(2026,7,9))
        q["bars"]=[b for b in q["bars"] if b["timestamp"].astimezone(NY).time()!=time(0)]
        r=compare(**q);self.assertIsNone(r["midnight"]["close_offset_ticks"])
        q["bars"].pop(2);r=compare(**q);self.assertEqual(r["sessions"]["Asia"]["state"],"incomplete_coverage")
        self.assertIsNone(r["sessions"]["Asia"]["high"])
    def test_lifecycle_and_gap(self):
        q=fixture(date(2026,7,9));r=compare(**q)
        a=r["sessions"]["Asia"]["high"];self.assertIsNotNone(a["observations"]["equal"]);self.assertIsNone(a["observations"]["strict_wick"])
        self.assertEqual(r["sessions"]["NY_AM"]["state"],"forming")
        self.assertIsNone(r["sessions"]["NY_AM"]["high"]["final_available_at"])
        q["bars"].pop(240);q["bars"][240]["high"]=102
        a=compare(**q)["sessions"]["Asia"]["high"]
        self.assertFalse(a["observations"]["strict_wick"]["complete_prefix_before_observation"])
        self.assertFalse(a["unbreached_certified"])
    def test_future_rejected(self):
        q=fixture(date(2026,7,9));q["bars"].append(dict(q["bars"][-1],timestamp=q["cut"]))
        with self.assertRaises(ValueError):compare(**q)
    def test_source_and_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertIsNone(r["documentary"]["display"]["asia_low"])
        self.assertIsNone(r["documentary"]["exact_session_settings"])
        self.assertFalse(r["historical"]["vendor_parity"])
