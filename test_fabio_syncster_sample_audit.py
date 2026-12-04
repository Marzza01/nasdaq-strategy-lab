import json,unittest
import pandas as pd
from fabio_syncster_sample_audit import inspect,OUT
class SyncsterTests(unittest.TestCase):
    def test_identical_records_are_not_dropped(self):
        t=pd.Timestamp("2025-09-22T13:30:00Z")
        x=pd.DataFrame(dict(ts=[t,t],symbol=["NQ"]*2,price=[100.]*2,volume=[1.]*2,ask=[100.25]*2))
        r=inspect(x)
        self.assertEqual(r["records"],2)
        self.assertEqual(r["identical_extra_rows"],1)
        self.assertEqual(r["sessions"][0]["reported_volume"],2)
        self.assertFalse(r["aggressor_side_verified"])
        self.assertFalse(r["sessions"][0]["complete_observed_minutes"])
    def test_archive(self):
        r=json.loads(OUT.read_text())
        self.assertEqual(r["raw_records"],5912682)
        self.assertEqual(r["paired_observed_dates"],["2025-09-22","2025-09-23","2025-09-29","2025-09-30","2025-10-01"])
        self.assertEqual(len(r["paired_weeks"]),2)
        self.assertTrue(all(f["price_less_than_ask"]==f["records"] for f in r["files"]))
        self.assertTrue(r["quarantined"])
        self.assertFalse(r["approved_for_delta"] or r["approved_for_dated_contract_intake"])
