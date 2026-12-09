"""Historical manual structural context plus Day28 path review; no trading gate."""
from datetime import datetime,timedelta
from hashlib import sha256
import json
from fede_day28_pre_sweep_review import clock,price,evidence,review as review_path
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_day09_13_28_structural_review_2026-12-09.json"
TFS=(1,2,3,5,15,30,60,240)

def completed(bars,tf,cut):
    if type(tf) is not int or tf not in TFS:raise ValueError("Unsupported structure timeframe")
    step=timedelta(minutes=tf)
    rows=[]
    for b in bars:
        t=clock(b["timestamp"])
        if t+step>cut:continue
        a={k:price(b[k]) for k in ("open","high","low","close")}
        if not a["low"]<=min(a["open"],a["close"])<=max(a["open"],a["close"])<=a["high"]:
            raise ValueError("Invalid OHLC")
        rows.append(dict(a,timestamp=t))
    if not rows or any(b["timestamp"]-a["timestamp"]!=step for a,b in zip(rows,rows[1:])):
        raise ValueError("Contiguous completed structure bars required")
    if not rows[-1]["timestamp"]+step<=cut<rows[-1]["timestamp"]+2*step:
        raise ValueError("Missing latest completed structure candle")
    return rows,step

def context(*,bars,tf,decision,freeze,trend,prior_extreme,creator,terminal,
            internal=None,break_side=None,break_scope="external",displacement=None):
    cut=clock(decision);f=clock(freeze)
    if type(trend) is not int or trend not in (-1,1):raise ValueError("Invalid manual trend")
    if type(break_side) is not int or break_side not in (-1,1):raise ValueError("Invalid break side")
    if break_scope not in ("internal","external"):raise ValueError("Invalid scope")
    rows,step=completed(bars,tf,cut)
    base=rows[0]["timestamp"]
    if not base<=f<=cut or (f-base)%step:raise ValueError("Freeze must be a structure bar boundary")
    def ref(r,side):
        a=evidence(r,f,("index","price"))
        i=r["index"]
        if type(i) is not int or not 0<=i<len(rows):raise ValueError("Invalid reference index")
        px=price(r["price"])
        if a<rows[i]["timestamp"]+step or (a-base)%step:
            raise ValueError("Reference requires completed aligned evidence")
        if px!=rows[i]["high" if side==1 else "low"]:raise ValueError("Reference does not match selected bar extreme")
        return i,px,a
    pi,pp,pa=ref(prior_extreme,trend)
    ci,cp,ca=ref(creator,-trend)
    ti,tp,ta=ref(terminal,trend)
    if not pi<ci<ti or trend*(tp-pp)<=0 or trend*(pp-cp)<=0:
        raise ValueError("Invalid selected creator/extreme geometry")
    if pa>rows[ci]["timestamp"]:raise ValueError("Prior extreme not known before creator candle")
    lo,hi=sorted((cp,tp))
    anchor=max(pa,ca,ta)
    # No selection or proof of causation. Observe the relation between the three supplied anchors.
    prior_close=next((i for i in range(ci+1,ti+1) if trend*(rows[i]["close"]-pp)>0),None)
    blockers=[]
    if prior_close is None:blockers.append("creator_leg_close_beyond_prior_extreme_unobserved")
    def excursions(px,side,start,end):
        available=[(i,b) for i,b in enumerate(rows) if start<=b["timestamp"] and b["timestamp"]+step<=end]
        def first(pred):
            return next((i for i,b in available if pred(b)),None)
        field="high" if side==1 else "low"
        return {"first_penetration_index":first(lambda b:side*(b[field]-px)>0),
                "first_close_beyond_index":first(lambda b:side*(b["close"]-px)>0)}
    sides={1:hi,-1:lo}
    external={}
    for side,px in sides.items():
        external[str(side)]={"before_freeze":excursions(px,side,anchor,f),
                            "after_freeze":excursions(px,side,f,cut)}
        if external[str(side)]["before_freeze"]["first_close_beyond_index"] is not None:
            blockers.append("selected_external_range_previously_closed_beyond")
    observed_internal=None
    if internal is not None:
        ii,ip,ia=ref(internal,break_side)
        if not lo<ip<hi or ii<=ci:
            raise ValueError("Internal reference must be strictly within selected range and after creator")
        observed_internal={"before_freeze":excursions(ip,break_side,ia,f),
                           "after_freeze":excursions(ip,break_side,f,cut)}
    if break_scope=="internal" and observed_internal is None:
        blockers.append("internal_reference_unresolved")
    selected=external[str(break_side)] if break_scope=="external" else observed_internal
    event=None if selected is None else selected["after_freeze"]["first_close_beyond_index"]
    if selected is not None and selected["before_freeze"]["first_close_beyond_index"] is not None:
        blockers.append("selected_reference_previously_closed_beyond")
    if event is None:blockers.append("selected_close_beyond_unobserved")
    assessment=None
    if displacement is not None:
        av=evidence(displacement,cut,("bar_index","value"))
        if type(displacement["value"]) is not bool or type(displacement["bar_index"]) is not int:
            raise ValueError("Explicit displacement assessment required")
        i=displacement["bar_index"]
        if i!=event or av<rows[i]["timestamp"]+step:
            raise ValueError("Displacement evidence must refer to observed completed break")
        assessment=displacement["value"]
    if assessment is not True:blockers.append("displacement_unresolved" if assessment is None else "displacement_rejected")
    label=None
    if not blockers and break_scope=="external":
        label="continuation_consistent" if break_side==trend else "direction_change_consistent"
    if break_scope=="internal":
        blockers.append("internal_exception_requires_separate_source_adjudication")
    return {"status":"manual_external_geometry_consistent" if not blockers else "abstain_or_review",
      "decision":cut.isoformat(),"freeze":f.isoformat(),"tf":tf,"trend_supplied":trend,
      "range_anchor_indices":{"prior_extreme":pi,"creator":ci,"terminal":ti},
      "creator_leg_first_close_beyond_prior_extreme_index":prior_close,
      "external_observations":external,"internal_observations":observed_internal,
      "selected_scope":break_scope,"selected_break_side":break_side,"selected_close_index":event,
      "selected_close_available":(rows[event]["timestamp"]+step).isoformat() if event is not None else None,
      "manual_displacement":assessment,"manual_relation":label,"source_bos_mss_label":None,
      "blockers":list(dict.fromkeys(blockers)),"internal_promoted":False,
      "creator_causation_verified":False,"source_rule_confirmed":False,"execution_authorized":False}

def review(*,decision,structure,path):
    cut=clock(decision)
    if "decision" in structure or "decision" in path:raise ValueError("Use shared decision cutoff")
    c=context(decision=cut,**structure)
    path=dict(path,bars=list(path["bars"]))
    r=review_path(decision=cut,**path)
    # Compare completed-bar availability, never infer intrabar order or authenticate a common feed.
    step=timedelta(minutes=path["tf"])
    path_starts=[clock(b["timestamp"]) for b in path["bars"] if clock(b["timestamp"])+step<=cut]
    def at(i,end=False):
        return path_starts[i]+(step if end else timedelta(0)) if i is not None else None
    sw=at(r.get("sweep_index"));sw_end=at(r.get("sweep_index"),True)
    inv=at(r.get("historical_first_inversion_index"),True)
    br=clock(datetime.fromisoformat(c["selected_close_available"])) if c["selected_close_available"] else None
    def relation(a,b):
        return None if a is None or b is None else "before" if a<b else "same_availability_clock" if a==b else "after"
    chronology={"sweep_bar_start":sw.isoformat() if sw else None,
      "sweep_bar_completed":sw_end.isoformat() if sw_end else None,
      "historical_inversion_available":inv.isoformat() if inv else None,
      "structural_close_vs_sweep_bar_start":relation(br,sw),
      "structural_close_vs_sweep_bar_completed":relation(br,sw_end),
      "structural_close_vs_historical_inversion":relation(br,inv)}
    return {"decision":cut.isoformat(),"structure":c,"historical_approach":r,
      "availability_chronology":chronology,
      "directions_match":c["selected_break_side"]==path["signal_direction"],
      "structural_close_at_or_before_ifvg_decision":br is not None,
      "both_manual_geometry_consistent":c["status"]=="manual_external_geometry_consistent" and r["status"]=="manual_geometry_consistent",
      "cross_timeframe_feed_identity_verified":False,"source_requires_structural_break_before_ifvg":None,
      "source_model_selected":None,"source_rule_confirmed":False,"execution_authorized":False,"trade_signal":False}

def build():
    names=("fede_day09_primary_visual_reconciliation_2026-12-09.json",
           "fede_day13_primary_visual_reconciliation_2026-12-09.json",
           "fede_day28_pre_sweep_path_visual_review_2026-12-09.json")
    refs={n:sha256((ROOT/"reports"/n).read_bytes()).hexdigest() for n in names}
    return {"historical_source_reports":refs,"source_ids":["SuJNZM2pzmI","66XrQphkgbE","NTnjdu_rwWI"],
      "review_timeframes":list(TFS),"original_case_assertions":dict.fromkeys(("day09_4h_mss","day13_4h_repeated_example","day28_single_gap","day28_two_gap")),
      "day09_day13_4h_examples_not_counted_as_independent":True,
      "manual_creator_relation_not_selection":True,"internal_exception_automated":False,
      "source_2026_rule_confirmed":False,"execution_authorized":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
