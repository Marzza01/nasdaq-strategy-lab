import unittest
from copy import deepcopy
from datetime import date,datetime,timedelta
from fede_live_observer import Observer
from fede_2026_asia_pm_candidates import DATA,load,contiguous
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import observer_m1_review,htf_history_ranges
from fede_2026_m1_abstention_review import review

class ExpandedOpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        o=Observer(day=date(2026,8,20),session="NY_AM",feed_id="fixture",
            contract="MNQU2026",input_kind="offline_replay")
        data=load(DATA);raw=contiguous(data,o.prefix_start,131)
        # Artificial subdivision preserves minute OHLC only, not native 30s evidence.
        for b in raw:
            t=b["timestamp"];op,hi,lo,cl=[round(b[k]*4) for k in ("open","high","low","close")]
            for j,prices in enumerate(((op,hi,lo,cl),(cl,cl,cl,cl))):
                start=t+timedelta(seconds=30*j)
                out=o.ingest(dict(start=start,received_at=start+timedelta(seconds=30),
                    **dict(zip(("open_ticks","high_ticks","low_ticks","close_ticks"),prices)),
                    volume=1,feed_id="fixture",contract="MNQU2026"))
        cls.output=out;cls.rows=o.rows;cls.origin=o.prefix_start
        cls.rid=next(c["record_id"] for ob in out["payload"]["observations"] if ob["cadence"]==60
            for c in ob["candidate_geometry"] if c["identity"]["gap_index"]==126 and c["identity"]["side"]==-1)
        rows=[]
        for start,end in htf_history_ranges(o.prefix_start,5):
            part=contiguous(data,start,int((end-start)/timedelta(minutes=1)))
            if part is None:raise ValueError("Missing fixture history")
            rows.extend([[b["timestamp"].isoformat(),*[round(b[k]*4) for k in ("open","high","low","close")]] for b in part])
        hp=dict(config_sha256=o.config_sha256,input_kind="offline_replay",feed_id="fixture",contract="MNQU2026",
            provenance="continuous_archive_unverified_contract",available_at=o.prefix_start.isoformat(),
            prefix_start=o.prefix_start.isoformat(),minutes=rows)
        cls.history=dict(payload=hp,payload_sha256=digest(hp))
    def row(self,h):
        return next(r for r in observer_m1_review(self.output,prefix_rows=self.rows,htf_history=h) if r["record_id"]==self.rid)
    def test_source_case_and_identity(self):
        short=self.row(None);long=self.row(self.history);x=long["expanded_opening_context"]
        self.assertNotIn("expanded_opening_context",short)
        for k in ("record_id","observer_payload_sha256","ifvg_chronology","opening_liquidity","opening_poi","opening_sequence","approach_path","source_conditions","status"):
            self.assertEqual(short[k],long[k])
        self.assertEqual(x["prepended_minutes"],810)
        self.assertEqual(x["expanded_gap_index"],936)
        self.assertEqual(x["record_id"],self.rid)
        self.assertEqual(x["opening_sequence"]["summary"]["first_strict_close"]["all_completed_before_trigger_bar"],33)
        self.assertEqual(short["opening_sequence"]["summary"]["first_strict_close"]["all_completed_before_trigger_bar"],0)
        self.assertTrue(x["history_declared_available_at_trigger"]["first_wick"])
        self.assertFalse(x["execution_authorized"])
        self.assertNotIn("session_prefix",long["htf_context"])
        a=review(output=self.output,prefix_rows=self.rows,record_id=self.rid)
        b=review(output=self.output,prefix_rows=self.rows,record_id=self.rid,htf_history=self.history)
        flag="prior_completed_joint_sequence_not_observed_at_current_trigger"
        self.assertIn(flag,a["geometry_diagnostics"])
        self.assertNotIn(flag,b["geometry_diagnostics"])
        self.assertEqual(b["opening_diagnostic_scope"],"bound_current_session")
        self.assertEqual(a["source_condition_states"],b["source_condition_states"])
        self.assertFalse(b["execution_authorized"])
    def test_history_guards(self):
        bad=deepcopy(self.history);bad["payload"]["minutes"].pop()
        with self.assertRaises(ValueError):self.row(bad)
        bad["payload_sha256"]=digest(bad["payload"])
        with self.assertRaises(ValueError):self.row(bad)
        bad=deepcopy(self.history);bad["payload"]["available_at"]=(datetime.fromisoformat(self.output["payload"]["cut"])+timedelta(seconds=1)).isoformat()
        bad["payload_sha256"]=digest(bad["payload"])
        with self.assertRaises(ValueError):self.row(bad)

    def test_earlier_trigger_late_history(self):
        from fede_2026_m1_session_opening_context import project
        from fede_2026_model_review_contract import m1_ifvg_chronology,stamp
        from fede_b2026_bracket_replay import Bar
        from fede_historical_geometry import events
        from fede_2026_source_schedule import NY
        origin=datetime(2026,8,16,18,tzinfo=NY)
        raw=contiguous(load(DATA),origin,933)
        raw=[dict(b,timestamp=stamp(b["timestamp"])) for b in raw]
        bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw[810:]]
        cut=bars[-1].start+timedelta(minutes=1);idx=116;ev=events(bars,60)
        gap=next(g for g in ev if g["kind"]=="fvg_formed" and g["reference_index"]==idx)
        ident=dict(gap_index=idx,side=-1,gap_formed_at=gap["available_at"],cut=cut.isoformat())
        c=dict(identity=ident,record_id=digest(ident),gap=gap,comparators=["ifvg_first_strict_close"])
        chrono=m1_ifvg_chronology(bars=bars,cut=cut,candidate=c)
        args=dict(current_session=raw,minute_prefix=bars,cut=cut,candidate=c,chronology=chrono,
            history_sha256="fixture",history_available_at=cut.isoformat())
        x=project(**args)
        self.assertFalse(x["history_declared_available_at_trigger"]["first_wick"])
        self.assertTrue(x["history_declared_available_at_trigger"]["first_strict_close"])
        self.assertTrue(x["earlier_geometry_is_retrospective_if_history_unavailable"])
        self.assertEqual(x["record_id"],c["record_id"])
        bad=deepcopy(args);bad["current_session"][-1]["close"]+=.25
        with self.assertRaises(ValueError):project(**bad)

    def test_expanded_stop_and_risk_binding(self):
        from fede_2026_m1_stop_geometry import from_observer
        from fede_2026_m1_objective_risk_binding import review_objective_risk
        from fede_2026_model_review_contract import review_observer_m1_risk
        from fede_2026_bound_context_review import context_identity
        from fede_2026_source_schedule import NY
        args=dict(output=self.output,prefix_rows=self.rows,record_id=self.rid)
        short=from_observer(**args)
        long=from_observer(**args,htf_history=self.history)
        self.assertEqual(long["record_id"],self.rid)
        self.assertEqual(long["prepended_minutes"],810)
        self.assertTrue(set(r["reference_id"] for r in short["references"]).isdisjoint(r["reference_id"] for r in long["references"]))
        zones={(r["provenance"]["timeframe_minutes"],datetime.fromisoformat(r["provenance"]["formed_at"]).astimezone(NY).strftime("%H:%M"))
            for r in long["references"] if r["kind"]=="poi_upper" and not r["provenance"]["invalidated_by_cut"]}
        self.assertEqual(zones,{(5,"07:30"),(15,"07:45"),(30,"08:00")})
        self.assertEqual(len([r for r in short["references"] if r["kind"]=="poi_upper" and not r["provenance"]["invalidated_by_cut"]]),0)
        r=next(r for r in long["references"] if r["kind"]=="poi_upper" and r["provenance"]["timeframe_minutes"]==30 and not r["provenance"]["invalidated_by_cut"])
        cut=datetime.fromisoformat(self.output["payload"]["cut"])
        context=dict(account_scope="synthetic",instrument="MNQ",feed_id="fixture",day=date(2026,8,20),
            session="NY_AM",as_of=cut,model="M1",opportunity_id=self.rid,trigger_seconds=60)
        _,h=context_identity(context)
        packet=dict(context=context,ledger_inputs=dict(day=context["day"],session=context["session"],as_of=cut,events=[],coverage=[]))
        entry=self.rows[-1]["close_ticks"]
        buffer=max(1,entry-r["price_ticks"]+1)
        plan=dict(context_sha256=h,known_at=cut,equity_usd="10000",risk_percent="0.5",side=-1,
            entry_reference=entry/4,initial_stop=(r["price_ticks"]+buffer)/4,contracts=1,
            entry_fee_per_contract="0.75",exit_fee_per_contract="0.75",entry_slippage_ticks=1,exit_slippage_ticks=1,evidence_ref="synthetic")
        args.update(context_packet=packet,plan=plan)
        pre=review_observer_m1_risk(**args)
        ladder=self.row(self.history)["objective_ladders"]["first_strict_close_observed_at"]
        selection=dict(record_id=self.rid,observer_payload_sha256=self.output["payload_sha256"],
            risk_plan_sha256=pre["declared_risk_review"]["risk_plan_sha256"],history_sha256=self.history["payload_sha256"],
            trigger="first_strict_close_observed_at",final_level_id=ladder["levels"][-1]["level_id"],
            intermediate_level_id=None,contextual_dol_level_id=None,known_at=cut,evidence_ref="synthetic",
            stop_reference=dict(scope="bound_current_session",reference_id=r["reference_id"],buffer_ticks=buffer))
        args.update(selection=selection,htf_history=self.history)
        result=review_objective_risk(**args);stop=result["objective_declaration"]["structural_stop"]
        self.assertEqual(stop["reference"],r)
        self.assertEqual(stop["history_sha256"],self.history["payload_sha256"])
        self.assertEqual(stop["price_ticks"],r["price_ticks"]+buffer)
        self.assertFalse(result["execution_authorized"])
        bad=deepcopy(args);bad["selection"]["stop_reference"].pop("scope")
        with self.assertRaisesRegex(ValueError,"absent from candidate"):review_objective_risk(**bad)
        late=deepcopy(self.history);late["payload"]["available_at"]=cut.isoformat();late["payload_sha256"]=digest(late["payload"])
        later=from_observer(output=self.output,prefix_rows=self.rows,record_id=self.rid,htf_history=late)
        self.assertTrue(all(x["available_at"]==cut.isoformat() for x in later["references"]))
        self.assertTrue(any(x["geometry_available_at"]!=x["available_at"] for x in later["references"]))
        self.assertTrue(set(x["reference_id"] for x in long["references"]).isdisjoint(x["reference_id"] for x in later["references"]))
        bad=deepcopy(args);bad["htf_history"]=late;bad["selection"]["history_sha256"]=late["payload_sha256"]
        # Re-select the same distance under the new packet to isolate the stop ID guard.
        bad["selection"]["final_level_id"]=self.row(late)["objective_ladders"]["first_strict_close_observed_at"]["levels"][-1]["level_id"]
        with self.assertRaisesRegex(ValueError,"absent from candidate"):review_objective_risk(**bad)

    def test_independent_contextual_dol(self):
        from fede_2026_m1_contextual_dol import from_observer
        from fede_2026_m1_objective_risk_binding import review_objective_risk
        from fede_2026_model_review_contract import review_observer_m1_risk
        from fede_2026_bound_context_review import context_identity
        base=dict(output=self.output,prefix_rows=self.rows,record_id=self.rid,htf_history=self.history)
        trigger="first_strict_close_observed_at"
        inv=from_observer(**base,trigger=trigger)
        self.assertEqual(inv["local_direction"],-1)
        refs=inv["references"]
        self.assertTrue(all(r["lower_ticks"]>inv["completed_close_ticks"] if r["direction"]==1 else r["upper_ticks"]<inv["completed_close_ticks"] for r in refs))
        self.assertEqual(len({r["reference_id"] for r in refs}),len(refs))
        point=next(r for r in refs if r["kind"]=="swing" and r["direction"]==1)
        zone=next(r for r in refs if r["kind"]=="fvg_zone" and r["direction"]==1)
        self.assertLess(zone["lower_ticks"],zone["upper_ticks"])
        self.assertFalse(inv["daily_weekly_references_included"])
        cut=datetime.fromisoformat(self.output["payload"]["cut"])
        ctx=dict(account_scope="synthetic",instrument="MNQ",feed_id="fixture",day=date(2026,8,20),
            session="NY_AM",as_of=cut,model="M1",opportunity_id=self.rid,trigger_seconds=60)
        _,h=context_identity(ctx)
        packet=dict(context=ctx,ledger_inputs=dict(day=ctx["day"],session=ctx["session"],as_of=cut,events=[],coverage=[]))
        entry=inv["completed_close_ticks"]/4
        plan=dict(context_sha256=h,known_at=cut,equity_usd="10000",risk_percent="0.5",side=-1,
            entry_reference=entry,initial_stop=entry+5,contracts=1,entry_fee_per_contract="0.75",
            exit_fee_per_contract="0.75",entry_slippage_ticks=1,exit_slippage_ticks=1,evidence_ref="synthetic")
        pre=review_observer_m1_risk(**{k:v for k,v in base.items() if k!="htf_history"},context_packet=packet,plan=plan)
        ladder=self.row(self.history)["objective_ladders"][trigger]
        selection=dict(record_id=self.rid,observer_payload_sha256=self.output["payload_sha256"],
            risk_plan_sha256=pre["declared_risk_review"]["risk_plan_sha256"],history_sha256=self.history["payload_sha256"],
            trigger=trigger,final_level_id=ladder["levels"][-1]["level_id"],intermediate_level_id=None,
            contextual_dol_level_id=None,known_at=cut,evidence_ref="synthetic")
        args=dict(base,context_packet=packet,plan=plan,selection=selection)
        legacy=review_objective_risk(**args)
        for r in (point,zone):
            selection["contextual_dol_reference_id"]=r["reference_id"]
            result=review_objective_risk(**args);d=result["objective_declaration"]["independent_contextual_dol"]
            self.assertEqual(d["reference"],r)
            self.assertFalse(d["context_and_local_direction_match"])
            self.assertEqual(d["tp_relation"],"before_contextual_reference")
            self.assertEqual(result["planned_gross_reward_risk_exact"],legacy["planned_gross_reward_risk_exact"])
            self.assertEqual(result["objective_declaration"]["roles"]["final"],legacy["objective_declaration"]["roles"]["final"])
            self.assertNotEqual(result["objective_declaration_sha256"],legacy["objective_declaration_sha256"])
            self.assertFalse(result["execution_authorized"])
        bad=deepcopy(args);bad["selection"]["contextual_dol_level_id"]=selection["final_level_id"]
        with self.assertRaisesRegex(ValueError,"exactly one"):review_objective_risk(**bad)
        bad=deepcopy(args);bad["selection"]["contextual_dol_reference_id"]="foreign"
        with self.assertRaisesRegex(ValueError,"absent from bound inventory"):review_objective_risk(**bad)
        late=deepcopy(self.history);late["payload"]["available_at"]=cut.isoformat();late["payload_sha256"]=digest(late["payload"])
        changed=from_observer(**dict(base,htf_history=late),trigger=trigger)
        self.assertTrue(set(r["reference_id"] for r in refs).isdisjoint(r["reference_id"] for r in changed["references"]))
        bad=deepcopy(base);bad["htf_history"]["payload"]["minutes"].pop()
        with self.assertRaises(ValueError):from_observer(**bad,trigger=trigger)
