"""Historical Day17/19 manual review tools; no source rule or execution promotion."""
from fractions import Fraction
from hashlib import sha256
from datetime import datetime
import json
from fede_b2026_execution_spec import exact_number
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_day17_19_execution_review_2026-12-09.json"
DOCS=ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede"
STOP_KINDS=("relevant_swing","ifvg_creator_candle_extreme","poi_boundary")

def clock(t):
    if not isinstance(t,datetime) or t.utcoffset() is None:
        raise ValueError("Aware timestamp required")
    return t

def ticks(value):
    n=exact_number(value,"MNQ price")*4
    if n<=0 or n.denominator!=1:raise ValueError("Positive exact MNQ tick price required")
    return int(n)

def fee(value):
    n=exact_number(value,"supplied commission")
    if n<0:raise ValueError("Negative commission")
    return n

def quantity(n):
    if type(n) is not int or n<=0:raise ValueError("Positive integer contracts required")
    return n

def reference(r,cut):
    if set(r)!={"price","available_at","evidence_ref"} or clock(r["available_at"])>cut:
        raise ValueError("Missing or future reference")
    if not isinstance(r["evidence_ref"],str) or not r["evidence_ref"].strip():
        raise ValueError("Missing evidence reference")
    return ticks(r["price"])

def review_invalidation(*,decision,side,entry_reference,stop_kind,stop_reference,stop_price,buffer_ticks,target_reference):
    cut=clock(decision)
    if type(side) is not int or side not in (-1,1) or stop_kind not in STOP_KINDS:
        raise ValueError("Invalid side or reference kind")
    if type(buffer_ticks) is not int or buffer_ticks<1:
        raise ValueError("Explicit positive research buffer required")
    entry,anchor,stop,target=ticks(entry_reference),reference(stop_reference,cut),ticks(stop_price),reference(target_reference,cut)
    if side*(entry-anchor)<=0 or side*(anchor-stop)!=buffer_ticks or side*(target-entry)<=0:
        raise ValueError("Invalid structural bracket")
    return {"stop_kind":stop_kind,"buffer_ticks":buffer_ticks,
      "stop_distance_ticks":side*(entry-stop),"target_distance_ticks":side*(target-entry),
      "gross_reward_to_risk":float(Fraction(side*(target-entry),side*(entry-stop))),
      "historical_reference_geometry_only":True,"selection_verified":False,
      "minimum_rr_source_confirmed":False,"execution_authorized":False}

def fill(r,cut):
    if set(r)!={"at","known_at","evidence_ref","price","contracts","commission_usd"}:
        raise ValueError("Invalid fill shape")
    at,known=clock(r["at"]),clock(r["known_at"])
    if not at<=known<=cut or not isinstance(r["evidence_ref"],str) or not r["evidence_ref"].strip():
        raise ValueError("Invalid fill evidence")
    return at,known,ticks(r["price"]),quantity(r["contracts"]),fee(r["commission_usd"])

def review_fills(*,as_of,side,order,entry_fill,exit_fills):
    """One supplied full entry fill, zero or more distinct actual exit fills.
    Fees are total USD per fill, not per-contract or round-trip estimates.
    No inference of execution from market touches, no broker authentication.
    """
    cut=clock(as_of)
    if type(side) is not int or side not in (-1,1):raise ValueError("Invalid side")
    if set(order)!={"type","requested_at","limit_price","contracts","evidence_ref"}:
        raise ValueError("Invalid order shape")
    req=clock(order["requested_at"])
    if req>cut or not isinstance(order["evidence_ref"],str) or not order["evidence_ref"].strip():
        raise ValueError("Invalid order evidence")
    typ=order["type"];n=quantity(order["contracts"])
    if typ=="market" and order["limit_price"] is None:limit=None
    elif typ=="limit" and order["limit_price"] is not None:limit=ticks(order["limit_price"])
    else:raise ValueError("Invalid order type/limit price")
    at,known,entry,qty,entry_fee=fill(entry_fill,cut)
    if at<=req or qty!=n:raise ValueError("Entry chronology or quantity unsupported")
    if limit is not None and side*(entry-limit)>0:raise ValueError("Fill violates limit price")
    remaining=qty;gross=Fraction(0);exit_fees=Fraction(0);previous=at
    detail=[]
    for r in exit_fills:
        at,known,px,num,commission=fill(r,cut)
        if at<=previous or num>remaining:raise ValueError("Unresolved fill order or excess exit quantity")
        previous=at;remaining-=num
        g=side*(px-entry)*Fraction(num,2)
        gross+=g;exit_fees+=commission
        allocated=entry_fee*Fraction(num,qty)
        detail.append({"closed_contracts":num,"remaining_contracts":remaining,
          "gross_usd":float(g),"allocated_entry_fee_usd":float(allocated),
          "exit_fee_usd":float(commission),"net_closed_lot_usd":float(g-allocated-commission),
          "exact_amounts":{"gross_usd":str(g),"allocated_entry_fee_usd":str(allocated),
              "exit_fee_usd":str(commission),"net_closed_lot_usd":str(g-allocated-commission)}})
    closed=qty-remaining;allocated=entry_fee*Fraction(closed,qty)
    return {"status":"closed_supplied_position" if not remaining else "open_supplied_position",
      "entry_order_type":typ,"entry_contracts":qty,"closed_contracts":closed,"remaining_contracts":remaining,
      "closed_gross_usd":float(gross),"paid_fees_usd":float(entry_fee+exit_fees),
      "closed_allocated_fee_usd":float(allocated+exit_fees),"closed_net_usd":float(gross-allocated-exit_fees),
      "unallocated_entry_fee_usd":float(entry_fee-allocated),"closed_gross_less_all_paid_fees_usd":float(gross-entry_fee-exit_fees),
      "exact_amounts":{"closed_gross_usd":str(gross),"paid_fees_usd":str(entry_fee+exit_fees),
        "closed_allocated_fee_usd":str(allocated+exit_fees),"closed_net_usd":str(gross-allocated-exit_fees),
        "unallocated_entry_fee_usd":str(entry_fee-allocated),
        "closed_gross_less_all_paid_fees_usd":str(gross-entry_fee-exit_fees)},
      "exit_rows":detail,"unrealized_pnl_computed":False,"supplied_fills_not_authenticated":True,
      "partial_schedule_source_confirmed":False,"execution_authorized":False,"backtest_trade":False}

def build():
    names=("Fede_Day17_Stop_Loss_Take_Profit_Source_Review_v2_2026-12-07.md",
           "Fede_Day19_Risk_Calculation_Entry_Types_Source_Review_v2_2026-12-07.md",
           "Fede_Management_Cost_Contract_Reconciliation_v1_2026-12-08.md")
    tools=("fede_b2026_execution_spec.py","fede_b2026_bracket_replay.py","fede_management_cost_review.py",
           "fede_2026_management_event_review.py","fede_day17_19_execution_review.py")
    return {"source_version":"HISTORICAL_2025_ONLY","source_ids":["nDY8aNVU0mA","-FO1uJdtWPU"],
      "input_hashes":{n:sha256((DOCS/n).read_bytes()).hexdigest() for n in names},
      "tool_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in tools},
      "coverage":[
        {"concept":"structural SL: swing/IFVG creator/POI boundary","status":"manual_geometry_implemented","gap":"visual selection and buffer"},
        {"concept":"TP at relevant liquidity","status":"manual_geometry_implemented","gap":"ranking and quality threshold"},
        {"concept":"MNQ monetary sizing","status":"existing_exact_budget_floor","gap":"account risk base, contract/broker verification"},
        {"concept":"market and limit entry","status":"supplied_order_fill_review_implemented","gap":"actual order lifecycle and source confirmation"},
        {"concept":"partial exits","status":"supplied_full_entry_partial_exit_accounting_implemented","gap":"source selection, allocation, partial entry, stop quantity synchronization"},
        {"concept":"break-even","status":"existing_manual_event_review_and_cost_arithmetic","gap":"source trigger/destination and multiple amendments"},
        {"concept":"Forex lots and MetaTrader Position Sizer Calculator","status":"historical_source_documented","gap":"publisher/version, cross-currency sizing not implemented"},
        {"concept":"TradingView position measurement","status":"risk_geometry_functional_coverage","gap":"exact historical tool identity and full UI parity"}],
      "source_chart_visual_adjudication_complete":False,"source_2026_rule_promoted":False,
      "signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
