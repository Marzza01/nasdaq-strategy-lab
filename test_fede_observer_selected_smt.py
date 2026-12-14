"""Section 540: selected SMT through real synthetic observer and HTF context."""
import unittest
from copy import deepcopy
from datetime import datetime,timedelta
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import bound_minute_prefix,htf_history_ranges
from fede_bias_htf_smt_tool import from_observer,paired_smt,selected_pair_review
from test_fede_live_observer import make,row,warm

MIN=timedelta(minutes=1)


class ObserverSelectedSMTTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        o=make()
        warm(o)
        for i,prices in enumerate([(400,404,396,400),(410,414,408,412),
                (420,424,418,422),(422,425,402,420),(420,422,398,400),
                (400,404,396,400)],239):
            out=o.ingest(row(o,i,prices))
            matches=[(ob,c) for ob in out["payload"]["observations"] if ob["cadence"]==60
                     for c in ob["candidate_geometry"]]
            if matches:break
        if not matches:raise AssertionError("Synthetic M1 candidate required")
        ob,c=matches[0]
        p=out["payload"]
        origin=o.prefix_start
        cls.cut=datetime.fromisoformat(p["cut"])
        cls.origin=origin
        minute=bound_minute_prefix(p,o.rows,ob["completed_bars"])
        def market(offset):
            return [dict(timestamp=b.start,open=b.open+offset,high=b.high+offset,
                        low=b.low+offset,close=b.close+offset) for b in minute]
        nq,es=market(100),market(200)
        es[3]["high"]=es[0]["high"]+2
        def ev(i,**v):
            return dict(v,available_at=(origin+i*MIN).isoformat(),evidence_ref="synthetic")
        selection=dict(tf=1,side=1,references=dict(
            NQ=ev(1,index=0,price=nq[0]["high"]),ES=ev(1,index=0,price=es[0]["high"])),
            pair_selection=ev(2,value=True),objective=ev(2,price=nq[1]["low"]-1),
            protected=ev(2,index=1,price=nq[1]["high"]),comparison_objective=None)
        minutes=[[(a+i*MIN).isoformat(),400,404,396,400]
            for a,b in htf_history_ranges(origin) for i in range((b-a)//MIN)]
        hp=dict(config_sha256=p["config_sha256"],input_kind=p["input_kind"],
            feed_id="fixture",contract="MNQZ2026",provenance="synthetic_test",
            available_at=origin.isoformat(),prefix_start=origin.isoformat(),minutes=minutes)
        cls.q=dict(output=out,prefix_rows=o.rows,record_id=c["record_id"],
            htf_history=dict(payload=hp,payload_sha256=digest(hp)),nq=nq,es=es)
        cls.selection=selection

    def test_actual_observer_selected_lifecycle_and_identity(self):
        q=deepcopy(self.q)
        q["selected_smt"]=deepcopy(self.selection)
        before=deepcopy(q)
        out=from_observer(**q)
        self.assertEqual(q,before)
        p=out["payload"];s=p["selected_smt"]
        self.assertEqual(out["payload_sha256"],digest(p))
        self.assertEqual(p["record_id"],q["record_id"])
        self.assertEqual(p["observer_payload_sha256"],q["output"]["payload_sha256"])
        self.assertEqual(p["htf_scope"],"bound_multisession_geometry")
        self.assertEqual(p["htf_history"]["prior_complete_sessions"],5)
        self.assertEqual(s,selected_pair_review(q["nq"],q["es"],self.origin,self.cut,self.selection))
        self.assertEqual(s["historical_lifecycle"]["first_penetrating_market"],"ES")
        self.assertEqual(s["historical_lifecycle"]["divergence_observation_available"],(self.origin+4*MIN).isoformat())
        for k in ("nq_sha256","es_sha256"):
            self.assertEqual(p["smt"][k],s[k])
        self.assertIsNone(p["source_bias"])
        self.assertIsNone(s["source_pair_selected"])
        self.assertFalse(s["source_model_certified"])
        self.assertFalse(p["execution_authorized"])

    def test_optional_selection_preserves_existing_output(self):
        a=from_observer(**self.q)["payload"]
        b=from_observer(**self.q,selected_smt=self.selection)["payload"]
        self.assertNotIn("selected_smt",a)
        self.assertEqual(a,{k:v for k,v in b.items() if k!="selected_smt"})

    def test_bad_pair_and_future_selection_rejected(self):
        for key in ("nq","es"):
            q=dict(self.q,**{key:None})
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,"Both paired prefixes"):
                from_observer(**q)
        q=deepcopy(self.q)
        q["es"].pop()
        with self.assertRaises(ValueError):
            from_observer(**q,selected_smt=self.selection)
        bad=deepcopy(self.selection)
        bad["pair_selection"]["available_at"]=(self.cut+MIN).isoformat()
        with self.assertRaisesRegex(ValueError,"Future"):
            from_observer(**self.q,selected_smt=bad)

    def test_direct_pair_api_distinguishes_missing_and_partial(self):
        self.assertEqual(paired_smt(None,None,self.origin,self.cut)["status"],"paired_market_data_unavailable")
        for n,e in ((self.q["nq"],None),(None,self.q["es"])):
            with self.assertRaisesRegex(ValueError,"Both paired prefixes"):
                paired_smt(n,e,self.origin,self.cut)


if __name__=="__main__":
    unittest.main()
