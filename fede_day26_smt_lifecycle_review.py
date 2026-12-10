"""Historical Day26 selected-reference lifecycle observations, not a signal."""
from datetime import timedelta
from hashlib import sha256
import json
from fede_day28_pre_sweep_review import clock,price,evidence
from fede_day09_13_28_structural_review import completed
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_day26_smt_lifecycle_review_2026-12-09.json"
PAIRS={("NQ","ES"),("MNQ","MES"),("MNQ","ES"),("NQ","MES")}

def review(*,decision,tf,markets,bars,references,side,pair_selection,
           objective=None,protected=None,comparison_objective=None):
    """Manually paired extremes; exact aligned completed OHLC, no intrabar ordering.

    side describes high (+1) or low (-1) divergence references, not a trade.
    Objective touch is a diagnostic convention, not an approved source trigger.
    """
    cut=clock(decision)
    if tuple(markets) not in PAIRS:raise ValueError("Distinct Nasdaq and SP index families required")
    if type(side) is not int or side not in (-1,1):raise ValueError("Invalid reference side")
    a,b=markets
    if set(bars)!=set(markets) or set(references)!=set(markets):
        raise ValueError("Exact selected pair required")
    series={}
    for symbol in markets:
        series[symbol],step=completed(bars[symbol],tf,cut)
    starts=[x["timestamp"] for x in series[a]]
    if starts!=[x["timestamp"] for x in series[b]]:raise ValueError("Unaligned markets")
    if starts[-1]+step!=cut:raise ValueError("Decision must be a completed bar boundary")
    base=starts[0]
    def aligned(t):
        return base<=t<=cut and (t-base)%step==timedelta(0)
    def selected_ref(r,symbol,which):
        av=evidence(r,cut,("index","price"))
        i=r["index"]
        if type(i) is not int or not 0<=i<len(starts):raise ValueError("Invalid reference index")
        px=price(r["price"])
        if px!=series[symbol][i]["high" if which==1 else "low"]:
            raise ValueError("Reference not selected bar extreme")
        if not aligned(av) or av<starts[i]+step:raise ValueError("Reference not available on aligned completed clock")
        return px,av,i
    picked={sym:selected_ref(references[sym],sym,side) for sym in markets}
    release=max(v[1] for v in picked.values())
    choice=evidence(pair_selection,cut,("value",))
    if type(pair_selection["value"]) is not bool:raise ValueError("Explicit pairing assessment required")
    if not aligned(choice) or choice<release:raise ValueError("Pair selection predates reference availability or unaligned")
    def first(sym,px,which,begin,kind):
        field="close" if kind=="close" else "high" if which==1 else "low"
        for row in series[sym]:
            t=row["timestamp"]
            if t<begin:continue
            delta=which*(row[field]-px)
            if delta>0 or (kind=="touch" and delta==0):return t+step
        return None
    def iso(t):return t.isoformat() if t is not None else None
    hits={sym:first(sym,picked[sym][0],side,picked[sym][1],"penetration") for sym in markets}
    closes={sym:first(sym,picked[sym][0],side,picked[sym][1],"close") for sym in markets}
    pre_release={}
    for sym,(px,av,i) in picked.items():
        v=first(sym,px,side,starts[i]+step,"penetration")
        pre_release[sym]=v if v is not None and v<=av else None
    prior=any(t is not None and t<=choice for t in hits.values()) or any(pre_release.values())
    observed=[(t,sym) for sym,t in hits.items() if t is not None]
    observed.sort()
    start=None;second=None;first_market=None
    if observed:
        start,first_market=observed[0]
        if len(observed)==2:second=observed[1][0]
    simultaneous=start is not None and start==second
    blockers=[]
    if not pair_selection["value"]:blockers.append("manual_pairing_rejected")
    if prior:blockers.append("reference_penetrated_before_or_at_pair_selection")
    if start is None:blockers.append("no_penetration_observed")
    if simultaneous:blockers.append("both_penetrated_same_availability_clock")
    formation=start if start is not None and not blockers else None
    def target(r,sym):
        if r is None:return None,None,None
        av=evidence(r,cut,("price",))
        if not aligned(av):raise ValueError("Objective availability outside aligned history")
        px=price(r["price"])
        # Compare to the completed bar known at selection, not its future reach.
        if av==base:raise ValueError("Objective requires prior completed price context")
        idx=starts.index(av-step)
        if (-side)*(px-series[sym][idx]["close"])<=0:
            raise ValueError("Objective not favorable at availability reference")
        hit=first(sym,px,-side,av,"touch")
        return av,hit,px
    av,hit,px=target(objective,a)
    cav,chit,cpx=target(comparison_objective,b)
    if objective is None:blockers.append("objective_unresolved")
    elif formation is not None and av>=formation:blockers.append("objective_not_known_before_divergence_bar_completion")
    if hit is not None and formation is not None and hit<=formation:
        blockers.append("objective_reached_before_or_on_formation_clock")
    expiry=None
    if formation is not None and objective is not None and av<formation and (hit is None or hit>formation):
        expiry=hit
    if formation is None:state="divergence_unresolved"
    elif objective is None or av>=formation or (hit is not None and hit<=formation):state="objective_history_unresolved"
    elif second is not None and expiry is not None and second==expiry:state="both_events_same_clock_order_unresolved"
    elif expiry is not None and (second is None or expiry<second):state="objective_reached_expiry_candidate"
    elif second is not None:state="both_references_penetrated"
    else:state="one_sided_observation_objective_unreached"
    prot=None
    if protected is not None:
        pp,pav,pi=selected_ref(protected,a,side)
        pw=first(a,pp,side,pav,"penetration")
        pc=first(a,pp,side,pav,"close")
        earlier=first(a,pp,side,starts[pi]+step,"penetration")
        prot={"selected_index":pi,"reference_available":iso(pav),
              "penetration_before_or_at_reference_availability":iso(earlier if earlier is not None and earlier<=pav else None),
              "first_penetration_available":iso(pw),"first_close_beyond_available":iso(pc),
              "penetration_relative_to_objective_touch":None if pw is None or expiry is None else
                 "before" if pw<expiry else "after" if pw>expiry else "same_availability_clock",
              "protected_role_verified":False,"structural_invalidation_confirmed":None}
    def relation(x,y):
        return None if x is None or y is None else "before" if x<y else "after" if x>y else "same_availability_clock"
    return {"state":state,"decision":iso(cut),"markets":list(markets),"tf":tf,"reference_side":side,
      "pair_selection_available":iso(choice),"first_penetration_by_market":{k:iso(v) for k,v in hits.items()},
      "first_close_beyond_by_market":{k:iso(v) for k,v in closes.items()},
      "penetration_before_or_at_reference_availability":{k:iso(v) for k,v in pre_release.items()},
      "first_penetrating_market":first_market if not simultaneous else None,
      "divergence_observation_available":iso(formation),"both_references_penetrated_available":iso(second),
      "objective_available":iso(av),"objective_first_observed_touch":iso(hit),
      "objective_expiry_candidate_available":iso(expiry),
      "comparison_objective_first_observed_touch":iso(chit),
      "comparison_touch_vs_primary_touch":relation(chit,hit),
      "comparison_touch_vs_formation":relation(chit,formation),
      "early_exit_decision":None,"protected_reference":prot,
      "blockers":blockers,"manual_reference_pairing_not_authenticated":True,
      "source_exact_expiry_trigger_confirmed":False,"source_protected_lifecycle_confirmed":False,
      "source_2026_rule_confirmed":False,"execution_authorized":False,"trade_signal":False}

def build():
    p=ROOT/"reports/fede_day26_primary_visual_reconciliation_2026-12-09.json"
    r=json.loads(p.read_text(encoding="utf-8"))
    f=r["findings"]
    if not f["objective_expiry_caption_supported"] or f["exact_cross_instrument_swing_pairing_verified"]:
        raise ValueError("Source evidence changed; re-review")
    return {"source_id":r["source_id"],"source_report_sha256":sha256(p.read_bytes()).hexdigest(),
      "historical_review_only":True,"source_case_assertions":{"2025-02-21_protected_high":None},
      "original_case_blocker":"paired exact source OHLC, reference selection and decision-time evidence unavailable",
      "separate_events":["one_sided_penetration","second_reference_penetration","objective_touch",
                         "protected_reference_penetration","protected_reference_close_beyond","comparison_objective_touch"],
      "objective_touch_engineering_convention":True,"symmetric_protected_rule_confirmed":False,
      "signals":0,"backtest_trades":0,"execution_authorized":False,"source_2026_rule_confirmed":False}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
