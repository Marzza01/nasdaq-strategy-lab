import json,unittest
import pandas as pd
from fabio_syncster_minute_reconciliation import reconcile,OUT
class SyncsterReconciliationTests(unittest.TestCase):
    def test_tied_endpoints_preserved_and_volume(self):
        t=pd.Timestamp("2025-09-22T13:30Z")
        x=pd.DataFrame(dict(ts=[t,t,t,t+pd.Timedelta(seconds=1)],symbol="NQ",price=[100.,100.,100.25,100.5],volume=[1.,1.,2.,3.],ask=[100.5]*4))
        b=pd.DataFrame(dict(ts=[t],open=[100.25],high=[100.5],low=[100.],close=[100.5],volume=[7.]))
        r=reconcile(x,b)
        self.assertEqual(r["matching"],dict(high=1,low=1,volume=1))
        self.assertEqual(r["endpoints"]["open"],dict(possible_price_matches=1,ambiguous_price_minutes=1))
        self.assertEqual(r["collapsed_volume"],6)
        self.assertEqual(r["collapsed_volume_match_minutes"],0)
        self.assertFalse(r["approved_for_delta"])
        with self.assertRaises(ValueError):reconcile(x,b.iloc[:0])
    def test_archive(self):
        d=json.loads(OUT.read_text())
        self.assertTrue(d["quarantined"])
        self.assertFalse(d["independent_exchange_validation"])
        self.assertEqual(sum(r["minutes"] for r in d["rows"]),7020)
        for r in d["rows"]:
            self.assertEqual(r["matching"]["volume"],r["minutes"])
            self.assertEqual(r["raw_volume"],r["published_volume"])
            self.assertLess(r["collapsed_volume"],r["raw_volume"])
            self.assertEqual(r["max_abs_difference"]["high"],.5)
            self.assertEqual(r["max_abs_difference"]["low"],.5)
            self.assertFalse(r["approved_for_backtest"])
        self.assertEqual(sum(r["collapsed_volume_match_minutes"] for r in d["rows"]),76)
