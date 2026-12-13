import unittest,json
from copy import deepcopy
from datetime import timedelta
from fede_first_ifvg_chronology432 import build,review,historical_tape,PUBLIC,clock
class FirstTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.q=historical_tape();cls.r=build()
    def test_reproduction(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        p=self.r["historical"];self.assertEqual(p["completed_bars"],{"15":240,"30":120,"60":60})
        self.assertIsNone(p["source_first_ifvg_selected"]);self.assertFalse(p["execution_authorized"])
    def test_causal_prefix(self):
        q=deepcopy(self.q);q["bars"]=q["bars"][:100];q["cut"]=(clock(q["start"])+timedelta(seconds=1500)).isoformat()
        r=review(q);full=self.r["historical"]
        self.assertEqual(r["events"],[x for x in full["events"] if clock(x["observed_at"])<=clock(q["cut"])])
        self.assertEqual(r["local_liquidity_references"],[x for x in full["local_liquidity_references"] if clock(x["first_penetration"])<=clock(q["cut"])])
    def test_ties_and_subsets(self):
        p=self.r["historical"]
        for side in (-1,1):
            for sec in (15,30,60,"all"):
                k=f"{side}:{sec}:far_close:"
                a=p["summaries"][k+"all_formed"]
                b=p["summaries"][k+"prior_local_liquidity"]
                c=p["summaries"][k+"prior_or_same_close"]
                self.assertLessEqual(b["count"],c["count"]);self.assertLessEqual(c["count"],a["count"])
                self.assertEqual(len(a["first_ids"]),sum(e["observed_at"]==a["first_at"] and e["criterion"]=="far_close" and e["side"]==side and (sec=="all" or e["cadence_seconds"]==sec) for e in p["events"]))
    def test_missing_and_bad_tape(self):
        q=deepcopy(self.q);q["bars"].pop(70)
        with self.assertRaises(ValueError):review(q)
        q=deepcopy(self.q);q["cadence_seconds"]=30
        with self.assertRaises(ValueError):review(q)
