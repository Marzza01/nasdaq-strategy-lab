import unittest,json
from copy import deepcopy
from fede_historical_bound_review import diagnose,build,PUBLIC,digest
from fede_2026_model_review_contract import SHARED,SPECIFIC

def fixture(sec=60):
    models=["M1","M2"] if sec==60 else ["M3"]
    i=dict(day="2026-10-01",session="NY_AM",seconds=sec,cut="2026-10-01T13:31:00+00:00",gap_index=100,side=1)
    x={"prior_reclaim":True,"prior_poi_contact":True}
    p=dict(identity=i,record_id=digest(i),context_sha256=digest(x),context_key=f"{121*60//sec-1}:1",
        comparators=["ifvg_first_wick"],candidate_models=models,source_model=None,source_opportunity=None,
        review_state="abstain_or_review",execution_authorized=False,unresolved_conditions={m:list(SHARED+SPECIFIC[m]) for m in models})
    return p,x

class BoundHistoricalTests(unittest.TestCase):
    def test_cadence_and_abstention(self):
        for sec,models in ((60,["M1","M2"]),(30,["M3"])):
            p,x=fixture(sec);before=deepcopy((p,x));r=diagnose(p,x)
            self.assertEqual([v["model"] for v in r],models)
            self.assertTrue(all("bound_opportunity_missing" in v["blockers"] and "account_budget_scope_unresolved" in v["blockers"] for v in r))
            self.assertEqual((p,x),before)
    def test_tampering(self):
        for field,value in (("source_model","M1"),("source_opportunity","x"),("execution_authorized",True),("candidate_models",["M3"]),("record_id","bad"),("context_key","1:1"),("comparators",["bad"])):
            p,x=fixture();p[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):diagnose(p,x)
        p,x=fixture();x["prior_reclaim"]=False
        with self.assertRaises(ValueError):diagnose(p,x)
    def test_exclusive_end_and_grid(self):
        for cut in ("2026-10-01T15:00:00+00:00","2026-10-01T13:31:01+00:00"):
            p,x=fixture();p["identity"]["cut"]=cut;p["record_id"]=digest(p["identity"])
            with self.assertRaises(ValueError):diagnose(p,x)
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["bound_diagnostics"],8421);self.assertEqual(r["model_review_counts"],{"M1":2070,"M2":2070,"M3":4281})
        self.assertTrue(r["all_abstain"]);self.assertFalse(r["execution_authorized"])
