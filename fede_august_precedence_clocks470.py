"""August precedence diagnostics at opportunity and evidence clocks.
Never convert retrospective coverage into contemporaneous absence or authorize a model.
"""
from datetime import datetime,timedelta
from fede_2026_opportunity_ledger_review import MODELS,clock
from fede_2026_session_budget_review import review_budget
from fede_august_missed_opportunity451 import documentary,fixture
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
from pathlib import Path
PUBLIC=Path(__file__).resolve().parent/"reports/fede_august_precedence_clocks_section470_2026-12-13.json"
FLAGS=dict(source_model_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def project(**inputs):
    current=review_budget(**inputs);ledger=current["ledger"];hist=ledger["event_history_by_id"]
    available=[(oid,e) for oid,seq in hist.items() for e in seq if e["state"]=="available"]
    rows=[]
    for oid,e in sorted(available,key=lambda v:(v[1]["event_at"],v[0])):
        event=clock(datetime.fromisoformat(e["event_at"]));known=clock(datetime.fromisoformat(e["known_at"]))
        earlier=MODELS[:MODELS.index(e["model"])]
        def snapshot(t):
            r=review_budget(**dict(inputs,as_of=t));l=r["ledger"]
            visible=l["event_history_by_id"];active=sorted(k for k,s in visible.items() if s[-1]["state"]=="available")
            return dict(cut=t.isoformat(),ledger_sha256=digest(l),budget_sha256=digest(r),
                prior_states={m:l["model_states"][m] for m in earlier},
                opportunity_state=visible[oid][-1]["state"] if oid in visible else None,
                active_ids=active,other_active_ids=[k for k in active if k!=oid],
                covered_scopes=l["covered_scopes"],budget_status=r["applicable_budget_status"],
                blockers=r["blockers"])
        a=snapshot(event);b=snapshot(known)
        # Pairwise event-clock coincidence is descriptive, not evidence visibility.
        ties=sorted(k for k,v in available if k!=oid and clock(datetime.fromisoformat(v["event_at"]))==event)
        previous_missed=sorted(k for k,seq in hist.items() if seq[-1]["model"] in earlier and seq[-1]["state"]=="missed"
            and clock(datetime.fromisoformat(seq[-1]["event_at"]))<event)
        late_missed=[k for k in previous_missed if clock(datetime.fromisoformat(hist[k][-1]["known_at"]))>=event]
        rows.append(dict(opportunity_id=oid,model=e["model"],event_at=e["event_at"],known_at=e["known_at"],
            event_snapshot=a,knowledge_snapshot=b,retrospective_availability=event<known,
            same_event_clock_ids=ties,prior_missed_event_ids=previous_missed,prior_missed_not_known_strictly_before=late_missed,
            retrospective_current_prior_states={m:ledger["model_states"][m] for m in earlier},
            source_tie_rule_confirmed=False,source_missed_fallback_confirmed=False,selected_model=None))
    out=dict(format="fede_august_precedence_clocks/v1",current_budget_sha256=digest(current),cut=ledger["as_of"],
        current_budget_status=current["applicable_budget_status"],current_blockers=current["blockers"],opportunities=rows,
        exact_cut_coverage_required=True,later_coverage_not_backdated=True,selected_model=None,**FLAGS)
    return dict(out,review_sha256=digest(out))
def synthetic(mode):
    q=fixture("late" if mode=="late_missed" else "missed" if mode=="missed" else "absent")
    from fede_2026_opportunity_ledger_review import bounds
    start,_=bounds(q["day"],q["session"]);at=lambda n:start+timedelta(minutes=n)
    q["budget_plan"]=dict(value="one_each_session",known_at=start,evidence_ref="synthetic")
    if mode in ("contemporaneous","tie","overlap","late_available","reported_taken","m3"):
        for n in (12,14):
            q["coverage"] += [dict(c,end=at(n),known_at=at(n)) for c in q["coverage"] if c["end"]==q["as_of"]]
    def event(id,m,state,n,known=None):
        return dict(opportunity_id=id,model=m,state=state,event_at=at(n),known_at=at(n if known is None else known),evidence_ref="synthetic")
    if mode=="tie":q["events"] += [event("other","M1","observed",10),event("other","M1","available",12)]
    if mode=="overlap":q["events"] += [event("other","M1","observed",1),event("other","M1","available",2)]
    if mode=="late_available":q["events"][1]["known_at"]=at(14)
    if mode=="reported_taken":q["execution_reports"]=[dict(trade_id="external",opportunity_id=None,event_at=at(5),known_at=at(5),evidence_ref="synthetic")]
    if mode=="m3":
        for e in q["events"]:e["model"]="M3"
    return q
def build():
    return dict(section=470,source=documentary(),synthetic_cases={m:project(**synthetic(m)) for m in
        ("late_coverage","contemporaneous","missed","late_missed","tie","overlap","late_available","reported_taken","m3")},
        source_case=False,existing_policy_unchanged=True,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("CASES",len(r["synthetic_cases"]),"SHA",digest(r),flush=True)
