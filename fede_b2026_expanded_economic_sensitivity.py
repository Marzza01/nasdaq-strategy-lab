"""Expanded offline sensitivity, frozen hypotheses, no source adjudication."""
import json
from pathlib import Path
import pandas as pd
from fede_b2026_priority_economic_sensitivity import evaluate
from fede_b2026_priority_execution_path_audit import research_target, normalize_window
from fede_b2026_priority_reclaim_latency_audit import _load_timeframe_frames, _timeframe_bar
from fede_b2026_bracket_replay import Bar
from fede_2026_rules import strategy_window, WINDOWS, NEW_YORK
from fede_full_session_data import load_symbol

ROOT=Path(__file__).resolve().parent
R=ROOT/"reports"
OUT=R/"fede_b2026_expanded_economic_sensitivity_2026-11-30"
def select_first(rows):
    """No later substitution or outcome-dependent ranking; unresolved ties abstain."""
    eligible=rows[rows.status=="eligible"].copy()
    selected=[]
    for _, group in eligible.groupby(["trading_date","window"]):
        first=group[group.available_at==group.available_at.min()]
        if len(first)==1:
            selected.append(first.iloc[0].event_id)
    return selected

def main():
    candidates=pd.read_csv(R/"fede_b2026_event_review_candidates_132.csv")
    if candidates.event_id.duplicated().any(): raise ValueError("duplicate event")
    t2=pd.read_csv(R/"fede_b2026_alternative_liquidity_targets_132.csv").set_index("event_id")
    t1=pd.read_csv(R/"fede_b2026_alternative_liquidity_targets_1x1_132.csv").set_index("event_id")
    priority=set(pd.read_csv(R/"fede_b2026_priority_execution_path_audit_2026-11-30.csv").event_id)
    minute,_=load_symbol("MNQ")
    minute["timestamp_local"]=pd.to_datetime(minute.timestamp_local)
    minute["trading_date"]=minute.trading_date.astype(str)
    frames=_load_timeframe_frames(minute)
    log=pd.read_parquet(ROOT/"data/derived/fede_full_session/MNQ_liquidity_level_events.parquet")
    diag=[]; scenarios=[]
    for c in candidates.to_dict("records"):
        eid,date=c["event_id"],str(c["trading_date"])
        start=pd.Timestamp(c["ifvg_available_at"])
        reclaim=pd.Timestamp(c["sweep_available_at"])
        if start.tzinfo is None or reclaim.tzinfo is None: raise ValueError("naive timestamp")
        start=start.tz_convert(NEW_YORK)
        window=strategy_window(start.to_pydatetime())
        d=dict(event_id=eid,trading_date=date,window=window,available_at=start.isoformat(),
               priority_seen=eid in priority,status="eligible")
        diag.append(d)
        level=log[(log.trading_date.astype(str)==date)&(log.level_name==c["level_name"])&
                  ((log.level_price.astype(float)-float(c["level_price"])).abs()<1e-8)]
        rec=level[(level.event_type=="reclaim_candidate")&(level.available_at_et.astype(str)==reclaim.isoformat())]
        if len(rec)!=1: raise ValueError(eid+" missing reclaim")
        pen=level[(level.event_type=="penetration")&(level.bar_index.astype(int)<=int(rec.iloc[0].bar_index))].sort_values("bar_index")
        if pen.empty: raise ValueError(eid+" missing penetration")
        if window is None or normalize_window(pen.iloc[0]["window"])!=window or strategy_window(reclaim.to_pydatetime())!=window:
            d["status"]="cross_or_outside_window"; continue
        if not reclaim<start: raise ValueError(eid+" chronology")
        side=int(c["sweep_direction"])
        if side not in (-1,1): raise ValueError(eid+" side")
        tf=int(c["ifvg_timeframe_minutes"])
        creator=_timeframe_bar(frames,tf,date,int(c["ifvg_created_index"]))
        inv=_timeframe_bar(frames,tf,date,int(c["ifvg_inverted_index"]))
        entry=float(c["inversion_close"])
        if creator["end"]>start or inv["end"]!=start or inv["close"]!=entry:
            raise ValueError(eid+" unreconciled bars")
        end=pd.Timestamp.combine(start.date(),WINDOWS[window][1]).tz_localize(NEW_YORK)
        path=minute[(minute.trading_date==date)&(minute.timestamp_local>=start)&(minute.timestamp_local<end)].sort_values("timestamp_local")
        if not pd.DatetimeIndex(path.timestamp_local).equals(pd.date_range(start,end-pd.Timedelta(minutes=1),freq="min")):
            d["status"]="incomplete_path"; continue
        bars=[Bar(r.timestamp_local.to_pydatetime(),r.open,r.high,r.low,r.close) for r in path.itertuples()]
        targets=[research_target(f,eid,start,entry,side,label) for f,label in ((t2,"2x2"),(t1,"1x1"))]
        row=dict(event_id=eid,sweep_group_id=f"{date}|{window}",trading_date=date,
                 is_primary_review_variant=True,sweep_and_ifvg_same_window=True,
                 direction="long" if side==1 else "short",ifvg_available_at_et=start.isoformat(),
                 next_minute_open_assumption=bars[0].open,
                 original_fvg_creation_bar_extreme_stop_proxy=creator["low" if side==1 else "high"],
                 ifvg_inversion_bar_extreme_stop_proxy=inv["low" if side==1 else "high"],
                 primary_target_price=c["candidate_target_price"],
                 nearest_2x2_target_price=targets[0]["price"] if targets[0] else float("nan"),
                 nearest_1x1_target_price=targets[1]["price"] if targets[1] else float("nan"))
        scenarios.extend(evaluate(row,bars))
    diagnostics=pd.DataFrame(diag)
    ids=select_first(diagnostics)
    diagnostics["selected"]=diagnostics.event_id.isin(ids)
    f=pd.DataFrame(scenarios)
    f["selected"]=f.event_id.isin(ids)
    f["priority_seen"]=f.event_id.isin(priority)
    policies=[]
    for (stop,target,cost),g in f[f.selected].groupby(["stop_proxy","target_proxy","cost_scenario"]):
        fills=g[g.status=="simulated_bracket_scenario_only"]
        new=fills[~fills.priority_seen]
        policies.append(dict(stop=stop,target=target,cost=cost,selected=len(g),filled=len(fills),
                             wins=int((fills.net_usd>0).sum()),net_usd=round(float(fills.net_usd.sum()),2),
                             nonpriority_filled=len(new),nonpriority_net_usd=round(float(new.net_usd.sum()),2),
                             worst_usd=round(float(fills.net_usd.min()),2) if len(fills) else None))
    summary=dict(status="exploratory_not_strategy_backtest",manifest_rows=len(candidates),
                 screening_counts=diagnostics.status.value_counts().to_dict(),selected_windows=len(ids),
                 scenario_rows=len(f),policies=policies,live_authorized=False,adjudicated=0,
                 limitations="Previously inspected sample, not independent OOS. Earliest eligible IFVG per window, exact ties skipped, no later substitution, no BE, one MNQ, frozen prior costs and stops/targets.")
    diagnostics.to_csv(str(OUT)+"_eligibility.csv",index=False)
    f.to_csv(str(OUT)+".csv",index=False)
    OUT.with_suffix(".json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()


