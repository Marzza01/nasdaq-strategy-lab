import json,unittest
from fede_m1_offline_lookback_next import SPEC,MANIFEST,select,compare_fills

class NextTests(unittest.TestCase):
    def test_next_selection(self):
        rows=json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"]
        chosen=[r for _,r in select(rows,spec=SPEC)]
        self.assertEqual([(r["day"],r["session"]) for r in chosen],[("2026-10-13","NY_AM"),("2026-10-13","ASIA_PM")])
        self.assertEqual(chosen,[r for _,r in select(list(reversed(rows)),spec=SPEC)])
    def test_fill_comparison(self):
        def window(fills):
            return dict(day="x",session="NY_AM",status="complete",fills={k:fills for k in ("fixed","auto_be","partial_be")})
        a=window([dict(cut="a",net_usd=1)])
        b=window([dict(cut="a",net_usd=2),dict(cut="b",net_usd=3)])
        r=compare_fills(a,b)["modes"]["fixed"]
        self.assertEqual(r["shared_cuts"],["a"])
        self.assertEqual(r["only_ten"],["b"])
        self.assertFalse(r["shared_outcomes_equal"])
        self.assertIsNone(compare_fills(a,dict(b,status="missing_history")))
        with self.assertRaises(ValueError):compare_fills(a,window([dict(cut="a"),dict(cut="a")]))
