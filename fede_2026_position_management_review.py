"""Join supplied MNQ fills and optional stop amendment chronology; research only."""
from hashlib import sha256
import json
from datetime import timezone
from fede_day17_19_execution_review import review_fills,fill,ticks,clock
from fede_2026_management_event_review import review as review_management,ORDER,evidence
from fede_2026_source_schedule import review_source_schedule
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_2026_position_management_review_2026-12-10.json"

def utc(t):return clock(t).astimezone(timezone.utc)

def review(*,as_of,side,order,entry_fill,exit_fills,plan,events):
    """One supplied full entry and distinct exit fills, one optional stop change.

    Plan references and availability are supplied, not inferred from drawings.
    No broker acknowledgement of stop quantity or actual protection inferred.
    """
    cut=utc(as_of)
    if not isinstance(plan,dict) or set(plan)!={"initial_stop","final_target","intermediate","known_at","evidence_ref"}:
        raise ValueError("Exact declared management plan required")
    if not isinstance(plan["evidence_ref"],str) or not plan["evidence_ref"].strip():
        raise ValueError("Plan provenance required")
    ent,entry_known,entry,qty,entry_fee=fill(entry_fill,cut)
    ent,entry_known=utc(ent),utc(entry_known)
    if utc(plan["known_at"])>ent:raise ValueError("Plan not available by entry")
    if review_source_schedule(ent)["phase"]!="operating_window":raise ValueError("Entry outside source window")
    if type(side) is not int or side not in (-1,1):raise ValueError("Invalid side")
    stop,goal=ticks(plan["initial_stop"]),ticks(plan["final_target"])
    mid=None if plan["intermediate"] is None else ticks(plan["intermediate"])
    if not side*(stop-entry)<0<side*(goal-entry):raise ValueError("Invalid initial bracket")
    if mid is not None and not 0<side*(mid-entry)<side*(goal-entry):raise ValueError("Invalid intermediate")
    if not isinstance(events,dict) or set(events)-set(ORDER):raise ValueError("Unknown management event")
    if events and mid is None:raise ValueError("Management requires explicit intermediate")
    # Reuse exact supplied-fill accounting; normalize clocks to UTC to avoid
    # wall-clock comparisons during DST. No order or fill is created.
    def norm(row,keys):
        return {**row,**{k:utc(row[k]) for k in keys}}
    entry_fill=norm(entry_fill,("at","known_at"))
    exit_fills=[norm(x,("at","known_at")) for x in exit_fills]
    order=norm(order,("requested_at",))
    events={k:norm(v,("at","known_at")) for k,v in events.items()}
    accounting=review_fills(as_of=cut,side=side,order=order,entry_fill=entry_fill,exit_fills=exit_fills)
    # Existing management contract checks chronology, references and price
    # agreement; its hypothetical full-size cost outputs are NOT carried over.
    management=None
    if mid is not None:
        management=review_management(as_of=cut,side=side,
            entry_fill={k:entry_fill[k] for k in ("at","known_at","price","evidence_ref")},
            initial_stop=plan["initial_stop"],target=plan["final_target"],intermediate=plan["intermediate"],
            contracts=qty,commission_per_contract=0,modeled_exit_slippage_ticks=0,events=events)
    exits=[fill(x,cut) for x in exit_fills]
    timeline=[]
    for k in ORDER:
        if k not in events:continue
        at,known,px=evidence(events[k],cut)
        if any(x[0]==at for x in exits):raise ValueError("Same-clock exit/management order unresolved")
        prior=[x for x in exits if x[0]<at]
        remaining=qty-sum(x[3] for x in prior)
        if remaining<=0:raise ValueError("Management after full exit")
        if any(x[1]>at for x in prior):raise ValueError("Prior exit quantity not known at management event")
        timeline.append({"kind":k,"at":at.isoformat(),"known_at":known.isoformat(),
            "price_ticks":px,"remaining_reported_contracts":remaining,"evidence_ref":events[k]["evidence_ref"]})
    remaining=accounting["remaining_contracts"]
    ack=bool(management and management["stop_change_acknowledged"])
    last_stop=ticks(management["acknowledged_stop_reference"]) if management else stop
    return {"status":accounting["status"],"entry_session":review_source_schedule(ent)["source_window"],
       "declared_plan":{"initial_stop_ticks":stop,"final_target_ticks":goal,"intermediate_ticks":mid,
          "known_at":utc(plan["known_at"]).isoformat(),"evidence_ref":plan["evidence_ref"]},
       "management_timeline":timeline,"last_reported_stop_reference_ticks":last_stop,
       "open_position_stop_reference_ticks":last_stop if remaining else None,
       "stop_change_reported_acknowledged":ack,
       "reported_remaining_contracts":remaining,"broker_protected_contracts":None,
       "fill_accounting":accounting,"management_optional":True,
       "source_requires_move_at_intermediate":None,"source_stop_destination_confirmed":False,
       "source_partial_schedule_confirmed":False,"source_breakeven_cost_rule_confirmed":False,
       "source_order_quantity_authenticated":False,"gap_or_fill_guarantee":False,
       "execution_authorized":False,"stop_amendment_authorized":False,"trade_signal":False,"backtest_trade":False}

def build():
    names=("FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md",
       "reports/fede_2026_management_event_review_2026-12-08.json",
       "reports/fede_2026_m1_m2_joint_geometry_2026-12-10.json",
       "fede_2026_management_event_review.py","fede_day17_19_execution_review.py")
    prior=json.loads((ROOT/names[1]).read_text(encoding="utf-8"))
    assert all(x is None for x in prior["manual_actual_events"].values())
    return {"source_id":"IzV6U0RjU7k","source_passages":{"17:51-18:07":"Habitual intermediate-reference stop move, not universal mandatory move or exact price.",
       "15:11":"Illustrative possible added contract and adjusted stop, not confirmed scale-in schedule.",
       "20:05":"0.5-0.7 percent per trade and one daily or one per session plan; no partial schedule specified."},
       "input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},
       "management_optional":True,"actual_event_inputs":prior["manual_actual_events"],
       "source_partial_schedule_confirmed":False,"source_stop_destination_confirmed":False,
       "supported":"one full MNQ entry, supplied distinct partial/full exits, one optional stop amendment",
       "source_rules_promoted":0,"actual_trades_inferred":0,"execution_authorized":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
