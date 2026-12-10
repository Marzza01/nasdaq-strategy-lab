"""Manual contextual DOL and local objectives, with causal observed reach only."""
from datetime import timedelta
from hashlib import sha256
import json
from fede_day28_pre_sweep_review import clock,price,evidence
from fede_day09_13_28_structural_review import completed
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_contextual_objective_review_2026-12-09.json"
ROLES=("contextual_dol","intermediate","final")
KINDS=("swing","prior_period_high_low","fvg_zone","other_point")
TFS=(1,2,3,5,15,30,60,240,1440,10080)
SOURCES=("historical_2025","definitive_2026_research")

def review(*,bars,decision,source_scope,local_direction,references,selections):
    """Caller selects roles, identities and directions. No inferred selection.

    Minute observations: formed_at is supplied reference completion, not its
    origin candle start. Selection evidence may be later than availability.
    Contextual direction is independent of local direction.
    """
    cut=clock(decision)
    if source_scope not in SOURCES:raise ValueError("Unknown source scope")
    if type(local_direction) is not int or local_direction not in (-1,1):raise ValueError("Invalid local direction")
    rows,step=completed(bars,1,cut)
    if rows[-1]["timestamp"]+step!=cut:raise ValueError("Decision must align to completed minute")
    base=rows[0]["timestamp"];close=rows[-1]["close"]
    if not isinstance(references,list):raise ValueError("Reference inventory required")
    if not isinstance(selections,dict) or set(selections)-set(ROLES):raise ValueError("Unknown objective role")
    byid={}
    def iso(t):return t.isoformat() if t is not None else None
    def aligned(t):return (t-base)%step==timedelta(0)
    for ref in references:
        av=evidence(ref,cut,("id","kind","tf","lower","upper","formed_at","direction"))
        ident=ref["id"];kind=ref["kind"];tf=ref["tf"];direction=ref["direction"]
        if not isinstance(ident,str) or not ident.strip() or ident!=ident.strip() or ident in byid:
            raise ValueError("Invalid or duplicate reference ID")
        if kind not in KINDS or type(tf) is not int or tf not in TFS:raise ValueError("Invalid reference kind or timeframe")
        if type(direction) is not int or direction not in (-1,1):raise ValueError("Invalid reference direction")
        lo,hi=price(ref["lower"]),price(ref["upper"]);formed=clock(ref["formed_at"])
        if formed>av:raise ValueError("Reference available before formation")
        if (kind=="fvg_zone" and lo>=hi) or (kind!="fvg_zone" and lo!=hi):
            raise ValueError("Point or zone geometry mismatch")
        byid[ident]=(ref,av,formed,lo,hi)
    def observe(lo,hi,direction,start,end):
        # Observe complete bars only. A threshold beyond a level is distinct
        # from actual OHLC range overlap; neither proves a transaction.
        near,far=(lo,hi) if direction==1 else (hi,lo)
        xs=[b for b in rows if start<=b["timestamp"] and b["timestamp"]+step<=end]
        def first(pred):
            return next((b["timestamp"]+step for b in xs if pred(b)),None)
        field="high" if direction==1 else "low"
        return {"coverage_complete":base<=start<=end<=cut and aligned(start) and aligned(end),
          "bars_observed":len(xs),
          "first_directional_near_threshold":iso(first(lambda b:direction*(b[field]-near)>=0)),
          "first_directional_far_threshold":iso(first(lambda b:direction*(b[field]-far)>=0)),
          "first_range_overlap":iso(first(lambda b:b["high"]>=lo and b["low"]<=hi)),
          "first_close_beyond_far":iso(first(lambda b:direction*(b["close"]-far)>0))}
    roles={};blockers=[]
    for role in ROLES:
        sel=selections.get(role)
        if sel is None:
            roles[role]=None
            if role!="intermediate":blockers.append(role+"_unresolved")
            continue
        known=evidence(sel,cut,("reference_id","selected_at","rationale"))
        ident=sel["reference_id"]
        if ident not in byid:raise ValueError("Selected reference absent from inventory")
        ref,av,formed,lo,hi=byid[ident];chosen=clock(sel["selected_at"])
        if not av<=chosen<=known:raise ValueError("Selection chronology inconsistent")
        if not isinstance(sel["rationale"],str) or not sel["rationale"].strip():raise ValueError("Selection rationale required")
        if known>chosen:blockers.append(role+"_selection_evidence_later_than_reported_choice")
        side=ref["direction"]
        if role!="contextual_dol" and side!=local_direction:raise ValueError("Local objective direction mismatch")
        if role!="contextual_dol" and lo!=hi:raise ValueError("Local objective requires explicit point in this contract")
        near,far=(lo,hi) if side==1 else (hi,lo)
        orig=observe(lo,hi,side,formed,cut)
        avail=observe(lo,hi,side,av,cut)
        pre=observe(lo,hi,side,formed,chosen)
        post=observe(lo,hi,side,chosen,cut)
        at_selection=next((b["close"] for b in rows if b["timestamp"]+step==chosen),None)
        favorable=None if at_selection is None else side*(near-at_selection)>0
        if not orig["coverage_complete"]:blockers.append(role+"_origin_history_incomplete")
        if not avail["coverage_complete"]:blockers.append(role+"_availability_history_incomplete")
        if not pre["coverage_complete"] or not post["coverage_complete"]:blockers.append(role+"_selection_history_incomplete")
        if pre["first_directional_near_threshold"] is not None: blockers.append(role+"_threshold_already_observed_by_selection")
        if favorable is not True:blockers.append(role+"_selection_geometry_unresolved_or_not_favorable")
        if side*(near-close)<=0:blockers.append(role+"_not_strictly_ahead_at_decision")
        if post["first_directional_near_threshold"] is not None:blockers.append(role+"_threshold_observed_after_selection")
        roles[role]={"reference_id":ident,"kind":ref["kind"],"tf":ref["tf"],"direction":side,
          "lower":lo,"upper":hi,"formed_at":iso(formed),"reference_available_at":iso(av),
          "reference_evidence":ref["evidence_ref"],"selected_at":iso(chosen),"selection_known_at":iso(known),
          "selection_evidence":sel["evidence_ref"],"rationale":sel["rationale"],
          "selection_evidence_available_at_reported_choice":known==chosen,
          "selection_completed_close":at_selection,"strictly_ahead_at_selection":favorable,
          "strictly_ahead_at_decision":side*(near-close)>0,
          "since_formation":orig,"since_reference_available":avail,"through_selection":pre,"after_selection":post,
          "source_identity_authenticated":False}
    ctx,mid,fin=(roles[k] for k in ROLES)
    same_direction=None if ctx is None else ctx["direction"]==local_direction
    if mid is not None and fin is not None:
        local_order=0<local_direction*(mid["lower"]-close)<local_direction*(fin["lower"]-close)
        if not local_order:blockers.append("local_intermediate_final_geometry_not_strictly_ordered")
    else:
        local_order=None
        if mid is not None:blockers.append("intermediate_without_final")
    def relation(r):
        if ctx is None or r is None:return None
        x=r["lower"]
        if ctx["lower"]<=x<=ctx["upper"]:return "within_contextual_reference"
        near=ctx["lower"] if ctx["direction"]==1 else ctx["upper"]
        return "before_contextual_reference_in_context_direction" if ctx["direction"]*(x-near)<0 else "beyond_contextual_reference_in_context_direction"
    return {"source_scope":source_scope,"decision":iso(cut),"decision_close":close,"local_direction":local_direction,
      "inventory_count":len(byid),"roles":roles,"context_and_local_direction_match":same_direction,
      "local_intermediate_final_strict_geometry":local_order,
      "local_final_vs_context":relation(fin),"local_intermediate_vs_context":relation(mid),
      "observational_blockers":blockers,"status":"manual_observations_complete" if not blockers else "manual_review_required",
      "source_target_rank_confirmed":False,"daily_dol_mandatory_2026":None,
      "source_requires_local_target_before_dol":None,"source_reach_definition_confirmed":False,
      "same_feed_authenticated":False,"source_rule_confirmed":False,
      "selected_model":None,"break_even_authorized":False,"execution_authorized":False,"trade_signal":False}

def build():
    names=("fede_day32_dol_primary_reconciliation_2026-12-09.json",
      "fede_2026_m1_poi_target_crosscheck_2026-12-08.json",
      "fede_2026_m2_poi_target_crosscheck_2026-12-08.json",
      "fede_2026_m3_poi_target_crosscheck_2026-12-08.json")
    return {"source_report_hashes":{n:sha256((ROOT/"reports"/n).read_bytes()).hexdigest() for n in names},
      "roles":list(ROLES),"source_scopes":list(SOURCES),"manual_roles_required":True,
      "contextual_point_or_zone":True,"local_explicit_points_only":True,
      "source_case_assertions":dict.fromkeys(("Day32_Jan14","Day32_Feb_context","M1","M2","M3")),
      "source_ranking_confirmed":False,"daily_dol_mandatory_2026":None,
      "source_2026_rule_confirmed":False,"signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
