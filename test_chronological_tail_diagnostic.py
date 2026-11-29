import unittest,json
from chronological_tail_diagnostic import analyze,summarize,SOURCE
class TailDiagnosticTests(unittest.TestCase):
    def test_inactive_days_remain_in_average(self):
        x=summarize([dict(date="2026-01-01",trades=1,net_usd=10,ledger=[dict(net=10)]),
                     dict(date="2026-01-02",trades=0,net_usd=0,ledger=[])])
        self.assertEqual(x["mean_session_usd"],5)
        self.assertEqual(x["inactive_sessions"],1)
    def test_extra_cost_is_per_trade(self):
        rows=[dict(date="2026-01-01",trades=2,net_usd=10,ledger=[dict(net=8),dict(net=2)])]
        self.assertEqual(summarize(rows,1)["net_usd"],8)
        self.assertEqual(summarize(rows,2)["net_usd"],6)
    def test_ledger_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            summarize([dict(date="2026-01-01",trades=1,net_usd=10,ledger=[dict(net=9)])])
    def test_split_is_chronological_and_all_models_share_it(self):
        r=analyze(json.loads(SOURCE.read_text(encoding="utf-8")))
        self.assertEqual((r["train_sessions"],r["tail_sessions"]),(105,27))
        self.assertEqual(r["split_date_first_tail"],"2026-10-20")
        for v in r["results"].values():
            self.assertEqual(v["train"]["sessions"],105)
            self.assertEqual(v["tail"]["sessions"],27)
            self.assertEqual(v["tail"]["end"],"2026-11-25")
    def test_not_claimed_as_untouched_oos(self):
        self.assertIn("not_untouched_oos",analyze(json.loads(SOURCE.read_text(encoding="utf-8")))["status"])
if __name__=="__main__":unittest.main()
