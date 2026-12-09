"""Manual evidence chronology for MNQ management; no broker or simulation."""
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from fede_b2026_execution_spec import exact_number,price_ticks
from fede_management_cost_review import compare_break_even_costs
from fede_2026_source_schedule import review_source_schedule,NY
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_2026_management_event_review_2026-12-08.json"
ORDER=("intermediate_touch","move_decision","amendment_request","amendment_acknowledged")
EVENTS=ORDER+("exit_fill",)

def clock(t):
    if not isinstance(t,datetime) or t.utcoffset() is None:
        raise ValueError("Aware event clock required")
    return t

def tick(v,name):
    if isinstance(v,bool):raise ValueError("Invalid price")
    return price_ticks(v,name)[1]

def evidence(event,cut):
    if not isinstance(event,dict) or set(event)!={"at","known_at","evidence_ref","price"}:
        raise ValueError("Invalid evidence shape")
    at,known=clock(event["at"]),clock(event["known_at"])
    if not at<=known<=cut:raise ValueError("Future or backdated evidence")
    if not isinstance(event["evidence_ref"],str) or not event["evidence_ref"].strip():
        raise ValueError("Missing evidence reference")
    return at,known,tick(event["price"],"event price")

def review(*,as_of,entry_fill,side,initial_stop,target,intermediate,contracts,commission_per_contract,
           modeled_exit_slippage_ticks,events):
    cut=clock(as_of)
    if type(side) is not int or side not in (-1,1):raise ValueError("Invalid side")
    if type(contracts) is not int or contracts<1:raise ValueError("Invalid contracts")
    ent,known,entry=evidence(entry_fill,cut)
    stop,goal,mid=(tick(x,n) for x,n in ((initial_stop,"initial stop"),(target,"target"),(intermediate,"intermediate")))
    if not side*(stop-entry)<0<side*(mid-entry)<side*(goal-entry):
        raise ValueError("Invalid bracket or intermediate reference")
    if isinstance(commission_per_contract,bool):raise ValueError("Invalid commission")
    fee=exact_number(commission_per_contract,"commission")
    if fee<0:raise ValueError("Negative commission")
    costs=compare_break_even_costs(actual_entry_fill=entry/4,side=side,round_trip_commission_usd=commission_per_contract,
      exit_slippage_ticks=modeled_exit_slippage_ticks,contracts=contracts)
    session=review_source_schedule(ent)
    if session["phase"]!="operating_window":raise ValueError("Entry outside source window")
    if set(events)-set(EVENTS):raise ValueError("Unknown event")
    parsed={k:evidence(v,cut) for k,v in events.items()}
    previous=ent; available=known; active=stop
    missing=False; stage="entry_reported"
    proposed=None
    for k in ORDER:
        if k not in parsed:
            missing=True
            continue
        if missing:raise ValueError("Missing earlier management event")
        at,known_at,px=parsed[k]
        if at<=previous or at<available:raise ValueError("Management order not causally established")
        # Distinct event times required conservatively; not a claim about broker sequencing.
        if k=="intermediate_touch":
            if side*(px-mid)<0:raise ValueError("Intermediate not reached")
        else:
            if not side*(px-stop)>0 or not side*(goal-px)>0:
                raise ValueError("Proposed stop outside protective bracket")
            if k=="move_decision":proposed=px
            elif px!=proposed:raise ValueError("Amendment price differs from decision")
            if k=="amendment_acknowledged":active=px
        previous,available=at,known_at
        stage=k
    modeled_net=None; supplied_fill_net=None
    if stage=="amendment_acknowledged":
        modeled_net=float((side*(active-entry)*Fraction(1,2)-fee-modeled_exit_slippage_ticks*Fraction(1,2))*contracts)
    if "exit_fill" in parsed:
        at,known_at,px=parsed["exit_fill"]
        # Exit may occur before a requested stop amendment is acknowledged.
        if at<=previous:raise ValueError("Exit order unresolved or management after exit")
        supplied_fill_net=float((side*(px-entry)*Fraction(1,2)-fee)*contracts)
        stage="exit_fill_reported"
    return {"status":stage,"acknowledged_stop_reference":active/4,"stop_change_acknowledged":"amendment_acknowledged" in parsed,
      "modeled_net_at_acknowledged_stop_usd":modeled_net,"net_from_supplied_full_exit_fill_usd":supplied_fill_net,
      "nominal_entry_stop_modeled_net_usd":costs["nominal_entry_stop_net_usd"],
      "minimum_cost_covering_offset_ticks":costs["minimum_favorable_offset_ticks"],
      "theoretical_cost_covering_reference":costs["theoretical_cost_covering_reference"],
      "manual_evidence_not_authenticated":True,"same_clock_order_requires_external_sequence":True,
      "full_position_only":True,"gap_or_fill_guarantee":False,"source_stop_destination_confirmed":False,
      "stop_amendment_authorized":False,"execution_authorized":False,"trade_signal":False,"backtest_trade":False}

def build():
    p=ROOT/"reports/fede_2026_m2_poi_target_crosscheck_2026-12-08.json"
    r=json.loads(p.read_text(encoding="utf-8"))
    for sym in ("NQ","MNQ"):
        x=r["symbols"][sym]
        if x["intermediate"]["first_hit_after_decision"]!="09:48" or x["target"]["first_hit_after_decision"]!="09:49" or r["source_execution_verified"]:
            raise ValueError("Source example changed; review required")
    return {"source_id":"IzV6U0RjU7k","example":"M2 2026-08-19","input_sha256":sha256(p.read_bytes()).hexdigest(),
      "observed_reference_clocks":{"intermediate_bar_start":"09:48","intermediate_available":"09:49","final_bar_start":"09:49","final_available":"09:50"},
      "source_video_management_range":"17:51-18:24","source_tool_edit":"18:20",
      "manual_actual_events":{k:None for k in ("entry_fill",*EVENTS)},
      "source_broker_records_available":False,"actual_event_review_status":"blocked_missing_entry_fill_and_order_evidence",
      "partial_schedule_confirmed":False,"source_stop_destination_confirmed":False,"signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
