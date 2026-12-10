import unittest,json
from fede_ifvg_version_scope import build,summarize,ROOT,TRACKS,FRAMES,PARENT,INTAKE,PUBLIC

class VersionScopeTests(unittest.TestCase):
    def test_report_and_version_separation(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(r["historical"]),5)
        self.assertFalse(r["historical_wick_exception_confirmed"])
        self.assertEqual([x["confirmed_comparator"] for x in r["definitive_2026"]],[None]*3)
        self.assertFalse(r["universal_2026_rule_confirmed"])
        self.assertEqual(r["source_assertions_added"],0)
    def test_source_and_promotion_guards(self):
        d=ROOT/"reports/_source_caption_temp"
        tracks={k:(d/f"{k}.{v[0]}.vtt").read_bytes() for k,v in TRACKS.items()}
        a,b=[json.loads((ROOT/"reports"/x).read_text(encoding="utf-8-sig")) for x in (PARENT,INTAKE)]
        with self.assertRaises(ValueError):summarize(tracks,{},a,b)
        a["source_actual_execution"]=True
        with self.assertRaises(ValueError):summarize(tracks,FRAMES,a,b)
    def test_no_implicit_execution(self):
        r=build();self.assertFalse(r["execution_authorized"]);self.assertEqual(r["backtest_trades"],0)
        self.assertEqual(r["historical"][1]["seconds"],[1236,1285])
        self.assertFalse(r["historical"][1]["general_exception_certified"])
