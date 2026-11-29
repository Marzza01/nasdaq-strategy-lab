import unittest,json
from local_results_dashboard import summarize,build_baselines,render,SOURCE
from chronological_tail_diagnostic import analyze
class DashboardTests(unittest.TestCase):
    def test_inactive_sessions_in_daily_denominator(self):
        a=summarize([dict(date="2026-01-02",trades=1,net_usd=10,ledger=[dict(net=10)]),
                     dict(date="2026-01-03",trades=0,net_usd=0,ledger=[])])
        self.assertEqual(a["avg_day"],5); self.assertEqual(a["inactive"],1)
    def test_drawdown_and_cost(self):
        a=summarize([dict(date="2026-01-02",trades=3,net_usd=3,ledger=[dict(net=x) for x in (10,-12,5)])],1)
        self.assertEqual(a["net"],0); self.assertEqual(a["drawdown"],13)
    def test_reject_bad_ledger(self):
        with self.assertRaises(ValueError):
            summarize([dict(date="2026-01-02",trades=1,net_usd=5,ledger=[dict(net=2)])])
    def test_frozen_data_reconciles(self):
        m=build_baselines(json.loads(SOURCE.read_text(encoding="utf-8")))
        self.assertEqual(m["C_rejection_context"]["net"],18)
        self.assertEqual(m["C_rejection_context"]["stress"],-3)
        self.assertEqual(len(m["C_rejection_context"]["daily"]),132)
        page=render(m,[],{"status":"blocked_missing_review"})
        self.assertIn("blocked_missing_review",page)
        self.assertIn("MNQ",page); self.assertIn("NQ (separados",page)
        self.assertEqual(page.count("<svg"),5)
        tail=analyze(json.loads(SOURCE.read_text(encoding="utf-8")))
        page=render(m,[],{"status":"blocked_missing_review"},tail)
        self.assertIn("Diagnostico cronologico",page)
        self.assertIn("27 sesiones finales",page)
        self.assertIn("-$210.00",page)
if __name__=="__main__": unittest.main()
