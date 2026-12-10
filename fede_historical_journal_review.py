"""Local historical journal schema; supplied records only, never trade creation."""
from datetime import date,datetime
from fractions import Fraction
from hashlib import sha256
import json
from fede_day28_pre_sweep_review import clock
from fede_day17_19_execution_review import review_fills,ticks,fee
from fede_b2026_execution_spec import exact_number
from fede_2026_source_schedule import NY
from fede_protected_swing_source_protocol import build_protocol
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_historical_journal_and_checklist_review_2026-12-09.json"
DAY_FIELDS=("daily_bias","htf_context","confluences","analysis_notes","emotional_state",
            "mistake_tags","correction_notes","ideal_trade_review","before_chart_refs","after_chart_refs")
LIST_FIELDS=("confluences","mistake_tags","before_chart_refs","after_chart_refs")
TRADE_FIELDS=("trade_id","side","order","entry_fill","exit_fills","planned_risk_usd",
              "setup_rating","analysis_notes","stop_reference","target_reference","management_notes")

def optional_text(value):
    if value is not None and (not isinstance(value,str) or not value.strip()):
        raise ValueError("Text must be nonblank or null")
    return value

def unique_texts(value):
    if value is None:return None
    if not isinstance(value,list) or any(not isinstance(v,str) or not v.strip() for v in value):
        raise ValueError("Expected text list or null")
    if len(set(value))!=len(value):raise ValueError("Duplicate list item")
    return list(value)

def review_day(*,day,session,as_of,status,reason,context,trades,evidence_ref):
    """NY entry date is a journal grouping convention, not a trading-session rule.

    status is an explicit supplied assessment, not inferred from missing fills.
    Unknown fields stay null. No broker authentication or external submission.
    """
    if type(day) is not date:raise ValueError("Civil date required")
    cut=clock(as_of)
    if day>cut.astimezone(NY).date():raise ValueError("Future journal date")
    if not optional_text(session) or not optional_text(evidence_ref):raise ValueError("Session and evidence required")
    if status not in ("unresolved","no_trade_reported","trades_reported"):raise ValueError("Invalid status")
    if not isinstance(trades,list):raise ValueError("Trade list required")
    if (status=="trades_reported")!=bool(trades):raise ValueError("Status and supplied trades inconsistent")
    optional_text(reason)
    if status=="no_trade_reported" and not reason:raise ValueError("No-trade reason required")
    if set(context)-set(DAY_FIELDS):raise ValueError("Unknown daily field")
    fields={k:(unique_texts(context.get(k)) if k in LIST_FIELDS else optional_text(context.get(k))) for k in DAY_FIELDS}
    if fields["daily_bias"] not in (None,"bullish","bearish","neutral","unclear"):raise ValueError("Invalid bias")
    out=[];seen=set()
    for t in trades:
        if set(t)!=set(TRADE_FIELDS):raise ValueError("Exact trade shape required")
        ident=optional_text(t["trade_id"])
        if not ident or ident in seen:raise ValueError("Missing or duplicate trade ID")
        seen.add(ident)
        entry=clock(t["entry_fill"]["at"])
        if entry.astimezone(NY).date()!=day:raise ValueError("Entry outside selected NY date")
        exits=t["exit_fills"]
        if not isinstance(exits,list):raise ValueError("Exit list required")
        fills=review_fills(as_of=cut,side=t["side"],order=t["order"],entry_fill=t["entry_fill"],exit_fills=exits)
        risk=None if t["planned_risk_usd"] is None else exact_number(t["planned_risk_usd"],"supplied planned risk")
        if risk is not None and risk<=0:raise ValueError("Positive planned risk required")
        # Reuse validated MNQ fill contract. Exact arithmetic over supplied fills.
        e=ticks(t["entry_fill"]["price"]);qty=fills["entry_contracts"]
        gross=sum((Fraction(t["side"]*(ticks(x["price"])-e)*x["contracts"],2) for x in exits),Fraction(0))
        costs=fee(t["entry_fill"]["commission_usd"])*Fraction(fills["closed_contracts"],qty)+sum((fee(x["commission_usd"]) for x in exits),Fraction(0))
        net=gross-costs
        full=not fills["remaining_contracts"]
        rr=None if risk is None or not full else float(net/risk)
        def fill_record(x):
            return {"at":clock(x["at"]).isoformat(),"known_at":clock(x["known_at"]).isoformat(),
                    "price":ticks(x["price"])/4,"contracts":x["contracts"],
                    "commission_usd":str(fee(x["commission_usd"])),"evidence_ref":x["evidence_ref"]}
        order=t["order"]
        out.append({"trade_id":ident,"symbol":"MNQ","side":t["side"],"entry_at":entry.isoformat(),
          "entry_order":{"type":order["type"],"requested_at":clock(order["requested_at"]).isoformat(),
             "limit_price":ticks(order["limit_price"])/4 if order["limit_price"] is not None else None,
             "contracts":order["contracts"],"evidence_ref":order["evidence_ref"]},
          "entry_fill":fill_record(t["entry_fill"]),"exit_fills":[fill_record(x) for x in exits],
          "last_exit_at":clock(exits[-1]["at"]).isoformat() if exits else None,
          "final_exit_at":clock(exits[-1]["at"]).isoformat() if full else None,
          "entry_contracts":qty,"remaining_contracts":fills["remaining_contracts"],
          "closed_contract_weighted_points":float(gross/2),"closed_gross_usd":float(gross),
          "closed_allocated_cost_usd":float(costs),"closed_net_usd":float(net),
          "paid_fees_usd":fills["paid_fees_usd"],"unallocated_entry_fee_usd":fills["unallocated_entry_fee_usd"],
          "planned_risk_usd":float(risk) if risk is not None else None,
          "realized_net_R_on_supplied_initial_risk":rr,
          "setup_rating":optional_text(t["setup_rating"]),"analysis_notes":optional_text(t["analysis_notes"]),
          "stop_reference":optional_text(t["stop_reference"]),"target_reference":optional_text(t["target_reference"]),
          "management_notes":optional_text(t["management_notes"]),"fills_authenticated":False})
    return {"journal_date_ny":day.isoformat(),"session":session,"as_of":cut.isoformat(),"reported_status":status,
      "reason":reason,"evidence_ref":evidence_ref,"context":fields,"supplied_trade_reviews":out,
      "complete_day_verified":False,"no_trade_independently_verified":False,
      "tradepath_submission":False,"execution_authorized":False}

def build():
    old=build_protocol()
    p=ROOT/"reports/fede_2025_checklist_protected_low_visual_reconciliation_2026-12-09.json"
    src=json.loads(p.read_text(encoding="utf-8"))
    if not src["positive"]["protected_label_explicitly_linked_to_sweep_in_recap"] or not src["negative"]["short_position_overlay_visible"]:
        raise ValueError("Historical evidence changed")
    d=ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede"
    inputs=(p,d/"Fede_Day33_Journal_Source_Review_v1_2026-12-07.md",
      ROOT/"fede_day17_19_execution_review.py",ROOT/"fede_b2026_review_schema.py",
      ROOT/"fede_b2026_review_console.py",ROOT/"fede_2026_model_review_contract.py",
      d/"fede_2026_risk_guard.py",ROOT/"fede_protected_swing_source_protocol.py")
    return {"input_hashes":{x.name:sha256(x.read_bytes()).hexdigest() for x in inputs},
      "source_ids":["1lyqcNHUeo8","4lS0aS8TIG0"],"historical_protocol_addendum":{
        "protected_low_label_linked_to_sweep":True,"full_setup_separate":True,
        "sweep_alone_sufficient_confirmed":False,"negative_case_hypothetical_buy_in_short_context":True,
        "four_items":src["checklist"]["four_items_visible"],
        "observed_additional_item":"DOL (day objective)","universal_five_step_rule_confirmed":False,
        "symmetric_protection_confirmed":False,"protected_lifecycle_confirmed":False,
        "pending_worksheet_rows":old["manual_review"]["pending_rows"],
        "populated_manual_fields":old["manual_review"]["populated_manual_fields"]},
      "tool":"TradePath","external_integration":False,
      "coverage":[
       {"field":"analysis notes","existing":"manual review console reviewer_notes","new":"day and trade notes"},
       {"field":"realized RR","existing":"gross bracket RR and supplied fill net separately","new":"closed MNQ net / supplied initial risk only"},
       {"field":"entry and exit times","existing":"supplied fill review","new":"aware entry, last exit and final exit"},
       {"field":"points and costs","existing":"MNQ tick/fee accounting","new":"contract-weighted closed points and allocated costs"},
       {"field":"mistake tags","existing":"no dedicated field found in reviewed modules","new":"optional supplied list"},
       {"field":"emotional state","existing":"no dedicated field found in reviewed modules","new":"optional supplied text"},
       {"field":"setup rating","existing":"reviewer confidence is not setup rating","new":"optional supplied text; no automatic score"},
       {"field":"submit","existing":"offline adjudication console, not journal submission","new":"validated record only; no persistence/UI/vendor submission"}],
      "day33_extension":"no-trade reason, HTF, bias, confluences, chart references, ideal-trade and correction notes",
      "limitations":["MNQ one full entry fill and distinct exit clocks only","no broker authentication",
        "no durable journal storage or UI yet","no automatic grading or performance claims","Day33 original visual template pending"],
      "source_2026_rule_confirmed":False,"signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
