import unittest
from datetime import datetime,timezone
from local_proxy_replay import window_minutes,validate_coverage,reference_bars,NS_MIN

class LocalReplayTests(unittest.TestCase):
    def test_windows_use_et_dst(self):
        for day,hour in (("2026-06-01",13),("2026-11-09",14)):
            m=window_minutes(day)
            self.assertEqual(len(m),120)
            self.assertEqual(datetime.fromtimestamp(m.start*60,timezone.utc).hour,hour)
            self.assertEqual(datetime.fromtimestamp(m.start*60,timezone.utc).minute,30)

    def test_missing_or_unexpected_minute_rejected(self):
        r=[(100*NS_MIN,100,1,1,0)]
        for m in (range(100,102),range(101,102)):
            with self.assertRaises(ValueError): validate_coverage(r,m)

    def test_unordered_ticks_rejected(self):
        r=[(101*NS_MIN,100,1,1,0),(100*NS_MIN,100,1,1,0)]
        with self.assertRaises(ValueError): validate_coverage(r,range(100,102))

    def test_reference_aggregation(self):
        r=[(100*NS_MIN,100,2,1,1),(100*NS_MIN+1,101,3,3,0)]
        b=reference_bars(r)[100]
        self.assertEqual((b["o"],b["h"],b["l"],b["c"],b["v"],b["d"]),(100,101,100,101,5,3))

if __name__=="__main__":
    unittest.main()
