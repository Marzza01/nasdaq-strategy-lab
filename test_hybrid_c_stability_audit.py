import unittest
from hybrid_c_stability_audit import flatten_sessions, trade_metrics, monthly_rows, monthly_direction_rows, audit_model

class HybridStabilityAuditTests(unittest.TestCase):
    def test_flatten_preserves_session_date_and_sorts(self):
        rows = flatten_sessions([{"date":"2026-01-02","ledger":[{"signal":"2026-01-02T10:02","net":-2},{"signal":"2026-01-02T10:01","net":3}]}])
        self.assertEqual([x["net"] for x in rows], [3.0, -2.0])
        self.assertEqual(rows[0]["date"], "2026-01-02")

    def test_metrics_calculate_break_even_rate_and_cost_buffer(self):
        rows = [{"net":58.0,"signal":"a"},{"net":-42.0,"signal":"b"},{"net":58.0,"signal":"c"},{"net":-42.0,"signal":"d"}]
        m = trade_metrics(rows)
        self.assertEqual(m["net_usd"], 32.0)
        self.assertEqual(m["breakeven_win_rate_pct"], 42.0)
        self.assertEqual(m["break_even_additional_cost_per_trade_usd"], 8.0)
        self.assertAlmostEqual(m["profit_factor"], 1.380952, places=6)

    def test_monthly_direction_rows_split_long_and_short(self):
        rows = [
            {"date":"2026-01-01","net":58.0,"side":-1},
            {"date":"2026-01-02","net":-42.0,"side":1},
            {"date":"2026-02-01","net":-42.0,"side":-1},
        ]
        out = monthly_direction_rows(rows)
        jan = {(x["direction"],x["trades"],x["net_usd"]) for x in out if x["month"] == "2026-01"}
        self.assertEqual(jan, {("long",1,-42.0),("short",1,58.0)})

    def test_monthly_rows_group_by_signal_session_date(self):
        rows = [{"date":"2026-01-02","net":5.0},{"date":"2026-01-03","net":-2.0},{"date":"2026-02-01","net":4.0}]
        out = monthly_rows(rows)
        self.assertEqual([(x["month"],x["trades"],x["net_usd"]) for x in out], [("2026-01",2,3.0),("2026-02",1,4.0)])

    def test_audit_reports_leave_one_month_out_and_session_counts(self):
        sessions = [
            {"date":"2026-01-01","trades":1,"net_usd":58,"ledger":[{"signal":"2026-01-01T10:00","net":58,"side":1}]},
            {"date":"2026-02-01","trades":1,"net_usd":-42,"ledger":[{"signal":"2026-02-01T10:00","net":-42,"side":-1}]},
            {"date":"2026-03-01","trades":0,"net_usd":0,"ledger":[]},
        ]
        expected = {"2026-01":{"trades":1,"net_usd":58},"2026-02":{"trades":1,"net_usd":-42},"2026-03":{"trades":0,"net_usd":0}}
        out = audit_model(sessions, expected)
        self.assertEqual(out["metrics"]["net_usd"], 16.0)
        self.assertEqual(out["sessions"], {"total":3,"with_trades":2,"positive":1,"negative":1,"flat":1})
        self.assertEqual(out["leave_one_month_out"][0]["remaining_net_usd"], -42.0)
        self.assertEqual(out["source_monthly_reconciliation_errors"], [])

    def test_monthly_audit_includes_win_loss_counts(self):
        sessions = [{"date":"2026-01-01","trades":2,"net_usd":16,"ledger":[{"signal":"a","net":58,"side":1},{"signal":"b","net":-42,"side":-1}]}]
        out = audit_model(sessions, {"2026-01":{"trades":2,"net_usd":16},"2026-02":{"trades":0,"net_usd":0}})
        self.assertEqual((out["monthly"][0]["wins"],out["monthly"][0]["losses"]),(1,1))
        self.assertEqual((out["monthly"][1]["trades"],out["monthly"][1]["wins"]),(0,0))

    def test_direction_month_concentration_removes_top_two_positive_months(self):
        sessions = [
            {"date":"2026-01-01","trades":1,"net_usd":116,"ledger":[{"signal":"a","net":116,"side":-1}]},
            {"date":"2026-02-01","trades":1,"net_usd":232,"ledger":[{"signal":"b","net":232,"side":-1}]},
            {"date":"2026-03-01","trades":1,"net_usd":-220,"ledger":[{"signal":"c","net":-220,"side":-1}]},
        ]
        expected = {m:{"trades":1,"net_usd":v} for m,v in (("2026-01",116),("2026-02",232),("2026-03",-220))}
        out = audit_model(sessions, expected)
        c = out["direction_month_concentration"]["short"]
        self.assertEqual([x["month"] for x in c["top_two_positive_months"]], ["2026-02","2026-01"])
        self.assertEqual(c["net_excluding_top_two_positive_months_usd"], -220.0)

    def test_cost_sensitivity_subtracts_per_trade(self):
        rows = [{"date":"2026-01-01","trades":2,"net_usd":16,"ledger":[{"signal":"a","net":58,"side":1},{"signal":"b","net":-42,"side":-1}]}]
        out = audit_model(rows, {"2026-01":{"trades":2,"net_usd":16}})
        self.assertEqual(out["additional_cost_sensitivity"][3]["net_usd"], 14.0)

    def test_losing_streak_and_drawdown(self):
        rows = [{"net":10},{"net":-4},{"net":-3},{"net":-2},{"net":8}]
        m = trade_metrics(rows)
        self.assertEqual(m["max_losing_streak"], 3)
        self.assertEqual(m["trade_sequence_max_drawdown_usd"], 9.0)

    def test_empty_metrics_are_safe(self):
        m = trade_metrics([])
        self.assertEqual(m["trades"], 0)
        self.assertIsNone(m["win_rate_pct"])
        self.assertIsNone(m["break_even_additional_cost_per_trade_usd"])

if __name__ == "__main__":
    unittest.main()
