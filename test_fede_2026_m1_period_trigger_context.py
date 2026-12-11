import unittest
from copy import deepcopy
from datetime import date,datetime,timedelta
from fede_live_observer import Observer
from fede_2026_asia_pm_candidates import DATA,load,contiguous
from fede_2026_model_review_contract import htf_history_ranges
from fede_2026_bound_context_review import digest
from fede_2026_m1_period_trigger_context import from_observer
from fede_2026_m1_period_liquidity import from_observer as current
from fede_2026_source_schedule import NY

MIN=timedelta(minutes=1)
W="first_wick_observed_at"
C="first_strict_close_observed_at"

class PeriodTriggerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        o=Observer(day=date(2026,8,17),session="NY_AM",feed_id="fixture",
            contract="MNQU2026",input_kind="offline_replay")
        data=load(DATA);raw=contiguous(data,o.prefix_start,123)
        cls.at={}
        for b in raw:
            t=b["timestamp"];op,hi,lo,cl=[round(b[k]*4) for k in ("open","high","low","close")]
            for j,prices in enumerate(((op,hi,lo,cl),(cl,cl,cl,cl))):
                start=t+timedelta(seconds=30*j)
                out=o.ingest(dict(start=start,received_at=start+timedelta(seconds=30),
                    **dict(zip(("open_ticks","high_ticks","low_ticks","close_ticks"),prices)),
                    volume=1,feed_id="fixture",contract="MNQU2026"))
            clock=(t+MIN).astimezone(NY).strftime("%H:%M")
            if clock in ("09:31","09:33"):
                rid=next(c["record_id"] for ob in out["payload"]["observations"] if ob["cadence"]==60
                    for c in ob["candidate_geometry"] if c["identity"]["gap_index"]==116 and c["identity"]["side"]==-1)
                cls.at[clock]=dict(output=deepcopy(out),prefix_rows=deepcopy(o.rows),record_id=rid)
        rows=[]
        for start,end in htf_history_ranges(o.prefix_start,5):
            part=contiguous(data,start,(end-start)//MIN)
            if part is None:raise ValueError("Missing archive history")
            rows.extend([[b["timestamp"].isoformat(),*[round(b[k]*4) for k in ("open","high","low","close")]] for b in part])
        hp=dict(config_sha256=o.config_sha256,input_kind="offline_replay",feed_id="fixture",contract="MNQU2026",
            provenance="continuous_archive_unverified_contract",available_at=o.prefix_start.isoformat(),
            prefix_start=o.prefix_start.isoformat(),minutes=rows)
        cls.history=dict(payload=hp,payload_sha256=digest(hp))
    def test_separate_cutoffs_and_availability(self):
        args=dict(self.at["09:33"],htf_history=self.history)
        r=from_observer(**args);w,c=(r["snapshots"][k] for k in (W,C))
        self.assertFalse(w["current_declaration_cut"]);self.assertTrue(c["current_declaration_cut"])
        self.assertEqual(c["inventory"],current(**args,include_reach=True))
        early=current(**dict(self.at["09:31"],htf_history=self.history),include_reach=True)
        def geometry(inv):
            return [{k:v for k,v in x.items() if k!="reference_id"} for x in inv["references"]]
        self.assertEqual(geometry(w["inventory"]),geometry(early))
        self.assertTrue(set(x["reference_id"] for x in w["inventory"]["references"]).isdisjoint(x["reference_id"] for x in c["inventory"]["references"]))
        self.assertTrue(any(x["kind"]=="PWH" for x in w["inventory"]["references"]))
        self.assertEqual([x["reach"]["observed_minutes"]+2 for x in w["inventory"]["references"]],
                         [x["reach"]["observed_minutes"] for x in c["inventory"]["references"]])
        for s in (w,c):
            self.assertEqual(s["snapshot_sha256"],digest({k:v for k,v in s.items() if k!="snapshot_sha256"}))
            for ref in s["inventory"]["references"]:
                reach=ref["reach"]
                for k,v in reach.items():
                    if k.startswith("first_") and v:self.assertLessEqual(datetime.fromisoformat(v),datetime.fromisoformat(s["cut"]))
        late=deepcopy(self.history);late["payload"]["available_at"]=args["output"]["payload"]["cut"]
        late["payload_sha256"]=digest(late["payload"])
        b=from_observer(**dict(args,htf_history=late))["snapshots"]
        self.assertIsNone(b[W]["inventory"])
        self.assertEqual(b[W]["status"],"history_not_declared_available_at_trigger")
        self.assertIsNotNone(b[C]["inventory"])
        bad=deepcopy(args);bad["htf_history"]["payload"]["minutes"].pop()
        with self.assertRaises(ValueError):from_observer(**bad)
        self.assertIsNone(from_observer(**dict(self.at["09:31"],htf_history=self.history))["snapshots"][C])

    def test_integrated_projection_preserves_legacy(self):
        from fede_2026_model_review_contract import observer_m1_review
        from fede_2026_m1_trigger_session_context import from_observer as opening
        args=dict(self.at["09:33"],htf_history=self.history)
        inputs={k:v for k,v in args.items() if k!="record_id"}
        legacy=observer_m1_review(**inputs)
        integrated=observer_m1_review(**inputs,include_trigger_context=True)
        self.assertEqual(legacy,[{k:v for k,v in r.items() if k not in ("expanded_opening_trigger_context","period_trigger_context")} for r in integrated])
        for r in integrated:
            q=dict(args,record_id=r["record_id"])
            self.assertEqual(r["expanded_opening_trigger_context"],opening(**q))
            self.assertEqual(r["period_trigger_context"],from_observer(**q))
            self.assertFalse(r["execution_authorized"])
            self.assertEqual(r["status"],"abstain_or_review")
            self.assertNotIn("period_parts",r["htf_context"])
        late=deepcopy(self.history);late["payload"]["available_at"]=args["output"]["payload"]["cut"]
        late["payload_sha256"]=digest(late["payload"])
        r=next(x for x in observer_m1_review(**dict(inputs,htf_history=late),include_trigger_context=True) if x["record_id"]==args["record_id"])
        self.assertIsNone(r["expanded_opening_trigger_context"]["snapshots"][W]["geometry"])
        self.assertIsNone(r["period_trigger_context"]["snapshots"][W]["inventory"])
        self.assertTrue(all(v=="unresolved" for v in r["source_conditions"].values()))
        for bad in (dict(inputs,htf_history=None,include_trigger_context=True),
                    dict(inputs,prefix_rows=None,include_trigger_context=True),
                    dict(inputs,include_trigger_context=1)):
            with self.assertRaises(ValueError):observer_m1_review(**bad)
