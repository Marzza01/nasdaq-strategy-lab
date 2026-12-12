import json,unittest
from fede_m1_offline_lookback_compare import select,match,check_history_bindings,MANIFEST
class LookbackTests(unittest.TestCase):
    def test_chronological_selection(self):
        rows=json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"]
        chosen=[r for _,r in select(rows)]
        self.assertEqual([(r["day"],r["session"]) for r in chosen],[("2026-10-08","NY_AM"),("2026-10-08","ASIA_PM")])
        self.assertEqual(chosen,[r for _,r in select(list(reversed(rows)))])
        with self.assertRaises(ValueError):select(rows+[rows[0]])
    def test_matched_geometry_and_history(self):
        a=dict(day="x",session="NY_AM",status="complete",bars=420,common={"candidates":1},history_sha256="a",history_minutes=5,review_hashes=[{"cut":"t"}])
        b=dict(a,history_sha256="b",history_minutes=10)
        self.assertTrue(match(a,b))
        self.assertFalse(match(a,dict(b,status="missing_history")))
        for changed in (dict(b,common={}),dict(b,history_sha256="a"),dict(b,review_hashes=[])):
            with self.assertRaises(ValueError):match(a,changed)
        check_history_bindings([a],dict(count=1,rows=[dict(cut="t",history_sha256="a")]))
        with self.assertRaises(ValueError):check_history_bindings([a],dict(count=1,rows=[dict(cut="t",history_sha256="b")]))
