"""August 2026 missed-opportunity source boundary; retrospective diagnostics only."""
from pathlib import Path
from hashlib import sha256
from unicodedata import normalize,combining
from fede_ifvg_version_scope import cues,window
from fede_2026_opportunity_ledger_review import review as ledger_review,MODELS
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_august_missed_opportunity_section451_2026-12-12.json"
CAP=ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt"
SHA="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def documentary():
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=SHA:raise ValueError("Original caption changed")
    c=cues(raw)
    spans=[(730,780,("variable uno","variable dos","malas condiciones")),
           (785,815,("perdieron","otra posibilidad")),
           (1100,1140,("ya tomamos","variable dos","stop loss")),
           (1200,1240,("un trade al dia","un trade por sesion"))]
    for a,b,terms in spans:
        s="".join(x for x in normalize("NFD",window(c,a,b).lower()) if not combining(x))
        if not all(t in s for t in terms):raise ValueError("Source anchor missing "+str(a)+" "+ascii(s)[:1800])
    return dict(video_id="IzV6U0RjU7k",caption_sha256=SHA,caption_spans=[list(x[:2]) for x in spans],
        alternate_asr="existing Descript audio transcript; not independent recording or manual audio adjudication",
        descript_spans=["12:17-12:34","13:19-13:28","18:32-18:44","20:19-20:31"],
        absence_fallback_described=True,missed_opportunity_other_possibility_described=True,
        taken_trade_ends_search_described=True,one_trade_daily_or_one_per_session_described=True,
        exact_missed_fallback_order_confirmed=False,automatic_missed_eligibility_confirmed=False,
        source_model_certified=False,**FLAGS)
def compare(**ledger_inputs):
    r=ledger_review(**ledger_inputs)
    states=r["model_states"];active=[m for m in MODELS if states[m]=="available"]
    candidate=active[0] if len(active)==1 else None
    prior=[] if candidate is None else list(MODELS[:MODELS.index(candidate)])
    histories=r["event_history_by_id"]
    available_ids=[] if candidate is None else [oid for oid,s in r["opportunity_states_by_model"][candidate] if s=="available"]
    available_at=histories[available_ids[0]][-1]["event_at"] if len(available_ids)==1 else None
    missed=[]
    for model in prior:
        for oid,state in r["opportunity_states_by_model"][model]:
            if state!="missed":continue
            e=histories[oid][-1]
            missed.append(dict(model=model,opportunity_id=oid,missed_at=e["event_at"],known_at=e["known_at"],
                known_before_later_availability=available_at is not None and e["known_at"]<available_at,
                event_before_later_availability=available_at is not None and e["event_at"]<available_at))
    if r["trade_already_taken"] is True:status="reported_execution_consumes_session"
    elif r["trade_already_taken"] is None:status="execution_coverage_unresolved"
    elif r["day_conditions_good"] is not True:status="day_suitability_not_confirmed"
    elif candidate is None or len(available_ids)!=1:status="unique_later_opportunity_not_established"
    elif any(states[m] not in ("no_entry","missed") for m in prior):status="earlier_history_unresolved"
    elif missed:
        status=("documented_missed_opportunity_context_requires_adjudication"
            if all(x["known_before_later_availability"] and x["event_before_later_availability"] for x in missed)
            else "missed_chronology_requires_adjudication")
    else:status="no_prior_missed_opportunity_in_reviewed_history"
    out=dict(format="fede_august_missed_opportunity_context/v1",ledger_sha256=digest(r),cut=r["as_of"],
        available_model_context=candidate,prior_model_states={m:states[m] for m in prior},
        prior_missed=missed,status=status,source_missed_fallback_confirmed=False,
        existing_ledger_blockers=r["blockers"],existing_policy_unchanged=True,
        no_entry_inferred_from_missed=False,retrospective_ids=r["retrospective_ids"],
        selected_model=None,source_model_certified=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def fixture(mode):
    from datetime import date,timedelta
    from fede_2026_opportunity_ledger_review import bounds
    day=date(2026,8,20);session="NY_AM";start,_=bounds(day,session);cut=start+timedelta(minutes=20)
    def event(oid,m,state,n,known=None):
        return dict(opportunity_id=oid,model=m,state=state,event_at=start+timedelta(minutes=n),
            known_at=start+timedelta(minutes=n if known is None else known),evidence_ref="synthetic explicit event")
    events=[event("later","M2","observed",11),event("later","M2","available",12)]
    if mode!="absent":
        events += [event("earlier","M1","observed",1),event("earlier","M1","available",2),
            event("earlier","M1","taken" if mode=="taken" else "missed",3,14 if mode=="late" else None)]
    coverage=[dict(scope=m,start=start,end=cut,known_at=cut,evidence_ref="synthetic coverage") for m in (*MODELS,"execution")
              if not(mode=="unknown_execution" and m=="execution") and not(mode=="unknown_earlier" and m=="M1")]
    return dict(day=day,session=session,as_of=cut,events=events,coverage=coverage,
        day_suitability=dict(value=mode!="bad_day",known_at=start,evidence_ref="synthetic suitability"))
def build():
    modes=("absent","missed","taken","late","unknown_execution","unknown_earlier","bad_day")
    return dict(section=451,source=documentary(),synthetic_cases={m:compare(**fixture(m)) for m in modes},
        source_case=False,existing_policy_unchanged=True,source_model_certified=False,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("CASES",{k:v["status"] for k,v in r["synthetic_cases"].items()},"SHA",digest(r),flush=True)
