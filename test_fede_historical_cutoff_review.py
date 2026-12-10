import unittest,json
from copy import deepcopy
from datetime import datetime,timedelta
from dataclasses import replace
from fede_historical_cutoff_review import build,review_at,load_windows,PUBLIC
from fede_b2026_bracket_replay import Bar

class CutoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t,cls.p=next(load_windows())
        cls.cut=min(datetime.fromisoformat(p["identity"]["cut"]) for p,x in cls.p)
    def test_no_future_bars_or_records(self):
        r=review_at(self.t,self.p,self.cut)["payload"]
        for sec,v in r["cadences"].items():
            step=timedelta(seconds=int(sec))
            self.assertTrue(all(datetime.fromisoformat(b[0])+step<=self.cut for b in v["bars"]))
        self.assertTrue(all(x["identity"]["cut"]<=self.cut.isoformat() for x in r["visible_geometry"]))
        self.assertTrue(all(x["record"]["identity"]["cut"]==self.cut.isoformat() for x in r["current_records"]))
        self.assertFalse(r["execution_authorized"]);self.assertIsNone(r["account_budget_assertion"])
    def test_future_mutation_and_removal(self):
        r=review_at(self.t,self.p,self.cut)
        t=self.t
        b=t.half[-1];m=t.minute[-1]
        altered=replace(t,half=t.half[:-1]+(Bar(b.start,100,101,99,100),),minute=t.minute[:-1]+(Bar(m.start,100,101,99,100),))
        past=[(p,x) for p,x in self.p if p["identity"]["cut"]<=self.cut.isoformat()]
        self.assertEqual(r,review_at(altered,past,self.cut))
    def test_current_context_and_gap_tamper(self):
        for field in ("context","gap"):
            p=deepcopy(self.p)
            a,x=next((a,x) for a,x in p if a["identity"]["cut"]==self.cut.isoformat())
            if field=="context":x["prior_reclaim"]=not x["prior_reclaim"]
            else:a["gap"]["lower"]+=1
            with self.assertRaises(ValueError):review_at(self.t,p,self.cut)
    def test_grid_and_end(self):
        for cut in (self.cut+timedelta(seconds=1),self.t.end):
            with self.assertRaises(ValueError):review_at(self.t,self.p,cut)
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["geometry_records"],6351);self.assertEqual(r["windows"],86)
        self.assertEqual(r["source_selected_opportunities"],0)
