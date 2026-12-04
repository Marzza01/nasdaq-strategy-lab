"""One decision-time case study; no automatic source labels or trade simulation."""
from pathlib import Path
import json
import pandas as pd
from fede_full_session_data import load_symbol,session_open_for
from fede_b2026_decision_mitigation_audit import compare_path

ROOT=Path(__file__).resolve().parent
R=ROOT/"reports"
OUT=R/"fede_oct07_case_adjudication_2026-12-03.json"
DAY="2026-10-07"
NY="America/New_York"
def at(t):return pd.Timestamp(DAY+" "+t,tz=NY)

def build(m,n,e,case):
    cut=at("10:28")
    if not case["event_id"].startswith(DAY+"|") or pd.Timestamp(case["decision_et"])!=cut:
        raise ValueError("case identity mismatch")
    start=session_open_for(cut.date())
    x=m.loc[(m.index>=start)&(m.index<cut)]
    if not x.index.equals(pd.date_range(start,cut,freq="min",inclusive="left")):
        raise ValueError("incomplete observed MNQ history")
    for f in (n,e):
        z=f.loc[(f.index>=at("10:20"))&(f.index<cut)]
        if not z.index.equals(pd.date_range(at("10:20"),cut,freq="min",inclusive="left")):
            raise ValueError("incomplete paired-minute interval")
    cols=["open","high","low","close"]
    po=x.loc[(x.index>=at("06:55"))&(x.index<at("07:10")),cols].resample("5min").agg(dict(open="first",high="max",low="min",close="last"))
    lower=float(po.high.iloc[2]);upper=float(po.low.iloc[0])
    if len(po)!=3 or (lower,upper)!=(31269,31298.5):
        raise ValueError("POI geometry mismatch")
    early=x.loc[(x.index>=at("09:30"))&(x.index<at("10:25"))]
    sweep=x.loc[at("10:25")];exit_bar=x.loc[at("10:26")];inv=x.loc[at("10:27")]
    week_high=float(case["chronology"]["level_price"])
    assert sweep.high>week_high>sweep.close and sweep.high>=lower and sweep.low<=upper and exit_bar.close<lower
    assert x.loc[at("10:20"),"high"]==31255.5 and x.loc[at("10:22"),"low"]==31260.75 and inv.close<31255.5
    pre=x.loc[x.index<at("10:25")]
    targets={}
    for width,items in case["target_candidates"].items():
        for t in items:
            price=float(t["target_proxy_price"])
            r=targets.setdefault(price,dict(price=price,reference_type=t["target_proxy_type"],references=[]))
            ref=t["target_proxy_source"]
            note=dict(width=int(width),source=ref,available_et=None,observed_minutes_touch_or_below_after_confirmation=None)
            if t["target_proxy_type"]=="session_pivot_low":
                avail=pd.Timestamp(ref)+pd.Timedelta(minutes=int(width)+1)
                if avail>cut:raise ValueError("future pivot")
                note["available_et"]=avail.isoformat()
                note["observed_minutes_touch_or_below_after_confirmation"]=int((x.loc[x.index>=avail,"low"]<=price).sum())
            r["references"].append(note)
    matrix=[]
    for price,t in sorted(targets.items(),reverse=True):
        for tf in (1,2,3,5,15):
            g,tail,u0,u1,f0,f1=compare_path(x,tf,price)
            matrix.append(dict(target=price,tf=tf,geometric=g,tail_minutes=tail,untouched_before_tail=u0,untouched_at_decision=u1,
                unfilled_before_tail=f0,unfilled_at_decision=f1,clear_fvg_manual=None))
    nh=float(n.loc[at("10:25"),"high"]);eh=float(e.loc[at("10:25"),"high"])
    return dict(event_id=case["event_id"],cutoff_et=cut.isoformat(),
      opening=dict(open=float(early.open.iloc[0]),low=float(early.low.min()),low_available=(early.low.idxmin()+pd.Timedelta(minutes=1)).isoformat(),high=float(early.high.max())),
      liquidity=dict(reference=week_high,earlier_session_minutes_above=int((pre.high>week_high).sum()),sweep_high=float(sweep.high),sweep_close=float(sweep.close),reclaim_available=at("10:26").isoformat()),
      poi=dict(lower=lower,upper=upper,formed_et=at("07:10").isoformat(),exit_close=float(exit_bar.close),exit_available=at("10:27").isoformat()),
      ifvg=dict(lower=31255.5,upper=31260.75,formed_et=at("10:23").isoformat(),inversion_close=float(inv.close),available_et=cut.isoformat()),
      cross_market=dict(nq_reference_high=float(n.loc[at("10:09"),"high"]),nq_current_high=nh,es_reference_high=float(e.loc[at("10:21"),"high"]),es_current_high=eh,
         reference_times_differ=True,source_smt_mapping=None),
      target_candidates=list(targets.values()),path_matrix=matrix,
      preliminary_hypothesis="continuation_possible_not_adjudicated",manual_daily_bias=None,manual_model=None,manual_target=None,
      earlier_manipulation_absence_verified=False,source_validated=False,eligible_for_backtest=False,live_authorized=False)

def main():
    frames=[load_symbol(s)[0].set_index("timestamp_local").sort_index() for s in ("MNQ","NQ","ES")]
    cases=json.loads((R/"fede_integrated_case_review_2026-12-03.json").read_text())["rows"]
    r=build(*frames,next(x for x in cases if x["event_id"].startswith(DAY+"|")))
    OUT.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    for k in ("opening","liquidity","poi","ifvg","cross_market","target_candidates"):print(k,r[k])
    print("matrix rows",len(r["path_matrix"]))
if __name__=="__main__":main()
