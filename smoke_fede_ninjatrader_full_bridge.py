"""Offline full historical session through real Python spool adapter; no NinjaTrader runtime."""
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime,timedelta
from collections import Counter
from time import perf_counter
from fede_m1_review_output import publish
from fede_m1_capture_processing_benchmark import stats
import json
from fede_historical_tapes import PUBLIC as MANIFEST,PRIVATE as TAPES
from fede_historical_geometry import restore,events
from fede_live_observer_store import ObserverStore
from fede_live_transport_supervisor import Supervisor
from fede_ninjatrader_spool import NinjaTraderSpool,FEED
from fede_ninjatrader_capture import review_step
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import observer_m1_review,htf_history_ranges,htf_context_geometry,bound_minute_prefix
from fede_2026_asia_pm_candidates import DATA,load,contiguous

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_ninjatrader_full_bridge_section308_2026-12-11.json"
def build():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    if digest(m["rows"])!=m["manifest_sha256"]:raise ValueError("Manifest mismatch")
    i=next(i for i,x in enumerate(m["rows"]) if x["day"]=="2026-09-16" and x["session"]=="NY_AM")
    t=restore(json.loads(TAPES.read_text(encoding="utf-8"))[i],m["rows"][i])
    cfg=dict(day=t.day,session=t.session,feed_id=FEED,contract="MNQZ2026",input_kind="offline_replay")
    perm=dict(kind="declared_provider_permission",feed_id=FEED,contract=cfg["contract"],
        expires_at=(t.end+timedelta(minutes=1)).isoformat(),evidence_ref="offline_fixture_not_real_permission",
        local_export=True,local_storage=True,programmatic_analysis=True,no_real_orders=True)
    now=t.prefix_start
    def clock():return now
    def close(i):return t.half[i].start+timedelta(seconds=30)
    def write(i,mode):
        b=t.half[i];key=close(i).strftime("%Y%m%dT%H%M%SZ")
        p=folder/(cfg["contract"]+"_"+key+"."+mode+".bar")
        p.write_text(",".join([cfg["contract"],key]+[str(round(getattr(b,k)*4)) for k in ("open","high","low","close")]+[str(t.volume_half[i])]),encoding="utf-8")
    def sup(s):return Supervisor(s,NinjaTraderSpool(s,folder,permission=perm,now=clock),now=clock)
    states=Counter();ordinary={};timings=[];exports=[]
    def step(q,expected):
        begin=perf_counter()
        r=q.step();states[r["status"]]+=1
        if r["status"]!=expected:raise ValueError("Unexpected supervisor state: "+r["status"])
        if expected=="accepted":
            received=perf_counter()
            reviewed,available=review_step(r,prefix_rows=q.store.observer.rows,history=history,expanded=True)
            if not available:raise ValueError("Fixture history unexpectedly unavailable")
            evaluated=perf_counter()
            meta=publish(review_dir,reviewed)
            # Local compact log, not a measurement of interactive terminal rendering.
            with log.open("a",encoding="utf-8") as f:
                f.write(json.dumps(dict(accepted_bars=q.store.count,m1_review_candidates=len(reviewed),**meta),allow_nan=False)+chr(10))
                f.flush()
            finished=perf_counter()
            if q.store.count in ordinary:raise ValueError("Duplicate ordinary capture")
            ordinary[q.store.count]=reviewed
            timings.append(dict(seq=q.store.count,candidates=len(reviewed),transport_seconds=received-begin,
                review_seconds=evaluated-received,publication_and_log_seconds=finished-evaluated,total_seconds=finished-begin))
            if reviewed:exports.append(meta)
            if q.store.count%30==0:print("CAPTURE "+str(q.store.count)+"/420",flush=True)
        return r
    with TemporaryDirectory() as d:
        folder=Path(d)/"spool";folder.mkdir();db=Path(d)/"observer.db"
        review_dir=Path(d)/"reviews";review_dir.mkdir();log=Path(d)/"compact.jsonl"
        raw=load(DATA);histories={}
        with ObserverStore(db,**cfg) as s:
            for lookback in (5,10,20):
                history_rows=[]
                for a,b in htf_history_ranges(t.prefix_start,lookback):
                    part=contiguous(raw,a,int((b-a)/timedelta(minutes=1)))
                    if part is None:raise ValueError("Missing archived HTF coverage")
                    history_rows.extend([[x["timestamp"].isoformat(),*[round(x[k]*4) for k in ("open","high","low","close")]] for x in part])
                hp=dict(config_sha256=s.observer.config_sha256,input_kind=cfg["input_kind"],
                    feed_id=cfg["feed_id"],contract=cfg["contract"],provenance="continuous_archive_unverified_contract",
                    available_at=t.prefix_start.isoformat(),prefix_start=t.prefix_start.isoformat(),minutes=history_rows,
                    nominal_prior_weekdays=lookback)
                histories[lookback]=dict(payload=hp,payload_sha256=digest(hp))
            history=histories[20]
            q=sup(s)
            # Historical warmup available only retrospectively; first normal step at cut 240+5s.
            for i in range(240):write(i,"historical")
            now=close(239)+timedelta(seconds=5)
            r=step(q,"recovered")
            if r["recovery"]["payload"]["recovered_bars"]!=240:raise ValueError("Warmup count")
            for i in range(240,330):
                write(i,"realtime");now=close(i);step(q,"accepted")
            previous=s.status()
        print("BRIDGE 330/420, reopening",flush=True)
        with ObserverStore(db,**cfg) as s:
            if s.status()!=previous:raise ValueError("Checkpoint mismatch")
            q=sup(s);now=close(335)+timedelta(seconds=5)
            for i in range(330,335):write(i,"historical")
            step(q,"awaiting_backfill")
            if s.count!=330:raise ValueError("Partial recovery committed")
            write(335,"historical");step(q,"recovered")
            for i in range(336,420):
                write(i,"realtime");now=close(i);step(q,"accepted")
            step(q,"complete")
            recovered=s._recovery_history();final=s.status()
            if [r["payload"]["recovered_bars"] for r in recovered]!=[240,6]:raise ValueError("Recovery history")
            rows=[json.loads(x[0]) for x in s.db.execute("SELECT output FROM observer_events ORDER BY seq")]
            inputs=list(s.observer.rows)
            if len(rows)!=420:raise ValueError("Missing bars")
        with ObserverStore(db,**cfg) as s:
            if s.status()!=final or s._recovery_history()!=recovered:raise ValueError("Final reopen mismatch")
        if len(ordinary)!=174 or len(timings)!=174:raise ValueError("Missing ordinary capture timing")
        for meta in exports:
            saved=json.loads((review_dir/meta["m1_review_file"]).read_bytes())
            if digest(saved)!=meta["m1_reviews_sha256"]:raise ValueError("Export digest mismatch")
        if len(list(review_dir.iterdir()))!=len(exports):raise ValueError("Unexpected export file")
        logged=[json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
        if len(logged)!=174 or [x["accepted_bars"] for x in logged]!=list(ordinary):
            raise ValueError("Compact log mismatch")
        sensitivity={}
        first=next((n,r) for n,r in enumerate(rows,1) if any(x["cadence"]==60 and x["candidate_geometry"] for x in r["payload"]["observations"]))
        n,r=first
        p=r["payload"];obs=next(x for x in p["observations"] if x["cadence"]==60)
        b=bound_minute_prefix(p,inputs[:n],obs["completed_bars"])
        for lookback,h in histories.items():
            x=htf_context_geometry(payload=p,minute_prefix=b,prefix_rows=inputs[:n],history=h)
            sensitivity[str(lookback)]=dict(cut=p["cut"],history_sha256=h["payload_sha256"],
                history_minutes=len(h["payload"]["minutes"]),history_coverage=x["history_coverage"],
                four_hour_sufficient_variants=x["four_hour_sufficient_variants"],
                four_hour_consensus=x["four_hour_consensus"],
                four_hour_states={k:v["state"] for k,v in x["variants"].items() if k.startswith("240m_")})
        expected={}
        for sec,bars in ((30,t.half),(60,t.minute)):
            for e in events(bars,sec):
                cut=datetime.fromisoformat(e["available_at"])
                if t.start<=cut<t.end:expected.setdefault((sec,e["available_at"]),[]).append(e)
        actual={};candidates=Counter();m1=[];ordinary_m1=[];recovery_m1=[]
        recovered_seqs={i for x in recovered for i in range(x["payload"]["first_seq"],x["payload"]["last_seq"]+1)}
        for n,r in enumerate(rows,1):
            p=r["payload"]
            if n in recovered_seqs:
                reviewed,available=review_step(dict(status="recovered"),prefix_rows=inputs[:n],history=history,expanded=True)
                if reviewed or available:raise ValueError("Recovered interval promoted to ordinary review")
                diagnostic=observer_m1_review(r,prefix_rows=inputs[:n],htf_history=history,include_trigger_context=True)
                recovery_m1.extend(diagnostic);m1.extend(diagnostic)
            else:
                reviewed=ordinary[n]
                ordinary_m1.extend(reviewed);m1.extend(reviewed)
            if p["execution_authorized"] or p["trade_signal"] or p["live_feed_connected"]:raise ValueError("Invalid promotion")
            for x in p["observations"]:
                k=(x["cadence"],p["cut"])
                if k in actual or x["new_geometry"]!=expected.get(k,[]):raise ValueError("Geometry mismatch")
                actual[k]=x["new_geometry"];candidates[str(x["cadence"])]+=len(x["candidate_geometry"])
        if len(actual)!=270 or any(actual.get(k)!=v for k,v in expected.items()):raise ValueError("Missing events")
        if len(m1)!=candidates["60"] or len({x["record_id"] for x in m1})!=len(m1):raise ValueError("M1 candidate reconciliation")
        if any(x["status"]!="abstain_or_review" or x["source_model"] is not None or x["trade_signal"] for x in m1):
            raise ValueError("Invalid M1 promotion")
    baseline=json.loads((ROOT/"reports/fede_ninjatrader_full_bridge_section289_2026-12-10.json").read_text(encoding="utf-8"))
    legacy_digest=digest([{k:v for k,v in x.items() if k not in ("expanded_opening_trigger_context","period_trigger_context")} for x in m1])
    if legacy_digest!=baseline["m1_review_sha256"] or final["head_sha256"]!=baseline["head_sha256"]:
        raise ValueError("Previous projection or observer journal changed")
    prior=json.loads((ROOT/"reports/fede_ninjatrader_full_bridge_section296_2026-12-11.json").read_text(encoding="utf-8"))
    if digest(m1)!=prior["m1_review_sha256"]:raise ValueError("Integrated projection changed")
    previous=json.loads((ROOT/"reports/fede_ninjatrader_full_bridge_section304_2026-12-11.json").read_text(encoding="utf-8"))
    if digest(ordinary_m1)!=previous["ordinary_capture_reviews_sha256"]:raise ValueError("Ordinary capture projection changed")
    trigger_counts={}
    for k in ("first_wick_observed_at","first_strict_close_observed_at"):
        pairs=[(x["expanded_opening_trigger_context"]["snapshots"][k],x["period_trigger_context"]["snapshots"][k]) for x in m1]
        if any((a is None)!=(b is None) or a is not None and (a["cut"]!=b["cut"] or
                (a["status"]!=b["status"] and not (a["status"]=="outside_current_source_window" and
                    b["status"]=="completed_prefix_geometry_only"))) for a,b in pairs):
            raise ValueError("Trigger context divergence")
        eligible=[(a,b) for a,b in pairs if a is not None and a["status"]=="completed_prefix_geometry_only"]
        periods=[b for a,b in pairs if b is not None and b["status"]=="completed_prefix_geometry_only"]
        trigger_counts[k]=dict(opening_snapshots=len(eligible),period_snapshots=len(periods),
            outside_current_source_window=sum(a is not None and a["status"]=="outside_current_source_window" for a,b in pairs),
            earlier_than_current=sum(not b["current_declaration_cut"] for b in periods),
            prior_completed_sequence_records=sum(a["geometry"]["opening_sequence"]["summary"][k.removesuffix("_observed_at")]["all_completed_before_trigger_bar"]>0 for a,b in eligible),
            period_reference_associations=dict(Counter(r["kind"] for b in periods for r in b["inventory"]["references"])),
            period_overlap_associations=sum(r["reach"]["first_range_overlap_at"] is not None for b in periods for r in b["inventory"]["references"]))
    return dict(scope="offline historical fixture through file-spool supervisor and persistent observer",
        day=t.day.isoformat(),session=t.session,manifest_sha256=m["manifest_sha256"],
        tape_sha256=m["rows"][next(j for j,x in enumerate(m["rows"]) if x["day"]=="2026-09-16" and x["session"]=="NY_AM")]["30s_ohlc_sha256"],accepted_bars=420,historical_warmup_bars=240,
        interruption_recovered_bars=6,ordinary_fixture_bars=174,supervisor_states=dict(states),
        cadence_outputs=len(actual),geometry_events=sum(map(len,expected.values())),
        candidate_geometry_counts=dict(candidates),restart_verified=True,
        m1_review_candidates=len(m1),m1_review_abstentions=sum(x["status"]=="abstain_or_review" for x in m1),
        m1_source_conditions_unresolved=dict(Counter(k for x in m1 for k,v in x["source_conditions"].items() if v=="unresolved")),
        m1_geometry_counts=dict(Counter(k for x in m1 for k,v in x["geometry"].items() if v is True)),
        m1_opening_liquidity_counts=dict(Counter(k for x in m1 for k,v in x["opening_liquidity"].items() if v is True)),
        m1_opening_reference_count=sum(len(x["opening_liquidity"]["references"]) for x in m1),
        m1_opening_poi_counts=dict(Counter(k for x in m1 for k,v in x["opening_poi"].items() if v is True)),
        m1_poi_zone_associations_by_minutes=dict(Counter(str(z["timeframe_minutes"]) for x in m1 for z in x["opening_poi"]["zones"])),
        htf_history_sha256=history["payload_sha256"],htf_history_minutes=len(history["payload"]["minutes"]),
        htf_lookback_sensitivity_first_candidate=sensitivity,
        htf_4h_consensus_candidates=sum(x["htf_context"]["four_hour_consensus"] for x in m1),
        htf_all_4h_variants_sufficient=sum(x["htf_context"]["all_4h_variants_sufficient"] for x in m1),
        htf_states_by_variant={k:dict(Counter(x["htf_context"]["variants"][k]["state"] for x in m1)) for k in m1[0]["htf_context"]["variants"]},
        htf_archive_contract_authenticated=False,
        m1_ifvg_chronology_counts=dict(Counter(x["ifvg_chronology"]["completed_bar_state"] for x in m1)),
        m1_ifvg_completed_intervals_seconds=dict(Counter(str(x["ifvg_chronology"]["completed_interval_seconds"]) for x in m1)),
        m1_objective_counts=dict(point_associations=sum(x["objective_path"]["point_count"] for x in m1),
            unobserved_point_associations=sum(x["objective_path"]["unobserved_point_count"] for x in m1),
            uncontacted_forward_zone_associations=sum(x["objective_path"]["uncontacted_forward_zone_count"] for x in m1),
            records_with_unobserved_point=sum(x["objective_path"]["unobserved_point_count"]>0 for x in m1),
            records_with_uncontacted_forward_zone=sum(x["objective_path"]["uncontacted_forward_zone_count"]>0 for x in m1)),
        m1_management_blocker_counts=dict(Counter(k for x in m1 for k in x["management"]["management_blockers"])),
        m1_management_plans_inferred=sum(x["management"]["risk_plan"] is not None for x in m1),
        m1_approach_counts=dict(reference_links=sum(len(x["approach_path"]["reference_links"]) for x in m1),
            unique_anchor_scopes_per_record_sum=sum(len(x["approach_path"]["scopes"]) for x in m1),
            records_with_scope_disagreement=sum(len({v["first_strict_close_now"] for s in x["approach_path"]["scopes"].values() for v in s["variants"].values()})>1 for x in m1),
            records_with_candidate_membership_disagreement=sum(len({v["candidate_included"] for s in x["approach_path"]["scopes"].values() for v in s["variants"].values()})>1 for x in m1)),
        m1_approach_chronological_sensitivity={k:dict(
            summed_scopes=sum(x["approach_path"]["chronological_sensitivity"][k]["scope_count"] for x in m1),
            records_without_scopes=sum(x["approach_path"]["chronological_sensitivity"][k]["scope_count"]==0 for x in m1),
            records_with_count_disagreement=sum(len(x["approach_path"]["chronological_sensitivity"][k]["first_strict_close_counts"])>1 for x in m1),
            records_with_membership_disagreement=sum(len(x["approach_path"]["chronological_sensitivity"][k]["candidate_inclusion_states"])>1 for x in m1))
            for k in m1[0]["approach_path"]["chronological_sensitivity"]},
        m1_joint_sequence_counts={k:dict(
            observed_triggers=sum(x["opening_sequence"]["summary"][k]["trigger_observed"] for x in m1),
            pair_associations=sum(x["opening_sequence"]["summary"][k]["pair_count"] for x in m1),
            **{f+"_records":sum(x["opening_sequence"]["summary"][k][f]>0 for x in m1)
               for f in ("weak_bar_order","all_completed_before_trigger_bar","strict_distinct_bar_order","prior_completed_with_reclaim")})
            for k in ("first_wick","first_strict_close")},
        m1_htf_objective_counts=dict(
            point_associations=sum(x["htf_objectives"]["point_count"] for x in m1),
            threshold_unobserved_associations=sum(x["htf_objectives"]["unobserved_point_count"] for x in m1),
            zone_associations=sum(x["htf_objectives"]["forward_zone_count"] for x in m1),
            uncontacted_zone_associations=sum(x["htf_objectives"]["uncontacted_forward_zone_count"] for x in m1),
            point_associations_by_tf=dict(Counter(str(p["timeframe_minutes"]) for x in m1 for p in x["htf_objectives"]["point_references"])),
            records_with_unobserved_points=sum(x["htf_objectives"]["unobserved_point_count"]>0 for x in m1)),
        m1_htf_trigger_counts={k:dict(
            snapshots=sum(s is not None and s["status"]=="completed_bar_geometry_only" for s in snaps),
            history_unavailable=sum(s is not None and s["status"]=="history_not_declared_available_at_trigger" for s in snaps),
            **{f:sum(s[f] for s in snaps if s is not None and s["status"]=="completed_bar_geometry_only")
               for f in ("point_count","unobserved_point_count","prior_session_point_count","current_session_point_count","uncontacted_zone_count")})
            for k in ("first_wick_observed_at","first_strict_close_observed_at")
            for snaps in [[x["htf_objectives"]["trigger_snapshots"][k] for x in m1]]},
        m1_objective_ladder_counts={k:dict(
            snapshots=len(ls),**{f:sum(s[f] for s in ls) for f in
            ("level_count","reference_count","local_htf_coincident_levels","all_threshold_unobserved_levels")})
            for k in ("first_wick_observed_at","first_strict_close_observed_at")
            for ls in [[x["objective_ladders"][k] for x in m1 if x["objective_ladders"][k] is not None]]},
        expanded_opening_counts=dict(
            records=len([x for x in m1 if "expanded_opening_context" in x]),
            prepended_minutes=sorted({x["expanded_opening_context"]["prepended_minutes"] for x in m1}),
            **{k:dict(
                reduced_prior_completed_records=sum(x["opening_sequence"]["summary"][k]["all_completed_before_trigger_bar"]>0 for x in m1),
                expanded_prior_completed_records=sum(x["expanded_opening_context"]["opening_sequence"]["summary"][k]["all_completed_before_trigger_bar"]>0 for x in m1),
                expanded_pair_associations=sum(x["expanded_opening_context"]["opening_sequence"]["summary"][k]["pair_count"] for x in m1))
                for k in ("first_wick","first_strict_close")}),
        m1_review_sha256=digest(m1),legacy_projection_sha256=legacy_digest,legacy_projection_matches_section289=True,
        integrated_trigger_counts=trigger_counts,m1_source_selected=0,
        ordinary_capture_m1_reviews=len(ordinary_m1),recovery_diagnostic_m1_reviews=len(recovery_m1),
        recovered_bars_excluded_from_capture_review=len(recovered_seqs),ordinary_capture_reviews_sha256=digest(ordinary_m1),
        integrated_projection_matches_section296=True,
        recovery_hashes=[r["recovery_sha256"] for r in recovered],head_sha256=final["head_sha256"],
        capture_processing=dict(ordinary_steps=stats([x["total_seconds"] for x in timings]),
            candidate_steps=stats([x["total_seconds"] for x in timings if x["candidates"]]),
            max_transport_seconds=max(x["transport_seconds"] for x in timings),
            max_review_seconds=max(x["review_seconds"] for x in timings),
            max_publication_and_log_seconds=max(x["publication_and_log_seconds"] for x in timings),
            exported_files=len(exports),exported_bytes=sum(x["m1_review_file_bytes"] for x in exports),
            all_export_digests_verified=True,ordinary_projection_matches_section304=True,
            includes_local_spool_read_and_database_commit=True,includes_compact_file_publication_and_log_flush=True,
            includes_native_feed_io=False,includes_poll_sleep=False,includes_recovery_or_startup=False,
            includes_terminal_rendering=False,simulated_clock=True,full_realtime_throughput_certified=False),
        actual_contract_authenticated=False,receipt_clock_simulated=True,fixture_files_generated_from_archive=True,
        native_exporter_compiled=False,ninjatrader_installed_or_running_verified=False,provider_entitlement_verified=False,
        live_feed_connected=False,demo_connected=False,execution_authorized=False,prospective_trades=0)
if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8");print(json.dumps(r,indent=2))
