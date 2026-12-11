"""Timestamped manual review contract, never an execution or signal gate.

Research-only. Source preferences and conservative engineering abstention are
distinct. No model classification inferred from candle geometry.
"""
from datetime import datetime, timedelta
from collections import Counter
from hashlib import sha256
import json
from fede_2026_source_schedule import review_source_schedule, NY, SOURCE_WINDOWS
from fede_2026_scenario_precedence import review_2026_session_opportunities, OPPORTUNITY_STATES
from fede_2026_asia_pm_adjudication import PRIVATE as PACKETS
from fede_2026_asia_pm_prior_htf import start_for
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_2026_model_review_contract_2026-12-08.json"
MODELS=("M1","M2","M3")
# Implemented review routes, not a universal rule of the source.
SUPPORTED_TRIGGER_SECONDS={"M1":60,"M2":60,"M3":30}
SHARED=("liquidity_selection","poi_reaction","ifvg_invalidation","target_selection","path_clarity","htf_context_reviewed")
SPECIFIC={"M1":("opening_manipulation",),"M2":("expansion","pullback","continuation"),"M3":("retracement",)}
STATES=("confirmed","rejected","unresolved")

def stamp(value):
    if not isinstance(value,datetime) or value.utcoffset() is None:
        raise ValueError("Aware datetime required")
    return value

def assertion(item,cut,allowed):
    if item is None: return None
    if set(item)!={"value","available_at","evidence_ref"}: raise ValueError("Invalid assertion shape")
    if item["value"] not in allowed or type(item["value"]) not in {type(v) for v in allowed}:
        raise ValueError("Invalid assertion value")
    if stamp(item["available_at"])>cut: raise ValueError("Future evidence")
    if not isinstance(item["evidence_ref"],str) or not item["evidence_ref"].strip():
        raise ValueError("Missing evidence reference")
    return item["value"]

def review(*,decision,opportunities,trade_taken,day_suitable,conditions,trigger_seconds,coverage,
           same_clock_selection=None):
    cut=stamp(decision)
    schedule=review_source_schedule(cut)
    if set(opportunities)!=set(MODELS) or set(conditions)-set(MODELS):
        raise ValueError("Unknown or incomplete model keys")
    if type(trigger_seconds) is not int or trigger_seconds<=0:
        raise ValueError("Positive integer trigger duration required")
    states={k:assertion(v,cut,OPPORTUNITY_STATES) or "unresolved" for k,v in opportunities.items()}
    taken=assertion(trade_taken,cut,(True,False))
    suitable=assertion(day_suitable,cut,(True,False))
    data=assertion(coverage,cut,("complete_reconciled","complete_unreconciled","incomplete","unavailable"))
    checks={}
    for k in MODELS:
        fields=SHARED+SPECIFIC[k]
        supplied=conditions.get(k,{})
        if set(supplied)-set(fields): raise ValueError("Unknown condition")
        checks[k]={f:assertion(supplied.get(f),cut,STATES) or "unresolved" for f in fields}
    chosen=assertion(same_clock_selection,cut,MODELS)
    active=[k for k,v in states.items() if v=="available"]
    if chosen is not None and chosen not in active: raise ValueError("Selection not available")
    precedent=review_2026_session_opportunities(m1=states["M1"],m2=states["M2"],m3=states["M3"],
        trade_already_taken=taken,day_conditions_good=suitable)
    model=precedent["selected_scenario_for_manual_review"]
    blockers=[]
    if schedule["phase"]!="operating_window": blockers.append("outside_source_operating_window")
    if taken is True: blockers.append("session_budget_consumed")
    elif taken is None: blockers.append("session_trade_status_unresolved")
    if suitable is False: blockers.append("unsuitable_day")
    elif suitable is None: blockers.append("day_conditions_unresolved")
    if data!="complete_reconciled": blockers.append("trigger_data_not_reconciled")
    if model is None:
        if any(v=="unresolved" for v in states.values()): blockers.append("opportunity_review_unresolved")
        elif not active: blockers.append("no_available_opportunity")
        else: blockers.append(precedent["status"])
    if len(active)>1 and chosen is None: blockers.append("multiple_available_models_need_selection")
    if chosen is not None and chosen!=model: blockers.append("selection_conflicts_with_source_order")
    if precedent["missed_earlier_opportunities"] and model is not None:
        blockers.append("eligibility_after_missed_unresolved")
    if model is not None:
        if trigger_seconds!=SUPPORTED_TRIGGER_SECONDS[model]: blockers.append("trigger_cadence_not_supported")
        if any(v=="rejected" for v in checks[model].values()): blockers.append("review_condition_rejected")
        if any(v=="unresolved" for v in checks[model].values()): blockers.append("review_condition_unresolved")
    blockers=list(dict.fromkeys(blockers))
    return {"ny_calendar_date":schedule["ny_calendar_date"],"source_window":schedule["source_window"],
            "status":"abstain_or_review" if blockers else "manual_case_review_ready",
            "candidate_for_review":model,"blockers":blockers,"opportunities":states,"condition_states":checks,
            "trigger_seconds":trigger_seconds,"coverage_state":data,"source_precedence":precedent["status"],
            "manual_assertions_not_independently_verified":True,"engineering_policy":True,
            "execution_authorized":False,"trade_signal":False,"backtest_trade":False,"live_order":False}

def opening_liquidity_geometry(*,cut,completed_bars,side,context,gap_index):
    """Causal opening-relative comparators, never a selected source swing."""
    if type(completed_bars) is not int or completed_bars<1 or side not in (-1,1):
        raise ValueError("Invalid minute context")
    schedule=review_source_schedule(cut)
    window=schedule["source_window"]
    if schedule["phase"]!="operating_window":raise ValueError("Outside source session")
    local=cut.astimezone(NY)
    opening=datetime.combine(local.date(),SOURCE_WINDOWS[window][0],tzinfo=NY)
    origin=cut-timedelta(minutes=completed_bars)
    last=completed_bars-1
    def valid(i):
        return type(i) is int and 0<=i<=last
    if not valid(gap_index):raise ValueError("Invalid gap index")
    def phase(i):
        return "before_open" if origin+timedelta(minutes=i)<opening else "at_or_after_open"
    def timing(i):
        return (origin+timedelta(minutes=i)).isoformat()
    rows=[];seen=set()
    for r in context["liquidity_refs"]:
        ref,w,confirmed,pen,reclaim=(r[k] for k in ("ref","width","confirmed","penetration","reclaim"))
        if r["side"]!=-side or pen is None:continue
        if (not valid(ref) or not valid(confirmed) or not valid(pen) or
            not ref<confirmed<pen or w not in (1,2) or confirmed!=ref+w or
            reclaim is not None and (not valid(reclaim) or reclaim<pen)):
            raise ValueError("Invalid causal liquidity chronology")
        key=(ref,w)
        if key in seen:raise ValueError("Duplicate liquidity reference")
        seen.add(key)
        rows.append(dict(reference_index=ref,pivot_width=w,
            reference_bar_start=timing(ref),confirmation_available_at=timing(confirmed+1),
            penetration_bar_start=timing(pen),penetration_phase=phase(pen),
            reclaim_bar_start=timing(reclaim) if reclaim is not None else None,
            reclaim_phase=phase(reclaim) if reclaim is not None else None,
            reclaim_relation_to_cut=("unobserved" if reclaim is None else "same_bar" if reclaim==last else "prior_bar"),
            gap_formation_relation=("before_penetration" if gap_index<pen else
                "same_bar_as_penetration" if gap_index==pen else "after_penetration")))
    return dict(opening=opening.isoformat(),reference_comparator="first_intersecting_penetration_confirmed_pivot",
        references=rows,source_selected_reference=None,opening_manipulation_certified=False,
        any_opening_penetration=any(r["penetration_phase"]=="at_or_after_open" for r in rows),
        any_opening_penetration_reclaimed=any(r["penetration_phase"]=="at_or_after_open" and r["reclaim_phase"] is not None for r in rows),
        any_preopening_penetration_reclaimed_after_open=any(r["penetration_phase"]=="before_open" and r["reclaim_phase"]=="at_or_after_open" for r in rows),
        intrabar_order_known=False,universal_opening_cutoff_defined=False)


def bound_minute_prefix(payload,rows,completed_bars):
    """Reconstruct only the exact normalized prefix committed by the observer."""
    from fede_2026_bound_context_review import digest
    from fede_b2026_bracket_replay import Bar
    from fede_2026_frozen_synthetic_cohort import minute_bars
    if len(rows)!=2*completed_bars or digest(rows)!=payload["prefix_sha256"]:
        raise ValueError("M1 prefix identity mismatch")
    cut=stamp(datetime.fromisoformat(payload["cut"]))
    origin=cut-timedelta(minutes=completed_bars)
    bars=[]
    for i,r in enumerate(rows):
        t=stamp(datetime.fromisoformat(r["start"]))
        received=stamp(datetime.fromisoformat(r["received_at"]))
        if t!=origin+timedelta(seconds=30*i) or received>stamp(datetime.fromisoformat(payload["received_at"])) or received<t+timedelta(seconds=30):
            raise ValueError("Invalid M1 prefix chronology")
        o,h,l,c=(r[k] for k in ("open_ticks","high_ticks","low_ticks","close_ticks"))
        if any(type(x) is not int or x<=0 for x in (o,h,l,c)) or not l<=min(o,c)<=max(o,c)<=h:
            raise ValueError("Invalid M1 prefix prices")
        bars.append(Bar(t,o/4,h/4,l/4,c/4))
    return minute_bars(bars)


def opening_poi_geometry(*,bars,cut,side,opening_refs):
    """Completed 5/15/30m zones, contact and departure; no source selection.

    Compare first contact and renewed opening contact separately. Close away
    from a zone is an engineering comparator, not Fede's certified reaction.
    """
    from fede_historical_context import zones
    if not bars or side not in (-1,1):raise ValueError("Invalid POI prefix")
    origin=bars[0].start
    if any(b.start!=origin+timedelta(minutes=i) for i,b in enumerate(bars)) or origin+timedelta(minutes=len(bars))!=cut:
        raise ValueError("POI prefix does not end at cutoff")
    opening=stamp(datetime.fromisoformat(opening_refs["opening"]))
    refs=opening_refs["references"]
    penetrations=[stamp(datetime.fromisoformat(r["penetration_bar_start"])) for r in refs
        if r["penetration_phase"]=="at_or_after_open"]
    out=[]
    def when(i):
        return bars[i].start.isoformat() if i is not None else None
    for z in zones(bars,60,(5,15,30)):
        if z["side"]!=side:continue
        f=z["formed"];first=z["overlap"];invalid=z["strict_beyond"]
        touch=next((i for i in range(f+1,len(bars)) if bars[i].start>=opening
            and bars[i].low<=z["upper"] and bars[i].high>=z["lower"]),None)
        away=lambda i: bars[i].close>z["upper"] if side==1 else bars[i].close<z["lower"]
        same=touch is not None and away(touch) and (invalid is None or touch<invalid)
        depart=next((i for i in range(touch+1,len(bars)) if away(i) and (invalid is None or i<invalid)),None) if touch is not None else None
        active=touch is not None and (invalid is None or touch<invalid)
        relations={k:0 for k in ("penetration_before_contact","same_bar","penetration_after_contact")}
        if active:
            for t in penetrations:
                k="penetration_before_contact" if t<bars[touch].start else "same_bar" if t==bars[touch].start else "penetration_after_contact"
                relations[k]+=1
        out.append(dict(timeframe_minutes=z["tf"],formation_available_at=(bars[f].start+timedelta(minutes=1)).isoformat(),
            first_contact_bar=when(first),opening_contact_bar=when(touch),
            preopening_contact=first is not None and bars[first].start<opening,
            valid_at_opening_contact=active,strict_close_beyond_bar=when(invalid),
            same_bar_close_away=same,later_close_away_bar=when(depart),
            invalidated_by_cut=invalid is not None,liquidity_contact_relations=relations,
            source_selected=False))
    return dict(zones=out,coverage_minutes=len(bars),timeframes=[5,15,30],
        source_poi_selected=None,source_reaction_certified=False,intrabar_order_known=False,
        any_valid_opening_contact=any(z["valid_at_opening_contact"] for z in out),
        any_valid_30m_opening_contact=any(z["timeframe_minutes"]==30 and z["valid_at_opening_contact"] for z in out),
        any_later_departure=any(z["later_close_away_bar"] is not None for z in out),
        any_same_bar_close_away=any(z["same_bar_close_away"] for z in out))


def htf_history_plan(origin,days=5):
    """Engineering coverage target: full weekday sessions plus current prehistory."""
    from datetime import time,timezone
    from fede_2026_expanded_htf_context import sessions_before,session_start
    from fede_live_market_calendar import FIRST,LAST,HOLIDAYS,ROLLS,VERSION
    if type(days) is not int or days not in (5,10,20):raise ValueError("Unsupported HTF lookback")
    local=origin.astimezone(NY)
    day=local.date()+timedelta(days=1) if local.hour>=18 else local.date()
    if day.weekday()>=5:raise ValueError("Unsupported HTF nominal trading day")
    prior=sessions_before(day,days)
    if prior[0]<FIRST or day>LAST:raise ValueError("HTF calendar outside snapshot")
    excluded=[d for d in prior if any(a<=d.isoformat()<=b for a,b,_ in HOLIDAYS)]
    included=[d for d in prior if d not in excluded]
    ranges=[(session_start(d),datetime.combine(d,time(17),NY).astimezone(timezone.utc)) for d in included]
    start=session_start(day)
    if not start<=origin<=datetime.combine(day,time(17),NY):
        raise ValueError("Outside regular HTF session")
    return dict(ranges=ranges+[(start,origin)],nominal_prior_weekdays=days,
        included_prior_dates=[d.isoformat() for d in included],
        excluded_calendar_dates=[d.isoformat() for d in excluded],
        roll_boundaries=[dict(roll_date=r,previous=c,next=n) for c,r,e,n in ROLLS
            if prior[0].isoformat()<=r<=day.isoformat()],
        calendar_version=VERSION,exact_holiday_hours_verified=False)


def htf_history_ranges(origin,days=5):
    return htf_history_plan(origin,days)["ranges"]


def htf_context_geometry(*,payload,minute_prefix,prefix_rows,history=None):
    """Use existing HTF research variants on complete, causally bound bars.

    A supplied archive is not an authenticated provider or a source trend label.
    The existing observer journal is unchanged.
    """
    from fede_2026_bound_context_review import digest
    from fede_2026_htf_session_continuity import inspect
    from fede_2026_expanded_htf_context import TFS
    cut=stamp(datetime.fromisoformat(payload["cut"]))
    origin=minute_prefix[0].start
    current=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute_prefix]
    parts=[current]; history_hash=None
    scope="observer_prefix_only"; plan=None
    if history is not None:
        if set(history)!={"payload","payload_sha256"} or digest(history["payload"])!=history["payload_sha256"]:
            raise ValueError("HTF history integrity mismatch")
        h=history["payload"]
        required={"config_sha256","input_kind","feed_id","contract","provenance","available_at","prefix_start","minutes"}
        if set(h) not in (required,required|{"nominal_prior_weekdays"}):
            raise ValueError("Invalid HTF history fields")
        if (h["config_sha256"]!=payload["config_sha256"] or h["input_kind"]!=payload["input_kind"]
            or h["feed_id"]!=prefix_rows[0]["feed_id"] or h["contract"]!=prefix_rows[0]["contract"]
            or stamp(datetime.fromisoformat(h["prefix_start"]))!=origin):
            raise ValueError("HTF history binding mismatch")
        permitted={"offline_replay":"continuous_archive_unverified_contract",
            "synthetic_test":"synthetic_test","external_unverified":"declared_same_contract_unverified"}
        if h["provenance"]!=permitted[payload["input_kind"]]:
            raise ValueError("HTF history provenance mismatch")
        available=stamp(datetime.fromisoformat(h["available_at"]))
        if not origin<=available<=cut:raise ValueError("HTF history unavailable at decision")
        plan=htf_history_plan(origin,h.get("nominal_prior_weekdays",5))
        ranges=plan["ranges"]
        rows=h["minutes"];parts=[];n=0
        for start,end in ranges:
            part=[]
            for i in range(int((end-start)/timedelta(minutes=1))):
                if n>=len(rows):raise ValueError("Missing HTF history minute")
                r=rows[n];n+=1
                if len(r)!=5 or stamp(datetime.fromisoformat(r[0]))!=start+timedelta(minutes=i):
                    raise ValueError("HTF history gap or duplicate")
                o,hi,lo,c=r[1:]
                if any(type(v) is not int or v<=0 for v in (o,hi,lo,c)) or not lo<=min(o,c)<=max(o,c)<=hi:
                    raise ValueError("Invalid HTF history OHLC ticks")
                part.append(dict(timestamp=start+timedelta(minutes=i),open=o/4,high=hi/4,low=lo/4,close=c/4))
            parts.append(part)
        if n!=len(rows):raise ValueError("Unexpected HTF history suffix")
        parts[-1].extend(current)
        scope=h["provenance"];history_hash=history["payload_sha256"]
    variants={}
    for tf in TFS:
        for w in (1,2):
            for anchor in ("session18","civil00"):
                for cross in (False,True):
                    # An isolated observer prefix is not aligned to the session18 anchor.
                    if history is None and anchor=="session18":continue
                    key=f"{tf}m_w{w}_{anchor}_{'across' if cross else 'within'}"
                    variants[key]=inspect(parts,tf,w,anchor,cut,cross)
    coverage={k:v for k,v in plan.items() if k!="ranges"} if plan else None
    four=[v["state"] for k,v in variants.items() if k.startswith("240m_")]
    return dict(scope=scope,history_sha256=history_hash,prior_complete_sessions=len(parts)-1,
        history_coverage=coverage,roll_boundary_present=bool(plan and plan["roll_boundaries"]),
        archive_roll_adjustments_unknown=scope=="continuous_archive_unverified_contract",
        four_hour_sufficient_variants=sum(s!="insufficient" for s in four),
        four_hour_consensus=history is not None and len(set(four))==1 and four[0]!="insufficient",
        observed_minutes=sum(map(len,parts)),variants=variants,
        all_4h_variants_sufficient=history is not None and all(v["state"]!="insufficient" for k,v in variants.items() if k.startswith("240m_")),
        source_trend=None,source_alignment=None,source_anchor=None,source_pivot_width=None,
        source_session_neighbor_policy=None,provider_authenticated=False,source_context_certified=False)


def m1_ifvg_chronology(*,bars,cut,candidate):
    """Compare completed-bar observations without certifying the 2026 trigger."""
    from fede_historical_geometry import events
    from fede_2026_ifvg import IFVG_RULE_STATUS_FOR_DEFINITIVE_2026
    identity=candidate["identity"]
    idx=identity["gap_index"];side=identity["side"]
    if not bars or bars[-1].start+timedelta(minutes=1)!=cut:
        raise ValueError("IFVG prefix cutoff mismatch")
    ev=[e for e in events(bars,60) if e["reference_index"]==idx]
    gap=next((e for e in ev if e["kind"]=="fvg_formed"),None)
    if gap is None or gap!=candidate["gap"] or gap["side"]!=-side or gap["available_at"]!=identity["gap_formed_at"]:
        raise ValueError("IFVG gap identity mismatch")
    relevant=[e for e in ev if e["kind"] in ("ifvg_first_wick","ifvg_first_strict_close")]
    if any(e["side"]!=side for e in relevant):
        raise ValueError("IFVG direction mismatch")
    current=sorted(e["kind"] for e in relevant if e["index"]==len(bars)-1)
    if not current or current!=candidate["comparators"]:
        raise ValueError("IFVG comparator mismatch")
    bykind={e["kind"]:stamp(datetime.fromisoformat(e["available_at"])) for e in relevant}
    wick=bykind.get("ifvg_first_wick");close=bykind.get("ifvg_first_strict_close")
    formed=stamp(datetime.fromisoformat(gap["available_at"]))
    if wick is None or not formed<wick<=cut or close is not None and not wick<=close<=cut:
        raise ValueError("Invalid IFVG chronology")
    state="wick_observed_close_unresolved" if close is None else "same_completed_bar" if wick==close else "strict_close_after_wick"
    return dict(formation_available_at=formed.isoformat(),first_wick_observed_at=wick.isoformat(),
        first_strict_close_observed_at=close.isoformat() if close else None,
        completed_bar_state=state,elapsed_wick_to_cut_seconds=int((cut-wick).total_seconds()),
        completed_interval_seconds=int((close-wick).total_seconds()) if close else None,
        source_rule_status=IFVG_RULE_STATUS_FOR_DEFINITIVE_2026,source_trigger_selected=None,
        source_acceptance_time=None,source_invalidation_certified=False,intrabar_order_known=False)


def observer_m1_review(output,*,prefix_rows=None,htf_history=None):
    """Read-only M1 decision projection of a verified observer output.

    Geometry is evidence for review, not a source assertion. Does not modify
    the persisted observer schema or infer eligibility from a replay.
    """
    from fede_2026_bound_context_review import digest
    if set(output)!={"payload","payload_sha256"} or digest(output["payload"])!=output["payload_sha256"]:
        raise ValueError("Observer payload integrity mismatch")
    p=output["payload"]
    for flag in ("execution_authorized","trade_signal","backtest_trade","live_order",
                 "source_fidelity_certified","feed_authenticated","live_feed_connected"):
        if p.get(flag) is not False:raise ValueError("Unexpected observer authorization")
    cut=stamp(datetime.fromisoformat(p["cut"]))
    received=stamp(datetime.fromisoformat(p["received_at"]))
    if received<cut:raise ValueError("Premature observer receipt")
    records=[];seen=set()
    for obs in p["observations"]:
        if obs["cadence"]!=60:continue
        minute_prefix=bound_minute_prefix(p,prefix_rows,obs["completed_bars"]) if obs["candidate_geometry"] and prefix_rows is not None else None
        htf=htf_context_geometry(payload=p,minute_prefix=minute_prefix,prefix_rows=prefix_rows,history=htf_history) if minute_prefix is not None else None
        for c in obs["candidate_geometry"]:
            i=c["identity"]
            if (i["cadence"]!=60 or i["cut"]!=p["cut"] or
                i["config_sha256"]!=p["config_sha256"] or digest(i)!=c["record_id"] or
                c["record_id"] in seen or c["selected_model"] is not None or
                c["source_opportunity"] is not None or "M1" not in c["model_review_scope"]):
                raise ValueError("Unexpected M1 candidate identity or promotion")
            seen.add(c["record_id"])
            ctx=c["context"]
            gate=review(decision=cut,opportunities=dict.fromkeys(MODELS),
                trade_taken=None,day_suitable=None,conditions={},trigger_seconds=60,coverage=None)
            opening=opening_liquidity_geometry(cut=cut,completed_bars=obs["completed_bars"],
                side=i["side"],context=ctx,gap_index=i["gap_index"])
            records.append(dict(record_id=c["record_id"],observer_payload_sha256=output["payload_sha256"],
                decision_cut=p["cut"],received_at=p["received_at"],input_kind=p["input_kind"],
                receipt_delay_seconds=p["receipt_delay_seconds"],review_scope="M1_candidate_only",
                geometry=dict(prior_reclaim=ctx["prior_reclaim"],same_bar_reclaim=ctx["same_bar_reclaim"],
                    prior_poi_contact=ctx["prior_poi_contact"],same_bar_poi_contact=ctx["same_bar_poi_contact"],
                    target_candidate=bool(ctx["target_refs"]),comparators=list(c["comparators"])),
                opening_liquidity=opening,
                opening_poi=opening_poi_geometry(bars=minute_prefix,cut=cut,side=i["side"],opening_refs=opening) if minute_prefix is not None else None,
                htf_context=htf,ifvg_chronology=m1_ifvg_chronology(bars=minute_prefix,cut=cut,candidate=c) if minute_prefix is not None else None,
                source_conditions=gate["condition_states"]["M1"],blockers=gate["blockers"],
                status=gate["status"],source_model=None,source_opportunity=None,
                execution_authorized=False,trade_signal=False))
    return records


def build():
    from datetime import date
    days=json.loads(PACKETS.read_text(encoding="utf-8"))
    counts=Counter(); seen=set()
    for day in days:
        origin=start_for(date.fromisoformat(day["research_date"]))
        for r in day["records"]:
            key=(day["research_date"],r["tf"],r["created"],r["decision"],r["direction"])
            if key in seen or r["selected_model"] is not None or r["execution_authorized"]:
                raise ValueError("Unexpected packet state")
            if any(v is not None for v in r["manual"].values()): raise ValueError("Expected unadjudicated packets")
            seen.add(key)
            result=review(decision=origin+timedelta(minutes=r["decision"]),
                opportunities=dict.fromkeys(MODELS),trade_taken=None,day_suitable=None,
                conditions={},trigger_seconds=r["tf"]*60,coverage=None)
            if result["source_window"]!="asia_pm_2000_2130": raise ValueError("Unexpected source clock")
            counts["inversions"]+=1
            counts[result["status"]]+=1
            for b in result["blockers"]: counts["blocker_"+b]+=1
    return {"packet_sha256":sha256(PACKETS.read_bytes()).hexdigest(),"dates":len(days),"counts":dict(counts),
      "source_id":"IzV6U0RjU7k","manual_review_only":True,"no_new_manual_labels":True,
      "coverage_not_inferred_from_geometry":True,"manual_ready_not_execution":True,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    r=build()
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
