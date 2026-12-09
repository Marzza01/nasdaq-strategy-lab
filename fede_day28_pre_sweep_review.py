"""Historical Day28 manual approach review; never B-2026 evidence or execution."""
from datetime import datetime,timedelta,timezone
from math import isfinite
from hashlib import sha256
import json
from fede_2026_ifvg import detect_fvgs,detect_ifvg_events,fvg_mitigation_status
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_day28_pre_sweep_review_2026-12-09.json"
TFS=(1,2,3,5)

def clock(value):
    if not isinstance(value,datetime) or value.utcoffset() is None:
        raise ValueError("Aware clock required")
    return value.astimezone(timezone.utc)

def price(value):
    if isinstance(value,bool):raise ValueError("Invalid price")
    n=float(value)
    if not isfinite(n) or n<=0:raise ValueError("Invalid price")
    return n

def evidence(r,cut,fields):
    if set(r)!=set(fields)|{"available_at","evidence_ref"}:
        raise ValueError("Invalid evidence shape")
    known=clock(r["available_at"])
    if known>cut:raise ValueError("Future evidence")
    if not isinstance(r["evidence_ref"],str) or not r["evidence_ref"].strip():
        raise ValueError("Missing evidence reference")
    return known

def identity(g):
    return (g.created_index,g.direction,g.lower,g.upper)

def review(*,bars,tf,decision,signal_direction,leg,sweep,trigger,final_target=None,
           intermediate=None,visual_clarity=None):
    """Caller supplies selected approach, sweep, trigger and references.

    Complete observed prefix ending at the decision; indices are local to it.
    Counts full formation triplets before sweep start, with sweep-bar formations
    separate. This is a conservative temporal convention, not a source threshold.
    """
    cut=clock(decision)
    if type(tf) is not int or tf not in TFS:raise ValueError("Historical search timeframe unsupported")
    if type(signal_direction) is not int or signal_direction not in (-1,1):
        raise ValueError("Invalid direction")
    step=timedelta(minutes=tf); rows=[]
    for b in bars:
        t=clock(b["timestamp"])
        # Ignore incomplete/future candles, but require continuous completed prefix.
        if t+step>cut:continue
        a={k:price(b[k]) for k in ("open","high","low","close")}
        if not a["low"]<=min(a["open"],a["close"])<=max(a["open"],a["close"])<=a["high"]:
            raise ValueError("Invalid OHLC")
        rows.append(dict(a,timestamp=t))
    if not rows or rows[-1]["timestamp"]+step!=cut or any(b["timestamp"]-a["timestamp"]!=step for a,b in zip(rows,rows[1:])):
        raise ValueError("Decision requires contiguous completed prefix")
    base=rows[0]["timestamp"]; n=len(rows); last=n-1
    def idx(x):
        if type(x) is not int or not 0<=x<n:raise ValueError("Invalid local index")
        return x
    blockers=[]
    if leg is None or sweep is None or trigger is None:
        return {"status":"missing_manual_approach_selection","blockers":["missing_leg_sweep_or_trigger"],
                "source_rule_confirmed":False,"execution_authorized":False,"trade_signal":False}
    leg_known=evidence(leg,cut,("start_index",))
    start=idx(leg["start_index"])
    if leg_known<rows[start]["timestamp"]:raise ValueError("Leg evidence predates origin")
    sw_known=evidence(sweep,cut,("price","bar_index"))
    swept=price(sweep["price"]); sw=idx(sweep["bar_index"])
    if not start<=sw<=last or sw_known>rows[sw]["timestamp"]:
        raise ValueError("Swept reference must be known before sweep bar")
    if sw_known<base:raise ValueError("Reference reach history outside supplied prefix")
    # Compare observed penetration, not intrabar order or confirmation of a liquidity grab.
    field="high" if signal_direction==-1 else "low"
    opposite=-signal_direction
    def beyond(b):return opposite*(b[field]-swept)>0
    if not beyond(rows[sw]):raise ValueError("No strict penetration on selected sweep bar")
    prior=[i for i,b in enumerate(rows[:sw]) if b["timestamp"]>=sw_known and beyond(b)]
    if prior:blockers.append("earlier_observed_penetration")
    # Reference availability inside a bar leaves the post-release portion unresolved.
    if (sw_known-base)%step:blockers.append("reference_release_inside_bar")
    known=evidence(trigger,cut,("created_index","direction","lower","upper"))
    ci=idx(trigger["created_index"])
    if type(trigger["direction"]) is not int or trigger["direction"]!=opposite:
        raise ValueError("Trigger direction inconsistent with sweep approach")
    lo,hi=price(trigger["lower"]),price(trigger["upper"])
    if lo>=hi or known<rows[ci]["timestamp"]+step:raise ValueError("Invalid trigger reference")
    selected=(ci,opposite,lo,hi)
    gaps=detect_fvgs(rows,tf)
    approach=[g for g in gaps if start<=g.created_index-2 and g.created_index<sw]
    same_sweep=[g for g in gaps if start<=g.created_index-2 and g.created_index==sw]
    after_sweep=[g for g in gaps if start<=g.created_index-2 and sw<g.created_index<=last]
    opposing=[g for g in approach if g.direction==opposite]
    matches=[g for g in gaps if identity(g)==selected]
    if not matches:blockers.append("selected_gap_not_detected")
    elif not any(identity(g)==selected for g in approach):blockers.append("selected_gap_outside_complete_pre_sweep_triplets")
    if len(opposing)!=1:blockers.append("pre_sweep_opposing_gap_count_not_one")
    if len(approach)!=1:blockers.append("pre_sweep_all_gap_count_not_one")
    if same_sweep:blockers.append("sweep_bar_formation_order_unresolved")
    inv=[e for e in detect_ifvg_events(rows,tf) if (e.created_index,e.original_direction,e.lower,e.upper)==selected]
    historical=inv[0].inverted_index if inv else None
    if historical!=last or historical<=sw:
        blockers.append("first_historical_strict_close_not_decision_after_sweep")
    # Report lifecycle as observed at sweep start; never silently filter by it.
    def zone(g):
        return {"created_index":g.created_index,"direction":g.direction,"lower":g.lower,"upper":g.upper,
                "state_at_sweep_start":fvg_mitigation_status(g,rows,as_of_index=sw-1)}
    close=rows[-1]["close"]
    targets={}
    for name,ref in (("final",final_target),("intermediate",intermediate)):
        if ref is None:
            targets[name]=None
            continue
        av=evidence(ref,cut,("price",))
        px=price(ref["price"])
        if signal_direction*(px-close)<=0:raise ValueError("Target not favorable to decision reference")
        # Historical target review only from available completed bars; unknown pre-release history.
        hit_field="high" if signal_direction==1 else "low"
        hit=next((i for i,b in enumerate(rows) if b["timestamp"]>=av and signal_direction*(b[hit_field]-px)>=0),None)
        targets[name]={"price":px,"available_at":av.isoformat(),"first_observed_reach_since_available":hit,
                       "history_complete_since_available":base<=av and (av-base)%step==timedelta(0)}
        if hit is not None:blockers.append(name+"_reference_already_reached_since_available")
        if not targets[name]["history_complete_since_available"]:blockers.append(name+"_reference_history_incomplete")
    if final_target is None:blockers.append("final_target_unresolved")
    if intermediate is not None:
        if final_target is None:raise ValueError("Intermediate requires final target")
        if signal_direction*(targets["final"]["price"]-targets["intermediate"]["price"])<=0:
            raise ValueError("Intermediate must precede distinct final target")
    clarity=None
    if visual_clarity is not None:
        evidence(visual_clarity,cut,("value",))
        clarity=visual_clarity["value"]
        if type(clarity) is not bool:raise ValueError("Clarity must be boolean")
    if clarity is not True:blockers.append("manual_clarity_unresolved" if clarity is None else "manual_clarity_rejected")
    return {"status":"manual_geometry_consistent" if not blockers else "abstain_or_review",
        "blockers":blockers,"tf":tf,"decision":cut.isoformat(),"approach_start_index":start,
        "sweep_index":sw,"pre_sweep_zones":[zone(g) for g in approach],
        "opposing_pre_sweep_count":len(opposing),"all_pre_sweep_count":len(approach),
        "sweep_bar_zone_count":len(same_sweep),"post_sweep_zone_count":len(after_sweep),
        "selected_trigger_detected":bool(matches),"historical_first_inversion_index":historical,
        "targets_separate_from_approach":targets,"visual_clarity":clarity,
        "manual_evidence_not_authenticated":True,"source_rule_confirmed":False,
        "historical_strict_close_comparator_only":True,"execution_authorized":False,"trade_signal":False}

def build():
    p=ROOT/"reports/fede_day28_pre_sweep_path_visual_review_2026-12-09.json"
    r=json.loads(p.read_text(encoding="utf-8"))
    f=r["findings"]
    if not (f["one_marked_gap_short_example"] and f["two_marked_gaps_rejected_3m"]) or r["source_2026_rule_confirmed"]:
        raise ValueError("Source evidence changed")
    return {"source_id":r["source_id"],"source_report_sha256":sha256(p.read_bytes()).hexdigest(),
      "historical_review_only":True,"supported_review_timeframes_minutes":list(TFS),
      "source_case_assertions":{"2025-03-13-short":None,"2025-03-12-rejected":None},
      "source_case_blocker":"retrospective screenshots lack independently verified full OHLC prefix and decision-time selection assertions",
      "engineering_count":"full triplets before sweep bar; count all and opposing separately; same-bar formation blocks readiness",
      "selected_leg_source_confirmed":False,"source_rule_confirmed":False,
      "signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    r=build()
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
