import unittest,json
from datetime import datetime,timedelta,timezone
from copy import deepcopy
from fede_historical_geometry import events,restore,build,PUBLIC,MANIFEST,TAPES
from fede_b2026_bracket_replay import Bar

def bars():
    t=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
    vals=[(100,101,99,100),(101,104,100,104),(104,106,103,105),
          (104,105,100,102),(102,103,98,99),(99,100,97,98)]
    return [Bar(t+i*timedelta(seconds=30),*v) for i,v in enumerate(vals)]

class GeometryTests(unittest.TestCase):
    def test_wick_before_strict_and_prefix(self):
        b=bars();ev=events(b,30);w=next(r for r in ev if r["kind"]=="ifvg_first_wick" and r["reference_index"]==2)
        c=next(r for r in ev if r["kind"]=="ifvg_first_strict_close" and r["reference_index"]==2)
        self.assertEqual((w["index"],c["index"]),(3,4))
        for n in range(1,len(b)+1):self.assertEqual(events(b[:n],30),[r for r in ev if r["index"]<n])
    def test_pivot_release_and_future_break(self):
        ev=events(bars(),30);p=[r for r in ev if r["kind"]=="pivot_confirmed"]
        self.assertTrue(p)
        self.assertTrue(all(r["index"]==r["reference_index"]+r["width"] for r in p))
        self.assertTrue(all(r["index"]>r["reference_index"]+r["width"] for r in ev if r["kind"].startswith("pivot_first")))
    def test_cache_tampering(self):
        row=json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"][0]
        rec=json.loads(TAPES.read_text(encoding="utf-8"))[0];restore(rec,row)
        bad=deepcopy(rec);bad["30s"][0][-1]+=1
        with self.assertRaisesRegex(ValueError,"hash mismatch"):restore(bad,row)
    def test_report_and_no_promotion(self):
        r,p=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(p),172);self.assertEqual(r["prefix_event_recomputations"],688)
        self.assertFalse(r["execution_authorized"]);self.assertEqual(r["source_selected_opportunities"],0)
        self.assertFalse(r["untouched_holdout"])
