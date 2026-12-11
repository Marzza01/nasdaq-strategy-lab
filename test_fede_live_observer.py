import unittest
from datetime import date,timedelta
from copy import deepcopy
from fede_live_observer import Observer
from fede_historical_geometry import events
from fede_2026_frozen_synthetic_cohort import minute_bars
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import observer_m1_review,opening_liquidity_geometry,opening_poi_geometry,bound_minute_prefix,htf_context_geometry,htf_history_ranges,htf_history_plan,SHARED,SPECIFIC

def make(session="NY_AM"):
    return Observer(day=date(2026,10,1),session=session,feed_id="fixture",contract="MNQZ2026",input_kind="synthetic_test")
def row(o,i,ohlc=(400,404,396,400)):
    t=o.prefix_start+timedelta(seconds=30*i)
    return dict(start=t,received_at=t+timedelta(seconds=30),open_ticks=ohlc[0],high_ticks=ohlc[1],low_ticks=ohlc[2],close_ticks=ohlc[3],volume=3,feed_id="fixture",contract="MNQZ2026")
def warm(o):
    for i in range(239):o.ingest(row(o,i))
class ObserverTests(unittest.TestCase):
    def test_warmup_cadence_and_geometry(self):
        for session in ("NY_AM","ASIA_PM"):
            o=make(session);warm(o)
            for i,prices in enumerate([(400,404,396,400),(410,414,408,412),(420,424,418,422),(422,425,402,420),(420,422,398,400)],239):
                r=o.ingest(row(o,i,prices));p=r["payload"]
                self.assertEqual(r["payload_sha256"],digest(p))
                self.assertEqual(p["phase"],"observing")
                self.assertEqual([x["cadence"] for x in p["observations"]],[30,60] if i%2 else [30])
                for x in p["observations"]:
                    s=o.bars if x["cadence"]==30 else minute_bars(o.bars)
                    self.assertEqual(x["new_geometry"],[e for e in events(s,x["cadence"]) if e["index"]==len(s)-1])
                    for c in x["candidate_geometry"]:self.assertIsNone(c["selected_model"])
                self.assertFalse(p["execution_authorized"]);self.assertFalse(p["live_feed_connected"])
            self.assertTrue(any(x["candidate_geometry"] for x in p["observations"]))
    def test_gap_duplicate_and_fail_closed(self):
        for i in (0,2):
            o=make();o.ingest(row(o,0))
            with self.assertRaises(ValueError):o.ingest(row(o,i))
            self.assertEqual(len(o.rows),1);self.assertTrue(o.halted)
            with self.assertRaisesRegex(ValueError,"halted"):o.ingest(row(o,1))
    def test_bad_provenance_and_clock(self):
        for k,v in (("contract","MNQH2027"),("feed_id","other"),("volume",0),("low_ticks",500),("received_at",None)):
            o=make();q=row(o,0);q[k]=o.prefix_start if v is None else v
            with self.assertRaises(ValueError):o.ingest(q)
            self.assertEqual(o.rows,[])
    def test_determinism_and_no_future(self):
        a,b=make(),make()
        for i in range(241):
            q=row(a,i);self.assertEqual(a.ingest(q),b.ingest(deepcopy(q)))
        prior=deepcopy(a.rows);b.ingest(row(b,241,(500,510,490,505)))
        self.assertEqual(a.rows,prior);self.assertNotEqual(a.rows,b.rows)
    def test_session_end(self):
        o=make()
        # Test exact boundary using real contiguous ingestion.
        for i in range(420):r=o.ingest(row(o,i))
        self.assertEqual(r["payload"]["phase"],"session_end")
        self.assertEqual(r["payload"]["observations"],[])
        with self.assertRaises(ValueError):o.ingest(row(o,420))


class M1ObserverReviewTests(unittest.TestCase):
    def test_geometry_to_source_review(self):
        o=make();warm(o);results=[]
        for i,prices in enumerate([(400,404,396,400),(410,414,408,412),(420,424,418,422),
                                  (422,425,402,420),(420,422,398,400),(400,404,396,400)],239):
            r=o.ingest(row(o,i,prices));prior=deepcopy(r)
            projected=observer_m1_review(r,prefix_rows=o.rows)
            self.assertEqual(r,prior)
            self.assertEqual(len(projected),sum(len(x["candidate_geometry"]) for x in r["payload"]["observations"] if x["cadence"]==60))
            results.extend(projected)
        self.assertTrue(results)
        for x in results:
            self.assertEqual(set(x["source_conditions"]),set(SHARED+SPECIFIC["M1"]))
            self.assertEqual(set(x["source_conditions"].values()),{"unresolved"})
            self.assertEqual(x["status"],"abstain_or_review")
            self.assertIsNone(x["source_model"]);self.assertFalse(x["trade_signal"])
            self.assertEqual(x["opening_poi"]["timeframes"],[5,15,30])
    def test_payload_tamper_and_promotion_rejected(self):
        o=make();r=o.ingest(row(o,0))
        r["payload"]["trade_signal"]=True
        with self.assertRaisesRegex(ValueError,"integrity"):observer_m1_review(r)
        r["payload_sha256"]=digest(r["payload"])
        with self.assertRaisesRegex(ValueError,"authorization"):observer_m1_review(r)

class OpeningLiquidityTests(unittest.TestCase):
    def test_preopening_vs_opening_and_same_bar(self):
        from datetime import datetime,timezone
        cut=datetime(2026,12,10,14,33,tzinfo=timezone.utc)
        def r(ref,w,pen,reclaim):
            return dict(ref=ref,width=w,confirmed=ref+w,side=1,penetration=pen,reclaim=reclaim)
        ctx={"liquidity_refs":[r(115,1,119,121),r(117,2,120,122),r(119,1,121,None)]}
        result=opening_liquidity_geometry(cut=cut,completed_bars=123,side=-1,context=ctx,gap_index=120)
        a,b,c=result["references"]
        self.assertEqual((a["penetration_phase"],a["reclaim_phase"]),("before_open","at_or_after_open"))
        self.assertEqual(b["reclaim_relation_to_cut"],"same_bar")
        self.assertEqual(b["gap_formation_relation"],"same_bar_as_penetration")
        self.assertEqual(c["reclaim_relation_to_cut"],"unobserved")
        self.assertTrue(result["any_preopening_penetration_reclaimed_after_open"])
        self.assertTrue(result["any_opening_penetration_reclaimed"])
        self.assertIsNone(result["source_selected_reference"])
        self.assertFalse(result["intrabar_order_known"])
    def test_future_and_unconfirmed_references_rejected(self):
        from datetime import datetime,timezone
        cut=datetime(2026,12,10,14,33,tzinfo=timezone.utc)
        for pen,reclaim in ((119,121),(120,123)):
            ctx={"liquidity_refs":[dict(ref=118,width=1,confirmed=119,side=1,penetration=pen,reclaim=reclaim)]}
            with self.assertRaisesRegex(ValueError,"chronology"):
                opening_liquidity_geometry(cut=cut,completed_bars=123,side=-1,context=ctx,gap_index=120)

class OpeningPOITests(unittest.TestCase):
    def test_prefix_binding_rejects_future_and_tamper(self):
        o=make()
        for i in range(240):r=o.ingest(row(o,i))
        self.assertEqual(len(bound_minute_prefix(r["payload"],o.rows,120)),120)
        modified=deepcopy(o.rows);modified[0]["close_ticks"]+=1
        for bad in (modified,o.rows[:-1],o.rows+[o.rows[-1]]):
            with self.assertRaisesRegex(ValueError,"prefix identity"):
                bound_minute_prefix(r["payload"],bad,120)
    def test_source_example_30m_comparator(self):
        from datetime import datetime
        from fede_2026_asia_pm_candidates import DATA,load,contiguous
        from fede_2026_source_schedule import NY
        from fede_b2026_bracket_replay import Bar
        start=datetime(2026,8,17,7,30,tzinfo=NY)
        cut=datetime(2026,8,17,9,33,tzinfo=NY)
        opening=datetime(2026,8,17,9,30,tzinfo=NY)
        for symbol in ("NQ","MNQ"):
            raw=contiguous(load(DATA.with_name(symbol+"_1m_sample.csv")),start,123)
            self.assertIsNotNone(raw)
            bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw]
            refs=dict(opening=opening.isoformat(),references=[dict(penetration_phase="at_or_after_open",penetration_bar_start=opening.isoformat())])
            result=opening_poi_geometry(bars=bars,cut=cut,side=-1,opening_refs=refs)
            z=next(z for z in result["zones"] if z["timeframe_minutes"]==30 and datetime.fromisoformat(z["formation_available_at"])==datetime(2026,8,17,9,tzinfo=NY))
            self.assertEqual(datetime.fromisoformat(z["opening_contact_bar"]),opening)
            self.assertEqual(datetime.fromisoformat(z["later_close_away_bar"]),opening+timedelta(minutes=1))
            self.assertEqual(z["liquidity_contact_relations"]["same_bar"],1)
            self.assertFalse(z["source_selected"])
            self.assertFalse(result["intrabar_order_known"])
            self.assertIsNone(result["source_poi_selected"])

class M1HTFTests(unittest.TestCase):
    def test_history_binding_and_gaps(self):
        o=make();warm(o);r=o.ingest(row(o,239))
        p=r["payload"];bars=bound_minute_prefix(p,o.rows,120)
        base=htf_context_geometry(payload=p,minute_prefix=bars,prefix_rows=o.rows)
        self.assertFalse(base["all_4h_variants_sufficient"])
        ranges=htf_history_ranges(o.prefix_start)
        minutes=[[ (a+timedelta(minutes=i)).isoformat(),400,404,396,400]
            for a,b in ranges for i in range(int((b-a)/timedelta(minutes=1)))]
        h=dict(config_sha256=p["config_sha256"],input_kind=p["input_kind"],feed_id="fixture",contract="MNQZ2026",
            provenance="synthetic_test",available_at=o.prefix_start.isoformat(),prefix_start=o.prefix_start.isoformat(),minutes=minutes)
        def inspect(h):
            return htf_context_geometry(payload=p,minute_prefix=bars,prefix_rows=o.rows,history=dict(payload=h,payload_sha256=digest(h)))
        x=inspect(h)
        self.assertEqual(x["prior_complete_sessions"],5);self.assertEqual(len(x["variants"]),24)
        self.assertIsNone(x["source_alignment"]);self.assertFalse(x["source_context_certified"])
        for bad in (dict(h,contract="MNQH2027"),dict(h,minutes=minutes[:-1]),dict(h,available_at=(o.start+timedelta(minutes=1)).isoformat()),dict(h,provenance="continuous_archive_unverified_contract")):
            with self.assertRaises(ValueError):inspect(bad)
    def test_asia_evening_nominal_session(self):
        o=make("ASIA_PM")
        ranges=htf_history_ranges(o.prefix_start)
        self.assertEqual(ranges[-1][0],o.prefix_start)
        self.assertEqual(ranges[-1][1],o.prefix_start)
        self.assertEqual(len(ranges),6)

    def test_lookback_calendar_and_roll_disclosure(self):
        from datetime import datetime
        from fede_2026_source_schedule import NY
        origin=datetime(2026,9,16,7,30,tzinfo=NY)
        plan=htf_history_plan(origin,20)
        self.assertEqual(plan["nominal_prior_weekdays"],20)
        self.assertEqual(plan["excluded_calendar_dates"],["2026-09-07","2026-09-08"])
        self.assertEqual(len(plan["included_prior_dates"]),18)
        self.assertEqual(plan["roll_boundaries"][0]["roll_date"],"2026-09-14")
        self.assertFalse(plan["exact_holiday_hours_verified"])
        for bad in (0,6,True,21):
            with self.assertRaises(ValueError):htf_history_plan(origin,bad)


class M1IFVGChronologyTests(unittest.TestCase):
    def test_source_case_prefix_discrimination(self):
        from datetime import datetime
        from fede_2026_source_schedule import NY
        from fede_2026_asia_pm_candidates import DATA,load,contiguous
        from fede_b2026_bracket_replay import Bar
        from fede_2026_model_review_contract import m1_ifvg_chronology
        origin=datetime(2026,8,17,7,30,tzinfo=NY)
        for sym in ("NQ","MNQ"):
            raw=contiguous(load(DATA.with_name(sym+"_1m_sample.csv")),origin,123)
            bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw]
            for n,idx,state,delay in ((121,116,"wick_observed_close_unresolved",None),
                                      (123,116,"strict_close_after_wick",120),
                                      (123,121,"same_completed_bar",0)):
                prefix=bars[:n]
                cut=origin+timedelta(minutes=n)
                ev=events(prefix,60)
                gap=next(e for e in ev if e["kind"]=="fvg_formed" and e["reference_index"]==idx)
                kinds=sorted(e["kind"] for e in ev if e["reference_index"]==idx and e["index"]==n-1
                    and e["kind"] in ("ifvg_first_wick","ifvg_first_strict_close"))
                c=dict(identity=dict(gap_index=idx,side=-1,gap_formed_at=gap["available_at"]),gap=gap,comparators=kinds)
                x=m1_ifvg_chronology(bars=prefix,cut=cut,candidate=c)
                self.assertEqual(x["completed_bar_state"],state)
                self.assertEqual(x["completed_interval_seconds"],delay)
                self.assertIsNone(x["source_trigger_selected"])
                self.assertFalse(x["source_invalidation_certified"])
                with self.assertRaises(ValueError):
                    m1_ifvg_chronology(bars=prefix,cut=cut,candidate=dict(c,comparators=[]))
                with self.assertRaises(ValueError):
                    m1_ifvg_chronology(bars=prefix,cut=cut-timedelta(minutes=1),candidate=c)


class M1ObjectivePathTests(unittest.TestCase):
    def test_source_target_before_decision(self):
        from datetime import datetime
        from fede_2026_source_schedule import NY
        from fede_2026_asia_pm_candidates import DATA,load,contiguous
        from fede_b2026_bracket_replay import Bar
        from fede_2026_model_review_contract import m1_objective_path_geometry
        origin=datetime(2026,8,17,7,30,tzinfo=NY)
        for sym in ("NQ","MNQ"):
            raw=contiguous(load(DATA.with_name(sym+"_1m_sample.csv")),origin,123)
            bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw]
            cut=origin+timedelta(minutes=123)
            result=m1_objective_path_geometry(bars=bars,cut=cut,side=-1)
            target=next(r for r in result["point_references"] if r["reference_index"]==79)
            self.assertEqual(target["pivot_widths"],[1,2])
            self.assertTrue(target["threshold_unobserved"])
            self.assertIsNone(target["first_range_overlap_at"])
            self.assertGreater(target["distance_ticks"],0)
            self.assertEqual(set(target["path_zone_counts"]),{"1","5","15","30"})
            self.assertIsNone(result["source_final_target"])
            self.assertIsNone(result["source_path_clear"])
            with self.assertRaises(ValueError):
                m1_objective_path_geometry(bars=bars,cut=cut-timedelta(minutes=1),side=-1)

    def test_threshold_not_equivalent_to_overlap_or_clear_path(self):
        from datetime import datetime,timezone
        from fede_b2026_bracket_replay import Bar
        from fede_2026_model_review_contract import m1_objective_path_geometry
        origin=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
        prices=[(100,101,99,100),(100,102,98,100),(100,110,99,100),
                (100,103,98,100),(100,102,99,100),(112,113,111,112),
                (100,104,99,100)]
        bars=[Bar(origin+timedelta(minutes=i),*p) for i,p in enumerate(prices)]
        result=m1_objective_path_geometry(bars=bars,cut=origin+timedelta(minutes=len(bars)),side=1)
        point=next(p for p in result["point_references"] if p["reference_index"]==2)
        self.assertFalse(point["threshold_unobserved"])
        self.assertIsNotNone(point["first_strict_penetration_at"])
        self.assertIsNone(point["first_range_overlap_at"])
        self.assertIsNone(result["source_path_clear"])


class M1ManagementBindingTests(unittest.TestCase):
    def test_declared_risk_cannot_promote_geometry(self):
        from datetime import datetime
        from fede_2026_bound_context_review import context_identity
        from fede_2026_model_review_contract import review_observer_m1_risk
        o=make();warm(o)
        for i,prices in enumerate([(400,404,396,400),(410,414,408,412),(420,424,418,422),
                                  (422,425,402,420),(420,422,398,400),(400,404,396,400)],239):
            output=o.ingest(row(o,i,prices))
            records=observer_m1_review(output,prefix_rows=o.rows)
            if records:break
        self.assertTrue(records)
        r=records[0];oid=r["record_id"];cut=datetime.fromisoformat(r["decision_cut"])
        c=next(c for obs in output["payload"]["observations"] for c in obs["candidate_geometry"] if c["record_id"]==oid)
        side=c["identity"]["side"]
        context=dict(account_scope="synthetic",instrument="MNQ",feed_id="fixture",
            day=date(2026,10,1),session="NY_AM",as_of=cut,model="M1",opportunity_id=oid,trigger_seconds=60)
        _,h=context_identity(context)
        packet=dict(context=context,ledger_inputs=dict(day=context["day"],session=context["session"],as_of=cut,events=[],coverage=[]))
        plan=dict(context_sha256=h,known_at=cut,equity_usd="10000",risk_percent="0.5",side=side,
            entry_reference=100,initial_stop=100-side*5,contracts=4,entry_fee_per_contract="0.75",
            exit_fee_per_contract="0.75",entry_slippage_ticks=1,exit_slippage_ticks=1,evidence_ref="synthetic")
        kwargs=dict(output=output,prefix_rows=o.rows,record_id=oid,context_packet=packet,plan=plan)
        result=review_observer_m1_risk(**kwargs)
        self.assertEqual(result["declared_risk_review"]["maximum_whole_contracts"],4)
        self.assertEqual(result["status"],"abstain_or_review")
        self.assertFalse(result["execution_authorized"])
        self.assertIsNone(r["management"]["account_equity"])
        self.assertIsNone(r["management"]["initial_stop"])
        with self.assertRaises(ValueError):
            review_observer_m1_risk(**dict(kwargs,plan=dict(plan,side=-side)))
        with self.assertRaises(ValueError):
            review_observer_m1_risk(**dict(kwargs,record_id="unrelated"))

        # Explicit supplied test records only: no fabricated market or broker activity.
        from fede_2026_model_review_contract import reconcile_observer_m1_position
        from copy import deepcopy
        rr=result["declared_risk_review"]
        receipt=datetime.fromisoformat(output["payload"]["received_at"])
        entry=receipt+timedelta(seconds=2)
        asof=entry+timedelta(seconds=60)
        position=dict(as_of=asof,side=side,
            order=dict(type="market",requested_at=receipt+timedelta(seconds=1),
                limit_price=None,contracts=4,evidence_ref="synthetic"),
            entry_fill=dict(at=entry,known_at=entry,price=100,contracts=4,
                commission_usd="3",evidence_ref="synthetic"),exit_fills=[],
            plan=dict(initial_stop=100-side*5,final_target=100+side*10,
                intermediate=100+side*4,known_at=receipt,evidence_ref="synthetic"),events={})
        binding=dict(risk_plan_sha256=rr["risk_plan_sha256"],
            budget_snapshot_sha256=rr["budget_snapshot_sha256"],trade_id="synthetic-trade",
            known_at=entry,evidence_ref="synthetic")
        scope=dict(account_scope="synthetic",contract=o.rows[0]["contract"],feed_id="fixture",
            record_id=oid,observer_payload_sha256=output["payload_sha256"],
            trade_id=binding["trade_id"],known_at=entry,evidence_ref="synthetic")
        report=dict(trade_id=binding["trade_id"],opportunity_id=oid,event_at=entry,
            known_at=entry,evidence_ref="synthetic")
        events=[dict(opportunity_id=oid,model="M1",state=state,event_at=t,known_at=t,
                     evidence_ref="synthetic") for state,t in (
            ("observed",cut-timedelta(seconds=1)),("available",cut),("taken",entry))]
        post=dict(day=context["day"],session=context["session"],as_of=asof,
            events=events,coverage=[],execution_reports=[report])
        args=dict(kwargs,position=position,position_binding=binding,
            position_scope=scope,post_ledger_inputs=post)
        before=deepcopy(args)
        x=reconcile_observer_m1_position(**args)
        self.assertEqual(args,before)
        self.assertTrue(x["reported_budget_consumed"])
        self.assertEqual(x["post_entry_budget"]["matched_current_report_ids"],["synthetic-trade"])
        self.assertEqual(x["position_reconciliation"]["position_review"]["reported_remaining_contracts"],4)
        self.assertFalse(x["execution_authorized"])
        self.assertFalse(x["broker_protection_authenticated"])
        closed=deepcopy(args)
        closed["position"]["exit_fills"]=[dict(at=entry+timedelta(seconds=30),
            known_at=entry+timedelta(seconds=30),price=100+side*10,contracts=4,
            commission_usd="3",evidence_ref="synthetic")]
        y=reconcile_observer_m1_position(**closed)
        self.assertTrue(y["reported_budget_consumed"])
        self.assertEqual(y["position_reconciliation"]["position_review"]["reported_remaining_contracts"],0)
        for key,value in (("contract","MNQH2027"),("account_scope","other"),("trade_id","other")):
            bad=deepcopy(args);bad["position_scope"][key]=value
            with self.assertRaisesRegex(ValueError,"scope mismatch"):
                reconcile_observer_m1_position(**bad)
        bad=deepcopy(args);bad["post_ledger_inputs"]["execution_reports"]=[]
        with self.assertRaisesRegex(ValueError,"Missing linked"):
            reconcile_observer_m1_position(**bad)
        bad=deepcopy(args);bad["post_ledger_inputs"]["execution_reports"][0]["opportunity_id"]="other"
        with self.assertRaisesRegex(ValueError,"differs from supplied entry"):
            reconcile_observer_m1_position(**bad)
        bad=deepcopy(args);bad["position"]["order"]["requested_at"]=receipt-timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"precedes observer receipt"):
            reconcile_observer_m1_position(**bad)

        bad=deepcopy(args)
        earlier=dict(trade_id="earlier-synthetic",opportunity_id=None,
            event_at=cut-timedelta(seconds=2),known_at=cut-timedelta(seconds=2),
            evidence_ref="synthetic")
        bad["context_packet"]["ledger_inputs"]["execution_reports"]=[earlier]
        with self.assertRaisesRegex(ValueError,"Previously visible ledger evidence missing"):
            reconcile_observer_m1_position(**bad)


class M1ApproachTests(unittest.TestCase):
    def test_source_scope_and_reference_binding(self):
        from datetime import datetime
        from fede_2026_source_schedule import NY
        from fede_2026_asia_pm_candidates import DATA,load,contiguous
        from fede_b2026_bracket_replay import Bar
        from fede_historical_context import liquidity
        from fede_2026_model_review_contract import m1_approach_geometry
        origin=datetime(2026,8,17,7,30,tzinfo=NY)
        cut=origin+timedelta(minutes=123)
        for sym in ("NQ","MNQ"):
            raw=contiguous(load(DATA.with_name(sym+"_1m_sample.csv")),origin,123)
            bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw]
            ev=events(bars,60)
            for idx in (116,121):
                c=dict(identity=dict(gap_index=idx,side=-1))
                opening=opening_liquidity_geometry(cut=cut,completed_bars=len(bars),side=-1,
                    context={"liquidity_refs":liquidity(bars,ev)},gap_index=idx)
                x=m1_approach_geometry(bars=bars,cut=cut,candidate=c,opening=opening)
                prefix=x["scopes"][x["prefix_scope"]]["variants"]["triplet_start"]
                self.assertEqual(prefix["first_strict_close_now"],2)
                self.assertTrue(prefix["candidate_included"])
                at_open=x["scopes"][x["opening_scope"]]["variants"]
                self.assertEqual(at_open["triplet_start"]["first_strict_close_now"],0)
                self.assertEqual(at_open["formation_bar"]["first_strict_close_now"],1)
                self.assertEqual(at_open["formation_bar"]["candidate_included"],idx==121)
                links=[r for r in x["reference_links"] if r["reference_index"]==117]
                self.assertTrue(links)
                self.assertTrue(all(r["anchors"]["reference_start"]=="117" for r in links))
                self.assertIsNone(x["source_path_clear"])
                sensitivity=x["chronological_sensitivity"]
                self.assertLess(sensitivity["before_wick"]["scope_count"],sensitivity["all_scopes"]["scope_count"])
                self.assertLessEqual(sensitivity["reference_known_before_wick"]["scope_count"],sensitivity["before_wick"]["scope_count"])
                self.assertEqual(x["scopes"]["120"]["first_wick_bar_relation"],"same_bar_start" if idx==116 else "before")
                pen=sensitivity["opening_penetration_known_before_wick"]["scope_count"]
                self.assertEqual(pen==0,idx==116)
                self.assertLessEqual(sensitivity["opening_reclaim_known_before_wick"]["scope_count"],pen)
                self.assertGreater(sensitivity["opening_penetration_known_before_strict_close"]["scope_count"],0)
                self.assertLessEqual(sensitivity["opening_reclaim_known_before_strict_close"]["scope_count"],
                    sensitivity["opening_penetration_known_before_strict_close"]["scope_count"])
                for r in links:
                    self.assertEqual(r["anchor_knowledge"]["reference_start"]["available_at"],
                        x["scopes"][r["anchors"]["confirmation_available"]]["anchor_at"])
                self.assertTrue(x["chronological_filter_is_comparator_not_source_rule"])
                bad=deepcopy(opening);bad["references"].pop()
                with self.assertRaisesRegex(ValueError,"reference identity"):
                    m1_approach_geometry(bars=bars,cut=cut,candidate=c,opening=bad)
                with self.assertRaisesRegex(ValueError,"cutoff"):
                    m1_approach_geometry(bars=bars,cut=cut-timedelta(minutes=1),candidate=c,opening=opening)


class M1JointSequenceTests(unittest.TestCase):
    def test_source_case_joint_sequence(self):
        from datetime import datetime
        from fede_2026_source_schedule import NY
        from fede_2026_asia_pm_candidates import DATA,load,contiguous
        from fede_b2026_bracket_replay import Bar
        from fede_historical_context import liquidity
        from fede_2026_model_review_contract import m1_ifvg_chronology,m1_joint_opening_sequence
        origin=datetime(2026,8,17,7,30,tzinfo=NY)
        for sym in ("NQ","MNQ"):
            raw=contiguous(load(DATA.with_name(sym+"_1m_sample.csv")),origin,123)
            bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw]
            for n,idx in ((121,116),(123,116),(123,121)):
                prefix=bars[:n];cut=origin+timedelta(minutes=n);ev=events(prefix,60)
                gap=next(e for e in ev if e["kind"]=="fvg_formed" and e["reference_index"]==idx)
                kinds=sorted(e["kind"] for e in ev if e["reference_index"]==idx and e["index"]==n-1
                    and e["kind"] in ("ifvg_first_wick","ifvg_first_strict_close"))
                c=dict(identity=dict(gap_index=idx,side=-1,gap_formed_at=gap["available_at"]),gap=gap,comparators=kinds)
                opening=opening_liquidity_geometry(cut=cut,completed_bars=n,side=-1,
                    context={"liquidity_refs":liquidity(prefix,ev)},gap_index=idx)
                poi=opening_poi_geometry(bars=prefix,cut=cut,side=-1,opening_refs=opening)
                chrono=m1_ifvg_chronology(bars=prefix,cut=cut,candidate=c)
                kwargs=dict(bars=prefix,cut=cut,candidate=c,opening=opening,poi=poi,chronology=chrono)
                result=m1_joint_opening_sequence(**kwargs)
                pairs=[p for p in result["pairs"] if p["reference_index"]==117 and p["poi_timeframe_minutes"]==30
                    and datetime.fromisoformat(p["poi_formation_available_at"]).astimezone(NY).hour==9]
                self.assertTrue(pairs)
                for p in pairs:
                    self.assertEqual(p["penetration_vs_contact"],"same_bar")
                    self.assertFalse(p["triggers"]["first_wick"]["strict_distinct_bar_order"])
                    self.assertEqual(p["triggers"]["first_wick"]["all_completed_before_trigger_bar"],idx==121)
                    self.assertEqual(p["triggers"]["first_strict_close"]["trigger_observed"],n==123)
                    self.assertEqual(p["triggers"]["first_strict_close"]["all_completed_before_trigger_bar"],n==123)
                self.assertIsNone(result["source_sequence_selected"])
                self.assertFalse(result["source_sequence_certified"])
                self.assertFalse(result["intrabar_order_known"])
                bad=deepcopy(poi);bad["zones"].pop()
                with self.assertRaisesRegex(ValueError,"POI identity"):
                    m1_joint_opening_sequence(**dict(kwargs,poi=bad))
                bad=deepcopy(chrono);bad["first_wick_observed_at"]=cut.isoformat()
                if bad!=chrono:
                    with self.assertRaisesRegex(ValueError,"IFVG identity"):
                        m1_joint_opening_sequence(**dict(kwargs,chronology=bad))
