"""Fede B-2026 manual execution specification and MNQ sizing gate.

Never infers adjudications, prices, fills, break-even triggers or profitability.
"""
from __future__ import annotations
import argparse, csv, json
from datetime import datetime, timedelta
from math import floor, isfinite
from pathlib import Path
from fede_2026_rules import strategy_window

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "reports/fede_liquidity_cycle_review_queue/fede_liquidity_cycle_adjudication_template_423.csv"
OUTPUT = ROOT / "reports/fede_b2026_execution_template_423.csv"
TICK, USD_TICK = 0.25, 0.50
WINDOWS = {"asia_0800_0930":"asia", "ny_am_0930_1100":"ny_am"}
ENTRY_MODES = {"inversion_close", "retest", "next_bar_open_assumption"}
STOP_REFS = {"ifvg_creator_candle_extreme", "relevant_swing"}
TARGET_REFS = {"PDH","PDL","PWH","PWL","Asia_High","Asia_Low","London_High","London_Low","Session_Pivot","Other"}
BE_MODES = {"disabled", "first_intermediate_swing_manual"}
BASE = ["event_id","candidate_timestamp","review_status","opportunity_model","trade_direction","risk_percent","target_type_verified","source_entry_trigger","source_stop_reference","source_break_even_rule","source_take_profit_rule","source_video_timestamp","reviewer_notes"]
EXEC = ["entry_mode","entry_timestamp","entry_price","stop_reference","stop_price","target_reference","target_price","break_even_mode","break_even_trigger_timestamp","break_even_trigger_price","account_equity_usd","commission_round_trip_usd","slippage_ticks_per_side","execution_status"]
FIELDS = BASE + EXEC

def number(v, name, positive=False):
    try: x=float(v)
    except (TypeError,ValueError) as e: raise ValueError(f"{name} must be numeric") from e
    if not isfinite(x) or (positive and x<=0): raise ValueError(f"{name} must be finite"+(" and positive" if positive else ""))
    return x

def timestamp(v,name):
    try: t=datetime.fromisoformat(v)
    except (TypeError,ValueError) as e: raise ValueError(f"{name} must be ISO-8601") from e
    if t.tzinfo is None or t.second or t.microsecond: raise ValueError(f"{name} must be timezone-aware and minute-aligned")
    return t

def price_ticks(v,name):
    p=number(v,name,True); n=round(p/TICK)
    if abs(n*TICK-p)>1e-8: raise ValueError(f"{name} is not aligned to the {TICK} MNQ tick")
    return p,n

def size_mnq(entry,stop,equity,risk_pct,commission,slip_ticks):
    _,e=price_ticks(entry,"entry_price"); _,s=price_ticks(stop,"stop_price")
    equity=number(equity,"account_equity_usd",True); risk_pct=number(risk_pct,"risk_percent",True)
    if not .5<=risk_pct<=.7: raise ValueError("risk_percent must be between 0.5 and 0.7")
    commission=number(commission,"commission_round_trip_usd")
    if commission<0: raise ValueError("commission cannot be negative")
    if type(slip_ticks) is not int or slip_ticks<0: raise ValueError("slippage_ticks_per_side must be a nonnegative integer")
    distance=abs(e-s)
    if not distance: raise ValueError("entry and stop cannot be equal")
    budget=equity*risk_pct/100
    stop_cost=distance*USD_TICK
    slip_cost=2*slip_ticks*USD_TICK
    per_contract=stop_cost+slip_cost+commission
    contracts=floor((budget+1e-10)/per_contract)
    return {"risk_budget_usd":round(budget,2),"stop_distance_ticks":distance,"stop_distance_points":round(distance*TICK,2),"stop_loss_before_costs_usd":round(stop_cost,2),"round_trip_slippage_usd":round(slip_cost,2),"commission_round_trip_usd":round(commission,2),"estimated_risk_per_contract_usd":round(per_contract,2),"contracts":contracts,"estimated_total_risk_usd":round(contracts*per_contract,2),"unused_risk_budget_usd":round(max(0,budget-contracts*per_contract),2)}

def validate_execution_row(r):
    try:
        if r.get("review_status","").strip()!="adjudicated_valid": raise ValueError("only adjudicated_valid cases can receive an execution spec")
        model=r.get("opportunity_model","").strip()
        if model not in {"manipulation","continuation"}: raise ValueError("pullback/unknown model remains blocked by the source definition")
        direction=r.get("trade_direction","").strip()
        if direction not in {"long","short"}: raise ValueError("trade_direction must be long or short")
        side=1 if direction=="long" else -1
        parts=r.get("event_id","").split("|")
        if len(parts)<2 or parts[1] not in WINDOWS: raise ValueError("event_id must include date and known strategy window")
        window=WINDOWS[parts[1]]
        candidate=timestamp(r.get("candidate_timestamp",""),"candidate_timestamp")
        entry_time=timestamp(r.get("entry_timestamp",""),"entry_timestamp")
        if candidate.date().isoformat()!=parts[0] or strategy_window(candidate)!=window: raise ValueError("candidate timestamp/date/window mismatch")
        if entry_time.date()!=candidate.date() or strategy_window(entry_time)!=window: raise ValueError("entry must remain inside the same session window")
        mode=r.get("entry_mode","").strip()
        if mode not in ENTRY_MODES: raise ValueError(f"entry_mode must be one of {sorted(ENTRY_MODES)}")
        if mode=="inversion_close" and entry_time!=candidate: raise ValueError("inversion_close timestamp must equal IFVG availability")
        if mode=="next_bar_open_assumption" and entry_time!=candidate+timedelta(minutes=1): raise ValueError("next_bar_open_assumption must use the immediately following minute")
        if mode=="retest" and entry_time<=candidate: raise ValueError("retest must occur after IFVG availability")
        entry,et=price_ticks(r.get("entry_price",""),"entry_price")
        stop,st=price_ticks(r.get("stop_price",""),"stop_price")
        _,tt=price_ticks(r.get("target_price",""),"target_price")
        if (et-st)*side<=0: raise ValueError("stop is not beyond entry in the adverse direction")
        if (tt-et)*side<=0: raise ValueError("target is not beyond entry in the favorable direction")
        if r.get("stop_reference","").strip() not in STOP_REFS: raise ValueError("stop_reference must identify IFVG creator candle extreme or relevant swing")
        target_ref=r.get("target_reference","").strip()
        if target_ref not in TARGET_REFS or r.get("target_type_verified","").strip()!=target_ref: raise ValueError("numeric target reference must match the adjudicated liquidity target type")
        be=r.get("break_even_mode","").strip()
        if be not in BE_MODES: raise ValueError("break_even_mode must be disabled or first_intermediate_swing_manual")
        be_time=r.get("break_even_trigger_timestamp","").strip(); be_price=r.get("break_even_trigger_price","").strip()
        if be=="disabled":
            if be_time or be_price: raise ValueError("disabled break-even cannot contain a trigger")
        else:
            if not be_time or not be_price: raise ValueError("manual break-even requires trigger timestamp and price")
            bt=timestamp(be_time,"break_even_trigger_timestamp"); _,bp=price_ticks(be_price,"break_even_trigger_price")
            if bt<=entry_time or strategy_window(bt)!=window: raise ValueError("break-even trigger must occur after entry in the same window")
            if not min(et,tt)<bp<max(et,tt): raise ValueError("break-even trigger must lie between entry and target")
        risk=number(r.get("risk_percent",""),"risk_percent",True)
        if not .5<=risk<=.7: raise ValueError("risk_percent must be between 0.5 and 0.7")
        equity=number(r.get("account_equity_usd",""),"account_equity_usd",True)
        commission=number(r.get("commission_round_trip_usd",""),"commission_round_trip_usd")
        slip_raw=r.get("slippage_ticks_per_side","").strip()
        if not slip_raw.isdigit(): raise ValueError("slippage_ticks_per_side must be explicit nonnegative integer ticks")
        if commission<0: raise ValueError("commission cannot be negative")
        if not r.get("source_video_timestamp","").strip() or not r.get("reviewer_notes","").strip(): raise ValueError("source timestamp and reviewer notes are required")
        if not r.get("source_stop_reference","").strip() or not r.get("source_take_profit_rule","").strip(): raise ValueError("adjudicated stop and take-profit evidence must be retained")
        sizing=size_mnq(entry,stop,equity,risk,commission,int(slip_raw))
        if sizing["contracts"]<1: raise ValueError("risk budget is insufficient for one MNQ contract after costs")
        return {"status":"spec_validated_for_scenario_replay","event_id":r["event_id"],"entry_mode_classification":"research_assumption_not_source_rule" if mode=="next_bar_open_assumption" else "source_described_entry_type_requires_case_evidence","break_even_classification":"no_break_even_scenario" if be=="disabled" else "manual_intermediate_swing_scenario_not_universal_source_rule","max_trades_per_session":1,"sizing":sizing,"historical_replay_executed":False}
    except (TypeError,ValueError) as e:
        return {"status":"blocked_invalid_execution_spec","event_id":r.get("event_id",""),"errors":[str(e)],"historical_replay_executed":False}

def generate_template(source=SOURCE,output=OUTPUT):
    with source.open("r",encoding="utf-8-sig",newline="") as f: source_rows=list(csv.DictReader(f))
    if not source_rows: raise ValueError(f"empty source review file: {source}")
    output.parent.mkdir(parents=True,exist_ok=True); rows=[]
    for src in source_rows:
        row={k:src.get(k,"") for k in BASE}
        row.update({"source_entry_trigger":src.get("entry_trigger",""),"source_stop_reference":src.get("stop_reference",""),"source_break_even_rule":src.get("break_even_rule",""),"source_take_profit_rule":src.get("take_profit_rule","")})
        status=(src.get("review_status") or "pending").strip(); row["review_status"]=status
        row["execution_status"]="not_applicable" if status=="adjudicated_invalid" else ("pending_manual_execution_spec" if status=="adjudicated_valid" else "blocked_review_pending")
        for k in EXEC: row.setdefault(k,"")
        rows.append(row)
    with output.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    counts={}
    for row in rows: counts[row["execution_status"]]=counts.get(row["execution_status"],0)+1
    return {"status":"template_generated","source_rows":len(rows),"output":str(output),"status_counts":counts,"numeric_prices_or_costs_invented":False,"historical_replay_executed":False}

def validate_rows(rows):
    errors=[]; ready=[]; groups={}
    ids=[r.get("event_id","") for r in rows]
    if len(ids)!=len(set(ids)): errors.append("duplicate event_id values")
    for row in rows:
        if row.get("execution_status","").strip()!="ready_for_scenario_replay": continue
        result=validate_execution_row(row)
        if result["status"]!="spec_validated_for_scenario_replay":
            errors.extend(f'{row.get("event_id","")}: {e}' for e in result["errors"]); continue
        ready.append(result); p=row["event_id"].split("|"); groups.setdefault((p[0],p[1]),[]).append(row["event_id"])
    for group,ids in groups.items():
        if len(ids)>1: errors.append(f"{group}: one-trade-per-session limit exceeded: {ids}")
    return {"status":"invalid" if errors else ("pass" if ready else "not_started"),"rows":len(rows),"ready_specs":len(ready),"blocked_or_pending":len(rows)-len(ready),"valid_specs":ready,"errors":errors,"historical_replay_executed":False,"live_trading_authorized":False}

def cost_sensitivity(row,commissions,slippage_ticks):
    """Recalculate sizing only for explicitly supplied commission/slippage values."""
    if not commissions or not slippage_ticks: raise ValueError("explicit commission and slippage scenario lists are required")
    return [{"commission_round_trip_usd":fee,"slippage_ticks_per_side":slip,**size_mnq(float(row["entry_price"]),float(row["stop_price"]),float(row["account_equity_usd"]),float(row["risk_percent"]),fee,slip)} for fee in commissions for slip in slippage_ticks]

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--source",type=Path,default=SOURCE); p.add_argument("--output",type=Path,default=OUTPUT); p.add_argument("--validate",type=Path)
    a=p.parse_args(argv)
    if a.validate:
        with a.validate.open("r",encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
        result=validate_rows(rows); print(json.dumps(result,indent=2,ensure_ascii=False)); return 0 if result["status"]=="pass" else 1
    result=generate_template(a.source,a.output); print(json.dumps(result,indent=2,ensure_ascii=False)); return 0

if __name__=="__main__": raise SystemExit(main())

