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


def observer_m1_review(output):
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
            records.append(dict(record_id=c["record_id"],observer_payload_sha256=output["payload_sha256"],
                decision_cut=p["cut"],received_at=p["received_at"],input_kind=p["input_kind"],
                receipt_delay_seconds=p["receipt_delay_seconds"],review_scope="M1_candidate_only",
                geometry=dict(prior_reclaim=ctx["prior_reclaim"],same_bar_reclaim=ctx["same_bar_reclaim"],
                    prior_poi_contact=ctx["prior_poi_contact"],same_bar_poi_contact=ctx["same_bar_poi_contact"],
                    target_candidate=bool(ctx["target_refs"]),comparators=list(c["comparators"])),
                opening_liquidity=opening_liquidity_geometry(cut=cut,completed_bars=obs["completed_bars"],
                    side=i["side"],context=ctx,gap_index=i["gap_index"]),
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
