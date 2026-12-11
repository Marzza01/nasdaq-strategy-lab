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


def validate_htf_history(history,*,config_sha256,input_kind,feed_id,contract,origin,cut):
    """Validate history independently of an observer receipt; declarations only."""
    from fede_2026_bound_context_review import digest
    if not isinstance(history,dict) or set(history)!={"payload","payload_sha256"} or digest(history["payload"])!=history["payload_sha256"]:
        raise ValueError("HTF history integrity mismatch")
    h=history["payload"]
    required={"config_sha256","input_kind","feed_id","contract","provenance","available_at","prefix_start","minutes"}
    if not isinstance(h,dict) or set(h) not in (required,required|{"nominal_prior_weekdays"}):
        raise ValueError("Invalid HTF history fields")
    if (h["config_sha256"]!=config_sha256 or h["input_kind"]!=input_kind
        or h["feed_id"]!=feed_id or h["contract"]!=contract
        or stamp(datetime.fromisoformat(h["prefix_start"]))!=origin):
        raise ValueError("HTF history binding mismatch")
    permitted={"offline_replay":"continuous_archive_unverified_contract",
        "synthetic_test":"synthetic_test","external_unverified":"declared_same_contract_unverified"}
    if h["provenance"]!=permitted[input_kind]:
        raise ValueError("HTF history provenance mismatch")
    available=stamp(datetime.fromisoformat(h["available_at"]))
    if not origin<=available<=cut:raise ValueError("HTF history unavailable at decision")
    plan=htf_history_plan(origin,h.get("nominal_prior_weekdays",5))
    rows=h["minutes"];parts=[];n=0
    if not isinstance(rows,(list,tuple)):raise ValueError("Invalid HTF history minutes")
    for start,end in plan["ranges"]:
        part=[]
        for i in range(int((end-start)/timedelta(minutes=1))):
            if n>=len(rows):raise ValueError("Missing HTF history minute")
            r=rows[n];n+=1
            if not isinstance(r,(list,tuple)) or len(r)!=5 or stamp(datetime.fromisoformat(r[0]))!=start+timedelta(minutes=i):
                raise ValueError("HTF history gap or duplicate")
            o,hi,lo,c=r[1:]
            if any(type(v) is not int or v<=0 for v in (o,hi,lo,c)) or not lo<=min(o,c)<=max(o,c)<=hi:
                raise ValueError("Invalid HTF history OHLC ticks")
            part.append(dict(timestamp=start+timedelta(minutes=i),open=o/4,high=hi/4,low=lo/4,close=c/4))
        parts.append(part)
    if n!=len(rows):raise ValueError("Unexpected HTF history suffix")
    return parts,plan


def htf_context_geometry(*,payload,minute_prefix,prefix_rows,history=None,include_objectives=False,include_session_prefix=False,include_period_parts=False):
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
        parts,plan=validate_htf_history(history,config_sha256=payload["config_sha256"],input_kind=payload["input_kind"],
            feed_id=prefix_rows[0]["feed_id"],contract=prefix_rows[0]["contract"],origin=origin,cut=cut)
        parts[-1].extend(current)
        scope=history["payload"]["provenance"];history_hash=history["payload_sha256"]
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
    objective_inventory=None
    if include_objectives and history is not None:
        from fede_2026_m1_htf_objectives import inventory
        objective_inventory=inventory(parts,cut,("session18","civil00"),include_all=True)
    result=dict(scope=scope,history_sha256=history_hash,prior_complete_sessions=len(parts)-1,
        objective_inventory=objective_inventory,
        history_coverage=coverage,roll_boundary_present=bool(plan and plan["roll_boundaries"]),
        archive_roll_adjustments_unknown=scope=="continuous_archive_unverified_contract",
        four_hour_sufficient_variants=sum(s!="insufficient" for s in four),
        four_hour_consensus=history is not None and len(set(four))==1 and four[0]!="insufficient",
        observed_minutes=sum(map(len,parts)),variants=variants,
        all_4h_variants_sufficient=history is not None and all(v["state"]!="insufficient" for k,v in variants.items() if k.startswith("240m_")),
        source_trend=None,source_alignment=None,source_anchor=None,source_pivot_width=None,
        source_session_neighbor_policy=None,provider_authenticated=False,source_context_certified=False)
    if include_session_prefix:result["session_prefix"]=parts[-1] if history is not None else None
    if include_period_parts:result["period_parts"]=parts if history is not None else None
    return result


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


def m1_approach_geometry(*,bars,cut,candidate,opening):
    """Reference-bound scope hypotheses, not a source-selected visual path."""
    from fede_historical_geometry import events
    from fede_historical_context import liquidity
    if not bars or bars[-1].start+timedelta(minutes=1)!=cut:
        raise ValueError("Approach cutoff mismatch")
    ident=candidate["identity"];idx=ident["gap_index"];side=ident["side"]
    ev=events(bars,60);last=len(bars)-1
    expected=opening_liquidity_geometry(cut=cut,completed_bars=len(bars),side=side,
        context={"liquidity_refs":liquidity(bars,ev)},gap_index=idx)
    if opening!=expected:raise ValueError("Approach reference identity mismatch")
    gaps={e["reference_index"]:dict(index=e["reference_index"],wick=None,close=None)
          for e in ev if e["kind"]=="fvg_formed" and e["side"]==-side}
    for e in ev:
        k={"ifvg_first_wick":"wick","ifvg_first_strict_close":"close"}.get(e["kind"])
        if k and e["reference_index"] in gaps:
            gaps[e["reference_index"]][k]=e["index"]
    if idx not in gaps or last not in (gaps[idx]["wick"],gaps[idx]["close"]):
        raise ValueError("Approach gap not observed at cutoff")
    origin=bars[0].start;step=timedelta(minutes=1)
    def index(t):
        delta=stamp(datetime.fromisoformat(t))-origin
        if delta%step or not timedelta(0)<=delta<=len(bars)*step:
            raise ValueError("Approach anchor outside prefix")
        return delta//step
    scopes={}
    wick=gaps[idx]["wick"];close=gaps[idx]["close"]
    if wick is None or not idx<wick<=last or close is not None and not wick<=close<=last:
        raise ValueError("Invalid approach trigger chronology")
    def relation(a,b):
        return "unobserved" if b is None else "before" if a<b else "same_bar_start" if a==b else "after"
    def availability(a,b):
        return "unobserved" if b is None else "known_by_bar_start" if a<=b else "known_at_bar_close" if a==b+1 else "known_later"
    def scope(a):
        key=str(a)
        if key in scopes:return key
        variants={}
        for field,offset in (("triplet_start",-2),("formation_bar",0),("available_at",1)):
            included=[g for g in gaps.values() if g["index"]+offset>=a]
            variants[field]=dict(formed_count=len(included),
                first_wick_now=sum(g["wick"]==last for g in included),
                first_strict_close_now=sum(g["close"]==last for g in included),
                either_now=sum(last in (g["wick"],g["close"]) for g in included),
                without_strict_close=sum(g["close"] is None for g in included),
                candidate_included=any(g["index"]==idx for g in included))
        scopes[key]=dict(anchor_at=(origin+a*step).isoformat(),variants=variants,
            candidate_triplet_relation=relation(a,idx-2),
            candidate_formation_relation=relation(a,idx),
            first_wick_bar_relation=relation(a,wick),
            first_strict_close_bar_relation=relation(a,close),
            before_first_wick_bar=a<wick,
            empty_completed_bar_interval=a==len(bars))
        return key
    refs=[]
    for r in opening["references"]:
        anchors={"reference_start":index(r["reference_bar_start"]),
            "confirmation_available":index(r["confirmation_available_at"]),
            "penetration_start":index(r["penetration_bar_start"]),
            "penetration_available":index(r["penetration_bar_start"])+1}
        if r["reclaim_bar_start"] is not None:
            anchors["reclaim_start"]=index(r["reclaim_bar_start"])
            anchors["reclaim_available"]=anchors["reclaim_start"]+1
        known={"reference_start":anchors["confirmation_available"],
            "confirmation_available":anchors["confirmation_available"],
            "penetration_start":anchors["penetration_available"],
            "penetration_available":anchors["penetration_available"]}
        if "reclaim_start" in anchors:
            known.update(reclaim_start=anchors["reclaim_available"],reclaim_available=anchors["reclaim_available"])
        refs.append(dict(reference_index=r["reference_index"],pivot_width=r["pivot_width"],
            penetration_phase=r["penetration_phase"],anchors={k:scope(v) for k,v in anchors.items()},
            anchor_knowledge={k:dict(available_at=(origin+t*step).isoformat(),
                versus_first_wick=availability(t,wick),versus_first_strict_close=availability(t,close))
                for k,t in known.items()}))
    prefix_key=scope(0);opening_key=scope(index(opening["opening"]))
    # Separate retrospective scope membership from origins identifiable before
    # first wick. No chosen anchor and no universal rule about wick vs close.
    def known_scopes(trigger,required_event=None,opening_only=False):
        rel="versus_first_"+trigger
        when="first_"+trigger+"_bar_relation"
        keys=set()
        for r in refs:
            if opening_only and r["penetration_phase"]!="at_or_after_open":continue
            if required_event and r["anchor_knowledge"].get(required_event,{}).get(rel)!="known_by_bar_start":continue
            for k,v in r["anchor_knowledge"].items():
                a=r["anchors"][k]
                if v[rel]=="known_by_bar_start" and scopes[a][when]=="before":keys.add(a)
        return sorted(keys,key=int)
    distinct=known_scopes("wick")
    def sensitivity(keys):
        vals=[v for k in keys for v in scopes[k]["variants"].values()]
        return dict(scope_count=len(keys),variant_count=len(vals),
            candidate_inclusion_states=sorted({v["candidate_included"] for v in vals}),
            first_strict_close_counts=sorted({v["first_strict_close_now"] for v in vals}),
            candidate_included_variant_count=sum(v["candidate_included"] for v in vals))
    return dict(candidate_gap_index=idx,reference_links=refs,scopes=scopes,
        prefix_scope=prefix_key,opening_scope=opening_key,
        chronological_sensitivity=dict(all_scopes=sensitivity(list(scopes)),
            before_wick=sensitivity([k for k,s in scopes.items() if s["before_first_wick_bar"]]),
            reference_known_before_wick=sensitivity(distinct),
            opening_penetration_known_before_wick=sensitivity(known_scopes("wick","penetration_available",True)),
            opening_reclaim_known_before_wick=sensitivity(known_scopes("wick","reclaim_available",True)),
            opening_penetration_known_before_strict_close=sensitivity(known_scopes("strict_close","penetration_available",True)),
            opening_reclaim_known_before_strict_close=sensitivity(known_scopes("strict_close","reclaim_available",True))),
        chronological_filter_is_comparator_not_source_rule=True,
        anchor_start_not_known_until_confirmation_or_event_completion=True,
        source_anchor=None,source_gap=None,source_path_clear=None,
        source_path_not_target_path=True,intrabar_order_known=False)


def m1_joint_opening_sequence(*,bars,cut,candidate,opening,poi,chronology):
    """Compare linked penetration/contact/departure/IFVG on completed bars.

    Weak bar order does not establish intrabar ordering or source eligibility.
    Reclaim is a separate optional diagnostic, not a required source rule.
    """
    from collections import Counter
    from fede_historical_geometry import events
    from fede_historical_context import liquidity
    i=candidate["identity"];side=i["side"];step=timedelta(minutes=1)
    expected=opening_liquidity_geometry(cut=cut,completed_bars=len(bars),side=side,
        context={"liquidity_refs":liquidity(bars,events(bars,60))},gap_index=i["gap_index"])
    if opening!=expected:raise ValueError("Sequence liquidity identity mismatch")
    if poi!=opening_poi_geometry(bars=bars,cut=cut,side=side,opening_refs=opening):
        raise ValueError("Sequence POI identity mismatch")
    if chronology!=m1_ifvg_chronology(bars=bars,cut=cut,candidate=candidate):
        raise ValueError("Sequence IFVG identity mismatch")
    def clock(s):return stamp(datetime.fromisoformat(s)) if s is not None else None
    def trigger(s):
        t=clock(s);return t-step if t is not None else None
    triggers={"first_wick":trigger(chronology["first_wick_observed_at"]),
        "first_strict_close":trigger(chronology["first_strict_close_observed_at"])}
    def relation(a,b):
        return "unobserved" if a is None or b is None else "before" if a<b else "same_bar" if a==b else "after"
    pairs=[]
    for r in opening["references"]:
        if r["penetration_phase"]!="at_or_after_open":continue
        pen=clock(r["penetration_bar_start"]);reclaim=clock(r["reclaim_bar_start"])
        for z in poi["zones"]:
            touch=clock(z["opening_contact_bar"])
            if touch is None:continue
            depart=touch if z["same_bar_close_away"] else clock(z["later_close_away_bar"])
            invalid=clock(z["strict_close_beyond_bar"])
            variants={}
            for key,t in triggers.items():
                formed=None if t is None else clock(z["formation_available_at"])<=t
                alive=None if t is None else bool(formed and (invalid is None or invalid>t))
                weak=bool(t is not None and depart is not None and alive and
                    z["valid_at_opening_contact"] and pen<=touch<=depart<=t)
                before=bool(weak and depart<t)
                strict=bool(before and pen<touch<depart)
                variants[key]=dict(trigger_observed=t is not None,
                    penetration_vs_trigger=relation(pen,t),contact_vs_trigger=relation(touch,t),
                    departure_vs_trigger=relation(depart,t),reclaim_vs_trigger=relation(reclaim,t),
                    invalidation_vs_trigger=relation(invalid,t),poi_formed_by_trigger_bar_start=formed,
                    poi_not_invalidated_through_trigger=alive,
                    weak_bar_order=weak,all_completed_before_trigger_bar=before,
                    strict_distinct_bar_order=strict,
                    prior_completed_with_reclaim=bool(before and reclaim is not None and reclaim<t))
            pairs.append(dict(reference_index=r["reference_index"],pivot_width=r["pivot_width"],
                poi_timeframe_minutes=z["timeframe_minutes"],poi_formation_available_at=z["formation_available_at"],
                penetration_bar=pen.isoformat(),contact_bar=touch.isoformat(),
                first_departure_bar=depart.isoformat() if depart is not None else None,
                penetration_vs_contact=relation(pen,touch),contact_vs_departure=relation(touch,depart),
                valid_at_contact=z["valid_at_opening_contact"],triggers=variants))
    summary={}
    for key,t in triggers.items():
        flags=("weak_bar_order","all_completed_before_trigger_bar","strict_distinct_bar_order","prior_completed_with_reclaim")
        summary[key]=dict(trigger_observed=t is not None,pair_count=len(pairs),
            **{f:sum(p["triggers"][key][f] for p in pairs) for f in flags})
    return dict(pairs=pairs,summary=summary,source_sequence_selected=None,
        source_reaction_certified=False,source_sequence_certified=False,intrabar_order_known=False,
        comparator_not_source_rule=True)


def m1_objective_path_geometry(*,bars,cut,side):
    """Inventory local objectives and intervening zones, never select a DOL.

    Distinguish directional threshold, range overlap and the historical
    intersecting-penetration comparator. Target path is not pre-sweep approach.
    """
    from fede_historical_geometry import events
    from fede_historical_context import liquidity,zones
    if not bars or type(side) is not int or side not in (-1,1) or bars[-1].start+timedelta(minutes=1)!=cut:
        raise ValueError("Invalid objective cutoff")
    refs=liquidity(bars,events(bars,60))
    current=bars[-1].close
    def observed(i):
        return (bars[i].start+timedelta(minutes=1)).isoformat() if i is not None else None
    def first(start,predicate):
        return next((i for i in range(start,len(bars)) if predicate(bars[i])),None)
    def extreme(b):
        return b.high if side==1 else b.low
    points={}
    for r in refs:
        price=r["price"]
        if r["side"]!=side or side*(price-current)<=0:continue
        k=r["ref"]
        if k not in points:
            points[k]=dict(reference_index=k,price=price,widths=[],confirmed=r["confirmed"])
        point=points[k];point["widths"].append(r["width"])
        point["confirmed"]=min(point["confirmed"],r["confirmed"])
    zone_rows=[]
    for z in zones(bars,60,(1,5,15,30)):
        lo,hi=z["lower"],z["upper"];f=z["formed"]
        # A zone can be reached from either direction; its original gap
        # direction determines the opposite boundary for fill.
        far=lo if z["side"]==1 else hi
        fill=first(f+1,lambda b:b.low<=far if z["side"]==1 else b.high>=far)
        zone_rows.append(dict(timeframe_minutes=z["tf"],formation_available_at=observed(f),
            lower=lo,upper=hi,side=z["side"],first_overlap_at=observed(z["overlap"]),
            far_boundary_threshold_at=observed(fill),first_strict_beyond_at=observed(z["strict_beyond"]),
            uncontacted=z["overlap"] is None and fill is None,
            source_selected=False))
    targets=[]
    for p in points.values():
        price=p["price"];start=p["confirmed"]+1
        threshold=first(start,lambda b:side*(extreme(b)-price)>=0)
        overlap=first(start,lambda b:b.low<=price<=b.high)
        penetration=first(start,lambda b:side*(extreme(b)-price)>0)
        left,right=sorted((current,price))
        path=[z for z in zone_rows if max(left,z["lower"])<min(right,z["upper"])]
        counts={str(tf):dict(all_intersecting=sum(z["timeframe_minutes"]==tf for z in path),
            uncontacted=sum(z["timeframe_minutes"]==tf and z["uncontacted"] for z in path),
            without_strict_beyond=sum(z["timeframe_minutes"]==tf and z["first_strict_beyond_at"] is None for z in path))
            for tf in (1,5,15,30)}
        targets.append(dict(reference_index=p["reference_index"],pivot_widths=sorted(p["widths"]),
            reference_bar_start=bars[p["reference_index"]].start.isoformat(),
            available_at=observed(p["confirmed"]),distance_ticks=round(side*(price-current)*4),
            first_directional_threshold_at=observed(threshold),first_range_overlap_at=observed(overlap),
            first_strict_penetration_at=observed(penetration),
            threshold_unobserved=threshold is None,
            path_zone_counts=counts,source_selected=False))
    # Uncontacted forward zones are separate from point objectives; a zone
    # intersecting current close is not strictly ahead.
    forward=[z for z in zone_rows if side*((z["lower"] if side==1 else z["upper"])-current)>0]
    return dict(point_references=targets,forward_zone_references=forward,
        unobserved_point_count=sum(r["threshold_unobserved"] for r in targets),
        uncontacted_forward_zone_count=sum(z["uncontacted"] for z in forward),
        point_count=len(targets),coverage_minutes=len(bars),path_timeframes=[1,5,15,30],
        path_origin="decision_completed_close_not_fill",source_contextual_dol=None,
        source_intermediate=None,source_final_target=None,source_path_clear=None,
        pre_sweep_approach_adjudicated=False,source_target_rule_confirmed=False)


def m1_management_readiness(*,gate):
    """Document missing prerequisites; never manufacture a risk plan or position."""
    from fede_2026_risk_position_review import FIELDS
    return dict(source_risk_percent_range=["0.5","0.7"],
        source_risk_reference="IzV6U0RjU7k 20:05",
        source_session_policy_options=["one_trade_per_day","one_trade_per_session_if_both"],
        session_policy_selected=None,account_scope=None,account_equity=None,
        actual_entry=None,initial_stop=None,intermediate=None,final_target=None,
        contracts=None,risk_plan_required_fields=sorted(FIELDS),
        risk_plan=None,position_review=None,account_budget_authenticated=False,
        management_blockers=list(dict.fromkeys(gate["blockers"]+[
            "account_scope_and_budget_missing","source_bracket_selection_missing",
            "declared_equity_and_costs_missing","actual_position_evidence_missing"])),
        source_break_even_rule_confirmed=False,source_partial_schedule_confirmed=False,
        execution_authorized=False,trade_signal=False)


def review_observer_m1_risk(*,output,prefix_rows,record_id,context_packet,plan):
    """Bind supplied manual risk review to one exact observer candidate.

    This does not upgrade the observer, authenticate assertions or reserve risk.
    """
    from fede_2026_risk_position_review import review_plan
    from fede_2026_bound_context_review import context_identity
    from re import fullmatch
    if not prefix_rows or not fullmatch(r"MNQ[HMUZ][0-9]{4}",prefix_rows[0]["contract"]):
        raise ValueError("Dated MNQ observer prefix required")
    records=observer_m1_review(output,prefix_rows=prefix_rows)
    match=[r for r in records if r["record_id"]==record_id]
    if len(match)!=1:raise ValueError("Unknown observer candidate")
    p=output["payload"];row=match[0]
    candidates=[c for o in p["observations"] if o["cadence"]==60
                for c in o["candidate_geometry"] if c["record_id"]==record_id]
    c=candidates[0];ctx=context_packet["context"]
    normal,_=context_identity(ctx)
    if (normal["opportunity_id"]!=record_id or normal["model"]!="M1" or
        normal["instrument"]!="MNQ" or normal["trigger_seconds"]!=60 or
        stamp(datetime.fromisoformat(normal["as_of"]))!=stamp(datetime.fromisoformat(p["cut"])) or
        normal["feed_id"]!=prefix_rows[0]["feed_id"] or plan["side"]!=c["identity"]["side"]):
        raise ValueError("Risk review differs from observer candidate")
    r=review_plan(context_packet=context_packet,plan=plan)
    return dict(record_id=record_id,observer_payload_sha256=output["payload_sha256"],
        declared_risk_review=r,observer_status=row["status"],
        status="abstain_or_review",observer_source_conditions=row["source_conditions"],
        source_selected=False,cash_risk_reserved=False,execution_authorized=False,
        trade_signal=False,backtest_trade=False,live_order=False)


def reconcile_observer_m1_position(*,output,prefix_rows,record_id,context_packet,plan,
                                   position,position_binding,position_scope,post_ledger_inputs):
    """Reconcile supplied position evidence with candidate and post-entry budget.

    Only in-session snapshots; account/contract/feed assertions are not authentication.
    No order, fill, ledger event or budget reservation is manufactured.
    """
    from fede_2026_risk_position_review import reconcile
    from fede_2026_session_budget_review import review_budget
    from fede_2026_opportunity_ledger_review import clock,ident
    from fede_day17_19_execution_review import fill
    pre=review_observer_m1_risk(output=output,prefix_rows=prefix_rows,record_id=record_id,
                                context_packet=context_packet,plan=plan)
    ctx=context_packet["context"];cut=clock(position["as_of"])
    expected={"account_scope":ctx["account_scope"],"contract":prefix_rows[0]["contract"],
        "feed_id":ctx["feed_id"],"record_id":record_id,
        "observer_payload_sha256":output["payload_sha256"],"trade_id":position_binding["trade_id"]}
    if not isinstance(position_scope,dict) or set(position_scope)!=set(expected)|{"known_at","evidence_ref"}:
        raise ValueError("Exact position scope required")
    if any(position_scope[k]!=v for k,v in expected.items()):
        raise ValueError("Position scope mismatch")
    ent,known,_,_,_=fill(position["entry_fill"],cut)
    ent,known=clock(ent),clock(known)
    if not known<=clock(position_scope["known_at"])<=cut:
        raise ValueError("Position scope chronology invalid")
    ident(position_scope["evidence_ref"])
    receipt=clock(datetime.fromisoformat(output["payload"]["received_at"]))
    if clock(position["order"]["requested_at"])<receipt:
        raise ValueError("Order request precedes observer receipt")
    if (post_ledger_inputs["day"]!=ctx["day"] or post_ledger_inputs["session"]!=ctx["session"]
        or clock(post_ledger_inputs["as_of"])!=cut):
        raise ValueError("Post-entry budget snapshot mismatch")
    before=context_packet["ledger_inputs"].get("budget_plan")
    after=post_ledger_inputs.get("budget_plan")
    if before!=after:raise ValueError("Budget plan changed after candidate")
    # A post-entry snapshot cannot silently discard previously visible evidence.
    prior=context_packet["ledger_inputs"];precut=clock(ctx["as_of"])
    for key in ("events","coverage","execution_reports"):
        old=[x for x in (prior.get(key) or []) if clock(x["known_at"])<=precut]
        if any(x not in (post_ledger_inputs.get(key) or []) for x in old):
            raise ValueError("Previously visible ledger evidence missing")
    r=reconcile(context_packet=context_packet,plan=plan,position=position,position_binding=position_binding)
    budget=review_budget(**post_ledger_inputs)
    reports=[x for x in budget["execution_reports"] if x["trade_id"]==r["trade_id"]]
    if len(reports)!=1:
        raise ValueError("Missing linked trade-level report")
    report=reports[0]
    if (report["opportunity_id"]!=record_id or clock(datetime.fromisoformat(report["event_at"]))!=ent
        or clock(datetime.fromisoformat(report["known_at"]))<known):
        raise ValueError("Execution report differs from supplied entry")
    if budget["applicable_budget_status"]!="consumed_reported":
        raise ValueError("Reported entry did not consume applicable budget")
    blockers=list(dict.fromkeys(r["blockers"]+budget["blockers"]))
    return dict(record_id=record_id,observer_payload_sha256=output["payload_sha256"],
        position_scope={**position_scope,"known_at":clock(position_scope["known_at"]).isoformat()},
        candidate_risk_review=pre,position_reconciliation=r,post_entry_budget=budget,
        reported_budget_consumed=True,blockers=blockers,
        status="supplied_position_review_only",source_selected=False,
        account_authenticated=False,broker_protection_authenticated=False,
        cash_risk_reserved=False,execution_authorized=False,trade_signal=False,
        backtest_trade=False,live_order=False)


def observer_m1_review(output,*,prefix_rows=None,htf_history=None,include_trigger_context=False):
    """Read-only M1 decision projection of a verified observer output.

    Geometry is evidence for review, not a source assertion. Does not modify
    the persisted observer schema or infer eligibility from a replay.
    """
    from fede_2026_bound_context_review import digest
    if type(include_trigger_context) is not bool:raise ValueError("Boolean trigger context option required")
    if include_trigger_context and (prefix_rows is None or htf_history is None):
        raise ValueError("Trigger context requires bound prefix and history")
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
        htf=htf_context_geometry(payload=p,minute_prefix=minute_prefix,prefix_rows=prefix_rows,history=htf_history,
            include_objectives=True,include_session_prefix=True,include_period_parts=include_trigger_context) if minute_prefix is not None else None
        inventory=htf.pop("objective_inventory") if htf is not None else None
        session_prefix=htf.pop("session_prefix") if htf is not None else None
        period_parts=htf.pop("period_parts",None) if htf is not None else None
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
            poi=opening_poi_geometry(bars=minute_prefix,cut=cut,side=i["side"],opening_refs=opening) if minute_prefix is not None else None
            chronology=m1_ifvg_chronology(bars=minute_prefix,cut=cut,candidate=c) if minute_prefix is not None else None
            htf_objectives=None
            if inventory is not None:
                from fede_2026_m1_htf_objectives import project,trigger_projections
                available_at=htf_history["payload"]["available_at"]
                htf_objectives=project(inventory,i["side"],available_at,chronology)
                htf_objectives["trigger_snapshots"]=trigger_projections(inventory,i["side"],available_at,chronology,minute_prefix)
                htf_objectives["earlier_trigger_directional_distance_not_evaluated"]=False
            from fede_2026_m1_objective_ladder import trigger_ladders
            ladders=trigger_ladders(record_id=c["record_id"],minute_prefix=minute_prefix,side=i["side"],
                chronology=chronology,htf_objectives=htf_objectives) if minute_prefix is not None else None
            records.append(dict(record_id=c["record_id"],observer_payload_sha256=output["payload_sha256"],
                objective_ladders=ladders,
                decision_cut=p["cut"],received_at=p["received_at"],input_kind=p["input_kind"],
                receipt_delay_seconds=p["receipt_delay_seconds"],review_scope="M1_candidate_only",
                geometry=dict(prior_reclaim=ctx["prior_reclaim"],same_bar_reclaim=ctx["same_bar_reclaim"],
                    prior_poi_contact=ctx["prior_poi_contact"],same_bar_poi_contact=ctx["same_bar_poi_contact"],
                    target_candidate=bool(ctx["target_refs"]),comparators=list(c["comparators"])),
                opening_liquidity=opening,
                opening_poi=poi,htf_context=htf,htf_objectives=htf_objectives,ifvg_chronology=chronology,
                opening_sequence=m1_joint_opening_sequence(bars=minute_prefix,cut=cut,candidate=c,
                    opening=opening,poi=poi,chronology=chronology) if minute_prefix is not None else None,
                approach_path=m1_approach_geometry(bars=minute_prefix,cut=cut,candidate=c,opening=opening) if minute_prefix is not None else None,
                objective_path=m1_objective_path_geometry(bars=minute_prefix,cut=cut,side=i["side"]) if minute_prefix is not None else None,
                management=m1_management_readiness(gate=gate),
                source_conditions=gate["condition_states"]["M1"],blockers=gate["blockers"],
                status=gate["status"],source_model=None,source_opportunity=None,
                execution_authorized=False,trade_signal=False))
            if session_prefix is not None:
                from fede_2026_m1_session_opening_context import project as expanded_opening
                records[-1]["expanded_opening_context"]=expanded_opening(current_session=session_prefix,
                    minute_prefix=minute_prefix,cut=cut,candidate=c,chronology=chronology,
                    history_sha256=htf["history_sha256"],history_available_at=htf_history["payload"]["available_at"])
                if include_trigger_context:
                    from fede_2026_m1_trigger_session_context import reconstruct as opening_triggers
                    from fede_2026_m1_period_trigger_context import reconstruct as period_triggers
                    common=dict(cut=cut,history_sha256=htf["history_sha256"],
                        history_available_at=htf_history["payload"]["available_at"])
                    opening_snapshots=opening_triggers(current_session=session_prefix,minute_prefix=minute_prefix,
                        candidate=c,chronology=chronology,**common)
                    records[-1]["expanded_opening_trigger_context"]=dict(**opening_snapshots,
                        observer_payload_sha256=output["payload_sha256"])
                    records[-1]["period_trigger_context"]=period_triggers(parts=period_parts,origin=minute_prefix[0].start,
                        chronology=chronology,record_id=c["record_id"],observer_payload_sha256=output["payload_sha256"],
                        days=htf_history["payload"].get("nominal_prior_weekdays",5),**common)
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
