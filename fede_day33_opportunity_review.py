"""Historical journal opportunity records: source assertions, never actual fills."""
from datetime import date,time,timedelta
from hashlib import sha256
import json
from fede_day28_pre_sweep_review import clock
from fede_historical_journal_review import optional_text,unique_texts
from fede_b2026_execution_spec import exact_number
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_day33_opportunity_review_2026-12-09.json"
GROUPS=("1m_3m","5m","15m","1h_4h","1d")
ORIGINS=("source_example","simulation","personal_report")
DISPOSITIONS=("not_taken_reported","taken_reported","unresolved","ideal_counterfactual")
OUTCOMES=("win","loss","breakeven","none","unknown")
FIELDS=("grade","reported_rrr","rrr_interpretation","planned_rrr","reported_risk_percent",
        "reported_outcome","reported_clock","event_at","bias","confluences","analysis_notes",
        "correction_notes","emotional_state","abstention_reason","ideal_trade_notes",
        "after_chart_refs","ideal_chart_refs","trigger_review")
TRIGGER_STATES=("unresolved","contradictory","reported_only")

def _text(x):
    return optional_text(x)

def _ev(x,cut):
    if not isinstance(x,dict) or set(x)!={"value","available_at","evidence_ref"}:
        raise ValueError("Expected timestamped field evidence")
    av=clock(x["available_at"])
    if av>cut:raise ValueError("Future field evidence")
    if not _text(x["evidence_ref"]):raise ValueError("Evidence reference required")
    return x["value"],av

def _ratio(x):
    if not isinstance(x,dict) or set(x)!={"risk","reward"}:
        raise ValueError("Explicit risk/reward pair required")
    a=exact_number(x["risk"],"planned risk")
    b=exact_number(x["reward"],"planned reward")
    if a<=0 or b<=0:raise ValueError("Positive risk and reward required")
    return {"risk":str(a),"reward":str(b),"reward_per_risk":str(b/a)}

def _percent(x):
    v=exact_number(x,"reported risk percent")
    if v<0:raise ValueError("Negative risk percent")
    return str(v)

def _charts(x):
    if not isinstance(x,dict) or set(x)-set(GROUPS):
        raise ValueError("Unknown chart group")
    return {k:unique_texts(x.get(k)) for k in GROUPS}

def _trigger(x):
    if not isinstance(x,dict) or set(x)!={"state","notes"} or x["state"] not in TRIGGER_STATES:
        raise ValueError("Invalid trigger review")
    if not _text(x["notes"]):raise ValueError("Trigger review notes required")
    return dict(x)

def review_opportunity(*,day,session,opportunity_id,as_of,origin,disposition,fields):
    """One supplied opportunity. Every non-null field has its own evidence clock.

    Day and displayed time belong to the supplied source calendar. No NY
    timezone is guessed for historical displays. Aware event time is optional.
    """
    if type(day) is not date:raise ValueError("Civil source date required")
    cut=clock(as_of)
    if day>cut.date()+timedelta(days=1):raise ValueError("Future source date")
    for ident in (session,opportunity_id):
        if not _text(ident) or ident!=ident.strip():raise ValueError("Canonical identity required")
    ov,oa=_ev(origin,cut);dv,da=_ev(disposition,cut)
    if ov not in ORIGINS or dv not in DISPOSITIONS:raise ValueError("Invalid origin or disposition")
    if not isinstance(fields,dict) or set(fields)-set(FIELDS):raise ValueError("Unknown opportunity field")
    values=dict.fromkeys(FIELDS);provenance={}
    event_raw=None
    for k,item in fields.items():
        if item is None:continue
        v,av=_ev(item,cut)
        if v is None:raise ValueError("Omit unknown field rather than null evidence")
        if k=="planned_rrr":v=_ratio(v)
        elif k=="reported_risk_percent":v=_percent(v)
        elif k=="after_chart_refs":v=_charts(v)
        elif k in ("confluences","ideal_chart_refs"):v=unique_texts(v)
        elif k=="trigger_review":v=_trigger(v)
        elif k=="event_at":
            event_raw=v;event=clock(v)
            if event>av:raise ValueError("Event time after evidence")
            v=event.isoformat()
        else:
            v=_text(v)
            if not v:raise ValueError("Nonblank supplied field required")
        values[k]=v;provenance[k]={"available_at":av.isoformat(),"evidence_ref":item["evidence_ref"]}
    if values["bias"] not in (None,"bullish","bearish","neutral","unclear"):raise ValueError("Invalid bias")
    if values["reported_outcome"] is not None and values["reported_outcome"] not in OUTCOMES:
        raise ValueError("Invalid reported outcome")
    if dv in ("not_taken_reported","ideal_counterfactual") and values["reported_outcome"] not in (None,"none","unknown"):
        raise ValueError("Unexecuted opportunity cannot have executed outcome")
    if values["rrr_interpretation"] not in (None,"unknown","planned_reported","retrospective_reported","realized_reported"):
        raise ValueError("Unknown RRR interpretation")
    if values["rrr_interpretation"] is not None and values["reported_rrr"] is None:
        raise ValueError("RRR interpretation requires reported field")
    if dv in ("not_taken_reported","ideal_counterfactual") and values["rrr_interpretation"]=="realized_reported":
        raise ValueError("Unexecuted opportunity cannot have realized RRR")
    if dv=="not_taken_reported" and not values["abstention_reason"]:
        # Incomplete retrospective notes are not evidence of a particular reason.
        reason_pending=True
    else:reason_pending=False
    if values["reported_clock"] is not None:
        label=values["reported_clock"]
        if len(label)!=5 or label[2]!=":" or not (label[:2]+label[3:]).isdigit():
            raise ValueError("Reported clock must be HH:MM")
        time.fromisoformat(label)
        if event_raw is not None and event_raw.strftime("%H:%M")!=label:
            raise ValueError("Aware event clock differs from reported clock")
    if event_raw is not None and event_raw.date()!=day:
        raise ValueError("Aware event date differs from source date")
    return {"source_date":day.isoformat(),"session":session,"opportunity_id":opportunity_id,
      "as_of":cut.isoformat(),"origin":ov,"disposition":dv,
      "origin_evidence":{"available_at":oa.isoformat(),"evidence_ref":origin["evidence_ref"]},
      "disposition_evidence":{"available_at":da.isoformat(),"evidence_ref":disposition["evidence_ref"]},
      "fields":values,"field_evidence":provenance,"abstention_reason_pending":reason_pending,
      "actual_fill":None,"actual_trade_id":None,"realized_net_R":None,"pnl_usd":None,
      "source_trigger_confirmed":False,"grade_automatically_assigned":False,
      "execution_authorized":False,"trade_signal":False}

def review_batch(records):
    if not isinstance(records,list):raise ValueError("Opportunity list required")
    rows=[review_opportunity(**r) for r in records]
    ids=[r["opportunity_id"] for r in rows]
    if len(set(ids))!=len(ids):raise ValueError("Duplicate opportunity ID")
    return {"opportunities":rows,"opportunity_count":len(rows),
      "actual_trade_count_inferred":None,"pnl_aggregation":None,"execution_authorized":False}

def build():
    p=ROOT/"reports/fede_day33_primary_journal_visual_reconciliation_2026-12-09.json"
    r=json.loads(p.read_text(encoding="utf-8"))
    assert r["findings"]["no_trade_can_have_grade_and_rrr"] and r["findings"]["ifvg_tag_not_sufficient_for_trigger"]
    cases=[]
    for x in r["case_observations"]:
        # Documentary summaries only. No precise availability clock supplied by source.
        cases.append({"source_date":x["date"],"frame":x["frame"],"reported_status":x["reported_status"],
          "grade":x["grade_displayed"],"reported_rrr":x.get("rrr_displayed"),
          "reported_clock":x.get("clock_displayed"),"reported_risk_percent":x.get("risk_percent_displayed"),
          "rrr_interpretation":None,"event_at":None,"decision_time_fields":None,
          "trigger_review":"contradictory" if x.get("correction_indicates_no_ifvg_and_cisd") else None,
          "actual_fill":None,"actual_trade_id":None,"realized_net_R":None,"pnl_usd":None})
    return {"source_id":r["source_id"],"source_report_sha256":sha256(p.read_bytes()).hexdigest(),
      "fields":list(FIELDS),"after_chart_groups":list(GROUPS),"origins":list(ORIGINS),"dispositions":list(DISPOSITIONS),
      "source_case_documentary_summaries":cases,"source_case_adjudicated":False,
      "source_case_availability_clock_verified":False,"historical_review_only":True,
      "persistence_integrated":False,"sqlite_v1_unchanged":True,"ui_integrated":False,
      "source_2026_rule_confirmed":False,"signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
