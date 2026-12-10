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
    def test_prior_record_omission_duplicate_and_tampering(self):
        cut=max(datetime.fromisoformat(p["identity"]["cut"]) for p,x in self.p)
        earlier=next(j for j,(p,x) in enumerate(self.p) if datetime.fromisoformat(p["identity"]["cut"])<cut)
        base=review_at(self.t,self.p,cut)
        self.assertGreater(len(base["payload"]["visible_geometry"]),1)
        for action in ("omit","duplicate","identity","comparator","model","digest"):
            with self.subTest(action=action):
                p=deepcopy(self.p)
                q=p[earlier][0]
                if action=="omit":del p[earlier]
                elif action=="duplicate":p.append(deepcopy(p[earlier]))
                elif action=="identity":q["identity"]["gap_index"]+=1
                elif action=="comparator":q["comparators"]=[]
                elif action=="model":q["candidate_models"]=[]
                else:q["record_id"]="altered"
                with self.assertRaisesRegex(ValueError,"visible geometry inventory"):
                    review_at(self.t,p,cut)

    def test_prior_other_cadence_omission(self):
        cuts=sorted({datetime.fromisoformat(p["identity"]["cut"]) for p,x in self.p if p["identity"]["seconds"]==30 and datetime.fromisoformat(p["identity"]["cut"]).second==30})
        cut=next(c for c in cuts if any(p["identity"]["seconds"]==60 and datetime.fromisoformat(p["identity"]["cut"])<c for p,x in self.p))
        earlier=next(j for j,(p,x) in enumerate(self.p) if p["identity"]["seconds"]==60 and datetime.fromisoformat(p["identity"]["cut"])<cut)
        self.assertTrue(review_at(self.t,self.p,cut)["payload"]["current_records"])
        p=self.p[:earlier]+self.p[earlier+1:]
        with self.assertRaisesRegex(ValueError,"visible geometry inventory"):
            review_at(self.t,p,cut)

    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["geometry_records"],6351);self.assertEqual(r["windows"],86)
        self.assertEqual(r["source_selected_opportunities"],0)
